"""Verify the approved UI patch postimages, Add-on payload and active cache assets."""
import hashlib
import json
from pathlib import Path
import re
import subprocess

root = Path(__file__).resolve().parents[1]
ui = Path("/workspace/cw1-team3-final-core/ui")
def digest(data):
    return hashlib.sha256(data).hexdigest()

inputs = {
    "web-ui-existing.patch": "5fe660b14af741d3b5c424a79a693e484a5d1be528449f6d46b0a6a9c4ce768e",
    "addon-ui-cumulative.patch": "cdc543c5936979f193c7457186f3462a0366117df9b258f856fe0f56f44e3463",
}
for path, expected in inputs.items():
    assert digest((ui/path).read_bytes()) == expected
print("Approved A8 patch SHA256 2/2 PASS")

approved_web = [item for item in json.loads((ui/"R1-MANIFEST.json").read_text())["per_file"] if item["path"].startswith("docs/")]
cache = {"docs/index.html","docs/lite/index.html","docs/sw.js","docs/lite/sw.js"}
for item in approved_web:
    data = (root/"web"/item["path"]).read_bytes()
    if item["path"] in cache:
        data = data.replace(b"mst-sync.js?v=20261205-final-core1",b"mst-sync.js?v=20261205-auto-vault1")
        data = data.replace(b"20261205-final-core1",b"20261205-a8-ui1")
    assert digest(data) == item["after"], item["path"]
print(f"Approved Web UI postimages {len(approved_web)}/{len(approved_web)} including approved cache-only reconciliation")

manifest = root/"logs/addon-cc1-original-sha256.txt"
lines = manifest.read_text().splitlines()
manifest_out, differences = [], []
for line in lines:
    previous, name = line.split("  ",1)
    actual = digest((root/"addon"/name).read_bytes())
    manifest_out.append(actual+"  "+name)
    if actual != previous:
        differences.append(name)
assert set(differences) == {"background.js","web/interactive-hover-v1.css"}
approved_pair = digest(("\r\n".join(manifest_out)+"\r\n").encode())
assert approved_pair == "71149adbc39324cfa3aa912c3a7c15a33be6319c72f0a4fbffe8b40520a41773"
(root/"logs/addon-p1-manifest-sha256.txt").write_bytes(("\r\n".join(manifest_out)+"\r\n").encode())
print(f"Add-on A8 intended manifest {len(lines)}/{len(lines)} hash {approved_pair}")
print("Historical CC1 manifest differs exactly on the two known R1 files")

docs = root/"web/docs"
tag = "20261205-final-core1"
asset_re = re.compile(r"""(/[A-Za-z0-9._/-]+\?v="""+tag+r""")""")
for name, sw in (("index.html","sw.js"),("lite/index.html","lite/sw.js")):
    html = (docs/name).read_text()
    worker = (docs/sw).read_text()
    assert not re.search("20261205-a8-ui1|mst-sync.js\\?v=20261205-auto-vault1",html+worker)
    assert tag in worker.splitlines()[0] or tag in worker.splitlines()[3]
    assets = set(asset_re.findall(html))
    assert assets and all(asset in worker for asset in assets), (name, sorted(a for a in assets if a not in worker))
    assert all((docs/asset[1:].split("?")[0]).is_file() for asset in assets)
    for target in ("mst-sync.js",):
        assert f"/{target}?v={tag}" in worker
    print(f"Cache parity {name} and {sw}: {len(assets)} versioned UI and core references")
for project in ("web","addon"):
    base = root/project
    for name in subprocess.check_output(["git","diff","--name-only","HEAD^"],cwd=base,text=True).splitlines():
        if name.endswith((".js",".mjs")):
            subprocess.run(["node","--check",name],cwd=base,check=True)
subprocess.run(["node","--check",str(docs/"web/date-range-picker-v1.js")],check=True)
print("Scope syntax PASS")
