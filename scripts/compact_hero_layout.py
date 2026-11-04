import sys

def compact_hero():
    # 1. Update style.css
    with open('frontend/css/style.css', 'r', encoding='utf-8') as f:
        css = f.read()

    # Update landing-hero-section padding
    old_hero_section = '''.landing-hero-section {
  position: relative;
  min-height: 88vh;
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  padding: 60px 24px 80px 24px;
}'''

    new_hero_section = '''.landing-hero-section {
  position: relative;
  min-height: calc(100vh - 72px);
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  padding: 16px 20px 24px 20px;
}'''

    if old_hero_section in css:
        css = css.replace(old_hero_section, new_hero_section, 1)
        print('[style.css] .landing-hero-section compacted!')
    else:
        print('[Warning] old_hero_section not found')

    # Update hero-glass-container padding
    old_glass_container = '''.hero-glass-container {
  position: relative;
  z-index: 10;
  max-width: 1040px;
  width: 100%;
  margin: 0 auto;
  text-align: center;
  border-radius: 28px;
  padding: 50px 38px;
  animation: heroFadeIn 0.8s cubic-bezier(0.16, 1, 0.3, 1);
  transition: all 0.3s ease;
}'''

    new_glass_container = '''.hero-glass-container {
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
}'''

    if old_glass_container in css:
        css = css.replace(old_glass_container, new_glass_container, 1)
        print('[style.css] .hero-glass-container compacted!')
    else:
        print('[Warning] old_glass_container not found')

    # Update hero-hud-chip padding & font
    old_hud_chip = '''.hero-hud-chip {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 6px 14px;
  border-radius: 9999px;
  backdrop-filter: blur(10px);
  font-size: 0.82rem;
  font-weight: 600;
  transition: all 0.25s ease;
}'''

    new_hud_chip = '''.hero-hud-chip {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 4px 12px;
  border-radius: 9999px;
  backdrop-filter: blur(10px);
  font-size: 0.76rem;
  font-weight: 600;
  transition: all 0.25s ease;
}'''

    if old_hud_chip in css:
        css = css.replace(old_hud_chip, new_hud_chip, 1)
        print('[style.css] .hero-hud-chip compacted!')
    else:
        print('[Warning] old_hud_chip not found')

    # Update hero-badge-pill padding & margin
    old_badge_pill = '''.hero-badge-pill {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 8px 20px;
  border-radius: 9999px;
  font-size: 0.88rem;
  font-weight: 700;
  letter-spacing: 0.05em;
  text-transform: uppercase;
  margin-bottom: 24px;
  transition: all 0.25s ease;
}'''

    new_badge_pill = '''.hero-badge-pill {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 4px 14px;
  border-radius: 9999px;
  font-size: 0.78rem;
  font-weight: 700;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  margin-bottom: 10px;
  transition: all 0.25s ease;
}'''

    if old_badge_pill in css:
        css = css.replace(old_badge_pill, new_badge_pill, 1)
        print('[style.css] .hero-badge-pill compacted!')
    else:
        print('[Warning] old_badge_pill not found')

    # Update hero-title font-size & margin
    old_hero_title = '''.hero-title {
  font-size: clamp(2.4rem, 5.2vw, 4.2rem);
  font-weight: 850;
  line-height: 1.15;
  letter-spacing: -0.035em;
  margin: 0 0 20px 0;
  transition: color 0.25s ease;
}'''

    new_hero_title = '''.hero-title {
  font-size: clamp(1.85rem, 3.1vw, 2.65rem);
  font-weight: 850;
  line-height: 1.16;
  letter-spacing: -0.03em;
  margin: 0 0 10px 0;
  transition: color 0.25s ease;
}'''

    if old_hero_title in css:
        css = css.replace(old_hero_title, new_hero_title, 1)
        print('[style.css] .hero-title compacted!')
    else:
        print('[Warning] old_hero_title not found')

    # Update hero-desc font-size & margin
    old_hero_desc = '''.hero-desc {
  font-size: clamp(1.05rem, 1.8vw, 1.25rem);
  max-width: 800px;
  margin: 0 auto 36px auto;
  line-height: 1.7;
  font-weight: 500;
  transition: color 0.25s ease;
}'''

    new_hero_desc = '''.hero-desc {
  font-size: clamp(0.88rem, 1.1vw, 0.98rem);
  max-width: 720px;
  margin: 0 auto 16px auto;
  line-height: 1.5;
  font-weight: 500;
  transition: color 0.25s ease;
}'''

    if old_hero_desc in css:
        css = css.replace(old_hero_desc, new_hero_desc, 1)
        print('[style.css] .hero-desc compacted!')
    else:
        print('[Warning] old_hero_desc not found')

    # Update hero-actions margin & gap & buttons padding
    old_hero_actions = '''.hero-actions {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;
  margin-bottom: 44px;
}

.btn-hero-primary {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  padding: 14px 34px;
  font-size: 1.05rem;
  font-weight: 700;
  border-radius: var(--radius-md);
  background: linear-gradient(135deg, #10B981 0%, #059669 100%);
  color: #FFFFFF !important;
  border: 1px solid rgba(255, 255, 255, 0.3);
  box-shadow: 0 8px 24px rgba(16, 185, 129, 0.4), 0 0 0 1px rgba(16, 185, 129, 0.3);
  cursor: pointer;
  transition: all 0.25s ease;
}

.btn-hero-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 12px 32px rgba(16, 185, 129, 0.55);
  background: linear-gradient(135deg, #059669 0%, #047857 100%);
  color: #FFFFFF !important;
}

.btn-hero-secondary {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  padding: 14px 30px;
  font-size: 1.05rem;
  font-weight: 600;
  border-radius: var(--radius-md);
  backdrop-filter: blur(10px);
  cursor: pointer;
  transition: all 0.25s ease;
}'''

    new_hero_actions = '''.hero-actions {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
  margin-bottom: 16px;
}

.btn-hero-primary {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 9px 24px;
  font-size: 0.92rem;
  font-weight: 700;
  border-radius: var(--radius-md);
  background: linear-gradient(135deg, #10B981 0%, #059669 100%);
  color: #FFFFFF !important;
  border: 1px solid rgba(255, 255, 255, 0.3);
  box-shadow: 0 6px 18px rgba(16, 185, 129, 0.35), 0 0 0 1px rgba(16, 185, 129, 0.3);
  cursor: pointer;
  transition: all 0.25s ease;
}

.btn-hero-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 26px rgba(16, 185, 129, 0.5);
  background: linear-gradient(135deg, #059669 0%, #047857 100%);
  color: #FFFFFF !important;
}

.btn-hero-secondary {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 9px 20px;
  font-size: 0.92rem;
  font-weight: 600;
  border-radius: var(--radius-md);
  backdrop-filter: blur(10px);
  cursor: pointer;
  transition: all 0.25s ease;
}'''

    if old_hero_actions in css:
        css = css.replace(old_hero_actions, new_hero_actions, 1)
        print('[style.css] .hero-actions and buttons compacted!')
    else:
        print('[Warning] old_hero_actions not found')

    # Update stats grid padding & stats card padding
    old_stats_grid = '''.hero-stats-glass-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
  padding-top: 32px;
  border-top: 1px solid var(--border-color);
}

.hero-stat-card {
  padding: 18px 16px;
  border-radius: var(--radius-md);
  transition: all 0.3s ease;
}'''

    new_stats_grid = '''.hero-stats-glass-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
  padding-top: 14px;
  border-top: 1px solid var(--border-color);
}

.hero-stat-card {
  padding: 8px 12px;
  border-radius: var(--radius-md);
  transition: all 0.3s ease;
}'''

    if old_stats_grid in css:
        css = css.replace(old_stats_grid, new_stats_grid, 1)
        print('[style.css] .hero-stats-glass-grid compacted!')
    else:
        print('[Warning] old_stats_grid not found')

    # Update stat-num and stat-label size
    old_stat_num = '''.hero-stat-num {
  font-size: 2.4rem;
  font-weight: 850;
  letter-spacing: -0.02em;
  line-height: 1;
  margin-bottom: 6px;
}'''

    new_stat_num = '''.hero-stat-num {
  font-size: 1.65rem;
  font-weight: 850;
  letter-spacing: -0.02em;
  line-height: 1;
  margin-bottom: 2px;
}'''

    if old_stat_num in css:
        css = css.replace(old_stat_num, new_stat_num, 1)
        print('[style.css] .hero-stat-num compacted!')
    else:
        print('[Warning] old_stat_num not found')

    old_stat_label = '''.hero-stat-label {
  font-size: 0.88rem;
  font-weight: 500;
}'''

    new_stat_label = '''.hero-stat-label {
  font-size: 0.78rem;
  font-weight: 500;
}'''

    if old_stat_label in css:
        css = css.replace(old_stat_label, new_stat_label, 1)
        print('[style.css] .hero-stat-label compacted!')
    else:
        print('[Warning] old_stat_label not found')

    with open('frontend/css/style.css', 'w', encoding='utf-8') as f:
        f.write(css)

    # 2. Update app.js margin-bottom: 20px; to margin-bottom: 10px;
    with open('frontend/js/app.js', 'r', encoding='utf-8') as f:
        js = f.read()

    old_chips_margin = 'style="display: flex; justify-content: center; gap: 12px; flex-wrap: wrap; margin-bottom: 20px;"'
    new_chips_margin = 'style="display: flex; justify-content: center; gap: 10px; flex-wrap: wrap; margin-bottom: 10px;"'

    if old_chips_margin in js:
        js = js.replace(old_chips_margin, new_chips_margin, 1)
        print('[app.js] chips margin-bottom updated to 10px!')
    else:
        print('[Warning] old_chips_margin not found')

    with open('frontend/js/app.js', 'w', encoding='utf-8') as f:
        f.write(js)

    print('COMPACT HERO LAYOUT COMPLETE!')

if __name__ == '__main__':
    compact_hero()

