# -*- coding: utf-8 -*-
"""
Verified bilingual test script for PLANTIQ landing hero:
Tests both Arabic (RTL) and English (LTR) in Light Mode,
verifies that:
1. Space above "الجيل القادم من الزراعة الذكية" is reduced cleanly.
2. Title "زراعة أذكى وإنتاجية أعلى مع PlantIQ" is on a SINGLE line on desktop.
3. Title has ZERO overlap with the showcase image (never hidden under images).
"""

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

user_data_dir = os.path.abspath('tmp_verify_profile')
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

print("Launching Chrome...")
time.sleep(2.5)

try:
    res = requests.get('http://127.0.0.1:9222/json')
    pages = [p for p in res.json() if p.get('type') == 'page']
    ws_url = pages[0]['webSocketDebuggerUrl']

    async def verify():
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

            # Navigate to landing
            await send_cmd('Page.navigate', {'url': 'http://127.0.0.1:5000/#/landing'})
            await asyncio.sleep(2.0)

            async def test_for_lang(lang_code):
                print(f"\n=======================================================")
                print(f"       TESTING HERO IN: {lang_code.upper()}")
                print(f"=======================================================")

                init_js = f"""
                (() => {{
                  localStorage.setItem('plantiq_lang', '{lang_code}');
                  localStorage.setItem('plantiq_theme', 'light');
                  document.body.className = 'light-mode';
                  if ('{lang_code}' === 'ar') {{
                    document.body.classList.add('rtl-mode');
                    document.documentElement.lang = 'ar';
                    document.documentElement.dir = 'rtl';
                  }} else {{
                    document.body.classList.remove('rtl-mode');
                    document.documentElement.lang = 'en';
                    document.documentElement.dir = 'ltr';
                  }}
                  if (window.I18N) I18N.setLanguage('{lang_code}');
                  if (window.App) App.navigate('landing');
                  return 'ready';
                }})()
                """
                await send_cmd('Runtime.evaluate', {'expression': init_js})
                await asyncio.sleep(1.2)

                measure_js = """
                (() => {
                  const header = document.querySelector('.landing-header');
                  const badge = document.querySelector('.hero-badge-pill-gradient');
                  const title = document.querySelector('.hero-split-title');
                  const showcase = document.querySelector('.showcase-frame');
                  const contentCol = document.querySelector('.hero-split-content');
                  const container = document.querySelector('.hero-split-container');
                  
                  const hRect = header ? header.getBoundingClientRect() : {};
                  const bRect = badge ? badge.getBoundingClientRect() : {};
                  const tRect = title ? title.getBoundingClientRect() : {};
                  const sRect = showcase ? showcase.getBoundingClientRect() : {};
                  const cRect = contentCol ? contentCol.getBoundingClientRect() : {};

                  const isRtl = document.documentElement.dir === 'rtl';
                  
                  // In RTL: content is on the right, showcase is on the left.
                  // Overlap occurs if title's left edge <= showcase's right edge.
                  // In LTR: content is on the left, showcase is on the right.
                  // Overlap occurs if title's right edge >= showcase's left edge.
                  let distanceToImage = 0;
                  let hasOverlap = false;
                  
                  if (isRtl) {
                    distanceToImage = tRect.left - sRect.right;
                    hasOverlap = (tRect.left < sRect.right);
                  } else {
                    distanceToImage = sRect.left - tRect.right;
                    hasOverlap = (tRect.right > sRect.left);
                  }

                  const computedStyle = window.getComputedStyle(title);
                  const lineHeight = parseFloat(computedStyle.lineHeight) || 30;
                  const lineCount = Math.round(tRect.height / lineHeight);

                  return {
                    lang: document.documentElement.lang,
                    dir: document.documentElement.dir,
                    spaceAboveBadgePx: Math.round(bRect.top - hRect.bottom),
                    badgeText: badge ? badge.innerText.replace(/\\s+/g, ' ').trim() : '',
                    titleText: title ? title.innerText.replace(/\\s+/g, ' ').trim() : '',
                    titleWidthPx: Math.round(tRect.width),
                    titleHeightPx: Math.round(tRect.height),
                    lineCount: lineCount,
                    isSingleLine: (lineCount <= 1),
                    contentColWidthPx: Math.round(cRect.width),
                    showcaseWidthPx: Math.round(sRect.width),
                    distanceToImagePx: Math.round(distanceToImage),
                    hasOverlapWithImage: hasOverlap
                  };
                })()
                """
                res_m = await send_cmd('Runtime.evaluate', {'expression': measure_js, 'returnByValue': True})
                metrics = res_m.get('result', {}).get('value', {})
                print(json.dumps(metrics, indent=2, ensure_ascii=True))

                # Screenshot
                shot = await send_cmd('Page.captureScreenshot', {'format': 'png'})
                img_data = base64.b64decode(shot['data'])
                fn = f"verified_landing_{lang_code}.png"
                with open(fn, 'wb') as f:
                    f.write(img_data)
                print(f"Saved: {fn} ({len(img_data)} bytes)")

                # Copy to brain artifacts
                artifact_path = os.path.join(r"C:\Users\Jazan\.gemini\antigravity\brain\0504ac5b-9f7e-4a63-9482-9491d50bca38", fn)
                with open(artifact_path, 'wb') as f:
                    f.write(img_data)

            # Test Arabic first
            await test_for_lang('ar')

            # Test English second
            await test_for_lang('en')

    asyncio.run(verify())

finally:
    chrome_proc.terminate()
    chrome_proc.wait()
