"""Structural check of an AutoTax export ZIP (recurses into nested ZIPs). Prints only sizes, depths, extensions,
CRC status, XML well-formedness/root tag/field counts. File names stay private (written only with --names)."""
import io, sys, zipfile, collections, json
import xml.etree.ElementTree as ET
SHOW = '--names' in sys.argv
def walk(z, pre, out):
    for i in z.infolist():
        if i.is_dir(): continue
        data = z.read(i); ext = i.filename.rsplit('.', 1)[-1].lower() if '.' in i.filename else ''
        rec = {'depth': pre.count('>') + i.filename.count('/'), 'ext': ext, 'size': len(data)}
        if SHOW: rec['name'] = pre + i.filename
        if ext == 'zip':
            zz = zipfile.ZipFile(io.BytesIO(data)); rec['crc'] = zz.testzip() is None; out.append(rec); walk(zz, pre + i.filename + '>', out); continue
        if ext == 'xml':
            try:
                r = ET.fromstring(data); tags = [e.tag.split('}')[-1] for e in r.iter()]
                rec.update(root=r.tag.split('}')[-1], elems=len(tags), hhdvu=tags.count('HHDVu'), sig=tags.count('Signature'),
                           has_mccqt=('MCCQT' in tags), has_ttchung=('TTChung' in tags))
            except Exception as e: rec['xml_err'] = str(e)[:60]
        if ext == 'pdf':
            rec['pdf_head'] = data[:5] == b'%PDF-'; rec['eof'] = b'%%EOF' in data[-1024:]
        out.append(rec)
z = zipfile.ZipFile(sys.argv[1]); out = []; print('outer_crc_ok', z.testzip() is None); walk(z, '', out)
print(json.dumps(collections.Counter(r['ext'] for r in out)))
for r in out: print(json.dumps(r, ensure_ascii=False))
