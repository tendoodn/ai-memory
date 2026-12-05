"""CC1 maintenance audit for the operational Vault TRUNCATE restriction (static, exact Git trees, read-only).

Sources (git grep at exact commits, no checkout): Web cd2870ca, Add-on 51429508, tax 517bb0df (+ full tax/hddv
history for TRUNCATE in *.sql). Catalog: A4 production/staging JSON (FK/trigger/ACL).
Patterns: TRUNCATE, session_replication_role, DISABLE/ENABLE REPLICA TRIGGER, dynamic SQL (EXECUTE format/%I),
mass GRANT that would re-add TRUNCATE, cron schedules, client bulk delete on Vault tables, FK into Vault tables.
usage: maint_audit.py <out_dir>
"""
import json
import os
import re
import subprocess
import sys

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
GIT = r"C:\Program Files\Git\cmd\git.exe"
TREES = [("web", r"G:\AutoTax\work\cc1-review\web", "cd2870ca0007679a1cb815e5ce2fe06dba0ede6f"),
         ("addon", r"G:\AutoTax\work\cc1-review\addon", "51429508ef9c022df633bec549f6569ad2d20dbb"),
         ("tax", r"G:\AutoTax\tax", "517bb0df5ccbec333bdb17c1c892dc2c6da50b4d")]
VAULT = r"(addon_profiles|addon_mst_password_v118|autotax_tendoo_identity_v1)"
PATTERNS = {
    "truncate_sql": (r"\btruncate\b", "*.sql *.ts *.mjs *.js *.py *.sh *.toml".split()),
    "replication_role": (r"session_replication_role", None),
    "trigger_toggle": (r"(disable|enable)\s+(replica\s+|always\s+)?trigger", None),
    "dynamic_sql": (r"execute\s+format\s*\(|execute\s+'[^']*%[IsL]|EXECUTE\s+v_[a-z_]+\s*;", ["*.sql"]),
    "mass_grant": (r"grant\s+(all|truncate)[^;]*on\s+(all\s+tables|table)", ["*.sql"]),
    "default_priv": (r"alter\s+default\s+privileges", ["*.sql"]),
    "cron": (r"cron\.schedule|pg_cron", None),
    "client_vault_delete": (r"from\(\s*['\"]" + VAULT + r"['\"]\s*\)[^;]{0,200}\.delete\(", ["*.js", "*.mjs", "*.ts", "*.html"]),
    "fk_into_vault": (r"references\s+(public\.)?" + VAULT, ["*.sql"]),
}
JS_NOISE = re.compile(r"(\.truncate\(|truncate[A-Z_]|[a-z]Truncate|text-overflow|truncateText|truncated|truncation|"
                      r"\"truncate\"|'truncate'|truncate:|truncateMiddle|//.*truncate|\* .*truncate)", re.I)


def grep(repo, rev, pat, globs):
    args = [GIT, "-C", repo, "grep", "-n", "-I", "-i", "-P", pat, rev]
    if globs:
        args += ["--"] + globs
    p = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode not in (0, 1):
        return None, p.stderr.strip()
    return [l for l in p.stdout.splitlines() if l], ""


report = {"trees": [], "hits": {}, "errors": [], "history": {}, "catalog": {}}
for name, repo, rev in TREES:
    head = subprocess.run([GIT, "-C", repo, "rev-parse", f"{rev}^{{tree}}"], capture_output=True, text=True).stdout.strip()
    report["trees"].append({"name": name, "commit": rev, "tree": head})
    for key, (pat, globs) in PATTERNS.items():
        lines, err = grep(repo, rev, pat, globs)
        if lines is None:
            report["errors"].append(f"{name}/{key}: {err[:300]}")
            continue
        kept = []
        for l in lines:
            body = l.split(":", 3)[-1] if l.count(":") >= 3 else l
            sqlish = l.split(":", 2)[1].endswith(".sql") if ":" in l else False
            if key == "truncate_sql" and not sqlish and JS_NOISE.search(body):
                continue
            kept.append(l[:400])
        report["hits"][f"{name}/{key}"] = kept

# Whole history: any SQL file ever containing TRUNCATE on a Vault table (tax + hddv).
for name, repo in (("tax", r"G:\AutoTax\tax"), ("hddv", r"G:\AutoTax\hddv")):
    p = subprocess.run([GIT, "-C", repo, "log", "--all", "--format=%h %ad %s", "--date=short", "-G",
                        r"(?i)truncate[^;]*" + VAULT, "--", "*.sql"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    report["history"][name] = p.stdout.splitlines()[:50]

for env in ("production", "staging"):
    cat = json.load(open(rf"G:\AutoTax\work\cc1-pg17\bundle-cc1r\catalog\{env}.json", encoding="utf-8"))
    rows = []
    for t in cat["inventory"]["tables"]:
        cons = t.get("constraints") or []
        if isinstance(cons, str):
            cons = json.loads(cons.replace("'", '"')) if cons.startswith("[") else []
        for c in cons:
            d = c.get("definition", "")
            if "FOREIGN KEY" in d:
                rows.append({"table": f"{t.get('schema', 'public')}.{t['name']}", "constraint": c["name"], "definition": d})
        rows.append({"table": f"{t.get('schema', 'public')}.{t['name']}", "acl": t.get("acl"), "triggers": t.get("triggers")})
    report["catalog"][env] = rows

json.dump(report, open(os.path.join(OUT, "maintenance-audit.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
md = ["# CC1 maintenance audit — operational Vault TRUNCATE (static, exact trees)", ""]
for t in report["trees"]:
    md.append(f"- {t['name']} commit `{t['commit']}` tree `{t['tree']}`")
md += ["", "| tree/pattern | hits |", "|---|---|"]
for k, v in report["hits"].items():
    md.append(f"| {k} | {len(v)} |")
md += ["", "## Hit lines (raw, git grep)", ""]
for k, v in report["hits"].items():
    if v:
        md.append(f"### {k}")
        md += ["```"] + v[:80] + ["```", ""]
md += ["## History: SQL ever matching TRUNCATE ... <vault table>", ""]
for k, v in report["history"].items():
    md.append(f"- {k}: {len(v)} commit(s)")
    md += [f"  - {x}" for x in v]
md += ["", "## Errors", ""] + [f"- {e}" for e in report["errors"]] + ["- none" if not report["errors"] else ""]
md += ["", "## Catalog FK / ACL / triggers (A4 read-only JSON)", ""]
for env, rows in report["catalog"].items():
    md.append(f"### {env}")
    for r in rows:
        md.append("- " + json.dumps(r, ensure_ascii=False)[:500])
open(os.path.join(OUT, "maintenance-audit.md"), "w", encoding="utf-8", newline="\n").write("\n".join(md) + "\n")
print({k: len(v) for k, v in report["hits"].items()}, "errors", len(report["errors"]), "history",
      {k: len(v) for k, v in report["history"].items()})
