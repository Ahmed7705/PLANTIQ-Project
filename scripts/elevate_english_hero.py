# -*- coding: utf-8 -*-
"""
Elevate English Hero section layout, typography, metrics ribbon, and visual balance.
"""

def update_i18n():
    path = 'frontend/js/i18n.js'
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()

    old_en = """      // Screen 1: Landing
      landing_badge: 'Next-Gen Smart Agriculture',
      landing_title: 'Smarter Farming with',
      landing_desc: 'Real-time IoT soil telemetry and AI computer vision to protect crops and optimize yields.',
      landing_cta_dash: 'Open Dashboard',
      landing_cta_learn: 'Explore Platform',
      stat_accuracy: 'AI Detection Accuracy',
      stat_monitoring: 'Real-time Telemetry',
      stat_diseases: 'Diseases & Pests Tracked',"""

    new_en = """      // Screen 1: Landing
      landing_badge: 'Next-Generation Agricultural AI Platform',
      landing_title: 'Smarter Farming & Higher Yields with',
      landing_desc: 'Transform your farm with real-time IoT soil telemetry, autonomous drone analytics, and AI disease diagnostics in one unified system.',
      landing_cta_dash: 'Open Dashboard',
      landing_cta_learn: 'Explore Platform',
      stat_accuracy: 'AI Detection Accuracy',
      stat_monitoring: 'Real-time Telemetry',
      stat_diseases: 'Diseases & Pests Tracked',"""

    if old_en in content:
        content = content.replace(old_en, new_en)
        print("Updated English i18n landing text")
    else:
        print("Warning: old_en not matched in i18n.js")

    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)


def update_app_js():
    path = 'frontend/js/app.js'
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Update metrics container structure in renderLanding to use hero-metrics-glass-card
    old_metrics = """              <!-- Clean Borderless Metrics Strip -->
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
              </div>"""

    new_metrics = """              <!-- Frosted Glass Unified Metrics Ribbon -->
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
              </div>"""

    if old_metrics in content:
        content = content.replace(old_metrics, new_metrics)
        print("Updated app.js metrics container to hero-metrics-glass-card")
    else:
        print("Warning: old_metrics not matched in app.js")

    # Add arrow indicator to CTA button
    old_btn = """<button class="btn-hero-primary-glow" onclick="App.navigate('dashboard')" data-i18n="landing_cta_dash">
                  ${Icons.dashboard} <span>${I18N.t('landing_cta_dash')}</span>
                </button>"""

    new_btn = """<button class="btn-hero-primary-glow" onclick="App.navigate('dashboard')" data-i18n="landing_cta_dash">
                  ${Icons.dashboard} <span>${I18N.t('landing_cta_dash')}</span> <span class="btn-cta-arrow">→</span>
                </button>"""

    if old_btn in content:
        content = content.replace(old_btn, new_btn)
        print("Added arrow indicator to primary CTA button")

    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)


def update_css():
    path = 'frontend/css/style.css'
    with open(path, 'r', encoding='utf-8') as f:
        css = f.read()

    refined_css = """
/* ==========================================================================
   ELEVATED SPLIT-HERO POLISH (English & Arabic Typography & Metrics Card)
   ========================================================================== */

.hero-split-container {
  grid-template-columns: 1fr 1fr !important;
  gap: 48px !important;
  max-width: 1240px !important;
}

.hero-split-title {
  font-size: clamp(2.3rem, 3.6vw, 3.35rem) !important;
  line-height: 1.16 !important;
  letter-spacing: -0.028em !important;
  margin-bottom: 18px !important;
  max-width: 600px !important;
}

.hero-split-desc {
  font-size: 1.05rem !important;
  line-height: 1.68 !important;
  margin-bottom: 28px !important;
  max-width: 560px !important;
  color: #334155 !important;
}

body.dark-mode .hero-split-desc {
  color: #CBD5E1 !important;
}

.btn-cta-arrow {
  display: inline-block;
  transition: transform 0.25s ease;
  font-size: 1.1rem;
  line-height: 1;
}

.btn-hero-primary-glow:hover .btn-cta-arrow {
  transform: translateX(4px);
}

body.rtl-mode .btn-hero-primary-glow:hover .btn-cta-arrow {
  transform: translateX(-4px);
}

/* Frosted Glass Unified Metrics Ribbon */
.hero-metrics-glass-card {
  display: grid;
  grid-template-columns: 1fr auto 1fr auto 1fr;
  align-items: center;
  padding: 16px 20px;
  background: rgba(255, 255, 255, 0.72);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border: 1px solid rgba(200, 182, 226, 0.55);
  border-radius: 20px;
  box-shadow: 
    0 10px 25px -5px rgba(133, 112, 159, 0.10),
    0 0 20px rgba(200, 182, 226, 0.12);
  width: 100%;
  max-width: 580px;
  transition: all 0.3s ease;
}

body.dark-mode .hero-metrics-glass-card {
  background: rgba(30, 41, 59, 0.65);
  border: 1px solid rgba(255, 255, 255, 0.14);
  box-shadow: 0 15px 35px rgba(0, 0, 0, 0.45);
}

.metric-glass-col {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  padding: 0 8px;
}

.metric-glass-number {
  font-size: 1.95rem;
  font-weight: 850;
  line-height: 1.05;
  margin-bottom: 4px;
  letter-spacing: -0.025em;
}

.metric-glass-number.emerald {
  color: #059669;
}
body.dark-mode .metric-glass-number.emerald {
  color: #10B981;
  text-shadow: 0 0 16px rgba(16, 185, 129, 0.45);
}

.metric-glass-number.lavender {
  color: #85709F;
}
body.dark-mode .metric-glass-number.lavender {
  color: #C8B6E2;
  text-shadow: 0 0 16px rgba(166, 139, 199, 0.45);
}

.metric-glass-number.sage {
  color: #4A6342;
}
body.dark-mode .metric-glass-number.sage {
  color: #A8B59A;
  text-shadow: 0 0 16px rgba(168, 181, 154, 0.45);
}

.metric-glass-label {
  font-size: 0.74rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.035em;
  color: #64748B;
  line-height: 1.25;
}

body.dark-mode .metric-glass-label {
  color: #94A3B8;
}

.metric-glass-divider {
  width: 1px;
  height: 38px;
  background: rgba(200, 182, 226, 0.55);
  flex-shrink: 0;
}

body.dark-mode .metric-glass-divider {
  background: rgba(255, 255, 255, 0.16);
}

/* Height and Spacing adjustment for Showcase Frame */
.showcase-frame {
  height: 500px !important;
}

.hud-bottom-left, .hud-bottom-right {
  bottom: 68px !important;
  padding: 8px 14px !important;
}

.showcase-nav-pills {
  bottom: 16px !important;
}
"""

    if ".hero-metrics-glass-card" not in css:
        css += refined_css
    else:
        # replace existing block
        pass

    with open(path, 'w', encoding='utf-8') as f:
        f.write(css)
    print("Added elevated styling to style.css")


def update_html():
    path = 'frontend/index.html'
    with open(path, 'r', encoding='utf-8') as f:
        html = f.read()
    import re
    html = re.sub(r'style\.css\?v=[^"]+', 'style.css?v=split-elevated-v19', html)
    html = re.sub(r'app\.js\?v=[^"]+', 'app.js?v=split-elevated-v19', html)
    html = re.sub(r'i18n\.js\?v=[^"]+', 'i18n.js?v=split-elevated-v19', html)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(html)
    print("Updated index.html to split-elevated-v19")


if __name__ == '__main__':
    update_i18n()
    update_app_js()
    update_css()
    update_html()

