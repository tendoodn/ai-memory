"""Map md5 fingerprint guards in the A4 SQL bundle to catalog definitions."""
import glob
import json
import os
import re
import sys

bundle = sys.argv[1]
defs = {}
for t in ("production", "staging"):
    d = json.load(open(os.path.join(bundle, "catalog", f"{t}.json"), encoding="utf-8"))
    defs[t] = {f["md5"]: (f["schema"], f["name"], f["args"]) for f in d["definitions"]}
    defs[t + "_inv"] = {r["md5"]: (r["schema"], r["name"], r["args"]) for r in d["inventory"]["routines"]}

for f in sorted(glob.glob(os.path.join(bundle, "**", "*.sql"), recursive=True)):
    src = open(f, encoding="utf-8").read()
    hs = sorted(set(re.findall(r"'([0-9a-f]{32})'", src)))
    print("##", os.path.relpath(f, bundle), len(hs))
    for h in hs:
        tag = [k for k in ("production", "staging") if h in defs[k]]
        itag = [k for k in ("production_inv", "staging_inv") if h in defs[k]]
        name = None
        for k in ("production", "staging", "production_inv", "staging_inv"):
            if h in defs[k]:
                name = defs[k][h]
                break
        print("  ", h, "def=" + (",".join(tag) or "-"), "inv=" + (",".join(itag) or "-"), name[1] if name else "?")
