from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json
baseline,candidate=(Path(arg).read_text() for arg in sys.argv[1:3])
fixture='''<html><head></head><body><section id="fields"></section><div id="grid"></div></body></html>'''
setup='''() => { const f=document.querySelector('#fields');for(let i=0;i<8;i++){let el=document.createElement('input');el.type='password';el.id='pw'+i;f.append(el)}const demo=document.createElement('input');demo.type='password';demo.id='demoGdtPassword';f.append(demo);const grid=document.querySelector('#grid');for(let i=0;i<500;i++){const d=document.createElement('div');d.textContent='fixture '+i;grid.append(d)}window.stats={calls:0,visited:0,ms:0,callbacks:0};const q=document.querySelectorAll.bind(document);document.querySelectorAll=(sel)=>{const r=q(sel);if(sel.startsWith('input[type="password"]')){stats.calls++;stats.visited+=r.length;}return r};const MO=window.MutationObserver;window.MutationObserver=class extends MO {constructor(cb){super((...args)=>{const t=performance.now();try{return cb(...args)}finally{stats.ms+=performance.now()-t;stats.callbacks++}})}}; }'''
checks='''async () => { const wait=async()=>{await Promise.resolve();await Promise.resolve();await Promise.resolve()};await wait();const a=[];const check=(name,v)=>a.push({name,pass:!!v});const el=document.querySelector('#pw0'),btn=el.parentNode.querySelector('button');check('initial eight controls',document.querySelectorAll('.autotax-eye-button').length===8);check('demo excluded',!document.querySelector('#demoGdtPassword').dataset.autotaxEye);btn.click();check('reveal and aria',el.type==='text'&&btn.getAttribute('aria-pressed')==='true');btn.click();check('hide and aria',el.type==='password'&&btn.getAttribute('aria-pressed')==='false');const nest=document.createElement('div');nest.innerHTML='<input id="newPw" type="password">';document.body.append(nest);await wait();check('nested insertion',nest.querySelectorAll('.autotax-eye-button').length===1);const d=document.createElement('input');d.type='text';document.body.append(d);await wait();d.type='password';document.querySelector('#grid').append(document.createElement('i'));await wait();check('type changed then unrelated child mutation',d.dataset.autotaxEye==='1');document.querySelector('#grid').append(document.createElement('i'));await wait();check('no duplicate controls',document.querySelectorAll('.autotax-eye-button').length===10);check('accessible label',btn.getAttribute('aria-label')==='Hiện mật khẩu');return a;}'''

with sync_playwright() as w:
    browser=w.chromium.launch(executable_path='/usr/bin/chromium',headless=True,chromium_sandbox=True)
    print('Chromium',browser.version)
    for label,source in [('baseline',baseline),('integrated',candidate)]:
        page=browser.new_page()
        page.route('**/*',lambda route:route.abort())
        page.set_content(fixture)
        page.evaluate(setup)
        page.add_script_tag(content=source)
        checks_found=page.evaluate(checks)
        page.close()
        print(json.dumps({'variant':label,'checks':checks_found}))
        assert len(checks_found)==8 and all(x['pass'] for x in checks_found)
    browser.close()
