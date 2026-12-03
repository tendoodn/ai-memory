"""Verify patch apply and exact-tree rollback without modifying the checkout."""
import argparse
import hashlib
import os
import subprocess
import tempfile
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('fixture', type=Path)
parser.add_argument('checkouts', nargs='+', type=Path)
options = parser.parse_args()
fixture = options.fixture.resolve()
path = 'docs/web/chat-friends-v1.js'
patch = fixture / 'proposal.patch'
for entry in (fixture / 'SHA256SUMS').read_text().splitlines():
    expected, name = entry.split(maxsplit=1)
    assert hashlib.sha256((fixture / name).read_bytes()).hexdigest() == expected, name
    print(f'PASS SHA256 {name}')

for checkout in options.checkouts:
    with tempfile.TemporaryDirectory(prefix='cw1-rollback-') as temp_dir:
        env = dict(os.environ, GIT_INDEX_FILE=str(Path(temp_dir) / 'index'))
        def git(*args):
            return subprocess.check_output(['git', '-C', str(checkout), *args], env=env)
        print(f'HEAD {git("rev-parse", "HEAD").decode().strip()}')
        original = git('rev-parse', 'HEAD^{tree}')
        git('read-tree', 'HEAD')
        assert git('show', f'HEAD:{path}') == (fixture / 'before.js').read_bytes()
        git('apply', '--cached', '--check', str(patch))
        git('apply', '--cached', str(patch))
        assert git('diff', '--cached', '--name-only', 'HEAD').decode().splitlines() == [path]
        assert git('show', f':{path}') == (fixture / 'after.js').read_bytes()
        proposal = git('write-tree')
        git('apply', '--cached', '--reverse', '--check', str(patch))
        git('apply', '--cached', '--reverse', str(patch))
        restored = git('write-tree')
        assert restored == original
        assert git('show', f':{path}') == (fixture / 'before.js').read_bytes()
        for name, value in [('PREIMAGE_TREE', original), ('PROPOSAL_TREE', proposal), ('ROLLBACK_TREE', restored)]:
            print(name, value.decode().strip())
        print('ROLLBACK PASS\n')
