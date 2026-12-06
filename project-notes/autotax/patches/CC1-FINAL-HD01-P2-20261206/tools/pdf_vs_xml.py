"""Completeness: for each PDF in <pdf_zip>, find the XML with the same series+number in <xml_zip> and check that every
item name (THHDVu) and the grand total (TgTTTBSo) appear in the PDF text (whitespace-insensitive; totals tried with
'.'/',' grouping). Prints counts only, no names or amounts."""
import io, re, sys, zipfile, json
import xml.etree.ElementTree as ET
from pypdf import PdfReader
def files(z):
    for i in z.infolist():
        if i.filename.lower().endswith('.zip'): yield from files(zipfile.ZipFile(io.BytesIO(z.read(i))))
        else: yield i.filename.rsplit('/', 1)[-1], z.read(i)
key = lambda n: (lambda m: (m.group(1), int(m.group(2))) if m else None)(re.match(r'([A-Z0-9]{6})[_-]0*(\d+)', n))
xmls = {key(n): d for n, d in files(zipfile.ZipFile(sys.argv[2])) if n.lower().endswith('.xml')}
norm = lambda s: re.sub(r'\s+', '', s).lower()
tot = {'pdf': 0, 'matched_xml': 0, 'items': 0, 'items_found': 0, 'total_found': 0}
for k, (n, d) in enumerate((n, d) for n, d in files(zipfile.ZipFile(sys.argv[1])) if n.lower().endswith('.pdf')):
    tot['pdf'] += 1; x = xmls.get(key(n))
    if x is None: print(json.dumps({'i': k, 'xml': False})); continue
    tot['matched_xml'] += 1
    text = norm('\n'.join(p.extract_text() or '' for p in PdfReader(io.BytesIO(d)).pages))
    r = ET.fromstring(x); g = lambda e, t: [c.text or '' for c in e.iter() if c.tag.split('}')[-1] == t]
    names = [s for s in g(r, 'THHDVu') if s.strip()]; found = sum(1 for s in names if norm(s)[:40] in text)
    t = (g(r, 'TgTTTBSo') or [''])[0].split('.')[0]
    tf = bool(t) and any(norm(v) in text for v in (f'{int(t):,}'.replace(',', '.'), f'{int(t):,}', t)) if t.lstrip('-').isdigit() else None
    tot['items'] += len(names); tot['items_found'] += found; tot['total_found'] += bool(tf)
    print(json.dumps({'i': k, 'xml': True, 'items': len(names), 'items_found': found, 'total_found': tf}))
print('SUMMARY', json.dumps(tot))
