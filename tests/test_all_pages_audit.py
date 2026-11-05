import json
import time
import os
import urllib.request
from playwright.sync_api import sync_playwright

BASE_URL = "http://localhost:5000"
SCREENSHOT_DIR = "/home/kali/Desktop/projects/PLANTIQ Project/artifacts_screenshots/audit"
os.makedirs(SCREENSHOT_DIR, exist_ok=True)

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
print("Authenticating yara (USER)...")
user_token, user_user = get_auth_data("yara", "farmer@plant")

VIEWPORTS = {
    "desktop": {"width": 1440, "height": 900},
    "tablet": {"width": 820, "height": 1180},
    "mobile": {"width": 390, "height": 844}
}

PUBLIC_PAGES = [
    ("landing", "Landing Page"),
    ("login", "Login Page"),
    ("register", "Register Page"),
    ("verify-email", "Verify Email OTP"),
    ("forgot-password", "Forgot Password")
]

USER_PAGES = [
    ("dashboard", "Farmer Dashboard"),
    ("soil", "Soil Monitoring & AI Prescription"),
    ("plant-health", "Plant Health & Leaf AI"),
    ("pest", "Pest Detection & Acoustic Deterrent"),
    ("devices", "Device Registry"),
    ("alerts", "Alerts Center"),
    ("history", "Historical Logs"),
    ("reports", "Agronomic Reports & Export"),
    ("ai-chat", "Virtual Agronomist Chat"),
    ("profile", "User Profile"),
    ("settings", "User Settings")
]

ADMIN_PAGES = [
    ("admin-dashboard", "Admin Dashboard"),
    ("admin-users", "Admin Users Management"),
    ("admin-devices", "Admin Devices Registry"),
    ("admin-sensors", "Admin Sensors Calibration"),
    ("admin-plants", "Admin Plants Library"),
    ("admin-logs", "Admin Audit Trail"),
    ("admin-settings", "Admin System Settings")
]

audit_results = []

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    
    for vp_name, vp_size in VIEWPORTS.items():
        print(f"\n==========================================")
        print(f"AUDITING VIEWPORT: {vp_name.upper()} ({vp_size['width']}x{vp_size['height']})")
        print(f"==========================================")
        
        context = browser.new_context(
            viewport=vp_size,
            user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15" if vp_name == "mobile" else "Mozilla/5.0 (X11; Linux x86_64)"
        )
        page = context.new_page()
        
        console_errors = []
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda err: console_errors.append(str(err)))

        def test_page(route, title, token=None, user_obj=None, lang="en"):
            # Prepare session directly before navigation
            page.goto(f"{BASE_URL}/")
            page.evaluate("""([t, u, l]) => {
                if (t) {
                    localStorage.setItem('plantiq_token', t);
                    localStorage.setItem('plantiq_user', JSON.stringify(u));
                } else {
                    localStorage.removeItem('plantiq_token');
                    localStorage.removeItem('plantiq_user');
                }
                localStorage.setItem('plantiq_lang', l);
                localStorage.setItem('plantiq_theme', 'light');
                document.body.classList.remove('dark-mode');
                document.body.classList.add('light-mode');
                document.documentElement.lang = l;
                document.documentElement.dir = l === 'ar' ? 'rtl' : 'ltr';
            }""", [token, user_obj, lang])
            
            # Clear recorded console errors before loading target page
            console_errors.clear()
            
            # Navigate to the exact screen
            page.goto(f"{BASE_URL}/#/{route}")
            page.wait_for_timeout(1000) # Wait for network API data & render
            page.evaluate("""() => {
                document.body.classList.remove('dark-mode');
                document.body.classList.add('light-mode');
            }""")
            page.wait_for_timeout(300)
            
            # Check horizontal overflow (Responsiveness)
            overflow_info = page.evaluate("""() => {
                const docWidth = document.documentElement.scrollWidth;
                const winWidth = window.innerWidth;
                const bodyWidth = document.body.scrollWidth;
                const hasHScroll = docWidth > winWidth + 2;
                return { docWidth, winWidth, bodyWidth, hasHScroll };
            }""")
            
            # Check functional rendering
            func_check = page.evaluate("""() => {
                const app = document.getElementById('app-viewport');
                const textLen = app ? app.innerText.trim().length : 0;
                const cards = document.querySelectorAll('.card, .stat-card, .table-container, .grid, .form-card, .chart-card').length;
                const buttons = document.querySelectorAll('button:not([disabled])').length;
                const inputs = document.querySelectorAll('input, select, textarea').length;
                const tables = document.querySelectorAll('table').length;
                return { textLen, cards, buttons, inputs, tables };
            }""")
            
            # Filter genuine JS errors vs expected 401 on public pages if any
            real_errors = [e for e in console_errors if "401" not in e and "favicon" not in e]
            
            # Take screenshot
            sc_path = f"{SCREENSHOT_DIR}/{vp_name}_{route}_{lang}.png"
            page.screenshot(path=sc_path, full_page=False)
            
            status = "PASS" if not overflow_info["hasHScroll"] and func_check["textLen"] > 10 and len(real_errors) == 0 else "FAIL"
            
            res = {
                "route": route,
                "title": title,
                "viewport": vp_name,
                "lang": lang,
                "status": status,
                "overflow": overflow_info["hasHScroll"],
                "docWidth": overflow_info["docWidth"],
                "winWidth": overflow_info["winWidth"],
                "textLen": func_check["textLen"],
                "cards": func_check["cards"],
                "buttons": func_check["buttons"],
                "inputs": func_check["inputs"],
                "tables": func_check["tables"],
                "errors": real_errors,
                "screenshot": sc_path
            }
            audit_results.append(res)
            
            print(f"[{status}] {title} (#{route}) | Width: {overflow_info['docWidth']}/{overflow_info['winWidth']} | Overflow: {overflow_info['hasHScroll']} | Text: {func_check['textLen']} chars | Btns: {func_check['buttons']} | Errors: {len(real_errors)}")
            if real_errors:
                print(f"   Errors: {real_errors[:2]}")

        # A. Public pages
        for route, title in PUBLIC_PAGES:
            test_page(route, title, None, None, "en")
            if vp_name in ("mobile", "tablet"):
                test_page(route, title, None, None, "ar")

        # B. User pages
        for route, title in USER_PAGES:
            test_page(route, title, user_token, user_user, "en")
            if vp_name in ("mobile", "tablet"):
                test_page(route, title, user_token, user_user, "ar")

        # C. Admin pages
        for route, title in ADMIN_PAGES:
            test_page(route, title, admin_token, admin_user, "en")
            if vp_name in ("mobile", "tablet"):
                test_page(route, title, admin_token, admin_user, "ar")

        context.close()
    browser.close()

# Save complete audit report
with open("/home/kali/Desktop/projects/PLANTIQ Project/artifacts_screenshots/audit/audit_summary.json", "w") as f:
    json.dump(audit_results, f, indent=2)

passed_count = sum(1 for r in audit_results if r["status"] == "PASS")
failed_count = sum(1 for r in audit_results if r["status"] == "FAIL")

print(f"\n==========================================")
print(f"FINAL AUDIT RESULT: {passed_count} PASSED, {failed_count} FAILED out of {len(audit_results)} total page tests.")
print(f"==========================================")
