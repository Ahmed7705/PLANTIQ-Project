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

output_dir = r"C:\Users\Jazan\.gemini\antigravity\brain\0504ac5b-9f7e-4a63-9482-9491d50bca38"
os.makedirs(output_dir, exist_ok=True)
doc_dir = os.path.abspath("doc_screenshots")
os.makedirs(doc_dir, exist_ok=True)

user_data_dir = os.path.abspath("tmp_verify_profile")
os.makedirs(user_data_dir, exist_ok=True)

chrome_proc = subprocess.Popen([
    r'C:\Program Files\Google\Chrome\Application\chrome.exe',
    '--headless=new',
    '--remote-debugging-port=9223',
    f'--user-data-dir={user_data_dir}',
    '--window-size=1280,800',
    '--disable-gpu',
    'about:blank'
])

print("Launched Chrome on port 9223")
time.sleep(2)

async def run_verification():
    try:
        ver_resp = requests.get('http://127.0.0.1:9223/json').json()
        pages = [p for p in ver_resp if p.get('type') == 'page']
        ws_url = pages[0]['webSocketDebuggerUrl']
    except Exception as e:
        print("Failed to get websocket url:", e)
        return

    async with websockets.connect(ws_url, max_size=100*1024*1024) as ws:
        msg_id = 0
        async def send(method, params=None):
            nonlocal msg_id
            msg_id += 1
            payload = {"id": msg_id, "method": method}
            if params:
                payload["params"] = params
            await ws.send(json.dumps(payload))
            while True:
                resp = json.loads(await ws.recv())
                if resp.get("id") == msg_id:
                    return resp.get("result", {})

        await send("Page.enable")
        await send("DOM.enable")
        await send("Runtime.enable")

        targets = [
            ("login_ar", "http://127.0.0.1:5000/?v=v35#/login", "ar", "auth_login_verified_ar.png", "03_login.png"),
            ("login_en", "http://127.0.0.1:5000/?v=v35#/login", "en", "auth_login_verified_en.png", None),
            ("register_ar", "http://127.0.0.1:5000/?v=v35#/register", "ar", "auth_register_verified_ar.png", "04_register.png"),
            ("register_en", "http://127.0.0.1:5000/?v=v35#/register", "en", "auth_register_verified_en.png", None),
            ("forgot_ar", "http://127.0.0.1:5000/?v=v35#/forgot-password", "ar", "auth_forgot_verified_ar.png", "05_forgot_password.png"),
            ("forgot_en", "http://127.0.0.1:5000/?v=v35#/forgot-password", "en", "auth_forgot_verified_en.png", None),
            ("landing_ar", "http://127.0.0.1:5000/?v=v35#/landing", "ar", "landing_verified_ar_1280.png", "01_landing.png"),
            ("landing_en", "http://127.0.0.1:5000/?v=v35#/landing", "en", "landing_verified_en_1280.png", None),
            ("about_ar", "http://127.0.0.1:5000/?v=v35#/about", "ar", "about_verified_ar.png", "13_about.png"),
        ]

        for name, url, lang, out_name, doc_name in targets:
            print(f"Navigating to {name} ({url}) with lang={lang}...")
            await send("Page.navigate", {"url": url})
            await asyncio.sleep(1.8)

            # Dismiss preloader immediately if present so page content is captured
            dismiss_js = """
            (() => {
                const p = document.getElementById('app-preloader');
                if (p) {
                    p.style.display = 'none';
                    p.remove();
                }
            })()
            """
            await send("Runtime.evaluate", {"expression": dismiss_js})
            await asyncio.sleep(0.6)

            # Set language if needed
            if lang == "ar":
                eval_script = """
                if (typeof I18N !== 'undefined' && I18N.currentLang !== 'ar') {
                    I18N.setLanguage('ar');
                }
                """
            else:
                eval_script = """
                if (typeof I18N !== 'undefined' && I18N.currentLang !== 'en') {
                    I18N.setLanguage('en');
                }
                """
            await send("Runtime.evaluate", {"expression": eval_script})
            await asyncio.sleep(0.8)

            # If landing_ar, measure hero title and image positions
            if name == "landing_ar":
                measure_js = """
                (() => {
                    const title = document.querySelector('.hero-split-title');
                    const img = document.querySelector('.showcase-frame');
                    if (!title || !img) return { error: 'Not found' };
                    const tRect = title.getBoundingClientRect();
                    const iRect = img.getBoundingClientRect();
                    return {
                        titleRect: { left: tRect.left, right: tRect.right, top: tRect.top, bottom: tRect.bottom, width: tRect.width },
                        imgRect: { left: iRect.left, right: iRect.right, top: iRect.top, bottom: iRect.bottom, width: iRect.width },
                        gapBetween: iRect.left > tRect.right ? (iRect.left - tRect.right) : (tRect.left - iRect.right),
                        isOverlapping: !(tRect.right < iRect.left || tRect.left > iRect.right || tRect.bottom < iRect.top || tRect.top > iRect.bottom)
                    };
                })()
                """
                res = await send("Runtime.evaluate", {"expression": measure_js, "returnByValue": True})
                print("Landing title overlap check:", json.dumps(res.get("value", {}), ensure_ascii=True))

            # Capture screenshot
            ss = await send("Page.captureScreenshot", {"format": "png"})
            bdata = base64.b64decode(ss["data"])

            dest_path = os.path.join(output_dir, out_name)
            with open(dest_path, "wb") as f:
                f.write(bdata)
            print(f"Saved: {dest_path}")

            if doc_name:
                doc_path = os.path.join(doc_dir, doc_name)
                with open(doc_path, "wb") as f:
                    f.write(bdata)
                print(f"Copied to doc: {doc_path}")

try:
    asyncio.run(run_verification())
finally:
    chrome_proc.terminate()
    print("Terminated Chrome")
