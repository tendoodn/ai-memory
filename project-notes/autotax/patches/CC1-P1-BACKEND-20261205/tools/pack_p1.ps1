$ErrorActionPreference = 'Stop'
$W = 'G:\AutoTax\work\cc1-pg17'
$R = 'G:\AutoTax\work\cc1-r5'
$P = 'G:\AutoTax\work\cc1-p1'
$D = 'G:\AutoTax\ai-memory\project-notes\autotax\patches\CC1-P1-BACKEND-20261205'
if (Test-Path $D) { throw "exists: $D" }
New-Item -ItemType Directory -Force "$D\cc1", "$D\patch", "$D\tools\chromium-qa", "$D\runs\mv3", "$D\cw1-review" | Out-Null
Copy-Item "$W\bundle-p1\cc1\10-p1-backend-red2-red3-l3.sql", "$W\bundle-p1\cc1\10-p1-backend-red2-red3-l3-rollback.sql" "$D\cc1\"
Copy-Item "$P\patch\*.patch" "$D\patch\"
foreach ($t in 'build_p1_backend.py', 'p1_backend.py', 'r5_writers.py', 'ceremony_tests.py', 'repro-v211-stubs.sql', 'pack_p1.ps1') { Copy-Item "$W\tools\$t" "$D\tools\" }
Copy-Item "$R\chromium-qa\qa-p1-sidepanel.cjs", "$R\chromium-qa\netlog-summary.cjs" "$D\tools\chromium-qa\"
foreach ($run in 'p1-backend', 'p1-backend-pass1') { Copy-Item -Recurse "$W\out\$run" "$D\runs\$run" }
foreach ($run in 'run1', 'run2', 'run3') { Copy-Item -Recurse "$P\mv3\$run" "$D\runs\mv3\$run" }
Copy-Item "$P\cw1-pair\evidence\logs\addon-p1-manifest-sha256.txt" "$D\cw1-review\addon-a9b5c020-manifest-134.txt"
# candidate bundle file list (bundle-p1 own SHA256SUMS predates cc1/10)
$bl = (Resolve-Path "$W\bundle-p1").Path
Get-ChildItem $bl -Recurse -File | Sort-Object FullName | ForEach-Object {
  '{0}  {1}' -f (Get-FileHash -LiteralPath $_.FullName).Hash.ToLower(), $_.FullName.Substring($bl.Length + 1).Replace('\', '/')
} | Out-File -Encoding ascii "$D\CANDIDATE-bundle-p1-SHA256SUMS"
# raw net-logs stay local; netlog-summary.json keeps their SHA256
Get-ChildItem $D -Recurse -File -Filter 'netlog-*.json' | Where-Object Name -ne 'netlog-summary.json' | Remove-Item -Force
$local = @(Get-ChildItem "$P\mv3\run1", "$P\mv3\run2", "$P\mv3\run3" -Recurse -File -Filter 'netlog-*.json' | Where-Object Name -ne 'netlog-summary.json' |
  Select-String -Pattern '"address":"\[([0-9a-f:]+)\]:\d+"' -AllMatches | ForEach-Object { $_.Matches } | ForEach-Object { $_.Groups[1].Value } |
  Where-Object { $_ -notlike '2001:4860:*' -and $_ -ne '::1' } | Sort-Object -Unique)
"local socket addresses to redact: $($local.Count)"
Get-ChildItem $D -Recurse -File -Include *.json, *.jsonl, *.log, *.md, *.txt | ForEach-Object {
  $t = [IO.File]::ReadAllText($_.FullName); $o = $t
  foreach ($ip in $local) { $t = $t.Replace($ip, 'LOCAL-IPV6-REDACTED') }
  if ($t -ne $o) { [IO.File]::WriteAllText($_.FullName, $t); "redacted $($_.FullName.Substring($D.Length))" }
}
foreach ($ip in $local) { if (Get-ChildItem $D -Recurse -File | Select-String -SimpleMatch $ip -List) { throw 'local address still present' } }
Get-ChildItem $D -Recurse -Directory -Filter lab | Remove-Item -Recurse -Force
if (Get-ChildItem $D -Recurse -File -Include *.key, *.pem, *.pfx) { throw 'private key in package' }
Copy-Item "$P\REPORT-P1-A8-CW1.md", "$R\SESSION-RECOVERY.md" "$D\"
$dl = (Resolve-Path $D).Path
Get-ChildItem $dl -Recurse -File | Where-Object Name -ne 'SHA256SUMS' | Sort-Object FullName | ForEach-Object {
  '{0}  {1}' -f (Get-FileHash -LiteralPath $_.FullName).Hash.ToLower(), $_.FullName.Substring($dl.Length + 1).Replace('\', '/')
} | Out-File -Encoding ascii "$D\SHA256SUMS"
Get-ChildItem $D -Recurse -File | Measure-Object Length -Sum | ForEach-Object { "files=$($_.Count) bytes=$($_.Sum)" }
