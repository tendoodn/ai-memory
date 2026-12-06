"""Update synthetic policy rows only. Do not modify captured SQL function bodies."""
import sys
from pathlib import Path

root, pre, post = map(Path, sys.argv[1:])
adaptations = {
    root / 'qa/legal_tests.py': [
        ("privacy_sha256,enabled)", "privacy_sha256,payment_sha256,enabled)"),
        ("repeat('d',64),true);", "repeat('d',64),repeat('e',64),true);"),
    ],
    root / 'qa/r5_legal.py': [
        ("privacy_sha256,enabled)", "privacy_sha256,payment_sha256,enabled)"),
        ("repeat('d',64),true);", "repeat('d',64),repeat('e',64),true);"),
    ],
    root / 'fixture/production-body-tests.sql': [
        ("privacy_sha256,enabled)", "privacy_sha256,payment_sha256,enabled)"),
        ("repeat('b',64),true);", "repeat('b',64),repeat('c',64),true);"),
    ],
}
for path, replacements in adaptations.items():
    src = path.read_text()
    for a, b in replacements:
        assert a in src, (path, a)
        src = src.replace(a, b)
    path.write_text(src)
template = pre.read_text()
changes = [
    ("-v privacy_sha256=...", "-v privacy_sha256=... -v payment_sha256=..."),
    ("       set_config('cc1.privacy_sha256', :'privacy_sha256', true);",
     "       set_config('cc1.privacy_sha256', :'privacy_sha256', true),\n       set_config('cc1.payment_sha256', :'payment_sha256', true);"),
    ("p text := current_setting('cc1.privacy_sha256');",
     "p text := current_setting('cc1.privacy_sha256');\n        m text := current_setting('cc1.payment_sha256');"),
    ("p !~ '^[0-9a-f]{64}$' then", "p !~ '^[0-9a-f]{64}$' or m !~ '^[0-9a-f]{64}$' then"),
    ("privacy_sha256, enabled)", "privacy_sha256, payment_sha256, enabled)"),
    ("values (v, t, p, true)", "values (v, t, p, m, true)"),
    ("and autotax_legal_private.policy_versions.privacy_sha256 = excluded.privacy_sha256;",
     "and autotax_legal_private.policy_versions.privacy_sha256 = excluded.privacy_sha256\n      and autotax_legal_private.policy_versions.payment_sha256 = excluded.payment_sha256;"),
    ("and terms_sha256 = t and privacy_sha256 = p)", "and terms_sha256 = t and privacy_sha256 = p and payment_sha256 = m)"),
]
for a, b in changes:
    assert template.count(a) == 1, a
    template = template.replace(a, b)
post.write_text(template)
