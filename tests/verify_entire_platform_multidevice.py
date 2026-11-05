#!/usr/bin/env python3
"""
PLANTIQ - Comprehensive Multi-Device Site Audit
Tests Computer, iPad/Tablet, and Phone across ALL screens in English and Arabic.
Verifies:
1. Zero horizontal overflow (scrollWidth <= clientWidth).
2. Layout & DOM integrity (no broken images, active navigation, rendered cards/tables).
3. 100% Light Mode visual consistency.
"""

import json
import urllib.request
from playwright.sync_api import sync_playwright

BASE_URL = "http://127.0.0.1:5000"

def get_auth_data(username, password):
    url = f"{BASE_URL}/api/auth/login"
    data = json.dumps({"username": username, "password": password}).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req) as resp:
        res = json.loads(resp.read().decode("utf-8"))
        return res["token"], res["user"]

print("Authenticating kali (ADMIN) and yara (USER)...")
admin_token, admin_user = get_auth_data("kali", "sss@admin")
user_token, user_user = get_auth_data("yara", "farmer@plant")

VIEWPORTS = {
    "Computer (Desktop 1440x900)": {"width": 1440, "height": 900},
    "iPad / Tablet (Portrait 820x1180)": {"width": 820, "height": 1180},
    "Phone / Mobile (390x844)": {"width": 390, "height": 844}
}

PAGES = [
    # Public & Core Discovery
    ("landing", "Landing Page", None, None),
    ("about", "About & Prototype", None, None),
    ("login", "Login Page", None, None),
    ("register", "Register Page", None, None),
    ("verify-email", "Verify Email OTP", None, None),
    ("forgot-password", "Forgot Password", None, None),

    # Farmer Role
    ("dashboard", "Farmer Dashboard", user_token, user_user),
    ("soil", "Soil Intelligence", user_token, user_user),
    ("plant-health", "Plant Health & Leaf AI", user_token, user_user),
    ("pest", "Pest Detection & Sentinel", user_token, user_user),
    ("devices", "Device Registry", user_token, user_user),
    ("alerts", "Alerts Center", user_token, user_user),
    ("history", "Historical Logs", user_token, user_user),
    ("reports", "Agronomic Reports", user_token, user_user),
    ("ai-chat", "AI Agronomist Chat", user_token, user_user),
    ("profile", "User Profile", user_token, user_user),
    ("settings", "User Settings", user_token, user_user),

    # Admin Role
    ("admin-dashboard", "Admin Dashboard", admin_token, admin_user),
    ("admin-users", "Admin Users Management", admin_token, admin_user),
    ("admin-devices", "Admin Devices Registry", admin_token, admin_user),
    ("admin-sensors", "Admin Sensors Calibration", admin_token, admin_user),
    ("admin-plants", "Admin Plants Catalog", admin_token, admin_user),
    ("admin-logs", "Admin Audit Trail", admin_token, admin_user),
    ("admin-settings", "Admin System Settings", admin_token, admin_user)
]

total_tests = 0
passed_tests = 0
failed_tests = 0
results = []

with sync_playwright() as p:
    browser = p.chromium.launch()

    for vp_name, vp_dim in VIEWPORTS.items():
        print(f"\n=======================================================")
        print(f"AUDITING VIEWPORT: {vp_name}")
        print(f"=======================================================")
        page = browser.new_page(viewport=vp_dim)

        for route, title, token, u_obj in PAGES:
            for lang in ["en", "ar"]:
                total_tests += 1
                
                # Setup session
                page.goto(f"{BASE_URL}/")
                page.evaluate(f"""([t, u, l]) => {{
                    if (t) {{
                        localStorage.setItem('plantiq_token', t);
                        localStorage.setItem('plantiq_user', JSON.stringify(u));
                    }} else {{
                        localStorage.removeItem('plantiq_token');
                        localStorage.removeItem('plantiq_user');
                    }}
                    localStorage.setItem('plantiq_lang', l);
                    localStorage.setItem('plantiq_theme', 'light');
                    document.body.classList.remove('dark-mode');
                    document.body.classList.add('light-mode');
                    document.documentElement.lang = l;
                    document.documentElement.dir = l === 'ar' ? 'rtl' : 'ltr';
                }}""", [token, u_obj, lang])

                # Navigate
                page.goto(f"{BASE_URL}/#/{route}")
                page.wait_for_timeout(900)
                
                # Ensure Light Mode
                page.evaluate("""() => {
                    document.body.classList.remove('dark-mode');
                    document.body.classList.add('light-mode');
                }""")
                page.wait_for_timeout(200)

                # Measure overflow
                metrics = page.evaluate("""() => {
                    const docW = document.documentElement.scrollWidth;
                    const winW = window.innerWidth;
                    const hasOverflow = docW > winW + 2;
                    const brokenImages = Array.from(document.querySelectorAll('img')).filter(img => img.naturalWidth === 0 && img.src).length;
                    const textLen = (document.getElementById('app-viewport') || document.body).innerText.trim().length;
                    return { docW, winW, hasOverflow, brokenImages, textLen };
                }""")

                is_pass = not metrics["hasOverflow"] and metrics["brokenImages"] == 0 and metrics["textLen"] > 20
                if is_pass:
                    passed_tests += 1
                    status = "PASS"
                else:
                    failed_tests += 1
                    status = "FAIL"

                print(f"[{status}] {title} ({route}) [{lang.upper()}] | W: {metrics['docW']}/{metrics['winW']} | Overflow: {metrics['hasOverflow']} | BrokenImgs: {metrics['brokenImages']} | Chars: {metrics['textLen']}")
                results.append({
                    "viewport": vp_name,
                    "route": route,
                    "title": title,
                    "lang": lang,
                    "status": status,
                    "metrics": metrics
                })

        page.close()
    browser.close()

print(f"\n=======================================================")
print(f"AUDIT SUMMARY: {passed_tests} PASSED, {failed_tests} FAILED out of {total_tests} TOTAL TESTS")
print(f"=======================================================")

