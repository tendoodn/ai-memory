$ErrorActionPreference = 'Stop'
$W = 'G:\AutoTax\work\cc1-p2'
$D = 'G:\AutoTax\ai-memory\project-notes\autotax\patches\CC1-P2-LEGAL-NATIVE-20261206'
if (Test-Path $D) { throw "exists: $D" }
New-Item -ItemType Directory -Force "$D\tools", "$D\proposal", "$D\runs\a6-history", "$D\runs\a6-browser", "$D\runs\worker", "$D\runs\webauthn-native", "$D\runs\legal08-cw1-replay" | Out-Null
foreach ($t in 'a6_history_tests.py', 'browser-legal-cc1.py', 'browser-legal-cc1.diff', 'browser-legal-negative.py', 'webauthn-native.mjs', 'pack_p2.ps1') { Copy-Item "$W\tools\$t" "$D\tools\" }
Copy-Item "$W\legal\root\qa\legal_tests.py" "$D\tools\legal_tests.ADAPTED.py"
Copy-Item "$W\proposal\*" "$D\proposal\"
foreach ($f in 'a6-history.log', 'a6-history-results.json', 'console.txt') { Copy-Item "$W\runs\a6-history\$f" "$D\runs\a6-history\" }
Copy-Item "$W\runs\a6-browser\*.log" "$D\runs\a6-browser\"
Copy-Item "$W\worker\logs\*" "$D\runs\worker\"
Copy-Item "$W\runs\webauthn-native\*" "$D\runs\webauthn-native\"
Copy-Item "$W\runs\webauthn-native-console.txt" "$D\runs\webauthn-native\console.txt"
foreach ($f in 'console.txt', 'results.json', 'r5-legal.log') { Copy-Item "$W\legal\runs\cw1-replay\$f" "$D\runs\legal08-cw1-replay\" }
Copy-Item "$W\REPORT-P2-A8-A3-CW1.md" "$D\"
# custody of inputs (private bytes stay local; only hashes are published)
$in = @("$W\in\A6-P2-LEGAL-CONSENT-PAYMENT-EVIDENCE-20261206.zip", "$W\in\AutoTax_A1_P2_Legal_UI_TEST_Evidence_20261206.zip",
  "$W\in\AutoTax_P2_A1_A6_CW1_CC1_Handoff_TEST.zip", "$W\in\AutoTax_P2_UI_Exact_Candidate_TEST_Evidence.zip",
  "$W\legal\bundle\cc1\08-legal-consent-backend.sql", "$W\legal\bundle\cc1\08-legal-consent-backend-disable.sql",
  "$W\a6\history-review.sql", "$W\a6\history-rollback.sql", "$W\a6\browser-legal.py")
$in | ForEach-Object { '{0}  {1}' -f (Get-FileHash -LiteralPath $_).Hash.ToLower(), $_.Substring($W.Length + 1).Replace('\', '/') } | Out-File -Encoding ascii "$D\INPUTS-SHA256.txt"
$b = "$W\browser\a6p2"
Get-ChildItem $b -Recurse -File | Sort-Object FullName | ForEach-Object {
  '{0}  {1}' -f (Get-FileHash -LiteralPath $_.FullName).Hash.ToLower(), $_.FullName.Substring($b.Length + 1).Replace('\', '/') } | Out-File -Encoding ascii -Append "$D\INPUTS-SHA256.txt"
# guards: no private policy bodies, no keys, no lab dirs
if (Get-ChildItem $D -Recurse -File -Include *.key, *.pem, *.pfx, *.zip, *.bundle) { throw 'forbidden file type in package' }
if (Get-ChildItem $D -Recurse -File -Exclude pack_p2.ps1 | Select-String -SimpleMatch 'class="toc"' -List) { throw 'policy page body in package' }
$dl = (Resolve-Path $D).Path
Get-ChildItem $dl -Recurse -File | Where-Object Name -ne 'SHA256SUMS' | Sort-Object FullName | ForEach-Object {
  '{0}  {1}' -f (Get-FileHash -LiteralPath $_.FullName).Hash.ToLower(), $_.FullName.Substring($dl.Length + 1).Replace('\', '/')
} | Out-File -Encoding ascii "$D\SHA256SUMS"
Get-ChildItem $D -Recurse -File | Measure-Object Length -Sum | ForEach-Object { "files=$($_.Count) bytes=$($_.Sum)" }
