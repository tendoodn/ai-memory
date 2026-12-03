from pathlib import Path
from hashlib import sha1, sha256
import json

root = Path(__file__).resolve().parents[1]

def obj(kind, data):
    return sha1(f'{kind} {len(data)}\0'.encode() + data).hexdigest()

def tree(index):
    nodes = {}
    for path, (mode, blob) in index.items():
        cursor = nodes
        parts = path.split('/')
        for directory in parts[:-1]:
            cursor = cursor.setdefault(directory, {})
        cursor[parts[-1]] = (mode, blob)
    def encode(node):
        entries = sorted(node.items(), key=lambda entry: (entry[0] + ('/' if isinstance(entry[1], dict) else '')).encode())
        payload = bytearray()
        for name, value in entries:
            mode, blob = ('40000', encode(value)) if isinstance(value, dict) else value
            payload.extend(f'{mode} {name}\0'.encode() + bytes.fromhex(blob))
        return obj('tree', payload)
    return encode(nodes)

pristine = {row['path']:(row['mode'], row['sha']) for row in json.loads((root/'inputs/pristine-inventory.json').read_text())}
physical = {}
for line in (root/'inputs/web562-inventory.tsv').read_text().splitlines():
    mode, blob, digest, path = line.split(' ', 3)
    physical[path] = (mode, blob, digest)
base = {p:(m, b) for p, (m, b, _) in physical.items()}
assert len(pristine) == len(base) == 562
assert pristine.keys() == base.keys()
assert tree(pristine) == 'f0473aaef19787c88b167af04e640dd62af821f8'
assert tree(base) == 'e321ca35378550a0cab27b96f6f7a2d3560ce47f'
print(f'pristine manifest {tree(pristine)} and Web562 manifest {tree(base)} PASS, 562 paths each')

changed = [p for p in base if base[p] != pristine[p]]
for p in changed:
    assert (root/'pristine'/p).is_file() and (root/'base'/p).is_file(), p
print(f'DRAFT2 changed bytes verified {len(changed)}/{len(changed)}')
for folder, index in [('pristine', pristine), ('base', base)]:
    directory = root/folder
    verified = 0
    for f in directory.rglob('*'):
        if f.is_file():
            p = str(f.relative_to(directory))
            data = f.read_bytes()
            mode = '100755' if f.stat().st_mode & 0o111 else '100644'
            assert index[p] == (mode,obj('blob', data)), p
            if folder == 'base':
                assert sha256(data).hexdigest() == physical[p][2], p
            verified += 1
    print(f'{folder} physical blobs + modes {verified}/562 PASS for available paths')

for folder, expected, files in [
    ('prior', None, ['docs/sw.js','docs/lite/sw.js']),
    ('stage-graph','4e1985d9096811092149cfcf208b7c37cf070a59',['docs/sw.js','docs/lite/sw.js']),
    ('candidate','9529dcc5ee9f87ce5522016fc14a7aa72a96c56e',['docs/sw.js','docs/lite/sw.js','docs/index.html','docs/lite/index.html','docs/web/invoice-cache-v120.js'])
]:
    index = base.copy()
    directory = root/folder
    for p in files:
        data = (directory/p).read_bytes()
        blob = obj('blob', data)
        index[p] = (base[p][0], blob)
        print(f'{folder} {blob} {sha256(data).hexdigest()} {p}')
    if expected:
        assert tree(index) == expected, (folder,tree(index),expected)
    assert sum(index[p] != base[p] for p in index) == len(files)
    print(f'{folder} manifest tree {tree(index)} PASS, {len(files)} changes from Web562, {len(index)} paths')
