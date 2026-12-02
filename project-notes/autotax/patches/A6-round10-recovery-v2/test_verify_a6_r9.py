import io, unittest, warnings, zipfile
from verify_a6_r9 import verify, digest

class Admission(unittest.TestCase):
    def fixture(self, rows=None, manifest=None):
        rows = rows if rows is not None else [('A2-CONTRACT-ROUND9.md', b'fixture contract'), ('source.js', b'fixture source')]
        manifest = manifest if manifest is not None else ''.join(f'{digest(b)}  {n}\n' for n,b in rows).encode()
        b = io.BytesIO()
        with warnings.catch_warnings(), zipfile.ZipFile(b,'w') as z:
            warnings.simplefilter('ignore', UserWarning)
            for n,data in rows: z.writestr(n,data)
            z.writestr('SHA256SUMS',manifest)
        raw = b.getvalue()
        return raw, dict(outer=digest(raw),size=len(raw),manifest_hash=digest(manifest),count=len(rows))
    def reject(self, expected, raw, args):
        with self.assertRaisesRegex(ValueError,expected): verify(raw,**args)
    def test_valid_synthetic(self):
        raw,args = self.fixture(); self.assertEqual(verify(raw,**args)['inner_verified'],2)
    def test_pinned_production_rejects_fixture(self):
        raw,_ = self.fixture()
        with self.assertRaisesRegex(ValueError,'outer size'): verify(raw)
    def test_outer_digest(self):
        raw,args = self.fixture(); args['outer']='0'*64; self.reject('outer SHA256',raw,args)
    def test_manifest_digest(self):
        raw,args = self.fixture(); args['manifest_hash']='0'*64; self.reject('manifest SHA256',raw,args)
    def test_inner_digest(self):
        rows=[('A2-CONTRACT-ROUND9.md',b'a'),('source.js',b'b')]; raw,args=self.fixture(rows, f'{digest(b"a")}  A2-CONTRACT-ROUND9.md\n{digest(b"c")}  source.js\n'.encode()); self.reject('inner SHA256',raw,args)
    def test_unlisted_entry(self):
        rows=[('A2-CONTRACT-ROUND9.md',b'a'),('source.js',b'b')]; raw,args=self.fixture(rows, f'{digest(b"a")}  A2-CONTRACT-ROUND9.md\n'.encode()); self.reject('coverage',raw,args)
    def test_duplicate_entry(self):
        raw,args=self.fixture([('A2-CONTRACT-ROUND9.md',b'a'),('A2-CONTRACT-ROUND9.md',b'a')]); self.reject('duplicate',raw,args)
    def test_traversal(self):
        raw,args=self.fixture([('A2-CONTRACT-ROUND9.md',b'a'),('../source.js',b'b')]); self.reject('unsafe entry',raw,args)
    def test_no_contract(self):
        raw,args=self.fixture([('source.js',b'a'),('test.js',b'b')]); self.reject('contract absent',raw,args)
    def test_duplicate_contract(self):
        raw,args=self.fixture([('A2-CONTRACT-ROUND9.md',b'a'),('nested/A2-CONTRACT-ROUND9.md',b'b')]); self.reject('contract absent or ambiguous',raw,args)

if __name__ == '__main__': unittest.main(verbosity=2)
