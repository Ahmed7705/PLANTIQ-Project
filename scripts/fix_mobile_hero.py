# -*- coding: utf-8 -*-
"""
Fix mobile responsive styles for the streamlined hero section
"""

with open('frontend/css/style.css', 'r', encoding='utf-8') as f:
    css = f.read()

# Replace mobile hero styles inside @media (max-width: 768px)
old_mobile_hero = """  .hero-glass-container {
    padding: 24px 16px;
    border-radius: 20px;
    background: rgba(11, 15, 25, 0.45);
    backdrop-filter: blur(8px);
    -webkit-backdrop-filter: blur(8px);
    box-shadow: 0 15px 40px rgba(0, 0, 0, 0.6);
  }
  .hero-hud-chips-row {
    display: none !important;
  }
  .hero-badge-pill {
    font-size: 0.72rem !important;
    padding: 5px 12px !important;
    margin-bottom: 12px !important;
    letter-spacing: 0.02em !important;
  }
  .hero-title {
    font-size: 1.65rem !important;
    line-height: 1.22 !important;
    letter-spacing: -0.02em !important;
    margin-bottom: 12px !important;
  }
  .hero-desc {
    font-size: 0.84rem !important;
    line-height: 1.5 !important;
    margin-bottom: 18px !important;
    color: #E2E8F0 !important;
    padding: 0 4px;
  }
  .hero-actions {
    display: flex !important;
    flex-direction: row !important;
    justify-content: center !important;
    gap: 8px !important;
    margin-bottom: 20px !important;
    width: 100% !important;
  }
  .btn-hero-primary, .btn-hero-secondary {
    width: auto !important;
    flex: 1 1 0 !important;
    min-width: 0 !important;
    padding: 10px 8px !important;
    font-size: 0.82rem !important;
    justify-content: center !important;
    white-space: nowrap !important;
  }
  .btn-hero-learn {
    display: none !important;
  }"""

new_mobile_hero = """  .hero-glass-container {
    padding: 24px 16px !important;
    border-radius: 20px !important;
    max-width: 95% !important;
  }
  body.light-mode .hero-glass-container {
    background: rgba(255, 255, 255, 0.92) !important;
    border: 1px solid rgba(200, 182, 226, 0.55) !important;
    box-shadow: 0 15px 35px -10px rgba(133, 112, 159, 0.15) !important;
  }
  body.dark-mode .hero-glass-container {
    background: rgba(15, 23, 42, 0.78) !important;
    border: 1px solid rgba(255, 255, 255, 0.14) !important;
    box-shadow: 0 15px 40px rgba(0, 0, 0, 0.6) !important;
  }
  .hero-hud-chips-row {
    display: none !important;
  }
  .hero-badge-pill {
    font-size: 0.74rem !important;
    padding: 5px 14px !important;
    margin-bottom: 12px !important;
  }
  .hero-title {
    font-size: 1.55rem !important;
    line-height: 1.24 !important;
    letter-spacing: -0.02em !important;
    margin-bottom: 10px !important;
  }
  .hero-desc {
    font-size: 0.84rem !important;
    line-height: 1.5 !important;
    margin-bottom: 18px !important;
    padding: 0 4px;
  }
  body.light-mode .hero-desc {
    color: #475569 !important;
  }
  body.dark-mode .hero-desc {
    color: #CBD5E1 !important;
  }
  .hero-actions {
    display: flex !important;
    flex-direction: row !important;
    justify-content: center !important;
    gap: 8px !important;
    margin-bottom: 18px !important;
    width: 100% !important;
  }
  .btn-hero-primary, .btn-hero-secondary {
    width: auto !important;
    flex: 1 1 0 !important;
    min-width: 0 !important;
    padding: 9px 8px !important;
    font-size: 0.80rem !important;
    justify-content: center !important;
    white-space: nowrap !important;
  }
  .btn-hero-learn {
    display: inline-flex !important;
  }
  .hero-metrics-strip {
    display: flex !important;
    align-items: center !important;
    justify-content: space-between !important;
    padding-top: 14px !important;
    gap: 4px !important;
  }
  .hero-metric-item {
    min-width: 0 !important;
    flex: 1 1 0 !important;
  }
  .hero-metric-val {
    font-size: 1.25rem !important;
    margin-bottom: 2px !important;
  }
  .hero-metric-lbl {
    font-size: 0.65rem !important;
    line-height: 1.2 !important;
  }
  .hero-metric-divider {
    height: 24px !important;
    margin: 0 4px !important;
  }"""

if old_mobile_hero in css:
    css = css.replace(old_mobile_hero, new_mobile_hero)
    print("Replaced old mobile hero styles successfully")
else:
    print("Warning: old_mobile_hero block not matched exactly")

with open('frontend/css/style.css', 'w', encoding='utf-8') as f:
    f.write(css)

# Bump HTML version to reload
import re
with open('frontend/index.html', 'r', encoding='utf-8') as f:
    html = f.read()
html = re.sub(r'style\.css\?v=[^"]+', 'style.css?v=streamlined-v16', html)
with open('frontend/index.html', 'w', encoding='utf-8') as f:
    html = f.write(html)
print("Updated index.html to streamlined-v16")

