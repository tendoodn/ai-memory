$ErrorActionPreference = 'Stop'
$W = 'G:\AutoTax\work\cc1-pg17'
$D = 'G:\AutoTax\ai-memory\project-notes\autotax\patches\CC1-R4-SQLSEC-BACKEND-20261205'
if (Test-Path $D) { throw "exists: $D" }
New-Item -ItemType Directory -Force "$D\patches\sql\cc1", "$D\patches\sql\review-only", "$D\tools", "$D\runs" | Out-Null
Copy-Item "$W\bundle-r4\cc1\*" "$D\patches\sql\cc1\"
Copy-Item "$W\bundle-r4\review-only\*" "$D\patches\sql\review-only\"
Copy-Item "$W\out\bundle-r3-to-r4.patch", "$W\out\bundle-r4-to-r3-reverse.patch" "$D\patches\"
$git = 'C:\Program Files\Git\cmd\git.exe'
& $git diff --no-index "$W\bundle-cc1r\cc1\05-vault-ceremony-store.sql" "$W\bundle-r4\cc1\05-vault-ceremony-store.sql" --output="$D\patches\05-ceremony-store-r1-to-r2.diff"
# bundle-r4 manifest (every file, relative path)
$base = (Resolve-Path "$W\bundle-r4").Path
Get-ChildItem $base -Recurse -File | Sort-Object FullName | ForEach-Object {
  '{0}  {1}' -f (Get-FileHash $_.FullName).Hash.ToLower(), $_.FullName.Substring($base.Length + 1).Replace('\', '/')
} | Out-File -Encoding ascii "$D\patches\CANDIDATE-BUNDLE-R4-SHA256SUMS"
$tools = 'build_legal_migration.py','legal_fp.py','legal_tests.py','split_fn.py','run_r4.py','trial_align.py','maint_audit.py','ceremony_tests.py','ceremony-issuer-it.mjs','run_a4.py','trial_tests.py','build_fixture.py','writer_audit.py','writer_matrix.py','pack_r4.ps1'
foreach ($t in $tools) { Copy-Item "$W\tools\$t" "$D\tools\" }
foreach ($r in 'r4-sql','r4-sql-seq','r4-regression-266','ceremony-r2','trial-align-r1','legal-r1','legal-r2','maint-audit','writer-audit-r2') {
  Copy-Item -Recurse "$W\out\$r" "$D\runs\$r"
}
New-Item -ItemType Directory -Force "$D\runs\legal-fp", "$D\runs\cw1-review-r4" | Out-Null
Get-ChildItem "$W\out\legal-fp" -File | Copy-Item -Destination "$D\runs\legal-fp\"
Copy-Item "$W\out\r4-regression-266.console.txt" "$D\runs\r4-regression-266\console.txt"
Copy-Item "$W\out\cw1-webauthn-r4.tap" "$D\runs\cw1-review-r4\"
Copy-Item "$W\out\cw1-269222ff\reconcile-cc1-r4.json", "$W\out\cw1-269222ff\INPUT-REFS.txt", "$W\out\cw1-269222ff\SHA256SUMS" "$D\runs\cw1-review-r4\"
Get-ChildItem $D -Recurse -File | Measure-Object Length -Sum | ForEach-Object { "files=$($_.Count) bytes=$($_.Sum)" }
