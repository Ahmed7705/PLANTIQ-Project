# -*- coding: utf-8 -*-
import subprocess
import time
import requests
import asyncio
import websockets
import json
import base64
import os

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

time.sleep(2)

try:
    res = requests.get('http://127.0.0.1:9222/json')
    pages = [p for p in res.json() if p.get('type') == 'page']
    ws_url = pages[0]['webSocketDebuggerUrl']

    async def run_cdp():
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
            
            # Wait 1.5s for page to render
            await asyncio.sleep(1.5)

            # Capture screenshot
            res = await send_cmd('Page.captureScreenshot', {'format': 'png'})
            img_bytes = base64.b64decode(res['data'])
            with open('test_cdp_success.png', 'wb') as f:
                f.write(img_bytes)
            print("Successfully captured test_cdp_success.png, size:", len(img_bytes))

    asyncio.run(run_cdp())
finally:
    chrome_proc.terminate()
    chrome_proc.wait()

