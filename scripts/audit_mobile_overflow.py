# -*- coding: utf-8 -*-
import subprocess, time, requests, websockets, json, asyncio, os, sys
sys.stdout.reconfigure(encoding='utf-8')

user_data = os.path.abspath('tmp_mobile_audit_prof')
os.makedirs('tmp_mobile_audit', exist_ok=True)
chrome = subprocess.Popen([
    r'C:\Program Files\Google\Chrome\Application\chrome.exe',
    '--headless=new',
    '--remote-debugging-port=9226',
    f'--user-data-dir={user_data}',
    '--window-size=390,844',
    '--disable-gpu',
    'about:blank'
])
time.sleep(2)

async def test():
    try:
        pages = requests.get('http://127.0.0.1:9226/json').json()
        ws_url = [p for p in pages if p['type'] == 'page'][0]['webSocketDebuggerUrl']
        async with websockets.connect(ws_url, max_size=50*1024*1024) as ws:
            mid = 0
            async def send(m, p=None):
                nonlocal mid
                mid += 1
                await ws.send(json.dumps({'id': mid, 'method': m, 'params': p or {}}))
                while True:
                    r = json.loads(await ws.recv())
                    if r.get('id') == mid: return r.get('result', {})
            
            await send('Page.enable')
            await send('Runtime.enable')
            await send('Emulation.setDeviceMetricsOverride', {
                'width': 390,
                'height': 844,
                'deviceScaleFactor': 2,
                'mobile': True
            })
            
            for lang in ['ar', 'en']:
                print(f'\n=== TESTING LANG: {lang} ===')
                await send('Page.navigate', {'url': 'http://127.0.0.1:5000/#/landing'})
                await asyncio.sleep(1.5)
                await send('Runtime.evaluate', {
                    'expression': f'''(() => {{
                        const p = document.getElementById('app-preloader');
                        if (p) {{ p.style.display = 'none'; p.remove(); }}
                        if (window.I18N) I18N.setLanguage('{lang}');
                    }})()'''
                })
                await asyncio.sleep(0.8)
                
                res = await send('Runtime.evaluate', {
                    'expression': '''(() => {
                        const winW = window.innerWidth;
                        const docW = document.documentElement.scrollWidth;
                        const overs = [];
                        document.querySelectorAll('*').forEach(el => {
                            const r = el.getBoundingClientRect();
                            if (r.right > winW + 1 || r.width > winW + 1 || r.left < -1) {
                                overs.push({
                                    tag: el.tagName,
                                    cls: (el.className || '').toString().slice(0, 50),
                                    id: el.id,
                                    left: Math.round(r.left),
                                    right: Math.round(r.right),
                                    width: Math.round(r.width),
                                    text: (el.innerText || '').slice(0, 30).replace(/\\n/g, ' ')
                                });
                            }
                        });
                        return {
                            winW: winW, docW: docW,
                            overflowX: docW - winW,
                            count: overs.length,
                            elements: overs
                        };
                    })()''',
                    'returnByValue': True
                })
                val = res.get('result', {}).get('value', {})
                print(f'OverflowX: {val.get("overflowX")}, Bad elements count: {val.get("count")}')
                for item in val.get('elements', [])[:25]:
                    print(f"  {item['tag']} (cls='{item['cls']}', id='{item['id']}'): left={item['left']}, right={item['right']}, width={item['width']} | text='{item['text']}'")
    finally:
        chrome.terminate()

asyncio.run(test())
