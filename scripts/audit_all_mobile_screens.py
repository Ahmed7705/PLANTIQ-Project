# -*- coding: utf-8 -*-
import subprocess, time, requests, websockets, json, asyncio, os, sys
sys.stdout.reconfigure(encoding='utf-8')

user_data = os.path.abspath('tmp_mobile_audit_prof')
os.makedirs('tmp_mobile_audit', exist_ok=True)
chrome = subprocess.Popen([
    r'C:\Program Files\Google\Chrome\Application\chrome.exe',
    '--headless=new',
    '--remote-debugging-port=9228',
    f'--user-data-dir={user_data}',
    '--window-size=390,844',
    '--disable-gpu',
    'about:blank'
])
time.sleep(2)

async def test():
    try:
        pages = requests.get('http://127.0.0.1:9228/json').json()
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

            # Login to get admin token for authenticated screens
            auth_res = requests.post('http://127.0.0.1:5000/api/auth/login', json={'username': 'kali', 'password': 'sss@admin'}).json()
            admin_token = auth_res.get('token')
            admin_user = auth_res.get('user')

            screens = [
                'landing', 'about', 'login', 'register', 'forgot-password', 'verify-email',
                'dashboard', 'soil', 'devices', 'alerts', 'plant-health', 'pest', 'ai-chat', 'history', 'reports', 'profile', 'admin-dashboard'
            ]
            
            for lang in ['ar', 'en']:
                print(f'\n=================== AUDITING LANG: {lang} ===================')
                for s in screens:
                    await send('Page.navigate', {'url': f'http://127.0.0.1:5000/#/{s}'})
                    await asyncio.sleep(1.2)
                    
                    # Setup user and dismiss preloader
                    setup_js = f'''(() => {{
                        const p = document.getElementById('app-preloader');
                        if (p) {{ p.style.display = 'none'; p.remove(); }}
                        if ('{s}' !== 'landing' && '{s}' !== 'about' && !'{s}'.startsWith('login') && !'{s}'.startsWith('register') && !'{s}'.startsWith('forgot') && !'{s}'.startsWith('verify')) {{
                            localStorage.setItem('plantiq_token', '{admin_token}');
                            localStorage.setItem('plantiq_user', JSON.stringify({json.dumps(admin_user)}));
                            if (window.App) App.currentUser = {json.dumps(admin_user)};
                        }}
                        if (window.I18N) I18N.setLanguage('{lang}');
                        if (window.App && App.currentRoute !== '{s}') App.navigate('{s}');
                    }})()'''
                    await send('Runtime.evaluate', {'expression': setup_js})
                    await asyncio.sleep(0.8)
                    
                    eval_js = '''(() => {
                        const winW = window.innerWidth;
                        const docW = document.documentElement.scrollWidth;
                        const overs = [];
                        document.querySelectorAll('*').forEach(el => {
                            const r = el.getBoundingClientRect();
                            if (r.right > winW + 2 || r.left < -2 || r.width > winW + 2) {
                                overs.push({
                                    tag: el.tagName,
                                    cls: (el.className || '').toString().slice(0, 40),
                                    id: el.id,
                                    w: Math.round(r.width),
                                    l: Math.round(r.left),
                                    r: Math.round(r.right)
                                });
                            }
                        });
                        return {
                            overflowX: docW - winW,
                            badCount: overs.length,
                            topBad: overs.slice(0, 4)
                        };
                    })()'''
                    res = await send('Runtime.evaluate', {'expression': eval_js, 'returnByValue': True})
                    val = res.get('result', {}).get('value', {})
                    overflow = val.get('overflowX', 0)
                    bad_cnt = val.get('badCount', 0)
                    status_icon = '✅ 0px' if overflow <= 0 and bad_cnt == 0 else f'❌ OVERFLOW: {overflow}px ({bad_cnt} bad elements)'
                    print(f'{s:18} [{lang}]: {status_icon}')
                    if bad_cnt > 0:
                        for b in val.get('topBad', []):
                            print(f'   -> {b["tag"]}.{b["cls"]} (w={b["w"]}, l={b["l"]}, r={b["r"]})')
    finally:
        chrome.terminate()

asyncio.run(test())
