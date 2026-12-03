import hashlib
import json
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import Request, urlopen
from playwright.sync_api import sync_playwright

site = 'https://tracuuhoadon.top'
dist = Path('.cloudflare-pages-dist')
rev = '20261203-sidebar1'
root_web = re.search(r'web/web\.js\?v=[a-zA-Z0-9._-]+', (dist/'index.html').read_text()).group()
static = {
    '/sw.js': 'sw.js',
    '/lite/sw.js': 'lite/sw.js',
    **{f'/{asset}?v={rev}': asset for asset in (
        'web/web.js', 'mst-share-v1.js', 'web/premium-shell-v2.js',
        'web/pricing-native-v12.js', 'web/sidebar-pricing-v14.css',
        'customer.js', 'tendoo365-checkout-v126.js', 'web/account-packages-v1.css',
    )},
    f'/{root_web}': 'web/web.js',
}
html = {
    '/': [root_web, f'premium-shell-v2.js?v={rev}', 'name="at-sidebar-section"'],
    '/lite/': [f'web/web.js?v={rev}', f'premium-shell-v2.js?v={rev}', 'name="at-sidebar-section"'],
    '/signin/': ['signin-auth-v1.js?v=20261203-login-settings2', 'id="webLoginSubmit"'],
    '/web/account-embedded': [f'mst-share-v1.js?v={rev}', f'account-packages-v1.css?v={rev}', 'id="autotaxSharePanel"'],
}

def fetch(path):
    with urlopen(Request(site+path,headers={'User-Agent':'Mozilla/5.0','Cache-Control':'no-cache'}),timeout=14) as response:
        data=response.read()
        if path in static:
            matched=data==(dist/static[path]).read_bytes()
        else:
            matched=all(marker.encode() in data for marker in html[path])
        return {'path':path,'status':response.status,'match':matched,'sha256':hashlib.sha256(data).hexdigest()}

with ThreadPoolExecutor(max_workers=6) as pool:
    checks=list(pool.map(fetch,[*static,*html]))
for check in checks:
    print(json.dumps(check),flush=True)
assert all(result['status']==200 and result['match'] for result in checks)

with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,chromium_sandbox=True)
    for name, options, path in (
        ('Desktop Chrome', {'viewport':{'width':1440,'height':900}}, '/'),
        ('Pixel 7 emulation', p.devices['Pixel 7'], '/lite/'),
    ):
        context=browser.new_context(**options)
        page=context.new_page()
        page.goto(site+path,wait_until='domcontentloaded',timeout=17000)
        button=page.locator('#webLoginSubmit')
        button.wait_for(state='visible',timeout=12000)
        assert '/signin/' in page.url and button.is_enabled()
        assert 'Đăng nhập chưa hoàn tất' not in page.locator('#webLoginStatus').text_content()
        print(json.dumps({'device':name,'guest_login_button':'PASS','credentials_used':False}),flush=True)
        context.close()
    browser.close()
