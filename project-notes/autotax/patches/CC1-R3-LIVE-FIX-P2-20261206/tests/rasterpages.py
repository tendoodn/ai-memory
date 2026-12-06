"""Extract JPEG page images from every PDF in an export ZIP into <dir>/<pdf-index>-p<page>.jpg (private) and print
per-PDF page count, image hashes and duplicate detection. Names/contents are not printed. usage: rasterpages.py <zip> <dir>"""
import io, sys, zipfile, hashlib, json
from pathlib import Path
from pypdf import PdfReader
out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
z = zipfile.ZipFile(sys.argv[1]); seen = {}; k = 0
def pdfs(z):
    for i in z.infolist():
        if i.filename.lower().endswith('.zip'): yield from pdfs(zipfile.ZipFile(io.BytesIO(z.read(i))))
        elif i.filename.lower().endswith('.pdf'): yield z.read(i)
for data in pdfs(z):
    r = PdfReader(io.BytesIO(data)); hs = []
    for n, p in enumerate(r.pages):
        for name, x in (p['/Resources'].get('/XObject') or {}).items():
            x = x.get_object()
            if x.get('/Subtype') == '/Image':
                b = x.get_data(); h = hashlib.sha256(b).hexdigest()[:12]; hs.append(h)
                (out / f'{k}-p{n}.jpg').write_bytes(b); seen[h] = seen.get(h, 0) + 1
    print(json.dumps({'i': k, 'pages': len(r.pages), 'images': len(hs), 'distinct': len(set(hs)), 'w_h': [float(r.pages[0].mediabox.width), float(r.pages[0].mediabox.height)]}))
    k += 1
print('SUMMARY', json.dumps({'pdfs': k, 'images': sum(seen.values()), 'cross_dup_images': sum(1 for v in seen.values() if v > 1)}))
