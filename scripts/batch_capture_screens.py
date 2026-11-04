# -*- coding: utf-8 -*-
"""
Capture all 28 screenshots of PLANTIQ in English Light Mode via CDP.
"""

import subprocess
import time
import requests
import asyncio
import websockets
import json
import base64
import os

SCREENSHOTS_DIR = os.path.abspath('doc_screenshots')
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)

user_data_dir = os.path.abspath('tmp_chrome_profile')
os.makedirs(user_data_dir, exist_ok=True)

chrome_proc = subprocess.Popen([
    r'C:\Program Files\Google\Chrome\Application\chrome.exe',
    '--headless=new',
    '--remote-debugging-port=9222',
    f'--user-data-dir={user_data_dir}',
    '--window-size=1440,900',
    '--disable-gpu',
    'http://127.0.0.1:5000/#/landing'
])

print("Chrome launched for batch screenshot capture...")
time.sleep(2)

try:
    res = requests.get('http://127.0.0.1:9222/json')
    pages = [p for p in res.json() if p.get('type') == 'page']
    ws_url = pages[0]['webSocketDebuggerUrl']

    async def capture_all():
        async with websockets.connect(ws_url, max_size=100*1024*1024) as ws:
            req_id = 0

            async def send_cmd(method, params=None):
                nonlocal req_id
                req_id += 1
                curr_id = req_id
                payload = {'id': curr_id, 'method': method}
                if params:
                    payload['params'] = params
                await ws.send(json.dumps(payload))
                while True:
                    raw = await ws.recv()
                    data = json.loads(raw)
                    if data.get('id') == curr_id:
                        return data.get('result', {})

            await send_cmd('Page.enable')
            await send_cmd('Runtime.enable')

            # 1. Setup session: Log in as admin, switch to English, set Light Mode
            setup_script = """
            (async () => {
              // Login as admin
              const res = await fetch('/api/auth/login', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ username: 'admin', password: 'Admin@123456' })
              });
              const data = await res.json();
              if (data.token) {
                localStorage.setItem('plantiq_token', data.token);
                localStorage.setItem('plantiq_user', JSON.stringify(data.user));
              }
              localStorage.setItem('plantiq_lang', 'en');
              localStorage.setItem('plantiq_theme', 'light');
              document.body.className = 'light-mode';
              document.documentElement.lang = 'en';
              document.documentElement.dir = 'ltr';
              if (window.I18N) I18N.setLanguage('en');
              if (window.App) {
                App.currentUser = data.user || JSON.parse(localStorage.getItem('plantiq_user'));
                App.renderSidebar();
                App.updateHeaderUser();
              }
              return 'Ready';
            })()
            """
            await send_cmd('Runtime.evaluate', {'expression': setup_script, 'awaitPromise': True})
            await asyncio.sleep(1)

            async def take_shot(filename, scroll_y=0):
                if scroll_y > 0:
                    await send_cmd('Runtime.evaluate', {'expression': f'window.scrollTo(0, {scroll_y})'})
                    await asyncio.sleep(0.6)
                else:
                    await send_cmd('Runtime.evaluate', {'expression': 'window.scrollTo(0, 0)'})
                    await asyncio.sleep(0.4)

                res = await send_cmd('Page.captureScreenshot', {'format': 'png'})
                img_bytes = base64.b64decode(res['data'])
                out_path = os.path.join(SCREENSHOTS_DIR, filename)
                with open(out_path, 'wb') as f:
                    f.write(img_bytes)
                print(f"Captured {filename} ({len(img_bytes)} bytes)")

            # List of captures: (filename, screen, scroll_y, custom_eval)
            screens_to_capture = [
                # Section 1: Public / Auth
                ("01_landing_hero.png", "landing", 0, None),
                ("02_landing_features.png", "landing", 880, None),
                ("03_login.png", "login", 0, None),
                ("04_register.png", "register", 0, None),
                ("05_verify_email.png", "verify-email", 0, None),
                ("06_forgot_password.png", "forgot-password", 0, None),

                # Section 2: Farmer & Farm Operations
                ("07_farmer_dashboard_top.png", "dashboard", 0, None),
                ("08_farmer_dashboard_bottom.png", "dashboard", 560, None),
                ("09_soil_gauges.png", "soil", 0, None),
                ("10_soil_table.png", "soil", 580, None),
                ("11_farmer_devices.png", "devices", 0, None),
                ("12_farmer_alerts.png", "alerts", 0, None),
                ("13_history_trends.png", "history", 0, None),
                ("14_agronomic_reports.png", "reports", 0, None),

                # Section 3: Agronomist & Crop Protection
                ("15_plant_health_diagnostic.png", "plant-health", 0, None),
                ("16_plant_health_history.png", "plant-health", 580, None),
                ("17_pest_sentinel.png", "pest", 0, None),
                ("18_ai_agronomist_chat.png", "ai-chat", 0, None),

                # Section 4: Shared Account Screens
                ("19_user_profile.png", "profile", 0, None),
                ("20_user_settings.png", "settings", 0, None),

                # Section 5: Admin Portal Screens
                ("21_admin_dashboard_top.png", "admin-dashboard", 0, None),
                ("22_admin_dashboard_bottom.png", "admin-dashboard", 450, None),
                ("23_admin_users.png", "admin-users", 0, None),
                ("24_admin_devices.png", "admin-devices", 0, None),
                ("25_admin_sensors.png", "admin-sensors", 0, None),
                ("26_admin_crops_zones.png", "admin-plants", 0, None),
                ("27_admin_audit_logs.png", "admin-logs", 0, None),
                ("28_admin_settings.png", "admin-settings", 0, None)
            ]

            for filename, screen, scroll_y, custom_eval in screens_to_capture:
                # Navigate
                nav_expr = f"""
                (() => {{
                  if (window.App) {{
                    App.navigate('{screen}');
                    if (window.I18N && I18N.currentLang !== 'en') I18N.setLanguage('en');
                    document.body.className = 'light-mode';
                    document.documentElement.lang = 'en';
                    document.documentElement.dir = 'ltr';
                  }}
                }})()
                """
                await send_cmd('Runtime.evaluate', {'expression': nav_expr})
                await asyncio.sleep(0.9)  # Allow API fetch & render to settle
                if custom_eval:
                    await send_cmd('Runtime.evaluate', {'expression': custom_eval})
                    await asyncio.sleep(0.4)
                await take_shot(filename, scroll_y)

            print("\nAll 28 screenshots successfully captured!")

    asyncio.run(capture_all())
finally:
    chrome_proc.terminate()
    chrome_proc.wait()

