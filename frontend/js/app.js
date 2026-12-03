/**
 * PLANTIQ Main Frontend Application Orchestrator
 * Implements SPA routing, 22 full screens, real-time data fetching, and bilingual RTL/LTR state.
 */

const App = {
  currentScreen: 'dashboard',
  currentUser: null,
  pollTimer: null,
  isDemoMode: false,

  USER_ROLES: {
    system_director: {
      role: 'ADMIN',
      ar: 'مدير المنظومة',
      en: 'System Director',
      defaultScreen: 'admin-dashboard',
      allowedScreens: [
        'admin-dashboard', 'admin-users', 'admin-devices', 'admin-plants',
        'admin-logs', 'admin-settings', 'reports', 'alerts', 'settings', 'profile', 'about'
      ],
    },
    iot_engineer: {
      role: 'ADMIN',
      ar: 'مهندس إنترنت الأشياء والهاردوير',
      en: 'IoT & Hardware Engineer',
      defaultScreen: 'admin-sensors',
      allowedScreens: [
        'admin-sensors', 'iot-guide', 'devices', 'admin-devices',
        'alerts', 'admin-settings', 'settings', 'profile', 'pair-device', 'about'
      ],
    },
    field_farmer: {
      role: 'USER',
      ar: 'مزارع الحقل',
      en: 'Field Farmer',
      defaultScreen: 'dashboard',
      allowedScreens: [
        'dashboard', 'soil', 'pest', 'ai-chat',
        'devices', 'alerts', 'settings', 'profile', 'pair-device', 'about'
      ],
    },
    plant_protection: {
      role: 'USER',
      ar: 'استشاري وقاية النبات',
      en: 'Plant Protection Consultant',
      defaultScreen: 'plant-health',
      allowedScreens: [
        'plant-health', 'dashboard', 'soil', 'ai-chat', 'admin-plants',
        'history', 'reports', 'alerts', 'settings', 'profile', 'pair-device', 'about'
      ],
    },
  },

  _normAr(text) {
    return String(text || '').trim().toLowerCase()
      .replace(/[أإآ]/g, 'ا')
      .replace(/ى/g, 'ي')
      .replace(/ة/g, 'ه');
  },

  getUserPersona(user = this.currentUser) {
    if (!user) return 'field_farmer';
    const role = String(user.role || 'USER').toUpperCase();
    const jt = this._normAr(user.job_title);
    if (role === 'ADMIN') {
      if (jt.includes('iot') || jt.includes('انترنت') || jt.includes('hardware') || jt.includes('هاردوير') || jt.includes('عتاد') || jt.includes('حساس') || jt.includes('مستشعر')) {
        return 'iot_engineer';
      }
      if (user.persona && this.USER_ROLES[user.persona] && this.USER_ROLES[user.persona].role === 'ADMIN') {
        return user.persona;
      }
      return 'system_director';
    }
    if (jt.includes('وقاي') || jt.includes('plant protection') || jt.includes('agronom') || jt.includes('خبير') || jt.includes('استشار')) {
      return 'plant_protection';
    }
    if (user.persona && this.USER_ROLES[user.persona] && this.USER_ROLES[user.persona].role === 'USER') {
      return user.persona;
    }
    return 'field_farmer';
  },

  getDefaultScreenForUser(user = this.currentUser) {
    if (!user) return 'landing';
    const isPaired = user.role === 'ADMIN' || user.has_paired_device === true || (Array.isArray(user.paired_devices) && user.paired_devices.length > 0);
    if (!isPaired) return 'pair-device';
    const persona = this.getUserPersona(user);
    return (this.USER_ROLES[persona] && this.USER_ROLES[persona].defaultScreen) || 'dashboard';
  },

  isScreenAllowedForUser(screenName, user = this.currentUser) {
    if (!user) return false;
    const isPaired = user.role === 'ADMIN' || user.has_paired_device === true || (Array.isArray(user.paired_devices) && user.paired_devices.length > 0);
    if (!isPaired) return screenName === 'pair-device';
    const persona = this.getUserPersona(user);
    const meta = this.USER_ROLES[persona];
    if (!meta) return true;
    return meta.allowedScreens.includes(screenName);
  },

  getLoadingHTML(customMessage) {
    const text = customMessage || I18N.t('loading');
    return `
      <div class="screen-loading-wrap" style="padding: 48px 20px; text-align: center; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 14px;">
        <div class="loading-spinner-ring" style="width: 38px; height: 38px; border: 3px solid rgba(16, 185, 129, 0.2); border-top-color: var(--primary, #10B981); border-radius: 50%; animation: spinLoader 0.8s linear infinite;"></div>
        <div style="color: var(--text-muted); font-size: 0.95rem; font-weight: 500;">${text}</div>
      </div>
    `;
  },

  init() {
    try {
      this.currentUser = API.getCurrentUser();

      // 1. Establish and apply active language BEFORE any routing or screen rendering
      let activeLang = localStorage.getItem('plantiq_lang');
      if (!activeLang && this.currentUser && this.currentUser.preferred_language) {
        activeLang = this.currentUser.preferred_language;
      }
      if (!activeLang) {
        activeLang = 'en';
      }
      I18N.setLanguage(activeLang, false);

      this.setupTheme();
      this.setupHeaderIcons();
      this.setupEventListeners();
      
      // 2. Check initial route or auth state
      const cleanHash = window.location.hash.replace(/^#\/?/, '');
      const publicPages = ['landing', 'login', 'register', 'verify-email', 'forgot-password', 'about'];
      if (!this.currentUser && !publicPages.includes(cleanHash)) {
        this.navigate('landing');
      } else if (cleanHash) {
        this.navigate(cleanHash);
      } else {
        this.navigate(this.currentUser ? this.getDefaultScreenForUser(this.currentUser) : 'landing');
      }

      // 3. Refresh current user profile & permissions from backend to prevent stale localStorage permissions
      if (this.currentUser && typeof API.auth.getMe === 'function') {
        API.auth.getMe().then(meRes => {
          if (meRes && meRes.success && meRes.user) {
            this.currentUser = meRes.user;
            API.setCurrentUser(meRes.user);
            this.renderSidebar();
            this.updateHeaderUser();
            if (!publicPages.includes(this.currentScreen) && !this.isScreenAllowedForUser(this.currentScreen, this.currentUser)) {
              this.navigate(this.getDefaultScreenForUser(this.currentUser));
            }
          }
        }).catch(() => {});
      }

      // 4. Initialize notification polling only for paired users / admins (every 2 mins, active tab only)
      const isInitPaired = this.currentUser && (this.currentUser.role === 'ADMIN' || this.currentUser.has_paired_device === true || (Array.isArray(this.currentUser.paired_devices) && this.currentUser.paired_devices.length > 0));
      if (isInitPaired) {
        this.fetchNotifications();
        this.pollTimer = setInterval(() => {
          const stillPaired = this.currentUser && (this.currentUser.role === 'ADMIN' || this.currentUser.has_paired_device === true);
          if (!document.hidden && stillPaired) this.fetchNotifications();
        }, 120000);
      }
    } catch (e) {
      console.error('PlantIQ App.init error handled:', e);
    } finally {
      // 4. Dismiss preloader smoothly
      setTimeout(() => {
        const preloader = document.getElementById('app-preloader');
        if (preloader) {
          preloader.classList.add('preloader-hidden');
          setTimeout(() => {
            preloader.style.display = 'none';
          }, 500);
        }
      }, 280);
    }
  },

  setupTheme() {
    let savedTheme = localStorage.getItem('plantiq_theme');
    if (!savedTheme || savedTheme === 'dark') {
      savedTheme = 'light';
      localStorage.setItem('plantiq_theme', 'light');
    }
    this.setTheme(savedTheme);
  },

  setTheme(theme) {
    if (theme === 'light') {
      document.body.classList.remove('dark-mode');
      document.body.classList.add('light-mode');
      document.getElementById('theme-icon-slot').innerHTML = Icons.moon;
    } else {
      document.body.classList.remove('light-mode');
      document.body.classList.add('dark-mode');
      document.getElementById('theme-icon-slot').innerHTML = Icons.sun;
    }
    localStorage.setItem('plantiq_theme', theme);
  },

  toggleTheme() {
    const isDark = document.body.classList.contains('dark-mode');
    this.setTheme(isDark ? 'light' : 'dark');
  },

  setupHeaderIcons() {
    const brandSlot = document.getElementById('brand-icon-slot');
    if (brandSlot) brandSlot.innerHTML = Icons.leaf;
    const menuSlot = document.getElementById('menu-icon-slot');
    if (menuSlot) menuSlot.innerHTML = Icons.menu;
    const searchSlot = document.getElementById('search-icon-slot');
    if (searchSlot) searchSlot.innerHTML = Icons.search;
    const bellSlot = document.getElementById('bell-icon-slot');
    if (bellSlot) bellSlot.innerHTML = Icons.alerts;
    const shieldSlot = document.getElementById('shield-icon-slot');
    if (shieldSlot) shieldSlot.innerHTML = Icons.shield;
    const chevronSlot = document.getElementById('chevron-icon-slot');
    if (chevronSlot) chevronSlot.innerHTML = Icons.chevronDown;
  },

  setupEventListeners() {
    // Theme toggle
    document.getElementById('theme-toggle-btn').addEventListener('click', () => this.toggleTheme());

    // Language toggle
    const langBtn = document.getElementById('lang-switch-btn');
    langBtn.addEventListener('click', () => {
      const nextLang = I18N.currentLang === 'en' ? 'ar' : 'en';
      langBtn.textContent = nextLang === 'en' ? 'AR' : 'EN';
      I18N.setLanguage(nextLang);
    });
    langBtn.textContent = I18N.currentLang === 'en' ? 'AR' : 'EN';

    // Mobile menu toggle
    document.getElementById('mobile-menu-toggle').addEventListener('click', () => {
      document.getElementById('app-sidebar').classList.toggle('open');
    });

    // User profile dropdown
    const profileTrigger = document.getElementById('user-profile-trigger');
    const userDropdown = document.getElementById('user-dropdown-menu');
    profileTrigger.addEventListener('click', (e) => {
      e.stopPropagation();
      userDropdown.classList.toggle('show');
      document.getElementById('notifications-dropdown').classList.remove('show');
    });

    // Notifications dropdown
    const notifBtn = document.getElementById('notifications-btn');
    const notifDropdown = document.getElementById('notifications-dropdown');
    notifBtn.addEventListener('click', (e) => {
      e.stopPropagation();
      notifDropdown.classList.toggle('show');
      userDropdown.classList.remove('show');
      this.fetchNotifications();
    });

    // Close dropdowns & drawer on outside click
    document.addEventListener('click', (e) => {
      userDropdown.classList.remove('show');
      notifDropdown.classList.remove('show');
      const sidebar = document.getElementById('app-sidebar');
      const menuBtn = document.getElementById('mobile-menu-toggle');
      if (sidebar && sidebar.classList.contains('open')) {
        if (!sidebar.contains(e.target) && !menuBtn.contains(e.target)) {
          sidebar.classList.remove('open');
        }
      }
    });

    // Dropdown items
    document.getElementById('dropdown-profile-btn').addEventListener('click', () => this.navigate('profile'));
    document.getElementById('dropdown-settings-btn').addEventListener('click', () => this.navigate('settings'));
    document.getElementById('dropdown-logout-btn').addEventListener('click', () => this.handleLogout());
    document.getElementById('btn-mark-all-read').addEventListener('click', () => this.markAllNotificationsRead());

    // Confirmation modal close & cancel
    document.getElementById('confirm-modal-close').addEventListener('click', () => this.closeConfirmModal());
    document.getElementById('confirm-modal-cancel').addEventListener('click', () => this.closeConfirmModal());

    // Backdrop click dismiss
    const gmEl = document.getElementById('generic-modal');
    if (gmEl) {
      gmEl.addEventListener('click', (e) => {
        if (e.target.id === 'generic-modal') gmEl.classList.remove('active');
      });
    }
    const cmEl = document.getElementById('confirm-modal');
    if (cmEl) {
      cmEl.addEventListener('click', (e) => {
        if (e.target.id === 'confirm-modal') cmEl.classList.remove('active');
      });
    }

    // Hash change routing
    window.addEventListener('hashchange', () => {
      const screen = window.location.hash.replace('#/', '');
      if (screen) this.navigate(screen, false);
    });
  },

  toggleLandingLanguage() {
    const nextLang = I18N.currentLang === 'en' ? 'ar' : 'en';
    I18N.setLanguage(nextLang);
  },

  navigate(screenName, updateHash = true) {
    if (this.currentScreen === 'pair-device' && screenName !== 'pair-device') {
      this.stopQrCamera();
    }

    const isAuthPage = screenName === 'login' || screenName === 'register' || screenName === 'landing' || screenName === 'about' || screenName === 'verify-email' || screenName === 'forgot-password';

    // Strictly enforce mandatory #/pair-device before accessing ANY feature,
    // and restrict screens strictly to the active user's persona role.
    const userIsPaired = !this.currentUser || this.currentUser.role === 'ADMIN' || this.currentUser.has_paired_device === true || (Array.isArray(this.currentUser.paired_devices) && this.currentUser.paired_devices.length > 0);
    if (!isAuthPage && this.currentUser) {
      if (!userIsPaired) {
        if (screenName !== 'pair-device') {
          screenName = 'pair-device';
        }
      } else if (!this.isScreenAllowedForUser(screenName, this.currentUser)) {
        const isAr = I18N.currentLang === 'ar';
        this.showToast(isAr ? 'هذه الشاشة غير مخصصة لدورك الوظيفي.' : 'This screen is not assigned to your role.', 'warning');
        screenName = this.getDefaultScreenForUser(this.currentUser);
      }
    }

    this.currentScreen = screenName;
    if (updateHash) {
      window.location.hash = `/${screenName}`;
    }

    // Close mobile drawer if open
    document.getElementById('app-sidebar').classList.remove('open');

    const sidebar = document.getElementById('app-sidebar');
    const header = document.getElementById('app-header');
    const viewport = document.getElementById('app-viewport');

    if (isAuthPage) {
      sidebar.style.display = 'none';
      header.style.display = 'none';
      document.querySelector('.app-main').style.marginInlineStart = '0';
      if (viewport) viewport.classList.add('viewport-fullwidth');
    } else {
      sidebar.style.display = 'flex';
      header.style.display = 'flex';
      document.querySelector('.app-main').style.marginInlineStart = '';
      if (viewport) viewport.classList.remove('viewport-fullwidth');
      this.renderSidebar();
      this.updateHeaderUser();
    }

    // Render screen
    this.renderScreen(screenName);
  },

  localizeJobTitle(rawTitle, role) {
    const isAr = I18N.currentLang === 'ar';
    const t = String(rawTitle || '').trim();
    const map = {
      'مزارع الحقل': ['مزارع الحقل', 'Field Farmer'],
      'field farmer': ['مزارع الحقل', 'Field Farmer'],
      'مدير المنظومة': ['مدير المنظومة', 'System Director'],
      'system director': ['مدير المنظومة', 'System Director'],
      'system admin': ['مدير المنظومة', 'System Admin'],
      'مشرف عام': ['مشرف عام', 'Super Admin'],
      'super admin': ['مشرف عام', 'Super Admin'],
      'مهندس إنترنت الأشياء والعتاد': ['مهندس إنترنت الأشياء والهاردوير', 'IoT & Hardware Engineer'],
      'مهندس إنترنت الأشياء والهاردوير': ['مهندس إنترنت الأشياء والهاردوير', 'IoT & Hardware Engineer'],
      'iot & hardware engineer': ['مهندس إنترنت الأشياء والهاردوير', 'IoT & Hardware Engineer'],
      'استشارية وقاية النبات': ['استشاري وقاية النبات', 'Plant Protection Consultant'],
      'استشاري وقاية النبات': ['استشاري وقاية النبات', 'Plant Protection Consultant'],
      'استشاري / استشارية وقاية النبات': ['استشاري وقاية النبات', 'Plant Protection Consultant'],
      'استشارية وقاية نبات': ['استشاري وقاية النبات', 'Plant Protection Consultant'],
      'plant protection specialist': ['استشاري وقاية النبات', 'Plant Protection Consultant'],
      'plant protection consultant': ['استشاري وقاية النبات', 'Plant Protection Consultant'],
      'خبير زراعي': ['استشاري وقاية النبات', 'Plant Protection Consultant'],
      'agronomist': ['استشاري وقاية النبات', 'Plant Protection Consultant'],
      'مشرف مزرعة': ['مشرف مزرعة', 'Farm Manager'],
      'farm manager': ['مشرف مزرعة', 'Farm Manager']
    };
    const key = t.toLowerCase();
    if (map[key]) return isAr ? map[key][0] : map[key][1];
    if (map[t]) return isAr ? map[t][0] : map[t][1];
    if (t) return t;
    const persona = this.getUserPersona({ role, job_title: rawTitle });
    const meta = this.USER_ROLES[persona];
    if (meta) return isAr ? meta.ar : meta.en;
    return role === 'ADMIN' ? (isAr ? 'مدير المنظومة' : 'System Director') : (isAr ? 'مزارع الحقل' : 'Field Farmer');
  },

  updateHeaderUser() {
    if (!this.currentUser) return;
    const fullName = (this.currentUser.name || this.currentUser.username || 'User').trim();
    const parts = fullName.split(/\s+/);
    const initials = parts.map(n => n[0]).join('').toUpperCase().substring(0, 2) || 'US';
    const shortName = parts.slice(0, 2).join(' ');
    const isAr = I18N.currentLang === 'ar';
    const roleLabel = this.localizeJobTitle(this.currentUser.job_title, this.currentUser.role);

    const initEl = document.getElementById('header-avatar-initials');
    if (initEl) initEl.textContent = initials;
    const hName = document.getElementById('header-user-name');
    if (hName) hName.textContent = shortName;
    const hRole = document.getElementById('header-user-role');
    if (hRole) hRole.textContent = roleLabel;

    document.getElementById('compact-avatar-initials').textContent = initials;
    document.getElementById('compact-user-name').textContent = fullName;
    document.getElementById('compact-user-role').textContent = roleLabel;

    const isPairedHeader = this.currentUser.role === 'ADMIN' || this.currentUser.has_paired_device === true || (Array.isArray(this.currentUser.paired_devices) && this.currentUser.paired_devices.length > 0);
    const modeText = document.getElementById('mode-text');
    const modeBadge = document.getElementById('system-mode-indicator');
    if (modeText) {
      if (!isPairedHeader) {
        modeText.textContent = isAr ? 'بانتظار ربط الجهاز' : 'PAIRING REQUIRED';
        if (modeBadge) modeBadge.className = 'mode-badge demo';
      } else {
        modeText.textContent = I18N.t('live_hardware');
        if (modeBadge) modeBadge.className = 'mode-badge live';
      }
    }

    // Lock header search, notifications, and profile/settings shortcuts until device is paired
    const hSearch = document.querySelector('.header-search');
    if (hSearch) hSearch.style.display = isPairedHeader ? '' : 'none';
    const notifBtn = document.getElementById('notifications-btn');
    if (notifBtn && notifBtn.parentElement) notifBtn.parentElement.style.display = isPairedHeader ? '' : 'none';
    const dProf = document.getElementById('dropdown-profile-btn');
    if (dProf) dProf.style.display = isPairedHeader ? '' : 'none';
    const dSett = document.getElementById('dropdown-settings-btn');
    if (dSett) dSett.style.display = isPairedHeader ? '' : 'none';
  },

  renderSidebar() {
    const menuContainer = document.getElementById('sidebar-nav-menu');
    const role = this.currentUser ? this.currentUser.role : 'USER';
    const isPaired = !this.currentUser || role === 'ADMIN' || this.currentUser.has_paired_device === true || (Array.isArray(this.currentUser.paired_devices) && this.currentUser.paired_devices.length > 0);

    if (!isPaired) {
      menuContainer.innerHTML = `
        <div class="nav-section-title" data-i18n="nav_system">${I18N.t('nav_system')}</div>
        <button class="nav-item active" onclick="App.navigate('pair-device')">
          ${Icons.devices}
          <span>${I18N.t('nav_pair_device')}</span>
        </button>
        <button class="nav-item" onclick="App.handleLogout()" style="color: #EF4444; margin-top: 8px;">
          ${Icons.logout || Icons.shield}
          <span data-i18n="logout">${I18N.t('logout')}</span>
        </button>
      `;
      return;
    }

    const navBtn = (screen, icon, i18nKey, extra = '') => `
      <button class="nav-item ${this.currentScreen === screen ? 'active' : ''}" onclick="App.navigate('${screen}')">
        ${icon}
        <span data-i18n="${i18nKey}">${I18N.t(i18nKey)}</span>
        ${extra}
      </button>
    `;

    const persona = this.getUserPersona(this.currentUser);
    let html = '';

    if (persona === 'system_director') {
      html = `
        <div class="nav-section-title" style="color: var(--primary);" data-i18n="nav_admin">${I18N.t('nav_admin')}</div>
        ${navBtn('admin-dashboard', Icons.activity, 'nav_admin_dashboard')}
        ${navBtn('admin-users', Icons.users, 'nav_admin_users')}
        ${navBtn('admin-devices', Icons.devices, 'nav_admin_devices')}
        ${navBtn('admin-plants', Icons.leaf, 'nav_admin_plants')}
        ${navBtn('admin-logs', Icons.fileText || Icons.reports, 'nav_admin_logs')}
        ${navBtn('admin-settings', Icons.settings, 'nav_admin_settings')}

        <div class="nav-section-title" data-i18n="nav_system">${I18N.t('nav_system')}</div>
        ${navBtn('reports', Icons.reports, 'nav_reports')}
        ${navBtn('alerts', Icons.alerts, 'nav_alerts', '<span class="nav-badge" id="sidebar-alert-badge" style="display: none;">3</span>')}
        ${navBtn('settings', Icons.settings, 'nav_settings')}
      `;
    } else if (persona === 'iot_engineer') {
      html = `
        <div class="nav-section-title" style="color: var(--primary);" data-i18n="nav_iot">${I18N.t('nav_iot')}</div>
        ${navBtn('admin-sensors', Icons.thermometer, 'nav_admin_sensors')}
        ${navBtn('iot-guide', Icons.zap || Icons.activity, 'nav_iot_guide')}
        ${navBtn('devices', Icons.devices, 'nav_devices')}
        ${navBtn('admin-devices', Icons.devices, 'nav_admin_devices')}

        <div class="nav-section-title" data-i18n="nav_system">${I18N.t('nav_system')}</div>
        ${navBtn('alerts', Icons.alerts, 'nav_alerts', '<span class="nav-badge" id="sidebar-alert-badge" style="display: none;">3</span>')}
        ${navBtn('admin-settings', Icons.settings, 'nav_admin_settings')}
        ${navBtn('settings', Icons.settings, 'nav_settings')}
      `;
    } else if (persona === 'plant_protection') {
      html = `
        <div class="nav-section-title" data-i18n="nav_plant_protection">${I18N.t('nav_plant_protection')}</div>
        ${navBtn('plant-health', Icons.plantHealth, 'nav_plant_health')}
        ${navBtn('dashboard', Icons.dashboard, 'nav_dashboard')}
        ${navBtn('soil', Icons.soil, 'nav_soil')}
        ${navBtn('admin-plants', Icons.leaf, 'crops_management')}
        ${navBtn('ai-chat', Icons.bot, 'nav_ai_chat', '<span class="badge badge-optimal" style="font-size: 0.65rem; padding: 2px 6px; margin-inline-start: auto;">AI</span>')}

        <div class="nav-section-title" data-i18n="nav_system">${I18N.t('nav_system')}</div>
        ${navBtn('history', Icons.history, 'nav_history')}
        ${navBtn('reports', Icons.reports, 'nav_reports')}
        ${navBtn('alerts', Icons.alerts, 'nav_alerts', '<span class="nav-badge" id="sidebar-alert-badge" style="display: none;">3</span>')}
        ${navBtn('settings', Icons.settings, 'nav_settings')}
      `;
    } else {
      // field_farmer (default USER)
      html = `
        <div class="nav-section-title" data-i18n="nav_main">${I18N.t('nav_main')}</div>
        ${navBtn('dashboard', Icons.dashboard, 'nav_dashboard')}
        ${navBtn('soil', Icons.soil, 'nav_soil')}
        ${navBtn('pest', Icons.pest, 'nav_pest')}
        ${navBtn('ai-chat', Icons.bot, 'nav_ai_chat', '<span class="badge badge-optimal" style="font-size: 0.65rem; padding: 2px 6px; margin-inline-start: auto;">AI</span>')}

        <div class="nav-section-title" data-i18n="nav_system">${I18N.t('nav_system')}</div>
        ${navBtn('devices', Icons.devices, 'nav_devices')}
        ${navBtn('alerts', Icons.alerts, 'nav_alerts', '<span class="nav-badge" id="sidebar-alert-badge" style="display: none;">3</span>')}
        ${navBtn('settings', Icons.settings, 'nav_settings')}
      `;
    }

    menuContainer.innerHTML = html;
  },

  refreshCurrentScreen() {
    this.renderSidebar();
    this.updateHeaderUser();
    this.renderScreen(this.currentScreen);
  },

  renderScreen(name) {
    const rawViewport = document.getElementById('app-viewport');
    const pageTitle = document.getElementById('page-title');
    const renderSeq = (this._navSeq = (this._navSeq || 0) + 1);
    const viewport = new Proxy(rawViewport, {
      set(target, prop, value) {
        if (prop === 'innerHTML' && App._navSeq !== renderSeq) return true;
        target[prop] = value;
        return true;
      },
      get(target, prop) {
        const v = target[prop];
        return typeof v === 'function' ? v.bind(target) : v;
      }
    });

    // Dismiss any active modals upon navigation
    const gm = document.getElementById('generic-modal');
    if (gm) gm.classList.remove('active');
    const cm = document.getElementById('confirm-modal');
    if (cm) cm.classList.remove('active');

    // Manage hero carousel timer
    if (name !== 'landing') {
      this.stopHeroCarousel();
    }

    switch (name) {
      case 'landing':
        pageTitle.textContent = I18N.t('brand');
        this.renderLanding(viewport);
        this.initHeroCarousel();
        break;
      case 'login':
        pageTitle.textContent = I18N.t('sign_in');
        this.renderLogin(viewport);
        break;
      case 'register':
        pageTitle.textContent = I18N.t('create_account');
        this.renderRegister(viewport);
        break;
      case 'verify-email':
        pageTitle.textContent = I18N.t('verify_email_title');
        this.renderVerifyEmail(viewport);
        break;
      case 'forgot-password':
        pageTitle.textContent = I18N.t('forgot_password_title');
        this.renderForgotPassword(viewport);
        break;
      case 'dashboard':
        pageTitle.textContent = I18N.t('nav_dashboard');
        this.renderDashboard(viewport);
        break;
      case 'ai-chat':
        pageTitle.textContent = I18N.t('nav_ai_chat');
        this.renderAIChat(viewport);
        break;
      case 'soil':
        pageTitle.textContent = I18N.t('nav_soil');
        this.renderSoil(viewport);
        break;
      case 'plant-health':
        pageTitle.textContent = I18N.t('nav_plant_health');
        this.renderPlantHealth(viewport);
        break;
      case 'pest':
        pageTitle.textContent = I18N.t('nav_pest');
        this.renderPest(viewport);
        break;
      case 'devices':
        pageTitle.textContent = I18N.t('nav_devices');
        this.renderDevices(viewport);
        break;
      case 'pair-device':
        pageTitle.textContent = I18N.t('nav_pair_device');
        this.renderPairDevice(viewport);
        break;
      case 'iot-guide':
        if (!this.isScreenAllowedForUser('iot-guide', this.currentUser)) { this.navigate(this.getDefaultScreenForUser(this.currentUser)); return; }
        pageTitle.textContent = I18N.t('nav_iot_guide');
        this.renderIoTGuide(viewport);
        break;
      case 'alerts':
        pageTitle.textContent = I18N.t('nav_alerts');
        this.renderAlerts(viewport);
        break;
      case 'history':
        pageTitle.textContent = I18N.t('nav_history');
        this.renderHistory(viewport);
        break;
      case 'reports':
        pageTitle.textContent = I18N.t('nav_reports');
        this.renderReports(viewport);
        break;
      case 'profile':
      case 'settings':
        pageTitle.textContent = I18N.t('profile_title');
        this.renderProfile(viewport);
        break;
      case 'about':
        pageTitle.textContent = I18N.t('about_title');
        this.renderAbout(viewport);
        break;
      
      // Admin / Specialized Screens (guarded strictly by persona allowlist)
      case 'admin-dashboard':
        if (!this.isScreenAllowedForUser('admin-dashboard', this.currentUser)) { this.navigate(this.getDefaultScreenForUser(this.currentUser)); return; }
        pageTitle.textContent = I18N.t('admin_dash_title');
        this.renderAdminDashboard(viewport);
        break;
      case 'admin-users':
        if (!this.isScreenAllowedForUser('admin-users', this.currentUser)) { this.navigate(this.getDefaultScreenForUser(this.currentUser)); return; }
        pageTitle.textContent = I18N.t('user_management');
        this.renderAdminUsers(viewport);
        break;
      case 'admin-devices':
        if (!this.isScreenAllowedForUser('admin-devices', this.currentUser)) { this.navigate(this.getDefaultScreenForUser(this.currentUser)); return; }
        pageTitle.textContent = I18N.t('device_registry');
        this.renderAdminDevices(viewport);
        break;
      case 'admin-sensors':
        if (!this.isScreenAllowedForUser('admin-sensors', this.currentUser)) { this.navigate(this.getDefaultScreenForUser(this.currentUser)); return; }
        pageTitle.textContent = I18N.t('sensor_calibration');
        this.renderAdminSensors(viewport);
        break;
      case 'admin-plants':
        if (!this.isScreenAllowedForUser('admin-plants', this.currentUser)) { this.navigate(this.getDefaultScreenForUser(this.currentUser)); return; }
        pageTitle.textContent = I18N.t('crops_management');
        this.renderAdminPlants(viewport);
        break;
      case 'admin-logs':
        if (!this.isScreenAllowedForUser('admin-logs', this.currentUser)) { this.navigate(this.getDefaultScreenForUser(this.currentUser)); return; }
        pageTitle.textContent = I18N.t('audit_logs_title');
        this.renderAdminLogs(viewport);
        break;
      case 'admin-settings':
        if (!this.isScreenAllowedForUser('admin-settings', this.currentUser)) { this.navigate(this.getDefaultScreenForUser(this.currentUser)); return; }
        pageTitle.textContent = I18N.t('system_settings_title');
        this.renderAdminSettings(viewport);
        break;

      default:
        this.navigate(this.getDefaultScreenForUser(this.currentUser));
        break;
    }
  },

  checkAdmin() {
    if (!this.currentUser || this.currentUser.role !== 'ADMIN') {
      this.showToast('Access Denied: 403 Forbidden. Administrator only.', 'critical');
      this.navigate(this.getDefaultScreenForUser(this.currentUser));
      return false;
    }
    return true;
  },

  showToast(msg, type = 'info') {
    const c = document.getElementById('toast-container');
    if (!c) return;

    // Bilingual mapping for common backend API validation messages & system events
    const isAr = (typeof I18N !== 'undefined' && typeof I18N.isArabic === 'function') ? I18N.isArabic() : ((localStorage.getItem('plantiq_lang') || 'en') === 'ar');
    let displayMsg = msg;
    if (isAr) {
      const errMap = {
        'Invalid verification code.': 'رمز التحقق غير صحيح، يُرجى التأكد وإعادة المحاولة.',
        'Invalid verification code': 'رمز التحقق غير صحيح، يُرجى التأكد وإعادة المحاولة.',
        'Verification code has expired. Please request a new one.': 'انتهت صلاحية رمز التحقق، يُرجى طلب رمز جديد.',
        'Invalid username or password.': 'اسم المستخدم أو كلمة المرور غير صحيحة.',
        'Invalid username or password': 'اسم المستخدم أو كلمة المرور غير صحيحة.',
        'Username or Email is already registered.': 'اسم المستخدم أو البريد الإلكتروني مسجل مسبقاً.',
        'Account not found.': 'الحساب غير موجود.',
        'Please enter the 6-digit verification code.': 'يُرجى إدخال رمز التحقق المكوّن من 6 أرقام.',
        'Please enter your email address first.': 'يُرجى إدخال عنوان البريد الإلكتروني أولاً.',
        'Passwords do not match.': 'كلمتا المرور غير متطابقتين.',
        'Password must be at least 6 characters long.': 'يجب أن تتكون كلمة المرور من 6 أحرف على الأقل.',
        'New verification code sent to your email.': 'تم إرسال رمز تحقق جديد إلى بريدك الإلكتروني.',
        'Email verified successfully! Welcome to PlantIQ.': 'تم تفعيل الحساب بنجاح! مرحباً بك في PlantIQ.',
        'Failed to resend verification code.': 'تعذر إعادة إرسال رمز التحقق، يُرجى المحاولة لاحقاً.',
        'Logged out successfully.': 'تم تسجيل الخروج بنجاح.',
        'Profile updated.': 'تم تحديث الملف الشخصي بنجاح.',
        'Password changed successfully.': 'تم تغيير كلمة المرور بنجاح.',
        'Password update failed': 'فشل تحديث كلمة المرور.',
        'Alert resolved.': 'تمت معالجة التنبيه بنجاح.',
        'All alerts resolved.': 'تمت معالجة جميع التنبيهات بنجاح.',
        'Settings saved.': 'تم حفظ الإعدادات بنجاح.',
        'Settings saved successfully.': 'تم حفظ الإعدادات بنجاح.',
        'User created successfully.': 'تم إنشاء المستخدم بنجاح.',
        'User updated.': 'تم تحديث بيانات المستخدم بنجاح.',
        'User deleted.': 'تم حذف المستخدم بنجاح.',
        'Sensor registered in database.': 'تم تسجيل الحساس في قاعدة البيانات بنجاح.',
        'Sensor calibrated in database.': 'تمت معايرة الحساس بنجاح.',
        'Sensor deleted from database.': 'تم حذف الحساس من قاعدة البيانات.',
        'Crop profile removed.': 'تم حذف ملف المحصول الزراعي.',
        'Platform settings saved.': 'تم حفظ إعدادات المنصة بنجاح.',
        'Access Denied: 403 Forbidden. Administrator only.': 'تم رفض الوصول: هذه الصلاحية مخصصة لمدير النظام فقط.'
      };
      if (errMap[msg]) {
        displayMsg = errMap[msg];
      }
    }

    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    const icon = type === 'critical' ? Icons.alertTriangle : (type === 'warning' ? Icons.alertTriangle : Icons.check);
    toast.innerHTML = `
      <span class="toast-icon" style="flex-shrink:0; display:flex; align-items:center;">${icon}</span>
      <span class="toast-text" style="flex:1;">${displayMsg}</span>
      <button type="button" class="toast-close" style="background:none; border:none; cursor:pointer; color:inherit; opacity:0.6; font-size:15px; padding:0 4px; line-height:1;" onclick="this.parentElement.remove()" title="Dismiss">✕</button>
    `;
    c.appendChild(toast);
    setTimeout(() => {
      toast.classList.add('toast-fadeout');
      setTimeout(() => toast.remove(), 350);
    }, 4500);
  },

  async handleLogout() {
    await API.auth.logout();
    this.currentUser = null;
    this.showToast('Logged out successfully.', 'info');
    this.navigate('landing');
  },

  async fetchNotifications() {
    if (!this.currentUser) return;
    const res = await API.notifications.list();
    if (res.success) {
      const unreadCount = res.unread_count || 0;
      const dot = document.getElementById('unread-dot');
      const badge = document.getElementById('sidebar-alert-badge');
      if (unreadCount > 0) {
        dot.style.display = 'block';
        if (badge) {
          badge.style.display = 'inline-block';
          badge.textContent = unreadCount;
        }
      } else {
        dot.style.display = 'none';
        if (badge) badge.style.display = 'none';
      }

      const listContainer = document.getElementById('notifications-list-container');
      const isAr = (typeof I18N !== 'undefined' && typeof I18N.isArabic === 'function') ? I18N.isArabic() : false;

      if (res.notifications && res.notifications.length > 0) {
        listContainer.innerHTML = `
          <div style="max-height: 340px; overflow-y: auto;">
            ${res.notifications.map(n => `
              <div style="padding: 12px 14px; border-bottom: 1px solid var(--border-color); font-size: 0.85rem; cursor: pointer; transition: background 0.15s; ${n.is_read ? 'opacity: 0.6;' : 'background: rgba(168, 181, 154, 0.08); font-weight: 600;'}" onclick="App.handleNotificationClick(${n.notification_id}, '${n.action_url || ''}')">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 3px;">
                  <span class="badge badge-${(n.severity || 'info').toLowerCase()}">${n.severity}</span>
                  <div style="display: flex; align-items: center; gap: 8px;">
                    <span style="font-size: 0.72rem; color: var(--text-dim);">${(n.created_at || '').substring(11, 16)}</span>
                    <button type="button" style="background: none; border: none; cursor: pointer; color: var(--text-dim); font-size: 13px; padding: 0 4px;" onclick="event.stopPropagation(); App.markNotificationRead(${n.notification_id});" title="${isAr ? 'تعليم كمقروء' : 'Mark Read'}">✓</button>
                  </div>
                </div>
                <div style="color: var(--text-main); font-size: 0.88rem;">${n.title}</div>
                <div style="font-size: 0.78rem; color: var(--text-muted); font-weight: normal; margin-top: 3px; line-height: 1.4;">${n.message}</div>
              </div>
            `).join('')}
          </div>
          <div style="padding: 10px 14px; text-align: center; background: var(--bg-surface-elevated); border-top: 1px solid var(--border-color);">
            <button type="button" class="btn btn-sm btn-link" style="font-size: 0.8rem; color: var(--primary); text-decoration: none; cursor: pointer; background: none; border: none; font-weight: 700;" onclick="document.getElementById('notifications-dropdown').classList.remove('active'); App.navigate('alerts');">
              ${isAr ? 'عرض مركز التنبيهات بالكامل ←' : 'View Alerts Center →'}
            </button>
          </div>
        `;
      } else {
        listContainer.innerHTML = `<div style="padding: 24px 16px; text-align: center; color: var(--text-dim); font-size: 0.85rem;">${I18N.t('no_notifications')}</div>`;
      }
    }
  },

  async handleNotificationClick(id, actionUrl) {
    await API.notifications.markRead(id);
    this.fetchNotifications();
    const dropdown = document.getElementById('notifications-dropdown');
    if (dropdown) dropdown.classList.remove('active');

    if (actionUrl && actionUrl.startsWith('#/')) {
      const screen = actionUrl.replace('#/', '');
      this.navigate(screen);
    } else {
      this.navigate('alerts');
    }
  },

  async markNotificationRead(id) {
    await API.notifications.markRead(id);
    this.fetchNotifications();
  },

  async markAllNotificationsRead() {
    await API.notifications.markAllRead();
    this.fetchNotifications();
    this.showToast(I18N.isArabic() ? 'تم تعليم جميع الإشعارات كمقروءة.' : 'All notifications marked as read.', 'optimal');
  },

  confirmAction(title, message, onProceed) {
    document.getElementById('confirm-modal-title').textContent = title;
    document.getElementById('confirm-modal-message').textContent = message;
    const modal = document.getElementById('confirm-modal');
    modal.classList.add('active');

    const proceedBtn = document.getElementById('confirm-modal-proceed');
    const newProceed = proceedBtn.cloneNode(true);
    proceedBtn.parentNode.replaceChild(newProceed, proceedBtn);

    newProceed.addEventListener('click', () => {
      modal.classList.remove('active');
      if (typeof onProceed === 'function') onProceed();
    });
  },

  closeConfirmModal() {
    const cm = document.getElementById('confirm-modal');
    if (cm) cm.classList.remove('active');
  },

  closeGenericModal() {
    const gm = document.getElementById('generic-modal');
    if (gm) gm.classList.remove('active');
  },

  // -------------------------------------------------------------
  // SCREEN 1: LANDING PAGE (Report Figure 6-8 - Enhanced Dynamic Hero)
  // -------------------------------------------------------------
  heroSlideTimer: null,
  currentHeroSlide: 0,

  initHeroCarousel() {
    if (this.heroSlideTimer) {
      clearInterval(this.heroSlideTimer);
      this.heroSlideTimer = null;
    }

    const slides = document.querySelectorAll('.showcase-slide');
    const tabs = document.querySelectorAll('.showcase-tab');
    if (!slides.length) return;

    this.currentHeroSlide = 0;

    // Bilingual Telemetry Presets for PlantIQ IoT Field Station
    const isAr = I18N.currentLang === 'ar';
    const telemetryData = isAr ? [
      {
        top: { title: 'محطة الحقل الذكية بالطاقة الشمسية', sub: 'العقدة الرئيسية • استشعار التربة والأمراض والآفات' },
        left: { val: '65% رطوبة التربة', sub: 'مجسات الرطوبة: مستوى مثالي' },
        right: { val: 'الرادع الصوتي الذكي', sub: 'مفعل • درع الحماية الآلي من الآفات' }
      },
      {
        top: { title: 'تشخيص صحة الأوراق بالرؤية الحاسوبية', sub: 'كاميرا الحقل • كشف مبكر عن أعراض الأمراض' },
        left: { val: '28°C حرارة المحيط', sub: 'البيئة الزراعية: متوازنة' },
        right: { val: 'فحص الأوراق: سليم 100%', sub: 'مؤشر صحة الأوراق معافى' }
      },
      {
        top: { title: 'شبكة التغطية الميدانية والرادار', sub: 'تغطية دائرية 360° لحماية كامل خطوط المحصول' },
        left: { val: 'حساس الحركة PIR: نشط', sub: 'رصد فوري لأي اقتراب للطيور' },
        right: { val: 'شحن البطارية: 100%', sub: 'طاقة شمسية مستدامة على مدار الساعة' }
      }
    ] : [
      {
        top: { title: 'Solar-Powered IoT Field Station', sub: 'Master Sentinel Node • Soil, Disease & Pest Grid' },
        left: { val: '65% Soil Moisture', sub: 'Dual-Prong Probe: Calibrated' },
        right: { val: 'Acoustic Sentinel', sub: 'Armed • Automated Pest Shield' }
      },
      {
        top: { title: 'Foliar Computer Vision Diagnostics', sub: 'Field Camera • Real-time Plant Pathology AI' },
        left: { val: '28°C Ambient Temp', sub: 'Growing Climate: Balanced' },
        right: { val: 'Leaf Check: 100% Healthy', sub: 'No Pathogens Detected' },
      },
      {
        top: { title: 'Mesh Radar Telemetry Grid', sub: '360° Circular Acoustic Perimeter Protection' },
        left: { val: 'PIR Motion Sensor: Active', sub: 'Real-time Avian/Rodent Detection' },
        right: { val: 'Solar Battery: 100%', sub: 'Continuous Clean Energy Supply' }
      }
    ];

    const setSlide = (idx) => {
      this.currentHeroSlide = idx;
      slides.forEach((s, i) => {
        if (i === idx) s.classList.add('active');
        else s.classList.remove('active');
      });
      tabs.forEach((t, i) => {
        if (i === idx) t.classList.add('active');
        else t.classList.remove('active');
      });

      // Update telemetry text dynamically if elements exist
      const tData = telemetryData[idx];
      const topTitle = document.querySelector('.hud-top-chip .hud-title');
      const topSub = document.querySelector('.hud-top-chip .hud-sub');
      const leftVal = document.querySelector('.hud-bottom-left .hud-val');
      const leftSub = document.querySelector('.hud-bottom-left .hud-sub');
      const rightVal = document.querySelector('.hud-bottom-right .hud-val');
      const rightSub = document.querySelector('.hud-bottom-right .hud-sub');

      if (topTitle && tData) {
        topTitle.textContent = tData.top.title;
        topSub.textContent = tData.top.sub;
        leftVal.textContent = tData.left.val;
        leftSub.textContent = tData.left.sub;
        rightVal.textContent = tData.right.val;
        rightSub.textContent = tData.right.sub;
      }
    };

    tabs.forEach((tab) => {
      tab.addEventListener('click', (e) => {
        const btn = e.target.closest('.showcase-tab');
        if (!btn) return;
        const idx = parseInt(btn.dataset.idx, 10);
        setSlide(idx);
        clearInterval(this.heroSlideTimer);
        this.heroSlideTimer = setInterval(() => {
          const next = (this.currentHeroSlide + 1) % slides.length;
          setSlide(next);
        }, 5500);
      });
    });

    this.heroSlideTimer = setInterval(() => {
      const next = (this.currentHeroSlide + 1) % slides.length;
      setSlide(next);
    }, 5500);
  },

  stopHeroCarousel() {
    if (this.heroSlideTimer) {
      clearInterval(this.heroSlideTimer);
      this.heroSlideTimer = null;
    }
  },

  renderLanding(container) {
    const langLabel = I18N.currentLang === 'en' ? 'AR' : 'EN';
    container.innerHTML = `
      <div style="min-height: 100vh; background-color: var(--bg-app);">
        <!-- Top Nav -->
        <header class="landing-header">
          <div class="landing-header-brand" style="cursor: pointer;" onclick="App.navigate('landing')">
            <img src="/assets/branding/plantiq-logo-light.png" alt="PlantIQ" class="site-brand-logo light-only">
            <img src="/assets/branding/plantiq-logo-dark.png" alt="PlantIQ" class="site-brand-logo dark-only">
          </div>
          <div class="landing-header-actions">
            <button class="landing-nav-link active" onclick="App.navigate('landing')">${I18N.currentLang === 'ar' ? 'الرئيسية' : 'Home'}</button>
            <button class="landing-nav-link" onclick="App.navigate('about')">${I18N.currentLang === 'ar' ? 'عن المشروع والنموذج' : 'About & Prototype'}</button>
            <button class="landing-theme-btn" onclick="App.toggleTheme(); App.renderLanding(document.getElementById('app-viewport'));" title="Toggle Theme">
              ${document.body.classList.contains('dark-mode') ? Icons.sun : Icons.moon}
            </button>
            <button class="landing-lang-btn" onclick="App.toggleLandingLanguage()" title="Switch Language">${langLabel}</button>
            <button class="btn btn-secondary landing-nav-btn" onclick="App.navigate('login')" data-i18n="sign_in">${I18N.t('sign_in')}</button>
            <button class="btn btn-primary landing-nav-btn" onclick="App.navigate('register')" data-i18n="get_started">${I18N.t('get_started')}</button>
          </div>
        </header>

        <!-- Next-Gen Split-Hero Section: Content + Crisp AgTech Showcase -->
        <section class="landing-hero-split">
          <!-- Ambient Radial Glows (Emerald & Lavender) -->
          <div class="hero-ambient-glow glow-emerald"></div>
          <div class="hero-ambient-glow glow-lavender"></div>

          <div class="hero-split-container">
            <!-- Content Column -->
            <div class="hero-split-content">
              <!-- Dual Gradient Badge Pill -->
              <div class="hero-badge-pill-gradient">
                <span class="hud-pulse-dot"></span>
                <span data-i18n="landing_badge">${I18N.t('landing_badge')}</span>
              </div>

              <!-- Main Headline with Emerald to Lavender Gradient -->
              <h1 class="hero-split-title">
                <span data-i18n="landing_title">${I18N.t('landing_title')}</span>
                <span class="hero-title-gradient">PlantIQ</span>
              </h1>

              <!-- Persuasive High-Contrast Description -->
              <p class="hero-split-desc" data-i18n="landing_desc">
                ${I18N.t('landing_desc')}
              </p>

              <!-- Dual Action Buttons -->
              <div class="hero-split-actions">
                <button class="btn-hero-primary-glow" onclick="App.navigate('dashboard')" data-i18n="landing_cta_dash">
                  ${Icons.dashboard} <span>${I18N.t('landing_cta_dash')}</span> <span class="btn-cta-arrow">→</span>
                </button>
                <button class="btn-hero-secondary-lavender" onclick="App.navigate('about')" data-i18n="nav_about">
                  ${Icons.award} <span>${I18N.t('nav_about')}</span>
                </button>
              </div>

              <!-- Frosted Glass Unified Metrics Ribbon -->
              <div class="hero-metrics-glass-card">
                <div class="metric-glass-col">
                  <div class="metric-glass-number emerald">98%</div>
                  <div class="metric-glass-label" data-i18n="stat_accuracy">${I18N.t('stat_accuracy')}</div>
                </div>
                <div class="metric-glass-divider"></div>
                <div class="metric-glass-col">
                  <div class="metric-glass-number lavender">24/7</div>
                  <div class="metric-glass-label" data-i18n="stat_monitoring">${I18N.t('stat_monitoring')}</div>
                </div>
                <div class="metric-glass-divider"></div>
                <div class="metric-glass-col">
                  <div class="metric-glass-number sage">50+</div>
                  <div class="metric-glass-label" data-i18n="stat_diseases">${I18N.t('stat_diseases')}</div>
                </div>
              </div>
            </div>

            <!-- Visual Showcase Column: Pure Crystal-Clear Imagery (No Text Overlays) -->
            <div class="hero-split-visual">
              <div class="showcase-frame">
                <!-- Clean Unblocked Images -->
                <div class="showcase-carousel">
                  <div class="showcase-slide active" data-slide="0">
                    <img src="/assets/scenery/farm_hero_iot.jpg" alt="PlantIQ IoT Station">
                  </div>
                  <div class="showcase-slide" data-slide="1">
                    <img src="/assets/website_images/PlantIQ-leaf-detection.jpg" alt="Foliar AI Leaf Diagnosis">
                  </div>
                  <div class="showcase-slide" data-slide="2">
                    <img src="/assets/website_images/PlantIQ-field-monitor.jpg" alt="IoT Field Sentinel Station">
                  </div>
                  <div class="showcase-slide" data-slide="3">
                    <img src="/assets/website_images/PlantIQ-dashboard-view.jpg" alt="Real-time Soil & Telemetry Analytics">
                  </div>
                </div>

                <!-- Clean, Elegant Minimal Switcher Tabs (Zero Obscuring Text Cards) -->
                <div class="showcase-nav-pills">
                  <button class="showcase-tab active" data-idx="0" title="IoT Station">
                    <span class="tab-indicator"></span> ${Icons.devices} <span>${I18N.currentLang === 'ar' ? 'محطة الحقل' : 'IoT Station'}</span>
                  </button>
                  <button class="showcase-tab" data-idx="1" title="Foliar AI">
                    <span class="tab-indicator"></span> ${Icons.leaf} <span>${I18N.currentLang === 'ar' ? 'فحص الأوراق' : 'Foliar AI'}</span>
                  </button>
                  <button class="showcase-tab" data-idx="2" title="Field Monitor">
                    <span class="tab-indicator"></span> ${Icons.sprout} <span>${I18N.currentLang === 'ar' ? 'مراقبة الحقل' : 'Field Monitor'}</span>
                  </button>
                  <button class="showcase-tab" data-idx="3" title="Sensor Analytics">
                    <span class="tab-indicator"></span> ${Icons.activity} <span>${I18N.currentLang === 'ar' ? 'التحليلات' : 'Analytics'}</span>
                  </button>
                </div>
              </div>
            </div>
          </div>
        </section>

        <!-- Features Section -->
        <section id="features-section" class="landing-section-features">
          <div class="landing-section-header">
            <h2 class="landing-section-title" data-i18n="features_heading">${I18N.t('features_heading')}</h2>
            <p class="landing-section-sub" data-i18n="features_sub">${I18N.t('features_sub')}</p>
          </div>

          <div class="landing-features-grid">
            <div class="card landing-feature-card">
              <div class="kpi-icon-pill green">${Icons.soil}</div>
              <h3 class="feature-card-title" data-i18n="feat_soil_title">${I18N.t('feat_soil_title')}</h3>
              <p class="feature-card-desc" data-i18n="feat_soil_desc">${I18N.t('feat_soil_desc')}</p>
            </div>
            <div class="card landing-feature-card">
              <div class="kpi-icon-pill lavender">${Icons.plantHealth}</div>
              <h3 class="feature-card-title" data-i18n="feat_disease_title">${I18N.t('feat_disease_title')}</h3>
              <p class="feature-card-desc" data-i18n="feat_disease_desc">${I18N.t('feat_disease_desc')}</p>
            </div>
            <div class="card landing-feature-card">
              <div class="kpi-icon-pill red">${Icons.pest}</div>
              <h3 class="feature-card-title" data-i18n="feat_pest_title">${I18N.t('feat_pest_title')}</h3>
              <p class="feature-card-desc" data-i18n="feat_pest_desc">${I18N.t('feat_pest_desc')}</p>
            </div>
            <div class="card landing-feature-card">
              <div class="kpi-icon-pill blue">${Icons.dashboard}</div>
              <h3 class="feature-card-title" data-i18n="feat_dash_title">${I18N.t('feat_dash_title')}</h3>
              <p class="feature-card-desc" data-i18n="feat_dash_desc">${I18N.t('feat_dash_desc')}</p>
            </div>
          </div>
        </section>

        <!-- Physical Prototype & Field Verification Section -->
        <section class="landing-section-prototype" id="prototype-section">
          <div class="landing-section-header">
            <div class="hero-badge-pill-gradient" style="margin-inline: auto; margin-bottom: 12px; display: inline-flex;">
              <span class="hud-pulse-dot"></span>
              <span>${I18N.currentLang === 'ar' ? 'التحقق الميداني والنموذج الأولي • جامعة جازان' : 'Physical Prototype & Field Verification • Jazan Univ'}</span>
            </div>
            <h2 class="landing-section-title">${I18N.currentLang === 'ar' ? 'النموذج الأولي والتحقق الميداني لمنظومة PlantIQ' : 'Physical Prototype & Field Verification'}</h2>
            <p class="landing-section-sub">${I18N.currentLang === 'ar' ? 'تصميم روبوت وجهاز قياس زراعي متكامل يجمع بين مستشعرات التربة وكاميرا الذكاء الاصطناعي لدعم المزارعين في منطقة جازان.' : 'Engineered physical hardware integrating IoT soil telemetry and optical AI crop diagnostics.'}</p>
          </div>

          <div class="prototype-showcase-grid">
            <!-- Prototype Field Verification Card -->
            <div class="prototype-card featured-card">
              <div class="prototype-card-img-wrap">
                <img src="/assets/prototype/jada30_stage_presentation.jpg" alt="PlantIQ Prototype Field Demonstration" class="prototype-card-img">
                <div class="prototype-badge-overlay">
                  <span class="proto-tag jada-tag">${I18N.currentLang === 'ar' ? 'التحقق الميداني • جامعة جازان' : 'Field Demonstration • Jazan Univ'}</span>
                </div>
              </div>
              <div class="prototype-card-body">
                <div class="proto-card-subtitle">${I18N.currentLang === 'ar' ? 'عرض فكرة المشروع والتحقق الميداني' : 'Project Demonstration & Field Verification'}</div>
                <h3 class="proto-card-title">${I18N.currentLang === 'ar' ? 'العرض الميداني واختبار المنظومة' : 'Field Demonstration & System Testing'}</h3>
                <p class="proto-card-desc">
                  ${I18N.currentLang === 'ar' ? 'استعراض روبوت وجهاز قياس زراعي متكامل لتسهيل مراقبة صحة النباتات والكشف المبكر عن الآفات ورطوبة التربة لمزارعي منطقة جازان.' : 'Demonstration of the integrated agricultural robot and IoT measurement station to empower local farmers with disease detection, telemetry, and automated crop protection.'}
                </p>
                <div class="proto-highlights-list">
                  <span class="proto-pill">${Icons.graduationCap} <span>${I18N.currentLang === 'ar' ? 'جامعة جازان' : 'Jazan University'}</span></span>
                  <span class="proto-pill">${Icons.mapPin} <span>${I18N.currentLang === 'ar' ? 'جازان الفل' : 'Jazan Region'}</span></span>
                  <span class="proto-pill">${Icons.sprout} <span>${I18N.currentLang === 'ar' ? 'ابتكار زراعي متكامل' : 'Smart Agritech'}</span></span>
                </div>
              </div>
            </div>

            <!-- Dual Hardware Node Card -->
            <div class="prototype-card">
              <div class="prototype-card-img-wrap">
                <img src="/assets/prototype/plantiq_device_unit.jpg" alt="PlantIQ Hardware Unit" class="prototype-card-img">
                <div class="prototype-badge-overlay">
                  <span class="proto-tag hardware-tag">Arduino • Camera • PIR Sensor</span>
                </div>
              </div>
              <div class="prototype-card-body">
                <div class="proto-card-subtitle">${I18N.currentLang === 'ar' ? 'المكونات الصلبة الفعلية' : 'Physical Hardware Architecture'}</div>
                <h3 class="proto-card-title">${I18N.currentLang === 'ar' ? 'العقدة الذكية (الوجهان الأمامي والخلفي)' : 'Dual-View Hardware Node'}</h3>
                <p class="proto-card-desc">
                  ${I18N.currentLang === 'ar' ? 'تجمع بين وحدة المعالجة المركزية، كاميرا فحص الأوراق، شاشة رقمية دائرية، مجس استشعار رطوبة التربة، مستشعر حركة PIR، ورادع صوتي ذكي.' : 'Engineered IoT station featuring Arduino core, optical disease camera, circular HUD display, dual-prong soil probe, and PIR motion sensor.'}
                </p>
                <div class="proto-highlights-list">
                  <span class="proto-pill">${Icons.zap} <span>Arduino</span></span>
                  <span class="proto-pill">${Icons.camera} <span>Keyestudio Camera</span></span>
                  <span class="proto-pill">${Icons.shield} <span>PIR Motion</span></span>
                </div>
              </div>
            </div>

            <!-- Real Soil Calibration Card -->
            <div class="prototype-card">
              <div class="prototype-card-img-wrap">
                <img src="/assets/prototype/proto_soil_test.jpg" alt="Soil Moisture Calibration Test" class="prototype-card-img">
                <div class="prototype-badge-overlay">
                  <span class="proto-tag test-tag">${I18N.currentLang === 'ar' ? 'معايرة حية • قراءات فورية' : 'Live Calibration • Real-time'}</span>
                </div>
              </div>
              <div class="prototype-card-body">
                <div class="proto-card-subtitle">${I18N.currentLang === 'ar' ? 'المعايرة المعملية الحية' : 'Live Empirical Validation'}</div>
                <h3 class="proto-card-title">${I18N.currentLang === 'ar' ? 'اختبار ومعايرة عينات التربة الحية' : 'Soil Telemetry Calibration'}</h3>
                <p class="proto-card-desc">
                  ${I18N.currentLang === 'ar' ? 'اختبار دقيق لقراءات مجسات التربة في عينات متباينة (رطبة وجافة)، مع ظهور فوري للبيانات على شاشة الجهاز المدمجة وتزامنها مع المنصة.' : 'Rigorous laboratory calibration across distinct soil moisture gradients with instant on-board display readouts and real-time cloud sync.'}
                </p>
                <div class="proto-highlights-list">
                  <span class="proto-pill">${Icons.droplet} <span>Soil Moisture</span></span>
                  <span class="proto-pill">${Icons.monitor} <span>OLED HUD</span></span>
                  <span class="proto-pill">${Icons.ledStatus} <span>Status LEDs</span></span>
                </div>
              </div>
            </div>
          </div>

          <div style="text-align: center; margin-top: 36px;">
            <button class="btn-landing-prototype-cta" onclick="App.navigate('about')">
              ${Icons.award} <span style="margin-inline: 8px;">${I18N.currentLang === 'ar' ? 'استعراض التفاصيل الهندسية والأكاديمية للمشروع' : 'Explore Complete Hardware Specs & Story'}</span> →
            </button>
          </div>
        </section>

        <!-- Architecture 3-Layer Workflow -->
        <section class="landing-section-how">
          <div style="max-width: 1100px; margin-inline: auto; text-align: center;">
            <div class="landing-section-header">
              <h2 class="landing-section-title" data-i18n="how_heading">${I18N.t('how_heading')}</h2>
              <p class="landing-section-sub" data-i18n="how_sub">${I18N.t('how_sub')}</p>
            </div>

            <div class="landing-how-grid">
              <div class="card landing-how-card">
                <div class="kpi-icon-pill green">${Icons.devices}</div>
                <h4 class="how-card-title" data-i18n="step1_title">${I18N.t('step1_title')}</h4>
                <p class="how-card-desc" data-i18n="step1_desc">${I18N.t('step1_desc')}</p>
              </div>
              <div class="card landing-how-card">
                <div class="kpi-icon-pill amber">${Icons.activity}</div>
                <h4 class="how-card-title" data-i18n="step2_title">${I18N.t('step2_title')}</h4>
                <p class="how-card-desc" data-i18n="step2_desc">${I18N.t('step2_desc')}</p>
              </div>
              <div class="card landing-how-card landing-how-card-wide">
                <div class="kpi-icon-pill blue">${Icons.alerts}</div>
                <h4 class="how-card-title" data-i18n="step3_title">${I18N.t('step3_title')}</h4>
                <p class="how-card-desc" data-i18n="step3_desc">${I18N.t('step3_desc')}</p>
              </div>
            </div>
          </div>
        </section>

        <!-- Academic Footer -->
        <footer class="landing-footer">
          <div>© 2025–2026 PlantIQ – Jazan University • College of Engineering & Computer Sciences • Dept of Information Technology</div>
          <div style="margin-top: 6px;">Supervised by Dr. Ala Ibrahim Alsuri • Graduation Project Team 2486</div>
        </footer>
      </div>
    `;
  },

  // -------------------------------------------------------------
  // ABOUT & PHYSICAL PROTOTYPE SCREEN
  // -------------------------------------------------------------
  renderAbout(container) {
    const isAr = I18N.currentLang === 'ar';
    const langLabel = isAr ? 'EN' : 'AR';
    container.innerHTML = `
      <div style="min-height: 100vh; background-color: var(--bg-app);">
        <!-- Top Nav -->
        <header class="landing-header">
          <div class="landing-header-brand" style="cursor: pointer;" onclick="App.navigate('landing')">
            <img src="/assets/branding/plantiq-logo-light.png" alt="PlantIQ" class="site-brand-logo light-only">
            <img src="/assets/branding/plantiq-logo-dark.png" alt="PlantIQ" class="site-brand-logo dark-only">
          </div>
          <div class="landing-header-actions">
            <button class="landing-nav-link" onclick="App.navigate('landing')">${isAr ? 'الرئيسية' : 'Home'}</button>
            <button class="landing-nav-link active" onclick="App.navigate('about')">${isAr ? 'عن المشروع والنموذج' : 'About & Prototype'}</button>
            <button class="landing-theme-btn" onclick="App.toggleTheme(); App.renderAbout(document.getElementById('app-viewport'));" title="Toggle Theme">
              ${document.body.classList.contains('dark-mode') ? Icons.sun : Icons.moon}
            </button>
            <button class="landing-lang-btn" onclick="App.toggleLandingLanguage()" title="Switch Language">${langLabel}</button>
            <button class="btn btn-secondary landing-nav-btn" onclick="App.navigate('login')" data-i18n="sign_in">${I18N.t('sign_in')}</button>
            <button class="btn btn-primary landing-nav-btn" onclick="App.navigate('register')" data-i18n="get_started">${I18N.t('get_started')}</button>
          </div>
        </header>

        <div class="about-page-wrapper">
          <!-- Top Banner Header -->
        <div class="about-hero-card">
          <div class="about-hero-glow glow-emerald"></div>
          <div class="about-hero-glow glow-lavender"></div>
          
          <div class="about-hero-header">
            <div class="hero-badge-pill-gradient" style="margin-bottom: 12px; display: inline-flex;">
              <span class="hud-pulse-dot"></span>
              <span>${isAr ? 'جامعة جازان • كلية علوم الحاسب • مشروع التخرج 2486' : 'Jazan University • CCIS • Project 2486'}</span>
            </div>
            <h1 class="about-hero-title">
              <span>${isAr ? 'منظومة الزراعة الذكية والنموذج الفعلي' : 'Smart Agriculture System & Physical Prototype'}</span>
              <span class="hero-title-gradient">PlantIQ</span>
            </h1>
            <p class="about-hero-sub">
              ${isAr 
                ? 'من الابتكار الهندسي وتطوير النماذج الأولية إلى التحقق الميداني والمعايرة الحية لأجهزة الاستشعار الزراعي الذكي في منطقة جازان.' 
                : 'From cyber-physical hardware engineering to empirical soil telemetry calibration and live field validation across Jazan farms.'}
            </p>
            <div class="about-hero-actions">
              <button class="btn btn-primary" onclick="App.navigate('dashboard')" style="padding: 10px 24px; border-radius: 9999px;">
                ${Icons.dashboard} <span style="margin-inline: 6px;">${isAr ? 'لوحة التحكم الحية' : 'Open Dashboard'}</span>
              </button>
              <button class="btn btn-secondary" onclick="App.navigate('landing')" style="padding: 10px 24px; border-radius: 9999px;">
                ${Icons.leaf} <span style="margin-inline: 6px;">${isAr ? 'الصفحة الرئيسية' : 'Landing Page'}</span>
              </button>
            </div>
          </div>
        </div>

        <!-- 1. فكرة المشروع والمشكلة المعالجة (Concept & Problem Statement) -->
        <div class="about-card" id="about-concept-section">
          <div class="proto-tag" style="background: rgba(133, 112, 159, 0.12); color: #85709F; border-color: rgba(133, 112, 159, 0.3);">
            ${isAr ? '1. فكرة المشروع والمشكلة المعالجة' : '1. Project Concept & Problem Statement'}
          </div>
          <h2 class="about-section-heading" style="margin-top: 8px;">
            ${isAr ? 'فكرة المنظومة وتحديات الزراعة التقليدية' : 'System Concept & Traditional Agriculture Challenges'}
          </h2>
          <p class="about-p">
            ${isAr 
              ? 'تواجه الممارسات الزراعية التقليدية تحديات جسيمة تستنزف الوقت والجهد وتؤثر على وفرة المحاصيل وجودتها. ومن هنا انطلقت فكرة منظومة <strong>PLANTIQ</strong> كحل ابتكاري متكامل يدمج تقنيات إنترنت الأشياء والذكاء الاصطناعي لمعالجة التحديات الرئيسية:' 
              : 'Traditional agricultural practices face critical challenges that exhaust resources and diminish crop yield. <strong>PLANTIQ</strong> was engineered as an innovative cyber-physical agritech solution merging IoT and Artificial Intelligence to overcome core challenges:'}
          </p>

          <!-- 5 Challenge Cards Grid -->
          <div class="about-challenges-grid">
            <div class="challenge-item-card">
              <div class="challenge-icon-box" style="background: rgba(239, 68, 68, 0.12); color: #EF4444;">${Icons.alertTriangle}</div>
              <div class="challenge-text">
                <strong>${isAr ? 'مراقبة ميدانية محدودة ومجهدة' : 'Limited Field Monitoring'}</strong>
                <p>${isAr ? 'المتابعة الميدانية اليدوية المستمرة للحقول تتطلب وقتاً طويلاً وجهداً وتكاليف عمالة باهظة.' : 'Continuous manual observation demands extensive time, physical effort, and costly labor.'}</p>
              </div>
            </div>

            <div class="challenge-item-card">
              <div class="challenge-icon-box" style="background: rgba(245, 158, 11, 0.12); color: #F59E0B;">${Icons.pest}</div>
              <div class="challenge-text">
                <strong>${isAr ? 'تلف المحاصيل بالطيور والحيوانات' : 'Crop Damage by Wildlife'}</strong>
                <p>${isAr ? 'هجوم الطيور والحيوانات الضارة يفسد الثمار والشتلات ويقلل من الإنتاجية الإجمالية للمزرعة.' : 'Approaching birds and pests directly damage harvests, drastically lowering overall farm yield.'}</p>
              </div>
            </div>

            <div class="challenge-item-card">
              <div class="challenge-icon-box" style="background: rgba(14, 165, 233, 0.12); color: #0EA5E9;">${Icons.soil}</div>
              <div class="challenge-text">
                <strong>${isAr ? 'جهل خصائص ونواقص التربة' : 'Unknown Soil Deficiencies & Suitability'}</strong>
                <p>${isAr ? 'غياب المعرفة الفورية بنوع التربة والعناصر الناقصة فيها وأي المحاصيل والفواكه تناسب زراعتها أو لا تناسبها.' : 'Lack of instant soil probe diagnostics to know nutrient deficits and which fruits or crops suit the soil.'}</p>
              </div>
            </div>

            <div class="challenge-item-card">
              <div class="challenge-icon-box" style="background: rgba(168, 85, 247, 0.12); color: #A855F7;">${Icons.plantHealth}</div>
              <div class="challenge-text">
                <strong>${isAr ? 'تأخر تشخيص أمراض النباتات' : 'Delayed Pathology Detection'}</strong>
                <p>${isAr ? 'صعوبة رصد الآفات والأمراض الورقية مبكراً بالعين المجردة يؤدي لتفشي العدوى وفقدان المحصول.' : 'Manual foliar inspection is late to detect early pathogens, causing uncontrolled contagion.'}</p>
              </div>
            </div>

            <div class="challenge-item-card">
              <div class="challenge-icon-box" style="background: rgba(100, 116, 139, 0.12); color: #64748B;">${Icons.devices}</div>
              <div class="challenge-text">
                <strong>${isAr ? 'غياب المتابعة المركزية عن بُعد' : 'Limited Remote Oversight'}</strong>
                <p>${isAr ? 'افتقار المزارع لنظام موحد يربط الحقل بهاتفه أو حاسوبه لمتابعة مزرعته أثناء غيابه.' : 'Absence of an integrated IoT cloud dashboard to monitor agricultural conditions remotely.'}</p>
              </div>
            </div>
          </div>

          <!-- Proposed System Concept Summary Box -->
          <div class="concept-solution-banner">
            <div class="concept-solution-badge">
              ${Icons.sparkles} <span>${isAr ? 'الحل المقترح من منظومة PlantIQ' : 'The PlantIQ Proposed Solution'}</span>
            </div>
            <p>
              ${isAr 
                ? 'تتكامل منظومة <strong>PLANTIQ</strong> من خلال جهاز حقلي ذكي يجمع ثلاث ركائز أساسية: <strong>رادع صوتي ترددي مخصص</strong> للطيور والحيوانات بترددات لا يسمعها البشر، <strong>ومقياس يُغرس في التربة</strong> لكشف نواقصها وعرض المحاصيل والفواكه المناسبة وغير المناسبة على شاشة الجهاز، <strong>وكاميرا ذكاء اصطناعي</strong> لتشخيص حالة النبتة وتقديم خطة علاجها المباشرة، مع رعاية خاصة لنبتة الخزامى السعودية.'
                : 'The <strong>PLANTIQ</strong> system integrates three core capabilities: a <strong>species-specific ultrasonic bird & animal deterrent</strong> (inaudible to humans), an <strong>inserted soil probe</strong> identifying nutrient deficits and displaying suitable vs. unsuitable crops on the device screen, and an <strong>AI plant health camera</strong> prescribing direct care steps.'}
            </p>
          </div>
        </div>

        <!-- 2. أهداف المشروع (Project Objectives) -->
        <div class="about-card" id="about-objectives-section">
          <div class="proto-tag" style="background: rgba(16, 185, 129, 0.12); color: #10B981; border-color: rgba(16, 185, 129, 0.3);">
            ${isAr ? '2. أهداف المشروع الاستراتيجية' : '2. Strategic Project Objectives'}
          </div>
          <h2 class="about-section-heading" style="margin-top: 8px;">
            ${isAr ? 'أهداف منظومة PlantIQ' : 'Core Objectives of PlantIQ'}
          </h2>
          <p class="about-p">
            ${isAr 
              ? 'تسعى المنظومة إلى تسخير حلول الثورة الصناعية الرابعة لخدمة القطاع الزراعي والاستدامة عبر 9 أهداف محورية:' 
              : 'PlantIQ is driven by 9 core engineering and operational objectives leveraging Industry 4.0 agritech innovations:'}
          </p>

          <div class="about-objectives-grid">
            <div class="objective-card">
              <div class="obj-number">01</div>
              <h5>${isAr ? 'تطوير جهاز زراعي ذكي متكامل' : 'Integrated IoT Smart Device'}</h5>
              <p>${isAr ? 'بناء وحدة مراقبة حقلية متكاملة العتاد منخفضة استهلاك الطاقة تجمع الحساسات والكاميرا والمعالج.' : 'Develop a self-contained low-power field station integrating sensing, edge compute, and imaging.'}</p>
            </div>

            <div class="objective-card">
              <div class="obj-number">02</div>
              <h5>${isAr ? 'الردع الصوتي الترددي المخصص للطيور' : 'Species-Specific Ultrasonic Deterrent'}</h5>
              <p>${isAr ? 'إصدار ترددات صوتية وفوق صوتية مخصصة لكل طائر أو حيوان (لا يسمعها البشر وتزعج الطيور كأصوات مفترساتها) لإبعادها فوراً دون كيماويات.' : 'Emit species-specific ultrasonic & predator frequencies inaudible to humans so birds and pests flee safely without chemicals.'}</p>
            </div>

            <div class="objective-card">
              <div class="obj-number">03</div>
              <h5>${isAr ? 'تحليل التربة وكشف النواقص بالمقياس' : 'Soil Probe Deficiency Analysis'}</h5>
              <p>${isAr ? 'غرس المقياس في التربة لتحديد نوعها وكشف أي نقص في عناصرها الغذائية (NPK) ودرجة الحموضة والأملاح.' : 'Insert the multi-sensor probe to classify soil type and pinpoint exact NPK nutrient and mineral deficiencies.'}</p>
            </div>

            <div class="objective-card">
              <div class="obj-number">04</div>
              <h5>${isAr ? 'تحديد المحاصيل المناسبة وغير المناسبة' : 'Suitable vs. Unsuitable Crop Matching'}</h5>
              <p>${isAr ? 'عرض فوري على شاشة الجهاز للمحاصيل والفواكه المناسبة للتربة (كالذرة والطماطم والتفاح والخزامى) وغير المناسبة (كالمانجو والريحان).' : 'Display on-screen which fruits/crops suit the measured soil (Corn, Tomato, Apple, Lavender) vs. unsuitable ones (Mango, Basil).'}</p>
            </div>

            <div class="objective-card">
              <div class="obj-number">05</div>
              <h5>${isAr ? 'كاميرا تشخيص النبتة ووصف العلاج' : 'AI Plant Camera & Care Prescription'}</h5>
              <p>${isAr ? 'تصوير النبتة لتشخيص الجفاف أو الأمراض وتحديد خطوات العلاج المباشرة (كتقليل التسميد، تغيير التربة، أو سقايتها لعدة أيام).' : 'Photograph plants to detect dehydration or disease and prescribe clear care actions (adjust fertilizer, refresh soil, or water for 3 days).'}</p>
            </div>

            <div class="objective-card">
              <div class="obj-number">06</div>
              <h5>${isAr ? 'مراقبة الأشعة فوق البنفسجية (UV)' : 'Ultraviolet (UV) Radiation Index'}</h5>
              <p>${isAr ? 'رصد ومراقبة مؤشر الأشعة الشمسية لحماية المحاصيل الحساسة من الإجهاد الضوئي والحراري.' : 'Monitor solar UV index in real time to prevent environmental photo-inhibition and heat stress.'}</p>
            </div>

            <div class="objective-card">
              <div class="obj-number">07</div>
              <h5>${isAr ? 'شاشة عرض ميدانية HUD سهلة للجميع' : 'Intuitive Local HUD Display'}</h5>
              <p>${isAr ? 'شاشة مدمجة بالجهاز تعرض القياسات والتشخيصات بوضوح لتناسب المزارعين من كافة الفئات العمرية.' : 'Provide an accessible local display presenting instant metrics tailored for all user demographics.'}</p>
            </div>

            <div class="objective-card">
              <div class="obj-number">08</div>
              <h5>${isAr ? 'منصة سحابية متقدمة للمتابعة عن بُعد' : 'Cloud Web Monitoring Platform'}</h5>
              <p>${isAr ? 'منظومة ويب متطورة تتيح إدارة الحقول والاطلاع على التقارير والتنبيهات المباشرة من أي مكان.' : 'Full-stack cloud dashboard providing live telemetry streams, instant alerts, and remote device control.'}</p>
            </div>

            <div class="objective-card">
              <div class="obj-number">09</div>
              <h5>${isAr ? 'وحدة رعاية متخصصة لنبتة الخزامى' : 'Dedicated Lavender Care Module'}</h5>
              <p>${isAr ? 'خوارزميات مخصصة للظروف المثالية لزراعة الخزامى السعودية مع دعم متكامل لمختلف المحاصيل.' : 'Dedicated agricultural knowledge base and threshold models for Saudi lavender alongside diverse crops.'}</p>
            </div>
          </div>
        </div>

        <!-- 3. المميزات الرئيسية للجهاز والمنظومة (Key Features) -->
        <div class="about-card" id="about-features-section">
          <div class="proto-tag" style="background: rgba(14, 165, 233, 0.12); color: #0EA5E9; border-color: rgba(14, 165, 233, 0.3);">
            ${isAr ? '3. مميزات العتاد والمنظومة الذكية' : '3. Key Hardware & System Features'}
          </div>
          <h2 class="about-section-heading" style="margin-top: 8px;">
            ${isAr ? 'أهم مميزات جهاز PlantIQ' : 'Core Features of PlantIQ Hardware & Platform'}
          </h2>
          <p class="about-p">
            ${isAr 
              ? 'يجمع جهاز PlantIQ بين القوة الهندسية وسهولة الاستخدام ليقدم حزمة متكاملة لأصحاب المزارع والمشاتل:' 
              : 'PlantIQ unites robust engineering with effortless accessibility, delivering a comprehensive suite for farms and plant growers:'}
          </p>

          <div class="jada-pillars-grid">
            <div class="pillar-box">
              <div class="pillar-icon">${Icons.shield}</div>
              <div>
                <strong>${isAr ? 'الردع الصوتي الترددي للطيور والحيوانات' : 'Ultrasonic Bird & Wildlife Deterrent'}</strong>
                <p>${isAr ? 'يصدر ترددات صوتية وفوق صوتية مخصصة لكل طائر أو حيوان (لا يسمعها البشر وتزعج الطيور كأصوات مفترساتها مثل أجهزة طرد الكلاب الترددية) لإبعادها فوراً دون أذى أو كيماويات.' : 'Emits species-specific ultrasonic & predator frequencies inaudible to humans (similar to ultrasonic dog repellents) so birds flee immediately.'}</p>
              </div>
            </div>

            <div class="pillar-box">
              <div class="pillar-icon">${Icons.soil}</div>
              <div>
                <strong>${isAr ? 'مقياس غرس التربة وتوافق المحاصيل' : 'Soil Probe & Crop Suitability Matcher'}</strong>
                <p>${isAr ? 'يُغرس في التربة فيكشف نواقصها ويعرض على شاشة الجهاز ما يناسب زراعته فيها (مثل الذرة والطماطم والتفاح والخزامى) وما لا يناسبها (مثل المانجو والريحان).' : 'Inserted probe diagnoses soil deficits and displays on-screen suitable crops (Corn, Tomato, Apple, Lavender) vs. unsuitable crops (Mango, Basil).'}</p>
              </div>
            </div>

            <div class="pillar-box">
              <div class="pillar-icon">${Icons.camera}</div>
              <div>
                <strong>${isAr ? 'كاميرا تشخيص النبتة وخطة العلاج' : 'AI Plant Health Camera & Care'}</strong>
                <p>${isAr ? 'تصور النبتة لتشخيص الجفاف أو الأمراض بالذكاء الاصطناعي وتحدد طريقة العلاج بدقة (كتقليل التسميد، تغيير التربة، أو سقايتها لثلاثة أيام).' : 'Photographs plants to diagnose drought or blight via AI and prescribes direct care steps (reduce fertilizer, change soil, or water for 3 days).'}</p>
              </div>
            </div>

            <div class="pillar-box">
              <div class="pillar-icon">${Icons.sparkles}</div>
              <div>
                <strong>${isAr ? 'شاشة HUD سهلة لجميع الفئات العمرية' : 'All-Ages Accessible Interface'}</strong>
                <p>${isAr ? 'واجهة تفاعلية بسيطة وشاشة رقمية واضحة ومؤشرات LED تمكن أي مزارع أو هاوٍ من فهم حالة النبات والتربة دون تعقيد.' : 'Ergonomic display and intuitive visual indicators designed to be effortlessly operable by all ages.'}</p>
              </div>
            </div>

            <div class="pillar-box">
              <div class="pillar-icon">${Icons.sun}</div>
              <div>
                <strong>${isAr ? 'استشعار الأشعة فوق البنفسجية والبيئة' : 'UV & Environmental Intelligence'}</strong>
                <p>${isAr ? 'مستشعرات دقيقة لمراقبة درجات الحرارة والرطوبة النسبية ومستويات UV لضمان بيئة مثالية لنمو النباتات الحساسة كـ الخزامى.' : 'Real-time UV index and microclimate sensors optimizing growth environments for lavender.'}</p>
              </div>
            </div>

            <div class="pillar-box">
              <div class="pillar-icon">${Icons.dashboard}</div>
              <div>
                <strong>${isAr ? 'المنصة السحابية والتحكم عن بُعد' : 'Cloud Management Platform'}</strong>
                <p>${isAr ? 'بوابة ويب تفاعلية متزامنة لحظياً تتيح للمزارعين متابعة بيانات مزارعهم وتلقي التنبيهات الفورية من أي مكان.' : 'Comprehensive web suite offering real-time synchronization, historical telemetry, and crop management.'}</p>
              </div>
            </div>
          </div>
        </div>

        <!-- 4. مكونات وتصميم النموذج الأولي للجهاز الفعلي (Physical Hardware Prototype Architecture) -->
        <div class="about-card hardware-architecture-card" id="about-hardware-section">
          <div class="about-card-title-row">
            <div>
              <span class="proto-tag hardware-tag">${isAr ? '4. المواصفات الفنية للعتاد الفعلي' : '4. Physical Hardware Architecture'}</span>
              <h2 class="about-section-heading" style="margin-top: 6px;">
                ${isAr ? 'مكونات وتصميم النموذج الأولي للجهاز الفعلي' : 'Components & Design of Physical Prototype Device'}
              </h2>
            </div>
            <span class="badge badge-optimal" style="padding: 6px 14px; font-size: 0.85rem;">
              ${isAr ? 'جاهز للاختبار الميداني' : 'Field Calibrated & Tested'}
            </span>
          </div>
          <p class="about-p">
            ${isAr 
              ? 'صُممت العقدة الذكية (IoT Station) كوحدة متكاملة تجمع بين وحدة المعالجة، الحساسات الدقيقة، الكاميرا، شاشة العرض الميدانية، والرادع الصوتي في هيكل موحد خفيف الوزن قابل للتثبيت في الحقل.' 
              : 'The PlantIQ IoT Station is engineered as a self-contained node integrating processing, high-precision sensors, optical vision, local display, and acoustic deterrent in an ergonomic field enclosure.'}
          </p>

          <!-- Dual Photo Gallery -->
          <div class="hardware-photos-grid">
            <div class="hardware-photo-card">
              <div class="photo-frame">
                <img src="/assets/prototype/plantiq_device_unit.jpg" alt="PlantIQ Integrated Field Unit" class="hardware-img">
                <div class="photo-caption-pill">
                  ${isAr ? 'الوجهان الأمامي والخلفي: الكاميرا، المعالج، الشاشة، حساس الحركة' : 'Front & Rear Architecture: Camera, MCU, Display, PIR Sensor'}
                </div>
              </div>
              <div class="photo-info-box">
                <h4>${isAr ? 'التصميم المدمج ذو الوجهين' : 'Integrated Dual-View Architecture'}</h4>
                <p>${isAr ? 'الجانب الخلفي يضم كاميرا الفحص البصري وحجرة الطاقة، بينما يضم الجانب الأمامي الشاشة الدائرية ومستشعر PIR ومؤشرات الحالة ومجس التربة.' : 'Back view houses the optical pathology camera and power unit; front houses circular HUD, PIR sentinel, diagnostic LEDs, and dual moisture prongs.'}</p>
              </div>
            </div>

            <div class="hardware-photo-card">
              <div class="photo-frame">
                <img src="/assets/prototype/proto_soil_test.jpg" alt="Soil Calibration Chamber" class="hardware-img">
                <div class="photo-caption-pill">
                  ${isAr ? 'المعايرة المعملية الحية مع عينات تربة متباينة الرطوبة' : 'Live Laboratory Calibration in Multi-Chamber Soil Samples'}
                </div>
              </div>
              <div class="photo-info-box">
                <h4>${isAr ? 'معايرة مجسات التربة الحية' : 'Empirical Soil Moisture Calibration'}</h4>
                <p>${isAr ? 'اختبار دقيق لقراءات المجس الثنائي في عينات تربة مختلفة لمقارنة مستويات الرطوبة والتأكد من سرعة استجابة الشاشة واللوحة السحابية.' : 'Rigorous laboratory testing comparing soil moisture thresholds across calibrated sample beds with instant validation on the HUD display.'}</p>
              </div>
            </div>
          </div>

          <!-- Component Technical Breakdown Grid -->
          <div class="component-specs-grid">
            <div class="component-spec-item">
              <div class="spec-icon-box mcu">${Icons.cpu || Icons.devices}</div>
              <div>
                <h5>${isAr ? 'معالج Arduino المدمج' : 'Arduino Processing Core'}</h5>
                <p>${isAr ? 'لوحة تحكم دقيقة منخفضة الاستهلاك لإدارة استشعار البيانات ومعالجة إشارات الحساسات.' : 'Low-power microcontroller handling real-time sensor polling and edge actuation logic.'}</p>
              </div>
            </div>

            <div class="component-spec-item">
              <div class="spec-icon-box camera">${Icons.camera}</div>
              <div>
                <h5>${isAr ? 'كاميرا فحص الأوراق (Keyestudio)' : 'Keyestudio Optical Camera'}</h5>
                <p>${isAr ? 'كاميرا بصرية مدمجة لالتقاط صور دقيقة لأوراق المحاصيل وتحليلها عبر الذكاء الاصطناعي.' : 'Compact optical camera capturing high-resolution foliar pathology images for AI.'}</p>
              </div>
            </div>

            <div class="component-spec-item">
              <div class="spec-icon-box soil">${Icons.soil}</div>
              <div>
                <h5>${isAr ? 'مجس رطوبة التربة ثنائي الأقطاب' : 'Dual-Prong Soil Probe'}</h5>
                <p>${isAr ? 'أقطاب مقاومة للتآكل تقيس النسبة المئوية لرطوبة التربة بدقة متناهية.' : 'Corrosion-resistant dual prongs measuring dielectric soil permittivity and moisture percentage.'}</p>
              </div>
            </div>

            <div class="component-spec-item">
              <div class="spec-icon-box pir">${Icons.activity}</div>
              <div>
                <h5>${isAr ? 'مستشعر الحركة بالأشعة تحت الحمراء (PIR)' : 'PIR Motion Sentinel'}</h5>
                <p>${isAr ? 'رصد اقتراب الحيوانات والآفات الليلية ضمن زاوية تغطية واسعة في الحقل.' : 'Passive infrared motion detector monitoring crop perimeter for wildlife and nocturnal pests.'}</p>
              </div>
            </div>

            <div class="component-spec-item">
              <div class="spec-icon-box buzzer">${Icons.speaker}</div>
              <div>
                <h5>${isAr ? 'الرادع الصوتي الذكي (Acoustic Buzzer)' : 'Acoustic Pest Deterrent'}</h5>
                <p>${isAr ? 'مكبر صوتي ينبعث منه ترددات ذبذبية تشتت الآفات وتمنع تلف المحاصيل بدون مواد سامة.' : 'Emits targeted acoustic frequencies to safely deter destructive pests without chemicals.'}</p>
              </div>
            </div>

            <div class="component-spec-item">
              <div class="spec-icon-box display">${Icons.sparkles}</div>
              <div>
                <h5>${isAr ? 'شاشة العرض الدائرية ومؤشرات LED' : 'Circular Field HUD & LEDs'}</h5>
                <p>${isAr ? 'شاشة رقمية دائرية مع مؤشرات ضوئية (أحمر/أخضر) لعرض حالة المحصول فورياً للمزارع.' : 'On-board circular display and dual status LEDs providing instant local diagnostics.'}</p>
              </div>
            </div>
          </div>
        </div>

        <!-- 5. الجوائز، التكريمات، والاعتماد الأكاديمي (Awards, Recognitions & Academic Endorsement) -->
        <div class="about-card" id="about-awards-section">
          <div class="proto-tag" style="background: rgba(245, 158, 11, 0.12); color: #D97706; border-color: rgba(245, 158, 11, 0.3);">
            ${isAr ? '5. الجوائز والاعتراف بالابتكار والاعتماد الأكاديمي' : '5. Awards, Innovation Honors & Academic Accreditation'}
          </div>
          <h2 class="about-section-heading" style="margin-top: 8px;">
            ${isAr ? 'الجوائز والتكريم والاعتماد الأكاديمي' : 'Awards, Innovation Honors & Academic Accreditation'}
          </h2>
          <p class="about-p">
            ${isAr 
              ? 'حصد مشروع PLANTIQ تقديراً واسعاً على المستوى الميداني وريادة الأعمال، وتوج بالاعتماد الرسمي كمشروع تخرج نوعي رائد في جامعة جازان:' 
              : 'PLANTIQ has received significant honors and institutional recognition across agritech innovation accelerators and academic committees:'}
          </p>

          <div class="about-awards-grid">
            <div class="award-card">
              <div class="award-icon-box">${Icons.award}</div>
              <div class="award-content">
                <span class="award-badge">${isAr ? 'ريادة الأعمال والابتكار' : 'Innovation & Entrepreneurship'}</span>
                <h4>${isAr ? 'الاحتضان والتكريم في جادة 30 (Jada 30)' : 'Jada 30 Innovation Showcase Recognition'}</h4>
                <p>${isAr ? 'تم استعراض واختيار نموذج PlantIQ ضمن أبرز المشاريع الابتكارية في جادة 30، تقديراً لجدوى الحل الهندسي الميداني وقدرته على دعم المزارعين وحماية المحاصيل.' : 'Selected and honored at Jada 30 Innovation Hub for engineering excellence and impactful field validation serving local farms.'}</p>
              </div>
            </div>

            <div class="award-card">
              <div class="award-icon-box" style="background: rgba(16, 185, 129, 0.15); color: #10B981;">${Icons.leaf}</div>
              <div class="award-content">
                <span class="award-badge" style="background: rgba(16, 185, 129, 0.1); color: #10B981;">${isAr ? 'الاستدامة والأمن الغذائي' : 'National Sustainability'}</span>
                <h4>${isAr ? 'مواءمة مستهدفات رؤية المملكة 2030 والسعودية الخضراء' : 'Saudi Vision 2030 & Green Initiative Alignment'}</h4>
                <p>${isAr ? 'المساهمة في حماية المحاصيل طبيعياً بدون مبيدات كيميائية، ورفع جودة الإنتاج الزراعي عبر اختيار المحصول الأنسب لكل تربة، والعناية بنبتة الخزامى السعودية العطرية.' : 'Contributing to chemical-free crop protection, soil-matched crop selection, and the preservation of native Saudi lavender.'}</p>
              </div>
            </div>
          </div>

          <!-- Academic Endorsement Banner -->
          <div class="academic-endorsement-banner" style="margin-top: 24px; padding: 24px; background: var(--bg-hover, rgba(0,0,0,0.02)); border: 1px solid var(--border-color); border-radius: 14px;">
            <div class="academic-grid">
              <div class="academic-badge-col">
                <div class="univ-logo-box">
                  <img src="/assets/branding/jazan_university_logo.png" alt="جامعة جازان - Jazan University" class="univ-official-logo">
                </div>
              </div>
              <div class="academic-details-col">
                <span class="proto-tag jada-tag">${isAr ? 'الاعتماد الأكاديمي الرسمي' : 'Official Academic Accreditation'}</span>
                <h3 style="font-size: 1.25rem; font-weight: 800; margin-top: 6px; margin-bottom: 6px;">
                  ${isAr ? 'جامعة جازان – كلية علوم الحاسب وتقنية المعلومات' : 'Jazan University – College of Computer Science & Information Technology'}
                </h3>
                <div style="font-weight: 700; color: var(--primary); font-size: 0.95rem; margin-bottom: 8px;">
                  ${isAr ? 'قسم تقنية المعلومات • مشروع التخرج رقم 2486 (1446-1447هـ / 2025-2026م)' : 'Department of Information Technology • Graduation Project 2486 (2025–2026)'}
                </div>
                <p class="about-p" style="margin-bottom: 14px;">
                  ${isAr 
                    ? 'مشروع تخرج نوعي يجمع بين الحوسبة الفيزيائية والذكاء الاصطناعي وإنترنت الأشياء لدعم القطاع الزراعي الوطني، بإشراف الأستاذ المشارك الدكتور علاء إبراهيم السوري.' 
                    : 'An exemplar capstone initiative merging cyber-physical systems, AI, and IoT for sustainable agriculture, supervised by Assoc. Prof. Dr. Ala Ibrahim Alsuri.'}
                </p>
                <div class="credits-meta-row">
                  <div class="meta-item">
                    <span class="meta-label">${isAr ? 'المشرف الأكاديمي:' : 'Academic Supervisor:'}</span>
                    <strong class="meta-val">${isAr ? 'د. علاء إبراهيم السوري' : 'Dr. Ala Ibrahim Alsuri'}</strong>
                  </div>
                  <div class="meta-item">
                    <span class="meta-label">${isAr ? 'فريق العمل:' : 'Project Team:'}</span>
                    <strong class="meta-val">${isAr ? 'فريق مشروع التخرج 2486 (يارا غازي وزملاؤها)' : 'Graduation Team 2486 (Yara Ghazi & Team)'}</strong>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 6. البحث الميداني والتحقق الواقعي في جادة 30 (آخر شي - Field Research at Jada 30) -->
        <div class="about-card jada-spotlight-card" id="about-field-research-section">
          <div class="about-card-title-row" style="margin-bottom: 20px;">
            <div>
              <span class="proto-tag jada-tag">${isAr ? '6. البحث الميداني والتحقق الفعلي' : '6. Field Research & Empirical Testing'}</span>
              <h2 class="about-section-heading" style="margin-top: 6px;">
                ${isAr ? 'العرض الميداني واختبار المنظومة في جادة 30' : 'Field Research & System Demonstration at Jada 30'}
              </h2>
            </div>
            <span class="badge badge-optimal" style="padding: 6px 14px; font-size: 0.85rem;">
              ${isAr ? 'تحقق ميداني واقعي' : 'Live Field Validated'}
            </span>
          </div>

          <div class="jada-spotlight-grid">
            <div class="jada-img-container">
              <img src="/assets/prototype/jada30_stage_presentation.jpg" alt="Field Prototype Demonstration" class="jada-stage-img">
              <div class="jada-img-badge">
                <span style="display: inline-flex; align-items: center; gap: 6px;">${Icons.sprout} <span>${isAr ? 'العرض الميداني واختبار المنظومة' : 'Field Demonstration & System Testing'}</span></span>
              </div>
            </div>
            <div class="jada-content-col">
              <blockquote class="jada-quote">
                "${isAr 
                  ? 'منظومة زراعية ذكية متكاملة ومصممة لتناسب جميع الفئات العمرية، تجمع بين الذكاء الاصطناعي ورعاية نبتة الخزامى السعودية' 
                  : 'An integrated smart agritech system accessible to all age groups, combining AI precision and specialized Saudi lavender care.'}"
              </blockquote>
              <p class="about-p">
                ${isAr 
                  ? 'استعرض فريق مشروع PlantIQ النموذج الميداني الأولي للروبوت ومحطة الاستشعار المتكاملة أمام المزارعين والخبراء والمحكمين في جادة 30 بجازان، حيث خضع النظام لاختبارات دقيقة لمعايرة المستشعرات الحية، الرؤية الحاسوبية، والرادع الصوتي على محاصيل حقيقية لدعم المزارعين في المنطقة.' 
                  : 'The PlantIQ team demonstrated the live physical robot and integrated sensing hardware before farmers and evaluators at Jada 30 in Jazan, rigorously validating sensor telemetry, computer vision foliar diagnostics, and acoustic deterrence on actual crops.'}
              </p>

              <div class="jada-age-highlight" style="margin-top: 18px; padding: 12px 18px; background: rgba(16, 185, 129, 0.08); border: 1.5px solid rgba(16, 185, 129, 0.35); border-radius: 12px; display: flex; align-items: center; gap: 10px;">
                <span style="display: inline-flex; align-items: center; justify-content: center; width: 32px; height: 32px; border-radius: 50%; background: #10B981; color: #fff; flex-shrink: 0;">${Icons.users}</span>
                <span style="font-weight: 700; font-size: 0.92rem; color: var(--text-color);">
                  ${isAr ? 'الجهاز سهل الاستخدام ومصمم ليناسب جميع الفئات العمرية' : 'The device is intuitive, user-friendly, and designed for all age groups'}
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Academic Footer -->
      <footer class="landing-footer">
        <div>© 2025–2026 PlantIQ – Jazan University • College of Engineering & Computer Sciences • Dept of Information Technology</div>
        <div style="margin-top: 6px;">Supervised by Dr. Ala Ibrahim Alsuri • Graduation Project Team 2486</div>
      </footer>
    </div>
    `;
  },

  // -------------------------------------------------------------
  // SCREEN 2: LOGIN PAGE (Creative AgTech Glass Studio)
  // -------------------------------------------------------------
  renderLogin(container) {
    const isAr = I18N.currentLang === 'ar';
    const langLabel = isAr ? 'EN' : 'AR';
    container.innerHTML = `
      <div class="auth-creative-wrapper">
        <div class="auth-ambient-glow glow-emerald" style="width: 480px; height: 480px; bottom: -60px; right: -60px; background: rgba(16, 185, 129, 0.15);"></div>
        <div class="auth-ambient-glow glow-lavender" style="width: 520px; height: 520px; top: -80px; left: -80px; background: rgba(200, 182, 226, 0.22);"></div>



        <!-- Central Glass Studio Card -->
        <div class="auth-studio-card">
          <!-- Form Panel (Interactive Workspace) -->
          <div class="auth-studio-form-panel">
            <div class="auth-form-inner">
              <!-- Mobile-Only Centered Brand Header -->
              <a href="#/landing" class="auth-brand-header" onclick="App.navigate('landing'); return false;" role="button" title="${isAr ? 'العودة للرئيسية' : 'Back to Home'}">
                <img src="/assets/branding/plantiq-logo-light.png" alt="PlantIQ" class="site-brand-logo light-only">
                <img src="/assets/branding/plantiq-logo-dark.png" alt="PlantIQ" class="site-brand-logo dark-only">
              </a>

              <div class="auth-header-pill">
                <span class="hud-pulse-dot"></span>
                <span>${isAr ? 'بوابة الوصول الآمن للمزارع' : 'Secure Agricultural Access'}</span>
              </div>

              <h2 class="auth-creative-title">${isAr ? 'مرحباً بعودتك' : 'Welcome Back'}</h2>
              <p class="auth-creative-sub">
                ${isAr ? 'سجّل دخولك للوصول إلى بيانات محطة الحقل الحية وتشخيصات الذكاء الاصطناعي.' : 'Sign in to access your smart farm telemetry, foliar AI diagnostics, and controls.'}
              </p>

              <form id="login-form" class="auth-creative-form">
                <div class="auth-input-group">
                  <label class="auth-field-label">${isAr ? 'اسم المستخدم أو البريد الإلكتروني' : 'Username or Email'}</label>
                  <div class="auth-input-wrapper">
                    <span class="auth-input-icon">${Icons.user}</span>
                    <input type="text" id="login-identifier" class="auth-modern-input" placeholder="${isAr ? 'مثال: admin أو farmer@plantiq.sa' : 'e.g. admin or farmer@plantiq.sa'}" required autocomplete="username">
                  </div>
                </div>

                <div class="auth-input-group">
                  <div class="auth-label-row">
                    <label class="auth-field-label">${isAr ? 'كلمة المرور' : 'Password'}</label>
                    <a href="#/forgot-password" onclick="event.preventDefault(); App.navigate('forgot-password');" class="auth-link-forgot">
                      ${isAr ? 'نسيت كلمة المرور؟' : 'Forgot Password?'}
                    </a>
                  </div>
                  <div class="auth-input-wrapper">
                    <span class="auth-input-icon">${Icons.lock}</span>
                    <input type="password" id="login-password" class="auth-modern-input" placeholder="••••••••" required autocomplete="current-password">
                  </div>
                </div>

                <button type="submit" class="auth-btn-primary-creative" id="login-submit-btn">
                  <span>${isAr ? 'تسجيل الدخول للمنظومة' : 'Sign In to PlantIQ'}</span>
                  <span class="auth-btn-arrow">${isAr ? '←' : '→'}</span>
                </button>
              </form>

              <div class="auth-footer-switch">
                <span>${isAr ? 'ليس لديك حساب في المنظومة؟' : "Don't have an account yet?"}</span>
                <a href="#/register" onclick="event.preventDefault(); App.navigate('register');" class="auth-switch-link">
                  ${isAr ? 'إنشاء حساب جديد' : 'Register Now'}
                </a>
              </div>
            </div>
          </div>

          <!-- Visual Panel: Full Size High-Res Image (No boxes, No long text clutter) -->
          <div class="auth-studio-visual full-image-pane">
            <img src="/assets/website_images/agtech_station_feature_2.png" 
                 alt="محطة مراقبة زراعية بالطاقة الشمسية - PlantIQ" 
                 class="auth-full-cover-img">
            <div class="auth-visual-subtle-overlay"></div>
            <div class="auth-visual-minimal-pill">
              <span class="hud-pulse-dot"></span>
              <span>${isAr ? 'محطة مراقبة زراعية بالطاقة الشمسية' : 'Solar-Powered IoT Field Station'}</span>
            </div>
          </div>
        </div>
      </div>
    `;

    document.getElementById('login-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      const identifier = document.getElementById('login-identifier').value.trim();
      const password = document.getElementById('login-password').value;
      const btn = document.getElementById('login-submit-btn');

      btn.disabled = true;
      btn.innerHTML = `<span>${I18N.t('btn_loading')}</span>`;

      const res = await API.auth.login(identifier, password);
      btn.disabled = false;
      btn.innerHTML = `<span>${isAr ? 'تسجيل الدخول للمنظومة' : 'Sign In to PlantIQ'}</span><span class="auth-btn-arrow">${isAr ? '←' : '→'}</span>`;

      if (res.success) {
        this.currentUser = res.user;
        if (res.user && res.user.preferred_language) {
          I18N.setLanguage(res.user.preferred_language, false);
        }
        this.showToast(I18N.currentLang === 'ar' ? `أهلاً بعودتك، ${res.user.name || res.user.username}!` : `Welcome back, ${res.user.name || res.user.username}!`, 'optimal');
        this.navigate(this.getDefaultScreenForUser(res.user));
      } else if (res.requires_verification) {
        this.pendingVerificationEmail = res.email || identifier;
        this.showToast(res.error || 'Please verify your email address to activate your account.', 'warning');
        this.navigate('verify-email');
      } else {
        this.showToast(res.error || 'Login failed', 'critical');
      }
    });
  },

  // -------------------------------------------------------------
  // SCREEN 3: REGISTER PAGE (Creative AgTech Glass Studio)
  // -------------------------------------------------------------
  renderRegister(container) {
    const isAr = I18N.currentLang === 'ar';
    const langLabel = isAr ? 'EN' : 'AR';
    container.innerHTML = `
      <div class="auth-creative-wrapper">
        <div class="auth-ambient-glow glow-emerald" style="width: 480px; height: 480px; bottom: -60px; right: -60px; background: rgba(16, 185, 129, 0.15);"></div>
        <div class="auth-ambient-glow glow-lavender" style="width: 520px; height: 520px; top: -80px; left: -80px; background: rgba(200, 182, 226, 0.22);"></div>



        <!-- Central Glass Studio Card -->
        <div class="auth-studio-card auth-register-card">
          <!-- Form Panel (Interactive Workspace) -->
          <div class="auth-studio-form-panel">
            <div class="auth-form-inner">
              <!-- Mobile-Only Centered Brand Header -->
              <a href="#/landing" class="auth-brand-header" onclick="App.navigate('landing'); return false;" role="button" title="${isAr ? 'العودة للرئيسية' : 'Back to Home'}">
                <img src="/assets/branding/plantiq-logo-light.png" alt="PlantIQ" class="site-brand-logo light-only">
                <img src="/assets/branding/plantiq-logo-dark.png" alt="PlantIQ" class="site-brand-logo dark-only">
              </a>

              <div class="auth-header-pill">
                <span class="hud-pulse-dot"></span>
                <span>${isAr ? 'عضوية جديدة في المنظومة' : 'New Member Registration'}</span>
              </div>

              <h2 class="auth-creative-title">${isAr ? 'إنشاء حساب جديد' : 'Create Your Account'}</h2>
              <p class="auth-creative-sub">
                ${isAr ? 'انضم إلى PlantIQ وابدأ بإدارة حقلك ومراقبة محاصيلك بذكاء.' : 'Join PlantIQ to monitor root-zone health and detect foliar pathogens.'}
              </p>

              <form id="register-form" class="auth-creative-form">
                <div class="auth-name-row">
                  <div>
                    <label class="auth-field-label">${isAr ? 'الاسم الأول' : 'First Name'}</label>
                    <input type="text" id="reg-firstname" class="auth-modern-input" style="padding-inline-start: 14px;" required placeholder="${isAr ? 'المستخدم' : 'User'}">
                  </div>
                  <div>
                    <label class="auth-field-label">${isAr ? 'اسم العائلة' : 'Last Name'}</label>
                    <input type="text" id="reg-lastname" class="auth-modern-input" style="padding-inline-start: 14px;" required placeholder="${isAr ? 'الزراعي' : 'Farmer'}">
                  </div>
                </div>

                <div class="auth-credentials-row">
                  <div>
                    <label class="auth-field-label">${isAr ? 'اسم المستخدم' : 'Username'}</label>
                    <input type="text" id="reg-username" class="auth-modern-input" style="padding-inline-start: 14px;" required placeholder="user_farmer">
                  </div>
                  <div>
                    <label class="auth-field-label">${isAr ? 'البريد الإلكتروني' : 'Email'}</label>
                    <input type="email" id="reg-email" class="auth-modern-input" style="padding-inline-start: 14px;" required placeholder="user@plantiq.sa">
                  </div>
                </div>

                <!-- Interactive Visual Role Selector Cards -->
                <div class="auth-input-group" style="margin-bottom: 8px;">
                  <label class="auth-field-label">${isAr ? 'نوع الحساب والدور الميداني' : 'Select Your Operational Role'}</label>
                  <input type="hidden" id="reg-role" value="USER">
                  <input type="hidden" id="reg-job-title" value="مزارع الحقل">
                  <div class="auth-role-grid two-cols">
                    <div class="auth-role-card active" data-role="USER" data-title="مزارع الحقل" onclick="App.selectRegisterRole(this, 'USER', 'مزارع الحقل')">
                      <span class="auth-role-icon">${Icons.sprout}</span>
                      <span class="auth-role-name">${isAr ? 'مزارع الحقل' : 'Field Farmer'}</span>
                      <span class="auth-role-desc">${isAr ? 'لوحة التحكم، التربة، الردع الصوتي' : 'Dashboard, Soil & Bird Deterrent'}</span>
                    </div>
                    <div class="auth-role-card" data-role="USER" data-title="استشاري وقاية النبات" onclick="App.selectRegisterRole(this, 'USER', 'استشاري وقاية النبات')">
                      <span class="auth-role-icon">${Icons.microscope}</span>
                      <span class="auth-role-name">${isAr ? 'استشاري وقاية النبات' : 'Plant Protection'}</span>
                      <span class="auth-role-desc">${isAr ? 'تشخيص الأمراض، العلاج، التقارير' : 'Foliar AI, Treatment & Reports'}</span>
                    </div>
                  </div>
                </div>

                <div class="auth-input-group" style="margin-bottom: 10px;">
                  <label class="auth-field-label">${isAr ? 'كلمة المرور' : 'Password'}</label>
                  <div class="auth-input-wrapper">
                    <span class="auth-input-icon">${Icons.lock}</span>
                    <input type="password" id="reg-password" class="auth-modern-input" placeholder="••••••••" required autocomplete="new-password">
                  </div>
                </div>

                <button type="submit" class="auth-btn-primary-creative" id="reg-submit-btn">
                  <span>${isAr ? 'إنشاء الحساب والمتابعة' : 'Create Account'}</span>
                  <span class="auth-btn-arrow">${isAr ? '←' : '→'}</span>
                </button>
              </form>

              <div class="auth-footer-switch">
                <span>${isAr ? 'لديك حساب بالفعل في المنظومة؟' : 'Already have an account?'}</span>
                <a href="#/login" onclick="event.preventDefault(); App.navigate('login');" class="auth-switch-link">
                  ${isAr ? 'تسجيل الدخول' : 'Sign In'}
                </a>
              </div>
            </div>
          </div>

          <!-- Visual Panel: Full Size High-Res Image (No boxes, No long text clutter) -->
          <div class="auth-studio-visual full-image-pane">
            <img src="/assets/website_images/agtech_station_feature_3.png" 
                 alt="مراقبة ذكية للمحاصيل والتربة - PlantIQ" 
                 class="auth-full-cover-img">
            <div class="auth-visual-subtle-overlay"></div>
            <div class="auth-visual-minimal-pill">
              <span class="hud-pulse-dot"></span>
              <span>${isAr ? 'مراقبة ذكية للمحاصيل والتربة' : 'Smart Crop & Soil Telemetry'}</span>
            </div>
          </div>
        </div>
      </div>
    `;

    document.getElementById('register-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      const first = document.getElementById('reg-firstname').value.trim();
      const last = document.getElementById('reg-lastname').value.trim();
      const username = document.getElementById('reg-username').value.trim();
      const email = document.getElementById('reg-email').value.trim();
      const role = document.getElementById('reg-role').value;
      const jobTitle = document.getElementById('reg-job-title')?.value || 'مزارع الحقل';
      const password = document.getElementById('reg-password').value;
      const btn = document.getElementById('reg-submit-btn');

      btn.disabled = true;
      btn.innerHTML = `<span>${I18N.t('btn_loading')}</span>`;

      const res = await API.auth.register({
        name: `${first} ${last}`.trim(),
        username,
        email,
        password,
        role,
        job_title: jobTitle,
        preferred_language: I18N.currentLang
      });

      btn.disabled = false;
      btn.innerHTML = `<span>${isAr ? 'إنشاء الحساب والمتابعة' : 'Create Account'}</span><span class="auth-btn-arrow">${isAr ? '←' : '→'}</span>`;

      if (res.success && !res.requires_verification && res.user) {
        this.currentUser = res.user;
        this.showToast(isAr ? (res.message_ar || 'تم إنشاء الحساب بنجاح! يرجى ربط جهاز PlantIQ للمتابعة.') : (res.message || 'Account created successfully!'), 'optimal');
        this.navigate(this.getDefaultScreenForUser(res.user));
      } else if (res.success) {
        this.pendingVerificationEmail = email;
        this.showToast(res.message || 'Account created! Please check your email for the verification code.', 'optimal');
        this.navigate('verify-email');
      } else {
        this.showToast(isAr ? (res.error_ar || res.error || 'فشل إنشاء الحساب') : (res.error || 'Registration failed'), 'critical');
      }
    });
  },

  selectRegisterRole(cardEl, roleVal, jobTitleVal = 'مزارع الحقل') {
    document.querySelectorAll('.auth-role-card').forEach(c => c.classList.remove('active'));
    cardEl.classList.add('active');
    const roleInput = document.getElementById('reg-role');
    if (roleInput) roleInput.value = roleVal;
    const titleInput = document.getElementById('reg-job-title');
    if (titleInput) titleInput.value = jobTitleVal;
  },

  // -------------------------------------------------------------
  // EMAIL VERIFICATION PAGE (Modern Centered Card)
  // -------------------------------------------------------------
  renderVerifyEmail(container) {
    const isAr = I18N.currentLang === 'ar';
    const langLabel = isAr ? 'EN' : 'AR';
    const email = this.pendingVerificationEmail || '';
    container.innerHTML = `
      <div class="auth-creative-wrapper">
        <div class="auth-ambient-glow glow-emerald" style="width: 440px; height: 440px; bottom: -50px; right: -50px; background: rgba(16, 185, 129, 0.14);"></div>
        <div class="auth-ambient-glow glow-lavender" style="width: 460px; height: 460px; top: -60px; left: -60px; background: rgba(200, 182, 226, 0.20);"></div>



        <!-- Centered Modern Studio Card (No chopped images) -->
        <div class="auth-single-card">
          <!-- Mobile-Only Centered Brand Header -->
          <a href="#/landing" class="auth-brand-header" onclick="App.navigate('landing'); return false;" role="button" title="${isAr ? 'العودة للرئيسية' : 'Back to Home'}">
            <img src="/assets/branding/plantiq-logo-light.png" alt="PlantIQ" class="site-brand-logo light-only">
            <img src="/assets/branding/plantiq-logo-dark.png" alt="PlantIQ" class="site-brand-logo dark-only">
          </a>

          <div class="auth-icon-badge-round" style="background: rgba(16, 185, 129, 0.12); color: #10B981; border-color: rgba(16, 185, 129, 0.35);">
            ${Icons.mail}
          </div>

          <h2 class="auth-creative-title" data-i18n="verify_email_title">${I18N.t('verify_email_title')}</h2>
          <p class="auth-creative-sub" data-i18n="verify_email_sub" style="margin-bottom: 24px;">${I18N.t('verify_email_sub')}</p>

          <form id="verify-email-form" class="auth-creative-form">
            <div class="auth-input-group" style="margin-bottom: 16px;">
              <label class="auth-field-label" data-i18n="email_address">${I18N.t('email_address')}</label>
              <div class="auth-input-wrapper">
                <span class="auth-input-icon">${Icons.user}</span>
                <input type="email" id="verify-email-input" class="auth-modern-input" value="${email}" placeholder="farmer@plantiq.sa" required ${email ? 'readonly' : ''}>
              </div>
            </div>

            <div class="auth-input-group" style="margin-bottom: 18px;">
              <label class="auth-field-label" style="text-align: center; display: block;" data-i18n="otp_label">${I18N.t('otp_label')}</label>
              <div class="otp-input-wrapper">
                <input type="text" id="verify-otp-input" class="otp-input-large" maxlength="6" pattern="[0-9]{6}" placeholder="000000" autocomplete="one-time-code" autofocus required>
              </div>
            </div>

            <button type="submit" class="auth-btn-primary-creative" id="verify-submit-btn">
              <span>${I18N.t('verify_btn')}</span>
              <span class="auth-btn-arrow">${isAr ? '←' : '→'}</span>
            </button>
          </form>

          <div style="margin-top: 20px; display: flex; justify-content: space-between; align-items: center; width: 100%; font-size: 0.88rem;">
            <button type="button" class="btn btn-sm btn-secondary" id="resend-code-btn" data-i18n="resend_otp_btn">
              ${I18N.t('resend_otp_btn')}
            </button>
            <a href="#/login" onclick="event.preventDefault(); App.navigate('login');" class="auth-switch-link">
              ${isAr ? '← تسجيل الدخول' : '← Back to Sign In'}
            </a>
          </div>
        </div>
      </div>
    `;

    document.getElementById('verify-email-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      const targetEmail = document.getElementById('verify-email-input').value.trim();
      const code = document.getElementById('verify-otp-input').value.trim();
      const btn = document.getElementById('verify-submit-btn');

      if (code.length !== 6) {
        this.showToast('Please enter the 6-digit verification code.', 'warning');
        return;
      }

      btn.disabled = true;
      btn.textContent = I18N.t('btn_loading');

      const res = await API.auth.verifyEmail(targetEmail, code);
      btn.disabled = false;
      btn.textContent = I18N.t('verify_btn');

      if (res.success) {
        this.currentUser = res.user;
        if (res.user && res.user.preferred_language) {
          I18N.setLanguage(res.user.preferred_language, false);
        }
        this.showToast('Email verified successfully! Welcome to PlantIQ.', 'optimal');
        this.navigate(this.getDefaultScreenForUser(res.user));
      } else {
        this.showToast(res.error || 'Verification failed. Please check the code.', 'critical');
      }
    });

    document.getElementById('resend-code-btn').addEventListener('click', async () => {
      const targetEmail = document.getElementById('verify-email-input').value.trim();
      if (!targetEmail) {
        this.showToast('Please enter your email address first.', 'warning');
        return;
      }
      const resendBtn = document.getElementById('resend-code-btn');
      resendBtn.disabled = true;
      resendBtn.textContent = I18N.t('btn_loading');

      const res = await API.auth.resendVerification(targetEmail);
      resendBtn.disabled = false;
      resendBtn.textContent = I18N.t('resend_otp_btn');

      if (res.success) {
        this.showToast(res.message || 'New verification code sent to your email.', 'optimal');
      } else {
        this.showToast(res.error || 'Failed to resend verification code.', 'critical');
      }
    });
  },

  // -------------------------------------------------------------
  // FORGOT / RESET PASSWORD PAGE (Modern Centered Card)
  // -------------------------------------------------------------
  renderForgotPassword(container) {
    const isAr = I18N.currentLang === 'ar';
    const langLabel = isAr ? 'EN' : 'AR';
    container.innerHTML = `
      <div class="auth-creative-wrapper">
        <div class="auth-ambient-glow glow-emerald" style="width: 440px; height: 440px; bottom: -50px; right: -50px; background: rgba(16, 185, 129, 0.14);"></div>
        <div class="auth-ambient-glow glow-lavender" style="width: 460px; height: 460px; top: -60px; left: -60px; background: rgba(200, 182, 226, 0.20);"></div>



        <!-- Centered Modern Studio Card (No chopped images) -->
        <div class="auth-single-card">
          <!-- Mobile-Only Centered Brand Header -->
          <a href="#/landing" class="auth-brand-header" onclick="App.navigate('landing'); return false;" role="button" title="${isAr ? 'العودة للرئيسية' : 'Back to Home'}">
            <img src="/assets/branding/plantiq-logo-light.png" alt="PlantIQ" class="site-brand-logo light-only">
            <img src="/assets/branding/plantiq-logo-dark.png" alt="PlantIQ" class="site-brand-logo dark-only">
          </a>

          <div class="auth-icon-badge-round">
            ${Icons.key}
          </div>

          <h2 class="auth-creative-title" id="pwd-flow-title">${isAr ? 'استعادة كلمة المرور' : 'Reset Your Password'}</h2>
          <p class="auth-creative-sub" id="pwd-flow-sub" style="margin-bottom: 24px;">
            ${isAr ? 'أدخل بريدك الإلكتروني المسجل وسنرسل لك رمز تحقق من 6 أرقام لإعادة تعيين كلمة المرور.' : 'Enter your registered email address and we will send a 6-digit verification code to reset your password.'}
          </p>

          <!-- Step 1: Request Code Form -->
          <form id="forgot-req-form" class="auth-creative-form">
            <div class="auth-input-group" style="margin-bottom: 18px;">
              <label class="auth-field-label">${isAr ? 'البريد الإلكتروني' : 'Email Address'}</label>
              <div class="auth-input-wrapper">
                <span class="auth-input-icon">${Icons.user}</span>
                <input type="email" id="forgot-email" class="auth-modern-input" placeholder="farmer@plantiq.sa" required autocomplete="email">
              </div>
            </div>

            <button type="submit" class="auth-btn-primary-creative" id="send-reset-btn">
              <span>${isAr ? 'إرسال رمز الاستعادة' : 'Send Verification Code'}</span>
              <span class="auth-btn-arrow">${isAr ? '←' : '→'}</span>
            </button>
          </form>

          <!-- Step 2: Reset Form (Hidden until code is sent) -->
          <form id="forgot-reset-form" class="auth-creative-form" style="display: none;">
            <div class="auth-input-group" style="margin-bottom: 16px;">
              <label class="auth-field-label" style="text-align: center; display: block;">${isAr ? 'رمز التحقق (6 أرقام)' : 'Verification Code (6 Digits)'}</label>
              <div class="otp-input-wrapper">
                <input type="text" id="reset-code-input" class="otp-input-large" maxlength="6" pattern="[0-9]{6}" placeholder="000000" required>
              </div>
            </div>

            <div class="auth-input-group" style="margin-bottom: 14px;">
              <label class="auth-field-label">${isAr ? 'كلمة المرور الجديدة' : 'New Password'}</label>
              <div class="auth-input-wrapper">
                <span class="auth-input-icon">${Icons.key}</span>
                <input type="password" id="reset-new-password" class="auth-modern-input" placeholder="••••••••" required autocomplete="new-password">
              </div>
            </div>

            <div class="auth-input-group" style="margin-bottom: 18px;">
              <label class="auth-field-label">${isAr ? 'تأكيد كلمة المرور' : 'Confirm Password'}</label>
              <div class="auth-input-wrapper">
                <span class="auth-input-icon">${Icons.key}</span>
                <input type="password" id="reset-confirm-password" class="auth-modern-input" placeholder="••••••••" required autocomplete="new-password">
              </div>
            </div>

            <button type="submit" class="auth-btn-primary-creative" id="reset-submit-btn">
              <span>${isAr ? 'تحديث كلمة المرور' : 'Update Password'}</span>
              <span class="auth-btn-arrow">${isAr ? '←' : '→'}</span>
            </button>
          </form>

          <div class="auth-footer-switch" style="margin-top: 24px;">
            <a href="#/login" onclick="event.preventDefault(); App.navigate('login');" class="auth-switch-link">
              ${isAr ? '← العودة لتسجيل الدخول' : '← Back to Sign In'}
            </a>
          </div>
        </div>
      </div>
    `;

    let resetEmail = '';

    document.getElementById('forgot-req-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      resetEmail = document.getElementById('forgot-email').value.trim();
      const btn = document.getElementById('send-reset-btn');

      btn.disabled = true;
      btn.textContent = I18N.t('btn_loading');

      const res = await API.auth.forgotPassword(resetEmail);
      btn.disabled = false;
      btn.textContent = I18N.t('send_code_btn');

      if (res.success) {
        this.showToast(res.message || 'Reset code sent to your email.', 'optimal');
        document.getElementById('forgot-req-form').style.display = 'none';
        document.getElementById('forgot-reset-form').style.display = 'block';
        document.getElementById('pwd-flow-title').textContent = I18N.t('reset_password_title');
        document.getElementById('pwd-flow-sub').textContent = I18N.t('reset_password_sub');
      } else {
        this.showToast(res.error || 'Failed to send reset code.', 'critical');
      }
    });

    document.getElementById('forgot-reset-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      const code = document.getElementById('reset-code-input').value.trim();
      const newPwd = document.getElementById('reset-new-password').value;
      const confPwd = document.getElementById('reset-confirm-password').value;
      const btn = document.getElementById('reset-submit-btn');

      if (newPwd !== confPwd) {
        this.showToast('Passwords do not match.', 'warning');
        return;
      }
      if (newPwd.length < 6) {
        this.showToast('Password must be at least 6 characters long.', 'warning');
        return;
      }

      btn.disabled = true;
      btn.textContent = I18N.t('btn_loading');

      const res = await API.auth.resetPassword(resetEmail, code, newPwd);
      btn.disabled = false;
      btn.textContent = I18N.t('update_password_btn');

      if (res.success) {
        this.showToast(res.message || 'Password reset successfully! Please sign in.', 'optimal');
        this.navigate('login');
      } else {
        this.showToast(res.error || 'Password reset failed.', 'critical');
      }
    });
  },

  // -------------------------------------------------------------
  // PLANTIQ AI AGRONOMIST CHAT (Clean Compact Header + Telemetry)
  // -------------------------------------------------------------
  async renderAIChat(container) {
    const isAr = I18N.currentLang === 'ar';
    container.innerHTML = `
      <div class="ai-chat-wrapper">
        <!-- Compact Single-Row Header -->
        <div class="ai-chat-header">
          <div class="ai-header-left">
            <div class="ai-avatar-glow">
              ${Icons.bot}
            </div>
            <h2 class="ai-chat-main-title" data-i18n="ai_agronomist_title">${isAr ? 'المستشار الزراعي الذكي' : 'PlantIQ AI Agronomist'}</h2>
          </div>

          <div class="ai-telemetry-hud" id="ai-telemetry-bar" title="${isAr ? 'قراءات الحساسات الحية' : 'Live Field Telemetry'}">
            <div class="ai-hud-metric">
              <span class="ai-hud-icon icon-moist">${Icons.droplet}</span>
              <strong class="ai-hud-kpi-val" id="ai-tel-moist">--%</strong>
            </div>
            <div class="ai-hud-divider"></div>
            <div class="ai-hud-metric">
              <span class="ai-hud-icon icon-temp">${Icons.thermometer}</span>
              <strong class="ai-hud-kpi-val" id="ai-tel-temp">--°C</strong>
            </div>
            <div class="ai-hud-divider"></div>
            <div class="ai-hud-metric">
              <span class="ai-hud-icon icon-ph">${Icons.soil}</span>
              <strong class="ai-hud-kpi-val" id="ai-tel-ph">pH --</strong>
            </div>
          </div>
        </div>

        <!-- Spacious Chat History -->
        <div class="ai-chat-body" id="ai-chat-body">
          <div class="ai-message bot">
            <div class="ai-msg-avatar bot-avatar">${Icons.bot}</div>
            <div class="ai-msg-bubble" dir="auto">
              <p class="ai-welcome-text" style="margin: 0;">
                ${isAr 
                  ? 'أهلاً بك! اسألني عن نواقص التربة والمحاصيل المناسبة، تشخيص أمراض النبات، أو الردع الصوتي للطيور.' 
                  : 'Hello! Ask me about soil deficiencies, suitable crops, plant disease diagnosis, or ultrasonic bird deterrence.'}
              </p>
            </div>
          </div>
        </div>

        <!-- Single-Row Compact Suggested Prompts Strip -->
        <div class="ai-quick-prompts-bar" id="ai-quick-prompts-bar">
          <span class="ai-quick-prompts-label">${Icons.sparkles} <span>${isAr ? 'مقترحات بنقرة:' : 'Quick:'}</span></span>
          <div class="ai-quick-prompts">
            <button type="button" class="ai-quick-pill" onclick="App.sendAIQuickPrompt('${I18N.t('ai_quick_prompt_1')}')">
              ${Icons.soil} <span>${I18N.t('ai_quick_prompt_1')}</span>
            </button>
            <button type="button" class="ai-quick-pill" onclick="App.sendAIQuickPrompt('${I18N.t('ai_quick_prompt_2')}')">
              ${Icons.leaf} <span>${I18N.t('ai_quick_prompt_2')}</span>
            </button>
            <button type="button" class="ai-quick-pill" onclick="App.sendAIQuickPrompt('${I18N.t('ai_quick_prompt_3')}')">
              ${Icons.plantHealth} <span>${I18N.t('ai_quick_prompt_3')}</span>
            </button>
            <button type="button" class="ai-quick-pill" onclick="App.sendAIQuickPrompt('${I18N.t('ai_quick_prompt_4')}')">
              ${Icons.speaker} <span>${I18N.t('ai_quick_prompt_4')}</span>
            </button>
          </div>
        </div>

        <!-- Input Bar -->
        <form class="ai-chat-input-bar" id="ai-chat-form">
          <div class="ai-input-pill-wrapper">
            <span class="ai-input-sparkle-icon">${Icons.sparkles}</span>
            <input type="text" id="ai-user-input" class="ai-input-field" placeholder="${isAr ? 'اسأل عن نواقص التربة، المحاصيل المناسبة، صحة النبات، أو ردع الطيور...' : 'Ask about soil deficiencies, suitable crops, plant health, or bird deterrence...'}" required autocomplete="off">
            <button type="submit" class="ai-send-btn" id="ai-submit-btn" title="${I18N.t('ai_send_btn')}">
              <span>${I18N.t('ai_send_btn')}</span>
              ${Icons.send}
            </button>
          </div>
        </form>
      </div>
    `;

    // Fetch and display latest telemetry in the compact header bar
    try {
      const soilData = await API.soil.getCurrent('all');
      if (soilData && soilData.metrics) {
        const m = soilData.metrics;
        const moistEl = document.getElementById('ai-tel-moist');
        const tempEl = document.getElementById('ai-tel-temp');
        const phEl = document.getElementById('ai-tel-ph');
        if (moistEl) moistEl.textContent = `${m.moisture}%`;
        if (tempEl) tempEl.textContent = `${m.temperature}°C`;
        if (phEl) phEl.textContent = `pH ${m.ph}`;
      }
    } catch (e) {
      console.warn('Could not fetch soil metrics for AI chat:', e);
    }

    const chatForm = document.getElementById('ai-chat-form');
    if (chatForm) {
      chatForm.addEventListener('submit', (e) => {
        e.preventDefault();
        const input = document.getElementById('ai-user-input');
        const msg = input ? input.value.trim() : '';
        if (!msg) return;
        if (input) input.value = '';
        this.handleSendAIChat(msg);
      });
    }
  },

  sendAIQuickPrompt(promptText) {
    const input = document.getElementById('ai-user-input');
    if (input) {
      input.value = promptText;
      this.handleSendAIChat(promptText);
      input.value = '';
    }
  },

  async handleSendAIChat(messageText) {
    const body = document.getElementById('ai-chat-body');
    const sendBtn = document.getElementById('ai-submit-btn');
    const promptsBar = document.getElementById('ai-quick-prompts-bar');
    if (!body) return;

    // Collapse suggested prompts bar once conversation starts so chat messages stay readable
    if (promptsBar) promptsBar.style.display = 'none';

    // Append user message
    const userMsgEl = document.createElement('div');
    userMsgEl.className = 'ai-message user';
    userMsgEl.innerHTML = `
      <div class="ai-msg-avatar user-avatar">${this.currentUser ? (this.currentUser.name || this.currentUser.username || 'U')[0].toUpperCase() : 'U'}</div>
      <div class="ai-msg-bubble" dir="auto">${this.escapeHtml(messageText)}</div>
    `;
    body.appendChild(userMsgEl);

    // Append thinking indicator
    const thinkingEl = document.createElement('div');
    thinkingEl.className = 'ai-message bot';
    thinkingEl.id = 'ai-thinking-msg';
    thinkingEl.innerHTML = `
      <div class="ai-msg-avatar bot-avatar">${Icons.bot}</div>
      <div class="ai-msg-bubble" dir="auto" style="display: flex; align-items: center; gap: 8px; color: var(--text-muted);">
        <span class="badge-dot" style="display: inline-block; background: var(--primary); animation: pulse 1s infinite;"></span>
        <span>${I18N.currentLang === 'ar' ? 'جاري التحليل...' : 'Analyzing...'}</span>
      </div>
    `;
    body.appendChild(thinkingEl);
    body.scrollTop = body.scrollHeight;

    if (sendBtn) sendBtn.disabled = true;

    // Call API
    const res = await API.ai.chat(messageText, I18N.currentLang);

    if (sendBtn) sendBtn.disabled = false;
    thinkingEl.remove();

    const botMsgEl = document.createElement('div');
    botMsgEl.className = 'ai-message bot';
    const replyText = res.success ? res.reply : (res.error || 'AI consultation currently unavailable. Please try again.');
    const isReplyAr = /[\u0600-\u06FF]/.test(replyText);
    const formattedReply = this.formatAIMarkdown(replyText);

    botMsgEl.innerHTML = `
      <div class="ai-msg-avatar bot-avatar">${Icons.bot}</div>
      <div class="ai-msg-bubble" dir="${isReplyAr ? 'rtl' : 'ltr'}" style="text-align: ${isReplyAr ? 'right' : 'left'};">${formattedReply}</div>
    `;
    body.appendChild(botMsgEl);
    body.scrollTop = body.scrollHeight;
  },

  formatAIMarkdown(text) {
    if (!text) return '';
    let escaped = this.escapeHtml(text);
    // Bold **text**
    escaped = escaped.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    // Isolate mixed LTR technical units/brands so Arabic BiDi never scrambles
    escaped = escaped.replace(/\b(PlantIQ|PIQ-\d+-\d+|pH\s*[:=]?\s*\d+(?:\.\d+)?|EC\s*[:=]?\s*\d+(?:\.\d+)?\s*(?:mS\/cm)?|\d+(?:\.\d+)?\s*(?:%|°C|mS\/cm|mg\/kg|kHz)|NPK)\b/gi, '<bdi class="ltr-token">$1</bdi>');
    // Bullet lists
    escaped = escaped.replace(/(?:^|\n)[*-]\s+(.*?)(?=\n|$)/g, '<div style="margin: 5px 0; padding-inline-start: 10px;">• $1</div>');
    // Paragraph & line breaks
    escaped = escaped.replace(/\n{2,}/g, '<div style="height: 8px;"></div>').replace(/\n/g, '<br>');
    return escaped;
  },

  escapeHtml(str) {
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
  },

  // -------------------------------------------------------------
  // AI SOIL PRESCRIPTION MODAL
  // -------------------------------------------------------------
  async openSoilPrescriptionModal() {
    const modalBox = document.getElementById('generic-modal-box');
    const modal = document.getElementById('generic-modal');
    if (!modalBox || !modal) return;

    modalBox.innerHTML = `
      <div class="modal-header">
        <div style="display: flex; align-items: center; gap: 10px;">
          <div style="color: var(--primary);">${Icons.sparkles}</div>
          <h3 class="modal-title" data-i18n="ai_soil_prescription">${I18N.t('ai_soil_prescription')}</h3>
        </div>
        <button class="modal-close-btn" onclick="document.getElementById('generic-modal').classList.remove('active')">&times;</button>
      </div>

      <p style="color: var(--text-muted); font-size: 0.9rem; margin-top: 6px;" data-i18n="ai_prescription_sub">
        ${I18N.t('ai_prescription_sub')}
      </p>

      <div style="display: flex; gap: 12px; align-items: center; margin: 18px 0 12px 0;">
        <label class="form-label" style="margin: 0; white-space: nowrap;" data-i18n="ai_crop_label">${I18N.t('ai_crop_label')}:</label>
        <select class="form-select" id="prescription-crop-select" style="flex: 1;">
          <option value="Tomato">${I18N.currentLang === 'ar' ? 'طماطم' : 'Tomato'}</option>
          <option value="Bell Pepper">${I18N.currentLang === 'ar' ? 'فلفل حلو' : 'Bell Pepper'}</option>
          <option value="Cucumber">${I18N.currentLang === 'ar' ? 'خيار' : 'Cucumber'}</option>
          <option value="Dates / Palm">${I18N.currentLang === 'ar' ? 'نخيل التمر' : 'Date Palm'}</option>
          <option value="Wheat">${I18N.currentLang === 'ar' ? 'قمح' : 'Wheat'}</option>
          <option value="Corn / Maize">${I18N.currentLang === 'ar' ? 'ذرة' : 'Corn / Maize'}</option>
        </select>
        <button class="btn btn-primary" id="btn-run-prescription" onclick="App.runSoilPrescription()" style="display: flex; align-items: center; gap: 6px;">
          ${Icons.sparkles} <span data-i18n="ai_generate_prescription">${I18N.t('ai_generate_prescription')}</span>
        </button>
      </div>

      <div id="prescription-result-area" style="min-height: 120px;">
        <div style="text-align: center; color: var(--text-dim); padding: 30px 10px; font-size: 0.9rem;">
          ${I18N.currentLang === 'ar' ? 'اختر المحصول واضغط توليد للحصول على وصفة زراعية دقيقة بناءً على قراءات التربة الحالية.' : 'Select your target crop and click Generate to receive a precision agronomic prescription based on current soil parameters.'}
        </div>
      </div>
    `;

    modal.classList.add('active');
  },

  async runSoilPrescription() {
    const cropSelect = document.getElementById('prescription-crop-select');
    const resultArea = document.getElementById('prescription-result-area');
    const btn = document.getElementById('btn-run-prescription');
    if (!cropSelect || !resultArea) return;

    const cropName = cropSelect.value;
    btn.disabled = true;
    btn.textContent = I18N.t('btn_loading');

    resultArea.innerHTML = `
      <div style="text-align: center; padding: 40px 10px; color: var(--text-muted);">
        <div style="color: var(--primary); margin-bottom: 12px;">${Icons.sparkles}</div>
        <p>${I18N.currentLang === 'ar' ? 'جاري تحليل قراءات NPK، الحموضة والرطوبة...' : 'Analyzing live NPK nutrients, moisture, and pH...'}</p>
      </div>
    `;

    const res = await API.ai.prescribe(cropName);
    btn.disabled = false;
    btn.innerHTML = `${Icons.sparkles} ${I18N.t('ai_generate_prescription')}`;

    if (res.success && res.prescription) {
      const p = res.prescription;
      const isAr = I18N.currentLang === 'ar';
      resultArea.innerHTML = `
        <div class="prescription-container">
          <div class="prescription-grid">
            <div class="prescription-card" style="border-top-color: #10B981;">
              <div class="prescription-card-title">${isAr ? 'توافق المحصول' : 'Crop Suitability'}</div>
              <div class="prescription-card-value" style="color: #059669;">${p.suitability_action || (isAr ? 'مناسب للزراعة' : 'Suitable for Cultivation')}</div>
              <div class="prescription-card-notes">${p.suitability_notes || (isAr ? 'يناسب: الذرة، الطماطم، التفاح، الخزامى | لا يناسب: المانجو، الريحان' : 'Suitable: Corn, Tomato, Apple, Lavender | Unsuitable: Mango, Basil')}</div>
            </div>

            <div class="prescription-card" style="border-top-color: #10B981;">
              <div class="prescription-card-title">${isAr ? 'النيتروجين (N)' : 'Nitrogen (N)'}</div>
              <div class="prescription-card-value" style="color: #10B981;">${p.nitrogen_action || (isAr ? 'متوازن' : 'Balanced')}</div>
              <div class="prescription-card-notes">${p.nitrogen_dosage || (isAr ? 'نمو خضري سليم ومثالي.' : 'Optimal vegetative status.')}</div>
            </div>

            <div class="prescription-card" style="border-top-color: #0284C7;">
              <div class="prescription-card-title">${isAr ? 'الفوسفور (P)' : 'Phosphorus (P)'}</div>
              <div class="prescription-card-value" style="color: #0284C7;">${p.phosphorus_action || (isAr ? 'متوازن' : 'Balanced')}</div>
              <div class="prescription-card-notes">${p.phosphorus_dosage || (isAr ? 'دعم جيد لنمو الجذور.' : 'Good root development support.')}</div>
            </div>

            <div class="prescription-card" style="border-top-color: #6366F1;">
              <div class="prescription-card-title">${isAr ? 'البوتاسيوم (K)' : 'Potassium (K)'}</div>
              <div class="prescription-card-value" style="color: #6366F1;">${p.potassium_action || (isAr ? 'متوازن' : 'Balanced')}</div>
              <div class="prescription-card-notes">${p.potassium_dosage || (isAr ? 'يدعم مناعة المحصول.' : 'Supports crop immunity.')}</div>
            </div>
          </div>

          <div style="background: var(--bg-surface-elevated); padding: 16px; border-radius: var(--radius-md); border: 1px solid var(--border-color); font-size: 0.9rem; line-height: 1.6;">
            <strong style="color: var(--primary); display: block; margin-bottom: 6px;">${isAr ? 'توصية الخبير الزراعي:' : 'Agronomic Recommendation:'}</strong>
            ${p.summary_recommendation || 'All primary soil indices are within acceptable agronomic limits.'}
          </div>
        </div>
      `;
    } else {
      resultArea.innerHTML = `
        <div style="padding: 20px; color: var(--status-critical); text-align: center;">
          ${res.error || 'Failed to generate AI prescription.'}
        </div>
      `;
    }
  },

  // -------------------------------------------------------------
  // SCREEN 4: USER DASHBOARD (Report Figure 6-11)
  // -------------------------------------------------------------
  async renderDashboard(container) {
    container.innerHTML = this.getLoadingHTML();

    const activeZone = this.activeDashboardZone || 'all';
    const moistureTf = this.activeDashboardMoistureTf || '24h';
    const isAr = I18N.isArabic();
    const isAdmin = this.currentUser && this.currentUser.role === 'ADMIN';

    const [summaryRes, trendsRes, healthRes, alertsRes] = await Promise.all([
      API.dashboard.getSummary(activeZone),
      API.dashboard.getMoistureTrends(moistureTf, activeZone),
      API.dashboard.getCropHealth(),
      API.dashboard.getRecentAlerts()
    ]);

    const s = summaryRes.summary || {
      avg_soil_moisture: 45.0,
      current_temperature: 28.0,
      current_humidity: 62.0,
      crop_health_index: 92,
      active_alerts: 3
    };

    const dist = healthRes.distribution || { healthy: 65, at_risk: 20, diseased: 15 };
    const alerts = alertsRes.alerts || [];

    // Build SVG path for moisture trends
    const points = (trendsRes.points && trendsRes.points.length > 0) ? trendsRes.points : [
      { moisture_value: 40 }, { moisture_value: 43 }, { moisture_value: 41 },
      { moisture_value: 45 }, { moisture_value: 48 }, { moisture_value: 46 },
      { moisture_value: 45 }
    ];

    const chartW = 500;
    const chartH = 140;
    const maxVal = 60;
    const minVal = 25;
    const coords = points.map((p, idx) => {
      const x = points.length > 1 ? (idx / (points.length - 1)) * chartW : chartW / 2;
      const y = chartH - ((p.moisture_value - minVal) / (maxVal - minVal)) * chartH;
      return `${x},${y}`;
    }).join(' ');

    container.innerHTML = `
      <!-- Subheader with Filters & Quick Controls -->
      <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; flex-wrap: wrap; gap: 14px;">
        <div>
          <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 4px;">
            <h2 style="font-size: 1.75rem; font-weight: 800; margin: 0;">${I18N.t('welcome_user')}, ${this.currentUser ? this.currentUser.name : (isAr ? 'المزارع' : 'User')}</h2>
            <span class="badge ${isAdmin ? 'badge-warning' : 'badge-optimal'}">${isAdmin ? (isAr ? 'المشرف العام' : 'Administrator') : (isAr ? 'مزارع ذكي' : 'Smart Farmer')}</span>
          </div>
          <p style="color: var(--text-muted); font-size: 0.9rem; margin: 0;" data-i18n="dash_sub">${I18N.t('dash_sub')}</p>
        </div>
        <div style="display: flex; gap: 10px; flex-wrap: wrap; align-items: center;">
          <select class="form-select" style="width: 140px;" onchange="App.filterDashboardZone(this.value)">
            <option value="all" ${activeZone === 'all' ? 'selected' : ''}>${I18N.t('all_zones')}</option>
            <option value="1" ${activeZone === '1' ? 'selected' : ''}>Zone A</option>
            <option value="3" ${activeZone === '3' ? 'selected' : ''}>Zone B</option>
            <option value="4" ${activeZone === '4' ? 'selected' : ''}>Zone C</option>
          </select>
          <button class="btn btn-secondary" onclick="App.renderScreen('dashboard')" title="${I18N.t('refresh')}">
            ${Icons.refresh} <span>${I18N.t('refresh')}</span>
          </button>
          <button class="btn btn-primary" onclick="App.openReportPrintModal()" style="display: flex; align-items: center; gap: 6px;">
            ${Icons.download} <span>${I18N.t('export_report')}</span>
          </button>
        </div>
      </div>

      <!-- Quick Operations Bar (Action Buttons per User Role) -->
      <div class="card" style="margin-bottom: 20px; padding: 14px 18px; background: var(--bg-surface-elevated);">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; flex-wrap: wrap; gap: 8px;">
          <strong style="font-size: 0.88rem; color: var(--text-main); display: flex; align-items: center; gap: 6px;">
            ${Icons.activity} ${I18N.t('quick_actions')}
          </strong>
          ${isAdmin ? `
            <span style="font-size: 0.75rem; color: #D97706; font-weight: 700; display: inline-flex; align-items: center; gap: 4px;">${Icons.shield} <span>${I18N.t('admin_shortcuts')}</span></span>
          ` : ''}
        </div>
        <div style="display: flex; gap: 10px; flex-wrap: wrap;">
          ${this.isScreenAllowedForUser('plant-health') ? `
          <button class="btn btn-sm btn-secondary" onclick="App.navigate('plant-health')" style="display: flex; align-items: center; gap: 6px;">
            ${Icons.plantHealth} <span>${isAr ? 'فحص صحة نبات' : 'Scan Plant Health'}</span>
          </button>` : ''}
          ${this.isScreenAllowedForUser('soil') ? `
          <button class="btn btn-sm btn-secondary" onclick="App.openIrrigationModal('${activeZone !== 'all' ? activeZone : '1'}')" style="display: flex; align-items: center; gap: 6px;">
            ${Icons.soil} <span>${isAr ? 'فحص توافق المحاصيل' : 'Crop Suitability'}</span>
          </button>
          <button class="btn btn-sm btn-secondary" onclick="App.openSoilPrescriptionModal()" style="display: flex; align-items: center; gap: 6px;">
            ${Icons.sparkles} <span>${isAr ? 'وصفة التسميد الذكية' : 'AI Prescription'}</span>
          </button>` : ''}
          ${this.isScreenAllowedForUser('ai-chat') ? `
          <button class="btn btn-sm btn-secondary" onclick="App.navigate('ai-chat')" style="display: flex; align-items: center; gap: 6px;">
            ${Icons.bot} <span>${isAr ? 'استشارة الخبير' : 'AI Agronomist'}</span>
          </button>` : ''}
          ${this.isScreenAllowedForUser('admin-users') ? `
            <button class="btn btn-sm btn-secondary" onclick="App.navigate('admin-users')" style="display: flex; align-items: center; gap: 6px; border-color: #F59E0B;">
              ${Icons.user} <span>${isAr ? 'إدارة المستخدمين' : 'Manage Users'}</span>
            </button>` : ''}
          ${this.isScreenAllowedForUser('admin-devices') ? `
            <button class="btn btn-sm btn-secondary" onclick="App.navigate('admin-devices')" style="display: flex; align-items: center; gap: 6px; border-color: #F59E0B;">
              ${Icons.cpu} <span>${isAr ? 'سجل العقد' : 'Device Registry'}</span>
            </button>` : ''}
        </div>
      </div>

      <!-- KPI Grid (4 Cards Matching Figure 6-11) -->
      <div class="kpi-grid">
        <div class="kpi-card">
          <div class="kpi-card-top">
            <div class="kpi-icon-pill green">${Icons.droplet}</div>
            <div class="kpi-trend up">↑ 2.4%</div>
          </div>
          <div>
            <div class="kpi-value">${s.avg_soil_moisture}%</div>
            <div class="kpi-label" data-i18n="avg_soil_moisture">${I18N.t('avg_soil_moisture')}</div>
          </div>
        </div>

        <div class="kpi-card">
          <div class="kpi-card-top">
            <div class="kpi-icon-pill amber">${Icons.thermometer}</div>
            <div class="kpi-trend down">↓ 1.2°C</div>
          </div>
          <div>
            <div class="kpi-value">${s.current_temperature}°C</div>
            <div class="kpi-label" data-i18n="curr_temp">${I18N.t('curr_temp')}</div>
          </div>
        </div>

        <div class="kpi-card">
          <div class="kpi-card-top">
            <div class="kpi-icon-pill green">${Icons.plantHealth}</div>
            <div class="kpi-trend up">↑ 5%</div>
          </div>
          <div>
            <div class="kpi-value">${s.crop_health_index}%</div>
            <div class="kpi-label" data-i18n="crop_health_index">${I18N.t('crop_health_index')}</div>
          </div>
        </div>

        <div class="kpi-card">
          <div class="kpi-card-top">
            <div class="kpi-icon-pill red">${Icons.pest}</div>
            <div class="kpi-trend down">↓ 2</div>
          </div>
          <div>
            <div class="kpi-value">${s.active_alerts}</div>
            <div class="kpi-label" data-i18n="active_alerts">${I18N.t('active_alerts')}</div>
          </div>
        </div>
      </div>

      <!-- Center Charts Row (Moisture History + Crop Health Donut) -->
      <div class="grid-2-col">
        <!-- Moisture Line Chart Card with Timeframe Selector -->
        <div class="card">
          <div class="card-header">
            <div>
              <div class="card-title" data-i18n="soil_moisture_history">${I18N.t('soil_moisture_history')}</div>
            </div>
            <div style="display: flex; gap: 8px; align-items: center;">
              <select class="form-select" style="width: 110px; font-size: 0.8rem; padding: 4px 8px;" onchange="App.filterDashboardMoistureTimeframe(this.value)">
                <option value="24h" ${moistureTf === '24h' ? 'selected' : ''}>${isAr ? '24 ساعة' : '24 Hours'}</option>
                <option value="7d" ${moistureTf === '7d' ? 'selected' : ''}>${isAr ? '7 أيام' : '7 Days'}</option>
                <option value="30d" ${moistureTf === '30d' ? 'selected' : ''}>${isAr ? '30 يوماً' : '30 Days'}</option>
              </select>
              <span class="badge badge-optimal" data-i18n="optimal">${I18N.t('optimal')}</span>
            </div>
          </div>

          <div style="width: 100%; height: 180px; position: relative;">
            <svg viewBox="0 0 ${chartW} ${chartH}" style="width: 100%; height: 100%; overflow: visible;">
              <polyline fill="none" stroke="#10B981" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" points="${coords}" />
              <!-- Points -->
              ${points.map((p, idx) => {
                const x = points.length > 1 ? (idx / (points.length - 1)) * chartW : chartW / 2;
                const y = chartH - ((p.moisture_value - minVal) / (maxVal - minVal)) * chartH;
                return `<circle cx="${x}" cy="${y}" r="4" fill="#10B981" />`;
              }).join('')}
            </svg>
          </div>
        </div>

        <!-- Crop Health Distribution Donut Card -->
        <div class="card">
          <div class="card-header">
            <div class="card-title" data-i18n="crop_health_distribution">${I18N.t('crop_health_distribution')}</div>
          </div>

          <div style="display: flex; flex-direction: column; align-items: center; justify-content: center; height: 180px;">
            <div style="position: relative; width: 120px; height: 120px;">
              <svg viewBox="0 0 36 36" style="width: 100%; height: 100%; transform: rotate(-90deg);">
                <circle cx="18" cy="18" r="15.915" fill="none" stroke="var(--bg-surface-elevated)" stroke-width="3.5" />
                <circle cx="18" cy="18" r="15.915" fill="none" stroke="#10B981" stroke-width="3.8" stroke-dasharray="${dist.healthy} ${100 - dist.healthy}" stroke-dashoffset="0" />
                <circle cx="18" cy="18" r="15.915" fill="none" stroke="#F59E0B" stroke-width="3.8" stroke-dasharray="${dist.at_risk} ${100 - dist.at_risk}" stroke-dashoffset="-${dist.healthy}" />
                <circle cx="18" cy="18" r="15.915" fill="none" stroke="#EF4444" stroke-width="3.8" stroke-dasharray="${dist.diseased} ${100 - dist.diseased}" stroke-dashoffset="-${dist.healthy + dist.at_risk}" />
              </svg>
              <div style="position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; font-weight: 800; font-size: 1.4rem;">
                ${dist.healthy}%
              </div>
            </div>

            <div style="display: flex; gap: 14px; font-size: 0.8rem; margin-top: 14px;">
              <span style="color: #10B981;">● ${I18N.t('healthy')} ${dist.healthy}%</span>
              <span style="color: #F59E0B;">● ${I18N.t('at_risk')} ${dist.at_risk}%</span>
              <span style="color: #EF4444;">● ${I18N.t('diseased')} ${dist.diseased}%</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Recent System Alerts Feed -->
      <div class="card">
        <div class="card-header">
          <div class="card-title" data-i18n="recent_alerts">${I18N.t('recent_alerts')}</div>
          <button class="btn btn-sm btn-secondary" onclick="App.navigate('alerts')" data-i18n="view_all">${I18N.t('view_all')}</button>
        </div>

        <div style="display: flex; flex-direction: column; gap: 10px;">
          ${alerts.slice(0, 3).map(a => {
            const ta = I18N.translateAlert(a);
            return `
            <div style="display: flex; align-items: center; justify-content: space-between; padding: 12px 16px; background-color: var(--bg-surface-elevated); border-radius: var(--radius-md); flex-wrap: wrap; gap: 8px;">
              <div style="display: flex; align-items: center; gap: 14px;">
                <div class="kpi-icon-pill ${a.severity === 'CRITICAL' ? 'red' : (a.severity === 'WARNING' ? 'amber' : 'blue')}" style="width: 36px; height: 36px;">
                  ${a.alert_type === 'PEST_DETECTED' ? Icons.pest : (a.alert_type === 'LOW_MOISTURE' ? Icons.droplet : Icons.plantHealth)}
                </div>
                <div>
                  <div style="font-weight: 700; font-size: 0.95rem;">${ta.title}</div>
                  <div style="font-size: 0.82rem; color: var(--text-muted);">${ta.description}</div>
                </div>
              </div>
              <div style="display: flex; align-items: center; gap: 10px;">
                <div style="font-size: 0.8rem; color: var(--text-dim); white-space: nowrap;">${(a.timestamp || '').substring(11, 16)}</div>
                ${a.status === 'ACTIVE' ? `
                  <button class="btn btn-sm btn-secondary" onclick="event.stopPropagation(); App.resolveAlert(${a.alert_id})" style="font-size: 0.75rem; padding: 4px 8px;">
                    ${Icons.check} <span>${I18N.t('mark_resolved')}</span>
                  </button>
                ` : ''}
              </div>
            </div>
          `;}).join('')}
        </div>
      </div>
    `;
  },

  filterDashboardZone(val) {
    this.activeDashboardZone = val;
    this.renderDashboard(document.getElementById('app-viewport'));
  },

  filterDashboardMoistureTimeframe(val) {
    this.activeDashboardMoistureTf = val;
    this.renderDashboard(document.getElementById('app-viewport'));
  },

  // -------------------------------------------------------------
  // SCREEN 5: SOIL MONITORING (Report Figure 6-12)
  // -------------------------------------------------------------
  async renderSoil(container) {
    container.innerHTML = this.getLoadingHTML();
    const activeZone = this.activeSoilZone || 'all';

    const [currentRes, nodesRes, trendsRes] = await Promise.all([
      API.soil.getCurrent(activeZone),
      API.soil.getNodes(),
      API.soil.getTrends()
    ]);

    const m = currentRes.metrics || {
      moisture: 45,
      temperature: 28,
      humidity: 62,
      ec: 1.85,
      ph: 6.5,
      nitrogen: 72,
      phosphorus: 58,
      potassium: 85
    };

    let nodes = nodesRes.nodes || [];
    if (activeZone !== 'all') {
      const zNames = { '1': 'Zone A', '3': 'Zone B', '4': 'Zone C' };
      const targetZ = zNames[activeZone] || '';
      if (targetZ) {
        nodes = nodes.filter(n => (n.zone_name || '').includes(targetZ));
      }
    }

    const isSoilAr = I18N.currentLang === 'ar';
    container.innerHTML = `
        <div class="api-sync-banner">
        <div style="display: inline-flex; align-items: center; gap: 8px;">
          <span class="badge-dot" style="display: inline-block; background: #10B981;"></span>
          <strong>${isSoilAr ? 'مصدر القراءات:' : 'Telemetry Source:'}</strong>
          <span class="ltr-token" style="font-weight: 700; color: var(--primary);">PIQ-2026-001</span>
          <span style="color: var(--text-muted);">${isSoilAr ? '• مستلمة عبر IoT API' : '• Live via IoT API'}</span>
        </div>
        ${this.getUserPersona() === 'iot_engineer' ? `
        <button class="btn btn-sm btn-secondary" onclick="App.navigate('iot-guide')" style="padding: 4px 10px; font-size: 0.76rem;">
          ${Icons.zap || Icons.activity} ${isSoilAr ? 'روابط API للجهاز' : 'Device API'}
        </button>` : ''}
      </div>

      <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px; flex-wrap: wrap; gap: 12px;">
        <div>
          <h2 style="font-size: 1.75rem; font-weight: 800;" data-i18n="soil_title">${I18N.t('soil_title')}</h2>
          <p style="color: var(--text-muted); font-size: 0.9rem;" data-i18n="soil_sub">${I18N.t('soil_sub')}</p>
        </div>
        <div style="display: flex; gap: 10px; flex-wrap: wrap;">
          <select class="form-select" style="width: 140px;" onchange="App.filterSoilZone(this.value)">
            <option value="all" ${activeZone === 'all' ? 'selected' : ''}>${I18N.t('all_zones')}</option>
            <option value="1" ${activeZone === '1' ? 'selected' : ''}>Zone A</option>
            <option value="3" ${activeZone === '3' ? 'selected' : ''}>Zone B</option>
            <option value="4" ${activeZone === '4' ? 'selected' : ''}>Zone C</option>
          </select>
          <button class="btn btn-primary" onclick="App.openIrrigationModal('${activeZone !== 'all' ? activeZone : '1'}')" style="display: flex; align-items: center; gap: 6px;">
            ${Icons.soil} <span>${I18N.t('start_irrigation')}</span>
          </button>
          <button class="btn btn-secondary" onclick="App.openSoilPrescriptionModal()" style="display: flex; align-items: center; gap: 6px;">
            ${Icons.sparkles} <span data-i18n="ai_generate_prescription">${I18N.t('ai_generate_prescription')}</span>
          </button>
          <button class="btn btn-secondary" onclick="App.renderScreen('soil')" data-i18n="refresh">
            ${Icons.refresh} ${I18N.t('refresh')}
          </button>
        </div>
      </div>

      <!-- Gauges Row: Moisture, Temperature, Humidity, Soil EC (Salinity), pH -->
      <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 16px; margin-bottom: 24px;">
        <!-- Moisture Circular Gauge -->
        <div class="card gauge-card">
          <div class="card-title" data-i18n="moisture_level">${I18N.t('moisture_level')}</div>
          <div class="gauge-circle">
            <svg viewBox="0 0 100 100">
              <circle class="gauge-track" cx="50" cy="50" r="40" />
              <circle class="gauge-fill" cx="50" cy="50" r="40" stroke="#0284C7" stroke-dasharray="251.2" stroke-dashoffset="${251.2 - (251.2 * m.moisture) / 100}" />
            </svg>
            <div class="gauge-value-text" style="color: #0284C7;">${m.moisture}%</div>
          </div>
          <span class="badge badge-optimal">${I18N.translateStatus(m.moisture_status || 'Optimal')}</span>
        </div>

        <!-- Temperature Arc Gauge -->
        <div class="card gauge-card">
          <div class="card-title" data-i18n="temperature">${I18N.t('temperature')}</div>
          <div class="gauge-circle">
            <svg viewBox="0 0 100 100">
              <circle class="gauge-track" cx="50" cy="50" r="40" />
              <circle class="gauge-fill" cx="50" cy="50" r="40" stroke="#F59E0B" stroke-dasharray="251.2" stroke-dashoffset="${251.2 - (251.2 * (m.temperature / 45)) * 100}" />
            </svg>
            <div class="gauge-value-text" style="color: #F59E0B;">${m.temperature}°C</div>
          </div>
          <span class="badge badge-warning">${I18N.translateStatus(m.temp_status || 'Slightly High')}</span>
        </div>

        <!-- Air Humidity Gauge -->
        <div class="card gauge-card">
          <div class="card-title" data-i18n="air_humidity">${I18N.t('air_humidity') || 'Air Humidity'}</div>
          <div class="gauge-circle">
            <svg viewBox="0 0 100 100">
              <circle class="gauge-track" cx="50" cy="50" r="40" />
              <circle class="gauge-fill" cx="50" cy="50" r="40" stroke="#06B6D4" stroke-dasharray="251.2" stroke-dashoffset="${251.2 - (251.2 * ((m.humidity || 62) / 100))}" />
            </svg>
            <div class="gauge-value-text" style="color: #06B6D4;">${m.humidity || 62}%</div>
          </div>
          <span class="badge badge-optimal">${I18N.translateStatus(m.humidity_status || 'Optimal')}</span>
        </div>

        <!-- Soil EC / Salinity Gauge -->
        <div class="card gauge-card">
          <div class="card-title" data-i18n="soil_ec">${I18N.t('soil_ec') || 'Soil EC (Salinity)'}</div>
          <div class="gauge-circle">
            <svg viewBox="0 0 100 100">
              <circle class="gauge-track" cx="50" cy="50" r="40" />
              <circle class="gauge-fill" cx="50" cy="50" r="40" stroke="#F59E0B" stroke-dasharray="251.2" stroke-dashoffset="${251.2 - (251.2 * Math.min(1.0, (m.ec || 1.85) / 5.0))}" />
            </svg>
            <div class="gauge-value-text" style="color: #F59E0B; font-size: 1.15rem;">${m.ec || 1.85}<span style="font-size: 0.65rem; color: var(--text-muted); display: block;">mS/cm</span></div>
          </div>
          <span class="badge ${parseFloat(m.ec || 1.85) > 3.0 ? 'badge-warning' : 'badge-optimal'}">${I18N.translateStatus(m.ec_status || 'Normal')}</span>
        </div>

        <!-- pH Level Circular Gauge -->
        <div class="card gauge-card">
          <div class="card-title" data-i18n="ph_level">${I18N.t('ph_level')}</div>
          <div class="gauge-circle">
            <svg viewBox="0 0 100 100">
              <circle class="gauge-track" cx="50" cy="50" r="40" />
              <circle class="gauge-fill" cx="50" cy="50" r="40" stroke="#3B82F6" stroke-dasharray="251.2" stroke-dashoffset="${251.2 - (251.2 * (m.ph / 14)) * 100}" />
            </svg>
            <div class="gauge-value-text" style="color: #3B82F6;">${m.ph}</div>
          </div>
          <span class="badge badge-info">${I18N.translateStatus(m.ph_status || 'Optimal')}</span>
        </div>
      </div>

      <!-- Nutrients NPK + Trends Row -->
      <div class="grid-half">
        <!-- NPK Nutrient Progress Bars Card -->
        <div class="card">
          <div class="card-header">
            <div>
              <div class="card-title" data-i18n="npk_levels">${I18N.t('npk_levels')}</div>
              <div class="card-sub"><span data-i18n="latest_scan">${I18N.t('latest_scan')}</span>: 10m ago</div>
            </div>
          </div>

          <div style="margin-top: 10px;">
            <div class="npk-item">
              <div class="npk-item-header">
                <span data-i18n="nitrogen">${I18N.t('nitrogen')}</span>
                <strong>${m.nitrogen} mg/kg</strong>
              </div>
              <div class="progress-track">
                <div class="progress-bar" style="width: ${(m.nitrogen / 120) * 100}%; background-color: #10B981;"></div>
              </div>
            </div>

            <div class="npk-item">
              <div class="npk-item-header">
                <span data-i18n="phosphorus">${I18N.t('phosphorus')}</span>
                <strong>${m.phosphorus} mg/kg</strong>
              </div>
              <div class="progress-track">
                <div class="progress-bar" style="width: ${(m.phosphorus / 100) * 100}%; background-color: #0284C7;"></div>
              </div>
            </div>

            <div class="npk-item">
              <div class="npk-item-header">
                <span data-i18n="potassium">${I18N.t('potassium')}</span>
                <strong>${m.potassium} mg/kg</strong>
              </div>
              <div class="progress-track">
                <div class="progress-bar" style="width: ${(m.potassium / 120) * 100}%; background-color: #6366F1;"></div>
              </div>
            </div>

            <button class="btn btn-secondary" style="width: 100%; margin-top: 18px;" onclick="App.triggerDeepSoilAnalysis()" id="btn-deep-analysis" data-i18n="run_deep_analysis">
              ${Icons.leaf} ${I18N.t('run_deep_analysis')}
            </button>
          </div>
        </div>

        <!-- Temperature Trends Chart -->
        <div class="card">
          <div class="card-header">
            <div class="card-title" data-i18n="temp_trends">${I18N.t('temp_trends')}</div>
          </div>
          <div style="height: 180px; display: flex; align-items: flex-end; padding-block: 10px;">
            <svg viewBox="0 0 400 120" style="width: 100%; height: 100%;">
              <polyline fill="none" stroke="#F59E0B" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"
                points="0,80 50,60 100,50 150,65 200,85 250,95 300,75 350,40 400,60" />
              <circle cx="50" cy="60" r="4" fill="#F59E0B" />
              <circle cx="150" cy="65" r="4" fill="#F59E0B" />
              <circle cx="250" cy="95" r="4" fill="#F59E0B" />
              <circle cx="350" cy="40" r="4" fill="#F59E0B" />
            </svg>
          </div>
        </div>
      </div>

      <!-- Active Sensor Nodes Table (Matching Figure 6-12) -->
      <div class="card">
        <div class="card-header">
          <div class="card-title" data-i18n="active_sensor_nodes">${I18N.t('active_sensor_nodes')}</div>
        </div>

        <div class="table-responsive">
          <table class="data-table">
            <thead>
              <tr>
                <th data-i18n="node_id">${I18N.t('node_id')}</th>
                <th data-i18n="location">${I18N.t('location')}</th>
                <th data-i18n="moisture">${I18N.t('moisture')}</th>
                <th data-i18n="temp">${I18N.t('temp')}</th>
                <th data-i18n="salinity">${I18N.t('salinity') || 'SALINITY'}</th>
                <th data-i18n="status">${I18N.t('status')}</th>
                <th data-i18n="last_update">${I18N.t('last_update')}</th>
              </tr>
            </thead>
            <tbody>
              ${nodes.map(n => `
                <tr>
                  <td><strong>${n.device_id}</strong></td>
                  <td>${I18N.translateZone(n.zone_name || 'Zone A')}</td>
                  <td>${n.moisture_value ? `${n.moisture_value}%` : '--'}</td>
                  <td>${n.temperature ? `${n.temperature}°C` : '--'}</td>
                  <td>${n.ec_salinity ? `${n.ec_salinity} mS/cm` : '1.85 mS/cm'}</td>
                  <td>
                    <span class="badge ${n.status === 'ONLINE' ? 'badge-optimal' : (n.status === 'WARNING' ? 'badge-warning' : 'badge-critical')}">
                      ${I18N.translateStatus(n.status)}
                    </span>
                  </td>
                  <td style="color: var(--text-dim);">${n.last_heartbeat_at ? n.last_heartbeat_at.substring(11, 16) : 'N/A'}</td>
                </tr>
              `).join('')}
            </tbody>
          </table>
        </div>
      </div>
    `;
  },

  async filterSoilZone(zoneId) {
    this.activeSoilZone = zoneId;
    await this.renderSoil(document.getElementById('app-viewport'));
  },

  async triggerDeepSoilAnalysis() {
    const btn = document.getElementById('btn-deep-analysis');
    if (btn) {
      btn.disabled = true;
      btn.textContent = I18N.t('btn_loading');
    }

    const res = await API.soil.runDeepAnalysis();
    if (btn) {
      btn.disabled = false;
      btn.textContent = I18N.t('run_deep_analysis');
    }

    if (!res.success) {
      this.showToast(I18N.isArabic() ? 'تعذر تشغيل التحليل الزراعي' : 'Failed to run agronomic analysis', 'critical');
      return;
    }

    const isAr = I18N.isArabic();
    const verdict = isAr ? (res.health_verdict_ar || res.health_verdict) : res.health_verdict;
    const actions = (isAr && res.action_plan_ar) ? res.action_plan_ar : (res.action_plan || []);
    const score = res.npk_balance_score || 88;

    const modalBox = document.getElementById('generic-modal-box');
    const modal = document.getElementById('generic-modal');
    if (!modalBox || !modal) return;

    modalBox.innerHTML = `
      <div class="modal-header">
        <div style="display: flex; align-items: center; gap: 10px;">
          <div style="color: var(--primary);">${Icons.leaf}</div>
          <h3 class="modal-title">${I18N.t('soil_diagnostic_title')}</h3>
        </div>
        <button class="modal-close-btn" onclick="document.getElementById('generic-modal').classList.remove('active')">&times;</button>
      </div>

      <div style="padding: 10px 0;">
        <div style="display: flex; align-items: center; justify-content: space-between; background: var(--bg-surface-elevated); padding: 18px; border-radius: var(--radius-md); border: 1px solid var(--border-color); margin-bottom: 20px;">
          <div>
            <span style="font-size: 0.85rem; color: var(--text-dim); text-transform: uppercase;">${I18N.t('soil_score')}</span>
            <div style="font-size: 1.1rem; font-weight: 700; color: var(--text-main); margin-top: 4px;">${verdict}</div>
          </div>
          <div style="display: flex; flex-direction: column; align-items: center;">
            <div style="width: 64px; height: 64px; border-radius: 50%; background: #F0FDF4; border: 3px solid #10B981; display: flex; align-items: center; justify-content: center; font-size: 1.4rem; font-weight: 800; color: #166534;">
              ${score}
            </div>
            <span style="font-size: 0.72rem; color: #166534; margin-top: 4px; font-weight: 600;">/ 100</span>
          </div>
        </div>

        <h4 style="font-size: 0.95rem; font-weight: 700; margin-bottom: 12px; color: var(--text-main);">${isAr ? 'خطة العمل والتوصيات الزراعية الميدانية:' : 'Agronomic Action Plan & Recommendations:'}</h4>
        <div style="display: flex; flex-direction: column; gap: 10px; margin-bottom: 24px;">
          ${actions.map(act => `
            <div style="display: flex; align-items: flex-start; gap: 10px; background: var(--bg-surface-elevated); padding: 12px 14px; border-radius: var(--radius-sm); border-inline-start: 3px solid var(--primary);">
              <span style="color: var(--primary); font-size: 1.1rem; line-height: 1;">✓</span>
              <span style="font-size: 0.88rem; color: var(--text-main); line-height: 1.5;">${act}</span>
            </div>
          `).join('')}
        </div>

        <div style="display: flex; justify-content: flex-end; gap: 12px; border-top: 1px solid var(--border-color); padding-top: 16px;">
          <button class="btn btn-secondary" onclick="document.getElementById('generic-modal').classList.remove('active')">
            ${isAr ? 'إغلاق' : 'Close'}
          </button>
          <button class="btn btn-primary" onclick="App.openIrrigationModal();" style="display: flex; align-items: center; gap: 6px;">
            ${Icons.soil} <span>${I18N.t('apply_recommended_irrigation')}</span>
          </button>
        </div>
      </div>
    `;

    modal.classList.add('active');
  },

  async openIrrigationModal(preselectedZone = '1') {
    return this.openCropSuitabilityModal(preselectedZone);
  },

  async openCropSuitabilityModal(preselectedZone = '1') {
    const modalBox = document.getElementById('generic-modal-box');
    const modal = document.getElementById('generic-modal');
    if (!modalBox || !modal) return;

    const isAr = I18N.isArabic();
    modalBox.innerHTML = `<div style="padding: 36px; text-align: center;">${this.getLoadingHTML()}</div>`;
    modal.classList.add('active');

    const res = await API.soil.checkSuitability({ zone_id: preselectedZone });
    const soilType = isAr ? (res.soil_type_ar || 'تربة طينية رملية خصبة') : (res.soil_type_en || 'Fertile Sandy-Loam Soil');
    const defs = isAr ? (res.deficiencies_ar || []) : (res.deficiencies_en || []);
    const suit = res.suitable_crops || [];
    const unsuit = res.unsuitable_crops || [];
    const m = res.metrics || { ph: 6.6, ec: 1.65, nitrogen: 76, phosphorus: 54, potassium: 85 };

    modalBox.innerHTML = `
      <div class="modal-header">
        <div style="display: flex; align-items: center; gap: 10px;">
          <div style="color: #10B981;">${Icons.soil}</div>
          <h3 class="modal-title">${isAr ? 'مقياس تحليل التربة وتوافق المحاصيل' : 'Soil Probe & Crop Suitability Analyzer'}</h3>
        </div>
        <button class="modal-close-btn" onclick="document.getElementById('generic-modal').classList.remove('active')">&times;</button>
      </div>

      <p style="color: var(--text-muted); font-size: 0.86rem; margin: 4px 0 14px 0;">
        ${isAr 
          ? 'نتائج قراءة المقياس المغروس في التربة: نوع التربة، نواقص العناصر، والمحاصيل والفواكه التي يناسب زراعتها أو لا يناسبها.'
          : 'Live inserted soil probe readout: soil classification, nutrient deficiencies, and suitable vs. unsuitable crops.'}
      </p>

      <div style="display: flex; flex-direction: column; gap: 14px;">
        <div style="display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;">
          <label class="form-label" style="margin: 0;">${isAr ? 'قطاع الفحص الحقلي:' : 'Target Field Zone:'}</label>
          <select class="form-select" style="width: 220px;" onchange="App.openCropSuitabilityModal(this.value)">
            <option value="1" ${preselectedZone == '1' ? 'selected' : ''}>Zone A - ${isAr ? 'القطاع الشمالي' : 'North Sector'}</option>
            <option value="2" ${preselectedZone == '2' ? 'selected' : ''}>Zone A - ${isAr ? 'القطاع الجنوبي' : 'South Sector'}</option>
            <option value="3" ${preselectedZone == '3' ? 'selected' : ''}>Zone B - ${isAr ? 'القطاع الشرقي' : 'East Sector'}</option>
            <option value="4" ${preselectedZone == '4' ? 'selected' : ''}>Zone C - ${isAr ? 'القطاع الغربي' : 'West Sector'}</option>
          </select>
        </div>

        <!-- Soil Type & Probe Summary -->
        <div style="background: rgba(16, 185, 129, 0.08); padding: 14px 16px; border-radius: 12px; border: 1.5px solid rgba(16, 185, 129, 0.28);">
          <div style="font-size: 0.78rem; color: var(--text-muted); font-weight: 700;">${isAr ? 'نوع التربة المشخّص على شاشة الجهاز:' : 'Detected Soil Classification:'}</div>
          <div style="font-size: 1.1rem; font-weight: 800; color: #059669; margin-top: 2px;">${soilType}</div>
          <div style="font-size: 0.8rem; color: var(--text-muted); margin-top: 6px;">
            pH: <strong>${m.ph}</strong> &nbsp;•&nbsp; EC: <strong>${m.ec} mS/cm</strong> &nbsp;•&nbsp; NPK: <strong>${m.nitrogen}/${m.phosphorus}/${m.potassium} mg/kg</strong>
          </div>
        </div>

        <!-- Deficiencies -->
        <div>
          <strong style="font-size: 0.88rem; display: block; margin-bottom: 6px;">${isAr ? 'نواقص واحتياجات التربة:' : 'Soil Nutrient Deficiencies & Needs:'}</strong>
          ${defs.map(d => `<div style="font-size: 0.83rem; padding: 8px 12px; background: var(--bg-surface-elevated); border-radius: 8px; margin-bottom: 6px; border-inline-start: 3px solid #F59E0B;">• ${d}</div>`).join('')}
        </div>

        <!-- Suitable Crops -->
        <div>
          <strong style="font-size: 0.88rem; color: #059669; display: block; margin-bottom: 6px;">
            ✓ ${isAr ? 'يناسب هذه التربة زراعة المحاصيل والفواكه التالية:' : 'Suitable Crops & Fruits to Plant:'}
          </strong>
          <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(195px, 1fr)); gap: 8px;">
            ${suit.map(c => `
              <div style="padding: 9px 12px; border-radius: 10px; background: rgba(16, 185, 129, 0.07); border: 1px solid rgba(16, 185, 129, 0.25);">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                  <strong style="font-size: 0.86rem; color: var(--text-main);">${isAr ? c.name_ar : c.name_en}</strong>
                  <span class="badge badge-optimal" style="font-size: 0.72rem;">${c.match_percent}%</span>
                </div>
                <div style="font-size: 0.75rem; color: var(--text-muted); margin-top: 3px;">${isAr ? c.reason_ar : c.reason_en}</div>
              </div>
            `).join('')}
          </div>
        </div>

        <!-- Unsuitable Crops -->
        <div>
          <strong style="font-size: 0.88rem; color: #DC2626; display: block; margin-bottom: 6px;">
            ✗ ${isAr ? 'لا يناسب هذه التربة زراعة:' : 'Unsuitable Crops (Avoid Planting):'}
          </strong>
          <div style="display: flex; flex-direction: column; gap: 6px;">
            ${unsuit.map(c => `
              <div style="padding: 9px 12px; border-radius: 10px; background: rgba(239, 68, 68, 0.06); border: 1px solid rgba(239, 68, 68, 0.22);">
                <strong style="font-size: 0.85rem; color: #DC2626;">${isAr ? c.name_ar : c.name_en}</strong>
                <div style="font-size: 0.77rem; color: var(--text-muted); margin-top: 2px;">${isAr ? c.reason_ar : c.reason_en}</div>
              </div>
            `).join('')}
          </div>
        </div>

        <div style="display: flex; justify-content: flex-end; gap: 10px; margin-top: 6px;">
          <button type="button" class="btn btn-primary" onclick="document.getElementById('generic-modal').classList.remove('active')">
            ${isAr ? 'تم الاطلاع' : 'Done'}
          </button>
        </div>
      </div>
    `;
  },

  // -------------------------------------------------------------
  // SCREEN 6: PLANT HEALTH / DISEASE DETECTION (Figure 6-13)
  // -------------------------------------------------------------
  async renderPlantHealth(container) {
    container.innerHTML = this.getLoadingHTML();

    const histRes = await API.plantHealth.getHistory();
    const history = histRes.history || [];
    const isSoilAr = I18N.currentLang === 'ar';
    const latestScan = history[0] || {};
    const dispImg = latestScan.image_url || '/assets/leaves/early_blight_sample.jpg';
    const dispDisease = latestScan.disease_name
      ? (isSoilAr ? I18N.translateDisease(latestScan.disease_name) : latestScan.disease_name)
      : (isSoilAr ? 'اللفحة المبكرة' : 'Early Blight');
    const dispSci = latestScan.scientific_name || 'Alternaria solani';
    const dispConf = latestScan.confidence ? `${Math.round(latestScan.confidence)}%` : '94%';
    const dispRec = latestScan.recommendation || (isSoilAr
      ? 'تقليل مستوى التسميد، إزالة الأوراق المصابة، وسقاية جذور النبتة لمدة 3 أيام.'
      : 'Reduce fertilizer level, prune affected leaves, and water plant roots for 3 days.');

    container.innerHTML = `
      <div class="api-sync-banner">
        <div style="display: inline-flex; align-items: center; gap: 8px;">
          <span class="badge-dot" style="display: inline-block; background: #10B981;"></span>
          <strong>${isSoilAr ? 'كاميرا تشخيص النبات:' : 'Plant AI Camera:'}</strong>
          <span class="ltr-token" style="font-weight: 700; color: var(--primary);">PIQ-2026-001</span>
          <span style="color: var(--text-muted);">${isSoilAr ? '• الصور والتشخيص عبر API' : '• Images & Diagnosis via API'}</span>
        </div>
        <button class="btn btn-sm btn-secondary" onclick="App.renderScreen('plant-health')" style="padding: 4px 10px; font-size: 0.76rem;">
          ${Icons.refresh} ${isSoilAr ? 'تحديث من الجهاز' : 'Sync Device'}
        </button>
      </div>

      <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px; flex-wrap: wrap; gap: 12px;">
        <div>
          <h2 style="font-size: 1.75rem; font-weight: 800;" data-i18n="disease_title">${I18N.t('disease_title')}</h2>
          <p style="color: var(--text-muted); font-size: 0.9rem;" data-i18n="disease_sub">${I18N.t('disease_sub')}</p>
        </div>
        <button class="btn btn-primary" onclick="App.triggerFieldScan()" id="btn-field-scan" data-i18n="trigger_field_scan">
          ${Icons.camera} ${I18N.t('trigger_field_scan')}
        </button>
      </div>

      <!-- Upload Analysis & Result Card Row -->
      <div class="grid-half">
        <!-- Manual Image Upload Box -->
        <div class="card">
          <div class="card-header">
            <div>
              <div class="card-title" data-i18n="manual_analysis">${I18N.t('manual_analysis')}</div>
              <div class="card-sub" data-i18n="manual_sub">${I18N.t('manual_sub')}</div>
            </div>
          </div>

          <div style="border: 2px dashed var(--border-color); border-radius: var(--radius-lg); padding: 36px 20px; text-align: center; cursor: pointer; transition: border-color var(--transition-fast);" id="drop-zone" onclick="document.getElementById('leaf-file-input').click()">
            <div class="brand-icon-wrapper" style="width: 50px; height: 50px; margin-inline: auto; margin-bottom: 14px;">${Icons.plantHealth}</div>
            <strong style="display: block; font-size: 1.05rem;" data-i18n="drag_drop">${I18N.t('drag_drop')}</strong>
            <p style="color: var(--text-dim); font-size: 0.85rem; margin-top: 4px;" data-i18n="click_browse">${I18N.t('click_browse')}</p>
            <div style="margin-top: 14px; font-size: 0.75rem; color: var(--text-dim);" data-i18n="supports_formats">${I18N.t('supports_formats')}</div>
            <input type="file" id="leaf-file-input" style="display: none;" accept="image/*" onchange="App.handleLeafUpload(this)">
          </div>

          <button class="btn btn-primary" style="width: 100%; margin-top: 16px;" onclick="App.runDefaultLeafAnalysis()" id="btn-analyze-leaf" data-i18n="analyze_image">
            ${Icons.leaf} ${I18N.t('analyze_image')} →
          </button>
        </div>

        <!-- AI Diagnostic Result Card -->
        <div class="card" id="ai-result-card" style="padding: 0; overflow: hidden;">
          <div style="position: relative; height: 160px; background-color: #000;">
            <img src="${dispImg}" alt="Leaf Sample" style="width: 100%; height: 100%; object-fit: cover;" id="res-leaf-img">
            <span class="badge badge-critical" style="position: absolute; bottom: 12px; inset-inline-start: 12px;" data-i18n="disease_detected">${I18N.t('disease_detected')}</span>
          </div>

          <div style="padding: 20px;">
            <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 12px;">
              <div>
                <h3 style="font-size: 1.35rem; font-weight: 800;" id="res-disease-name">${dispDisease}</h3>
                <div style="color: var(--text-muted); font-size: 0.88rem; font-style: italic;" id="res-scientific-name"><span class="ltr-token">${dispSci}</span></div>
              </div>
              <div style="text-align: end;">
                <div style="font-size: 0.75rem; color: var(--text-dim); text-transform: uppercase;" data-i18n="confidence">${I18N.t('confidence')}</div>
                <div style="font-size: 1.8rem; font-weight: 800; color: #EF4444;" id="res-confidence"><span class="ltr-token">${dispConf}</span></div>
              </div>
            </div>

            <div style="background-color: var(--bg-surface-elevated); border-inline-start: 4px solid var(--primary); padding: 12px; border-radius: var(--radius-sm); margin-bottom: 16px;">
              <strong style="color: var(--primary); font-size: 0.85rem;" data-i18n="recommended_action">${I18N.t('recommended_action')}</strong>
              <p style="font-size: 0.85rem; color: var(--text-main); margin-top: 4px; line-height: 1.5;" id="res-recommendation">${dispRec}</p>
            </div>

            <div style="display: flex; justify-content: space-between; align-items: center;">
              <div style="font-size: 0.8rem; color: var(--text-dim);">${isSoilAr ? 'مستلم من كاميرا الجهاز PIQ-2026-001' : 'Captured by PIQ-2026-001'}</div>
              <button class="btn btn-sm btn-secondary" onclick="App.openLeafDiagnosticModal()" data-i18n="view_details">${I18N.t('view_details')}</button>
            </div>
          </div>
        </div>
      </div>

      <!-- Recent Detections History Table -->
      <div class="card" style="margin-top: 24px;">
        <div class="card-header">
          <div class="card-title" data-i18n="recent_detections_history">${I18N.t('recent_detections_history')}</div>
          <input type="text" class="form-input" style="width: 220px; font-size: 0.82rem;" placeholder="${I18N.t('search_diseases')}" oninput="App.searchDiseaseHistory(this.value)">
        </div>

        <div class="table-responsive">
          <table class="data-table">
            <thead>
              <tr>
                <th data-i18n="image">${I18N.t('image')}</th>
                <th data-i18n="disease_status">${I18N.t('disease_status')}</th>
                <th data-i18n="location">${I18N.t('location')}</th>
                <th data-i18n="confidence">${I18N.t('confidence')}</th>
                <th data-i18n="date_time">${I18N.t('date_time')}</th>
                <th data-i18n="actions">${I18N.t('actions')}</th>
              </tr>
            </thead>
            <tbody id="disease-history-tbody">
              ${history.map((h, idx) => `
                <tr>
                  <td>
                    <img src="${h.image_url}" alt="Leaf" style="width: 40px; height: 40px; border-radius: var(--radius-sm); object-fit: cover;" onerror="this.onerror=null;this.src='/assets/leaves/early_blight_sample.jpg';">
                  </td>
                  <td>
                    <strong>${I18N.translateDisease(h.disease_name)}</strong>
                    <div style="font-size: 0.75rem; color: ${h.health_status === 'HEALTHY' ? '#10B981' : (h.health_status === 'AT_RISK' ? '#F59E0B' : '#EF4444')};">
                      ${I18N.translateHealthStatus(h.health_status)}
                    </div>
                  </td>
                  <td>${I18N.translateZone(h.location || 'Zone B, Row 4')}</td>
                  <td><span class="badge ${h.confidence >= 90 ? 'badge-optimal' : 'badge-warning'}">${h.confidence}%</span></td>
                  <td style="color: var(--text-dim);">${h.timestamp ? h.timestamp.substring(0, 16) : 'Today'}</td>
                  <td>
                    <button class="btn btn-sm btn-secondary" onclick="App.openHistoryLeafModal(${idx})" data-i18n="review">
                      ${I18N.t('review')}
                    </button>
                  </td>
                </tr>
              `).join('')}
            </tbody>
          </table>
        </div>
      </div>
    `;

    this.cachedDiseaseHistory = history;
  },

  openHistoryLeafModal(idx) {
    if (!this.cachedDiseaseHistory || !this.cachedDiseaseHistory[idx]) return;
    const item = this.cachedDiseaseHistory[idx];
    this.openLeafDiagnosticModal({
      image_url: item.image_url,
      analysis: {
        disease_name: item.disease_name,
        scientific_name: item.scientific_name,
        confidence: item.confidence,
        recommendation: item.recommendation,
        health_status: item.health_status
      }
    });
  },

  searchDiseaseHistory(query) {
    const q = (query || '').toLowerCase().trim();
    const tbody = document.getElementById('disease-history-tbody');
    if (!tbody || !this.cachedDiseaseHistory) return;

    const filtered = this.cachedDiseaseHistory.filter(h => {
      const name = (h.disease_name || '').toLowerCase();
      const sci = (h.scientific_name || '').toLowerCase();
      const loc = (h.location || '').toLowerCase();
      const status = (h.health_status || '').toLowerCase();
      return name.includes(q) || sci.includes(q) || loc.includes(q) || status.includes(q);
    });

    tbody.innerHTML = filtered.map((h, idx) => `
      <tr>
        <td>
          <img src="${h.image_url}" alt="Leaf" style="width: 40px; height: 40px; border-radius: var(--radius-sm); object-fit: cover;" onerror="this.onerror=null;this.src='/assets/leaves/early_blight_sample.jpg';">
        </td>
        <td>
          <strong>${I18N.translateDisease(h.disease_name)}</strong>
          <div style="font-size: 0.75rem; color: ${h.health_status === 'HEALTHY' ? '#10B981' : (h.health_status === 'AT_RISK' ? '#F59E0B' : '#EF4444')};">
            ${I18N.translateHealthStatus(h.health_status)}
          </div>
        </td>
        <td>${I18N.translateZone(h.location || 'Zone B, Row 4')}</td>
        <td><span class="badge ${h.confidence >= 90 ? 'badge-optimal' : 'badge-warning'}">${h.confidence}%</span></td>
        <td style="color: var(--text-dim);">${h.timestamp ? h.timestamp.substring(0, 16) : 'Today'}</td>
        <td>
          <button class="btn btn-sm btn-secondary" onclick="App.openHistoryLeafModal(${idx})" data-i18n="review">
            ${I18N.t('review')}
          </button>
        </td>
      </tr>
    `).join('');
  },

  openLeafDiagnosticModal(customResult = null) {
    const res = customResult || this.currentLeafResult || {
      image_url: '/assets/leaves/early_blight_sample.jpg',
      analysis: {
        disease_name: 'Early Blight',
        disease_name_ar: 'اللفحة المبكرة (Early Blight)',
        scientific_name: 'Alternaria solani',
        health_status: 'DISEASED',
        confidence: 94.0,
        recommendation: 'Apply copper-based fungicide immediately. Remove and destroy affected leaves. Avoid overhead watering to reduce foliage moisture.',
        recommendation_ar: 'رش مبيد فطري نحاسي فوراً. إزالة وإتلاف الأوراق المصابة لتفادي انتشار العدوى. تجنب الري بالرش العلوي للحد من رطوبة الأوراق.'
      }
    };

    const modalBox = document.getElementById('generic-modal-box');
    const modal = document.getElementById('generic-modal');
    if (!modalBox || !modal) return;

    const isAr = I18N.isArabic();
    const a = res.analysis || {};
    const dName = isAr ? (a.disease_name_ar || a.disease_name) : a.disease_name;
    const rec = isAr ? (a.recommendation_ar || a.recommendation) : a.recommendation;

    modalBox.innerHTML = `
      <div class="modal-header">
        <div style="display: flex; align-items: center; gap: 10px;">
          <div style="color: var(--primary);">${Icons.plantHealth}</div>
          <h3 class="modal-title">${isAr ? 'التقرير الطيفي لتشخيص أمراض النبات' : 'Leaf Spectral Disease Diagnostics'}</h3>
        </div>
        <button class="modal-close-btn" onclick="document.getElementById('generic-modal').classList.remove('active')">&times;</button>
      </div>

      <div style="padding: 10px 0;">
        <div style="display: grid; grid-template-columns: 140px 1fr; gap: 16px; margin-bottom: 20px; align-items: center;">
          <img src="${res.image_url}" alt="Leaf Scan" style="width: 140px; height: 140px; border-radius: var(--radius-md); object-fit: cover; border: 2px solid var(--border-color);" onerror="this.onerror=null;this.src='/assets/leaves/early_blight_sample.jpg';">
          <div>
            <div style="display: flex; align-items: center; gap: 8px;">
              <span class="badge ${a.health_status === 'HEALTHY' ? 'badge-optimal' : 'badge-critical'}">${I18N.translateHealthStatus(a.health_status || 'DISEASED')}</span>
              <span style="font-size: 0.8rem; color: var(--text-dim);">${isAr ? 'دقة التشخيص:' : 'Confidence:'} <strong>${a.confidence}%</strong></span>
            </div>
            <h3 style="font-size: 1.3rem; font-weight: 800; color: var(--text-main); margin: 6px 0 2px 0;">${dName}</h3>
            <div style="font-size: 0.88rem; font-style: italic; color: var(--text-muted);">${a.scientific_name || 'Alternaria solani'}</div>
          </div>
        </div>

        <div style="background: var(--bg-surface-elevated); border-inline-start: 4px solid var(--primary); padding: 14px 16px; border-radius: var(--radius-sm); margin-bottom: 18px;">
          <strong style="color: var(--primary); font-size: 0.88rem;">${I18N.t('recommended_action')}</strong>
          <p style="font-size: 0.88rem; color: var(--text-main); margin-top: 6px; line-height: 1.6;">${rec}</p>
        </div>

        <div style="display: flex; justify-content: flex-end; gap: 10px; border-top: 1px solid var(--border-color); padding-top: 16px;">
          <button class="btn btn-secondary" onclick="document.getElementById('generic-modal').classList.remove('active')">
            ${isAr ? 'إغلاق' : 'Close'}
          </button>
          <button class="btn btn-primary" onclick="App.consultAIForDisease('${a.disease_name}')" style="display: flex; align-items: center; gap: 6px;">
            ${Icons.sparkles} <span>${isAr ? 'استشارة المرشد الذكي PlantIQ AI' : 'Consult PlantIQ AI'}</span>
          </button>
        </div>
      </div>
    `;

    modal.classList.add('active');
  },

  consultAIForDisease(diseaseName) {
    document.getElementById('generic-modal').classList.remove('active');
    this.navigate('ai-chat');
    setTimeout(() => {
      const input = document.getElementById('ai-chat-input');
      if (input) {
        input.value = I18N.isArabic()
          ? `تم رصد أعراض مرض (${diseaseName}) في حقل المزرعة. ما هي أفضل خطة علاجية متكاملة وجدول الرش الموصى به؟`
          : `Symptoms of (${diseaseName}) were detected in the field. What is the recommended integrated spray schedule and treatment plan?`;
        input.focus();
      }
    }, 400);
  },

  async handleLeafUpload(input) {
    if (!input.files || !input.files[0]) return;
    const file = input.files[0];
    const formData = new FormData();
    formData.append('image', file);

    const btn = document.getElementById('btn-analyze-leaf');
    btn.disabled = true;
    btn.textContent = I18N.t('btn_loading');

    const res = await API.plantHealth.analyze(formData);
    btn.disabled = false;
    btn.textContent = I18N.t('analyze_image');

    if (res.success) {
      this.currentLeafResult = res;
      const isAr = I18N.isArabic();
      const a = res.analysis || {};
      document.getElementById('res-leaf-img').src = res.image_url;
      document.getElementById('res-disease-name').textContent = isAr ? (a.disease_name_ar || a.disease_name) : a.disease_name;
      document.getElementById('res-scientific-name').textContent = a.scientific_name;
      document.getElementById('res-confidence').textContent = `${a.confidence}%`;
      document.getElementById('res-recommendation').textContent = isAr ? (a.recommendation_ar || a.recommendation) : a.recommendation;
      this.showToast(isAr ? `اكتمل الفحص: تم تشخيص ${a.disease_name_ar || a.disease_name}` : `Analysis complete: ${a.disease_name} diagnosed.`, 'optimal');
    }
  },

  async runDefaultLeafAnalysis() {
    const formData = new FormData();
    const btn = document.getElementById('btn-analyze-leaf');
    btn.disabled = true;
    btn.textContent = I18N.t('btn_loading');

    const res = await API.plantHealth.analyze(formData);
    btn.disabled = false;
    btn.textContent = I18N.t('analyze_image');

    if (res.success) {
      this.currentLeafResult = res;
      const isAr = I18N.isArabic();
      const a = res.analysis || {};
      document.getElementById('res-leaf-img').src = res.image_url;
      document.getElementById('res-disease-name').textContent = isAr ? (a.disease_name_ar || a.disease_name) : a.disease_name;
      document.getElementById('res-scientific-name').textContent = a.scientific_name;
      document.getElementById('res-confidence').textContent = `${a.confidence}%`;
      document.getElementById('res-recommendation').textContent = isAr ? (a.recommendation_ar || a.recommendation) : a.recommendation;
      this.showToast(isAr ? `اكتمل الفحص: تم تشخيص ${a.disease_name_ar || a.disease_name} (${a.confidence}%)` : `Analysis complete: ${a.disease_name} (${a.confidence}%)`, 'optimal');
    }
  },

  async triggerFieldScan() {
    const btn = document.getElementById('btn-field-scan');
    btn.disabled = true;
    btn.textContent = I18N.t('btn_loading');
    const res = await API.plantHealth.triggerFieldScan();
    btn.disabled = false;
    btn.textContent = I18N.t('trigger_field_scan');
    if (res.success) {
      this.showToast(res.message, 'optimal');
    }
  },

  // -------------------------------------------------------------
  // SCREEN 7: PEST DETECTION & ACOUSTIC DETERRENT (Figure 6-14)
  // -------------------------------------------------------------
  async renderPest(container) {
    container.innerHTML = this.getLoadingHTML();

    const res = await API.pest.getStatus();
    const st = res.cameras || [];
    const cam0 = st[0] || {};
    const settings = res.settings || { auto_trigger: true, smart_pattern: true, sensitivity: 'MEDIUM' };

    const isSoilAr = I18N.currentLang === 'ar';
    const isAr = isSoilAr;
    const sensLabel = isAr
      ? (settings.sensitivity === 'HIGH' ? 'مرتفعة' : (settings.sensitivity === 'LOW' ? 'منخفضة' : 'متوسطة'))
      : settings.sensitivity;
    const detectedLabel = cam0.detected_object
      ? `${isAr ? 'طائر مرصود' : 'Bird'} (${Math.round(cam0.confidence || 91)}%)`
      : `${isAr ? 'طائر مرصود' : 'Bird'} (89%)`;

    container.innerHTML = `
      <div class="api-sync-banner">
        <div style="display: inline-flex; align-items: center; gap: 8px;">
          <span class="badge-dot" style="display: inline-block; background: #10B981;"></span>
          <strong>${isSoilAr ? 'وحدة الردع الصوتي:' : 'Acoustic Deterrent:'}</strong>
          <span class="ltr-token" style="font-weight: 700; color: var(--primary);">PIQ-2026-001</span>
          <span style="color: var(--text-muted);">${isSoilAr ? '• ترددات فوق صوتية عبر API' : '• Ultrasonic API'}</span>
        </div>
        <button class="btn btn-sm btn-secondary" onclick="App.renderScreen('pest')" style="padding: 4px 10px; font-size: 0.76rem;">
          ${Icons.refresh} ${isSoilAr ? 'تحديث من الجهاز' : 'Sync Device'}
        </button>
      </div>

      <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px; flex-wrap: wrap; gap: 12px;">
        <div>
          <h2 style="font-size: 1.75rem; font-weight: 800;" data-i18n="pest_title">${I18N.t('pest_title')}</h2>
          <p style="color: var(--text-muted); font-size: 0.9rem;" data-i18n="pest_sub">${I18N.t('pest_sub')}</p>
        </div>
        <div style="display: flex; align-items: center; gap: 8px;">
          <span style="font-size: 0.85rem; color: var(--text-dim);" data-i18n="system_status">${I18N.t('system_status')}:</span>
          <span class="badge badge-optimal" data-i18n="active_monitoring">● ${I18N.t('active_monitoring')}</span>
        </div>
      </div>

      <!-- Camera Surveillance Grid -->
      <div class="grid-half">
        <div class="card" style="padding: 14px;">
          <div class="camera-card">
            <img src="/assets/pests/bird_camera_feed.jpg" alt="PIQ-2026-001 Bird Cam" class="camera-feed-img">
            <div class="camera-overlay-header">
              <span class="live-pill">${isAr ? 'بث API' : 'LIVE API'}</span>
              <span class="ltr-token" style="background: rgba(0,0,0,0.6); color: #FFF; font-size: 0.75rem; padding: 2px 8px; border-radius: var(--radius-sm); font-weight: 600;">PIQ-2026-001 • Bird Cam</span>
            </div>
            <div class="bounding-box-ai" style="top: 30%; left: 45%; width: 28%; height: 45%;">
              <span class="bounding-box-label">${detectedLabel}</span>
            </div>
          </div>

          <div style="display: flex; justify-content: space-between; align-items: center; margin-top: 14px; padding-inline: 6px; flex-wrap: wrap; gap: 8px;">
            <div style="display: flex; align-items: center; gap: 10px;">
              <div class="kpi-icon-pill red" style="width: 36px; height: 36px;">${Icons.speaker}</div>
              <div>
                <div style="font-weight: 700; font-size: 0.9rem;" data-i18n="acoustic_deterrent">${I18N.t('acoustic_deterrent')}</div>
                <div style="font-size: 0.78rem; color: var(--status-critical);">${I18N.t('currently_active_pattern_b')}</div>
              </div>
            </div>
            <div style="display: flex; gap: 6px;">
              <button class="btn btn-sm btn-secondary" onclick="App.openAcousticDeterrentModal('PIQ-2026-001')" title="Tune Pattern">
                ${Icons.speaker}
              </button>
              <button class="btn btn-sm btn-danger" onclick="App.stopAcousticDeterrent('PIQ-2026-001')" id="btn-stop-sound" data-i18n="stop_sound">
                ${Icons.speakerMute} ${I18N.t('stop_sound')}
              </button>
            </div>
          </div>
        </div>

        <div class="card" style="padding: 14px;">
          <div class="camera-card">
            <img src="/assets/pests/tomato_camera_feed.jpg" alt="PIQ-2026-001 Canopy Cam" class="camera-feed-img">
            <div class="camera-overlay-header">
              <span class="live-pill">${isAr ? 'متصل' : 'LIVE'}</span>
              <span class="ltr-token" style="background: rgba(0,0,0,0.6); color: #FFF; font-size: 0.75rem; padding: 2px 8px; border-radius: var(--radius-sm); font-weight: 600;">PIQ-2026-001 • Canopy Cam</span>
            </div>
          </div>

          <div style="display: flex; justify-content: space-between; align-items: center; margin-top: 14px; padding-inline: 6px;">
            <div style="display: flex; align-items: center; gap: 10px;">
              <div class="kpi-icon-pill blue" style="width: 36px; height: 36px;">${Icons.speaker}</div>
              <div>
                <div style="font-weight: 700; font-size: 0.9rem;" data-i18n="acoustic_deterrent">${I18N.t('acoustic_deterrent')}</div>
                <div style="font-size: 0.78rem; color: var(--text-dim);" data-i18n="standby">${I18N.t('standby')}</div>
              </div>
            </div>
            <button class="btn btn-sm btn-primary" onclick="App.openAcousticDeterrentModal('PIQ-2026-001')" data-i18n="test_sound">
              ${Icons.speaker} ${I18N.t('test_sound')}
            </button>
          </div>
        </div>
      </div>

      <!-- Deterrent Settings & Weekly Activity Heatmap Row -->
      <div class="grid-half">
        <!-- Deterrent Settings Card -->
        <div class="card">
          <div class="card-header">
            <div class="card-title" data-i18n="deterrent_settings">${I18N.t('deterrent_settings')}</div>
          </div>

          <div style="display: flex; flex-direction: column; gap: 16px;">
            <div style="display: flex; justify-content: space-between; align-items: center;">
              <div>
                <strong style="font-size: 0.92rem;" data-i18n="auto_trigger">${I18N.t('auto_trigger')}</strong>
                <div style="font-size: 0.8rem; color: var(--text-dim);" data-i18n="auto_trigger_sub">${I18N.t('auto_trigger_sub')}</div>
              </div>
              <input type="checkbox" id="setting-auto-trigger" ${settings.auto_trigger ? 'checked' : ''} onchange="App.savePestSettings()" style="width: 20px; height: 20px; accent-color: var(--primary);">
            </div>

            <div style="display: flex; justify-content: space-between; align-items: center;">
              <div>
                <strong style="font-size: 0.92rem;" data-i18n="smart_pattern">${I18N.t('smart_pattern')}</strong>
                <div style="font-size: 0.8rem; color: var(--text-dim);" data-i18n="smart_pattern_sub">${I18N.t('smart_pattern_sub')}</div>
              </div>
              <input type="checkbox" id="setting-smart-pattern" ${settings.smart_pattern ? 'checked' : ''} onchange="App.savePestSettings()" style="width: 20px; height: 20px; accent-color: var(--primary);">
            </div>

            <div>
              <div style="display: flex; justify-content: space-between; font-size: 0.85rem; margin-bottom: 6px;">
                <span data-i18n="sensitivity_level">${I18N.t('sensitivity_level')}</span>
                <strong style="color: var(--primary);" id="sens-label">${sensLabel}</strong>
              </div>
              <input type="range" min="1" max="3" value="${settings.sensitivity === 'LOW' ? 1 : (settings.sensitivity === 'HIGH' ? 3 : 2)}" class="form-input" style="padding: 0;" onchange="App.handleSensitivityChange(this.value)">
              <div style="display: flex; justify-content: space-between; font-size: 0.72rem; color: var(--text-dim); margin-top: 4px;">
                <span data-i18n="low">${I18N.t('low')}</span>
                <span data-i18n="medium">${I18N.t('medium')}</span>
                <span data-i18n="high">${I18N.t('high')}</span>
              </div>
            </div>
          </div>
        </div>

        <!-- Weekly Activity Heatmap Bar Chart -->
        <div class="card">
          <div class="card-header">
            <div>
              <div class="card-title" data-i18n="activity_heatmap">${I18N.t('activity_heatmap')}</div>
              <div class="card-sub" style="color: #F59E0B;">${isAr ? 'ذروة النشاط: 06:00 - 08:00 صباحاً' : 'High Activity: 06:00 - 08:00 AM'}</div>
            </div>
          </div>

          <div style="display: flex; align-items: flex-end; justify-content: space-between; height: 160px; padding-inline: 12px; padding-top: 10px;">
            ${(I18N.currentLang === 'ar' ? ['الإثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد'] : ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']).map((day, i) => {
              const heights = [35, 60, 25, 75, 70, 95, 45];
              return `
                <div style="display: flex; flex-direction: column; align-items: center; gap: 8px; flex: 1;">
                  <div style="width: 24px; height: ${heights[i]}px; background-color: var(--primary); border-radius: var(--radius-sm); transition: height 0.5s ease;"></div>
                  <span style="font-size: 0.75rem; color: var(--text-dim);">${day}</span>
                </div>
              `;
            }).join('')}
          </div>
        </div>
      </div>
    `;
  },

  openAcousticDeterrentModal(deviceId = 'SN-101') {
    const modalBox = document.getElementById('generic-modal-box');
    const modal = document.getElementById('generic-modal');
    if (!modalBox || !modal) return;

    const isAr = I18N.isArabic();

    modalBox.innerHTML = `
      <div class="modal-header">
        <div style="display: flex; align-items: center; gap: 10px;">
          <div style="color: #EF4444;">${Icons.speaker}</div>
          <h3 class="modal-title">${I18N.t('acoustic_control_title')}</h3>
        </div>
        <button class="modal-close-btn" onclick="document.getElementById('generic-modal').classList.remove('active')">&times;</button>
      </div>

      <p style="color: var(--text-muted); font-size: 0.88rem; margin: 4px 0 16px 0;">
        ${I18N.t('acoustic_sub')}
      </p>

      <!-- Animated Soundwave Visualization -->
      <div style="background: #0F172A; border-radius: var(--radius-md); padding: 18px; text-align: center; margin-bottom: 18px; position: relative; overflow: hidden;">
        <div style="display: flex; align-items: center; justify-content: center; gap: 4px; height: 50px;">
          <div style="width: 4px; height: 18px; background: #10B981; border-radius: 2px; animation: pulse 0.8s infinite alternate ease-in-out;"></div>
          <div style="width: 4px; height: 35px; background: #06B6D4; border-radius: 2px; animation: pulse 0.6s infinite alternate ease-in-out 0.1s;"></div>
          <div style="width: 4px; height: 48px; background: #3B82F6; border-radius: 2px; animation: pulse 0.7s infinite alternate ease-in-out 0.2s;"></div>
          <div style="width: 4px; height: 28px; background: #F59E0B; border-radius: 2px; animation: pulse 0.5s infinite alternate ease-in-out 0.3s;"></div>
          <div style="width: 4px; height: 45px; background: #EF4444; border-radius: 2px; animation: pulse 0.9s infinite alternate ease-in-out 0.15s;"></div>
          <div style="width: 4px; height: 32px; background: #10B981; border-radius: 2px; animation: pulse 0.6s infinite alternate ease-in-out 0.25s;"></div>
          <div style="width: 4px; height: 20px; background: #06B6D4; border-radius: 2px; animation: pulse 0.8s infinite alternate ease-in-out 0.05s;"></div>
        </div>
        <div style="display: flex; justify-content: space-between; font-size: 0.75rem; color: #94A3B8; margin-top: 8px;">
          <span>${isAr ? 'العقدة النشطة:' : 'Target Node:'} <strong style="color: #FFF;">${deviceId}</strong></span>
          <span>${isAr ? 'مستوى الصوت:' : 'SPL Level:'} <strong style="color: #38BDF8;">108 dB</strong></span>
        </div>
      </div>

      <div style="display: flex; flex-direction: column; gap: 14px;">
        <div class="form-group">
          <label class="form-label">${I18N.t('frequency_pattern')}</label>
          <select class="form-select" id="deterrent-pattern-select">
            <option value="Pattern B">${isAr ? 'نمط B: تردد فوق صوتي غير مسموع للبشر (22.5 kHz - يزعج الطيور والحيوانات الضارة فتهرب فوراً)' : 'Pattern B: Human-Inaudible Ultrasonic Wave (22.5 kHz - Repels Birds & Animals)'}</option>
            <option value="Pattern A">${isAr ? 'نمط A: تردد المفترس الطبيعي المخصص لكل طائر (4.5 kHz - طرد أسراب الطيور)' : 'Pattern A: Species-Specific Predator Frequency (4.5 kHz - Bird Flock Deterrent)'}</option>
            <option value="Pattern C">${isAr ? 'نمط C: مسح ترددي فوق صوتي متغير (18 - 28 kHz - منع اعتياد الكائنات الضارة)' : 'Pattern C: Dynamic Ultrasonic Sweep (18-28 kHz - Anti-Habituation)'}</option>
          </select>
        </div>

        <div class="form-group">
          <label class="form-label">${isAr ? 'مدة إطلاق النبضة الصوتية' : 'Emission Duration'}</label>
          <div style="display: flex; gap: 8px;">
            <button type="button" class="btn btn-primary pest-dur-btn" onclick="App.setPestDuration(5, this)">5s</button>
            <button type="button" class="btn btn-secondary pest-dur-btn" onclick="App.setPestDuration(15, this)">15s</button>
            <button type="button" class="btn btn-secondary pest-dur-btn" onclick="App.setPestDuration(30, this)">30s</button>
            <button type="button" class="btn btn-secondary pest-dur-btn" onclick="App.setPestDuration(60, this)">60s</button>
          </div>
          <input type="hidden" id="pest-duration-val" value="5">
        </div>

        <div style="display: flex; justify-content: flex-end; gap: 10px; margin-top: 10px;">
          <button type="button" class="btn btn-secondary" onclick="document.getElementById('generic-modal').classList.remove('active')">
            ${isAr ? 'إلغاء' : 'Cancel'}
          </button>
          <button type="button" class="btn btn-primary" id="btn-broadcast-sound" onclick="App.executeAcousticDeterrent('${deviceId}')" style="display: flex; align-items: center; gap: 6px;">
            ${Icons.speaker} <span>${I18N.t('broadcast_sound_now')}</span>
          </button>
        </div>
      </div>
    `;

    modal.classList.add('active');
  },

  setPestDuration(secs, btnElem) {
    document.getElementById('pest-duration-val').value = secs;
    document.querySelectorAll('.pest-dur-btn').forEach(b => {
      b.classList.remove('btn-primary');
      b.classList.add('btn-secondary');
    });
    btnElem.classList.remove('btn-secondary');
    btnElem.classList.add('btn-primary');
  },

  async executeAcousticDeterrent(deviceId) {
    const btn = document.getElementById('btn-broadcast-sound');
    const pattern = document.getElementById('deterrent-pattern-select')?.value || 'Pattern B';
    const duration = parseInt(document.getElementById('pest-duration-val')?.value || 5);

    if (btn) {
      btn.disabled = true;
      btn.textContent = I18N.t('btn_loading');
    }

    const res = await API.pest.triggerDeterrent(deviceId, pattern, duration);
    if (btn) {
      btn.disabled = false;
      btn.textContent = I18N.t('broadcast_sound_now');
    }

    document.getElementById('generic-modal').classList.remove('active');
    const isAr = I18N.isArabic();
    this.showToast(isAr ? `تم إطلاق الموجة الصوتية (${pattern}) بنجاح إلى العقدة ${deviceId}` : `Acoustic waveform (${pattern}) dispatched to node ${deviceId}.`, 'warning');
    await this.renderPest(document.getElementById('app-viewport'));
  },

  async testAcousticDeterrent(deviceId) {
    this.openAcousticDeterrentModal(deviceId);
  },

  async stopAcousticDeterrent(deviceId) {
    await API.pest.stopDeterrent(deviceId);
    const isAr = I18N.isArabic();
    this.showToast(isAr ? 'تم إيقاف الإنذار الصوتي وإعادة النظام لوضع الاستعداد.' : 'Acoustic alarm silenced.', 'optimal');
    await this.renderPest(document.getElementById('app-viewport'));
  },

  async handleSensitivityChange(val) {
    const sens = val == 1 ? 'LOW' : (val == 3 ? 'HIGH' : 'MEDIUM');
    document.getElementById('sens-label').textContent = sens;
    await this.savePestSettings();
  },

  async savePestSettings() {
    const auto = document.getElementById('setting-auto-trigger').checked;
    const smart = document.getElementById('setting-smart-pattern').checked;
    const sens = document.getElementById('sens-label').textContent;

    await API.pest.updateSettings({
      auto_trigger: auto,
      smart_pattern: smart,
      sensitivity: sens
    });
    const isAr = I18N.isArabic();
    this.showToast(isAr ? 'تم حفظ إعدادات مكافحة الآفات بنجاح.' : 'Settings saved successfully.', 'optimal');
  },

  // -------------------------------------------------------------
  // SCREEN 8: DEVICES
  // -------------------------------------------------------------
  async renderDevices(container) {
    container.innerHTML = this.getLoadingHTML();

    const [devicesRes, zonesRes] = await Promise.all([
      API.devices.list(),
      API.devices.getZones()
    ]);

    const devices = devicesRes.devices || [];
    this.farmZones = zonesRes.zones || [];

    const totalDev = devices.length;
    const onlineDev = devices.filter(d => d.status === 'ONLINE').length;
    const warnDev = devices.filter(d => d.status === 'WARNING' || d.status === 'OFFLINE').length;
    const avgBatt = totalDev > 0 ? Math.round(devices.reduce((acc, d) => acc + (d.battery_level || 0), 0) / totalDev) : 100;
    const isAr = I18N.currentLang === 'ar';

    container.innerHTML = `
      <div style="display: flex; justify-content: space-between; align-items: flex-start; gap: 16px; flex-wrap: wrap; margin-bottom: 24px;">
        <div>
          <h2 style="font-size: 1.75rem; font-weight: 800; margin-bottom: 4px;" data-i18n="device_management_title">${I18N.t('device_management_title')}</h2>
          <p style="color: var(--text-muted); font-size: 0.9rem;" data-i18n="device_management_sub">${I18N.t('device_management_sub')}</p>
        </div>
        <div style="display: flex; gap: 8px; flex-wrap: wrap;">
          <button class="btn btn-primary" onclick="App.openAddDeviceModal()" style="display: flex; align-items: center; gap: 6px;">
            ${Icons.plus} <span>${I18N.t('add_device_btn')}</span>
          </button>
          <button class="btn btn-secondary" onclick="App.navigate('pair-device')" style="display: flex; align-items: center; gap: 6px;">
            ${Icons.plus} <span>${isAr ? 'ربط جهاز بالباركود' : 'Pair Device (QR)'}</span>
          </button>
          ${this.getUserPersona() === 'iot_engineer' ? `
          <button class="btn btn-secondary" onclick="App.navigate('iot-guide')" style="display: flex; align-items: center; gap: 6px;">
            ${Icons.zap || Icons.activity} <span>${isAr ? 'تعليمات API للجهاز' : 'Device API Guide'}</span>
          </button>` : ''}
          <button class="btn btn-secondary" onclick="App.renderScreen('devices')" data-i18n="refresh">
            ${Icons.refresh} ${I18N.t('refresh')}
          </button>
        </div>
      </div>

      <!-- Quick KPI Stats Row -->
      <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 16px; margin-bottom: 24px;">
        <div class="card" style="padding: 16px 20px;">
          <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px;">
            <span style="font-size: 0.85rem; color: var(--text-muted); font-weight: 600;">${isAr ? 'إجمالي الأجهزة' : 'Total Devices'}</span>
            <span style="color: var(--primary);">${Icons.devices}</span>
          </div>
          <div style="font-size: 1.8rem; font-weight: 800; color: var(--text-main);">${totalDev}</div>
        </div>

        <div class="card" style="padding: 16px 20px;">
          <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px;">
            <span style="font-size: 0.85rem; color: var(--text-muted); font-weight: 600;">${isAr ? 'العقد المتصلة' : 'Online Nodes'}</span>
            <span style="color: #10B981;">${Icons.check}</span>
          </div>
          <div style="font-size: 1.8rem; font-weight: 800; color: #10B981;">${onlineDev}</div>
        </div>

        <div class="card" style="padding: 16px 20px;">
          <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px;">
            <span style="font-size: 0.85rem; color: var(--text-muted); font-weight: 600;">${isAr ? 'تحتاج فحص / تنبيه' : 'Attention Needed'}</span>
            <span style="color: #F59E0B;">${Icons.alertTriangle}</span>
          </div>
          <div style="font-size: 1.8rem; font-weight: 800; color: ${warnDev > 0 ? '#F59E0B' : '#10B981'};">${warnDev}</div>
        </div>

        <div class="card" style="padding: 16px 20px;">
          <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px;">
            <span style="font-size: 0.85rem; color: var(--text-muted); font-weight: 600;">${isAr ? 'متوسط شحن البطاريات' : 'Average Battery'}</span>
            <span style="color: #10B981;">${Icons.activity}</span>
          </div>
          <div style="font-size: 1.8rem; font-weight: 800; color: #10B981;">${avgBatt}%</div>
        </div>
      </div>

      <!-- Devices Grid -->
      <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(330px, 1fr)); gap: 20px;">
        ${devices.map(d => `
          <div class="card" style="display: flex; flex-direction: column; justify-content: space-between;">
            <div>
              <div class="card-header" style="margin-bottom: 12px;">
                <div>
                  <div style="display: flex; align-items: center; gap: 8px;">
                    <strong style="font-size: 1.15rem; color: var(--text-main);">${d.device_id}</strong>
                    <span class="mode-badge ${d.is_simulated ? 'demo' : 'live'}" style="font-size: 0.7rem; padding: 2px 8px;">
                      ${d.is_simulated ? I18N.t('simulated_data') : I18N.t('live_hardware')}
                    </span>
                  </div>
                  <div style="font-size: 0.85rem; color: var(--text-muted); margin-top: 2px;">${d.device_name}</div>
                </div>
                <span class="badge ${d.status === 'ONLINE' ? 'badge-optimal' : (d.status === 'WARNING' ? 'badge-warning' : 'badge-critical')}">
                  ${I18N.translateStatus(d.status)}
                </span>
              </div>

              <!-- Physical Device Preview & Hardware Specs Grid -->
              <div class="device-node-body-split">
                <div class="device-hardware-preview">
                  <img src="/assets/prototype/plantiq_device_unit.jpg" alt="${d.device_id}" class="device-hardware-img">
                </div>
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px; font-size: 0.84rem; background: var(--bg-surface, #F8FAFC); padding: 12px; border-radius: 10px; border: 1px solid var(--border-color); flex: 1;">
                  <div>
                    <span style="color: var(--text-dim); font-size: 0.75rem; display: block;">${isAr ? 'المنطقة الحقلية' : 'Field Zone'}</span>
                    <strong style="color: var(--text-main);">${I18N.translateZone(d.zone_name || (isAr ? 'القطاع الرئيسي' : 'Main Sector'))}</strong>
                  </div>
                  <div>
                    <span style="color: var(--text-dim); font-size: 0.75rem; display: block;">${isAr ? 'البطارية والطاقة' : 'Battery & Power'}</span>
                    <strong style="color: ${d.battery_level < 25 ? '#EF4444' : '#10B981'}; display: inline-flex; align-items: center; gap: 4px;">
                      ${d.battery_level}% ${d.solar_charging ? `<span style="display: inline-flex; align-items: center; gap: 2px;">${Icons.zap} ${isAr ? 'شمسي' : 'Solar'}</span>` : ''}
                    </strong>
                  </div>
                  <div>
                    <span style="color: var(--text-dim); font-size: 0.75rem; display: block;">${isAr ? 'المعالج والعتاد' : 'Hardware Core'}</span>
                    <span style="color: var(--text-main); font-weight: 500;">${d.microcontroller_type || 'Arduino / ESP32'}</span>
                  </div>
                  <div>
                    <span style="color: var(--text-dim); font-size: 0.75rem; display: block;">${isAr ? 'البرنامج الثابت' : 'Firmware'}</span>
                    <span style="color: var(--text-main); font-weight: 500;">${d.firmware_version || 'v2.1.0'}</span>
                  </div>
                  <div>
                    <span style="color: var(--text-dim); font-size: 0.75rem; display: block;">${isAr ? 'الحساسات الموصولة' : 'Attached Sensors'}</span>
                    <strong style="color: var(--primary);">${d.sensors_count || 6} ${I18N.t('sensors_suffix')}</strong>
                  </div>
                  <div>
                    <span style="color: var(--text-dim); font-size: 0.75rem; display: block;">${isAr ? 'قوة الإشارة' : 'Signal (RSSI)'}</span>
                    <span style="color: var(--text-main); font-weight: 500;">${d.signal_rssi || -56} dBm</span>
                  </div>
                </div>
              </div>
            </div>

            <!-- Operations Actions Bar -->
            <div style="border-top: 1px solid var(--border-color); padding-top: 12px; margin-top: 10px; display: flex; flex-wrap: wrap; gap: 8px; justify-content: space-between; align-items: center;">
              <div style="display: flex; gap: 6px; flex-wrap: wrap;">
                <button class="btn btn-sm btn-secondary" onclick="App.openDevicePingModal('${d.device_id}')">
                  ${Icons.activity} <span>${I18N.t('ping_test')}</span>
                </button>
                <button class="btn btn-sm btn-secondary" onclick="App.openDeviceTelemetryModal('${d.device_id}')">
                  ${Icons.check} <span>${isAr ? 'الحساسات' : 'Sensors'}</span>
                </button>
                <button class="btn btn-sm btn-secondary" onclick="App.openDeviceQrModal('${d.device_id}')">
                  ${Icons.camera} <span>${isAr ? 'باركود QR' : 'QR Label'}</span>
                </button>
                <button class="btn btn-sm btn-secondary" onclick="App.openChangeDevicePasswordModal('${d.device_id}')">
                  ${Icons.lock || Icons.shield} <span>${isAr ? 'كلمة مرور الجهاز' : 'Device Password'}</span>
                </button>
              </div>
              <div style="display: flex; gap: 6px;">
                <button class="btn btn-sm btn-secondary" onclick="App.openEditDeviceModal('${d.device_id}')" title="${isAr ? 'تعديل الجهاز' : 'Edit Device'}" style="padding: 6px 10px;">
                  ${Icons.settings}
                </button>
              </div>
            </div>
          </div>
        `).join('')}
      </div>
    `;
  },

  async openAddDeviceModal() {
    const isAr = I18N.currentLang === 'ar';
    if (!this.farmZones || this.farmZones.length === 0) {
      try {
        const zRes = await API.devices.getZones();
        this.farmZones = zRes.zones || [];
      } catch (e) {
        this.farmZones = [
          { zone_id: 1, zone_name: 'Zone A - North', crop_type: 'Tomato' },
          { zone_id: 2, zone_name: 'Zone A - South', crop_type: 'Tomato' },
          { zone_id: 3, zone_name: 'Zone B - East', crop_type: 'Cucumber' },
          { zone_id: 4, zone_name: 'Zone C - West', crop_type: 'Wheat' }
        ];
      }
    }

    const zonesOptions = this.farmZones.map(z => `
      <option value="${z.zone_id}">${I18N.translateZone(z.zone_name)} (${z.crop_type})</option>
    `).join('');

    const box = document.getElementById('generic-modal-box');
    box.innerHTML = `
      <div class="modal-header">
        <h3 class="modal-title">${I18N.t('register_node_modal_title')}</h3>
        <button class="modal-close-btn" onclick="document.getElementById('generic-modal').classList.remove('active')">&times;</button>
      </div>
      <form id="add-device-form" style="margin-top: 14px;">
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 12px;">
          <div class="form-group">
            <label class="form-label">${isAr ? 'الرقم التسلسلي للجهاز' : I18N.t('device_id_field')} *</label>
            <input type="text" id="new-dev-id" class="form-input" dir="ltr" required placeholder="PIQ-2026-002" value="SN-${Math.floor(400 + Math.random() * 500)}" style="text-transform: uppercase;">
          </div>
          <div class="form-group">
            <label class="form-label">${I18N.t('device_name_field')} *</label>
            <input type="text" id="new-dev-name" class="form-input" required placeholder="${isAr ? 'عقدة استشعار الحقل الجنوبي' : 'South Sector Soil Node'}">
          </div>
        </div>

        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 12px;">
          <div class="form-group">
            <label class="form-label">${isAr ? 'كلمة مرور ربط الجهاز' : 'Pairing Password'} *</label>
            <input type="text" id="new-dev-pair-pwd" class="form-input" dir="ltr" required minlength="4" value="PIQ-2026" placeholder="PIQ-2026">
          </div>
          <div class="form-group">
            <label class="form-label">${I18N.t('device_zone_field')}</label>
            <select id="new-dev-zone" class="form-select">
              ${zonesOptions}
            </select>
          </div>
        </div>

        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 12px;">
          <div class="form-group">
            <label class="form-label">${I18N.t('device_mcu_field')}</label>
            <select id="new-dev-mcu" class="form-select">
              <option value="ESP32-S3 Wi-Fi / LoRa">ESP32-S3 Wi-Fi / LoRaWAN</option>
              <option value="Arduino Mega + Modbus RS485">Arduino Mega + Modbus RS485</option>
              <option value="STM32 Ultra-Low Power">STM32 Ultra-Low Power</option>
              <option value="Raspberry Pi 4 Edge Gateway">Raspberry Pi 4 Edge Gateway</option>
            </select>
          </div>
          <div class="form-group">
            <label class="form-label">${I18N.t('device_fw_field')}</label>
            <input type="text" id="new-dev-fw" class="form-input" dir="ltr" value="v2.1.0">
          </div>
        </div>

        <div class="form-group">
          <label class="form-label">${I18N.t('device_mode_field')}</label>
          <select id="new-dev-sim" class="form-select">
            <option value="0">${I18N.t('device_live_option')}</option>
            <option value="1">${I18N.t('device_sim_option')}</option>
          </select>
        </div>

        <div class="modal-actions" style="margin-top: 18px; border-top: 1px solid var(--border-color); padding-top: 14px;">
          <button type="button" class="btn btn-secondary" onclick="document.getElementById('generic-modal').classList.remove('active')">${I18N.t('cancel_btn')}</button>
          <button type="submit" class="btn btn-primary" id="btn-save-new-device">${I18N.t('add_device_btn')}</button>
        </div>
      </form>
    `;

    document.getElementById('generic-modal').classList.add('active');

    document.getElementById('add-device-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      const serialVal = document.getElementById('new-dev-id').value.trim().toUpperCase();
      const nameVal = document.getElementById('new-dev-name').value.trim();
      const pairPwdVal = (document.getElementById('new-dev-pair-pwd')?.value || 'PIQ-2026').trim();

      if (!serialVal || !nameVal) {
        this.showToast(isAr ? 'يرجى إدخال الرقم التسلسلي واسم الجهاز.' : 'Please enter Serial Number and Device Name.', 'warning');
        return;
      }
      if (pairPwdVal.length < 4) {
        this.showToast(isAr ? 'يجب ألا تقل كلمة مرور الربط عن 4 خانات.' : 'Pairing password must be at least 4 characters.', 'warning');
        return;
      }

      const saveBtn = document.getElementById('btn-save-new-device');
      if (saveBtn) saveBtn.disabled = true;

      const payload = {
        device_id: serialVal,
        device_name: nameVal,
        pairing_password: pairPwdVal,
        zone_id: parseInt(document.getElementById('new-dev-zone').value, 10) || 1,
        microcontroller_type: document.getElementById('new-dev-mcu').value,
        firmware_version: document.getElementById('new-dev-fw').value.trim() || 'v2.1.0',
        is_simulated: document.getElementById('new-dev-sim').value === '1',
        battery_level: 100,
        solar_charging: true
      };

      const res = await API.devices.create(payload);
      if (saveBtn) saveBtn.disabled = false;

      if (res.success) {
        document.getElementById('generic-modal').classList.remove('active');
        this.showToast(
          isAr ? `تم تسجيل الجهاز (${serialVal}) وجاهز للربط بالباركود وكلمة المرور.` : `Device ${serialVal} registered and ready for pairing.`,
          'optimal'
        );
        if (this.currentScreen === 'admin-devices') {
          this.renderScreen('admin-devices');
        } else {
          this.renderScreen('devices');
        }
      } else {
        this.showToast(isAr ? (res.error_ar || res.error || 'فشل تسجيل الجهاز') : (res.error || 'Failed to register node'), 'critical');
      }
    });
  },

  async openEditDeviceModal(deviceId) {
    const isAr = I18N.currentLang === 'ar';
    const detailRes = await API.devices.getDetail(deviceId);
    if (!detailRes.success || !detailRes.device) {
      this.showToast(detailRes.error || 'Failed to load device details', 'critical');
      return;
    }
    const d = detailRes.device;

    if (!this.farmZones || this.farmZones.length === 0) {
      const zRes = await API.devices.getZones();
      this.farmZones = zRes.zones || [];
    }

    const zonesOptions = this.farmZones.map(z => `
      <option value="${z.zone_id}" ${z.zone_id === d.zone_id ? 'selected' : ''}>${I18N.translateZone(z.zone_name)} (${z.crop_type})</option>
    `).join('');

    const box = document.getElementById('generic-modal-box');
    box.innerHTML = `
      <div class="modal-header">
        <h3 class="modal-title">${I18N.t('edit_node_modal_title')}: ${d.device_id}</h3>
        <button class="modal-close-btn" onclick="document.getElementById('generic-modal').classList.remove('active')">&times;</button>
      </div>
      <form id="edit-device-form" style="margin-top: 14px;">
        <div class="form-group">
          <label class="form-label">${I18N.t('device_name_field')}</label>
          <input type="text" id="edit-dev-name" class="form-input" required value="${d.device_name}">
        </div>

        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 12px;">
          <div class="form-group">
            <label class="form-label">${I18N.t('device_zone_field')}</label>
            <select id="edit-dev-zone" class="form-select">
              ${zonesOptions}
            </select>
          </div>
          <div class="form-group">
            <label class="form-label">${I18N.t('device_status_label')}</label>
            <select id="edit-dev-status" class="form-select">
              <option value="ONLINE" ${d.status === 'ONLINE' ? 'selected' : ''}>ONLINE</option>
              <option value="WARNING" ${d.status === 'WARNING' ? 'selected' : ''}>WARNING</option>
              <option value="OFFLINE" ${d.status === 'OFFLINE' ? 'selected' : ''}>OFFLINE</option>
              <option value="MAINTENANCE" ${d.status === 'MAINTENANCE' ? 'selected' : ''}>MAINTENANCE</option>
            </select>
          </div>
        </div>

        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 12px;">
          <div class="form-group">
            <label class="form-label">${I18N.t('device_mcu_field')}</label>
            <input type="text" id="edit-dev-mcu" class="form-input" value="${d.microcontroller_type || ''}">
          </div>
          <div class="form-group">
            <label class="form-label">${I18N.t('device_fw_field')}</label>
            <input type="text" id="edit-dev-fw" class="form-input" value="${d.firmware_version || ''}">
          </div>
        </div>

        <div class="modal-actions" style="margin-top: 18px; border-top: 1px solid var(--border-color); padding-top: 14px;">
          <button type="button" class="btn btn-secondary" onclick="document.getElementById('generic-modal').classList.remove('active')">${I18N.t('cancel_btn')}</button>
          <button type="submit" class="btn btn-primary">${I18N.t('save_changes_btn')}</button>
        </div>
      </form>
    `;

    document.getElementById('generic-modal').classList.add('active');

    document.getElementById('edit-device-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      const payload = {
        device_name: document.getElementById('edit-dev-name').value.trim(),
        zone_id: parseInt(document.getElementById('edit-dev-zone').value, 10),
        status: document.getElementById('edit-dev-status').value,
        microcontroller_type: document.getElementById('edit-dev-mcu').value.trim(),
        firmware_version: document.getElementById('edit-dev-fw').value.trim()
      };

      const res = await API.devices.update(deviceId, payload);
      if (res.success) {
        document.getElementById('generic-modal').classList.remove('active');
        this.showToast(I18N.t('node_updated_success'), 'optimal');
        if (this.currentScreen === 'admin-devices') {
          this.renderScreen('admin-devices');
        } else {
          this.renderScreen('devices');
        }
      } else {
        this.showToast(res.error || 'Failed to update device', 'critical');
      }
    });
  },

  async openDeviceTelemetryModal(deviceId) {
    const isAr = I18N.currentLang === 'ar';
    const detailRes = await API.devices.getDetail(deviceId);
    if (!detailRes.success || !detailRes.device) {
      this.showToast(detailRes.error || 'Failed to fetch telemetry', 'critical');
      return;
    }
    const d = detailRes.device;
    const sensors = detailRes.sensors || [];
    const t = detailRes.latest_telemetry || {};

    const box = document.getElementById('generic-modal-box');
    box.innerHTML = `
      <div class="modal-header">
        <div>
          <h3 class="modal-title" style="margin-bottom: 2px;">${I18N.t('sensors_modal_title')}</h3>
          <div style="font-size: 0.85rem; color: var(--text-muted);">${d.device_id} • ${d.device_name} (${I18N.translateZone(d.zone_name)})</div>
        </div>
        <button class="modal-close-btn" onclick="document.getElementById('generic-modal').classList.remove('active')">&times;</button>
      </div>

      <!-- Quick Metrics Pills -->
      <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(100px, 1fr)); gap: 8px; margin-block: 16px;">
        <div style="background: #F0FDF4; border: 1px solid #BBF7D0; padding: 10px; border-radius: 8px; text-align: center;">
          <div style="font-size: 0.72rem; color: #166534;">${isAr ? 'الرطوبة' : 'Moisture'}</div>
          <div style="font-size: 1.25rem; font-weight: 800; color: #166534;">${t.moisture_value !== undefined ? t.moisture_value + '%' : '45%'}</div>
        </div>
        <div style="background: #FFFBEB; border: 1px solid #FDE68A; padding: 10px; border-radius: 8px; text-align: center;">
          <div style="font-size: 0.72rem; color: #92400E;">${isAr ? 'الحرارة' : 'Temp'}</div>
          <div style="font-size: 1.25rem; font-weight: 800; color: #92400E;">${t.temperature !== undefined ? t.temperature + '°C' : '28°C'}</div>
        </div>
        <div style="background: #F0FDF4; border: 1px solid #BBF7D0; padding: 10px; border-radius: 8px; text-align: center;">
          <div style="font-size: 0.72rem; color: #166534;">${isAr ? 'الحموضة' : 'pH'}</div>
          <div style="font-size: 1.25rem; font-weight: 800; color: #166534;">${t.ph_level !== undefined ? t.ph_level : '6.5'}</div>
        </div>
        <div style="background: #FAF5FF; border: 1px solid #E9D5FF; padding: 10px; border-radius: 8px; text-align: center;">
          <div style="font-size: 0.72rem; color: #6B21A8;">${isAr ? 'الملوحة EC' : 'EC'}</div>
          <div style="font-size: 1.25rem; font-weight: 800; color: #6B21A8;">${t.ec_salinity !== undefined ? t.ec_salinity + ' mS' : '1.8 mS'}</div>
        </div>
      </div>

      <!-- Sensors List Table -->
      <div style="font-size: 0.88rem; font-weight: 700; margin-bottom: 8px;">${isAr ? 'الحساسات المادية المركبة بالعقدة:' : 'Installed Hardware Sensors on this Node:'}</div>
      <div class="table-responsive" style="max-height: 280px; overflow-y: auto;">
        <table class="data-table" style="font-size: 0.82rem;">
          <thead>
            <tr>
              <th>${I18N.t('sensor_type_label')}</th>
              <th>${I18N.t('sensor_pin_label')}</th>
              <th>${I18N.t('sensor_range_label')}</th>
              <th>${I18N.t('sensor_status_label')}</th>
            </tr>
          </thead>
          <tbody>
            ${sensors.map(s => `
              <tr>
                <td><strong>${I18N.translateSensor(s.sensor_name, s.sensor_type)}</strong></td>
                <td><code style="background: var(--bg-surface); padding: 2px 6px; border-radius: 4px;">${s.pin_assignment || 'A0'}</code></td>
                <td>${s.warning_threshold_min !== null && s.warning_threshold_min !== undefined && s.warning_threshold_max !== null && s.warning_threshold_max !== undefined ? `${s.warning_threshold_min} - ${s.warning_threshold_max}` : '--'}</td>
                <td><span class="badge ${s.status === 'OPERATIONAL' ? 'badge-optimal' : 'badge-warning'}">${I18N.translateStatus(s.status)}</span></td>
              </tr>
            `).join('')}
          </tbody>
        </table>
      </div>

      <div class="modal-actions" style="margin-top: 18px; border-top: 1px solid var(--border-color); padding-top: 14px;">
        <button type="button" class="btn btn-secondary" onclick="document.getElementById('generic-modal').classList.remove('active')">${isAr ? 'إغلاق' : 'Close'}</button>
      </div>
    `;

    document.getElementById('generic-modal').classList.add('active');
  },

  promptDeleteDevice(id) {
    this.confirmAction(
      I18N.t('delete_device_confirm_title'),
      `${I18N.t('delete_device_confirm_msg')} (${id})`,
      async () => {
        const res = await API.devices.delete(id);
        if (res.success) {
          this.showToast(I18N.t('node_deleted_success'), 'optimal');
          if (this.currentScreen === 'admin-devices') {
            this.renderScreen('admin-devices');
          } else {
            this.renderScreen('devices');
          }
        } else {
          this.showToast(res.error || 'Failed to delete device', 'critical');
        }
      }
    );
  },

  pingDevice(id) {
    return this.openDevicePingModal(id);
  },

  async openDevicePingModal(deviceId) {
    const isAr = I18N.isArabic();
    const box = document.getElementById('generic-modal-box');

    // 1. Initial live testing view in modal
    box.innerHTML = `
      <div class="modal-header">
        <div>
          <h3 class="modal-title" style="margin-bottom: 2px;">${I18N.t('diagnostics_modal_title')}</h3>
          <div style="font-size: 0.85rem; color: var(--text-muted);">${isAr ? 'فحص الاتصال المباشر بالعقدة:' : 'Real-time telemetry ping for node:'} <strong>${deviceId}</strong></div>
        </div>
        <button class="modal-close-btn" onclick="document.getElementById('generic-modal').classList.remove('active')">&times;</button>
      </div>

      <div style="padding: 38px 16px; text-align: center; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 16px;">
        <div style="position: relative; width: 68px; height: 68px; display: flex; align-items: center; justify-content: center;">
          <div style="position: absolute; width: 68px; height: 68px; border: 2px solid var(--primary, #10B981); border-radius: 50%; animation: pulse 1.2s infinite; opacity: 0.4;"></div>
          <div style="width: 48px; height: 48px; background: #F0FDF4; border: 1.5px solid #86EFAC; border-radius: 50%; display: flex; align-items: center; justify-content: center; color: var(--primary, #10B981);">
            ${Icons.activity}
          </div>
        </div>
        <div style="font-size: 1rem; font-weight: 700; color: var(--text-main);">
          ${isAr ? `جاري إرسال حزم الفحص والتحقق من استجابة العقدة ${deviceId}...` : `Dispatching ICMP & MQTT handshake packet to node ${deviceId}...`}
        </div>
        <div style="font-size: 0.82rem; color: var(--text-muted); max-width: 380px; line-height: 1.5;">
          ${isAr ? 'يتم قياس زمن الاستجابة (Latency)، قوة الإشارة (RSSI)، والتحقق من سلامة معالج ESP32 وقراءات الحساسات.' : 'Measuring round-trip latency, RSSI signal strength, and verifying microcontroller heartbeat.'}
        </div>
      </div>
    `;

    document.getElementById('generic-modal').classList.add('active');

    // Visual pause for smooth UX, then call API
    const startTime = Date.now();
    const res = await API.devices.ping(deviceId);
    const elapsed = Date.now() - startTime;
    if (elapsed < 350) {
      await new Promise(r => setTimeout(r, 350 - elapsed));
    }

    const isOnline = res.success && res.status !== 'OFFLINE';
    const latency = res.latency_ms || 22;
    const rssi = res.signal_rssi || -62;
    const packetLoss = res.packet_loss !== undefined ? res.packet_loss : (isOnline ? 0.0 : 100.0);
    const ip = res.ip_address || '192.168.1.102';
    const mcu = res.microcontroller_type || 'ESP32-S3 Wi-Fi / LoRa';
    const fw = res.firmware_version || 'v1.2.0';
    const batt = res.battery_level !== undefined ? res.battery_level : 95;
    const solar = res.solar_charging !== false;

    // Signal assessment
    let signalLabel = I18N.t('signal_excellent');
    let signalColor = '#10B981';
    if (rssi < -85) {
      signalLabel = I18N.t('signal_weak');
      signalColor = '#EF4444';
    } else if (rssi < -72) {
      signalLabel = I18N.t('signal_good');
      signalColor = '#F59E0B';
    }

    const diagMsg = isAr
      ? (res.message_ar || (isOnline ? 'تم استلام الاستجابة بنجاح! العقدة الميدانية متصلة وتعمل بكفاءة ممتازة.' : 'تعذر الوصول إلى العقدة الميدانية. يُرجى التحقق من لوح الطاقة الشمسية أو هوائي الاتصال.'))
      : (res.message || (isOnline ? 'Pong! Hardware node is responding normally with stable telemetry.' : 'Node unreachable. Verify solar charging and antenna link.'));

    box.innerHTML = `
      <div class="modal-header">
        <div>
          <h3 class="modal-title" style="margin-bottom: 2px;">${I18N.t('diagnostics_modal_title')}</h3>
          <div style="font-size: 0.85rem; color: var(--text-muted);">${isAr ? 'تقرير فحص العقدة الميدانية:' : 'Diagnostic Results for Node:'} <strong>${deviceId}</strong></div>
        </div>
        <button class="modal-close-btn" onclick="document.getElementById('generic-modal').classList.remove('active')">&times;</button>
      </div>

      <!-- Main Status Banner -->
      <div style="margin-top: 14px; padding: 14px 18px; border-radius: 12px; background: ${isOnline ? '#F0FDF4' : '#FEF2F2'}; border: 1.5px solid ${isOnline ? '#86EFAC' : '#FCA5A5'}; display: flex; align-items: center; justify-content: space-between; gap: 12px;">
        <div style="display: flex; align-items: center; gap: 12px;">
          <div style="width: 36px; height: 36px; border-radius: 50%; background: ${isOnline ? '#10B981' : '#EF4444'}; color: #FFFFFF; display: flex; align-items: center; justify-content: center; flex-shrink: 0;">
            ${isOnline ? Icons.check : Icons.alertTriangle}
          </div>
          <div>
            <div style="font-size: 0.95rem; font-weight: 800; color: ${isOnline ? '#166534' : '#991B1B'};">
              ${isOnline ? (isAr ? 'العقدة متصلة وتعمل بكفاءة (ONLINE)' : 'Node Online & Responding') : (isAr ? 'العقدة غير متصلة (OFFLINE)' : 'Node Offline / Unreachable')}
            </div>
            <div style="font-size: 0.82rem; color: ${isOnline ? '#2D6A4F' : '#B91C1C'}; margin-top: 2px;">
              ${diagMsg}
            </div>
          </div>
        </div>
        <span class="badge ${isOnline ? 'badge-optimal' : 'badge-critical'}" style="font-size: 0.82rem; padding: 4px 12px; flex-shrink: 0;">
          ${I18N.translateStatus(isOnline ? 'ONLINE' : 'OFFLINE')}
        </span>
      </div>

      <!-- Diagnostics KPI Grid -->
      <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(130px, 1fr)); gap: 12px; margin-top: 16px;">
        <!-- Latency -->
        <div class="card" style="padding: 14px; text-align: center; border-radius: 10px; background: var(--bg-surface, #F8FAFC);">
          <div style="font-size: 0.75rem; color: var(--text-dim); font-weight: 600; margin-bottom: 4px;">${I18N.t('latency_label')}</div>
          <div style="font-size: 1.45rem; font-weight: 800; color: ${isOnline ? '#10B981' : '#64748B'};">${isOnline ? latency + ' ms' : '--'}</div>
          <div style="font-size: 0.72rem; color: #10B981; margin-top: 2px; font-weight: 600;">${isOnline ? (isAr ? 'استجابة سريعة' : 'Fast Response') : ''}</div>
        </div>

        <!-- Signal RSSI -->
        <div class="card" style="padding: 14px; text-align: center; border-radius: 10px; background: var(--bg-surface, #F8FAFC);">
          <div style="font-size: 0.75rem; color: var(--text-dim); font-weight: 600; margin-bottom: 4px;">${I18N.t('signal_rssi_label')}</div>
          <div style="font-size: 1.45rem; font-weight: 800; color: ${signalColor};">${isOnline ? rssi + ' dBm' : '--'}</div>
          <div style="font-size: 0.72rem; color: ${signalColor}; margin-top: 2px; font-weight: 600;">${signalLabel}</div>
        </div>

        <!-- Packet Loss -->
        <div class="card" style="padding: 14px; text-align: center; border-radius: 10px; background: var(--bg-surface, #F8FAFC);">
          <div style="font-size: 0.75rem; color: var(--text-dim); font-weight: 600; margin-bottom: 4px;">${I18N.t('packet_loss_label')}</div>
          <div style="font-size: 1.45rem; font-weight: 800; color: ${packetLoss === 0 ? '#10B981' : '#EF4444'};">${packetLoss}%</div>
          <div style="font-size: 0.72rem; color: #10B981; margin-top: 2px; font-weight: 600;">${packetLoss === 0 ? (isAr ? 'استقرار مثالي' : 'Zero Loss') : (isAr ? 'فقدان حزم' : 'Loss Detected')}</div>
        </div>

        <!-- Battery & Power -->
        <div class="card" style="padding: 14px; text-align: center; border-radius: 10px; background: var(--bg-surface, #F8FAFC);">
          <div style="font-size: 0.75rem; color: var(--text-dim); font-weight: 600; margin-bottom: 4px;">${isAr ? 'البطارية والطاقة' : 'Power State'}</div>
          <div style="font-size: 1.45rem; font-weight: 800; color: #10B981;">${batt}%</div>
          <div style="font-size: 0.72rem; color: #166534; margin-top: 2px; font-weight: 600; display: inline-flex; align-items: center; justify-content: center; gap: 4px;">
            ${solar ? `<span style="display: inline-flex; align-items: center; gap: 2px;">${Icons.zap} ${isAr ? 'شحن شمسي' : 'Solar Active'}</span>` : (isAr ? 'بطارية عادية' : 'Battery')}
          </div>
        </div>
      </div>

      <!-- Technical Spec Breakdown -->
      <div style="margin-top: 16px; background: var(--bg-surface, #F8FAFC); border: 1px solid var(--border-color); border-radius: 10px; padding: 14px; font-size: 0.85rem;">
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px;">
          <div>
            <span style="color: var(--text-dim); font-size: 0.75rem;">${I18N.t('mcu_architecture_label')}:</span>
            <div style="font-weight: 600; color: var(--text-main);">${mcu} (${fw})</div>
          </div>
          <div>
            <span style="color: var(--text-dim); font-size: 0.75rem;">${I18N.t('ip_address_label')}:</span>
            <div style="font-weight: 600; color: var(--text-main);"><code style="background: rgba(0,0,0,0.04); padding: 2px 6px; border-radius: 4px;">${ip}</code></div>
          </div>
          <div>
            <span style="color: var(--text-dim); font-size: 0.75rem;">${isAr ? 'بروتوكول البث' : 'Telemetry Link'}:</span>
            <div style="font-weight: 600; color: var(--text-main);">LoRaWAN 868MHz / Wi-Fi MQTT</div>
          </div>
          <div>
            <span style="color: var(--text-dim); font-size: 0.75rem;">${isAr ? 'توقيت الفحص' : 'Ping Timestamp'}:</span>
            <div style="font-weight: 600; color: var(--text-main);">${new Date().toLocaleTimeString(isAr ? 'ar-SA' : 'en-US')}</div>
          </div>
        </div>
      </div>

      <!-- Modal Actions -->
      <div class="modal-actions" style="margin-top: 18px; border-top: 1px solid var(--border-color); padding-top: 14px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px;">
        <div style="display: flex; gap: 8px;">
          <button type="button" class="btn btn-secondary" onclick="App.openDevicePingModal('${deviceId}')">
            ${Icons.refresh} <span>${I18N.t('diagnostics_retest_btn')}</span>
          </button>
          <button type="button" class="btn btn-secondary" onclick="App.openDeviceTelemetryModal('${deviceId}')">
            ${Icons.check} <span>${I18N.t('diagnostics_view_sensors')}</span>
          </button>
        </div>
        <button type="button" class="btn btn-primary" onclick="document.getElementById('generic-modal').classList.remove('active')">
          ${isAr ? 'إغلاق النافذة' : 'Close'}
        </button>
      </div>
    `;
  },

  // -------------------------------------------------------------
  // SCREEN 9: ALERTS
  // -------------------------------------------------------------
  async renderAlerts(container) {
    container.innerHTML = this.getLoadingHTML();

    const isAr = I18N.isArabic();
    const severityFilter = this.activeAlertSeverity || 'ALL';
    const statusFilter = this.activeAlertStatus || 'ALL';

    const res = await API.alerts.list(severityFilter, statusFilter);
    const alerts = res.alerts || [];
    const counts = res.counts || { CRITICAL: 0, WARNING: 0, INFO: 0 };
    this.cachedAlerts = alerts;

    const criticalCount = counts.CRITICAL || 0;
    const warningCount = counts.WARNING || 0;
    const totalActive = criticalCount + warningCount;

    container.innerHTML = `
      <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; flex-wrap: wrap; gap: 12px;">
        <div>
          <h2 style="font-size: 1.75rem; font-weight: 800;" data-i18n="alerts_title">${I18N.t('alerts_title')}</h2>
          <p style="color: var(--text-muted); font-size: 0.9rem;" data-i18n="alerts_sub">${I18N.t('alerts_sub')}</p>
        </div>
        <div style="display: flex; gap: 8px; flex-wrap: wrap; align-items: center;">
          <select class="form-select" style="width: 140px;" onchange="App.filterAlertSeverity(this.value)">
            <option value="ALL" ${severityFilter === 'ALL' ? 'selected' : ''}>${isAr ? 'كافة المستويات' : 'All Severities'}</option>
            <option value="CRITICAL" ${severityFilter === 'CRITICAL' ? 'selected' : ''}>${isAr ? 'حرجة (Critical)' : 'Critical'}</option>
            <option value="WARNING" ${severityFilter === 'WARNING' ? 'selected' : ''}>${isAr ? 'تحذيرية (Warning)' : 'Warning'}</option>
            <option value="INFO" ${severityFilter === 'INFO' ? 'selected' : ''}>${isAr ? 'معلوماتية (Info)' : 'Info'}</option>
          </select>
          <select class="form-select" style="width: 130px;" onchange="App.filterAlertStatus(this.value)">
            <option value="ALL" ${statusFilter === 'ALL' ? 'selected' : ''}>${isAr ? 'كافة الحالات' : 'All Status'}</option>
            <option value="ACTIVE" ${statusFilter === 'ACTIVE' ? 'selected' : ''}>${isAr ? 'نشط (Active)' : 'Active'}</option>
            <option value="RESOLVED" ${statusFilter === 'RESOLVED' ? 'selected' : ''}>${isAr ? 'تم الحل (Resolved)' : 'Resolved'}</option>
          </select>
          <button class="btn btn-secondary" onclick="App.resolveAllAlerts()">
            ${Icons.check} <span data-i18n="mark_all_resolved">${I18N.t('mark_all_resolved')}</span>
          </button>
        </div>
      </div>

      <!-- Alerts KPI Bar -->
      <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 12px; margin-bottom: 20px;">
        <div class="card kpi-card" style="padding: 14px; border-inline-start: 4px solid #EF4444; background: var(--bg-surface-elevated);">
          <div style="font-size: 0.8rem; color: var(--text-dim);">${isAr ? 'تنبيهات حرجة نشطة' : 'Critical Active Alerts'}</div>
          <div style="font-size: 1.6rem; font-weight: 800; color: #EF4444; margin-top: 2px;">${criticalCount}</div>
        </div>
        <div class="card kpi-card" style="padding: 14px; border-inline-start: 4px solid #F59E0B; background: var(--bg-surface-elevated);">
          <div style="font-size: 0.8rem; color: var(--text-dim);">${isAr ? 'تحذيرات معلقة' : 'Pending Warnings'}</div>
          <div style="font-size: 1.6rem; font-weight: 800; color: #F59E0B; margin-top: 2px;">${warningCount}</div>
        </div>
        <div class="card kpi-card" style="padding: 14px; border-inline-start: 4px solid #10B981; background: var(--bg-surface-elevated);">
          <div style="font-size: 0.8rem; color: var(--text-dim);">${isAr ? 'إجمالي الحالات المفتوحة' : 'Total Open Incidents'}</div>
          <div style="font-size: 1.6rem; font-weight: 800; color: #10B981; margin-top: 2px;">${totalActive}</div>
        </div>
      </div>

      <div class="card">
        <div style="display: flex; flex-direction: column; gap: 12px;">
          ${alerts.length === 0 ? `
            <div style="padding: 36px; text-align: center; color: var(--text-muted);">
              ${I18N.t('no_active_alerts')}
            </div>
          ` : alerts.map(a => {
            const ta = I18N.translateAlert(a);
            return `
            <div style="display: flex; align-items: center; justify-content: space-between; padding: 16px; background-color: var(--bg-surface-elevated); border-radius: var(--radius-md); border-inline-start: 4px solid ${a.severity === 'CRITICAL' ? '#EF4444' : (a.severity === 'WARNING' ? '#F59E0B' : '#3B82F6')}; flex-wrap: wrap; gap: 12px;">
              <div style="display: flex; align-items: center; gap: 16px; min-width: 260px; flex: 1;">
                <div class="kpi-icon-pill ${a.severity === 'CRITICAL' ? 'red' : (a.severity === 'WARNING' ? 'amber' : 'blue')}">
                  ${a.alert_type === 'PEST_DETECTED' ? Icons.pest : (a.alert_type === 'LOW_MOISTURE' ? Icons.droplet : Icons.plantHealth)}
                </div>
                <div>
                  <div style="display: flex; align-items: center; gap: 8px; flex-wrap: wrap;">
                    <strong>${ta.title}</strong>
                    <span class="badge ${a.severity === 'CRITICAL' ? 'badge-critical' : (a.severity === 'WARNING' ? 'badge-warning' : 'badge-info')}">${ta.severity_label}</span>
                    <span class="badge ${a.status === 'ACTIVE' ? 'badge-critical' : 'badge-optimal'}">${ta.status_label}</span>
                  </div>
                  <p style="font-size: 0.85rem; color: var(--text-muted); margin-top: 4px; line-height: 1.4;">${ta.description}</p>
                  <div style="font-size: 0.75rem; color: var(--text-dim); margin-top: 4px;">
                    ${ta.timestamp || a.timestamp} • ${I18N.t('source')}: ${a.device_id || I18N.t('system')} • ${I18N.translateZone(a.zone_name || 'Zone A')}
                  </div>
                </div>
              </div>

              <div style="display: flex; align-items: center; gap: 8px; flex-wrap: wrap;">
                <button class="btn btn-sm btn-secondary" onclick="App.openAlertDetailsModal(${a.alert_id})" title="${isAr ? 'معاينة التفاصيل' : 'View Details'}">
                  ${Icons.fileText || '📄'} ${isAr ? 'التفاصيل' : 'Details'}
                </button>
                ${a.status === 'ACTIVE' ? `
                  <button class="btn btn-sm btn-primary" onclick="App.resolveAlert(${a.alert_id})" data-i18n="mark_resolved">
                    ${Icons.check} ${I18N.t('mark_resolved')}
                  </button>
                ` : `<span style="font-size: 0.8rem; color: var(--primary); font-weight: 700; padding: 4px 8px;">✓ ${I18N.t('resolved')}</span>`}
                <button class="btn btn-sm btn-danger" onclick="App.promptDeleteAlert(${a.alert_id})" title="${I18N.t('delete_alert') || 'Delete'}">
                  ✕
                </button>
              </div>
            </div>
          `;}).join('')}
        </div>
      </div>
    `;
  },

  openAlertDetailsModal(alertId) {
    const a = (this.cachedAlerts || []).find(item => item.alert_id == alertId);
    if (!a) return;

    const modalBox = document.getElementById('generic-modal-box');
    const modal = document.getElementById('generic-modal');
    if (!modalBox || !modal) return;

    const isAr = I18N.isArabic();
    const ta = I18N.translateAlert(a);

    modalBox.innerHTML = `
      <div class="modal-header">
        <div style="display: flex; align-items: center; gap: 10px;">
          <div style="color: ${a.severity === 'CRITICAL' ? '#EF4444' : '#F59E0B'};">${Icons.alertTriangle}</div>
          <h3 class="modal-title">${I18N.t('alert_details_title') || 'Alert Details'}</h3>
        </div>
        <button class="modal-close-btn" onclick="document.getElementById('generic-modal').classList.remove('active')">&times;</button>
      </div>

      <div style="padding: 12px 0;">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;">
          <h4 style="font-size: 1.25rem; font-weight: 800; color: var(--text-main); margin: 0;">${ta.title}</h4>
          <span class="badge ${a.severity === 'CRITICAL' ? 'badge-critical' : (a.severity === 'WARNING' ? 'badge-warning' : 'badge-info')}">${ta.severity_label}</span>
        </div>

        <div style="background: var(--bg-surface-elevated); padding: 14px 16px; border-radius: var(--radius-md); border: 1px solid var(--border-color); margin-bottom: 16px; line-height: 1.6; font-size: 0.9rem;">
          ${ta.description}
        </div>

        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-bottom: 18px; font-size: 0.85rem;">
          <div style="background: var(--bg-surface); padding: 10px; border-radius: var(--radius-sm); border: 1px solid var(--border-color);">
            <span style="color: var(--text-dim); display: block; font-size: 0.75rem;">${isAr ? 'مصدر التنبيه' : 'Source Device'}:</span>
            <strong style="color: var(--text-main);">${a.device_id || 'System'}</strong>
          </div>
          <div style="background: var(--bg-surface); padding: 10px; border-radius: var(--radius-sm); border: 1px solid var(--border-color);">
            <span style="color: var(--text-dim); display: block; font-size: 0.75rem;">${isAr ? 'الحقل / المنطقة' : 'Zone Location'}:</span>
            <strong style="color: var(--text-main);">${I18N.translateZone(a.zone_name || 'Zone A')}</strong>
          </div>
          <div style="background: var(--bg-surface); padding: 10px; border-radius: var(--radius-sm); border: 1px solid var(--border-color);">
            <span style="color: var(--text-dim); display: block; font-size: 0.75rem;">${isAr ? 'وقت الرصد' : 'Timestamp'}:</span>
            <strong style="color: var(--text-main);">${a.timestamp || 'Just now'}</strong>
          </div>
          <div style="background: var(--bg-surface); padding: 10px; border-radius: var(--radius-sm); border: 1px solid var(--border-color);">
            <span style="color: var(--text-dim); display: block; font-size: 0.75rem;">${isAr ? 'الحالة الحالية' : 'Current Status'}:</span>
            <span class="badge ${a.status === 'ACTIVE' ? 'badge-critical' : 'badge-optimal'}">${ta.status_label}</span>
          </div>
        </div>

        <div style="display: flex; justify-content: flex-end; gap: 10px; border-top: 1px solid var(--border-color); padding-top: 16px;">
          <button type="button" class="btn btn-secondary" onclick="document.getElementById('generic-modal').classList.remove('active')">
            ${isAr ? 'إغلاق' : 'Close'}
          </button>
          ${a.status === 'ACTIVE' ? `
            <button type="button" class="btn btn-primary" onclick="document.getElementById('generic-modal').classList.remove('active'); App.resolveAlert(${a.alert_id})">
              ${Icons.check} ${I18N.t('mark_resolved')}
            </button>
          ` : ''}
          <button type="button" class="btn btn-danger" onclick="document.getElementById('generic-modal').classList.remove('active'); App.promptDeleteAlert(${a.alert_id})">
            ${isAr ? 'حذف التنبيه' : 'Delete'}
          </button>
        </div>
      </div>
    `;

    modal.classList.add('active');
  },

  promptDeleteAlert(alertId) {
    const isAr = I18N.isArabic();
    this.confirmAction(
      isAr ? 'حذف سجل التنبيه' : 'Delete Alert Record',
      isAr ? `هل أنت متأكد من حذف هذا التنبيه نهائياً من سجلات المزرعة؟` : `Are you sure you want to permanently delete alert #${alertId}?`,
      async () => {
        const res = await API.alerts.delete(alertId);
        if (res.success) {
          this.showToast(isAr ? 'تم حذف التنبيه بنجاح.' : 'Alert deleted successfully.', 'optimal');
          await this.renderAlerts(document.getElementById('app-viewport'));
        } else {
          this.showToast(res.error || 'Failed to delete alert', 'critical');
        }
      }
    );
  },

  filterAlertSeverity(val) {
    this.activeAlertSeverity = val;
    this.renderAlerts(document.getElementById('app-viewport'));
  },

  filterAlertStatus(val) {
    this.activeAlertStatus = val;
    this.renderAlerts(document.getElementById('app-viewport'));
  },

  async resolveAlert(id) {
    await API.alerts.resolve(id);
    const isAr = I18N.isArabic();
    this.showToast(isAr ? 'تمت معالجة التنبيه بنجاح.' : 'Alert marked as resolved.', 'optimal');
    await this.renderAlerts(document.getElementById('app-viewport'));
  },

  async resolveAllAlerts() {
    await API.alerts.resolveAll();
    const isAr = I18N.isArabic();
    this.showToast(isAr ? 'تمت معالجة كافة التنبيهات بنجاح.' : 'All alerts marked as resolved.', 'optimal');
    await this.renderAlerts(document.getElementById('app-viewport'));
  },

  // -------------------------------------------------------------
  // SCREEN 10: HISTORY & RETROSPECTIVE
  // -------------------------------------------------------------
  async renderHistory(container) {
    container.innerHTML = this.getLoadingHTML();

    const cat = this.activeHistoryCategory || 'all';
    const tf = this.activeHistoryTimeframe || 'all';
    const search = this.activeHistorySearch || '';
    const page = this.activeHistoryPage || 1;
    const isAr = I18N.isArabic();

    const res = await API.reports.getHistory(cat, tf, search, page);
    const records = res.records || [];
    const counts = res.counts || { total: records.length, sensors: 0, diseases: 0, pests: 0, alerts: 0 };
    this.cachedHistoryRecords = records;

    container.innerHTML = `
      <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; flex-wrap: wrap; gap: 14px;">
        <div>
          <h2 style="font-size: 1.75rem; font-weight: 800;" data-i18n="history_title">${I18N.t('history_title')}</h2>
          <p style="color: var(--text-muted); font-size: 0.9rem;" data-i18n="history_sub">${I18N.t('history_sub')}</p>
        </div>
        <div style="display: flex; gap: 10px; flex-wrap: wrap; align-items: center;">
          <button class="btn btn-secondary" onclick="App.exportHistoryCsv()" style="display: flex; align-items: center; gap: 6px;">
            ${Icons.download} <span>${I18N.t('export_history_csv')}</span>
          </button>
          <button class="btn btn-secondary" onclick="App.renderHistory(document.getElementById('app-viewport'))" title="${I18N.t('refresh')}">
            ${Icons.refresh} <span>${I18N.t('refresh')}</span>
          </button>
        </div>
      </div>

      <!-- KPI Analytics Cards Row -->
      <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 12px; margin-bottom: 20px;">
        <div class="card kpi-card" style="padding: 14px; border-inline-start: 4px solid var(--primary); background: var(--bg-surface-elevated);">
          <div style="font-size: 0.78rem; color: var(--text-dim);">${I18N.t('stat_total_events')}</div>
          <div style="font-size: 1.55rem; font-weight: 800; color: var(--primary); margin-top: 2px;">${counts.total}</div>
        </div>
        <div class="card kpi-card" style="padding: 14px; border-inline-start: 4px solid #0284C7; background: var(--bg-surface-elevated);">
          <div style="font-size: 0.78rem; color: var(--text-dim);">${I18N.t('stat_sensor_events')}</div>
          <div style="font-size: 1.55rem; font-weight: 800; color: #0284C7; margin-top: 2px;">${counts.sensors}</div>
        </div>
        <div class="card kpi-card" style="padding: 14px; border-inline-start: 4px solid #10B981; background: var(--bg-surface-elevated);">
          <div style="font-size: 0.78rem; color: var(--text-dim);">${I18N.t('stat_health_scans')}</div>
          <div style="font-size: 1.55rem; font-weight: 800; color: #10B981; margin-top: 2px;">${counts.diseases}</div>
        </div>
        <div class="card kpi-card" style="padding: 14px; border-inline-start: 4px solid #F59E0B; background: var(--bg-surface-elevated);">
          <div style="font-size: 0.78rem; color: var(--text-dim);">${I18N.t('stat_pest_events')}</div>
          <div style="font-size: 1.55rem; font-weight: 800; color: #F59E0B; margin-top: 2px;">${counts.pests + counts.alerts}</div>
        </div>
      </div>

      <!-- Controls & Filter Toolbar Card -->
      <div class="card" style="margin-bottom: 20px; padding: 14px 18px;">
        <div style="display: flex; gap: 12px; flex-wrap: wrap; align-items: center; justify-content: space-between;">
          <div style="display: flex; gap: 10px; flex-wrap: wrap; align-items: center; flex: 1; min-width: 260px;">
            <!-- Category Filter -->
            <select class="form-select" style="width: 170px;" onchange="App.filterHistoryCategory(this.value)">
              <option value="all" ${cat === 'all' ? 'selected' : ''}>${I18N.t('cat_all')}</option>
              <option value="sensors" ${cat === 'sensors' ? 'selected' : ''}>${I18N.t('cat_sensors')}</option>
              <option value="diseases" ${cat === 'diseases' ? 'selected' : ''}>${I18N.t('cat_diseases')}</option>
              <option value="pests" ${cat === 'pests' ? 'selected' : ''}>${I18N.t('cat_detections')}</option>
              <option value="alerts" ${cat === 'alerts' ? 'selected' : ''}>${I18N.t('cat_alerts')}</option>
            </select>

            <!-- Timeframe Filter -->
            <select class="form-select" style="width: 150px;" onchange="App.filterHistoryTimeframe(this.value)">
              <option value="all" ${tf === 'all' ? 'selected' : ''}>${I18N.t('tf_all')}</option>
              <option value="today" ${tf === 'today' ? 'selected' : ''}>${I18N.t('tf_today')}</option>
              <option value="7d" ${tf === '7d' ? 'selected' : ''}>${I18N.t('tf_7d')}</option>
              <option value="30d" ${tf === '30d' ? 'selected' : ''}>${I18N.t('tf_30d')}</option>
            </select>

            <!-- Search Field -->
            <div style="position: relative; flex: 1; min-width: 180px;">
              <input type="text" class="form-input" style="padding-inline-start: 32px;" value="${search}" placeholder="${I18N.t('search_events_placeholder')}" oninput="App.debounceHistorySearch(this.value)">
              <div style="position: absolute; inset-inline-start: 10px; top: 50%; transform: translateY(-50%); color: var(--text-dim); pointer-events: none;">
                ${Icons.search}
              </div>
            </div>
          </div>

          <div style="font-size: 0.85rem; color: var(--text-dim);">
            ${isAr ? `عرض ${records.length} من أصل ${counts.total} حدث` : `Showing ${records.length} of ${counts.total} events`}
          </div>
        </div>
      </div>

      <!-- History Table Card -->
      <div class="card">
        <div class="table-responsive">
          <table class="data-table">
            <thead>
              <tr>
                <th>${I18N.t('type')}</th>
                <th>${I18N.t('source')}</th>
                <th>${I18N.t('summary_event')}</th>
                <th>${I18N.t('status')}</th>
                <th>${I18N.t('timestamp')}</th>
                <th style="text-align: center;">${I18N.t('actions')}</th>
              </tr>
            </thead>
            <tbody>
              ${records.length > 0 ? records.map((r, idx) => {
                const badgeClass = (r.badge_level === 'CRITICAL' || r.badge_level === 'HIGH' || r.badge_level === 'DISEASED')
                  ? 'badge-critical'
                  : ((r.badge_level === 'WARNING' || r.badge_level === 'MEDIUM' || r.badge_level === 'AT_RISK')
                    ? 'badge-warning'
                    : 'badge-optimal');

                const icon = r.record_type === 'SENSOR' 
                  ? Icons.droplet 
                  : (r.record_type === 'DISEASE' 
                    ? Icons.plantHealth 
                    : (r.record_type === 'PEST' ? Icons.pest : Icons.alertTriangle));

                return `
                  <tr>
                    <td>
                      <div style="display: flex; align-items: center; gap: 8px;">
                        <span style="color: var(--primary); display: flex;">${icon}</span>
                        <strong>${I18N.translateRecordType(r.record_type)}</strong>
                      </div>
                    </td>
                    <td><span style="font-weight: 600; color: var(--text-main);">${r.source || 'System'}</span></td>
                    <td style="line-height: 1.4; font-size: 0.88rem;">${r.summary}</td>
                    <td><span class="badge ${badgeClass}">${I18N.translateStatus(r.badge_level)}</span></td>
                    <td style="color: var(--text-dim); font-size: 0.82rem; white-space: nowrap;">${r.timestamp ? r.timestamp.substring(0, 19) : ''}</td>
                    <td style="text-align: center;">
                      <button class="btn btn-sm btn-secondary" onclick="App.openHistoryDetailsModal(${idx})" title="${isAr ? 'معاينة التفاصيل' : 'View Details'}">
                        ${Icons.document} <span>${isAr ? 'معاينة' : 'Details'}</span>
                      </button>
                    </td>
                  </tr>
                `;
              }).join('') : `
                <tr>
                  <td colspan="6" style="text-align: center; padding: 32px; color: var(--text-dim);">
                    ${isAr ? 'لا توجد سجلات مطابقة لمعايير البحث والتصفية المحددة.' : 'No historical logs matched the selected criteria.'}
                  </td>
                </tr>
              `}
            </tbody>
          </table>
        </div>
      </div>
    `;
  },

  filterHistoryCategory(cat) {
    this.activeHistoryCategory = cat;
    this.renderHistory(document.getElementById('app-viewport'));
  },

  filterHistoryTimeframe(tf) {
    this.activeHistoryTimeframe = tf;
    this.renderHistory(document.getElementById('app-viewport'));
  },

  debounceHistorySearch(val) {
    clearTimeout(this._historySearchTimer);
    this._historySearchTimer = setTimeout(() => {
      this.activeHistorySearch = val;
      this.renderHistory(document.getElementById('app-viewport'));
    }, 300);
  },

  async exportHistoryCsv() {
    const isAr = I18N.isArabic();
    const cat = this.activeHistoryCategory || 'all';
    const tf = this.activeHistoryTimeframe || 'all';
    try {
      this.showToast(isAr ? 'جاري تجهيز وتصدير سجل الأحداث...' : 'Generating history logs CSV export...', 'info');
      await API.reports.exportHistoryCsv(cat, tf);
      this.showToast(isAr ? 'تم تنزيل ملف السجل بنجاح.' : 'History CSV downloaded successfully.', 'optimal');
    } catch (e) {
      this.showToast(isAr ? 'تعذر تنزيل ملف السجل.' : 'Failed to export history CSV.', 'critical');
    }
  },

  openHistoryDetailsModal(idx) {
    const isAr = I18N.isArabic();
    const records = this.cachedHistoryRecords || [];
    const r = records[idx];
    if (!r) return;

    const modal = document.getElementById('generic-modal');
    const box = document.getElementById('generic-modal-box');
    if (!modal || !box) return;

    const badgeClass = (r.badge_level === 'CRITICAL' || r.badge_level === 'HIGH' || r.badge_level === 'DISEASED')
      ? 'badge-critical'
      : ((r.badge_level === 'WARNING' || r.badge_level === 'MEDIUM' || r.badge_level === 'AT_RISK')
        ? 'badge-warning'
        : 'badge-optimal');

    box.innerHTML = `
      <div class="modal-header">
        <div style="display: flex; align-items: center; gap: 8px;">
          <h3 class="modal-title">${I18N.t('event_details_modal')}</h3>
        </div>
        <button class="modal-close-btn" onclick="document.getElementById('generic-modal').classList.remove('active')">&times;</button>
      </div>

      <div style="padding: 12px 0;">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px;">
          <span style="font-size: 1.15rem; font-weight: 800; color: var(--text-main);">${I18N.translateRecordType(r.record_type)}</span>
          <span class="badge ${badgeClass}">${I18N.translateStatus(r.badge_level)}</span>
        </div>

        <div style="background: var(--bg-surface-elevated); padding: 14px 16px; border-radius: var(--radius-md); border: 1px solid var(--border-color); margin-bottom: 16px; line-height: 1.6; font-size: 0.95rem;">
          <strong style="display: block; color: var(--text-dim); font-size: 0.78rem; margin-bottom: 4px;">${isAr ? 'تفاصيل السجل والقياس:' : 'Log Summary:'}</strong>
          ${r.summary}
        </div>

        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-bottom: 18px; font-size: 0.85rem;">
          <div style="background: var(--bg-surface); padding: 10px; border-radius: var(--radius-sm); border: 1px solid var(--border-color);">
            <span style="color: var(--text-dim); display: block; font-size: 0.75rem;">${isAr ? 'المصدر / العقدة' : 'Source Node'}:</span>
            <strong style="color: var(--text-main);">${r.source || 'Central System'}</strong>
          </div>
          <div style="background: var(--bg-surface); padding: 10px; border-radius: var(--radius-sm); border: 1px solid var(--border-color);">
            <span style="color: var(--text-dim); display: block; font-size: 0.75rem;">${isAr ? 'التوقيت المسجل' : 'Recorded Timestamp'}:</span>
            <strong style="color: var(--text-main);">${r.timestamp || 'Just now'}</strong>
          </div>
        </div>

        <div style="display: flex; justify-content: flex-end; gap: 10px; border-top: 1px solid var(--border-color); padding-top: 14px;">
          <button type="button" class="btn btn-secondary" onclick="document.getElementById('generic-modal').classList.remove('active')">
            ${isAr ? 'إغلاق' : 'Close'}
          </button>
          ${r.record_type === 'SENSOR' ? `
            <button type="button" class="btn btn-primary" onclick="document.getElementById('generic-modal').classList.remove('active'); App.navigate('soil');">
              ${isAr ? 'الانتقال لشاشة التربة ←' : 'Go to Soil Screen →'}
            </button>
          ` : (r.record_type === 'ALERT' ? `
            <button type="button" class="btn btn-primary" onclick="document.getElementById('generic-modal').classList.remove('active'); App.navigate('alerts');">
              ${isAr ? 'الانتقال لمركز التنبيهات ←' : 'Go to Alerts Center →'}
            </button>
          ` : (r.record_type === 'PEST' ? `
            <button type="button" class="btn btn-primary" onclick="document.getElementById('generic-modal').classList.remove('active'); App.navigate('pest');">
              ${isAr ? 'الانتقال لشاشة الآفات ←' : 'Go to Pest Control →'}
            </button>
          ` : `
            <button type="button" class="btn btn-primary" onclick="document.getElementById('generic-modal').classList.remove('active'); App.navigate('plant-health');">
              ${isAr ? 'الانتقال لفحص النبات ←' : 'Go to Plant Health →'}
            </button>
          `))}
        </div>
      </div>
    `;

    modal.classList.add('active');
  },

  // -------------------------------------------------------------
  // SCREEN 11: REPORTS & PDF GENERATOR
  // -------------------------------------------------------------
  async renderReports(container) {
    container.innerHTML = this.getLoadingHTML();

    const period = this.activeReportPeriod || 'week';
    const zoneId = this.activeReportZone || 'all';
    const isAr = I18N.isArabic();

    const res = await API.reports.generate(period, zoneId);
    const r = (res && res.report) ? res.report : {};
    const s = r.soil_summary || {};
    const recs = isAr ? (r.recommendations_ar || r.recommendations || []) : (r.recommendations || []);
    const diseases = r.disease_summary || [];
    const pests = r.pest_summary || [];

    const zoneDisplay = isAr
      ? (r.zone_name_ar || (zoneId === 'all' ? 'كافة المناطق' : `المنطقة ${zoneId}`))
      : (r.zone_name || (zoneId === 'all' ? 'All Zones' : `Zone ${zoneId}`));

    const periodDisplay = isAr
      ? (r.period_ar || (period === 'day' ? 'آخر 24 ساعة' : (period === 'month' ? 'آخر 30 يوماً' : 'آخر 7 أيام')))
      : (r.period || (period === 'day' ? '24 Hours' : (period === 'month' ? 'Past 30 Days' : 'Past 7 Days')));

    const kpiCards = [
      { label: I18N.t('avg_moisture'), val: `${s.avg_moisture ?? 45}%`, target: isAr ? 'المثالي: 40-60%' : 'Target: 40-60%', color: '#0284C7' },
      { label: I18N.t('avg_temp'), val: `${s.avg_temperature ?? 28}°C`, target: isAr ? 'المثالي: 20-30°C' : 'Target: 20-30°C', color: '#F59E0B' },
      { label: I18N.t('air_humidity'), val: `${s.avg_humidity ?? 62}%`, target: isAr ? 'المثالي: 50-75%' : 'Target: 50-75%', color: '#10B981' },
      { label: I18N.t('soil_ph'), val: `${s.avg_ph ?? 6.5}`, target: isAr ? 'المثالي: 6.0-7.5' : 'Target: 6.0-7.5', color: '#8B5CF6' },
      { label: I18N.t('soil_ec'), val: `${s.avg_ec ?? 1.85} <small style="font-size:0.72rem;font-weight:700;">mS/cm</small>`, target: isAr ? 'المثالي: 1.0-2.5' : 'Target: 1.0-2.5', color: '#D97706' },
      { label: I18N.t('nitrogen_n'), val: `${s.avg_nitrogen ?? 72} <small style="font-size:0.72rem;font-weight:700;">mg/kg</small>`, target: isAr ? 'نيتروجين' : 'Nitrogen', color: '#059669' },
      { label: I18N.t('phosphorus_p'), val: `${s.avg_phosphorus ?? 58} <small style="font-size:0.72rem;font-weight:700;">mg/kg</small>`, target: isAr ? 'فوسفور' : 'Phosphorus', color: '#0D9488' },
      { label: I18N.t('potassium_k'), val: `${s.avg_potassium ?? 85} <small style="font-size:0.72rem;font-weight:700;">mg/kg</small>`, target: isAr ? 'بوتاسيوم' : 'Potassium', color: '#16A34A' }
    ];

    container.innerHTML = `
      <div class="reports-toolbar no-print" style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; flex-wrap: wrap; gap: 14px;">
        <div>
          <h2 style="font-size: 1.65rem; font-weight: 800;" data-i18n="reports_title">${I18N.t('reports_title')}</h2>
          <p style="color: var(--text-muted); font-size: 0.9rem;" data-i18n="reports_sub">${I18N.t('reports_sub')}</p>
        </div>
        <div style="display: flex; gap: 10px; flex-wrap: wrap; align-items: center;">
          <select class="form-select" style="width: 145px;" onchange="App.filterReportsPeriod(this.value)">
            <option value="day" ${period === 'day' ? 'selected' : ''}>${I18N.t('period_day')}</option>
            <option value="week" ${period === 'week' ? 'selected' : ''}>${I18N.t('period_week')}</option>
            <option value="month" ${period === 'month' ? 'selected' : ''}>${I18N.t('period_month')}</option>
          </select>
          <select class="form-select" style="width: 145px;" onchange="App.filterReportsZone(this.value)">
            <option value="all" ${zoneId === 'all' ? 'selected' : ''}>${I18N.t('all_zones')}</option>
            <option value="1" ${zoneId === '1' ? 'selected' : ''}>Zone A</option>
            <option value="3" ${zoneId === '3' ? 'selected' : ''}>Zone B</option>
            <option value="4" ${zoneId === '4' ? 'selected' : ''}>Zone C</option>
          </select>
          <button class="btn btn-secondary" onclick="App.exportReportCsv()" style="display: inline-flex; align-items: center; gap: 6px;">
            ${Icons.download} <span>${I18N.t('export_csv')}</span>
          </button>
          <button class="btn btn-primary" onclick="App.openReportPrintModal()" style="display: inline-flex; align-items: center; gap: 6px;">
            ${Icons.printer || Icons.reports} <span>${I18N.t('print_preview_academic')}</span>
          </button>
        </div>
      </div>

      <!-- Main Overview Report Card -->
      <div class="card printable-inline-card" style="margin-bottom: 24px;">
        <div class="reports-hero-banner">
          <div style="display: flex; align-items: center; gap: 14px; flex-wrap: wrap;">
            <img src="/assets/branding/plantiq-logo-light.png" alt="PlantIQ" style="height: 38px; width: auto; object-fit: contain;">
            <div>
              <h3 style="font-size: 1.25rem; font-weight: 800; color: var(--text-main); margin-bottom: 2px;">
                ${I18N.t('agronomic_report_title')}
              </h3>
              <div style="font-size: 0.82rem; color: var(--text-dim);">
                ${isAr ? 'مراقبة التربة، تشخيص النبتة، والردع الصوتي الذكي' : 'Soil Telemetry, Plant Vision & Bio-Acoustic Deterrent'}
              </div>
            </div>
          </div>
          <div class="reports-meta-pill-row">
            <span class="reports-meta-pill">${I18N.t('period')}: <strong style="color:var(--text-main);">${periodDisplay}</strong></span>
            <span class="reports-meta-pill">${I18N.t('filter_zone_label')}: <strong style="color:var(--text-main);">${zoneDisplay}</strong></span>
            <span class="reports-meta-pill">${isAr ? 'الجهاز:' : 'Device:'} <strong class="ltr-token" style="color:#059669;">PIQ-2026-001</strong></span>
          </div>
        </div>

        <!-- Balanced 4x2 KPI Cards -->
        <h4 style="font-size: 1.02rem; font-weight: 700; margin-bottom: 12px;" data-i18n="summary_soil">${I18N.t('summary_soil')}</h4>
        <div class="reports-kpi-grid">
          ${kpiCards.map(c => `
            <div class="reports-kpi-card" style="--kpi-accent: ${c.color};">
              <span class="reports-kpi-label">${c.label}</span>
              <div class="reports-kpi-value" style="color: ${c.color};"><span class="ltr-token">${c.val}</span></div>
              <span class="reports-kpi-target">${c.target}</span>
            </div>
          `).join('')}
        </div>

        <!-- Soil Crop Suitability Quick Strip -->
        <div style="display: flex; flex-wrap: wrap; gap: 10px; align-items: center; justify-content: space-between; background: var(--bg-surface-elevated); border: 1px solid var(--border-color); border-radius: var(--radius-md); padding: 12px 16px; margin-bottom: 20px;">
          <div style="font-size: 0.85rem;">
            <strong style="color: #059669;">${isAr ? '✓ محاصيل مناسبة للتربة الحالية:' : '✓ Suitable Crops:'}</strong>
            <span style="color: var(--text-main); margin-inline-start: 6px;">${isAr ? 'الذرة، الطماطم، التفاح، الخزامى السعودية، القمح' : 'Corn, Tomato, Apple, Saudi Lavender, Wheat'}</span>
          </div>
          <div style="font-size: 0.85rem;">
            <strong style="color: #DC2626;">${isAr ? '✕ غير مناسبة:' : '✕ Unsuitable:'}</strong>
            <span style="color: var(--text-dim); margin-inline-start: 6px;">${isAr ? 'المانجو، الريحان' : 'Mango, Basil'}</span>
          </div>
        </div>

        <!-- Foliar & Intrusion Summary -->
        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 16px; margin-bottom: 20px;">
          <div style="background: var(--bg-surface-elevated); padding: 16px; border-radius: var(--radius-md); border: 1px solid var(--border-color);">
            <h5 style="font-size: 0.95rem; font-weight: 700; margin-bottom: 10px; display: flex; align-items: center; gap: 8px;">
              ${Icons.plantHealth} ${I18N.t('summary_diseases')}
            </h5>
            ${diseases.length > 0 ? `
              <div style="display: flex; flex-direction: column; gap: 8px;">
                ${diseases.map(d => `
                  <div style="display: flex; justify-content: space-between; align-items: center; font-size: 0.85rem; padding: 6px 0; border-bottom: 1px solid var(--border-color);">
                    <span>${d.disease_name}</span>
                    <span class="badge ${d.health_status === 'DISEASED' ? 'badge-critical' : 'badge-optimal'}">${d.count} ${isAr ? 'حالة' : 'scans'} (${(Number(d.avg_conf) || 90) > 1 ? Math.round(Number(d.avg_conf)) : Math.round((Number(d.avg_conf) || 0.9) * 100)}%)</span>
                  </div>
                `).join('')}
              </div>
            ` : `
              <div style="color: var(--text-dim); font-size: 0.85rem; padding: 10px 0;">${isAr ? 'لا توجد إصابات فطرية مسجلة خلال الفترة المحددة.' : 'No active foliar infections recorded during timeframe.'}</div>
            `}
          </div>

          <div style="background: var(--bg-surface-elevated); padding: 16px; border-radius: var(--radius-md); border: 1px solid var(--border-color);">
            <h5 style="font-size: 0.95rem; font-weight: 700; margin-bottom: 10px; display: flex; align-items: center; gap: 8px;">
              ${Icons.pest} ${I18N.t('summary_pests')}
            </h5>
            ${pests.length > 0 ? `
              <div style="display: flex; flex-direction: column; gap: 8px;">
                ${pests.map(p => `
                  <div style="display: flex; justify-content: space-between; align-items: center; font-size: 0.85rem; padding: 6px 0; border-bottom: 1px solid var(--border-color);">
                    <span>${p.pest_type}</span>
                    <span class="badge badge-warning">${p.count} ${isAr ? 'رصد' : 'detections'}</span>
                  </div>
                `).join('')}
              </div>
            ` : `
              <div style="color: var(--text-dim); font-size: 0.85rem; padding: 10px 0;">${isAr ? 'لا توجد هجمات طيور أو حيوانات ضارة خلال الفترة.' : 'Zero bird or animal intrusions detected in period.'}</div>
            `}
          </div>
        </div>

        <!-- Agronomic Recommendations -->
        <h4 style="font-size: 1.02rem; font-weight: 700; margin-bottom: 10px;" data-i18n="recommendations_heading">${I18N.t('recommendations_heading')}</h4>
        <div style="background-color: var(--bg-surface-elevated); border-inline-start: 4px solid var(--primary); padding: 14px 18px; border-radius: var(--radius-sm);">
          ${recs.length > 0 ? `
            <ul style="padding-inline-start: 20px; font-size: 0.9rem; line-height: 1.65; margin: 0;">
              ${recs.map(rec => `<li style="margin-bottom: 6px;">${rec}</li>`).join('')}
            </ul>
          ` : `
            <div style="color: var(--text-dim); font-size: 0.88rem;">${isAr ? 'قراءات التربة مستقرة وتناسب الذرة والطماطم والتفاح والخزامى السعودية.' : 'Soil telemetry stable and optimal for Corn, Tomato, Apple, and Saudi Lavender.'}</div>
          `}
        </div>
      </div>
    `;
  },

  filterReportsPeriod(val) {
    this.activeReportPeriod = val;
    this.renderReports(document.getElementById('app-viewport'));
  },

  filterReportsZone(val) {
    this.activeReportZone = val;
    this.renderReports(document.getElementById('app-viewport'));
  },

  async exportReportCsv() {
    const isAr = I18N.isArabic();
    const period = this.activeReportPeriod || 'week';
    const zoneId = this.activeReportZone || 'all';

    try {
      this.showToast(isAr ? 'جاري تجهيز وتنزيل ملف البيانات الزراعية...' : 'Generating and downloading telemetry CSV dataset...', 'info');
      await API.reports.exportCsv(period, zoneId);
      this.showToast(isAr ? 'تم تنزيل ملف CSV بنجاح.' : 'CSV dataset downloaded successfully.', 'optimal');
    } catch (err) {
      console.error(err);
      this.showToast(isAr ? 'تعذر تصدير ملف CSV.' : 'Failed to export CSV dataset.', 'critical');
    }
  },

  async openReportPrintModal() {
    const isAr = I18N.isArabic();
    const period = this.activeReportPeriod || 'week';
    const zoneId = this.activeReportZone || 'all';

    const modal = document.getElementById('generic-modal');
    const box = document.getElementById('generic-modal-box');
    if (!modal || !box) return;

    box.classList.add('modal-wide-print');
    box.innerHTML = `<div style="padding: 40px; text-align: center;">${this.getLoadingHTML()}</div>`;
    modal.classList.add('active');
    document.body.classList.add('printing-modal');

    const res = await API.reports.generate(period, zoneId);
    const r = (res && res.report) ? res.report : {};
    const s = r.soil_summary || {};
    const recs = isAr ? (r.recommendations_ar || r.recommendations || []) : (r.recommendations || []);
    const diseases = r.disease_summary || [];
    const pests = r.pest_summary || [];

    const zoneDisplay = isAr
      ? (r.zone_name_ar || (zoneId === 'all' ? 'كافة المناطق' : `المنطقة ${zoneId}`))
      : (r.zone_name || (zoneId === 'all' ? 'All Zones' : `Zone ${zoneId}`));

    const periodDisplay = isAr
      ? (r.period_ar || (period === 'day' ? 'آخر 24 ساعة' : (period === 'month' ? 'آخر 30 يوماً' : 'آخر 7 أيام')))
      : (r.period || (period === 'day' ? '24 Hours' : (period === 'month' ? 'Past 30 Days' : 'Past 7 Days')));
    const dateRangePart = r.date_range ? ` (${r.date_range})` : '';
    const readingsCount = (s.total_readings !== undefined && s.total_readings !== null) ? s.total_readings : 0;

    box.innerHTML = `
      <div class="modal-header no-print" style="border-bottom: 1px solid var(--border-color); padding-bottom: 12px;">
        <div style="display: flex; align-items: center; gap: 8px;">
          <h3 class="modal-title" style="font-weight: 800; font-size: 1.15rem; color: var(--text-main);">
            ${isAr ? 'معاينة التقرير الميداني للطباعة' : 'PlantIQ Printable Report Preview'}
          </h3>
        </div>
        <button class="modal-close-btn" onclick="App.closeReportPrintModal()">&times;</button>
      </div>

      <div class="printable-report-sheet" id="printable-academic-doc">
        <!-- Clean PlantIQ Report Header -->
        <div class="report-header-banner">
          <div class="report-brand-lockup">
            <img src="/assets/branding/plantiq-logo-light.png" alt="PlantIQ" class="report-print-logo">
            <div>
              <div style="font-size: 12pt; font-weight: 800; color: #065F46;">
                ${isAr ? 'منظومة PlantIQ للزراعة الذكية' : 'PlantIQ Smart Agriculture'}
              </div>
              <div style="font-size: 9pt; color: #475569;">
                ${isAr ? 'مراقبة التربة • تشخيص النبات • الردع الصوتي للطيور' : 'Soil Telemetry • Plant Vision • Acoustic Deterrent'}
              </div>
            </div>
          </div>
          <div style="text-align: end; font-size: 9pt; color: #334155;">
            <div><strong>${isAr ? 'الجهاز:' : 'Device:'}</strong> <span class="ltr-token">PIQ-2026-001</span></div>
            <div><strong>${isAr ? 'التاريخ:' : 'Date:'}</strong> <span class="ltr-token">${r.generated_at || new Date().toLocaleDateString('en-CA')}</span></div>
          </div>
        </div>

        <!-- Document Main Title -->
        <h1 class="report-main-title" style="text-align: center; margin: 14px 0 8px 0;">
          ${I18N.t('official_report_heading')}
        </h1>
        <div style="text-align: center; font-size: 10pt; color: #334155; margin-bottom: 18px; background: #F8FAFC; padding: 8px 12px; border-radius: 6px; border: 1px solid #E2E8F0;">
          <strong>${isAr ? 'النطاق:' : 'Zone:'}</strong> ${zoneDisplay} &nbsp;|&nbsp;
          <strong>${isAr ? 'الفترة:' : 'Period:'}</strong> ${periodDisplay}${dateRangePart} &nbsp;|&nbsp;
          <strong>${isAr ? 'القراءات:' : 'Readings:'}</strong> ${readingsCount}
        </div>

        <!-- Telemetry Summary Table -->
        <h2 class="report-sub-title">${isAr ? '1. قياسات مسبار التربة والمؤشرات الفيزيوكيميائية' : '1. Soil Probe & Electrochemical Telemetry'}</h2>
        <table class="report-table">
          <thead>
            <tr>
              <th>${isAr ? 'المؤشر البيئي' : 'Parameter'}</th>
              <th>${isAr ? 'المتوسط المسجل' : 'Measured Mean'}</th>
              <th>${isAr ? 'النطاق المرجعي' : 'Standard Baseline'}</th>
              <th>${isAr ? 'الحالة والتقييم' : 'Status'}</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td><strong>${isAr ? 'رطوبة التربة الحجمية (Moisture)' : 'Volumetric Soil Moisture'}</strong></td>
              <td><span class="ltr-token">${s.avg_moisture ?? 45}%</span></td>
              <td><span class="ltr-token">40% - 60%</span></td>
              <td>${(s.avg_moisture ?? 45) >= 40 && (s.avg_moisture ?? 45) <= 60 ? (isAr ? 'مثالي ومتوازن' : 'Optimal Balance') : (isAr ? 'يحتاج متابعة' : 'Monitor')}</td>
            </tr>
            <tr>
              <td><strong>${isAr ? 'درجة حرارة التربة (Temperature)' : 'Soil Temperature'}</strong></td>
              <td><span class="ltr-token">${s.avg_temperature ?? 28}°C</span></td>
              <td><span class="ltr-token">20°C - 30°C</span></td>
              <td>${(s.avg_temperature ?? 28) <= 30 ? (isAr ? 'ضمن الحدود الطبيعية' : 'Normal / Favorable') : (isAr ? 'مرتفع نسبياً' : 'Slightly High')}</td>
            </tr>
            <tr>
              <td><strong>${isAr ? 'الرطوبة النسبية للجو (Air Humidity)' : 'Ambient Humidity'}</strong></td>
              <td><span class="ltr-token">${s.avg_humidity ?? 62}%</span></td>
              <td><span class="ltr-token">50% - 75%</span></td>
              <td>${isAr ? 'مناسب للنمو الخضري' : 'Vegetative Standard'}</td>
            </tr>
            <tr>
              <td><strong>${isAr ? 'درجة حموضة التربة (pH)' : 'Soil Reaction (pH)'}</strong></td>
              <td><span class="ltr-token">${s.avg_ph ?? 6.5}</span></td>
              <td><span class="ltr-token">6.0 - 7.5</span></td>
              <td>${(s.avg_ph ?? 6.5) >= 6.0 && (s.avg_ph ?? 6.5) <= 7.5 ? (isAr ? 'متعادل ومثالي للامتصاص' : 'Neutral / Optimal') : (isAr ? 'خارج النطاق' : 'Out of Bounds')}</td>
            </tr>
            <tr>
              <td><strong>${isAr ? 'الملوحة الكهربائية (EC)' : 'Soil Salinity (EC)'}</strong></td>
              <td><span class="ltr-token">${s.avg_ec ?? 1.85} mS/cm</span></td>
              <td><span class="ltr-token">1.0 - 2.5 mS/cm</span></td>
              <td>${(s.avg_ec ?? 1.85) <= 2.5 ? (isAr ? 'مستوى ملحي آمن' : 'Safe Salinity Level') : (isAr ? 'مرتفع' : 'Elevated')}</td>
            </tr>
            <tr>
              <td><strong>${isAr ? 'النيتروجين (N)' : 'Nitrogen (N)'}</strong></td>
              <td><span class="ltr-token">${s.avg_nitrogen ?? 72} mg/kg</span></td>
              <td><span class="ltr-token">50 - 100 mg/kg</span></td>
              <td>${isAr ? 'كافٍ للنمو الورقي' : 'Sufficient Nutrition'}</td>
            </tr>
            <tr>
              <td><strong>${isAr ? 'الفوسفور (P)' : 'Phosphorus (P)'}</strong></td>
              <td><span class="ltr-token">${s.avg_phosphorus ?? 58} mg/kg</span></td>
              <td><span class="ltr-token">40 - 80 mg/kg</span></td>
              <td>${isAr ? 'متوازن لنمو الجذور' : 'Balanced Vitality'}</td>
            </tr>
            <tr>
              <td><strong>${isAr ? 'البوتاسيوم (K)' : 'Potassium (K)'}</strong></td>
              <td><span class="ltr-token">${s.avg_potassium ?? 85} mg/kg</span></td>
              <td><span class="ltr-token">60 - 120 mg/kg</span></td>
              <td>${isAr ? 'ممتاز لجودة الثمار' : 'Optimal Quality'}</td>
            </tr>
          </tbody>
        </table>

        <!-- Crop Protection & Detections -->
        <h2 class="report-sub-title">${isAr ? '2. تشخيص صحة النبات ورصد الطيور' : '2. Plant Health & Bio-Acoustic Deterrent'}</h2>
        <div class="report-body-text" style="margin-bottom: 12px;">
          ${diseases.length > 0 ? `
            <p><strong>${isAr ? 'نتائج فحص الكاميرا:' : 'Leaf Camera Diagnostics:'}</strong>
              ${diseases.map(d => `${d.disease_name} (${d.count} ${isAr ? 'حالة' : 'records'})`).join(' • ')}.
            </p>
          ` : `
            <p>${isAr ? 'لم يتم رصد أي تفشٍ لأمراض فطرية أو بكتيرية حرجة خلال هذه الفترة.' : 'No critical foliar pathogens recorded in this period.'}</p>
          `}
          ${pests.length > 0 ? `
            <p><strong>${isAr ? 'رصد الطيور والردع الصوتي:' : 'Avian Deterrent Activity:'}</strong>
              ${pests.map(p => `${p.pest_type} (${p.count} ${isAr ? 'رصد ميداني' : 'events'})`).join(' • ')}.
            </p>
          ` : `
            <p>${isAr ? 'الردع الصوتي فوق الصوتي أبقت الحقل آمناً من أي اقتحامات للطيور الضارة.' : 'Automated bio-acoustic deterrent maintained perimeter safety against birds.'}</p>
          `}
        </div>

        <!-- Recommendations -->
        <h2 class="report-sub-title">${isAr ? '3. التوصيات الزراعية المعتمدة' : '3. Field Recommendations'}</h2>
        <div class="report-body-text" style="margin-bottom: 18px;">
          <ol style="padding-inline-start: 22px; margin: 0;">
            ${(recs.length > 0 ? recs : [isAr ? 'قراءات التربة مناسبة للذرة والطماطم والتفاح والخزامى السعودية.' : 'Soil telemetry balanced for Corn, Tomato, Apple, and Saudi Lavender.']).map(rec => `<li style="margin-bottom: 6px;">${rec}</li>`).join('')}
          </ol>
        </div>

        <!-- Clean PlantIQ Signoff Footer -->
        <div style="border-top: 1px solid #CBD5E1; padding-top: 10px; margin-top: 16px; display: flex; justify-content: space-between; font-size: 9pt; color: #475569;">
          <div>PlantIQ Autonomous Field Monitoring System • PIQ-2026-001</div>
          <div>${isAr ? 'تم التوليد تلقائياً عبر منصة PlantIQ' : 'Generated automatically via PlantIQ'}</div>
        </div>
      </div>

      <!-- Action buttons (Hidden during actual printing) -->
      <div class="modal-actions no-print" style="margin-top: 16px; border-top: 1px solid var(--border-color); padding-top: 14px;">
        <button type="button" class="btn btn-secondary" onclick="App.closeReportPrintModal()">
          ${isAr ? 'إغلاق' : 'Close'}
        </button>
        <button type="button" class="btn btn-primary" onclick="App.printOfficialReport()" style="display: inline-flex; align-items: center; gap: 6px;">
          ${Icons.printer || Icons.download} <span>${isAr ? 'طباعة / حفظ التقرير PDF' : 'Print / Save PDF'}</span>
        </button>
      </div>
    `;
  },

  closeReportPrintModal() {
    document.body.classList.remove('printing-modal');
    const modal = document.getElementById('generic-modal');
    const box = document.getElementById('generic-modal-box');
    if (modal) modal.classList.remove('active');
    if (box) box.classList.remove('modal-wide-print');
  },

  printOfficialReport() {
    const sheet = document.getElementById('printable-academic-doc');
    if (!sheet) { window.print(); return; }
    const isAr = I18N.isArabic();
    const origin = window.location.origin;
    const htmlContent = sheet.outerHTML.replace(/src="\/assets\//g, `src="${origin}/assets/`);

    const win = window.open('', '_blank', 'width=940,height=1050');
    if (!win) {
      window.print();
      return;
    }
    win.document.write(`<!DOCTYPE html>
<html lang="${isAr ? 'ar' : 'en'}" dir="${isAr ? 'rtl' : 'ltr'}">
<head>
  <meta charset="UTF-8">
  <title>PlantIQ Official Agronomic Report</title>
  <link href="https://fonts.googleapis.com/css2?family=Tajawal:wght@400;500;700;800&display=swap" rel="stylesheet">
  <style>
    * { box-sizing: border-box; -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; }
    body { margin: 0; padding: 18px 24px; background: #FFF; color: #0F172A; font-family: 'Tajawal', 'Times New Roman', serif; }
    .ltr-token { direction: ltr; unicode-bidi: isolate; display: inline-block; }
    .printable-report-sheet { width: 100%; background: #FFF; }
    .report-header-banner { border-bottom: 2px solid #059669; padding-bottom: 12px; margin-bottom: 16px; display: flex; justify-content: space-between; align-items: center; gap: 16px; }
    .report-brand-lockup { display: flex; align-items: center; gap: 12px; }
    .report-print-logo { height: 42px; width: auto; }
    .report-univ-logo { height: 46px; width: auto; }
    .report-main-title { font-size: 15pt; font-weight: 800; text-align: center; margin: 12px 0 8px 0; color: #0F172A; }
    .report-sub-title { font-size: 12pt; font-weight: 800; color: #065F46; margin: 14px 0 8px 0; padding-inline-start: 8px; border-inline-start: 3px solid #10B981; }
    .report-table { width: 100%; border-collapse: collapse; margin: 8px 0 14px 0; }
    .report-table th, .report-table td { border: 1px solid #CBD5E1; padding: 7px 10px; text-align: start; font-size: 10.5pt; }
    .report-table th { background: #ECFDF5; color: #065F46; font-weight: 700; }
    .report-body-text { font-size: 10.5pt; line-height: 1.6; }
    @page { size: A4 portrait; margin: 12mm 14mm; }
  </style>
</head>
<body>
  ${htmlContent}
  <script>
    window.onload = function() { setTimeout(function() { window.print(); }, 350); };
  <\/script>
</body>
</html>`);
    win.document.close();
  },

  // -------------------------------------------------------------
  // SCREEN 12: USER PROFILE & SETTINGS
  // -------------------------------------------------------------
  async renderProfile(container) {
    container.innerHTML = this.getLoadingHTML();

    try {
      const meRes = await API.auth.getMe();
      if (meRes && meRes.success && meRes.user) {
        this.currentUser = { ...this.currentUser, ...meRes.user };
        localStorage.setItem('plantiq_user', JSON.stringify(this.currentUser));
      }
    } catch (e) {
      console.warn('Could not refresh user profile:', e);
    }

    const u = this.currentUser || { name: 'Smart Farmer', email: 'user@plantiq.sa', role: 'USER' };
    const isAr = I18N.isArabic();

    container.innerHTML = `
      <div style="margin-bottom: 24px;">
        <h2 style="font-size: 1.75rem; font-weight: 800;" data-i18n="profile_title">${I18N.t('profile_title')}</h2>
        <p style="color: var(--text-muted); font-size: 0.9rem;" data-i18n="profile_sub">${I18N.t('profile_sub')}</p>
      </div>

      <div class="grid-half">
        <!-- Account Info -->
        <div class="card">
          <div class="card-header">
            <div class="card-title">${Icons.user} ${I18N.t("account_details")}</div>
            <div style="display: flex; gap: 6px; align-items: center; flex-wrap: wrap;">
              ${u.job_title ? `<span class="badge badge-info">${this.localizeJobTitle(u.job_title, u.role)}</span>` : ''}
              <span class="badge ${u.role === 'ADMIN' ? 'badge-warning' : 'badge-optimal'}">${I18N.translateRole ? I18N.translateRole(u.role) : u.role}</span>
            </div>
          </div>

          <form id="profile-edit-form">
            <!-- Full Name (Editable) -->
            <div class="form-group">
              <label class="form-label" data-i18n="full_name">${I18N.t('full_name')}</label>
              <input type="text" id="prof-name" class="form-input" value="${u.name || ''}" required placeholder="${isAr ? 'الاسم الكامل' : 'Full Name'}">
            </div>

            ${u.university_id ? `
            <!-- University ID (Read-Only & Locked) -->
            <div class="form-group">
              <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 4px;">
                <label class="form-label" style="margin-bottom: 0;">${isAr ? 'الرقم الجامعي (University ID)' : 'University ID'}</label>
                <span style="font-size: 0.72rem; color: var(--text-dim); display: inline-flex; align-items: center; gap: 4px;">
                  ${Icons.shield} ${isAr ? 'مرتبط بالسجل الأكاديمي' : 'Verified Student ID'}
                </span>
              </div>
              <input type="text" id="prof-university-id" dir="ltr" class="form-input" value="${u.university_id}" readonly disabled style="text-align: ${isAr ? 'right' : 'left'}; background-color: var(--bg-surface-elevated); opacity: 0.85; cursor: not-allowed; border-color: var(--border-color); color: var(--text-muted); font-family: monospace;">
            </div>
            ` : ''}

            <!-- Username (Read-Only & Locked) -->
            <div class="form-group">
              <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 4px;">
                <label class="form-label" style="margin-bottom: 0;">${isAr ? 'اسم المستخدم' : 'Username'}</label>
                <span style="font-size: 0.72rem; color: var(--text-dim); display: inline-flex; align-items: center; gap: 4px;">
                  ${Icons.shield} ${I18N.t('username_locked_hint')}
                </span>
              </div>
              <input type="text" id="prof-username" dir="ltr" class="form-input" value="${u.username || ''}" readonly disabled style="text-align: ${isAr ? 'right' : 'left'}; background-color: var(--bg-surface-elevated); opacity: 0.85; cursor: not-allowed; border-color: var(--border-color); color: var(--text-muted);">
            </div>

            <!-- Email Address (Read-Only & Locked) -->
            <div class="form-group">
              <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 4px;">
                <label class="form-label" style="margin-bottom: 0;" data-i18n="email_address">${I18N.t('email_address')}</label>
                <span style="font-size: 0.72rem; color: var(--text-dim); display: inline-flex; align-items: center; gap: 4px;">
                  ${Icons.shield} ${I18N.t('email_locked_hint')}
                </span>
              </div>
              <input type="email" id="prof-email" dir="ltr" class="form-input" value="${u.email || ''}" readonly disabled style="text-align: ${isAr ? 'right' : 'left'}; background-color: var(--bg-surface-elevated); opacity: 0.85; cursor: not-allowed; border-color: var(--border-color); color: var(--text-muted);">
            </div>

            <!-- Phone Number (Empty by default until entered by user) -->
            <div class="form-group">
              <label class="form-label" data-i18n="phone">${I18N.t("phone")}</label>
              <input type="tel" id="prof-phone" class="form-input" value="${u.phone || ''}" placeholder="${I18N.t('phone_placeholder')}">
            </div>

            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 12px;">
              <div class="form-group">
                <label class="form-label" data-i18n="language_pref">${I18N.t('language_pref')}</label>
                <select id="prof-lang" class="form-select" onchange="I18N.setLanguage(this.value)">
                  <option value="en" ${I18N.currentLang === 'en' ? 'selected' : ''}>English (LTR)</option>
                  <option value="ar" ${I18N.currentLang === 'ar' ? 'selected' : ''}>العربية (RTL)</option>
                </select>
              </div>
              <div class="form-group">
                <label class="form-label" data-i18n="theme_pref">${I18N.t('theme_pref')}</label>
                <select id="prof-theme" class="form-select" onchange="App.setTheme(this.value)">
                  <option value="dark" ${document.body.classList.contains('dark-mode') ? 'selected' : ''}>${I18N.t('dark_theme')}</option>
                  <option value="light" ${document.body.classList.contains('light-mode') ? 'selected' : ''}>${I18N.t('light_theme')}</option>
                </select>
              </div>
            </div>

            <button type="submit" class="btn btn-primary" style="width: 100%; margin-top: 10px;" data-i18n="save">${I18N.t('save')}</button>
          </form>
        </div>

        <!-- Security & Password -->
        <div class="card">
          <div class="card-header">
            <div class="card-title">${Icons.shield} ${I18N.t('security')}</div>
          </div>

          <form id="password-form">
            <div class="form-group">
              <label class="form-label" data-i18n="current_password">${I18N.t('current_password')}</label>
              <input type="password" id="pwd-curr" class="form-input" required placeholder="••••••••">
            </div>
            <div class="form-group">
              <label class="form-label" data-i18n="new_password">${I18N.t('new_password')}</label>
              <input type="password" id="pwd-new" class="form-input" required placeholder="••••••••">
            </div>

            <button type="submit" class="btn btn-secondary" style="width: 100%; margin-top: 10px;" data-i18n="update_password">${I18N.t('update_password')}</button>
          </form>
        </div>
      </div>
    `;

    document.getElementById('profile-edit-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      const res = await API.auth.updateProfile({
        name: document.getElementById('prof-name').value,
        phone: document.getElementById('prof-phone').value,
        preferred_language: I18N.currentLang,
        preferred_theme: document.body.classList.contains('dark-mode') ? 'dark' : 'light'
      });
      if (res.success) {
        this.showToast(I18N.t('profile_updated'), 'optimal');
        if (res.user) {
          this.currentUser = { ...this.currentUser, ...res.user };
        } else {
          this.currentUser.name = document.getElementById('prof-name').value;
          this.currentUser.phone = document.getElementById('prof-phone').value;
        }
        localStorage.setItem('plantiq_user', JSON.stringify(this.currentUser));
        this.updateHeaderUser();
      } else {
        this.showToast(res.error || 'Failed to update profile', 'critical');
      }
    });

    document.getElementById('password-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      const res = await API.auth.changePassword(
        document.getElementById('pwd-curr').value,
        document.getElementById('pwd-new').value
      );
      if (res.success) {
        this.showToast('Password changed successfully.', 'optimal');
        document.getElementById('pwd-curr').value = '';
        document.getElementById('pwd-new').value = '';
      } else {
        this.showToast(res.error || 'Password update failed', 'critical');
      }
    });
  },

  // -------------------------------------------------------------
  // DEVICE PAIRING SCREEN (Manual Serial + QR/Barcode Scan)
  // -------------------------------------------------------------
  renderPairDevice(container) {
    const isAr = I18N.currentLang === 'ar';
    container.innerHTML = `
      <div class="pair-device-shell">
        <div style="text-align: center;">
          <div class="brand-icon-wrapper" style="width: 54px; height: 54px; margin: 0 auto 12px;">${Icons.devices}</div>
          <h2 style="font-size: 1.4rem; font-weight: 800; margin-bottom: 4px;">${isAr ? 'ربط جهاز PlantIQ' : 'Pair PlantIQ Device'}</h2>
          <p style="color: var(--text-muted); font-size: 0.88rem;">${isAr ? 'أدخل الرقم التسلسلي وكلمة مرور الجهاز للوصول لبياناته.' : 'Enter the device serial and password to access its data.'}</p>
        </div>

        <div class="pair-tabs">
          <button type="button" class="pair-tab-btn active" id="pair-tab-manual" onclick="App.switchPairTab('manual')">${Icons.edit || ''} ${isAr ? 'إدخال يدوي' : 'Manual'}</button>
          <button type="button" class="pair-tab-btn" id="pair-tab-scan" onclick="App.switchPairTab('scan')">${Icons.camera} ${isAr ? 'مسح الباركود' : 'Scan QR'}</button>
        </div>

        <div id="pair-scan-pane" style="display: none; margin-bottom: 14px;">
          <div class="qr-scanner-box" id="qr-scanner-box">
            <video id="qr-video" playsinline muted></video>
            <div class="qr-scan-frame"></div>
            <div class="qr-scan-laser"></div>
          </div>
          <div style="display: flex; gap: 8px; margin-top: 10px; flex-wrap: wrap;">
            <button type="button" class="btn btn-primary" style="flex: 1;" onclick="App.startQrCamera()">${Icons.camera} ${isAr ? 'تشغيل الكاميرا' : 'Start Camera'}</button>
            <button type="button" class="btn btn-secondary" style="flex: 1;" onclick="document.getElementById('qr-file-input').click()">${isAr ? 'رفع صورة الباركود' : 'Upload QR Image'}</button>
            <input type="file" id="qr-file-input" accept="image/*" capture="environment" style="display: none;" onchange="App.scanQrFromFile(this)">
          </div>
          <div id="qr-scan-status" style="font-size: 0.8rem; color: var(--text-muted); margin-top: 8px; text-align: center;"></div>
        </div>

        <form id="pair-device-form">
          <div class="form-group">
            <label class="form-label">${isAr ? 'الرقم التسلسلي للجهاز' : 'Device Serial Number'}</label>
            <input type="text" id="pair-serial" class="form-input" dir="ltr" placeholder="PIQ-2026-001" required autocomplete="off" style="text-transform: uppercase; text-align: ${isAr ? 'right' : 'left'};">
          </div>
          <div class="form-group">
            <label class="form-label">${isAr ? 'كلمة مرور الجهاز' : 'Device Password'}</label>
            <input type="password" id="pair-password" class="form-input" dir="ltr" placeholder="••••••••" required autocomplete="off">
          </div>
          <button type="submit" class="btn btn-primary" id="pair-submit-btn" style="width: 100%;">${isAr ? 'ربط الجهاز' : 'Pair Device'}</button>
        </form>
      </div>
    `;

    document.getElementById('pair-device-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      const serial = document.getElementById('pair-serial').value.trim().toUpperCase();
      const pwd = document.getElementById('pair-password').value.trim();
      const btn = document.getElementById('pair-submit-btn');
      btn.disabled = true;
      btn.textContent = I18N.t('btn_loading');
      const res = await API.devices.pair(serial, pwd);
      btn.disabled = false;
      btn.textContent = isAr ? 'ربط الجهاز' : 'Pair Device';
      if (res.success) {
        this.stopQrCamera();
        this.currentUser = { ...this.currentUser, has_paired_device: true, paired_devices: res.paired_devices || [res.device_id] };
        API.setCurrentUser(this.currentUser);
        this.fetchNotifications();
        this.showToast(isAr ? 'تم ربط الجهاز بنجاح' : 'Device paired successfully', 'optimal');
        this.navigate(this.getDefaultScreenForUser(this.currentUser));
      } else {
        this.showToast(isAr ? (res.error_ar || res.error || 'فشل الربط') : (res.error || 'Pairing failed'), 'critical');
      }
    });
  },

  switchPairTab(tab) {
    const scan = tab === 'scan';
    const mBtn = document.getElementById('pair-tab-manual');
    const sBtn = document.getElementById('pair-tab-scan');
    const pane = document.getElementById('pair-scan-pane');
    if (!mBtn || !sBtn || !pane) return;
    mBtn.classList.toggle('active', !scan);
    sBtn.classList.toggle('active', scan);
    pane.style.display = scan ? 'block' : 'none';
    if (scan) this.startQrCamera(); else this.stopQrCamera();
  },

  applyScannedCode(raw) {
    const isAr = I18N.currentLang === 'ar';
    let val = String(raw || '').trim();
    if (val.toUpperCase().startsWith('PLANTIQ:')) val = val.split(':')[1] || '';
    try { if (val.startsWith('{')) { const o = JSON.parse(val); val = o.device_id || o.serial || ''; } } catch (e) {}
    const input = document.getElementById('pair-serial');
    if (input && val) {
      input.value = val.toUpperCase();
      const st = document.getElementById('qr-scan-status');
      if (st) st.textContent = isAr ? `تمت قراءة: ${val}` : `Scanned: ${val}`;
      this.stopQrCamera();
      this.switchPairTab('manual');
      document.getElementById('pair-password').focus();
      this.showToast(isAr ? 'تمت قراءة الباركود، أدخل كلمة المرور' : 'QR read. Enter the password.', 'optimal');
    }
  },

  decodeQrFromCanvas(canvas) {
    const ctx = canvas.getContext('2d');
    const img = ctx.getImageData(0, 0, canvas.width, canvas.height);
    if (typeof window.jsQR === 'function') {
      const code = window.jsQR(img.data, img.width, img.height);
      return code ? code.data : null;
    }
    return null;
  },

  async startQrCamera() {
    const isAr = I18N.currentLang === 'ar';
    const st = document.getElementById('qr-scan-status');
    const video = document.getElementById('qr-video');
    if (!video) return;
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      if (st) st.textContent = isAr ? 'الكاميرا غير مدعومة، استخدم رفع صورة.' : 'Camera not supported. Upload an image.';
      return;
    }
    this.stopQrCamera();
    try {
      this._qrStream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment' } });
      video.srcObject = this._qrStream;
      await video.play();
      if (st) st.textContent = isAr ? 'وجّه الكاميرا نحو باركود الجهاز...' : 'Point camera at the device QR...';
      const detector = ('BarcodeDetector' in window) ? new window.BarcodeDetector({ formats: ['qr_code', 'code_128'] }) : null;
      const canvas = document.createElement('canvas');
      const tick = async () => {
        if (!this._qrStream) return;
        if (video.readyState === video.HAVE_ENOUGH_DATA) {
          let found = null;
          try {
            if (detector) {
              const codes = await detector.detect(video);
              if (codes && codes.length) found = codes[0].rawValue;
            } else {
              canvas.width = video.videoWidth; canvas.height = video.videoHeight;
              canvas.getContext('2d').drawImage(video, 0, 0, canvas.width, canvas.height);
              found = this.decodeQrFromCanvas(canvas);
            }
          } catch (e) {}
          if (found) { this.applyScannedCode(found); return; }
        }
        this._qrRaf = requestAnimationFrame(tick);
      };
      this._qrRaf = requestAnimationFrame(tick);
    } catch (err) {
      if (st) st.textContent = isAr ? 'تعذر فتح الكاميرا، استخدم رفع صورة.' : 'Camera unavailable. Upload an image.';
    }
  },

  stopQrCamera() {
    if (this._qrRaf) cancelAnimationFrame(this._qrRaf);
    this._qrRaf = null;
    if (this._qrStream) {
      this._qrStream.getTracks().forEach(t => t.stop());
      this._qrStream = null;
    }
  },

  scanQrFromFile(input) {
    const isAr = I18N.currentLang === 'ar';
    if (!input.files || !input.files[0]) return;
    const img = new Image();
    img.onload = async () => {
      let found = null;
      try {
        if ('BarcodeDetector' in window) {
          const codes = await new window.BarcodeDetector({ formats: ['qr_code', 'code_128'] }).detect(img);
          if (codes && codes.length) found = codes[0].rawValue;
        }
      } catch (e) {}
      if (!found) {
        const c = document.createElement('canvas');
        c.width = img.naturalWidth; c.height = img.naturalHeight;
        c.getContext('2d').drawImage(img, 0, 0);
        found = this.decodeQrFromCanvas(c);
      }
      if (found) this.applyScannedCode(found);
      else this.showToast(isAr ? 'لم يتم العثور على باركود في الصورة' : 'No QR code found in image', 'warning');
      URL.revokeObjectURL(img.src);
      input.value = '';
    };
    img.src = URL.createObjectURL(input.files[0]);
  },

  openDeviceQrModal(deviceId) {
    const isAr = I18N.currentLang === 'ar';
    const payload = `PLANTIQ:${deviceId}`;
    let qrHtml = `<div class="ltr-token" style="font-family: monospace; font-size: 1.1rem; padding: 20px;">${payload}</div>`;
    try {
      if (typeof window.qrcode === 'function') {
        const qr = window.qrcode(0, 'M');
        qr.addData(payload);
        qr.make();
        qrHtml = qr.createSvgTag({ cellSize: 6, margin: 2 });
      }
    } catch (e) {}
    const box = document.getElementById('generic-modal-box');
    box.innerHTML = `
      <div class="modal-header">
        <h3 class="modal-title">${isAr ? 'باركود الجهاز' : 'Device QR Label'}</h3>
        <button class="modal-close-btn" onclick="document.getElementById('generic-modal').classList.remove('active')">&times;</button>
      </div>
      <div id="qr-print-area" style="text-align: center; padding: 12px 0;">
        <div style="display: block; margin: 0 auto; width: fit-content; background: #FFF; padding: 12px; border-radius: 12px; border: 1px solid var(--border-color);">${qrHtml}</div>
        <div style="margin-top: 12px; font-weight: 800; font-size: 1.05rem; letter-spacing: 0.04em; direction: ltr; text-align: center; display: block;">${deviceId}</div>
        <div style="font-size: 0.82rem; color: var(--text-muted); margin-top: 4px; text-align: center;">${isAr ? 'امسح الباركود من شاشة ربط الجهاز' : 'Scan from the Pair Device screen'}</div>
      </div>
      <div class="modal-actions">
        <button class="btn btn-secondary" onclick="document.getElementById('generic-modal').classList.remove('active')">${isAr ? 'إغلاق' : 'Close'}</button>
        <button class="btn btn-primary" onclick="App.printQrLabel()">${isAr ? 'طباعة' : 'Print'}</button>
      </div>
    `;
    document.getElementById('generic-modal').classList.add('active');
  },

  printQrLabel() {
    const area = document.getElementById('qr-print-area');
    if (!area) return;
    const w = window.open('', '_blank', 'width=420,height=520');
    if (!w) return;
    w.document.write(`<html><head><title>PlantIQ QR</title></head><body style="font-family: sans-serif; text-align: center; padding: 30px;">${area.innerHTML}</body></html>`);
    w.document.close();
    w.focus();
    w.print();
  },

  openChangeDevicePasswordModal(deviceId) {
    const isAr = I18N.currentLang === 'ar';
    const box = document.getElementById('generic-modal-box');
    box.innerHTML = `
      <div class="modal-header">
        <h3 class="modal-title">${isAr ? 'تغيير كلمة مرور الجهاز' : 'Change Device Password'}</h3>
        <button class="modal-close-btn" onclick="document.getElementById('generic-modal').classList.remove('active')">&times;</button>
      </div>
      <form id="dev-pwd-form" style="margin-top: 10px;">
        <div class="form-group">
          <label class="form-label">${isAr ? 'كلمة المرور الحالية' : 'Current Password'}</label>
          <input type="password" id="dev-pwd-current" class="form-input" dir="ltr" required>
        </div>
        <div class="form-group">
          <label class="form-label">${isAr ? 'كلمة المرور الجديدة' : 'New Password'}</label>
          <input type="password" id="dev-pwd-new" class="form-input" dir="ltr" minlength="4" required>
        </div>
        <div class="modal-actions">
          <button type="button" class="btn btn-secondary" onclick="document.getElementById('generic-modal').classList.remove('active')">${isAr ? 'إلغاء' : 'Cancel'}</button>
          <button type="submit" class="btn btn-primary">${isAr ? 'حفظ' : 'Save'}</button>
        </div>
      </form>
    `;
    document.getElementById('generic-modal').classList.add('active');
    document.getElementById('dev-pwd-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      const res = await API.devices.changePairingPassword(
        deviceId,
        document.getElementById('dev-pwd-current').value.trim(),
        document.getElementById('dev-pwd-new').value.trim()
      );
      if (res.success) {
        document.getElementById('generic-modal').classList.remove('active');
        this.showToast(isAr ? 'تم تحديث كلمة مرور الجهاز' : 'Device password updated', 'optimal');
      } else {
        this.showToast(isAr ? (res.error_ar || res.error) : res.error, 'critical');
      }
    });
  },

  // -------------------------------------------------------------
  // IOT DEVICE API GUIDE SCREEN
  // -------------------------------------------------------------
  async renderIoTGuide(container) {
    container.innerHTML = this.getLoadingHTML();
    const isAr = I18N.currentLang === 'ar';
    const cred = await API.iot.getCredentials();
    const base = (cred && cred.online_base_url) || window.location.origin;
    const key = (cred && cred.iot_api_key) || '';
    const devId = (cred && cred.devices && cred.devices[0] && cred.devices[0].device_id) || 'PIQ-2026-001';
    this._iotKey = key;

    const ex = (o) => this.escapeHtml(JSON.stringify(o, null, 2));
    const endpoints = [
      { m: 'POST', p: '/api/iot/soil', t: isAr ? 'قراءات مقياس التربة' : 'Soil probe readings', b: { device_id: devId, moisture: 47.5, temperature: 26.8, ph: 6.6, ec: 1.65, nitrogen: 78, phosphorus: 61, potassium: 86, battery_level: 96 } },
      { m: 'POST', p: '/api/iot/pest', t: isAr ? 'رصد طائر وتفعيل الردع الصوتي' : 'Bird detection & deterrent', b: { device_id: devId, pest_type: 'Bird (Sparrow Flock)', confidence: 92.4, threat_level: 'HIGH', sound_pattern: 'Pattern B (22.5 kHz)', duration_seconds: 15 } },
      { m: 'POST', p: '/api/iot/plant-health', t: isAr ? 'صورة/تشخيص كاميرا النبات' : 'Plant camera diagnosis', b: { device_id: devId, plant_type: 'Tomato', image_base64: '<BASE64_JPEG>' } },
      { m: 'POST', p: '/api/iot/heartbeat', t: isAr ? 'حالة الاتصال والبطارية' : 'Heartbeat & battery', b: { device_id: devId, status: 'ONLINE', battery_level: 96, signal_rssi: -56 } },
      { m: 'GET', p: `/api/iot/status?device_id=${devId}`, t: isAr ? 'آخر بيانات محفوظة' : 'Latest saved data', b: null }
    ];

    container.innerHTML = `
      <div style="margin-bottom: 18px;">
        <h2 style="font-size: 1.6rem; font-weight: 800;">${I18N.t('nav_iot_guide')}</h2>
        <p style="color: var(--text-muted); font-size: 0.88rem;">${isAr ? 'روابط إرسال بيانات الجهاز إلى قاعدة البيانات.' : 'Endpoints for sending device data to the database.'}</p>
      </div>

      <div class="card" style="margin-bottom: 18px;">
        <div class="card-title" style="margin-bottom: 12px;">${isAr ? 'بيانات المصادقة' : 'Authentication'}</div>
        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; font-size: 0.85rem;">
          <div><div style="color: var(--text-dim); font-size: 0.75rem;">Base URL</div><code class="ltr-token" style="word-break: break-all;">${base}</code></div>
          <div><div style="color: var(--text-dim); font-size: 0.75rem;">Header</div><code class="ltr-token">X-Device-Key</code></div>
          <div><div style="color: var(--text-dim); font-size: 0.75rem;">${isAr ? 'الرقم التسلسلي' : 'Device ID'}</div><code class="ltr-token">${devId}</code></div>
        </div>
        <div style="margin-top: 14px;">
          <div style="color: var(--text-dim); font-size: 0.75rem; margin-bottom: 4px;">${isAr ? 'مفتاح الجهاز' : 'Device Key'}</div>
          <div style="display: flex; gap: 8px; flex-wrap: wrap; align-items: center;">
            <input type="password" id="iot-key-field" class="form-input" dir="ltr" readonly value="${key}" style="flex: 1; min-width: 200px; font-family: monospace;">
            <button class="btn btn-sm btn-secondary" onclick="const f=document.getElementById('iot-key-field'); f.type = f.type==='password' ? 'text' : 'password';">${isAr ? 'إظهار' : 'Show'}</button>
            <button class="btn btn-sm btn-primary" onclick="App.copyText(App._iotKey)">${isAr ? 'نسخ' : 'Copy'}</button>
          </div>
        </div>
      </div>

      <div style="display: grid; gap: 14px;">
        ${endpoints.map(e => `
          <div class="card">
            <div style="display: flex; align-items: center; gap: 8px; flex-wrap: wrap;">
              <span class="badge ${e.m === 'GET' ? 'badge-info' : 'badge-optimal'}">${e.m}</span>
              <code class="ltr-token" style="font-weight: 700; word-break: break-all;">${e.p}</code>
              <span style="color: var(--text-muted); font-size: 0.82rem;">— ${e.t}</span>
            </div>
            ${e.b ? `<pre class="iot-code-pre">${ex(e.b)}</pre>` : ''}
          </div>
        `).join('')}

        <div class="card">
          <div class="card-title" style="margin-bottom: 6px;">cURL</div>
          <pre class="iot-code-pre">curl -X POST "${base}/api/iot/soil" \\
  -H "Content-Type: application/json" \\
  -H "X-Device-Key: &lt;DEVICE_KEY&gt;" \\
  -d '{"device_id":"${devId}","moisture":47.5,"ph":6.6,"ec":1.65,"nitrogen":78,"phosphorus":61,"potassium":86}'</pre>
          <div style="display: flex; gap: 8px; margin-top: 12px; flex-wrap: wrap;">
            <button class="btn btn-primary" id="iot-test-btn" onclick="App.runIoTTestSend('${devId}')">${Icons.zap || Icons.activity} ${isAr ? 'إرسال قراءة تجريبية الآن' : 'Send Test Reading'}</button>
          </div>
          <pre class="iot-code-pre" id="iot-test-result" style="display: none;"></pre>
        </div>
      </div>
    `;
  },

  copyText(text) {
    const isAr = I18N.currentLang === 'ar';
    if (!text) return;
    (navigator.clipboard ? navigator.clipboard.writeText(text) : Promise.reject()).then(
      () => this.showToast(isAr ? 'تم النسخ' : 'Copied', 'optimal'),
      () => this.showToast(isAr ? 'تعذر النسخ' : 'Copy failed', 'warning')
    );
  },

  async runIoTTestSend(devId) {
    const btn = document.getElementById('iot-test-btn');
    const out = document.getElementById('iot-test-result');
    if (btn) btn.disabled = true;
    const r = (a, b) => +(a + Math.random() * (b - a)).toFixed(1);
    const res = await API.iot.sendSoilTest({
      device_id: devId, moisture: r(42, 55), temperature: r(24, 30), humidity: r(50, 65),
      ph: r(6.3, 6.9), ec: r(1.4, 1.9), nitrogen: r(70, 85), phosphorus: r(56, 66), potassium: r(80, 92), battery_level: 96
    });
    if (btn) btn.disabled = false;
    if (out) {
      out.style.display = 'block';
      out.textContent = JSON.stringify(res, null, 2);
    }
  },

  // -------------------------------------------------------------
  // SCREEN 13: ADMIN DASHBOARD
  // -------------------------------------------------------------
  async renderAdminDashboard(container) {
    container.innerHTML = this.getLoadingHTML();

    const res = await API.admin.getStats();
    const st = res.stats || {};

    const isAr = I18N.isArabic();
    container.innerHTML = `
      <div style="margin-bottom: 24px;">
        <h2 style="font-size: 1.75rem; font-weight: 800;" data-i18n="admin_dash_title">${I18N.t('admin_dash_title')}</h2>
        <p style="color: var(--text-muted); font-size: 0.9rem;" data-i18n="admin_dash_sub">${I18N.t('admin_dash_sub')}</p>
      </div>

      <!-- Admin KPI Grid -->
      <div class="kpi-grid">
        <div class="kpi-card">
          <div class="kpi-card-top">
            <div class="kpi-icon-pill green">${Icons.users}</div>
            <div class="kpi-trend up">${st.active_users} ${isAr ? 'نشط' : 'Active'}</div>
          </div>
          <div>
            <div class="kpi-value">${st.total_users || 7}</div>
            <div class="kpi-label" data-i18n="stat_total_users">${I18N.t('stat_total_users')}</div>
          </div>
        </div>

        <div class="kpi-card">
          <div class="kpi-card-top">
            <div class="kpi-icon-pill blue">${Icons.devices}</div>
            <div class="kpi-trend up">${st.online_devices} ${isAr ? 'متصل' : 'Online'}</div>
          </div>
          <div>
            <div class="kpi-value">${st.total_devices || 1}</div>
            <div class="kpi-label" data-i18n="stat_total_devices">${I18N.t('stat_total_devices')}</div>
          </div>
        </div>

        <div class="kpi-card">
          <div class="kpi-card-top">
            <div class="kpi-icon-pill amber">${Icons.thermometer}</div>
            <div class="kpi-trend neutral">${st.total_sensors || 6} ${isAr ? 'معاير' : 'Calibrated'}</div>
          </div>
          <div>
            <div class="kpi-value">${st.total_sensors || 6}</div>
            <div class="kpi-label" data-i18n="stat_total_sensors">${I18N.t('stat_total_sensors')}</div>
          </div>
        </div>

        <div class="kpi-card">
          <div class="kpi-card-top">
            <div class="kpi-icon-pill red">${Icons.alerts}</div>
            <div class="kpi-trend down">${st.critical_alerts || 0} ${isAr ? 'حرج' : 'Critical'}</div>
          </div>
          <div>
            <div class="kpi-value">${st.active_alerts || 0}</div>
            <div class="kpi-label" data-i18n="stat_active_alerts">${I18N.t('stat_active_alerts')}</div>
          </div>
        </div>
      </div>

      <!-- Audit Trail Table -->
      <div class="card">
        <div class="card-header">
          <div class="card-title" data-i18n="recent_audit_trail">${I18N.t('recent_audit_trail')}</div>
          <button class="btn btn-sm btn-secondary" onclick="App.navigate('admin-logs')">${isAr ? 'عرض السجل الكامل' : 'View Full Audit Log'}</button>
        </div>

        <div class="table-responsive">
          <table class="data-table">
            <thead>
              <tr>
                <th>${isAr ? 'المستخدم' : 'Actor'}</th>
                <th>${isAr ? 'الإجراء' : 'Action'}</th>
                <th>${isAr ? 'العنصر' : 'Entity'}</th>
                <th>${isAr ? 'المعرف' : 'Target ID'}</th>
                <th>${isAr ? 'التوقيت' : 'Timestamp'}</th>
              </tr>
            </thead>
            <tbody>
              ${(st.recent_activity || []).map(a => `
                <tr>
                  <td><strong class="ltr-token">${a.username}</strong> (${I18N.translateRole(a.role)})</td>
                  <td><span class="badge badge-info"><span class="ltr-token">${a.action}</span></span></td>
                  <td><span class="ltr-token">${a.entity_type}</span></td>
                  <td><span class="ltr-token">${a.entity_id || '--'}</span></td>
                  <td style="color: var(--text-dim);"><span class="ltr-token">${a.created_at ? new Date(a.created_at).toISOString().substring(0, 16).replace('T', ' ') : ''}</span></td>
                </tr>
              `).join('')}
            </tbody>
          </table>
        </div>
      </div>
    `;
  },

  // -------------------------------------------------------------
  // SCREEN 14: ADMIN USER MANAGEMENT (CRUD)
  // -------------------------------------------------------------
  async renderAdminUsers(container) {
    container.innerHTML = this.getLoadingHTML();

    const res = await API.admin.listUsers();
    const users = res.users || [];
    this._cachedAdminUsers = users;

    const isAr = I18N.isArabic();
    const formatDateShort = (val) => {
      if (!val) return '';
      const d = new Date(val);
      return isNaN(d.getTime()) ? String(val).substring(0, 10) : d.toISOString().substring(0, 10);
    };

    container.innerHTML = `
      <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px; flex-wrap: wrap; gap: 12px;">
        <div>
          <h2 style="font-size: 1.75rem; font-weight: 800;" data-i18n="user_management">${I18N.t('user_management')}</h2>
          <p style="color: var(--text-muted); font-size: 0.9rem;">${isAr ? 'إدارة حسابات عضوات الفريق والأرقام الجامعية والأدوار والصلاحيات.' : 'Configure user roles, university IDs, account activations, and permissions.'}</p>
        </div>
        <button class="btn btn-primary" onclick="App.openAddUserModal()" data-i18n="add_user">
          ${Icons.plus} ${I18N.t('add_user')}
        </button>
      </div>

      <div class="card">
        <div class="table-responsive">
          <table class="data-table">
            <thead>
              <tr>
                <th>${I18N.t('user_name')}</th>
                <th>${I18N.t('email')}</th>
                <th>${I18N.t('role')}</th>
                <th>${I18N.t('status')}</th>
                <th>${I18N.t('created')}</th>
                <th>${I18N.t('actions')}</th>
              </tr>
            </thead>
            <tbody>
              ${users.map(u => `
                <tr>
                  <td>
                    <strong>${u.name}</strong>
                    <div style="font-size: 0.75rem; color: var(--text-dim);">
                      <span class="ltr-token">@${u.username}${u.university_id ? ` • ID: ${u.university_id}` : ''}</span>
                    </div>
                  </td>
                  <td><span class="ltr-token">${u.email}</span></td>
                  <td>
                    <span class="badge ${u.role === 'ADMIN' ? 'badge-warning' : 'badge-info'}">${I18N.translateRole(u.role)}</span>
                    ${u.job_title ? `<div style="font-size: 0.75rem; color: var(--text-muted); margin-top: 4px;">${this.localizeJobTitle(u.job_title, u.role)}</div>` : ''}
                  </td>
                  <td><span class="badge ${u.status === 'ACTIVE' ? 'badge-optimal' : 'badge-critical'}">${I18N.translateStatus(u.status)}</span></td>
                  <td style="color: var(--text-dim);"><span class="ltr-token">${formatDateShort(u.created_at)}</span></td>
                  <td>
                    <div style="display: flex; gap: 8px;">
                      <button class="btn btn-sm btn-secondary" onclick="App.openEditUserModal(${u.user_id})">
                        ${Icons.edit}
                      </button>
                      <button class="btn btn-sm btn-danger" onclick="App.promptDeleteUser(${u.user_id}, '${(u.name || '').replace(/'/g, '')}')">
                        ${Icons.trash}
                      </button>
                    </div>
                  </td>
                </tr>
              `).join('')}
            </tbody>
          </table>
        </div>
      </div>
    `;
  },

  openAddUserModal() {
    const isAr = I18N.currentLang === 'ar';
    const box = document.getElementById('generic-modal-box');
    box.innerHTML = `
      <div class="modal-header">
        <h3 class="modal-title">${isAr ? 'إضافة مستخدم جديد (الأدوار الأربعة)' : 'Create New System User (4 Roles)'}</h3>
        <button class="modal-close-btn" onclick="document.getElementById('generic-modal').classList.remove('active')">&times;</button>
      </div>
      <form id="add-user-form" style="margin-top: 14px;">
        <div class="form-group">
          <label class="form-label">${isAr ? 'الاسم الكامل' : 'Full Name'}</label>
          <input type="text" id="new-user-name" class="form-input" required placeholder="Huda Mohammed zoli">
        </div>
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 12px;">
          <div class="form-group">
            <label class="form-label">${isAr ? 'اسم المستخدم' : 'Username'}</label>
            <input type="text" id="new-user-username" class="form-input" required placeholder="202208658">
          </div>
          <div class="form-group">
            <label class="form-label">${isAr ? 'الرقم الجامعي' : 'University ID'}</label>
            <input type="text" id="new-user-univ-id" class="form-input" placeholder="202208658">
          </div>
        </div>
        <div class="form-group">
          <label class="form-label">${isAr ? 'البريد الإلكتروني' : 'Email'}</label>
          <input type="email" id="new-user-email" class="form-input" required placeholder="user@plantiq.com">
        </div>
        <div class="form-group">
          <label class="form-label">${isAr ? 'نوع المستخدم والصلاحية (من الأدوار الأربعة)' : 'User Type & Role (4 Personas)'}</label>
          <select id="new-user-persona" class="form-select">
            <option value="field_farmer">3. ${isAr ? 'مزارع الحقل (USER)' : 'Field Farmer (USER)'}</option>
            <option value="plant_protection">4. ${isAr ? 'استشاري وقاية النبات (USER)' : 'Plant Protection Consultant (USER)'}</option>
            <option value="iot_engineer">2. ${isAr ? 'مهندس إنترنت الأشياء والهاردوير (ADMIN)' : 'IoT & Hardware Engineer (ADMIN)'}</option>
            <option value="system_director">1. ${isAr ? 'مدير المنظومة (ADMIN)' : 'System Director (ADMIN)'}</option>
          </select>
        </div>
        <div class="form-group">
          <label class="form-label">${isAr ? 'كلمة المرور' : 'Password'}</label>
          <input type="password" id="new-user-pwd" class="form-input" required placeholder="••••••••">
        </div>
        <div class="modal-actions">
          <button type="button" class="btn btn-secondary" onclick="document.getElementById('generic-modal').classList.remove('active')">${I18N.t('cancel_btn')}</button>
          <button type="submit" class="btn btn-primary">${I18N.t('add_user')}</button>
        </div>
      </form>
    `;

    document.getElementById('generic-modal').classList.add('active');

    document.getElementById('add-user-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      const persona = document.getElementById('new-user-persona').value;
      const meta = this.USER_ROLES[persona] || this.USER_ROLES.field_farmer;
      const res = await API.admin.createUser({
        name: document.getElementById('new-user-name').value.trim(),
        username: document.getElementById('new-user-username').value.trim(),
        university_id: document.getElementById('new-user-univ-id').value.trim(),
        email: document.getElementById('new-user-email').value.trim(),
        persona,
        role: meta.role,
        job_title: meta.ar,
        password: document.getElementById('new-user-pwd').value
      });

      if (res.success) {
        document.getElementById('generic-modal').classList.remove('active');
        this.showToast(isAr ? 'تم إنشاء حساب المستخدم بنجاح.' : 'User created successfully.', 'optimal');
        this.renderScreen('admin-users');
      } else {
        this.showToast(res.error || 'Failed to create user', 'critical');
      }
    });
  },

  openEditUserModal(id) {
    const isAr = I18N.currentLang === 'ar';
    const u = (this._cachedAdminUsers || []).find(x => x.user_id === id) || {};
    const name = u.name || '';
    const email = u.email || '';
    const status = u.status || 'ACTIVE';
    const univId = u.university_id || '';
    const currentPersona = this.getUserPersona(u);
    const box = document.getElementById('generic-modal-box');
    box.innerHTML = `
      <div class="modal-header">
        <h3 class="modal-title">${isAr ? `تعديل المستخدم #${id}` : `Edit User #${id}`}</h3>
        <button class="modal-close-btn" onclick="document.getElementById('generic-modal').classList.remove('active')">&times;</button>
      </div>
      <form id="edit-user-form" style="margin-top: 14px;">
        <div class="form-group">
          <label class="form-label">${isAr ? 'الاسم الكامل' : 'Full Name'}</label>
          <input type="text" id="edit-user-name" class="form-input" required value="${name}">
        </div>
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 12px;">
          <div class="form-group">
            <label class="form-label">${isAr ? 'البريد الإلكتروني' : 'Email'}</label>
            <input type="email" id="edit-user-email" class="form-input" required value="${email}">
          </div>
          <div class="form-group">
            <label class="form-label">${isAr ? 'الرقم الجامعي' : 'University ID'}</label>
            <input type="text" id="edit-user-univ-id" class="form-input" value="${univId}">
          </div>
        </div>
        <div class="form-group">
          <label class="form-label">${isAr ? 'نوع المستخدم والصلاحية (من الأدوار الأربعة)' : 'User Type & Role (4 Personas)'}</label>
          <select id="edit-user-persona" class="form-select">
            <option value="system_director" ${currentPersona === 'system_director' ? 'selected' : ''}>1. ${isAr ? 'مدير المنظومة (ADMIN)' : 'System Director (ADMIN)'}</option>
            <option value="iot_engineer" ${currentPersona === 'iot_engineer' ? 'selected' : ''}>2. ${isAr ? 'مهندس إنترنت الأشياء والهاردوير (ADMIN)' : 'IoT & Hardware Engineer (ADMIN)'}</option>
            <option value="field_farmer" ${currentPersona === 'field_farmer' ? 'selected' : ''}>3. ${isAr ? 'مزارع الحقل (USER)' : 'Field Farmer (USER)'}</option>
            <option value="plant_protection" ${currentPersona === 'plant_protection' ? 'selected' : ''}>4. ${isAr ? 'استشاري وقاية النبات (USER)' : 'Plant Protection Consultant (USER)'}</option>
          </select>
        </div>
        <div class="form-group">
          <label class="form-label">${isAr ? 'حالة الحساب' : 'Account Status'}</label>
          <select id="edit-user-status" class="form-select">
            <option value="ACTIVE" ${status === 'ACTIVE' ? 'selected' : ''}>ACTIVE</option>
            <option value="SUSPENDED" ${status === 'SUSPENDED' ? 'selected' : ''}>SUSPENDED</option>
          </select>
        </div>
        <div class="modal-actions">
          <button type="button" class="btn btn-secondary" onclick="document.getElementById('generic-modal').classList.remove('active')">${I18N.t('cancel_btn')}</button>
          <button type="submit" class="btn btn-primary">${I18N.t('save_changes_btn')}</button>
        </div>
      </form>
    `;

    document.getElementById('generic-modal').classList.add('active');

    document.getElementById('edit-user-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      const persona = document.getElementById('edit-user-persona').value;
      const meta = this.USER_ROLES[persona] || this.USER_ROLES.field_farmer;
      const res = await API.admin.updateUser(id, {
        name: document.getElementById('edit-user-name').value.trim(),
        email: document.getElementById('edit-user-email').value.trim(),
        university_id: document.getElementById('edit-user-univ-id').value.trim(),
        persona,
        role: meta.role,
        job_title: meta.ar,
        status: document.getElementById('edit-user-status').value
      });

      if (res.success) {
        document.getElementById('generic-modal').classList.remove('active');
        this.showToast(isAr ? 'تم تحديث بيانات المستخدم وصلاحيته.' : 'User updated.', 'optimal');
        this.renderScreen('admin-users');
      } else {
        this.showToast(res.error || 'Failed to update user', 'critical');
      }
    });
  },

  promptDeleteUser(id, name) {
    this.confirmAction(
      `Delete User ${name}?`,
      `This action cannot be undone. User #${id} will be permanently removed.`,
      async () => {
        const res = await API.admin.deleteUser(id);
        if (res.success) {
          this.showToast('User deleted.', 'optimal');
          this.renderScreen('admin-users');
        } else {
          this.showToast(res.error || 'Delete failed', 'critical');
        }
      }
    );
  },

  // -------------------------------------------------------------
  // SCREEN 15: ADMIN DEVICES (CRUD)
  // -------------------------------------------------------------
  async renderAdminDevices(container) {
    container.innerHTML = this.getLoadingHTML();

    const res = await API.admin.listDevices();
    const devices = res.devices || [];

    const isSoilAr = I18N.currentLang === 'ar';
    container.innerHTML = `
        <div class="api-sync-banner">
        <div style="display: inline-flex; align-items: center; gap: 8px;">
          <span class="badge-dot" style="display: inline-block; background: #10B981;"></span>
          <strong>${isSoilAr ? 'مصدر القراءات:' : 'Telemetry Source:'}</strong>
          <span class="ltr-token" style="font-weight: 700; color: var(--primary);">PIQ-2026-001</span>
          <span style="color: var(--text-muted);">${isSoilAr ? '• مستلمة عبر IoT API' : '• Live via IoT API'}</span>
        </div>
        ${this.getUserPersona() === 'iot_engineer' ? `
        <button class="btn btn-sm btn-secondary" onclick="App.navigate('iot-guide')" style="padding: 4px 10px; font-size: 0.76rem;">
          ${Icons.zap || Icons.activity} ${isSoilAr ? 'روابط API للجهاز' : 'Device API'}
        </button>` : ''}
      </div>

      <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px; flex-wrap: wrap; gap: 12px;">
        <div>
          <h2 style="font-size: 1.75rem; font-weight: 800;" data-i18n="device_registry">${I18N.t('device_registry')}</h2>
          <p style="color: var(--text-muted); font-size: 0.9rem;">${isSoilAr ? 'إدارة الجهاز الميداني الموحد وحالة الاتصال والبرنامج الثابت.' : 'Manage field hardware node, firmware, and pairing security.'}</p>
        </div>
        <button class="btn btn-primary" onclick="App.openAddDeviceModal()" data-i18n="add_device_btn">
          ${Icons.plus} ${I18N.t('add_device_btn')}
        </button>
      </div>

      <div class="card">
        <div class="table-responsive">
          <table class="data-table">
            <thead>
              <tr>
                <th>${I18N.t('node_id')}</th>
                <th>${I18N.t('name_mcu')}</th>
                <th>${I18N.t('zone')}</th>
                <th>${I18N.t('status')}</th>
                <th>${I18N.t('battery')}</th>
                <th>${I18N.t('data_mode')}</th>
                <th>${I18N.t('actions')}</th>
              </tr>
            </thead>
            <tbody>
              ${devices.map(d => `
                <tr>
                  <td><strong>${d.device_id}</strong></td>
                  <td>
                    <div>${d.device_name}</div>
                    <div style="font-size: 0.75rem; color: var(--text-dim);">${d.microcontroller_type} (${d.firmware_version})</div>
                  </td>
                  <td>${I18N.translateZone(d.zone_name || I18N.t('unassigned'))}</td>
                  <td><span class="badge ${d.status === 'ONLINE' ? 'badge-optimal' : (d.status === 'WARNING' ? 'badge-warning' : 'badge-critical')}">${I18N.translateStatus(d.status)}</span></td>
                  <td>${d.battery_level}%</td>
                  <td><span class="mode-badge ${d.is_simulated ? 'demo' : 'live'}">${d.is_simulated ? I18N.t('simulated_data') : I18N.t('live_hardware')}</span></td>
                  <td>
                    <div style="display: flex; gap: 6px; flex-wrap: wrap;">
                      <button class="btn btn-sm btn-secondary" onclick="App.openDeviceQrModal('${d.device_id}')" title="${isSoilAr ? 'باركود QR' : 'QR Label'}">
                        ${Icons.camera}
                      </button>
                      <button class="btn btn-sm btn-secondary" onclick="App.openChangeDevicePasswordModal('${d.device_id}')" title="${isSoilAr ? 'كلمة مرور الربط' : 'Pairing Password'}">
                        ${Icons.lock || Icons.shield}
                      </button>
                      <button class="btn btn-sm btn-secondary" onclick="App.openEditDeviceModal('${d.device_id}')" title="${isSoilAr ? 'تعديل' : 'Edit'}">
                        ${Icons.settings}
                      </button>
                      <button class="btn btn-sm btn-danger" onclick="App.promptDeleteDevice('${d.device_id}')" title="${isSoilAr ? 'حذف' : 'Delete'}">
                        ${Icons.trash}
                      </button>
                    </div>
                  </td>
                </tr>
              `).join('')}
            </tbody>
          </table>
        </div>
      </div>
    `;
  },

  // -------------------------------------------------------------
  // SCREEN 16: ADMIN SENSORS
  // -------------------------------------------------------------
  async renderAdminSensors(container) {
    container.innerHTML = this.getLoadingHTML();

    const res = await API.admin.listSensors();
    const sensors = res.sensors || [];

    const isSoilAr = I18N.currentLang === 'ar';
    container.innerHTML = `
        <div class="api-sync-banner">
        <div style="display: inline-flex; align-items: center; gap: 8px;">
          <span class="badge-dot" style="display: inline-block; background: #10B981;"></span>
          <strong>${isSoilAr ? 'مصدر القراءات:' : 'Telemetry Source:'}</strong>
          <span class="ltr-token" style="font-weight: 700; color: var(--primary);">PIQ-2026-001</span>
          <span style="color: var(--text-muted);">${isSoilAr ? '• مستلمة عبر IoT API' : '• Live via IoT API'}</span>
        </div>
        ${this.getUserPersona() === 'iot_engineer' ? `
        <button class="btn btn-sm btn-secondary" onclick="App.navigate('iot-guide')" style="padding: 4px 10px; font-size: 0.76rem;">
          ${Icons.zap || Icons.activity} ${isSoilAr ? 'روابط API للجهاز' : 'Device API'}
        </button>` : ''}
      </div>

      <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px; flex-wrap: wrap; gap: 12px;">
        <div>
          <h2 style="font-size: 1.75rem; font-weight: 800;" data-i18n="sensor_calibration">${I18N.t('sensor_calibration')}</h2>
          <p style="color: var(--text-muted); font-size: 0.9rem;">${isSoilAr ? 'معايرة الحساسات الموصولة بجهاز PIQ-2026-001 وضبط الحدود.' : 'Calibrate sensors and configure alert thresholds.'}</p>
        </div>
        <button class="btn btn-primary" onclick="App.openAddSensorModal()">
          ${Icons.plus} ${isSoilAr ? 'إضافة حساس' : 'Add Sensor'}
        </button>
      </div>

      <div class="card">
        <div class="table-responsive">
          <table class="data-table">
            <thead>
              <tr>
                <th>${isSoilAr ? 'الحساس' : 'Sensor'}</th>
                <th>${isSoilAr ? 'الجهاز' : 'Device'}</th>
                <th>${isSoilAr ? 'المنفذ' : 'Pin'}</th>
                <th>${isSoilAr ? 'الإزاحة' : 'Offset'}</th>
                <th>${isSoilAr ? 'الحد الأدنى' : 'Min'}</th>
                <th>${isSoilAr ? 'الحد الأعلى' : 'Max'}</th>
                <th>${isSoilAr ? 'الحالة' : 'Status'}</th>
                <th>${isSoilAr ? 'إجراءات' : 'Actions'}</th>
              </tr>
            </thead>
            <tbody>
              ${sensors.map(s => {
                const sLabel = I18N.translateSensor(s.sensor_name, s.sensor_type);
                const sEscaped = sLabel.replace(/'/g, "\\'");
                return `
                <tr>
                  <td><strong>${sLabel}</strong></td>
                  <td><span class="ltr-token">${s.device_id}</span></td>
                  <td><code class="ltr-token">${s.pin_assignment || 'A0'}</code></td>
                  <td>${s.calibration_offset}</td>
                  <td>${s.warning_threshold_min ?? '--'}</td>
                  <td>${s.warning_threshold_max ?? '--'}</td>
                  <td><span class="badge badge-optimal">${I18N.translateStatus(s.status)}</span></td>
                  <td>
                    <div style="display: flex; gap: 6px;">
                      <button class="btn btn-sm btn-secondary" onclick="App.calibrateSensorPrompt(${s.sensor_id}, '${sEscaped}', ${s.calibration_offset})">
                        ${isSoilAr ? 'معايرة' : 'Calibrate'}
                      </button>
                      <button class="btn btn-sm btn-danger" onclick="App.deleteSensorConfirm(${s.sensor_id}, '${sEscaped}')">
                        ${isSoilAr ? 'حذف' : 'Delete'}
                      </button>
                    </div>
                  </td>
                </tr>
              `; }).join('')}
            </tbody>
          </table>
        </div>
      </div>
    `;
  },

  openAddSensorModal() {
    this.openGenericModal(`
      <div class="modal-header">
        <h3 class="modal-title">Register New Sensor</h3>
        <button class="modal-close-btn" onclick="App.closeGenericModal()">&times;</button>
      </div>
      <form id="add-sensor-form" onsubmit="App.submitAddSensor(event)">
        <div style="display: flex; flex-direction: column; gap: 14px; margin-block: 16px;">
          <div>
            <label class="form-label">Attached Device ID</label>
            <input type="text" id="ns-device-id" class="form-control" placeholder="e.g. SN-101" required value="SN-101">
          </div>
          <div>
            <label class="form-label">Sensor Type</label>
            <select id="ns-type" class="form-select">
              <option value="SOIL_MOISTURE">Soil Moisture (FDR / Capacitive)</option>
              <option value="SOIL_NPK">Soil NPK Sensor (RS485 Modbus)</option>
              <option value="SOIL_PH">Soil pH Electrode</option>
              <option value="TEMPERATURE_DHT22">DHT22 Temp & Humidity</option>
              <option value="PIR_MOTION">PIR Motion Detector</option>
              <option value="CAMERA_HD">HD Agricultural Camera</option>
            </select>
          </div>
          <div>
            <label class="form-label">Sensor Name</label>
            <input type="text" id="ns-name" class="form-control" placeholder="e.g. Soil Moisture Probe Zone A" required>
          </div>
          <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px;">
            <div>
              <label class="form-label">Pin / Bus</label>
              <input type="text" id="ns-pin" class="form-control" placeholder="e.g. A0 or RS485" value="A0">
            </div>
            <div>
              <label class="form-label">Calibration Offset</label>
              <input type="number" step="0.1" id="ns-offset" class="form-control" value="0.0">
            </div>
          </div>
        </div>
        <div class="modal-actions">
          <button type="button" class="btn btn-secondary" onclick="App.closeGenericModal()">${I18N.t('cancel')}</button>
          <button type="submit" class="btn btn-primary">${I18N.t('save')}</button>
        </div>
      </form>
    `);
  },

  async submitAddSensor(e) {
    e.preventDefault();
    const payload = {
      device_id: document.getElementById('ns-device-id').value.trim(),
      sensor_type: document.getElementById('ns-type').value,
      sensor_name: document.getElementById('ns-name').value.trim(),
      pin_assignment: document.getElementById('ns-pin').value.trim(),
      calibration_offset: parseFloat(document.getElementById('ns-offset').value) || 0.0,
      warning_threshold_min: 20.0,
      warning_threshold_max: 80.0
    };

    const res = await API.admin.createSensor(payload);
    if (res.success) {
      this.closeGenericModal();
      this.showToast('Sensor registered in database.', 'optimal');
      this.renderScreen('admin-sensors');
    } else {
      alert(res.error || 'Failed to add sensor.');
    }
  },

  deleteSensorConfirm(id, name) {
    this.confirmAction(
      'Delete Sensor',
      `Are you sure you want to permanently delete sensor "${name}"? This removes all historic calibrations from the database.`,
      async () => {
        const res = await API.admin.deleteSensor(id);
        if (res.success) {
          this.showToast('Sensor deleted from database.', 'optimal');
          this.renderScreen('admin-sensors');
        } else {
          alert(res.error || 'Failed to delete sensor.');
        }
      }
    );
  },

  calibrateSensorPrompt(id, name, currOffset) {
    const val = prompt(`Enter calibration zero-offset for ${name}:`, currOffset);
    if (val !== null) {
      API.admin.updateSensor(id, { calibration_offset: parseFloat(val) }).then(res => {
        if (res.success) {
          this.showToast('Sensor calibrated in database.', 'optimal');
          this.renderScreen('admin-sensors');
        }
      });
    }
  },

  // -------------------------------------------------------------
  // SCREEN 17: ADMIN PLANTS & CROPS
  // -------------------------------------------------------------
  async renderAdminPlants(container) {
    container.innerHTML = this.getLoadingHTML();

    const res = await API.admin.listPlants();
    const crops = res.crops || [];
    const zones = res.zones || [];

    const isSoilAr = I18N.currentLang === 'ar';
    container.innerHTML = `
        <div class="api-sync-banner">
        <div style="display: inline-flex; align-items: center; gap: 8px;">
          <span class="badge-dot" style="display: inline-block; background: #10B981;"></span>
          <strong>${isSoilAr ? 'مصدر القراءات:' : 'Telemetry Source:'}</strong>
          <span class="ltr-token" style="font-weight: 700; color: var(--primary);">PIQ-2026-001</span>
          <span style="color: var(--text-muted);">${isSoilAr ? '• مستلمة عبر IoT API' : '• Live via IoT API'}</span>
        </div>
        ${this.getUserPersona() === 'iot_engineer' ? `
        <button class="btn btn-sm btn-secondary" onclick="App.navigate('iot-guide')" style="padding: 4px 10px; font-size: 0.76rem;">
          ${Icons.zap || Icons.activity} ${isSoilAr ? 'روابط API للجهاز' : 'Device API'}
        </button>` : ''}
      </div>

      <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px; flex-wrap: wrap; gap: 12px;">
        <div>
          <h2 style="font-size: 1.75rem; font-weight: 800;" data-i18n="crops_management">${I18N.t('crops_management')}</h2>
          <p style="color: var(--text-muted); font-size: 0.9rem;">${isSoilAr ? 'المعايير المرجعية لتوافق المحاصيل مع قراءات مسبار التربة.' : 'Configure agronomic crop baselines and suitability parameters.'}</p>
        </div>
      </div>

      <div class="card" style="margin-bottom: 24px;">
        <div class="card-header">
          <div class="card-title">${isSoilAr ? 'ملفات المحاصيل الزراعية المعتمدة' : 'Agronomic Crop Baselines'}</div>
        </div>
        <div class="table-responsive">
          <table class="data-table">
            <thead>
              <tr>
                <th>${isSoilAr ? 'المحصول' : 'Crop'}</th>
                <th>${isSoilAr ? 'الاسم العلمي' : 'Scientific Name'}</th>
                <th>${isSoilAr ? 'الرطوبة المثلى' : 'Opt. Moisture'}</th>
                <th>${isSoilAr ? 'الحرارة المثلى' : 'Opt. Temp'}</th>
                <th>${isSoilAr ? 'عناصر NPK' : 'Target NPK'}</th>
                ${this.getUserPersona() === 'system_director' ? `<th>${isSoilAr ? 'إجراءات' : 'Actions'}</th>` : ''}
              </tr>
            </thead>
            <tbody>
              ${crops.map(c => `
                <tr>
                  <td><strong>${c.crop_name}</strong></td>
                  <td style="font-style: italic;">${c.scientific_name}</td>
                  <td>${c.optimal_moisture_min}% - ${c.optimal_moisture_max}%</td>
                  <td>${c.optimal_temp_min}°C - ${c.optimal_temp_max}°C</td>
                  <td>${c.target_nitrogen} / ${c.target_phosphorus} / ${c.target_potassium}</td>
                  ${this.getUserPersona() === 'system_director' ? `
                  <td>
                    <button class="btn btn-sm btn-danger" onclick="App.deleteCropPrompt(${c.crop_id}, '${c.crop_name}')">
                      ${Icons.trash}
                    </button>
                  </td>` : ''}
                </tr>
              `).join('')}
            </tbody>
          </table>
        </div>
      </div>
    `;
  },

  deleteCropPrompt(id, name) {
    this.confirmAction(
      `Delete crop profile for ${name}?`,
      `This action cannot be undone.`,
      async () => {
        await API.admin.deleteCrop(id);
        this.showToast('Crop profile removed.', 'optimal');
        this.renderScreen('admin-plants');
      }
    );
  },

  // -------------------------------------------------------------
  // SCREEN 21: ADMIN AUDIT LOGS
  // -------------------------------------------------------------
  async renderAdminLogs(container) {
    container.innerHTML = this.getLoadingHTML();

    const res = await API.admin.getAuditLogs();
    const logs = res.logs || [];
    const isAr = I18N.isArabic();

    container.innerHTML = `
      <div style="margin-bottom: 24px;">
        <h2 style="font-size: 1.75rem; font-weight: 800;" data-i18n="audit_logs_title">${I18N.t('audit_logs_title')}</h2>
        <p style="color: var(--text-muted); font-size: 0.9rem;">${isAr ? 'سجل العمليات الإدارية وأحداث الأمان وربط الأجهزة.' : 'Traceable administrative operations and security event trail.'}</p>
      </div>

      <div class="card">
        <div class="table-responsive">
          <table class="data-table">
            <thead>
              <tr>
                <th>#</th>
                <th>${isAr ? 'المستخدم' : 'Actor'}</th>
                <th>${isAr ? 'الإجراء' : 'Action'}</th>
                <th>${isAr ? 'العنصر' : 'Entity'}</th>
                <th>${isAr ? 'المعرف' : 'Target ID'}</th>
                <th>IP</th>
                <th>${isAr ? 'التوقيت' : 'Timestamp'}</th>
              </tr>
            </thead>
            <tbody>
              ${logs.map(l => `
                <tr>
                  <td><span class="ltr-token">#${l.log_id}</span></td>
                  <td><strong class="ltr-token">${l.username}</strong> (${I18N.translateRole(l.role)})</td>
                  <td><span class="badge badge-info"><span class="ltr-token">${l.action}</span></span></td>
                  <td><span class="ltr-token">${l.entity_type}</span></td>
                  <td><span class="ltr-token">${l.entity_id || '--'}</span></td>
                  <td><code class="ltr-token">${l.ip_address || '127.0.0.1'}</code></td>
                  <td style="color: var(--text-dim);"><span class="ltr-token">${l.created_at ? new Date(l.created_at).toISOString().substring(0, 16).replace('T', ' ') : ''}</span></td>
                </tr>
              `).join('')}
            </tbody>
          </table>
        </div>
      </div>
    `;
  },

  // -------------------------------------------------------------
  // SCREEN 22: ADMIN SYSTEM SETTINGS
  // -------------------------------------------------------------
  async renderAdminSettings(container) {
    container.innerHTML = this.getLoadingHTML();

    const res = await API.admin.getSettings();
    const settings = res.settings || [];
    const sMap = {};
    settings.forEach(s => { sMap[s.setting_key] = s.setting_value; });
    const isAr = I18N.isArabic();

    container.innerHTML = `
      <div style="margin-bottom: 24px;">
        <h2 style="font-size: 1.75rem; font-weight: 800;" data-i18n="system_settings_title">${I18N.t('system_settings_title')}</h2>
        <p style="color: var(--text-muted); font-size: 0.9rem;">${isAr ? 'ضبط معاملات استلام قراءات الحساسات وحدود التنبيه.' : 'Platform runtime parameters and alert thresholds.'}</p>
      </div>

      <div class="card" style="max-width: 680px;">
        <form id="admin-settings-form">
          <div style="display: flex; justify-content: space-between; align-items: center; padding-bottom: 16px; border-bottom: 1px solid var(--border-color); margin-bottom: 18px;">
            <div>
              <strong style="font-size: 1rem;" data-i18n="master_demo_mode">${I18N.t('master_demo_mode')}</strong>
              <div style="font-size: 0.82rem; color: var(--text-dim);" data-i18n="demo_mode_desc">${I18N.t('demo_mode_desc')}</div>
            </div>
            <input type="checkbox" id="adm-demo-mode" ${sMap['demo_mode_enabled'] === '1' ? 'checked' : ''} style="width: 22px; height: 22px; accent-color: var(--primary);">
          </div>

          <div class="form-group">
            <label class="form-label">${isAr ? 'معدل تحديث الحساسات (بالثواني)' : 'Sensor Polling Frequency (Seconds)'}</label>
            <input type="number" id="adm-poll-interval" class="form-input" value="${sMap['sensor_poll_interval_seconds'] || 30}">
          </div>

          <div class="form-group">
            <label class="form-label">${isAr ? 'حد تنبيه جفاف التربة (%)' : 'Soil Dryness Alert Threshold (%)'}</label>
            <input type="number" step="0.1" id="adm-moisture-thresh" class="form-input" value="${sMap['moisture_alert_threshold'] || 30.0}">
          </div>

          <div class="form-group">
            <label class="form-label">${isAr ? 'حد تنبيه ارتفاع الحرارة (°C)' : 'High Temperature Alert Threshold (°C)'}</label>
            <input type="number" step="0.1" id="adm-temp-thresh" class="form-input" value="${sMap['temperature_alert_threshold'] || 32.0}">
          </div>

          <button type="submit" class="btn btn-primary" style="width: 100%; margin-top: 14px;" data-i18n="save_settings">
            ${I18N.t('save_settings')}
          </button>
        </form>
      </div>
    `;

    document.getElementById('admin-settings-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      const demo = document.getElementById('adm-demo-mode').checked ? '1' : '0';
      const poll = document.getElementById('adm-poll-interval').value;
      const mThresh = document.getElementById('adm-moisture-thresh').value;
      const tThresh = document.getElementById('adm-temp-thresh').value;

      const res = await API.admin.updateSettings({
        demo_mode_enabled: demo,
        sensor_poll_interval_seconds: poll,
        moisture_alert_threshold: mThresh,
        temperature_alert_threshold: tThresh
      });

      if (res.success) {
        this.showToast('Platform settings saved.', 'optimal');
        // Update live indicator badge in header
        const badge = document.getElementById('system-mode-indicator');
        const text = document.getElementById('mode-text');
        if (demo === '1') {
          badge.className = 'mode-badge demo';
          text.textContent = I18N.t('demo_mode_badge');
        } else {
          badge.className = 'mode-badge live';
          text.textContent = I18N.t('live_hardware');
        }
      }
    });
  }
};

window.App = App;

// Bootstrap application on DOM ready
document.addEventListener('DOMContentLoaded', () => {
  App.init();
});
