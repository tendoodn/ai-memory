"""Read-only: for each invoice card label, read seller name + total from the AutoTax panel (extension page, no clicks),
then in a NEW Tendoo tab search /supplier/contacts/list for that exact seller name and count rows; also check the
NH row in the import book names that supplier. Names/MST are written only to the private json; stdout is masked.
usage: tendoo_ncc_check.py <private-out.json> "<SERIES / NO>=NHxx" ..."""
import json, re, sys
from playwright.sync_api import sync_playwright
OUT = sys.argv[1]; PAIRS = [a.split('=') for a in sys.argv[2:]]
res = {}
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp('http://127.0.0.1:9333'); ctx = b.contexts[0]
    panel = next(pg for pg in ctx.pages if pg.url.startswith('chrome-extension://') and pg.url.endswith('/index.html'))
    cards = panel.evaluate("""()=>[...document.querySelectorAll('article.tendoo-import-card')].map(c=>c.innerText)""")
    tab = ctx.new_page(); tab.on('dialog', lambda d: None)
    tab.goto('https://seller-v3.tendoo.vn/goods/inventory/import-book'); tab.wait_for_timeout(6000)
    rows = tab.evaluate("()=>[...document.querySelectorAll('tbody tr, .ant-table-row')].map(r=>r.innerText.replace(/\\s+/g,' ').trim())")
    for label, nh in PAIRS:
        card = next((c for c in cards if label in c), '')
        lines = [l.strip() for l in card.split('\n') if l.strip()]
        seller = next((lines[i + 1] for i, l in enumerate(lines) if l.startswith('Ngày lập') and i + 1 < len(lines)), '')
        if not seller:  # hidden tab: innerText has no line breaks
            seller = (re.search(r'Ngày lập:\s*\d{2}/\d{2}/\d{4}\s*(.+?)\s*Tổng tiền', card) or [None, ''])[1].strip()
        total = (re.search(r'Tổng tiền:\s*([\d.]+)', card) or [None, ''])[1]
        nh_row = next((r for r in rows if re.search(r'\b' + nh + r'\b', r)), '')
        r = {'card_found': bool(card), 'seller': seller, 'invoice_total': total, 'nh_row': nh_row,
             'nh_names_seller': bool(seller) and seller.lower() in nh_row.lower()}
        if seller:
            tab.goto('https://seller-v3.tendoo.vn/supplier/contacts/list'); tab.wait_for_timeout(5000)
            box = tab.locator('input[placeholder*="Tìm"], input[placeholder*="tìm"], input[type=search]').first
            box.fill(seller); box.press('Enter'); tab.wait_for_timeout(4000)
            srows = tab.evaluate("()=>[...document.querySelectorAll('tbody tr, .ant-table-row')].map(r=>r.innerText.replace(/\\s+/g,' ').trim())")
            r['supplier_rows'] = srows
            r['supplier_exact_rows'] = sum(1 for s in srows if seller.lower() in s.lower())
        res[label] = r
    tab.close()
json.dump(res, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for label, r in res.items():
    amounts = re.findall(r'\d{1,3}(?:\.\d{3})+', r['nh_row'])
    print(json.dumps({'card': label[:6] + '…', 'card_found': r['card_found'], 'invoice_total': r['invoice_total'],
                      'nh_amounts': amounts[-2:], 'nh_names_seller': r['nh_names_seller'],
                      'supplier_exact_rows': r.get('supplier_exact_rows'), 'supplier_rows_total': len(r.get('supplier_rows', []))}))
