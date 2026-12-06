import sys, json
for l in sys.stdin:
    if l.startswith('SUMMARY'): print(l.strip()); continue
    d = json.loads(l); print(d['i'], 'pages', d['pages'], 'id', d['identity'], 'vn', d['vn_chars'], 'emb', d['fonts_all_embedded'], 'uni', d['fonts_all_tounicode'], 'blank', d['blank'], 'dup', d['dup_bytes'] or d['dup_text'], d['producer'][:20])
