#!/usr/bin/env python3
"""
PLANTIQ - Playwright Batch Screenshot Capturer for Documentation
Captures all 28 screenshots for doc_screenshots/ in high-res (1440x900) Light Mode
and updates PLANTIQ_User_Manual_and_Screens_Guide.docx
"""
import os
import time
import json
import urllib.request
from playwright.sync_api import sync_playwright

BASE_URL = "http://127.0.0.1:5000"
DOC_SCREENSHOTS_DIR = os.path.abspath('doc_screenshots')
os.makedirs(DOC_SCREENSHOTS_DIR, exist_ok=True)

# 1. Obtain Tokens
def get_auth_data(username, password):
    url = f"{BASE_URL}/api/auth/login"
    data = json.dumps({"username": username, "password": password}).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req) as resp:
        res = json.loads(resp.read().decode("utf-8"))
        return res["token"], res["user"]

print("Authenticating kali (ADMIN)...")
admin_token, admin_user = get_auth_data("kali", "sss@admin")

SCREENS_TO_CAPTURE = [
    # Section 1: Public / Auth
    ("01_landing_hero.png", "landing", 0),
    ("02_landing_features.png", "landing", 880),
    ("03_login.png", "login", 0),
    ("04_register.png", "register", 0),
    ("05_verify_email.png", "verify-email", 0),
    ("06_forgot_password.png", "forgot-password", 0),

    # Section 2: Farmer & Farm Operations
    ("07_farmer_dashboard_top.png", "dashboard", 0),
    ("08_farmer_dashboard_bottom.png", "dashboard", 560),
    ("09_soil_gauges.png", "soil", 0),
    ("10_soil_table.png", "soil", 580),
    ("11_farmer_devices.png", "devices", 0),
    ("12_farmer_alerts.png", "alerts", 0),
    ("13_history_trends.png", "history", 0),
    ("14_agronomic_reports.png", "reports", 0),

    # Section 3: Agronomist & Crop Protection
    ("15_plant_health_diagnostic.png", "plant-health", 0),
    ("16_plant_health_history.png", "plant-health", 580),
    ("17_pest_sentinel.png", "pest", 0),
    ("18_ai_agronomist_chat.png", "ai-chat", 0),

    # Section 4: Shared Account Screens
    ("19_user_profile.png", "profile", 0),
    ("20_user_settings.png", "settings", 0),

    # Section 5: Admin Portal Screens
    ("21_admin_dashboard_top.png", "admin-dashboard", 0),
    ("22_admin_dashboard_bottom.png", "admin-dashboard", 450),
    ("23_admin_users.png", "admin-users", 0),
    ("24_admin_devices.png", "admin-devices", 0),
    ("25_admin_sensors.png", "admin-sensors", 0),
    ("26_admin_crops_zones.png", "admin-plants", 0),
    ("27_admin_audit_logs.png", "admin-logs", 0),
    ("28_admin_settings.png", "admin-settings", 0)
]

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1440, "height": 900})

    # Initialize localStorage with admin session, English, and Light Mode
    page.goto(f"{BASE_URL}/#/landing")
    page.evaluate(f"""() => {{
        localStorage.setItem('plantiq_token', '{admin_token}');
        localStorage.setItem('plantiq_user', JSON.stringify({json.dumps(admin_user)}));
        localStorage.setItem('plantiq_lang', 'en');
        localStorage.setItem('plantiq_theme', 'light');
        document.body.className = 'light-mode';
        document.documentElement.lang = 'en';
        document.documentElement.dir = 'ltr';
        if (window.I18N) I18N.setLanguage('en');
        if (window.App) {{
            App.currentUser = {json.dumps(admin_user)};
            App.renderSidebar();
            App.updateHeaderUser();
        }}
    }}""")

    for filename, route, scroll_y in SCREENS_TO_CAPTURE:
        print(f"Capturing {filename} from route #{route} (scroll_y={scroll_y})...")
        page.goto(f"{BASE_URL}/#/{route}")
        page.wait_for_timeout(800)
        
        # Ensure light mode and english
        page.evaluate("""() => {
            document.body.classList.remove('dark-mode');
            document.body.classList.add('light-mode');
            document.documentElement.lang = 'en';
            document.documentElement.dir = 'ltr';
            if (window.I18N && I18N.currentLang !== 'en') I18N.setLanguage('en');
        }""")
        page.wait_for_timeout(400)

        if scroll_y > 0:
            page.evaluate(f"window.scrollTo(0, {scroll_y})")
            page.wait_for_timeout(400)
        else:
            page.evaluate("window.scrollTo(0, 0)")
            page.wait_for_timeout(200)

        out_path = os.path.join(DOC_SCREENSHOTS_DIR, filename)
        page.screenshot(path=out_path, full_page=False)
        print(f"  -> Saved {out_path} ({os.path.getsize(out_path)} bytes)")

    # Also update the desktop_register_en.png in artifacts_screenshots/audit/
    audit_reg_path = "/home/kali/Desktop/projects/PLANTIQ Project/artifacts_screenshots/audit/desktop_register_en.png"
    if os.path.exists(os.path.dirname(audit_reg_path)):
        page.goto(f"{BASE_URL}/#/register")
        page.wait_for_timeout(500)
        page.screenshot(path=audit_reg_path, full_page=False)
        print(f"Updated audit screenshot: {audit_reg_path}")

    browser.close()

print("\nAll doc_screenshots captured successfully!")

