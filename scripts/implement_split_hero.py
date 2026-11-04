# -*- coding: utf-8 -*-
"""
Script to implement the modern Split-Hero AgTech Showcase
with crisp, vivid scenery imagery, floating HUD telemetry chips,
and harmonious Emerald & Lavender & Sage gradient styling.
"""

def update_app_js():
    path = 'frontend/js/app.js'
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Update initHeroCarousel to support the new showcase-tab and showcase-slide
    old_carousel = """  initHeroCarousel() {
    if (this.heroSlideTimer) {
      clearInterval(this.heroSlideTimer);
      this.heroSlideTimer = null;
    }

    const slides = document.querySelectorAll('.hero-bg-slide');
    const dots = document.querySelectorAll('.hero-dot-btn');
    if (!slides.length) return;

    this.currentHeroSlide = 0;

    const setSlide = (idx) => {
      this.currentHeroSlide = idx;
      slides.forEach((s, i) => {
        if (i === idx) s.classList.add('active');
        else s.classList.remove('active');
      });
      dots.forEach((d, i) => {
        if (i === idx) d.classList.add('active');
        else d.classList.remove('active');
      });
    };

    dots.forEach((dot) => {
      dot.addEventListener('click', (e) => {
        const idx = parseInt(e.target.dataset.idx, 10);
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
  },"""

    new_carousel = """  initHeroCarousel() {
    if (this.heroSlideTimer) {
      clearInterval(this.heroSlideTimer);
      this.heroSlideTimer = null;
    }

    const slides = document.querySelectorAll('.showcase-slide');
    const tabs = document.querySelectorAll('.showcase-tab');
    if (!slides.length) return;

    this.currentHeroSlide = 0;

    // Telemetry presets per slide
    const telemetryData = [
      {
        top: { title: 'LiDAR Drone Field Scan', sub: 'Sector B • 4K NDVI Multi-spectral' },
        left: { val: '38% Moisture', sub: 'Soil Telemetry: Calibrated' },
        right: { val: 'Acoustic Sentinel', sub: 'Armed • Automated Pest Shield' }
      },
      {
        top: { title: 'Smart Automated Greenhouse', sub: 'Climate Matrix • 24.5°C Optimal' },
        left: { val: '92% RH Humidity', sub: 'Misting Cycle Active' },
        right: { val: 'CO2 Level: 850ppm', sub: 'Photosynthesis Maximized' }
      },
      {
        top: { title: 'IoT Deep Soil Telemetry', sub: 'Multi-Depth NPK & EC Probes' },
        left: { val: 'NPK: 140-45-180', sub: 'Nutrient Balance: Ideal' },
        right: { val: 'Root Zone Temp: 21°C', sub: 'Aeration Index: Excellent' }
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
  },"""

    if old_carousel in content:
        content = content.replace(old_carousel, new_carousel)
        print("Updated initHeroCarousel")
    else:
        print("Warning: old_carousel not matched in app.js")

    # 2. Update renderLanding hero section
    old_hero_section = """        <!-- Dynamic Animated Hero Section with Background Crossfade -->
        <section class="landing-hero-section">
          <!-- Animated Background Slides -->
          <div class="hero-bg-carousel">
            <div class="hero-bg-slide active" data-slide="0">
              <img src="/assets/scenery/slide_drone.jpg" alt="Autonomous Drone Field Scan">
            </div>
            <div class="hero-bg-slide" data-slide="1">
              <img src="/assets/scenery/slide_greenhouse.jpg" alt="Smart Automated Greenhouse">
            </div>
            <div class="hero-bg-slide" data-slide="2">
              <img src="/assets/scenery/slide_soil.jpg" alt="IoT Soil Telemetry Probe">
            </div>
          </div>

          <!-- Deep Scrim & Radial Glow Overlays -->
          <div class="hero-scrim-overlay"></div>

          <!-- Glassmorphism Streamlined Hero Content Container -->
          <div class="hero-glass-container">
            <!-- Sleek Badge Pill -->
            <div class="hero-badge-wrapper">
              <div class="hero-badge-pill" data-i18n="landing_badge">
                ${Icons.leaf} <span>${I18N.t('landing_badge')}</span>
              </div>
            </div>

            <!-- Main Headline -->
            <h1 class="hero-title">
              <span data-i18n="landing_title">${I18N.t('landing_title')}</span>
              <span class="hero-title-accent">PlantIQ</span>
            </h1>

            <!-- Description -->
            <p class="hero-desc" data-i18n="landing_desc">
              ${I18N.t('landing_desc')}
            </p>

            <!-- Action Buttons (Clean & Focused 2-Button Row) -->
            <div class="hero-actions">
              <button class="btn-hero-primary" onclick="App.navigate('dashboard')" data-i18n="landing_cta_dash">
                ${Icons.dashboard} <span>${I18N.t('landing_cta_dash')}</span>
              </button>
              <button class="btn-hero-secondary btn-hero-learn" onclick="document.getElementById('features-section').scrollIntoView({behavior: 'smooth'})" data-i18n="landing_cta_learn">
                ${Icons.activity} <span>${I18N.t('landing_cta_learn')}</span>
              </button>
            </div>

            <!-- Minimalist Clean Metrics Ribbon (Borderless & Uncluttered) -->
            <div class="hero-metrics-strip">
              <div class="hero-metric-item">
                <div class="hero-metric-val emerald">98%</div>
                <div class="hero-metric-lbl" data-i18n="stat_accuracy">${I18N.t('stat_accuracy')}</div>
              </div>
              <div class="hero-metric-divider"></div>
              <div class="hero-metric-item">
                <div class="hero-metric-val lavender">24/7</div>
                <div class="hero-metric-lbl" data-i18n="stat_monitoring">${I18N.t('stat_monitoring')}</div>
              </div>
              <div class="hero-metric-divider"></div>
              <div class="hero-metric-item">
                <div class="hero-metric-val sky">50+</div>
                <div class="hero-metric-lbl" data-i18n="stat_diseases">${I18N.t('stat_diseases')}</div>
              </div>
            </div>
          </div>

          <!-- Carousel Dots Navigation -->
          <div class="hero-carousel-nav" id="hero-carousel-nav">
            <button class="hero-dot-btn active" data-idx="0" title="Drone Field Scanning" aria-label="Slide 1"></button>
            <button class="hero-dot-btn" data-idx="1" title="Automated Greenhouse" aria-label="Slide 2"></button>
            <button class="hero-dot-btn" data-idx="2" title="IoT Soil Telemetry" aria-label="Slide 3"></button>
          </div>
        </section>"""

    new_hero_section = """        <!-- Next-Gen Split-Hero Section: Content + Crisp AgTech Showcase -->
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
                  ${Icons.dashboard} <span>${I18N.t('landing_cta_dash')}</span>
                </button>
                <button class="btn-hero-secondary-lavender" onclick="document.getElementById('features-section').scrollIntoView({behavior: 'smooth'})" data-i18n="landing_cta_learn">
                  ${Icons.activity} <span>${I18N.t('landing_cta_learn')}</span>
                </button>
              </div>

              <!-- Clean Borderless Metrics Strip -->
              <div class="hero-split-metrics">
                <div class="hero-metric-item">
                  <div class="hero-metric-val emerald">98%</div>
                  <div class="hero-metric-lbl" data-i18n="stat_accuracy">${I18N.t('stat_accuracy')}</div>
                </div>
                <div class="hero-metric-divider"></div>
                <div class="hero-metric-item">
                  <div class="hero-metric-val lavender">24/7</div>
                  <div class="hero-metric-lbl" data-i18n="stat_monitoring">${I18N.t('stat_monitoring')}</div>
                </div>
                <div class="hero-metric-divider"></div>
                <div class="hero-metric-item">
                  <div class="hero-metric-val sage">50+</div>
                  <div class="hero-metric-lbl" data-i18n="stat_diseases">${I18N.t('stat_diseases')}</div>
                </div>
              </div>
            </div>

            <!-- Visual Showcase Column: Crystal-Clear High-Res Imagery with Real HUD Telemetry -->
            <div class="hero-split-visual">
              <div class="showcase-frame">
                <!-- Crisp Images: 100% Sharp, Zero Milky Fog -->
                <div class="showcase-carousel">
                  <div class="showcase-slide active" data-slide="0">
                    <img src="/assets/scenery/slide_drone.jpg" alt="Autonomous Drone Field Scan">
                  </div>
                  <div class="showcase-slide" data-slide="1">
                    <img src="/assets/scenery/slide_greenhouse.jpg" alt="Smart Automated Greenhouse">
                  </div>
                  <div class="showcase-slide" data-slide="2">
                    <img src="/assets/scenery/slide_soil.jpg" alt="IoT Soil Telemetry Probe">
                  </div>
                </div>

                <!-- Deep Subtle Scrim only at bottom for badge legibility -->
                <div class="showcase-scrim"></div>

                <!-- Floating Glass HUD Telemetry Cards -->
                <div class="showcase-hud-chip hud-top-chip">
                  <span class="hud-pulse-dot" style="background:#10B981;box-shadow:0 0 10px #10B981;"></span>
                  <div>
                    <div class="hud-title">LiDAR Drone Field Scan</div>
                    <div class="hud-sub">Sector B • 4K NDVI Multi-spectral</div>
                  </div>
                </div>

                <div class="showcase-hud-card hud-bottom-left">
                  <div class="hud-icon-wrap sage-bg">${Icons.soil}</div>
                  <div>
                    <div class="hud-val">38% Moisture</div>
                    <div class="hud-sub">Soil Telemetry: Calibrated</div>
                  </div>
                </div>

                <div class="showcase-hud-card hud-bottom-right">
                  <div class="hud-icon-wrap lavender-bg">${Icons.shield}</div>
                  <div>
                    <div class="hud-val">Acoustic Sentinel</div>
                    <div class="hud-sub">Armed • Automated Pest Shield</div>
                  </div>
                </div>

                <!-- Scene Switcher Navigation Tabs -->
                <div class="showcase-nav-pills">
                  <button class="showcase-tab active" data-idx="0" title="Drone Field Scanning">
                    <span class="tab-indicator"></span> 🚁 <span>Drone Scan</span>
                  </button>
                  <button class="showcase-tab" data-idx="1" title="Automated Greenhouse">
                    <span class="tab-indicator"></span> 🌿 <span>Greenhouse</span>
                  </button>
                  <button class="showcase-tab" data-idx="2" title="IoT Soil Telemetry">
                    <span class="tab-indicator"></span> 🌱 <span>Soil IoT</span>
                  </button>
                </div>
              </div>
            </div>
          </div>
        </section>"""

    if old_hero_section in content:
        content = content.replace(old_hero_section, new_hero_section)
        print("Updated renderLanding with Split-Hero AgTech Showcase")
    else:
        print("Error: old_hero_section not matched in app.js")

    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)


def update_css():
    path = 'frontend/css/style.css'
    with open(path, 'r', encoding='utf-8') as f:
        css = f.read()

    split_hero_css = """
/* ==========================================================================
   NEXT-GEN SPLIT-HERO SECTION: AGTECH SHOWCASE & DUAL PALETTE
   Emerald & Lavender & Sage Botanical Intelligence
   ========================================================================== */

.landing-hero-split {
  position: relative;
  min-height: calc(100vh - 72px);
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px 24px 48px 24px;
  overflow: hidden;
}

body.light-mode .landing-hero-split {
  background: 
    radial-gradient(circle at 10% 20%, rgba(200, 182, 226, 0.22) 0%, transparent 45%),
    radial-gradient(circle at 90% 75%, rgba(168, 181, 154, 0.24) 0%, transparent 45%),
    linear-gradient(180deg, #FDFBF7 0%, #F7F5F0 50%, #F1EFE9 100%);
}

body.dark-mode .landing-hero-split {
  background: 
    radial-gradient(circle at 10% 20%, rgba(166, 139, 199, 0.18) 0%, transparent 50%),
    radial-gradient(circle at 90% 80%, rgba(16, 185, 129, 0.15) 0%, transparent 50%),
    linear-gradient(180deg, #0B0F19 0%, #0F172A 50%, #0B0F19 100%);
}

.hero-ambient-glow {
  position: absolute;
  border-radius: 50%;
  filter: blur(80px);
  pointer-events: none;
  z-index: 1;
}

.glow-emerald {
  width: 450px;
  height: 450px;
  bottom: -50px;
  right: -50px;
  background: rgba(16, 185, 129, 0.12);
}

.glow-lavender {
  width: 480px;
  height: 480px;
  top: -60px;
  left: -60px;
  background: rgba(200, 182, 226, 0.18);
}

.hero-split-container {
  position: relative;
  z-index: 10;
  max-width: 1280px;
  width: 100%;
  margin: 0 auto;
  display: grid;
  grid-template-columns: 1.05fr 1fr;
  gap: 56px;
  align-items: center;
}

/* --- Content Column --- */
.hero-split-content {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  text-align: start;
}

body.rtl-mode .hero-split-content {
  align-items: flex-start;
  text-align: right;
}

/* Dual Gradient Badge Pill */
.hero-badge-pill-gradient {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 6px 16px;
  border-radius: 9999px;
  font-size: 0.82rem;
  font-weight: 700;
  letter-spacing: 0.03em;
  margin-bottom: 20px;
  transition: all 0.25s ease;
}

body.light-mode .hero-badge-pill-gradient {
  background: rgba(255, 255, 255, 0.95);
  border: 1.5px solid transparent;
  background-image: linear-gradient(#FFFFFF, #FFFFFF), linear-gradient(135deg, #10B981 0%, #A68BC7 100%);
  background-origin: border-box;
  background-clip: padding-box, border-box;
  color: #4A3B63;
  box-shadow: 0 4px 14px rgba(166, 139, 199, 0.16);
}

body.dark-mode .hero-badge-pill-gradient {
  background: rgba(30, 41, 59, 0.8);
  border: 1.5px solid transparent;
  background-image: linear-gradient(rgba(30, 41, 59, 0.9), rgba(30, 41, 59, 0.9)), linear-gradient(135deg, #10B981 0%, #C8B6E2 100%);
  background-origin: border-box;
  background-clip: padding-box, border-box;
  color: #E2D9F3;
  box-shadow: 0 0 20px rgba(16, 185, 129, 0.2);
}

/* Main Split Title */
.hero-split-title {
  font-size: clamp(2.2rem, 3.8vw, 3.35rem);
  font-weight: 850;
  line-height: 1.15;
  letter-spacing: -0.025em;
  margin: 0 0 18px 0;
}

body.light-mode .hero-split-title {
  color: #0F172A;
}

body.dark-mode .hero-split-title {
  color: #FFFFFF;
}

.hero-title-gradient {
  background: linear-gradient(135deg, #059669 0%, #10B981 30%, #A68BC7 70%, #85709F 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  filter: drop-shadow(0 4px 20px rgba(166, 139, 199, 0.35));
}

/* Description */
.hero-split-desc {
  font-size: clamp(0.98rem, 1.25vw, 1.12rem);
  line-height: 1.65;
  margin: 0 0 28px 0;
  max-width: 580px;
  font-weight: 500;
}

body.light-mode .hero-split-desc {
  color: #334155;
}

body.dark-mode .hero-split-desc {
  color: #CBD5E1;
}

/* Dual Actions */
.hero-split-actions {
  display: flex;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;
  margin-bottom: 34px;
}

.btn-hero-primary-glow {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  padding: 13px 28px;
  font-size: 0.98rem;
  font-weight: 700;
  border-radius: var(--radius-md);
  background: linear-gradient(135deg, #10B981 0%, #059669 100%);
  color: #FFFFFF !important;
  border: 1px solid rgba(255, 255, 255, 0.35);
  box-shadow: 0 8px 24px rgba(16, 185, 129, 0.40);
  cursor: pointer;
  transition: all 0.25s ease;
}

.btn-hero-primary-glow:hover {
  transform: translateY(-2px);
  box-shadow: 0 12px 30px rgba(16, 185, 129, 0.55);
  background: linear-gradient(135deg, #059669 0%, #047857 100%);
}

.btn-hero-secondary-lavender {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  padding: 13px 26px;
  font-size: 0.98rem;
  font-weight: 600;
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: all 0.25s ease;
}

body.light-mode .btn-hero-secondary-lavender {
  background: rgba(200, 182, 226, 0.22);
  border: 1.5px solid rgba(166, 139, 199, 0.65);
  color: #4A3B63;
  box-shadow: 0 4px 14px rgba(133, 112, 159, 0.10);
}

body.light-mode .btn-hero-secondary-lavender:hover {
  background: rgba(200, 182, 226, 0.40);
  border-color: #85709F;
  color: #2D2140;
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(166, 139, 199, 0.25);
}

body.dark-mode .btn-hero-secondary-lavender {
  background: rgba(166, 139, 199, 0.16);
  border: 1.5px solid rgba(166, 139, 199, 0.45);
  color: #E2D9F3;
}

body.dark-mode .btn-hero-secondary-lavender:hover {
  background: rgba(166, 139, 199, 0.28);
  border-color: #C8B6E2;
  color: #FFFFFF;
  transform: translateY(-2px);
}

/* Borderless Metrics Strip */
.hero-split-metrics {
  display: flex;
  align-items: center;
  gap: 20px;
  padding-top: 24px;
  border-top: 1px solid rgba(200, 182, 226, 0.40);
  width: 100%;
  max-width: 580px;
}

body.dark-mode .hero-split-metrics {
  border-top: 1px solid rgba(255, 255, 255, 0.12);
}

.hero-metric-box {
  display: flex;
  flex-direction: column;
}

.metric-number {
  font-size: 2.1rem;
  font-weight: 850;
  line-height: 1;
  margin-bottom: 5px;
  letter-spacing: -0.02em;
}

.metric-number.emerald {
  color: #059669;
}
body.dark-mode .metric-number.emerald {
  color: #10B981;
  text-shadow: 0 0 16px rgba(16, 185, 129, 0.4);
}

.metric-number.lavender {
  color: #85709F;
}
body.dark-mode .metric-number.lavender {
  color: #C8B6E2;
  text-shadow: 0 0 16px rgba(166, 139, 199, 0.4);
}

.metric-number.sage {
  color: #4A6342;
}
body.dark-mode .metric-number.sage {
  color: #A8B59A;
  text-shadow: 0 0 16px rgba(168, 181, 154, 0.4);
}

.metric-caption {
  font-size: 0.82rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.03em;
  color: #64748B;
}

body.dark-mode .metric-caption {
  color: #94A3B8;
}

.metric-sep {
  width: 1px;
  height: 38px;
  background: rgba(200, 182, 226, 0.45);
  flex-shrink: 0;
}

body.dark-mode .metric-sep {
  background: rgba(255, 255, 255, 0.14);
}

/* ==========================================================================
   VISUAL SHOWCASE: 100% Crisp Image + Floating HUD Telemetry
   ========================================================================== */

.hero-split-visual {
  position: relative;
  width: 100%;
}

.showcase-frame {
  position: relative;
  width: 100%;
  height: 480px;
  border-radius: 28px;
  overflow: hidden;
  box-shadow: 
    0 25px 60px -15px rgba(133, 112, 159, 0.28), 
    0 0 35px rgba(16, 185, 129, 0.16),
    0 2px 8px rgba(0, 0, 0, 0.04);
  transition: all 0.3s ease;
}

body.light-mode .showcase-frame {
  border: 2px solid rgba(200, 182, 226, 0.75);
}

body.dark-mode .showcase-frame {
  border: 2px solid rgba(166, 139, 199, 0.40);
  box-shadow: 0 30px 70px rgba(0, 0, 0, 0.65), 0 0 40px rgba(16, 185, 129, 0.20);
}

/* Carousel Image Slides (100% Crisp, ZERO milky fog!) */
.showcase-carousel {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
}

.showcase-slide {
  position: absolute;
  inset: 0;
  opacity: 0;
  transition: opacity 1.2s cubic-bezier(0.4, 0, 0.2, 1);
  transform: scale(1);
}

.showcase-slide.active {
  opacity: 1;
  animation: kenBurnsShowcase 18s ease-in-out infinite alternate;
}

.showcase-slide img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  object-position: center;
  filter: contrast(1.06) saturate(1.12); /* Crisp, vibrant clarity */
}

@keyframes kenBurnsShowcase {
  0% { transform: scale(1); }
  100% { transform: scale(1.08) translate(-1%, -1%); }
}

/* Subtle Bottom Scrim for Badge and Tab Contrast */
.showcase-scrim {
  position: absolute;
  inset: 0;
  background: linear-gradient(180deg, rgba(15, 23, 42, 0.20) 0%, transparent 40%, rgba(15, 23, 42, 0.68) 100%);
  pointer-events: none;
  z-index: 2;
}

/* Floating Glass HUD Telemetry Cards */
.showcase-hud-chip, .showcase-hud-card {
  position: absolute;
  z-index: 5;
  background: rgba(15, 23, 42, 0.76);
  backdrop-filter: blur(14px);
  -webkit-backdrop-filter: blur(14px);
  border: 1px solid rgba(255, 255, 255, 0.20);
  color: #FFFFFF;
  border-radius: 16px;
  box-shadow: 0 12px 30px rgba(0, 0, 0, 0.45), 0 0 15px rgba(200, 182, 226, 0.12);
  transition: all 0.3s ease;
  pointer-events: none;
}

.hud-top-chip {
  top: 18px;
  left: 18px;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 16px;
  border-radius: 9999px;
}

body.rtl-mode .hud-top-chip {
  left: auto;
  right: 18px;
}

.hud-top-chip .hud-title {
  font-size: 0.84rem;
  font-weight: 700;
  color: #FFFFFF;
  line-height: 1.2;
}

.hud-top-chip .hud-sub {
  font-size: 0.72rem;
  color: #94A3B8;
}

.hud-bottom-left {
  bottom: 64px;
  left: 18px;
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 16px;
}

body.rtl-mode .hud-bottom-left {
  left: auto;
  right: 18px;
}

.hud-bottom-right {
  bottom: 64px;
  right: 18px;
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 16px;
}

body.rtl-mode .hud-bottom-right {
  right: auto;
  left: 18px;
}

.hud-icon-wrap {
  width: 36px;
  height: 36px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.hud-icon-wrap.sage-bg {
  background: rgba(168, 181, 154, 0.35);
  color: #A8B59A;
  border: 1px solid rgba(168, 181, 154, 0.5);
}

.hud-icon-wrap.lavender-bg {
  background: rgba(200, 182, 226, 0.35);
  color: #C8B6E2;
  border: 1px solid rgba(200, 182, 226, 0.5);
}

.hud-val {
  font-size: 0.88rem;
  font-weight: 700;
  color: #FFFFFF;
  line-height: 1.2;
}

.hud-sub {
  font-size: 0.70rem;
  color: #CBD5E1;
}

/* Scene Switcher Navigation Tabs */
.showcase-nav-pills {
  position: absolute;
  bottom: 14px;
  left: 50%;
  transform: translateX(-50%);
  z-index: 10;
  display: flex;
  align-items: center;
  gap: 8px;
  background: rgba(15, 23, 42, 0.80);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  padding: 4px 6px;
  border-radius: 9999px;
  border: 1px solid rgba(255, 255, 255, 0.16);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.5);
}

.showcase-tab {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 14px;
  border-radius: 9999px;
  font-size: 0.78rem;
  font-weight: 600;
  color: #CBD5E1;
  background: transparent;
  border: none;
  cursor: pointer;
  transition: all 0.25s ease;
  white-space: nowrap;
}

.showcase-tab:hover {
  color: #FFFFFF;
  background: rgba(255, 255, 255, 0.10);
}

.showcase-tab.active {
  background: linear-gradient(135deg, #10B981 0%, #059669 100%);
  color: #FFFFFF;
  font-weight: 700;
  box-shadow: 0 2px 10px rgba(16, 185, 129, 0.4);
}

.tab-indicator {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.5);
  display: inline-block;
}

.showcase-tab.active .tab-indicator {
  background: #FFFFFF;
  box-shadow: 0 0 6px #FFFFFF;
}

/* ==========================================================================
   RESPONSIVE LAYOUT FOR SPLIT-HERO
   ========================================================================== */

@media (max-width: 1024px) {
  .hero-split-container {
    grid-template-columns: 1fr;
    gap: 40px;
    text-align: center;
  }
  .hero-split-content {
    align-items: center !important;
    text-align: center !important;
  }
  .hero-split-actions {
    justify-content: center;
  }
  .hero-split-metrics {
    justify-content: center;
    margin: 0 auto;
  }
  .showcase-frame {
    height: 380px;
  }
}

@media (max-width: 640px) {
  .landing-hero-split {
    padding: 24px 14px 36px 14px;
  }
  .hero-split-title {
    font-size: 1.75rem !important;
    line-height: 1.22;
  }
  .hero-split-desc {
    font-size: 0.88rem !important;
  }
  .hero-split-actions {
    width: 100%;
    flex-direction: column;
    gap: 10px;
  }
  .btn-hero-primary-glow, .btn-hero-secondary-lavender {
    width: 100%;
    justify-content: center;
  }
  .showcase-frame {
    height: 290px;
    border-radius: 20px;
  }
  .hud-bottom-left, .hud-bottom-right {
    display: none !important; /* Hide secondary chips on small mobile to avoid clutter */
  }
  .hud-top-chip {
    top: 12px;
    left: 12px;
    padding: 6px 12px;
  }
  body.rtl-mode .hud-top-chip {
    left: auto;
    right: 12px;
  }
  .showcase-nav-pills {
    bottom: 10px;
    padding: 3px 4px;
  }
  .showcase-tab {
    padding: 4px 10px;
    font-size: 0.70rem;
  }
  .hero-split-metrics {
    gap: 8px;
    justify-content: space-between;
  }
  .metric-number {
    font-size: 1.45rem !important;
  }
  .metric-caption {
    font-size: 0.68rem !important;
  }
  .metric-sep {
    height: 24px;
  }
}
"""

    css += split_hero_css

    with open(path, 'w', encoding='utf-8') as f:
        f.write(css)
    print("Added next-gen Split-Hero CSS to style.css")


def update_html():
    path = 'frontend/index.html'
    with open(path, 'r', encoding='utf-8') as f:
        html = f.read()
    import re
    html = re.sub(r'style\.css\?v=[^"]+', 'style.css?v=split-showcase-v17', html)
    html = re.sub(r'app\.js\?v=[^"]+', 'app.js?v=split-showcase-v17', html)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(html)
    print("Updated index.html version to split-showcase-v17")


if __name__ == '__main__':
    update_app_js()
    update_css()
    update_html()

