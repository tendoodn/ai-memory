$ErrorActionPreference = 'Stop'
$W = 'G:\AutoTax\work\cc1-pg17'
$R = 'G:\AutoTax\work\cc1-r5'
$D = 'G:\AutoTax\ai-memory\project-notes\autotax\patches\CC1-R5-SQL-CHROMIUM-20261205'
if (Test-Path $D) { throw "exists: $D" }
New-Item -ItemType Directory -Force "$D\patches\sql\cc1", "$D\patches\sql\review-only", "$D\tools\chromium-qa", "$D\runs", "$D\candidate" | Out-Null
Copy-Item "$W\bundle-r5\cc1\*" "$D\patches\sql\cc1\"
Copy-Item "$W\bundle-r5\review-only\*" "$D\patches\sql\review-only\"
Copy-Item "$W\out\bundle-r4-to-r5.patch", "$W\out\bundle-r5-to-r4-reverse.patch" "$D\patches\"
Copy-Item "$R\life-runs\cw1-qa-windows-adapted.patch" "$D\patches\"
$base = (Resolve-Path "$W\bundle-r5").Path
Get-ChildItem $base -Recurse -File | Sort-Object FullName | ForEach-Object {
  '{0}  {1}' -f (Get-FileHash -LiteralPath $_.FullName).Hash.ToLower(), $_.FullName.Substring($base.Length + 1).Replace('\', '/')
} | Out-File -Encoding ascii "$D\patches\CANDIDATE-BUNDLE-R5-SHA256SUMS"
# exact candidates (Add-on: A8 intake overlay on addon-test; Web: 4c1d279a + A8-web-cache-revision.patch)
foreach ($c in @(@{n = 'ADDON'; p = "$R\candidate-addon" }, @{n = 'WEB-DOCS'; p = "$R\candidate-web\docs" })) {
  $b = (Resolve-Path $c.p).Path
  Get-ChildItem $b -Recurse -File | Sort-Object FullName | ForEach-Object {
    '{0}  {1}' -f (Get-FileHash -LiteralPath $_.FullName).Hash.ToLower(), $_.FullName.Substring($b.Length + 1).Replace('\', '/')
  } | Out-File -Encoding ascii "$D\candidate\CANDIDATE-$($c.n)-SHA256SUMS"
}
Copy-Item "$R\A8-web-cache-revision.patch", "$R\A8-addon-cache-revision.patch" "$D\candidate\"
$tools = 'r5_ceremony.py', 'ceremony-issuer-it-r5.mjs', 'r5_trial09.py', 'fp_hunt.py', 'build_legal_migration_r5.py', 'r5_legal.py', 'r5_admin.py', 'ceremony_tests.py', 'legal_tests.py', 'pack_r5.ps1'
foreach ($t in $tools) { Copy-Item "$W\tools\$t" "$D\tools\" }
Copy-Item "$R\tools\compare_tree.py" "$D\tools\"
Copy-Item "$R\chromium-qa\qa-chromium.cjs", "$R\chromium-qa\qa-sw-restart.cjs", "$R\chromium-qa\netlog-summary.cjs", "$R\chromium-qa\local-test.crt" "$D\tools\chromium-qa\"
foreach ($run in 'r5-ceremony', 'r5-ceremony-run1-harness-bug', 'r5-trial09', 'r5-legal-fp', 'r5-legal-regression', 'r5-legal-regression-run1-guard-too-broad', 'r5-legal', 'r5-legal-run1-harness-bug', 'r5-admin') {
  Copy-Item -Recurse "$W\out\$run" "$D\runs\$run"
}
Copy-Item -Recurse "$R\life-runs" "$D\runs\cw1-lifecycle-chromium159"
New-Item -ItemType Directory -Force "$D\runs\chromium-qa" | Out-Null
foreach ($run in 'run1-harness-signin-redirect', 'run2-harness-sw-cert', 'run3-harness-predicates', 'run4', 'run4-r1b-run1-status-sampled-late', 'run4-r1b-run2-panel-rewakes', 'run4-r1b-run3-cdp-on-closed-tab', 'run4-r1b') {
  Copy-Item -Recurse "$R\chromium-qa\$run" "$D\runs\chromium-qa\$run"
}
Copy-Item "$R\chromium-qa\run4-console.log" "$D\runs\chromium-qa\run4\console.log"
Copy-Item "$R\chromium-qa\run4-r1b-console.log" "$D\runs\chromium-qa\run4-r1b\console.log"
# raw net-logs stay local (they carry this machine's own public address); netlog-summary.json keeps their SHA256
Get-ChildItem "$D\runs\chromium-qa" -Recurse -File -Filter 'netlog-*.json' | Where-Object Name -ne 'netlog-summary.json' | Remove-Item -Force
# this machine's own socket addresses, read from the raw net-logs at pack time (never written as a literal)
$local = @(Get-ChildItem "$R\chromium-qa" -Recurse -File -Filter 'netlog-*.json' | Where-Object Name -ne 'netlog-summary.json' |
  Select-String -Pattern '"address":"\[([0-9a-f:]+)\]:\d+"' -AllMatches | ForEach-Object { $_.Matches } | ForEach-Object { $_.Groups[1].Value } |
  Where-Object { $_ -notlike '2001:4860:*' -and $_ -ne '::1' } | Sort-Object -Unique)
"local socket addresses to redact: $($local.Count)"
Get-ChildItem $D -Recurse -File -Include *.json, *.jsonl, *.log, *.md, *.txt | ForEach-Object {
  $t = [IO.File]::ReadAllText($_.FullName); $o = $t
  foreach ($ip in $local) { $t = $t.Replace($ip, 'LOCAL-IPV6-REDACTED') }
  if ($t -ne $o) { [IO.File]::WriteAllText($_.FullName, $t); "redacted $($_.FullName.Substring($D.Length))" }
}
foreach ($ip in $local) { if (Get-ChildItem $D -Recurse -File | Select-String -SimpleMatch $ip -List) { throw 'local address still present' } }
# never ship lab clusters, TEST profile or the throwaway TLS private key
Get-ChildItem $D -Recurse -Directory -Filter lab | Remove-Item -Recurse -Force
if (Get-ChildItem $D -Recurse -File -Filter *.key) { throw 'private key in package' }
Copy-Item "$R\REPORT-A8-CW1.md", "$R\SESSION-RECOVERY.md" "$D\"
# SHA256SUMS over the exact bytes committed (ai-memory checkout uses core.autocrlf=false for this branch)
$dl = (Resolve-Path $D).Path
Get-ChildItem $dl -Recurse -File | Where-Object Name -ne 'SHA256SUMS' | Sort-Object FullName | ForEach-Object {
  '{0}  {1}' -f (Get-FileHash -LiteralPath $_.FullName).Hash.ToLower(), $_.FullName.Substring($dl.Length + 1).Replace('\', '/')
} | Out-File -Encoding ascii "$D\SHA256SUMS"
Get-ChildItem $D -Recurse -File | Measure-Object Length -Sum | ForEach-Object { "files=$($_.Count) bytes=$($_.Sum)" }
