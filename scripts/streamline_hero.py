# -*- coding: utf-8 -*-
"""
Script to streamline the hero section in PLANTIQ.
Removes HUD chips, simplifies hero buttons to 2, shortens copy, and replaces boxed stat cards
with a sleek borderless metrics ribbon.
"""

def update_i18n():
    path = 'frontend/js/i18n.js'
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Replace English landing strings
    old_en = """      // Screen 1: Landing
      landing_badge: 'AI-Powered Agriculture Platform',
      landing_title: 'Smarter Farming with',
      landing_desc: 'Harness the power of Artificial Intelligence, IoT sensors, and Computer Vision to monitor soil health, detect plant diseases early, and protect your crops from pests — all in real time.',
      landing_cta_dash: 'Open Dashboard',
      landing_cta_learn: 'Learn More',
      stat_accuracy: 'Detection Accuracy',
      stat_monitoring: 'Real-time Monitoring',
      stat_diseases: 'Diseases Detected',"""

    new_en = """      // Screen 1: Landing
      landing_badge: 'Next-Gen Smart Agriculture',
      landing_title: 'Smarter Farming with',
      landing_desc: 'Real-time IoT soil telemetry and AI computer vision to protect crops and optimize yields.',
      landing_cta_dash: 'Open Dashboard',
      landing_cta_learn: 'Explore Platform',
      stat_accuracy: 'AI Detection Accuracy',
      stat_monitoring: 'Real-time Telemetry',
      stat_diseases: 'Diseases & Pests Tracked',"""

    if old_en in content:
        content = content.replace(old_en, new_en)
        print("Updated English i18n")
    else:
        print("Warning: old_en not matched exactly, checking partial...")

    # Replace Arabic landing strings
    old_ar = """      // Screen 1: Landing
      landing_badge: 'منصة زراعية مدعومة بالذكاء الاصطناعي',
      landing_title: 'زراعة أذكى مع',
      landing_desc: 'استفد من قوة الذكاء الاصطناعي وحساسات إنترنت الأشياء والرؤية الحاسوبية لمراقبة صحة التربة، والكشف المبكر عن أمراض النبات، وحماية محاصيلك من الآفات في الوقت الفعلي.',
      landing_cta_dash: 'فتح لوحة التحكم',
      landing_cta_learn: 'معرفة المزيد',
      stat_accuracy: 'دقة الكشف',
      stat_monitoring: 'مراقبة فورية 24/7',
      stat_diseases: 'مرضاً يتم كشفها',"""

    new_ar = """      // Screen 1: Landing
      landing_badge: 'الجيل القادم من الزراعة الذكية',
      landing_title: 'زراعة أذكى وإنتاجية أعلى مع',
      landing_desc: 'تقنيات إنترنت الأشياء والذكاء الاصطناعي لرصد التربة وحماية المحاصيل في الوقت الفعلي.',
      landing_cta_dash: 'لوحة التحكم',
      landing_cta_learn: 'استكشف المنصة',
      stat_accuracy: 'دقة التحليل والتشخيص',
      stat_monitoring: 'مراقبة فورية 24/7',
      stat_diseases: 'رصد الأمراض والآفات',"""

    if old_ar in content:
        content = content.replace(old_ar, new_ar)
        print("Updated Arabic i18n")
    else:
        print("Warning: old_ar not matched exactly, checking partial...")

    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)


def update_app_js():
    path = 'frontend/js/app.js'
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Find the hero container block and streamline it
    old_hero = """          <!-- Glassmorphism Hero Content Container -->
          <div class="hero-glass-container">
            <!-- Floating HUD Telemetry Chips (Desktop only to prevent mobile clutter) -->
            <div class="hero-hud-chips-row" style="display: flex; justify-content: center; gap: 10px; flex-wrap: wrap; margin-bottom: 10px;">
              <div class="hero-hud-chip">
                <span class="hud-pulse-dot"></span>
                <span>LiDAR Drone Field Scan: Active</span>
              </div>
              <div class="hero-hud-chip">
                <span class="hud-pulse-dot" style="background:#38BDF8;box-shadow:0 0 10px #38BDF8;"></span>
                <span>Soil Telemetry: 100% Calibrated</span>
              </div>
              <div class="hero-hud-chip">
                <span class="hud-pulse-dot" style="background:#A68BC7;box-shadow:0 0 10px #A68BC7;"></span>
                <span>Acoustic Sentinel: Armed</span>
              </div>
            </div>

            <!-- Glowing Badge -->
            <div>
              <div class="hero-badge-pill" data-i18n="landing_badge">
                ${Icons.leaf} ${I18N.t('landing_badge')}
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

            <!-- Action Buttons -->
            <div class="hero-actions">
              <button class="btn-hero-primary" onclick="App.navigate('dashboard')" data-i18n="landing_cta_dash">
                ${Icons.dashboard} ${I18N.t('landing_cta_dash')}
              </button>
              <button class="btn-hero-secondary" onclick="App.navigate('login')" data-i18n="sign_in">
                ${Icons.shield} ${I18N.t('sign_in')}
              </button>
              <button class="btn-hero-secondary btn-hero-learn" onclick="document.getElementById('features-section').scrollIntoView({behavior: 'smooth'})" data-i18n="landing_cta_learn">
                ${I18N.t('landing_cta_learn')}
              </button>
            </div>

            <!-- Glass Statistics Grid -->
            <div class="hero-stats-glass-grid">
              <div class="hero-stat-card">
                <div class="hero-stat-num">98%</div>
                <div class="hero-stat-label" data-i18n="stat_accuracy">${I18N.t('stat_accuracy')}</div>
              </div>
              <div class="hero-stat-card">
                <div class="hero-stat-num" style="color: #85709F;">24/7</div>
                <div class="hero-stat-label" data-i18n="stat_monitoring">${I18N.t('stat_monitoring')}</div>
              </div>
              <div class="hero-stat-card">
                <div class="hero-stat-num">50+</div>
                <div class="hero-stat-label" data-i18n="stat_diseases">${I18N.t('stat_diseases')}</div>
              </div>
            </div>
          </div>"""

    new_hero = """          <!-- Glassmorphism Streamlined Hero Content Container -->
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
          </div>"""

    if old_hero in content:
        content = content.replace(old_hero, new_hero)
        print("Updated app.js hero section")
    else:
        print("Error: old_hero not found in app.js")

    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)


def update_css():
    path = 'frontend/css/style.css'
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Replace hero container styles and add hero-metrics-strip styles
    old_css_block = """/* Glassmorphism Main Content Container */
.hero-glass-container {
  position: relative;
  z-index: 10;
  max-width: 960px;
  width: 100%;
  margin: 0 auto;
  text-align: center;
  border-radius: 22px;
  padding: 22px 30px;
  animation: heroFadeIn 0.8s cubic-bezier(0.16, 1, 0.3, 1);
  transition: all 0.3s ease;
}

body.light-mode .hero-glass-container {
  background: rgba(255, 255, 255, 0.92);
  backdrop-filter: blur(24px);
  -webkit-backdrop-filter: blur(24px);
  border: 1.5px solid rgba(200, 182, 226, 0.70);
  box-shadow: 
    0 25px 60px -15px rgba(133, 112, 159, 0.16), 
    0 0 35px rgba(200, 182, 226, 0.22),
    0 4px 14px rgba(0, 0, 0, 0.03);
}

body.dark-mode .hero-glass-container {
  background: rgba(30, 41, 59, 0.72);
  backdrop-filter: blur(24px);
  -webkit-backdrop-filter: blur(24px);
  border: 1.5px solid rgba(255, 255, 255, 0.16);
  box-shadow: 0 25px 60px rgba(0, 0, 0, 0.55), 0 0 40px rgba(16, 185, 129, 0.14), 0 0 35px rgba(166, 139, 199, 0.12);
}"""

    new_css_block = """/* Glassmorphism Streamlined Hero Container */
.hero-glass-container {
  position: relative;
  z-index: 10;
  max-width: 840px;
  width: 100%;
  margin: 0 auto;
  text-align: center;
  border-radius: 26px;
  padding: 38px 44px;
  animation: heroFadeIn 0.8s cubic-bezier(0.16, 1, 0.3, 1);
  transition: all 0.3s ease;
}

body.light-mode .hero-glass-container {
  background: rgba(255, 255, 255, 0.88);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid rgba(200, 182, 226, 0.55);
  box-shadow: 
    0 20px 50px -10px rgba(133, 112, 159, 0.14), 
    0 0 30px rgba(200, 182, 226, 0.16),
    0 2px 10px rgba(0, 0, 0, 0.03);
}

body.dark-mode .hero-glass-container {
  background: rgba(15, 23, 42, 0.72);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.14);
  box-shadow: 0 25px 60px rgba(0, 0, 0, 0.55), 0 0 40px rgba(16, 185, 129, 0.12), 0 0 35px rgba(166, 139, 199, 0.12);
}"""

    if old_css_block in content:
        content = content.replace(old_css_block, new_css_block)
        print("Updated hero-glass-container CSS")
    else:
        print("Warning: old_css_block not found in style.css")

    # Add hero-badge-wrapper, metrics ribbon styling
    metrics_css = """
/* Hero Badge Wrapper & Refined Pill */
.hero-badge-wrapper {
  display: flex;
  justify-content: center;
  margin-bottom: 14px;
}

/* Minimalist Clean Metrics Ribbon */
.hero-metrics-strip {
  display: flex;
  align-items: center;
  justify-content: center;
  padding-top: 22px;
  border-top: 1px solid rgba(200, 182, 226, 0.35);
  margin-top: 6px;
}

body.dark-mode .hero-metrics-strip {
  border-top: 1px solid rgba(255, 255, 255, 0.12);
}

.hero-metric-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  min-width: 140px;
}

.hero-metric-val {
  font-size: 2rem;
  font-weight: 850;
  line-height: 1.1;
  margin-bottom: 4px;
  letter-spacing: -0.02em;
}

.hero-metric-val.emerald {
  color: #059669;
}
body.dark-mode .hero-metric-val.emerald {
  color: #10B981;
  text-shadow: 0 0 16px rgba(16, 185, 129, 0.4);
}

.hero-metric-val.lavender {
  color: #85709F;
}
body.dark-mode .hero-metric-val.lavender {
  color: #C8B6E2;
  text-shadow: 0 0 16px rgba(166, 139, 199, 0.4);
}

.hero-metric-val.sky {
  color: #0284C7;
}
body.dark-mode .hero-metric-val.sky {
  color: #38BDF8;
  text-shadow: 0 0 16px rgba(56, 189, 248, 0.4);
}

.hero-metric-lbl {
  font-size: 0.82rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.03em;
  color: #64748B;
}

body.dark-mode .hero-metric-lbl {
  color: #94A3B8;
}

.hero-metric-divider {
  width: 1px;
  height: 38px;
  background: rgba(200, 182, 226, 0.45);
  margin: 0 20px;
  flex-shrink: 0;
}

body.dark-mode .hero-metric-divider {
  background: rgba(255, 255, 255, 0.15);
}
"""

    if ".hero-metrics-strip" not in content:
        content += metrics_css
        print("Added hero-metrics-strip CSS")

    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)


def update_html():
    path = 'frontend/index.html'
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Bump version query to bypass cache
    import re
    content = re.sub(r'style\.css\?v=[^"]+', 'style.css?v=streamlined-v15', content)
    content = re.sub(r'app\.js\?v=[^"]+', 'app.js?v=streamlined-v15', content)
    content = re.sub(r'i18n\.js\?v=[^"]+', 'i18n.js?v=streamlined-v15', content)

    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("Updated frontend/index.html version to streamlined-v15")


if __name__ == '__main__':
    update_i18n()
    update_app_js()
    update_css()
    update_html()

