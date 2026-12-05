"""Find the source of a live function fingerprint (md5(pg_get_functiondef)) in Git history (read-only).
Every historical CREATE of the function is loaded inside a rolled-back transaction on an isolated PG17 copy
of the catalog fixture and its fingerprint compared with the live ones A8 captured.
usage: fp_hunt.py <pg_bin> <fixture_sql> <out_json> <function_regex_name> <signature> <live_md5,...> <repo>...
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

PG_BIN, FIXTURE, OUT, NAME, SIG, LIVE = sys.argv[1:7]
REPOS = sys.argv[7:]
LIVE = LIVE.split(",")
GIT = r"C:\Program Files\Git\cmd\git.exe"
for k in list(os.environ):
    if k.startswith("PG"):
        del os.environ[k]
pat = re.compile(r"create\s+(or\s+replace\s+)?function\s+(public\.)?" + NAME + r"\s*\(.*?(\$([A-Za-z_]*)\$).*?\3\s*;",
                 re.I | re.S)
cands = {}
for repo in REPOS:
    commits = subprocess.run([GIT, "-C", repo, "log", "--all", "--format=%H", "-i", "-G", r"function\s+(public\.)?" + NAME],
                             capture_output=True, text=True).stdout.split()
    for h in commits:
        files = subprocess.run([GIT, "-C", repo, "grep", "-l", "-i", "-P", r"function\s+(public\.)?" + NAME, h],
                               capture_output=True, text=True, encoding="utf-8", errors="replace").stdout.splitlines()
        for f in files:
            path = f.split(":", 1)[1]
            data = subprocess.run([GIT, "-C", repo, "show", f"{h}:{path}"], capture_output=True).stdout.decode("utf-8", "replace")
            for m in pat.finditer(data):
                txt = m.group(0)
                key = hashlib.sha256(txt.encode()).hexdigest()
                cands.setdefault(key, {"text": txt, "where": []})["where"].append(f"{os.path.basename(repo)}@{h[:8]}:{path}")
print(f"{len(cands)} distinct CREATE texts")
lab = os.path.join(os.path.dirname(OUT), "fp-hunt-lab")
shutil.rmtree(lab, ignore_errors=True)
data_dir = os.path.join(lab, "db")
subprocess.run([os.path.join(PG_BIN, "initdb"), "-D", data_dir, "-U", "postgres", "-A", "trust", "--no-locale", "-E", "UTF8"],
               check=True, capture_output=True)
open(os.path.join(data_dir, "postgresql.auto.conf"), "a").write("listen_addresses='127.0.0.1'\nport=55861\n")
subprocess.run([os.path.join(PG_BIN, "pg_ctl"), "-D", data_dir, "-l", os.path.join(lab, "server.log"), "-w", "start"],
               check=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
psql = [os.path.join(PG_BIN, "psql"), "-h", "127.0.0.1", "-p", "55861", "-U", "postgres", "-X", "-q", "-At"]
try:
    subprocess.run(psql + ["-d", "postgres", "-c", "create database t;"], check=True, capture_output=True)
    subprocess.run(psql + ["-d", "t", "-f", FIXTURE], check=True, capture_output=True)
    rows = []
    for key, cnd in cands.items():
        sql = ("begin;\nset local check_function_bodies = off;\n" + cnd["text"] +
               f"\nselect md5(pg_get_functiondef(to_regprocedure('{SIG}')));\nrollback;\n")
        p = subprocess.run(psql + ["-d", "t", "-v", "ON_ERROR_STOP=1"], input=sql, capture_output=True, text=True, encoding="utf-8")
        md5 = (p.stdout.strip().splitlines() or [""])[-1]
        rows.append({"md5": md5 if p.returncode == 0 else None, "error": p.stderr.strip()[-200:] if p.returncode else "",
                     "match": md5 in LIVE, "where": sorted(set(cnd["where"]))[:12], "text_sha256": key})
    live_now = subprocess.run(psql + ["-d", "t", "-c", f"select md5(pg_get_functiondef(to_regprocedure('{SIG}')));"],
                              capture_output=True, text=True).stdout.strip()
finally:
    subprocess.run([os.path.join(PG_BIN, "pg_ctl"), "-D", data_dir, "-m", "fast", "-w", "stop"], capture_output=True)
    shutil.rmtree(lab, ignore_errors=True)
json.dump({"signature": SIG, "live": LIVE, "fixture_md5": live_now, "candidates": rows}, open(OUT, "w"), indent=1)
for r in rows:
    print(r["md5"], "MATCH" if r["match"] else "", r["where"][:2], r["error"][:80])
print("fixture body md5:", live_now)
