"""CC1 negative controls for the A6 published-policy verifier (exact legal-checkout-v1.js 9fec5622, A1 policy postimages).
N0 reproduces A6's original blocker (insecure about:blank: no crypto.subtle) to show the PASS depends only on a secure context.
usage: browser-legal-negative.py <a6p2_root> <chrome.exe>
"""
import re
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(sys.argv[1]); CHROME = sys.argv[2]; w = root / 'w1/docs'; a = root / 'aone'; results = []
R = ['dieu-khoan-su-dung', 'chinh-sach-bao-mat', 'chinh-sach-thanh-toan-va-hoan-tien']
policies = {x: (w / x / 'index.html').read_text(encoding='utf-8') for x in R}


def one(pat, rep, s):
    out, n = re.subn(pat, rep, s, count=1, flags=re.S); assert n == 1, pat; return out


def activate(html, version='fixture-v1', robots='index,follow', note='TEST fixture only'):
    s = one(r'<meta name="robots" content="[^"]*">', f'<meta name="robots" content="{robots}">', html)
    s = one(r'<p class="meta">', f'<p class="meta" data-policy-version="{version}">', s)
    return one(r'<p class="note">.*?</p>', f'<p class="note">{note}</p>', s)


active = {k: activate(v) for k, v in policies.items()}
variants = {
    'N1 terms body one word altered': {**active, R[0]: one(r'(<section[^>]*>.*?<p>)', r'\1X', active[R[0]])},
    'N2 privacy page wrong data-policy-version': {**active, R[1]: activate(policies[R[1]], version='fixture-v0')},
    'N3 payment page still noindex': {**active, R[2]: activate(policies[R[2]], robots='noindex,nofollow')},
    'N4 payment page note still says not effective': {**active, R[2]: activate(policies[R[2]], note='Đã duyệt nội dung — chưa có hiệu lực.')},
}
VERIFY = "async ([pages,redir])=>{const E=AutoTaxLegalCheckout;const p={version:'fixture-v1',...E.hashes};try{const x=await E.verifyPublishedPolicy(p,async url=>({ok:true,url:redir?url+'?r=1':url,text:async()=>pages[url.split('/').at(-2)]}));return x.contentVerified===true?'VERIFIED':'OTHER'}catch(e){return 'REJECTED:'+String(e&&e.message||e).slice(0,120)}}"


def rec(cid, desc, ok, detail):
    results.append((cid, ok)); print(('PASS' if ok else 'FAIL'), cid, desc, '::', str(detail)[:200], flush=True)


with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=CHROME, headless=True, chromium_sandbox=True)
    print('chromium', browser.version, 'launch args: none beyond Playwright defaults (no insecure-origin or policy override)', flush=True)
    for surface, folder in [('web', w / 'web'), ('addon', a)]:
        # N0: insecure context (A6 initial harness environment) -> no crypto.subtle -> verifier cannot verify
        page = browser.new_page(); page.route('**/*', lambda route: route.abort())
        page.set_content('<p>about:blank</p>'); page.add_script_tag(path=str(folder / 'legal-presentation-v1.js')); page.add_script_tag(path=str(folder / 'legal-checkout-v1.js'))
        ctx = page.evaluate('({secure:isSecureContext, subtle:typeof (globalThis.crypto&&crypto.subtle), url:location.href})')
        r = page.evaluate(VERIFY, [active, False])
        rec(f'{surface} N0', 'insecure about:blank reproduces A6 BLOCKED cause: no crypto.subtle, valid pages cannot be verified',
            ctx['secure'] is False and ctx['subtle'] == 'undefined' and r.startswith('REJECTED'), [ctx, r])
        page.close()
        page = browser.new_page(); page.route('**/*', lambda route: route.abort())
        page.route('http://localhost:8765/legal-fixture', lambda route: route.fulfill(status=200, content_type='text/html', body='<html></html>'))
        page.goto('http://localhost:8765/legal-fixture'); page.set_content('<p>secure loopback</p>')
        page.add_script_tag(path=str(folder / 'legal-presentation-v1.js')); page.add_script_tag(path=str(folder / 'legal-checkout-v1.js'))
        ctx = page.evaluate('({secure:isSecureContext, subtle:typeof crypto.subtle, url:location.href})')
        r = page.evaluate(VERIFY, [active, False])
        rec(f'{surface} P0', 'positive control: same pages verify in the secure loopback context', ctx['secure'] is True and r == 'VERIFIED', [ctx, r])
        for name, pages in variants.items():
            r = page.evaluate(VERIFY, [pages, False])
            rec(f'{surface} {name.split()[0]}', name + ' -> rejected', r.startswith('REJECTED'), r)
        r = page.evaluate(VERIFY, [active, True])
        rec(f'{surface} N5', 'response URL differs from the canonical policy URL (redirect) -> rejected', r.startswith('REJECTED'), r)
        page.close()
    browser.close()
print(f"TOTAL {sum(ok for _, ok in results)}/{len(results)} PASS")
sys.exit(0 if all(ok for _, ok in results) else 1)
