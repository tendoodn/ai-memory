from pathlib import Path
import re,json,sys,mimetypes
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from playwright.sync_api import sync_playwright
root=Path(sys.argv[1]).resolve()
out=Path(sys.argv[2]).resolve()
html=(root/'index.html').read_text()
# Exact real UI fragments and stylesheet order; no actual extension/credential/network code.
links=''.join(re.findall(r'<link\b[^>]*rel="stylesheet"[^>]*>',html))
account=re.search(r'<div id="lic-account-quick-actions".*?</div>\s*\n\s*<div hidden>',html,re.S).group(0).rsplit('<div hidden>',1)[0].replace(' hidden','')
# preserve only real account toolbar HTML; no real auth logic.
dialog=re.search(r'<dialog id="dateRangeDialog".*?</dialog>',html,re.S).group(0)
fixture='''<!doctype html><html lang="vi"><head><meta charset="utf-8">'''+links+'''</head><body class="at-autotax-hover"><main><section id="license-card" class="license-card"><div class="license-primary">'''+account+'''</div></section><button id="open">Mở lịch</button><div id="events"></div></main>'''+dialog+'''<script src="/addon-theme.js"></script><script type="module">
import {createRangePicker} from '/datepicker.js';
const $=id=>document.getElementById(id);const from=$('from'),to=$('to');from.value='2024-02-10';to.value='2024-02-20';
window.count={fromInput:0,fromChange:0,toInput:0,toChange:0};
for(const el of [from,to])for(const type of ['input','change'])el.addEventListener(type,()=>count[el.id+type[0].toUpperCase()+type.slice(1)]++);
const limits=()=>({min:'2018-01-01',max:'2026-12-02'});const maxTo=()=>limits().max;
let old;const picker=createRangePicker({from,to,fromText:$('fromText'),toText:$('toText'),anchor:$('dateRange'),maxTo,limits});
from.addEventListener('change',()=>{if(to.value<from.value){to.value=limits().max;picker.refresh();}});
$('open').onclick=()=>{old=[from.value,to.value];picker.refresh(true);$('dateRangeDialog').showModal()};
const cancel=()=>{picker.close();[from.value,to.value]=old;picker.refresh(true);$('dateRangeDialog').close()};$('dateRangeCancel').onclick=cancel;$('dateRangeDialog').addEventListener('cancel',e=>{e.preventDefault();cancel()});$('dateRangeApply').onclick=()=>{picker.close();$('dateRangeDialog').close()};
window.picker=picker;window.ready=true;
</script></body></html>'''
results=[]
def check(name,fn):
 try: fn();results.append((name,'PASS'));print('PASS',name,flush=True)
 except Exception as e:results.append((name,'FAIL'));print('FAIL',name,str(e)[:600],flush=True)
def require(v,msg='assertion'):assert v,msg
class Server(SimpleHTTPRequestHandler):
 def __init__(self,*args):super().__init__(*args,directory=str(root))
 def log_message(self,*args):pass
 def do_GET(self):
  if self.path!='/':return super().do_GET()
  self.send_response(200)
  self.send_header('Content-Type','text/html; charset=utf-8')
  self.end_headers()
  self.wfile.write(fixture.encode())
server=ThreadingHTTPServer(('127.0.0.1',0),Server)
Thread(target=server.serve_forever,daemon=True).start()
origin=f'http://localhost:{server.server_port}/'
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,chromium_sandbox=True)
 ctx=browser.new_context(viewport={'width':360,'height':640},color_scheme='light');errors=[];blocked=[]
 ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith(origin) else r.abort());p=ctx.new_page();p.set_default_timeout(3000);p.on('pageerror',lambda e:errors.append(str(e)));p.goto(origin);p.wait_for_function('window.ready===true')
 def open_from():p.locator('#open').click();p.locator('#fromText').click()
 def val(id):return p.locator('#'+id).input_value()
 def pop(which):return p.locator('#at-calendar-'+which)
 def day(which,iso):return pop(which).locator('[data-date="'+iso+'"]')
 def reset():p.reload();p.wait_for_function('window.ready===true')
 def initial():open_from();require(pop('from').evaluate("e=>e.matches(':popover-open')"));require(p.locator('.at-calendar-pop').count()==2);require(val('fromText')=='10/02/2024')
 check('two popovers + original ISO/text interface',initial)
 def select():day('from','2024-02-12').click();require(val('from')=='2024-02-12');require(val('fromText')=='12/02/2024');require(p.evaluate('count.fromInput===1&&count.fromChange===1'));require(pop('from').evaluate("e=>e.matches(':popover-open')"));require(day('from','2024-02-12').get_attribute('aria-selected')=='true');require(pop('from').locator('.u431-sel').evaluate("e=>getComputedStyle(e).transitionDuration")=='0.5s')
 check('immediate selection, event once, spring stays visible',select)
 def second():p.locator('#toText').click();require(not pop('from').evaluate("e=>e.matches(':popover-open')"));require(pop('to').evaluate("e=>e.matches(':popover-open')"));require(day('to','2024-02-11').is_disabled());day('to','2024-02-29').click();require(val('to')=='2024-02-29');require(p.evaluate('count.toChange===1'))
 check('independent end anchor, lower bound and leap day',second)
 def keyboard():p.keyboard.press('ArrowLeft');require(val('to')=='2024-02-28');p.keyboard.press('PageDown');require(val('to')=='2024-03-28');p.keyboard.press('Escape');require(not pop('to').evaluate("e=>e.matches(':popover-open')"));require(p.locator('#dateRangeDialog').evaluate('e=>e.open'))
 check('keyboard day/month and Escape does not cancel modal',keyboard)
 def cancel():p.locator('#dateRangeCancel').click();require(val('from')=='2024-02-10' and val('to')=='2024-02-20');require(not p.locator('#dateRangeDialog').evaluate('e=>e.open'))
 check('existing cancel contract',cancel)
 def jump():open_from();pop('from').locator('.u431-title').click();pop('from').locator('.u431-title').click();pop('from').locator('.u431-choice',has_text=re.compile('^2023$')).click();pop('from').locator('.u431-choice',has_text=re.compile('^Tháng 12$')).click();require('12, 2023' in pop('from').locator('.u431-title').inner_text());day('from','2023-12-31').click();p.locator('#dateRangeApply').click();require(val('from')=='2023-12-31')
 check('month/year jump and Apply',jump)
 def typing():open_from();p.locator('#fromText').fill('29022024');require(val('from')=='2024-02-29');p.locator('#fromText').fill('31022024');p.locator('#fromText').press('Enter');require(val('fromText')=='29/02/2024');require(val('from')=='2024-02-29');p.locator('#dateRangeCancel').click()
 check('manual date masking and invalid date restore',typing)
 def bounds():open_from();p.evaluate("document.getElementById('from').value='2026-12-01';picker.close();picker.refresh(true);picker.open('from')");require(day('from','2026-12-03').is_disabled());require(pop('from').locator('.u431-nav').nth(1).is_disabled());p.locator('#dateRangeCancel').click()
 check('future date and navigation bounds',bounds)
 def geometry():
  for w,h in [(280,480),(320,640),(500,800)]:
   p.set_viewport_size({'width':w,'height':h});open_from();b=pop('from').bounding_box();require(b['x']>=0 and b['x']+b['width']<=w+1 and b['y']>=0 and b['y']+b['height']<=h+1,f'{w}x{h} {b}');p.screenshot(path=str(out/f'calendar-{w}.png'));p.locator('#dateRangeCancel').click()
 check('floating popup viewport bounds 280/320/500',geometry)
 def theme():
  p.locator('.u447-b').click();require(p.locator('html').get_attribute('data-autotax-addon-theme')=='dark');require(p.locator('.u447-b').get_attribute('aria-checked')=='true');reset();require(p.locator('.u447-b').get_attribute('aria-checked')=='true');open_from();require(pop('from').evaluate("e=>getComputedStyle(e).getPropertyValue('--ux-surface').trim()")=='#1f2229');p.screenshot(path=str(out/'calendar-dark.png'));p.locator('#dateRangeCancel').click();p.locator('.u447-b').click();require(p.locator('html').get_attribute('data-autotax-addon-theme')=='light')
 check('theme switch and persistence + dark calendar',theme)
 def motion():p.emulate_media(reduced_motion='reduce');open_from();require(pop('from').locator('.u431-sel').evaluate("e=>parseFloat(getComputedStyle(e).transitionDuration)<.01"));p.locator('#dateRangeCancel').click()
 check('reduced motion',motion)
 check('no JS errors',lambda:require(not errors,errors));print('blocked external requests',len(blocked));browser.close()
print('TOTAL',sum(s=='PASS' for _,s in results),'/',len(results));sys.exit(0 if all(s=='PASS' for _,s in results) else 1)
