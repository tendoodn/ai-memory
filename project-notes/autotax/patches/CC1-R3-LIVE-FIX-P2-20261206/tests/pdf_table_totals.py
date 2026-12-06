"""PDF dựng vs XML: goods table and footer totals only (no header/footer/signature checks).
For each rebuilt PDF, the XML with the same series+number is read: per line THHDVu name, SLuong, DGia, ThTien (and STCKhau
if present); totals TgTCThue (before tax), TgTThue (tax), TTCKTMai (discount), TgTTTBSo (grand total). Each value must
appear in the PDF text (whitespace-insensitive; numbers tried in VN '.'-grouping with ',' decimals and raw forms).
Prints counts only. usage: pdf_table_totals.py <zip-with-pdf-and-xml>"""
import io, re, sys, zipfile, json
from decimal import Decimal, InvalidOperation
import xml.etree.ElementTree as ET
from pypdf import PdfReader
def files(z):
    for i in z.infolist():
        if i.filename.lower().endswith('.zip'): yield from files(zipfile.ZipFile(io.BytesIO(z.read(i))))
        else: yield i.filename.rsplit('/', 1)[-1], z.read(i)
F = list(files(zipfile.ZipFile(sys.argv[1])))
pdfs = [(n, d) for n, d in F if n.lower().endswith('.pdf')]; xmls = [(n, d) for n, d in F if n.lower().endswith('.xml')]
norm = lambda s: re.sub(r'\s+', '', s or '').lower()
def forms(v):
    try: d = Decimal(v.strip())
    except (InvalidOperation, AttributeError): return []
    if d == 0: return ['0']
    s = format(d.normalize(), 'f'); ip, _, fp = s.partition('.'); neg = ip.startswith('-'); ip = ip.lstrip('-')
    g = f'{int(ip):,}'; out = set()
    for sep, dec in (('.', ','), (',', '.')):
        x = g.replace(',', sep); out.add(('-' if neg else '') + x + (dec + fp if fp else ''))
    out.add(s); return [norm(o) for o in out]
tot = {'items': 0, 'names': 0, 'qty': 0, 'price': 0, 'amount': 0, 'line_disc': 0, 'line_disc_n': 0}
T = {k: [0, 0] for k in ('TgTCThue', 'TgTThue', 'TTCKTMai', 'TgTTTBSo')}; rows = []
for k, (n, d) in enumerate(pdfs):
    m = re.match(r'([A-Z0-9]{6})[_-]0*(\d+)', n)
    x = next((xd for xn, xd in xmls if m and m.group(1) in xn and re.search(r'(?<!\d)0*' + m.group(2) + r'(?!\d)', xn)), None)
    if x is None: rows.append({'i': k, 'xml': False}); continue
    text = norm(''.join(p.extract_text() or '' for p in PdfReader(io.BytesIO(d)).pages))
    r = ET.fromstring(x); loc = lambda e: e.tag.split('}')[-1]
    row = {'i': k, 'xml': True, 'items': 0, 'names': 0, 'qty': 0, 'price': 0, 'amount': 0, 'misses': []}
    for h in (e for e in r.iter() if loc(e) == 'HHDVu'):
        f = {loc(c): (c.text or '') for c in h}
        if not f.get('THHDVu', '').strip(): continue
        row['items'] += 1
        ok = {'names': norm(f['THHDVu'])[:40] in text}
        for key, tag in (('qty', 'SLuong'), ('price', 'DGia'), ('amount', 'ThTien')):
            v = f.get(tag, '').strip(); ok[key] = (not v) or any(fo in text for fo in forms(v))
        for key, good in ok.items():
            row[key] += good
            if not good: row['misses'].append(f"item{row['items']}:{key}")
        v = f.get('STCKhau', '').strip()
        if v and Decimal(v or 0) != 0: tot['line_disc_n'] += 1; tot['line_disc'] += any(fo in text for fo in forms(v))
    for tag in T:
        vals = [e.text for e in r.iter() if loc(e) == tag and (e.text or '').strip()]
        if not vals: continue
        v = vals[0]; T[tag][1] += 1; good = Decimal(v) == 0 and tag == 'TTCKTMai' or any(fo in text for fo in forms(v))
        T[tag][0] += good
        if not good: row['misses'].append(tag)
    for key in ('items', 'names', 'qty', 'price', 'amount'): tot[key] += row[key]
    rows.append(row)
for row in rows: print(json.dumps(row))
print('SUMMARY', json.dumps({'pdfs': len(pdfs), 'with_xml': sum(1 for r in rows if r['xml']), **tot, 'totals_found/present': {k: f'{a}/{b}' for k, (a, b) in T.items()}}))
