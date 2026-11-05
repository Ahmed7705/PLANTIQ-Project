# -*- coding: utf-8 -*-
import subprocess
import time
import requests
import asyncio
import websockets
import json
import base64
import os
import sys

try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

user_data_dir = os.path.abspath('tmp_auth_profile')
os.makedirs(user_data_dir, exist_ok=True)

chrome_proc = subprocess.Popen([
    r'C:\Program Files\Google\Chrome\Application\chrome.exe',
    '--headless=new',
    '--remote-debugging-port=9222',
    f'--user-data-dir={user_data_dir}',
    '--window-size=1440,900',
    '--disable-gpu',
    'about:blank'
])

print("Launching Chrome for Auth Redesign Verification...")
time.sleep(2.5)

try:
    res = requests.get('http://127.0.0.1:9222/json')
    pages = [p for p in res.json() if p.get('type') == 'page']
    ws_url = pages[0]['webSocketDebuggerUrl']

    async def run_auth_tests():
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

            async def capture_screen(route, lang, theme, filename):
                setup_js = f"""
                (() => {{
                  localStorage.setItem('plantiq_lang', '{lang}');
                  localStorage.setItem('plantiq_theme', '{theme}');
                  if ('{theme}' === 'dark') {{
                    document.body.className = 'dark-mode';
                  }} else {{
                    document.body.className = 'light-mode';
                  }}
                  if ('{lang}' === 'ar') {{
                    document.body.classList.add('rtl-mode');
                    document.documentElement.lang = 'ar';
                    document.documentElement.dir = 'rtl';
                  }} else {{
                    document.body.classList.remove('rtl-mode');
                    document.documentElement.lang = 'en';
                    document.documentElement.dir = 'ltr';
                  }}
                  if (window.I18N) I18N.setLanguage('{lang}');
                  if (window.App) {{
                    App.setTheme('{theme}');
                    App.navigate('{route}');
                  }}
                  return 'navigated';
                }})()
                """
                await send_cmd('Runtime.evaluate', {'expression': setup_js})
                await asyncio.sleep(1.2)

                shot = await send_cmd('Page.captureScreenshot', {'format': 'png'})
                img_data = base64.b64decode(shot['data'])
                with open(filename, 'wb') as f:
                    f.write(img_data)
                print(f"Captured {filename} ({len(img_data)} bytes)")

                # Also copy to brain artifacts
                artifact_path = os.path.join(r"C:\Users\Jazan\.gemini\antigravity\brain\0504ac5b-9f7e-4a63-9482-9491d50bca38", filename)
                with open(artifact_path, 'wb') as f:
                    f.write(img_data)

            # Navigate first
            await send_cmd('Page.navigate', {'url': 'http://127.0.0.1:5000/#/login'})
            await asyncio.sleep(2.0)

            # 1. Login Arabic
            await capture_screen('login', 'ar', 'light', 'auth_login_creative_ar.png')
            # 2. Login English
            await capture_screen('login', 'en', 'light', 'auth_login_creative_en.png')
            # 3. Register Arabic
            await capture_screen('register', 'ar', 'light', 'auth_register_creative_ar.png')
            # 4. Register English
            await capture_screen('register', 'en', 'light', 'auth_register_creative_en.png')
            # 5. Login Dark Mode
            await capture_screen('login', 'ar', 'dark', 'auth_login_creative_dark.png')

            print("\nAll creative auth captures completed successfully!")

    asyncio.run(run_auth_tests())

finally:
    chrome_proc.terminate()
    chrome_proc.wait()

