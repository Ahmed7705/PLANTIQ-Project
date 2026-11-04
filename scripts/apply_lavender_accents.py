import sys

def apply_lavender_accents():
    # 1. Update style.css
    with open('frontend/css/style.css', 'r', encoding='utf-8') as f:
        css = f.read()

    # Add lavender tokens to :root
    old_root_accents = '''  /* Modern Agri-Tech Accents (Precision Water, IoT Telemetry & AI) */
  --accent-tech: #0284C7;        /* سيان سماوي حيوي للري والمياه والاتصال */
  --accent-tech-light: #38BDF8;   /* أزرق سحابي مشرق */
  --accent-tech-alpha: rgba(2, 132, 199, 0.14);
  --accent-ai: #6366F1;          /* نيلي ذكي لتحليلات الذكاء الاصطناعي */
  --accent-ai-alpha: rgba(99, 102, 241, 0.14);'''

    new_root_accents = '''  /* Modern Agri-Tech Accents (Precision Water, IoT Telemetry & AI) */
  --accent-tech: #0284C7;        /* سيان سماوي حيوي للري والمياه والاتصال */
  --accent-tech-light: #38BDF8;   /* أزرق سحابي مشرق */
  --accent-tech-alpha: rgba(2, 132, 199, 0.14);
  --accent-ai: #6366F1;          /* نيلي ذكي لتحليلات الذكاء الاصطناعي */
  --accent-ai-alpha: rgba(99, 102, 241, 0.14);

  /* Lavender Botanical Accents (#C8B6E2, #A68BC7, #85709F, #A8B59A) */
  --lavender-light: #C8B6E2;     /* بنفسجي لافندر فاتح */
  --lavender-medium: #A68BC7;    /* بنفسجي خزامى متوسط */
  --lavender-dark: #85709F;      /* بنفسجي خزامى داكن */
  --lavender-sage: #A8B59A;      /* أخضر أوراق الخزامى المكمل */
  --lavender-light-alpha: rgba(200, 182, 226, 0.25);
  --lavender-medium-alpha: rgba(166, 139, 199, 0.25);
  --lavender-glow: rgba(166, 139, 199, 0.35);'''

    if old_root_accents in css:
        css = css.replace(old_root_accents, new_root_accents, 1)
        print('[style.css] Root lavender tokens added!')
    else:
        print('[Warning] old_root_accents not found')

    # Update light-mode scrim overlay with soft lavender aura
    old_scrim = '''body.light-mode .hero-scrim-overlay {
  background: 
    radial-gradient(circle at 50% 25%, rgba(16, 185, 129, 0.14) 0%, transparent 60%),
    radial-gradient(circle at 80% 20%, rgba(2, 132, 199, 0.12) 0%, transparent 50%),
    linear-gradient(180deg, rgba(248, 250, 252, 0.72) 0%, rgba(248, 250, 252, 0.90) 55%, #F8FAFC 100%);
}'''

    new_scrim = '''body.light-mode .hero-scrim-overlay {
  background: 
    radial-gradient(circle at 85% 20%, rgba(200, 182, 226, 0.42) 0%, transparent 60%),
    radial-gradient(circle at 15% 65%, rgba(166, 139, 199, 0.28) 0%, transparent 55%),
    radial-gradient(circle at 50% 12%, rgba(168, 181, 154, 0.22) 0%, transparent 50%),
    linear-gradient(180deg, rgba(248, 250, 252, 0.65) 0%, rgba(248, 250, 252, 0.88) 50%, #F8FAFC 100%);
}'''

    if old_scrim in css:
        css = css.replace(old_scrim, new_scrim, 1)
        print('[style.css] Lavender scrim aura applied!')
    else:
        print('[Warning] old_scrim not found')

    # Update hero glass container border & shadow
    old_hero_glass = '''body.light-mode .hero-glass-container {
  background: rgba(255, 255, 255, 0.90);
  backdrop-filter: blur(24px);
  -webkit-backdrop-filter: blur(24px);
  border: 1px solid rgba(226, 232, 240, 0.95);
  box-shadow: 0 25px 60px -15px rgba(16, 185, 129, 0.14), 0 10px 25px rgba(0, 0, 0, 0.04);
}'''

    new_hero_glass = '''body.light-mode .hero-glass-container {
  background: rgba(255, 255, 255, 0.92);
  backdrop-filter: blur(24px);
  -webkit-backdrop-filter: blur(24px);
  border: 1.5px solid rgba(200, 182, 226, 0.70);
  box-shadow: 
    0 25px 60px -15px rgba(133, 112, 159, 0.16), 
    0 0 35px rgba(200, 182, 226, 0.22),
    0 4px 14px rgba(0, 0, 0, 0.03);
}'''

    if old_hero_glass in css:
        css = css.replace(old_hero_glass, new_hero_glass, 1)
        print('[style.css] Lavender glass container edge applied!')
    else:
        print('[Warning] old_hero_glass not found')

    # Update hero title accent gradient: Emerald to Lavender bloom!
    old_title_accent = '''body.light-mode .hero-title-accent {
  background: linear-gradient(135deg, #10B981 0%, #0284C7 60%, #6366F1 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  filter: drop-shadow(0 4px 16px rgba(16, 185, 129, 0.25));
}'''

    new_title_accent = '''body.light-mode .hero-title-accent {
  background: linear-gradient(135deg, #059669 0%, #10B981 25%, #A68BC7 65%, #85709F 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  filter: drop-shadow(0 4px 18px rgba(166, 139, 199, 0.35));
}'''

    if old_title_accent in css:
        css = css.replace(old_title_accent, new_title_accent, 1)
        print('[style.css] Hero title emerald-to-lavender gradient applied!')
    else:
        print('[Warning] old_title_accent not found')

    # Update hero badge pill with lavender & sage botanical styling
    old_badge_pill = '''body.light-mode .hero-badge-pill {
  background: rgba(16, 185, 129, 0.10);
  border: 1px solid rgba(16, 185, 129, 0.35);
  color: #059669;
  box-shadow: 0 2px 10px rgba(16, 185, 129, 0.12);
}'''

    new_badge_pill = '''body.light-mode .hero-badge-pill {
  background: linear-gradient(135deg, rgba(200, 182, 226, 0.25) 0%, rgba(168, 181, 154, 0.20) 100%);
  border: 1px solid rgba(166, 139, 199, 0.55);
  color: #6A5682;
  box-shadow: 0 2px 14px rgba(166, 139, 199, 0.20);
}'''

    if old_badge_pill in css:
        css = css.replace(old_badge_pill, new_badge_pill, 1)
        print('[style.css] Lavender-tinted badge pill applied!')
    else:
        print('[Warning] old_badge_pill not found')

    # Update hero HUD chip with lavender border hint
    old_hud_chip = '''body.light-mode .hero-hud-chip {
  background: #FFFFFF;
  border: 1px solid #E2E8F0;
  color: #1E293B;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}'''

    new_hud_chip = '''body.light-mode .hero-hud-chip {
  background: rgba(255, 255, 255, 0.95);
  border: 1px solid rgba(200, 182, 226, 0.55);
  color: #2D2738;
  box-shadow: 0 2px 10px rgba(133, 112, 159, 0.08);
}'''

    if old_hud_chip in css:
        css = css.replace(old_hud_chip, new_hud_chip, 1)
        print('[style.css] HUD chip lavender border applied!')
    else:
        print('[Warning] old_hud_chip not found')

    # Add btn-hero-learn with elegant lavender styling
    old_btn_secondary = '''body.light-mode .btn-hero-secondary {
  background: #FFFFFF;
  color: #0F172A;
  border: 1px solid #CBD5E1;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
}

body.light-mode .btn-hero-secondary:hover {
  background: #F8FAFC;
  border-color: #94A3B8;
  transform: translateY(-2px);
}'''

    new_btn_secondary = '''body.light-mode .btn-hero-secondary {
  background: #FFFFFF;
  color: #0F172A;
  border: 1px solid rgba(200, 182, 226, 0.65);
  box-shadow: 0 4px 12px rgba(133, 112, 159, 0.06);
}

body.light-mode .btn-hero-secondary:hover {
  background: #F8FAFC;
  border-color: #A68BC7;
  color: #0F172A;
  transform: translateY(-2px);
}

body.light-mode .btn-hero-learn {
  background: rgba(200, 182, 226, 0.24) !important;
  color: #564372 !important;
  border: 1.5px solid rgba(166, 139, 199, 0.6) !important;
  box-shadow: 0 2px 10px rgba(166, 139, 199, 0.16) !important;
  font-weight: 700 !important;
}

body.light-mode .btn-hero-learn:hover {
  background: rgba(200, 182, 226, 0.42) !important;
  border-color: #85709F !important;
  color: #3B2B50 !important;
  transform: translateY(-2px);
  box-shadow: 0 6px 18px rgba(166, 139, 199, 0.28) !important;
}'''

    if old_btn_secondary in css:
        css = css.replace(old_btn_secondary, new_btn_secondary, 1)
        print('[style.css] Lavender button styling applied!')
    else:
        print('[Warning] old_btn_secondary not found')

    # Update hero stat card styling with soft lavender border and hover
    old_stat_card = '''body.light-mode .hero-stat-card {
  background: #FFFFFF;
  border: 1px solid #E2E8F0;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
}

body.light-mode .hero-stat-card:hover {
  border-color: #10B981;
  background: #F0FDF4;
  transform: translateY(-3px);
}'''

    new_stat_card = '''body.light-mode .hero-stat-card {
  background: rgba(255, 255, 255, 0.95);
  border: 1px solid rgba(200, 182, 226, 0.5);
  box-shadow: 0 2px 10px rgba(133, 112, 159, 0.06);
}

body.light-mode .hero-stat-card:hover {
  border-color: #A68BC7;
  background: rgba(200, 182, 226, 0.14);
  transform: translateY(-3px);
  box-shadow: 0 8px 20px rgba(166, 139, 199, 0.18);
}'''

    if old_stat_card in css:
        css = css.replace(old_stat_card, new_stat_card, 1)
        print('[style.css] Lavender stat cards hover applied!')
    else:
        print('[Warning] old_stat_card not found')

    # Update kpi-icon-pill.lavender
    if '.kpi-icon-pill.lavender' not in css:
        css = css.replace('.kpi-icon-pill.red   { background: var(--status-critical-bg); color: var(--status-critical); }',
                          '.kpi-icon-pill.red   { background: var(--status-critical-bg); color: var(--status-critical); }\n.kpi-icon-pill.lavender { background: rgba(200, 182, 226, 0.28); color: #85709F; border: 1px solid rgba(166, 139, 199, 0.45); }')
        print('[style.css] .kpi-icon-pill.lavender added!')

    # Update landing brand title IQ gradient
    old_brand_title = '''.landing-brand-title span {
  color: var(--primary) !important;
  font-weight: 900;
}'''

    new_brand_title = '''.landing-brand-title span {
  background: linear-gradient(135deg, #10B981 0%, #A68BC7 100%) !important;
  -webkit-background-clip: text !important;
  -webkit-text-fill-color: transparent !important;
  font-weight: 900;
}'''

    if old_brand_title in css:
        css = css.replace(old_brand_title, new_brand_title, 1)
        print('[style.css] Landing brand title IQ gradient applied!')
    else:
        print('[Warning] old_brand_title not found')

    with open('frontend/css/style.css', 'w', encoding='utf-8') as f:
        f.write(css)

    # 2. Update app.js
    with open('frontend/js/app.js', 'r', encoding='utf-8') as f:
        js = f.read()

    # Update Acoustic Sentinel dot to #A68BC7 (lavender pulse)
    old_sentinel_dot = '<span class="hud-pulse-dot" style="background:#F59E0B;box-shadow:0 0 10px #F59E0B;"></span>'
    new_sentinel_dot = '<span class="hud-pulse-dot" style="background:#A68BC7;box-shadow:0 0 10px #A68BC7;"></span>'

    if old_sentinel_dot in js:
        js = js.replace(old_sentinel_dot, new_sentinel_dot, 1)
        print('[app.js] Acoustic Sentinel lavender dot updated!')

    # Update 24/7 stat number to lavender
    old_stat_247 = '<div class="hero-stat-num">24/7</div>'
    new_stat_247 = '<div class="hero-stat-num" style="color: #85709F;">24/7</div>'

    if old_stat_247 in js:
        js = js.replace(old_stat_247, new_stat_247, 1)
        print('[app.js] 24/7 stat number updated to lavender #85709F!')

    # Update feature card 2 to lavender pill
    old_feat_card2 = '<div class="kpi-icon-pill amber">${Icons.plantHealth}</div>'
    new_feat_card2 = '<div class="kpi-icon-pill lavender">${Icons.plantHealth}</div>'

    if old_feat_card2 in js:
        js = js.replace(old_feat_card2, new_feat_card2, 1)
        print('[app.js] Feature card 2 updated to lavender pill!')

    with open('frontend/js/app.js', 'w', encoding='utf-8') as f:
        js = f.write(js)

    print('ALL LAVENDER ACCENTS APPLIED SUCCESSFULLY!')

if __name__ == '__main__':
    apply_lavender_accents()

