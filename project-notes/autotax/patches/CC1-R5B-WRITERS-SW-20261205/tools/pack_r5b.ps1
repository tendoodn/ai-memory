$ErrorActionPreference = 'Stop'
$W = 'G:\AutoTax\work\cc1-pg17'
$R = 'G:\AutoTax\work\cc1-r5'
$D = 'G:\AutoTax\ai-memory\project-notes\autotax\patches\CC1-R5B-WRITERS-SW-20261205'
if (Test-Path $D) { throw "exists: $D" }
New-Item -ItemType Directory -Force "$D\tools\chromium-qa", "$D\runs\chromium-qa" | Out-Null
foreach ($t in 'r5_writers.py', 'ceremony_tests.py', 'repro-v211-stubs.sql', 'pack_r5b.ps1') { Copy-Item "$W\tools\$t" "$D\tools\" }
Copy-Item "$R\chromium-qa\qa-sw-idle.cjs", "$R\chromium-qa\netlog-summary.cjs" "$D\tools\chromium-qa\"
foreach ($run in 'r5-writers', 'r5-writers-run1-harness-staging-isadmin') { Copy-Item -Recurse "$W\out\$run" "$D\runs\$run" }
foreach ($run in 'run5-sw-idle', 'run6-sw-idle') { Copy-Item -Recurse "$R\chromium-qa\$run" "$D\runs\chromium-qa\$run" }
# raw net-logs stay local; netlog-summary.json keeps their SHA256
Get-ChildItem $D -Recurse -File -Filter 'netlog-*.json' | Where-Object Name -ne 'netlog-summary.json' | Remove-Item -Force
$local = @(Get-ChildItem "$R\chromium-qa\run5-sw-idle", "$R\chromium-qa\run6-sw-idle" -Recurse -File -Filter 'netlog-*.json' | Where-Object Name -ne 'netlog-summary.json' |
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
Copy-Item "$R\REPORT-R5B-A8-CW1.md", "$R\SESSION-RECOVERY.md" "$D\"
$dl = (Resolve-Path $D).Path
Get-ChildItem $dl -Recurse -File | Where-Object Name -ne 'SHA256SUMS' | Sort-Object FullName | ForEach-Object {
  '{0}  {1}' -f (Get-FileHash -LiteralPath $_.FullName).Hash.ToLower(), $_.FullName.Substring($dl.Length + 1).Replace('\', '/')
} | Out-File -Encoding ascii "$D\SHA256SUMS"
Get-ChildItem $D -Recurse -File | Measure-Object Length -Sum | ForEach-Object { "files=$($_.Count) bytes=$($_.Sum)" }
