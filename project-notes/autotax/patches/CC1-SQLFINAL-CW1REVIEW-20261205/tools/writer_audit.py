"""CC1 all-writer audit (static part): catalog routines x source definitions x client call sites.

Inputs are read-only: the captured metadata catalogs (no application rows) and the exact CW1 Web/Add-on
clones. Output: writer-inventory.json + writer-inventory.md.

usage: writer_audit.py <bundle_dir> <web_clone> <addon_clone> <out_dir> <tax_sql_dir>
"""
import json
import os
import re
import sys

BUNDLE, WEB, ADDON, OUT, TAXSQL = sys.argv[1:6]
VAULT_TABLES = ["addon_mst_password_v118", "autotax_tendoo_identity_v1", "addon_profiles", "addon_mst_assignments",
                "autotax_mst_consent_v128", "addon_usage_modes", "addon_package_lots", "mst_vault_writer_fence_v1",
                "mst_vault_envelopes_v1", "mst_vault_challenges_v1"]
WRITE_RE = re.compile(r"(insert\s+into|update|delete\s+from|truncate(?:\s+table)?|merge\s+into)\s+(?:only\s+)?"
                      r"(?:(?:public|autotax_private)\s*\.\s*)?\"?(" + "|".join(VAULT_TABLES) + r")\b", re.I)
EPOCH_RE = re.compile(r"mst_vault_epoch\s*=", re.I)


def catalog(target):
    d = json.load(open(os.path.join(BUNDLE, "catalog", f"{target}.json"), encoding="utf-8"))
    return d["inventory"], {(x["schema"], x["name"], x["args"]): x for x in d["definitions"]}


def walk(root, exts, skip=("node_modules", ".git", "vendor", "deps")):
    for dp, dn, fn in os.walk(root):
        dn[:] = [x for x in dn if x not in skip]
        for f in fn:
            if f.endswith(exts):
                yield os.path.join(dp, f)


def migration_defs():
    """Latest CREATE [OR REPLACE] FUNCTION body per routine name in the Web clone migrations."""
    # Lowest to highest precedence; a later source overrides an earlier one for the same routine name.
    dirs = [("tax@517bb0df:docs/security/staging-baseline-20261115", os.path.join(TAXSQL, "docs", "security", "staging-baseline-20261115")),
            ("tax@517bb0df:addon-portal/supabase/migrations", os.path.join(TAXSQL, "addon-portal", "supabase", "migrations")),
            ("web:supabase/migrations", os.path.join(WEB, "supabase", "migrations"))]
    defs = {}
    fre = re.compile(r"create\s+(?:or\s+replace\s+)?function\s+(?:\"?(public|autotax_private)\"?\s*\.\s*)?\"?(\w+)\"?\s*\(",
                     re.I)
    for label, mig in dirs:
        if not os.path.isdir(mig):
            continue
        for f in sorted(os.listdir(mig)):
            if not f.endswith(".sql"):
                continue
            text = open(os.path.join(mig, f), encoding="utf-8", errors="replace").read()
            ms = list(fre.finditer(text))
            for i, m in enumerate(ms):
                body = text[m.start(): ms[i + 1].start() if i + 1 < len(ms) else len(text)]
                defs[m.group(2).lower()] = {"file": f"{label}/{f}", "body": body}
    return defs


def writes(body):
    t = sorted({m.group(2).lower() for m in WRITE_RE.finditer(body or "")})
    if EPOCH_RE.search(body or "") and "addon_profiles" not in t:
        t.append("addon_profiles(epoch)")
    return t


def client_sites():
    rpc = re.compile(r"""\.rpc\(\s*['"`](\w+)['"`]|/rest/v1/rpc/(\w+)|rpc\(\s*[\w.]*\s*,\s*['"`](\w+)['"`]""")
    frm = re.compile(r"""\.from\(\s*['"`](\w+)['"`]\s*\)([^;]{0,160})""", re.S)
    rest = re.compile(r"""/rest/v1/(\w+)""")
    out = []
    for name, root in (("web", WEB), ("addon", ADDON)):
        for p in walk(root, (".js", ".mjs", ".cjs", ".ts", ".html")):
            rel = os.path.relpath(p, root).replace("\\", "/")
            if rel.startswith(("qa/", "test", "docs/vendor")) or "/test/" in rel or rel.endswith(".test.mjs"):
                continue
            try:
                text = open(p, encoding="utf-8", errors="replace").read()
            except OSError:
                continue
            for m in rpc.finditer(text):
                fn = next(g for g in m.groups() if g)
                out.append({"repo": name, "file": rel, "line": text.count("\n", 0, m.start()) + 1, "kind": "rpc",
                            "target": fn})
            for m in frm.finditer(text):
                if m.group(1) in VAULT_TABLES:
                    op = re.search(r"\.(insert|update|upsert|delete|select)\(", m.group(2))
                    out.append({"repo": name, "file": rel, "line": text.count("\n", 0, m.start()) + 1,
                                "kind": "table", "target": m.group(1), "op": op.group(1) if op else "?"})
            for m in rest.finditer(text):
                if m.group(1) in VAULT_TABLES:
                    out.append({"repo": name, "file": rel, "line": text.count("\n", 0, m.start()) + 1,
                                "kind": "rest", "target": m.group(1)})
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    mdefs = migration_defs()
    sites = client_sites()
    called = {}
    for s in sites:
        if s["kind"] == "rpc":
            called.setdefault(s["target"].lower(), []).append(f'{s["repo"]}:{s["file"]}:{s["line"]}')
    report = {"targets": {}, "client_sites": sites}
    md = ["# CC1 all-writer inventory (static)", "",
          "Sources: captured metadata catalogs (read-only, no rows); Web clone migrations; Web/Add-on call sites.", ""]
    for target in ("production", "staging"):
        inv, defs = catalog(target)
        rows = []
        for r in sorted(inv["routines"], key=lambda x: (x["schema"], x["name"], x["args"])):
            key = (r["schema"], r["name"], r["args"])
            body = defs.get(key, {}).get("definition")
            src = "catalog-definition" if body else None
            if not body and r["name"].lower() in mdefs:
                body, src = mdefs[r["name"].lower()]["body"], "migration:" + mdefs[r["name"].lower()]["file"]
            acl = r.get("acl") or "default(PUBLIC)"
            execs = sorted({g.split("=")[0] or "PUBLIC" for g in acl.strip("{}").split(",") if "=X" in g or "=X*" in g}) \
                if r.get("acl") else ["PUBLIC(default)"]
            rows.append({"routine": f'{r["schema"]}.{r["name"]}({r["args"]})', "secdef": r["security_definer"],
                         "writes_detected_catalog": r["writes_detected"], "executors": execs,
                         "writes": writes(body) if body else None, "source": src or "UNRESOLVED",
                         "client_calls": called.get(r["name"].lower(), [])})
        tables = [{"table": f'{t["schema"]}.{t["name"]}', "acl": t["acl"], "rls": t["rls"],
                   "force_rls": t.get("force_rls"), "triggers": [x["definition"] for x in (t.get("triggers") or [])]}
                  for t in inv["tables"]]
        pol = [{"table": p["tablename"], "policy": p["policyname"], "cmd": p["cmd"], "roles": p["roles"]}
               for p in inv["policies"]]
        report["targets"][target] = {"routines": rows, "tables": tables, "policies": pol,
                                     "public_exec": inv["public_exec"]}
        md += [f"## {target}", "", f"Routines referencing vault/rights tables: {len(rows)} "
               f"(catalog writes_detected={sum(1 for x in rows if x['writes_detected_catalog'])}); "
               f"unresolved source: {sum(1 for x in rows if x['source'] == 'UNRESOLVED')}", "",
               "| routine | secdef | executors | writes (source) | client call sites |", "|---|---|---|---|---|"]
        for x in rows:
            md.append(f'| `{x["routine"]}` | {x["secdef"]} | {", ".join(x["executors"])} | '
                      f'{", ".join(x["writes"]) if x["writes"] is not None else "?"} ({x["source"]}) | '
                      f'{len(x["client_calls"])} |')
        md += ["", "### Table privileges / RLS / triggers (catalog)", ""]
        for t in tables:
            md.append(f'- `{t["table"]}` rls={t["rls"]} acl=`{t["acl"]}` triggers={len(t["triggers"])}')
        md += ["", "### Policies", ""] + [f'- {p["table"]}.{p["policy"]} {p["cmd"]} {p["roles"]}' for p in pol]
        md += ["", f'PUBLIC-executable: {[x["schema"] + "." + x["name"] for x in inv["public_exec"]]}', ""]
    md += ["## Client direct table access to vault/rights tables", "",
           "| repo | file:line | kind | target | op |", "|---|---|---|---|---|"]
    for s in sites:
        if s["kind"] != "rpc":
            md.append(f'| {s["repo"]} | {s["file"]}:{s["line"]} | {s["kind"]} | {s["target"]} | {s.get("op", "")} |')
    json.dump(report, open(os.path.join(OUT, "writer-inventory.json"), "w", encoding="utf-8"), indent=1)
    open(os.path.join(OUT, "writer-inventory.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("\n".join(md[:12]))
    for target in ("production", "staging"):
        rs = report["targets"][target]["routines"]
        print(target, "routines", len(rs), "unresolved", sum(1 for x in rs if x["source"] == "UNRESOLVED"),
              "auth-exec writers", sum(1 for x in rs if x["writes"] and any(e in ("authenticated", "anon", "PUBLIC", "PUBLIC(default)") for e in x["executors"])))
    print("client non-rpc sites", sum(1 for s in sites if s["kind"] != "rpc"))


main()
