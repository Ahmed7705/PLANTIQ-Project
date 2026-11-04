import sys

def improve_night_mode():
    # 1. Update style.css
    with open('frontend/css/style.css', 'r', encoding='utf-8') as f:
        css = f.read()

    # Replace body.dark-mode definition
    old_dark_mode = '''/* Dark Mode Theme (Obsidian AgriTech Night Aesthetic) */
body.dark-mode {
  --bg-app: #0B0F17;             /* ليل تقني عميق وفخم */
  --bg-surface: #111827;         /* بطاقات داكنة ناعمة عالية التباين */
  --bg-surface-elevated: #1F2937;/* بطاقات مرتفعة */
  --bg-input: #0F172A;           /* حقول الإدخال */
  --border-color: #1F2937;       
  --border-color-light: #374151; 
  --text-main: #F9FAFB;          /* نصوص بيضاء ناصعة */
  --text-muted: #9CA3AF;         /* نصوص ثانوية مريحة */
  --text-dim: #6B7280;           
  --shadow-subtle: 0 4px 12px rgba(0, 0, 0, 0.35);
  --shadow-elevated: 0 10px 25px rgba(0, 0, 0, 0.45);
}'''

    new_dark_mode = '''/* Dark Mode Theme (Deep Midnight AgriTech Aesthetic - Soft & Luminous, Not Pitch Black) */
body.dark-mode {
  --bg-app: #0F172A;             /* كحلي فحمي عميق مريح للعين بدلاً من السواد الحالك */
  --bg-surface: #1E293B;         /* بطاقات ليلية ناعمة مرتفعة ومميزة عن الخلفية */
  --bg-surface-elevated: #334155;/* بطاقات مرتفعة ورؤوس القوائم والجداول */
  --bg-input: #1E293B;           /* حقول الإدخال */
  --border-color: rgba(255, 255, 255, 0.12); /* خطوط حدود مضيئة وواضحة */
  --border-color-light: rgba(255, 255, 255, 0.22); 
  --text-main: #FFFFFF;          /* نصوص بيضاء ناصعة وفائقة الوضوح والتباين */
  --text-muted: #CBD5E1;         /* نصوص ثانوية فضية ناصعة ومقروءة تماماً */
  --text-dim: #94A3B8;           /* تسميات توضيحية واضحة */
  --shadow-subtle: 0 4px 16px rgba(0, 0, 0, 0.45);
  --shadow-elevated: 0 12px 32px rgba(0, 0, 0, 0.65);
}'''

    if old_dark_mode in css:
        css = css.replace(old_dark_mode, new_dark_mode, 1)
        print('[style.css] body.dark-mode variables updated!')
    else:
        print('[Warning] old_dark_mode not found')

    # Update dark-mode landing header styles
    old_dark_header = '''body.dark-mode .landing-header {
  background-color: rgba(11, 15, 25, 0.90);
  border-bottom: 1px solid rgba(31, 41, 55, 0.9);
}'''

    new_dark_header = '''body.dark-mode .landing-header {
  background-color: rgba(15, 23, 42, 0.88);
  border-bottom: 1px solid rgba(255, 255, 255, 0.12);
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.35);
}'''

    if old_dark_header in css:
        css = css.replace(old_dark_header, new_dark_header, 1)
        print('[style.css] dark-mode landing-header updated!')
    else:
        print('[Warning] old_dark_header not found')

    # Update dark-mode brand title & span
    old_dark_brand = '''body.dark-mode .landing-brand-title {
  color: #F9FAFB !important;
}'''

    new_dark_brand = '''body.dark-mode .landing-brand-title {
  color: #FFFFFF !important;
  font-weight: 850;
  text-shadow: 0 2px 10px rgba(0, 0, 0, 0.5);
}

body.dark-mode .landing-brand-title span {
  background: linear-gradient(135deg, #34D399 0%, #C8B6E2 100%) !important;
  -webkit-background-clip: text !important;
  -webkit-text-fill-color: transparent !important;
}'''

    if old_dark_brand in css:
        css = css.replace(old_dark_brand, new_dark_brand, 1)
        print('[style.css] dark-mode brand title updated!')
    else:
        print('[Warning] old_dark_brand not found')

    # Update dark-mode lang button and add theme button
    old_dark_lang = '''body.dark-mode .landing-lang-btn {
  background-color: rgba(255, 255, 255, 0.08);
  border: 1px solid var(--border-color);
  color: var(--text-main);
}

body.dark-mode .landing-lang-btn:hover {
  background-color: rgba(255, 255, 255, 0.16);
  border-color: var(--primary);
  color: var(--primary);
}'''

    new_dark_lang = '''body.dark-mode .landing-lang-btn,
body.dark-mode .landing-theme-btn {
  background-color: rgba(255, 255, 255, 0.08);
  border: 1px solid rgba(255, 255, 255, 0.22);
  color: #FFFFFF;
}

body.dark-mode .landing-lang-btn:hover,
body.dark-mode .landing-theme-btn:hover {
  background-color: rgba(16, 185, 129, 0.25);
  border-color: #34D399;
  color: #34D399;
  box-shadow: 0 0 14px rgba(16, 185, 129, 0.35);
}

.landing-theme-btn {
  width: 38px;
  height: 38px;
  border-radius: var(--radius-sm);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all var(--transition-fast);
  padding: 0;
}

.landing-theme-btn svg {
  width: 18px;
  height: 18px;
}

body.light-mode .landing-theme-btn {
  background-color: #F1F5F9;
  border: 1px solid #CBD5E1;
  color: #0F172A;
}

body.light-mode .landing-theme-btn:hover {
  background-color: #E2E8F0;
  border-color: var(--primary);
  color: var(--primary);
}'''

    if old_dark_lang in css:
        css = css.replace(old_dark_lang, new_dark_lang, 1)
        print('[style.css] dark-mode lang & theme button updated!')
    else:
        print('[Warning] old_dark_lang not found')

    # Update dark-mode scrim overlay
    old_dark_scrim = '''body.dark-mode .hero-scrim-overlay {
  background: 
    radial-gradient(circle at 50% 30%, rgba(16, 185, 129, 0.20) 0%, transparent 65%),
    radial-gradient(circle at 80% 20%, rgba(2, 132, 199, 0.18) 0%, transparent 50%),
    linear-gradient(180deg, rgba(11, 15, 23, 0.30) 0%, rgba(11, 15, 23, 0.65) 45%, rgba(11, 15, 23, 0.92) 85%, #0B0F17 100%);
}'''

    new_dark_scrim = '''body.dark-mode .hero-scrim-overlay {
  background: 
    radial-gradient(circle at 80% 20%, rgba(166, 139, 199, 0.28) 0%, transparent 60%),
    radial-gradient(circle at 20% 70%, rgba(16, 185, 129, 0.22) 0%, transparent 55%),
    linear-gradient(180deg, rgba(15, 23, 42, 0.40) 0%, rgba(15, 23, 42, 0.75) 50%, #0F172A 100%);
}'''

    if old_dark_scrim in css:
        css = css.replace(old_dark_scrim, new_dark_scrim, 1)
        print('[style.css] dark-mode scrim overlay updated!')
    else:
        print('[Warning] old_dark_scrim not found')

    # Update dark-mode hero glass container
    old_dark_glass = '''body.dark-mode .hero-glass-container {
  background: rgba(17, 24, 39, 0.75);
  backdrop-filter: blur(14px);
  -webkit-backdrop-filter: blur(14px);
  border: 1px solid rgba(16, 185, 129, 0.25);
  box-shadow: 0 25px 60px rgba(0, 0, 0, 0.65), 0 0 35px rgba(16, 185, 129, 0.20);
}'''

    new_dark_glass = '''body.dark-mode .hero-glass-container {
  background: rgba(30, 41, 59, 0.72);
  backdrop-filter: blur(24px);
  -webkit-backdrop-filter: blur(24px);
  border: 1.5px solid rgba(255, 255, 255, 0.16);
  box-shadow: 0 25px 60px rgba(0, 0, 0, 0.55), 0 0 40px rgba(16, 185, 129, 0.14), 0 0 35px rgba(166, 139, 199, 0.12);
}'''

    if old_dark_glass in css:
        css = css.replace(old_dark_glass, new_dark_glass, 1)
        print('[style.css] dark-mode hero glass container updated!')
    else:
        print('[Warning] old_dark_glass not found')

    with open('frontend/css/style.css', 'w', encoding='utf-8') as f:
        f.write(css)

    # 2. Update app.js: Add theme toggle button to landing-header-actions
    with open('frontend/js/app.js', 'r', encoding='utf-8') as f:
        js = f.read()

    old_landing_actions = '''<div class="landing-header-actions">
            <button class="landing-lang-btn" onclick="App.toggleLandingLanguage()" title="Switch Language">${langLabel}</button>'''

    new_landing_actions = '''<div class="landing-header-actions">
            <button class="landing-theme-btn" onclick="App.toggleTheme(); App.renderLanding(document.getElementById('app-viewport'));" title="Toggle Theme">
              ${document.body.classList.contains('dark-mode') ? Icons.sun : Icons.moon}
            </button>
            <button class="landing-lang-btn" onclick="App.toggleLandingLanguage()" title="Switch Language">${langLabel}</button>'''

    if old_landing_actions in js:
        js = js.replace(old_landing_actions, new_landing_actions, 1)
        print('[app.js] Added theme toggle button to landing header!')
    else:
        print('[Warning] old_landing_actions not found in app.js')

    with open('frontend/js/app.js', 'w', encoding='utf-8') as f:
        f.write(js)

    print('NIGHT MODE OVERHAUL COMPLETE!')

if __name__ == '__main__':
    improve_night_mode()

