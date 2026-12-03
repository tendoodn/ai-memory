"""Chromium UI against the original Add-on files and isolated Chrome API mocks."""
import json
import re
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

source = Path(sys.argv[1]).resolve()
output = Path(sys.argv[2]).resolve()
html = (source/'index.html').read_text()
scripts = {'addon-theme.js','floating-bootstrap.js','brand-contrast-v126.js'}
html = re.sub(r'<script\b[^>]*>[\s\S]*?</script>', lambda m: m[0] if any(name in m[0] for name in scripts) else '', html)
panel = (source/'panel.js').read_text()
mini_handler = panel[panel.index("const hideButton=$('hideSidepanel')"):panel.index('async function enableFloatingWindow')]
html = html.replace('</body>',"""<script>
document.body.classList.remove('autotax-account-signed-out');
for(const id of ['lic-account-quick-actions','lic-logout','lic-renew-now','lic-manage-account'])document.getElementById(id).hidden=false;
document.getElementById('lic-auth').hidden=true;
document.getElementById('openDateRange').textContent='01/12 – 03/12';
if(document.body.classList.contains('autotax-floating-mode'))document.body.dataset.autotaxRestore='complete';
const $=id=>document.getElementById(id);
"""+mini_handler+"""</script></body>""")
mini = """<!doctype html><link rel="stylesheet" href="/hddt-mini.css"><link rel="stylesheet" href="/web/interactive-hover-v1.css">
<body style="background:#fff">
<div class="ant-tabs-tabpane"><div><div class="ant-select">30</div><div><button>Chi tiết</button></div><div></div><div></div><div><button>XML</button></div></div><table><tbody class="ant-table-tbody"><tr data-row-key="fixture-one"><td>Hóa đơn giả lập</td></tr></tbody></table></div>
<script>
addEventListener('message', e=>{if(e.data?.type==='AT_MINI_PROFILE_REQUEST')postMessage({type:'AT_MINI_PROFILE',mst:'0000000001'},location.origin)});
</script><script src="/hddt-mini-content.js"></script></body>"""
host = '<!doctype html><script src="/floating-host.js"></script><body>Fixture</body>'
mock = """
const runtimeListeners=new Set(), themeListeners=new Set();
const themeKey='autotax_addon_ui_theme_v1301';
Object.assign(chrome,{
 runtime:{
  getURL:path=>new URL('/'+path,location.origin).href,
  getManifest:()=>({name:'AutoTax'}),
  onMessage:{addListener:f=>runtimeListeners.add(f),removeListener:f=>runtimeListeners.delete(f)},
  sendMessage:async m=>({ok:true,allowed:m.type==='autotax-mini-access'}),
 },
 storage:{
  local:{get:async k=>({[k]:localStorage.getItem(k)}),set:async values=>{
   for(const [key,newValue] of Object.entries(values)){localStorage.setItem(key,newValue);for(const f of themeListeners)f({[key]:{newValue}},'local');}
  }},
  session:{get:async k=>({[k]:{enabled:true,windowId:1}})},
  onChanged:{addListener:f=>themeListeners.add(f),removeListener:f=>themeListeners.delete(f)},
 },
 sidePanel:{open:async ()=>{}}
});
addEventListener('storage',e=>{for(const f of themeListeners)f({[e.key]:{newValue:e.newValue}},'local');});
window.fixtureHide=()=>{for(const f of runtimeListeners)f({type:'autotax-floating-hide'});};
const attach=Element.prototype.attachShadow;
Element.prototype.attachShadow=function(options){
 const shadow=attach.call(this,options);
 if(this.id==='autotax-floating-host-v12425')window.fixtureFloating=shadow;
 return shadow;
};
"""
class Server(SimpleHTTPRequestHandler):
    def __init__(self,*args): super().__init__(*args,directory=str(source))
    def log_message(self,*args): pass
    def do_GET(self):
        body={'/index.html':html,'/fixture-host':host,'/fixture-mini':mini}.get(urlsplit(self.path).path)
        if body is None: return super().do_GET()
        self.send_response(200)
        self.send_header('Content-Type','text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(body.encode())

server=ThreadingHTTPServer(('127.0.0.1',0),Server)
Thread(target=server.serve_forever,daemon=True).start()
origin=f'http://localhost:{server.server_port}'
results=[]
def check(name,test):
    try:
        test()
        results.append(True)
        print('PASS',name,flush=True)
    except Exception as error:
        results.append(False)
        print('FAIL',name,str(error)[:550],flush=True)

def requires(value):
    assert value,value

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,chromium_sandbox=True)
    print(browser.version,source,flush=True)
    ctx=browser.new_context(viewport={'width':360,'height':690},color_scheme='dark')
    ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith(origin+'/') else r.abort())
    ctx.add_init_script(mock)
    page=ctx.new_page()
    page.set_default_timeout(3500)
    errors=[]
    page.on('pageerror',lambda error:errors.append(str(error)))
    page.goto(origin+'/index.html')
    switch=page.get_by_role('switch',name='Chế độ tối')
    def header_light():
        requires(page.locator('header.topbar').is_visible())
        requires(page.locator('img.autotax-wordmark').evaluate("""e=>e.complete&&e.naturalWidth>0&&e.src.endsWith('light-v13.png')"""))
        requires(page.locator('#autotaxHeaderFloating').is_visible())
        bounds=page.locator('#reconnect').bounding_box()
        requires(bounds['x']>=0 and bounds['x']+bounds['width']<=360)
        page.screenshot(path=str(output/'addon-light.png'))
    check('side panel header V13 and responsive actions',header_light)
    def dark():
        switch.click()
        page.wait_for_function("document.documentElement.dataset.autotaxAddonTheme==='dark'&&document.querySelector('img.autotax-wordmark').src.endsWith('dark-v13.png')")
        requires(switch.get_attribute('aria-checked')=='true')
        page.wait_for_function("Number(getComputedStyle(document.querySelector('.u447-ngt')).opacity)===1")
        requires(page.locator('.history-card').evaluate("e=>getComputedStyle(e).backgroundColor")=='rgb(27, 30, 38)')
        requires(page.locator('.u447-cl g').first.evaluate("e=>getComputedStyle(e).animationIterationCount")=='infinite')
        requires(page.locator('#lic-logout').evaluate("e=>getComputedStyle(e).borderRadius")=='999px')
        page.screenshot(path=str(output/'addon-dark.png'))
        page.reload()
        requires(switch.get_attribute('aria-checked')=='true')
    check('full dark palette, switch animation, logout pill and reload',dark)
    def mini_bar():
        page.evaluate("document.body.classList.add('autotax-mini-mode')")
        requires(page.locator('#autotaxMiniBar').is_visible())
        requires(not page.locator('header.topbar').is_visible())
        page.locator('#autotaxMiniRestore').click()
        requires(page.locator('header.topbar').is_visible())
    check('compact Mini bar restore',mini_bar)
    floating=ctx.new_page()
    floating.set_viewport_size({'width':900,'height':760})
    floating.goto(origin+'/fixture-host')
    def float_check():
        floating.wait_for_function("fixtureFloating.querySelector('.brand img').complete")
        logo=floating.evaluate("""()=>{const e=fixtureFloating.querySelector('.brand img');return [e.src,getComputedStyle(e).filter]}""")
        requires(logo[0].endswith('dark-v13.png') and 'drop-shadow' in logo[1])
        floating.wait_for_function("fixtureFloating.querySelector('.panel').dataset.theme==='dark'")
        frame=next(frame for frame in floating.frames if 'autotax-floating=1' in frame.url)
        requires(not frame.locator('header.topbar').is_visible())
        requires(frame.locator('#autotaxAddonThemeToggle').get_attribute('aria-checked')=='true')
        box=floating.evaluate("({x:fixtureFloating.querySelector('.bar').getBoundingClientRect().x,y:fixtureFloating.querySelector('.bar').getBoundingClientRect().y})")
        floating.mouse.move(box['x']+30,box['y']+14)
        floating.mouse.down()
        floating.mouse.move(box['x']-35,box['y']+90,steps=6)
        floating.mouse.up()
        requires(floating.evaluate("fixtureFloating.querySelector('.panel').getBoundingClientRect().x")<box['x'])
        floating.screenshot(path=str(output/'addon-floating.png'))
        floating.evaluate("fixtureFloating.querySelector('.bar button').click()")
        requires(floating.evaluate("fixtureFloating.querySelector('.panel').classList.contains('minimized')"))
        floating.evaluate("fixtureFloating.querySelector('.bar button').click()")
        requires(not floating.evaluate("fixtureFloating.querySelector('.panel').classList.contains('minimized')"))
        pin=next(frame for frame in floating.frames if 'floating-pin.html' in frame.url)
        requires(pin.locator('#pin').is_enabled())
        floating.evaluate("fixtureHide()")
        requires(floating.locator('#autotax-floating-host-v12425').count()==0)
    check('floating white V13, native panel pin UI, drag, collapse and teardown',float_check)
    for scheme,surface,expected,shadow in [('dark','#fff','dark-on-light',True),('light','#13141a','light-on-dark',True),('light','#fff','',False),('dark','#13141a','',False)]:
        def contrast():
            p=ctx.new_page()
            p.emulate_media(color_scheme=scheme)
            p.goto(origin+'/fixture-mini')
            p.evaluate("(color)=>document.body.style.background=color",surface)
            p.locator('#at-mini-menu img').wait_for(timeout=4500)
            props=p.evaluate("""()=>{const m=document.querySelector('#at-mini-menu'),i=m.querySelector('img');return {contrast:m.dataset.atContrast,src:i.src,filter:getComputedStyle(i).filter}}""")
            print(json.dumps(props),flush=True)
            requires(props['contrast']==expected)
            requires(('drop-shadow' in props['filter'])==shadow)
            requires(props['src'].endswith(('light' if scheme=='light' else 'dark')+'-v13.png'))
            p.close()
        check('Tax Mini contrast '+scheme+' on '+surface,contrast)
    check('panel executes without JS errors',lambda:requires(not errors))
    browser.close()
server.shutdown()
print(f'TOTAL {sum(results)}/{len(results)} PASS',flush=True)
sys.exit(0 if all(results) else 1)
