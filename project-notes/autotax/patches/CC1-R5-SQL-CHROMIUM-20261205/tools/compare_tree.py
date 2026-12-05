"""Compare a directory's files (byte-exact, git blob hash) with a git tree path.
usage: compare_tree.py <repo> <rev> <tree_subdir or .> <dir> <out_json>
"""
import hashlib
import json
import os
import subprocess
import sys

GIT = r"C:\Program Files\Git\cmd\git.exe"
repo, rev, sub, root, out = sys.argv[1:6]
spec = rev if sub in (".", "") else f"{rev}:{sub}"
ls = subprocess.run([GIT, "-C", repo, "ls-tree", "-r", "--full-tree" if sub in (".", "") else "-r", spec],
                    capture_output=True, text=True, check=True).stdout
tree = {}
for line in ls.splitlines():
    meta, path = line.split("\t", 1)
    mode, typ, oid = meta.split()
    if typ == "blob":
        tree[path] = oid


def blob(p):
    data = open(p, "rb").read()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest(), hashlib.sha256(data).hexdigest(), len(data)


disk = {}
for d, _, files in os.walk(root):
    for f in files:
        full = os.path.join(d, f)
        disk[os.path.relpath(full, root).replace("\\", "/")] = blob(full)
same = sorted(p for p in disk if p in tree and disk[p][0] == tree[p])
diff = sorted(p for p in disk if p in tree and disk[p][0] != tree[p])
only_disk = sorted(p for p in disk if p not in tree)
only_tree = sorted(p for p in tree if p not in disk)
rep = {"repo": repo, "rev": rev, "sub": sub, "dir": root, "tree_files": len(tree), "disk_files": len(disk),
       "same": len(same), "differ": diff, "only_disk": only_disk, "only_tree": only_tree,
       "disk_sha256": {p: disk[p][1] for p in sorted(disk)}}
json.dump(rep, open(out, "w", encoding="utf-8"), indent=1)
print(json.dumps({k: (v if not isinstance(v, (list, dict)) else (v if len(v) < 15 else f"{len(v)} items"))
                  for k, v in rep.items() if k != "disk_sha256"}, indent=1))
