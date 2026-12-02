"""Offline, read-only evidence admission; not a product test or installer."""
import argparse, hashlib, io, json, re, stat, zipfile
from pathlib import Path, PurePosixPath

OUTER = '6c159734c4686a1c59227027172e3d84ad1ae6b391c062e692e73f1a4df770d5'
MANIFEST = 'ff1ea98612add1e8367a0736e6deba94a1f185b78d71c50d0817cb3f0a57d4ec'
SIZE = 258741
MAX_UNPACKED = 64 * 1024 * 1024

def digest(b): return hashlib.sha256(b).hexdigest()

def require(ok, reason):
    if not ok: raise ValueError(reason)

def safe_name(name):
    p = PurePosixPath(name)
    return bool(name) and not p.is_absolute() and '\\' not in name and ':' not in name and all(x not in ('', '.', '..') for x in name.split('/'))

def verify(raw, outer=OUTER, size=SIZE, manifest_hash=MANIFEST, count=29):
    require(len(raw) == size, 'outer size mismatch')
    require(digest(raw) == outer, 'outer SHA256 mismatch')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        entries = z.infolist()
        names = [x.filename for x in entries]
        require(len(entries) == count + 1 and len(set(names)) == len(names), 'entry count or duplicate')
        require(all(safe_name(x.filename) and not x.is_dir() and not (x.flag_bits & 1) and stat.S_IFMT(x.external_attr >> 16) in (0, stat.S_IFREG) for x in entries), 'unsafe entry')
        require(sum(x.file_size for x in entries) <= MAX_UNPACKED, 'unpacked size limit')
        require('SHA256SUMS' in names, 'root manifest missing')
        manifest = z.read('SHA256SUMS')
        require(digest(manifest) == manifest_hash, 'manifest SHA256 mismatch')
        expected = {}
        for line in manifest.decode('utf-8').splitlines():
            m = re.fullmatch(r'([0-9a-fA-F]{64}) [ *](.+)', line)
            require(m is not None, 'invalid manifest line')
            name = m[2].removeprefix('./')
            require(safe_name(name) and name != 'SHA256SUMS' and name not in expected, 'invalid manifest path')
            expected[name] = m[1].lower()
        require(len(expected) == count and set(expected) == set(names) - {'SHA256SUMS'}, 'manifest coverage mismatch')
        for name, sha in expected.items():
            require(digest(z.read(name)) == sha, 'inner SHA256 mismatch: ' + name)
        contract = [x for x in expected if PurePosixPath(x).name == 'A2-CONTRACT-ROUND9.md']
        require(len(contract) == 1, 'exact contract absent or ambiguous')
        require(z.testzip() is None, 'CRC mismatch')
        return {'outer_sha256': outer, 'manifest_sha256': manifest_hash, 'inner_verified': count, 'contract_path': contract[0], 'contract_sha256': expected[contract[0]], 'crc': 'PASS', 'scope': 'archive admission only; no tree or runtime acceptance'}

def main():
    p = argparse.ArgumentParser(); p.add_argument('archive', type=Path); a = p.parse_args()
    try:
        require(a.archive.stat().st_size == SIZE, 'outer size mismatch')
        print(json.dumps(verify(a.archive.read_bytes()), sort_keys=True))
    except (OSError, ValueError, RuntimeError, zipfile.BadZipFile, NotImplementedError) as e:
        print(json.dumps({'status': 'BLOCKED', 'reason': str(e)})); return 2
    return 0

if __name__ == '__main__': raise SystemExit(main())
