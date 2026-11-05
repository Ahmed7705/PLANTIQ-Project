# -*- coding: utf-8 -*-
"""
Bulletproof batch screenshot capture for all 28 PLANTIQ screens.
Waits dynamically for every screen to finish loading all API data,
ensures Light Mode, English language, populated tables, and clean captures.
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

print("Launching Chrome for bulletproof capture...")
time.sleep(2.5)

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

            # Wait helper that ensures loading spinner is gone
            wait_for_load_script = """
            new Promise(resolve => {
              let attempts = 0;
              const check = () => {
                attempts++;
                const vp = document.getElementById('app-viewport');
                const text = vp ? vp.innerText : '';
                const isLoading = text.includes('Loading data') || text.includes('Loading...');
                if (!isLoading || attempts > 40) {
                  setTimeout(resolve, 600); // Allow charts/gauges/DOM to paint
                } else {
                  setTimeout(check, 100);
                }
              };
              check();
            })
            """

            async def take_shot(filename, scroll_y=0):
                if scroll_y > 0:
                    await send_cmd('Runtime.evaluate', {'expression': f'window.scrollTo(0, {scroll_y})'})
                    await asyncio.sleep(0.5)
                else:
                    await send_cmd('Runtime.evaluate', {'expression': 'window.scrollTo(0, 0)'})
                    await asyncio.sleep(0.4)

                res = await send_cmd('Page.captureScreenshot', {'format': 'png'})
                img_bytes = base64.b64decode(res['data'])
                out_path = os.path.join(SCREENSHOTS_DIR, filename)
                with open(out_path, 'wb') as f:
                    f.write(img_bytes)
                print(f"Captured {filename} ({len(img_bytes)} bytes)")

            # List of captures
            screens = [
                # Section 1: Public / Auth
                ("01_landing_hero.png", "landing", 0),
                ("02_landing_features.png", "landing", 880),
                ("03_login.png", "login", 0),
                ("04_register.png", "register", 0),
                ("05_verify_email.png", "verify-email", 0),
                ("06_forgot_password.png", "forgot-password", 0),

                # Section 2: Farmer & Farm Operations
                ("07_farmer_dashboard_top.png", "dashboard", 0),
                ("08_farmer_dashboard_bottom.png", "dashboard", 500),
                ("09_soil_gauges.png", "soil", 0),
                ("10_soil_table.png", "soil", 520),
                ("11_farmer_devices.png", "devices", 0),
                ("12_farmer_alerts.png", "alerts", 0),
                ("13_history_trends.png", "history", 0),
                ("14_agronomic_reports.png", "reports", 0),

                # Section 3: Agronomist & Crop Protection
                ("15_plant_health_diagnostic.png", "plant-health", 0),
                ("16_plant_health_history.png", "plant-health", 520),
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
                ("28_admin_settings.png", "admin-settings", 0),
                ("29_about_project_prototype.png", "about", 0)
            ]

            for filename, screen, scroll_y in screens:
                # 1. Navigate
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
                
                # 2. Wait dynamically for data loading to complete
                await send_cmd('Runtime.evaluate', {'expression': wait_for_load_script, 'awaitPromise': True})
                
                # 3. Take screenshot
                await take_shot(filename, scroll_y)

            print("\nSuccessfully finished bulletproof recapture!")

    asyncio.run(capture_all())
finally:
    chrome_proc.terminate()
    chrome_proc.wait()

