# -*- coding: utf-8 -*-
import subprocess
import time
import requests
import asyncio
import websockets
import json
import base64
import os

user_data_dir = os.path.abspath('tmp_test_profile2')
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

time.sleep(3.0)

try:
    res = requests.get('http://127.0.0.1:9222/json')
    pages = [p for p in res.json() if p.get('type') == 'page']
    ws_url = pages[0]['webSocketDebuggerUrl']

    async def run_test():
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

            # Wait for App to be ready
            wait_ready = """
            new Promise(resolve => {
              const check = () => {
                if (window.App && window.I18N && document.querySelector('.hero-split-title')) {
                  resolve(true);
                } else {
                  setTimeout(check, 100);
                }
              };
              check();
            })
            """
            await send_cmd('Runtime.evaluate', {'expression': wait_ready, 'awaitPromise': True})

            async def test_language(lang):
                print(f"\n==========================================")
                print(f"       TESTING: {lang.upper()}")
                print(f"==========================================")

                switch_code = f"""
                (() => {{
                  localStorage.setItem('plantiq_lang', '{lang}');
                  localStorage.setItem('plantiq_theme', 'light');
                  document.body.className = 'light-mode';
                  if ('{lang}' === 'ar') {{
                    document.body.classList.add('rtl-mode');
                    document.documentElement.lang = 'ar';
                    document.documentElement.dir = 'rtl';
                  }} else {{
                    document.body.classList.remove('rtl-mode');
                    document.documentElement.lang = 'en';
                    document.documentElement.dir = 'ltr';
                  }}
                  I18N.setLanguage('{lang}');
                  App.renderLanding(document.getElementById('app-viewport'));
                  return 'ok';
                }})()
                """
                await send_cmd('Runtime.evaluate', {'expression': switch_code})
                await asyncio.sleep(1.0)

                measure_code = """
                (() => {
                  const header = document.querySelector('.landing-header');
                  const badge = document.querySelector('.hero-badge-pill-gradient');
                  const title = document.querySelector('.hero-split-title');
                  const showcase = document.querySelector('.showcase-frame');
                  const contentCol = document.querySelector('.hero-split-content');
                  const container = document.querySelector('.hero-split-container');
                  
                  const hRect = header.getBoundingClientRect();
                  const bRect = badge.getBoundingClientRect();
                  const tRect = title.getBoundingClientRect();
                  const sRect = showcase.getBoundingClientRect();
                  const cRect = contentCol.getBoundingClientRect();

                  const isRtl = document.documentElement.dir === 'rtl';
                  
                  // In RTL: content is on the right, showcase is on the left.
                  // Overlap occurs if title's left edge goes into showcase's right edge.
                  // In LTR: content is on the left, showcase is on the right.
                  // Overlap occurs if title's right edge goes into showcase's left edge.
                  let distanceToImage = 0;
                  let hasOverlap = false;
                  
                  if (isRtl) {
                    distanceToImage = tRect.left - sRect.right;
                    hasOverlap = (tRect.left < sRect.right);
                  } else {
                    distanceToImage = sRect.left - tRect.right;
                    hasOverlap = (tRect.right > sRect.left);
                  }

                  // Check number of lines by comparing title height with line-height
                  const computedStyle = window.getComputedStyle(title);
                  const lineHeight = parseFloat(computedStyle.lineHeight);
                  const lineCount = Math.round(tRect.height / lineHeight);

                  return {
                    direction: document.documentElement.dir,
                    spaceAboveBadge: Math.round(bRect.top - hRect.bottom),
                    badgeToTitleGap: Math.round(tRect.top - bRect.bottom),
                    titleText: title.innerText.replace(/\\s+/g, ' ').trim(),
                    titleWidth: Math.round(tRect.width),
                    titleHeight: Math.round(tRect.height),
                    lineCount: lineCount,
                    isSingleLine: (lineCount <= 1),
                    contentColWidth: Math.round(cRect.width),
                    showcaseWidth: Math.round(sRect.width),
                    distanceToImagePx: Math.round(distanceToImage),
                    hasOverlapWithImage: hasOverlap
                  };
                })()
                """
                m_res = await send_cmd('Runtime.evaluate', {'expression': measure_code, 'returnByValue': True})
                metrics = m_res.get('result', {}).get('value', {})
                print(json.dumps(metrics, indent=2, ensure_ascii=False))

                # Screenshot
                shot = await send_cmd('Page.captureScreenshot', {'format': 'png'})
                img_bytes = base64.b64decode(shot['data'])
                fn = f"verified_hero_{lang}.png"
                with open(fn, 'wb') as f:
                    f.write(img_bytes)
                print(f"Captured: {fn} ({len(img_bytes)} bytes)")

                # Copy to brain artifacts
                artifact_path = os.path.join(r"C:\Users\Jazan\.gemini\antigravity\brain\0504ac5b-9f7e-4a63-9482-9491d50bca38", fn)
                with open(artifact_path, 'wb') as f:
                    f.write(img_bytes)

            await test_language('ar')
            await test_language('en')

    asyncio.run(run_test())

finally:
    chrome_proc.terminate()
    chrome_proc.wait()
