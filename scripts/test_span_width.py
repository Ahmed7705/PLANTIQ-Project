# -*- coding: utf-8 -*-
import subprocess, time, requests, asyncio, websockets, json, os

user_data_dir = os.path.abspath('tmp_span_check')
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

time.sleep(2.5)

try:
    res = requests.get('http://127.0.0.1:9222/json')
    pages = [p for p in res.json() if p.get('type') == 'page']
    ws_url = pages[0]['webSocketDebuggerUrl']

    async def inspect_spans():
        async with websockets.connect(ws_url) as ws:
            req_id = 0
            async def send(method, params=None):
                nonlocal req_id
                req_id += 1
                payload = {'id': req_id, 'method': method}
                if params: payload['params'] = params
                await ws.send(json.dumps(payload))
                while True:
                    data = json.loads(await ws.recv())
                    if data.get('id') == req_id: return data.get('result', {})

            await send('Runtime.enable')

            test_js = """
            (() => {
              const title = document.querySelector('.hero-split-title');
              const spans = title.querySelectorAll('span');
              return {
                titleWidth: title.getBoundingClientRect().width,
                titleHeight: title.getBoundingClientRect().height,
                span1: { text: spans[0]?.innerText, width: spans[0]?.getBoundingClientRect().width },
                span2: { text: spans[1]?.innerText, width: spans[1]?.getBoundingClientRect().width }
              };
            })()
            """
            r = await send('Runtime.evaluate', {'expression': test_js, 'returnByValue': True})
            print(json.dumps(r.get('result', {}).get('value', {}), indent=2))

    asyncio.run(inspect_spans())
finally:
    chrome_proc.terminate()

