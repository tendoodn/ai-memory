"""Read-only, demo store: open the Tendoo supplier list in a NEW tab of the TEST profile, search an exact seller name
(read from a private file), and report how many supplier rows show that exact name (name/MST masked in output).
No storage/cookies/tokens are read; nothing is created or edited. usage: tendoo_supplier_count.py <name-file> [explore]"""
import json, re, sys, time
from playwright.sync_api import sync_playwright
NAME = open(sys.argv[1], encoding='utf-8').read().strip(); EXPLORE = 'explore' in sys.argv
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp('http://127.0.0.1:9333'); ctx = b.contexts[0]
    for h in ([lambda d: None]): pass
    pg = ctx.new_page(); pg.on('dialog', lambda d: None)
    pg.goto('https://seller-v3.tendoo.vn/todo'); pg.wait_for_timeout(4000)
    links = pg.evaluate("""()=>[...document.querySelectorAll('a[href]')].map(a=>[a.textContent.trim().slice(0,40),a.getAttribute('href')]).filter(x=>/cung|supplier|contact|partner|đối tác/i.test(x.join(' ')))""")
    if EXPLORE: print(json.dumps(links, ensure_ascii=False)[:1500])
    href = next((h for t, h in links if 'cung cấp' in t.lower()), None) or next((h for t, h in links if 'supplier' in h), None)
    print('supplier_href', href)
    if href:
        pg.goto('https://seller-v3.tendoo.vn' + href if href.startswith('/') else href); pg.wait_for_timeout(4000)
        box = pg.locator('input[placeholder*="Tìm"], input[placeholder*="tìm"], input[type=search]').first
        box.fill(NAME); box.press('Enter'); pg.wait_for_timeout(4000)
        body = pg.evaluate('document.body.innerText')
        exact = sum(1 for line in body.split('\n') if line.strip() == NAME)
        rows = pg.evaluate("()=>document.querySelectorAll('tbody tr, .ant-table-row').length")
        print(json.dumps({'url_path': pg.url.split('?')[0].replace('https://seller-v3.tendoo.vn', ''), 'exact_name_lines': exact, 'table_rows': rows,
                          'empty_text': ('Không có dữ liệu' in body) or ('No data' in body)}))
        if EXPLORE: print(re.sub(r'\d{6,}', '<N>', body.replace(NAME, '<SELLER>'))[:1500])
    pg.close()
