# -*- coding: utf-8 -*-
"""
Update app.js landing carousel telemetry and tab labels to match the new IoT field station visuals.
"""

path = 'frontend/js/app.js'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update telemetryData in initHeroCarousel
old_telemetry = """    // Bilingual Telemetry Presets per slide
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

new_telemetry = """    // Bilingual Telemetry Presets for PlantIQ IoT Field Station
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
    ];"""

if old_telemetry in content:
    content = content.replace(old_telemetry, new_telemetry)
    print("Updated initHeroCarousel telemetryData")
else:
    print("Warning: old_telemetry not matched")

# 2. Update initial HUD HTML in renderLanding
old_hud_html = """                <!-- Floating Glass HUD Telemetry Cards -->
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

new_hud_html = """                <!-- Floating Glass HUD Telemetry Cards -->
                <div class="showcase-hud-chip hud-top-chip">
                  <span class="hud-pulse-dot" style="background:#10B981;box-shadow:0 0 10px #10B981;"></span>
                  <div>
                    <div class="hud-title">${I18N.currentLang === 'ar' ? 'محطة الحقل الذكية بالطاقة الشمسية' : 'Solar-Powered IoT Field Station'}</div>
                    <div class="hud-sub">${I18N.currentLang === 'ar' ? 'العقدة الرئيسية • استشعار التربة والأمراض والآفات' : 'Master Sentinel Node • Soil, Disease & Pest Grid'}</div>
                  </div>
                </div>

                <div class="showcase-hud-card hud-bottom-left">
                  <div class="hud-icon-wrap sage-bg">${Icons.soil}</div>
                  <div>
                    <div class="hud-val">${I18N.currentLang === 'ar' ? '65% رطوبة التربة' : '65% Soil Moisture'}</div>
                    <div class="hud-sub">${I18N.currentLang === 'ar' ? 'مجسات الرطوبة: مستوى مثالي' : 'Dual-Prong Probe: Calibrated'}</div>
                  </div>
                </div>

                <div class="showcase-hud-card hud-bottom-right">
                  <div class="hud-icon-wrap lavender-bg">${Icons.shield}</div>
                  <div>
                    <div class="hud-val">${I18N.currentLang === 'ar' ? 'الرادع الصوتي الذكي' : 'Acoustic Sentinel'}</div>
                    <div class="hud-sub">${I18N.currentLang === 'ar' ? 'مفعل • درع الحماية الآلي من الآفات' : 'Armed • Automated Pest Shield'}</div>
                  </div>
                </div>

                <!-- Scene Switcher Navigation Tabs -->
                <div class="showcase-nav-pills">
                  <button class="showcase-tab active" data-idx="0" title="IoT Field Station">
                    <span class="tab-indicator"></span> 📡 <span>${I18N.currentLang === 'ar' ? 'محطة الحقل' : 'IoT Station'}</span>
                  </button>
                  <button class="showcase-tab" data-idx="1" title="AI Foliar Scan">
                    <span class="tab-indicator"></span> 🍃 <span>${I18N.currentLang === 'ar' ? 'فحص الأوراق' : 'Foliar AI'}</span>
                  </button>
                  <button class="showcase-tab" data-idx="2" title="Mesh Radar Grid">
                    <span class="tab-indicator"></span> 🛡️ <span>${I18N.currentLang === 'ar' ? 'تغطية الرادار' : 'Radar Mesh'}</span>
                  </button>
                </div>"""

if old_hud_html in content:
    content = content.replace(old_hud_html, new_hud_html)
    print("Updated showcase HUD HTML in renderLanding")
else:
    print("Warning: old_hud_html not matched")

with open(path, 'w', encoding='utf-8') as f:
    f.write(content)

# Bump version in index.html to force browser refresh
import re
with open('frontend/index.html', 'r', encoding='utf-8') as f:
    html = f.read()
html = re.sub(r'style\.css\?v=[^"]+', 'style.css?v=iot-station-v20', html)
html = re.sub(r'app\.js\?v=[^"]+', 'app.js?v=iot-station-v20', html)
with open('frontend/index.html', 'w', encoding='utf-8') as f:
    f.write(html)
print("Updated index.html to iot-station-v20")

