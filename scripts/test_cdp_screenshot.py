# -*- coding: utf-8 -*-
import subprocess
import time
import requests
import asyncio
import websockets
import json
import base64
import os

# Start Chrome in headless mode with remote debugging port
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

print("Chrome launched, waiting for debugger...")
time.sleep(2)

try:
    res = requests.get('http://127.0.0.1:9222/json')
    pages = res.json()
    print("Debugger response:", len(pages), "pages")
    page_ws = pages[0]['webSocketDebuggerUrl']
    print("WS URL:", page_ws)

    async def test():
        async with websockets.connect(page_ws, max_size=100*1024*1024) as ws:
            # Enable page
            await ws.send(json.dumps({'id': 1, 'method': 'Page.enable'}))
            await ws.recv()
            
            # Wait 1s
            await asyncio.sleep(1)
            
            # Capture screenshot
            await ws.send(json.dumps({'id': 2, 'method': 'Page.captureScreenshot', 'params': {'format': 'png'}}))
            msg = await ws.recv()
            data = json.loads(msg)
            img_b64 = data['result']['data']
            with open('test_cdp_landing.png', 'wb') as f:
                f.write(base64.b64decode(img_b64))
            print("Successfully captured test_cdp_landing.png!")

    asyncio.run(test())
finally:
    chrome_proc.terminate()
    chrome_proc.wait()

