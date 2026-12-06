"""Check every PDF inside an AutoTax export ZIP (nested ZIPs included) with pypdf.
Per PDF: pages, text length, Vietnamese diacritic count, replacement/garbage chars, fonts (embedded?, ToUnicode?),
images, identity (series + number from the file name found in the page text), duplicate detection (bytes and text).
Public output is masked: no names, no MST, no amounts; the file index is the only handle.
usage: python -X utf8 -I pdfcheck.py <zip> [--names]"""
import io, re, sys, zipfile, hashlib, json, collections
from pypdf import PdfReader
VN = re.compile('[ăâđêôơưĂÂĐÊÔƠƯàáảãạằắẳẵặầấẩẫậèéẻẽẹềếểễệìíỉĩịòóỏõọồốổỗộờớởỡợùúủũụừứửữựỳýỷỹỵ]', re.I)
def pdfs(z, pre=''):
    for i in z.infolist():
        if i.filename.lower().endswith('.zip'): yield from pdfs(zipfile.ZipFile(io.BytesIO(z.read(i))), pre + i.filename + '>')
        elif i.filename.lower().endswith('.pdf'): yield pre + i.filename, z.read(i)
        elif i.filename.lower().endswith('.txt'): yield pre + i.filename, z.read(i)
rows, byhash, bytext, txt = [], collections.Counter(), collections.Counter(), None
for k, (name, data) in enumerate(pdfs(zipfile.ZipFile(sys.argv[1]))):
    if name.endswith('.txt'): txt = data.decode('utf-8', 'replace'); continue
    r = PdfReader(io.BytesIO(data)); text = '\n'.join((p.extract_text() or '') for p in r.pages)
    fonts, imgs = {}, 0
    for p in r.pages:
        res = p.get('/Resources') or {}
        for fn, fo in ((res.get('/Font') or {}).items()):
            fo = fo.get_object(); base = str(fo.get('/BaseFont', '?'))
            desc = fo.get('/FontDescriptor'); df = (fo.get('/DescendantFonts') or [None])[0]
            if desc is None and df is not None: desc = df.get_object().get('/FontDescriptor')
            emb = bool(desc and any(x in desc.get_object() for x in ('/FontFile', '/FontFile2', '/FontFile3')))
            fonts[base] = {'embedded': emb, 'tounicode': '/ToUnicode' in fo}
        xo = res.get('/XObject') or {}
        imgs += sum(1 for v in xo.values() if v.get_object().get('/Subtype') == '/Image')
    leaf = name.rsplit('/', 1)[-1].rsplit('>', 1)[-1]
    m = re.match(r'([A-Z0-9]{6})[_-]0*(\d+)', leaf)
    ident = None
    if m:
        flat = re.sub(r'\s+', '', text)
        ident = {'series': m.group(1) in flat, 'number': re.search(r'(?<!\d)0*' + m.group(2) + r'(?!\d)', flat) is not None}
    h = hashlib.sha256(data).hexdigest(); th = hashlib.sha256(re.sub(r'\s+', '', text).encode()).hexdigest()
    byhash[h] += 1; bytext[th] += 1
    row = {'i': k, 'bytes': len(data), 'pages': len(r.pages), 'text_len': len(text), 'vn_chars': len(VN.findall(text)),
           'repl_chars': text.count('�'), 'fonts': len(fonts), 'fonts_all_embedded': all(f['embedded'] for f in fonts.values()) if fonts else None,
           'fonts_all_tounicode': all(f['tounicode'] for f in fonts.values()) if fonts else None, 'images': imgs, 'identity': ident,
           'blank': len(text.strip()) < 50 and imgs == 0, 'sha': h[:12], 'text_sha': th[:12],
           'producer': str((r.metadata or {}).get('/Producer', ''))[:40]}
    if '--names' in sys.argv: row['name'] = name; row['font_names'] = list(fonts)
    rows.append(row)
for row in rows: row['dup_bytes'] = byhash[next(h for h in byhash if h.startswith(row['sha']))] > 1; row['dup_text'] = bytext[next(h for h in bytext if h.startswith(row['text_sha']))] > 1
for row in rows: print(json.dumps(row, ensure_ascii=False))
ok = [r for r in rows if r['pages'] >= 1 and not r['blank'] and r['vn_chars'] > 20 and r['repl_chars'] == 0 and r['identity'] and all(r['identity'].values()) and not r['dup_bytes'] and not r['dup_text']]
print('SUMMARY', json.dumps({'pdfs': len(rows), 'ok': len(ok), 'pages_total': sum(r['pages'] for r in rows), 'manifest_txt': txt is not None}))
