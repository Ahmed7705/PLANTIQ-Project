import subprocess
import time
import requests
import json
import websockets
import asyncio
import os

user_data_dir = os.path.abspath('tmp_debug_prof3')
os.makedirs(user_data_dir, exist_ok=True)
p = subprocess.Popen([
    r'C:\Program Files\Google\Chrome\Application\chrome.exe',
    '--headless=new',
    '--remote-debugging-port=9226',
    f'--user-data-dir={user_data_dir}',
    '--window-size=1280,800',
    '--disable-gpu',
    'about:blank'
])
time.sleep(2)

async def check():
    r = requests.get('http://127.0.0.1:9226/json').json()
    ws_url = [x for x in r if x.get('type')=='page'][0]['webSocketDebuggerUrl']
    async with websockets.connect(ws_url) as ws:
        msg_id = 0
        async def send(method, params=None):
            nonlocal msg_id
            msg_id += 1
            payload = {'id': msg_id, 'method': method}
            if params: payload['params'] = params
            await ws.send(json.dumps(payload))
            while True:
                d = json.loads(await ws.recv())
                if d.get('id') == msg_id: return d.get('result', {})

        await send('Page.enable')
        await send('Runtime.enable')

        errors = []
        async def listen_errors():
            while True:
                raw = await ws.recv()
                d = json.loads(raw)
                if d.get('method') == 'Runtime.exceptionThrown':
                    errors.append(d['params'])

        listen_task = asyncio.create_task(listen_errors())

        await send('Page.navigate', {'url': 'http://127.0.0.1:5000/?v=v35#/login'})
        await asyncio.sleep(2.5)

        listen_task.cancel()
        print('ERRORS:', json.dumps(errors, ensure_ascii=True))

        eval_res = await send('Runtime.evaluate', {
            'expression': 'document.getElementById("app-viewport").innerHTML'
        })
        print('VIEWPORT HTML:', eval_res.get('result', {}).get('value'))

asyncio.run(check())
p.terminate()
