from pathlib import Path
from playwright.sync_api import sync_playwright
import json
p=Path(__file__).resolve().parent
results=[]
def check(name,cond):
 results.append({'case':name,'pass':bool(cond)})
 if not cond: raise AssertionError(name)
with sync_playwright() as w:
 b=w.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
 page=b.new_page(viewport={'width':1280,'height':820}); errors=[]; requests=[]
 page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url))
 page.set_content((p/'prototype.html').read_text()); q=page.locator
 def click(s):q(s).click()
 def reveal():return page.get_by_role('button',name='Hiện Pass',exact=True)
 def unlock(pin='1234'):
  click('#unlock');q('#pin').fill(pin);click('#confirm')
 check('locked no reveal / 10 rows',reveal().count()==0 and q('.row').count()==10)
 page.get_by_role('button',name='Dùng MST này',exact=True).first.click();check('normal use no PIN',not q('#pinDialog').is_visible() and 'Không cần PIN' in q('#status').inner_text())
 q('#device').select_option(label='Máy 2');check('same A second device sync simulated', 'Máy 2' in q('#sync').inner_text() and reveal().count()==0 and not q('#pinDialog').is_visible())
 click('#unlock');page.screenshot(path=str(p/'pc-pin.png'));q('#pin').fill('9999');click('#confirm');check('wrong PIN',q('#pinDialog').is_visible() and reveal().count()==0)
 q('#pin').fill('1234');click('#confirm');check('unlock no mass plaintext',reveal().count()==10 and q('.fields').count()==0)
 reveal().first.click();check('single row two values',q('.fields').count()==1 and q('.fields input').count()==2);page.screenshot(path=str(p/'pc-reveal.png'))
 reveal().first.click();check('switch reveal clears old',q('.fields').count()==1 and 'A-1' in q('.fields input').last.input_value())
 page.get_by_role('button',name='Ẩn Pass',exact=True).click();check('hide clears fields',q('.fields').count()==0)
 click('#next');check('pagination',q('.row').count()==2 and reveal().count()==2);q('#search').fill('0000000001');check('search',q('.row').count()==1)
 reveal().first.click();click('#expire');check('expiry clears',q('.fields').count()==0 and reveal().count()==0)
 q('#account').select_option('B');unlock();check('member only own reveal',q('.row').count()==2 and reveal().count()==1 and 'Chỉ sử dụng' in q('.row').first.inner_text());reveal().click();check('member own not leader',q('.fields input').last.input_value()=='DEMO-B-0-Pass!')
 page.screenshot(path=str(p/'pc-member.png'));click('#close');click('#reopen');check('close relocks',reveal().count()==0)
 click('#unlock');click('#forgot');check('email alone insufficient',q('#resetForm').is_hidden() and q('#stepup').is_disabled());click('#mail');check('stepup needed',q('#resetForm').is_hidden());click('#stepup');q('#newPin').fill('5678');q('#resetForm button').click();check('reset preserves rows and locked',q('.row').count()==2 and reveal().count()==0);unlock('5678');check('new PIN works',reveal().count()==1)
 click('#logout');check('logout clears',q('.fields').count()==0 and reveal().count()==0 and q('#unlock').is_disabled());q('#proof').select_option('no');check('unverified recovery denied',q('#unlock').is_disabled() and q('.row').count()==0)
 q('#proof').select_option('yes');q('#account').select_option('A');page.set_viewport_size({'width':390,'height':844});check('mobile no horizontal overflow',page.evaluate('document.documentElement.scrollWidth <= innerWidth'));page.screenshot(path=str(p/'mobile-locked.png'));unlock();reveal().first.click();check('mobile reveal no horizontal overflow',page.evaluate('document.documentElement.scrollWidth <= innerWidth'));page.screenshot(path=str(p/'mobile-reveal.png'));click('#theme');page.screenshot(path=str(p/'mobile-dark.png'));check('dark mode',q('body').evaluate("e=>e.classList.contains('dark')"))
 check('no external network requests or JS errors',not requests and not errors)
 out={'browser':b.version,'scope':'offline UI fixture only, no actual auth/crypto/security','pass':sum(r['pass'] for r in results),'total':len(results),'results':results,'network_requests':requests,'page_errors':errors};(p/'test-results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print(json.dumps(out,ensure_ascii=False));b.close()
