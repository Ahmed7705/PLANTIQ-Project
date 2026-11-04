# -*- coding: utf-8 -*-
"""
Refine bilingual labels for the AgTech showcase HUD and ensure divider lines in metrics
"""

def refine_app():
    with open('frontend/js/app.js', 'r', encoding='utf-8') as f:
        content = f.read()

    # Telemetry data replacement in initHeroCarousel
    old_init = """    // Telemetry presets per slide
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
    ];"""

    new_init = """    // Bilingual Telemetry Presets per slide
    const isAr = I18N.currentLang === 'ar';
    const telemetryData = isAr ? [
      {
        top: { title: 'مسح جوي بالدرون (LiDAR)', sub: 'القطاع ب • مسح متعدد الأطياف 4K' },
        left: { val: '38% رطوبة التربة', sub: 'معايرة حساسات التربة: مثالية' },
        right: { val: 'الرادع الصوتي الذكي', sub: 'مفعل • درع الحماية الآلي' }
      },
      {
        top: { title: 'البيوت المحمية المؤتمتة', sub: 'المناخ الزراعي • 24.5°C مثالي' },
        left: { val: '92% رطوبة نسبية', sub: 'دورة الرذاذ الآلي نشطة' },
        right: { val: 'مستوى CO2: 850ppm', sub: 'تعظيم كفاءة التمثيل الضوئي' }
      },
      {
        top: { title: 'مستشعرات التربة العميقة IoT', sub: 'مجسات NPK والتوصيل الكهربائي' },
        left: { val: 'NPK: 140-45-180', sub: 'توازن المغذيات: مثالي' },
        right: { val: 'حرارة منطقة الجذور: 21°C', sub: 'مؤشر تهوية التربة ممتاز' }
      }
    ] : [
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
    ];"""

    if old_init in content:
        content = content.replace(old_init, new_init)
        print("Updated initHeroCarousel with bilingual telemetry presets")
    else:
        print("Warning: old_init not found in app.js")

    # In renderLanding: compute tab labels and initial hud text
    old_showcase_html = """                <!-- Floating Glass HUD Telemetry Cards -->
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
                </div>"""

    new_showcase_html = """                <!-- Floating Glass HUD Telemetry Cards -->
                <div class="showcase-hud-chip hud-top-chip">
                  <span class="hud-pulse-dot" style="background:#10B981;box-shadow:0 0 10px #10B981;"></span>
                  <div>
                    <div class="hud-title">${I18N.currentLang === 'ar' ? 'مسح جوي بالدرون (LiDAR)' : 'LiDAR Drone Field Scan'}</div>
                    <div class="hud-sub">${I18N.currentLang === 'ar' ? 'القطاع ب • مسح متعدد الأطياف 4K' : 'Sector B • 4K NDVI Multi-spectral'}</div>
                  </div>
                </div>

                <div class="showcase-hud-card hud-bottom-left">
                  <div class="hud-icon-wrap sage-bg">${Icons.soil}</div>
                  <div>
                    <div class="hud-val">${I18N.currentLang === 'ar' ? '38% رطوبة التربة' : '38% Moisture'}</div>
                    <div class="hud-sub">${I18N.currentLang === 'ar' ? 'معايرة حساسات التربة: مثالية' : 'Soil Telemetry: Calibrated'}</div>
                  </div>
                </div>

                <div class="showcase-hud-card hud-bottom-right">
                  <div class="hud-icon-wrap lavender-bg">${Icons.shield}</div>
                  <div>
                    <div class="hud-val">${I18N.currentLang === 'ar' ? 'الرادع الصوتي الذكي' : 'Acoustic Sentinel'}</div>
                    <div class="hud-sub">${I18N.currentLang === 'ar' ? 'مفعل • درع الحماية الآلي' : 'Armed • Automated Pest Shield'}</div>
                  </div>
                </div>

                <!-- Scene Switcher Navigation Tabs -->
                <div class="showcase-nav-pills">
                  <button class="showcase-tab active" data-idx="0" title="Drone Field Scanning">
                    <span class="tab-indicator"></span> 🚁 <span>${I18N.currentLang === 'ar' ? 'مسح الدرون' : 'Drone Scan'}</span>
                  </button>
                  <button class="showcase-tab" data-idx="1" title="Automated Greenhouse">
                    <span class="tab-indicator"></span> 🌿 <span>${I18N.currentLang === 'ar' ? 'البيوت المحمية' : 'Greenhouse'}</span>
                  </button>
                  <button class="showcase-tab" data-idx="2" title="IoT Soil Telemetry">
                    <span class="tab-indicator"></span> 🌱 <span>${I18N.currentLang === 'ar' ? 'حساسات التربة' : 'Soil IoT'}</span>
                  </button>
                </div>"""

    if old_showcase_html in content:
        content = content.replace(old_showcase_html, new_showcase_html)
        print("Updated showcase HTML with bilingual titles and tabs")
    else:
        print("Warning: old_showcase_html not found in app.js")

    with open('frontend/js/app.js', 'w', encoding='utf-8') as f:
        f.write(content)


def refine_css():
    with open('frontend/css/style.css', 'r', encoding='utf-8') as f:
        css = f.read()

    # Ensure hero-metric-divider inside hero-split-metrics is visible and spaced
    divider_patch = """
.hero-split-metrics .hero-metric-divider {
  width: 1px !important;
  height: 38px !important;
  background: rgba(200, 182, 226, 0.55) !important;
  flex-shrink: 0 !important;
  display: block !important;
}

body.dark-mode .hero-split-metrics .hero-metric-divider {
  background: rgba(255, 255, 255, 0.18) !important;
}
"""
    if ".hero-split-metrics .hero-metric-divider" not in css:
        css += divider_patch
        with open('frontend/css/style.css', 'w', encoding='utf-8') as f:
            f.write(css)
        print("Added hero-split-metrics divider patch to style.css")


def bump_html():
    with open('frontend/index.html', 'r', encoding='utf-8') as f:
        html = f.read()
    import re
    html = re.sub(r'style\.css\?v=[^"]+', 'style.css?v=split-showcase-v18', html)
    html = re.sub(r'app\.js\?v=[^"]+', 'app.js?v=split-showcase-v18', html)
    with open('frontend/index.html', 'w', encoding='utf-8') as f:
        f.write(html)
    print("Updated index.html to v18")


if __name__ == '__main__':
    refine_app()
    refine_css()
    bump_html()

