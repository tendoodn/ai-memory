$ErrorActionPreference = 'Stop'
$W = 'G:\AutoTax\work\cc1-hd01'
$D = 'G:\AutoTax\ai-memory\project-notes\autotax\patches\CC1-HD01-P2-NATIVE-20261206'
if (Test-Path $D) { throw "exists: $D" }
New-Item -ItemType Directory -Force "$D\tools", "$D\delta", "$D\runs\calendar", "$D\runs\calendar-combined", "$D\runs\taxprint", "$D\runs\a2", "$D\runs\cw1-recovery", "$D\runs\hd01-g1" | Out-Null
foreach ($t in 'calendar-native.py', 'taxprint-allowlist.py', 'pack_hd01.ps1') { Copy-Item "$W\tools\$t" "$D\tools\" }
Copy-Item "$W\delta\ticket-vs-frozen.diff" "$D\delta\"
Copy-Item "$W\runs\calendar\*.log", "$W\runs\calendar\*.json" "$D\runs\calendar\"
foreach ($s in 'shot-frozen-360x420-from.png', 'shot-ticket-360x420-to.png', 'shot-ticket-360x420-from.png', 'shot-ticket-400x720-from.png') { Copy-Item "$W\runs\calendar\$s" "$D\runs\calendar\" }
Copy-Item "$W\runs\calendar-combined\*.log", "$W\runs\calendar-combined\*.json" "$D\runs\calendar-combined\"
Copy-Item "$W\runs\taxprint\*" "$D\runs\taxprint\"
Copy-Item "$W\runs\a2\*" "$D\runs\a2\"
Copy-Item "$W\runs\cw1-recovery\recovery.log" "$D\runs\cw1-recovery\"
Copy-Item "$W\runs\hd01-g1\ncc-recount.log" "$D\runs\hd01-g1\"
Copy-Item "$W\REPORT-HD01-A8-A3-CW1.md", "$W\SESSION-RECOVERY.md" "$D\"
# custody of inputs: hashes only (HD01 third-party source and Owner NCC raw data are never committed)
$B = 'G:\AutoTax\work\cc1-p2\in\AutoTax_CC1_Exact_Bases_A4_A2_20261206'
$in = @("$W\in\A8.zip", "$W\in\addon-ticket-pdf-calendar.zip", "$W\x\a8\source\HD01-independent-3.1.0.2.zip", "$W\x\a8\source\HD01-original-3.1.0.zip",
  "$W\x\a8\data\nccTable.raw.json", "$W\x\a8\data\nccTable.import-candidate.json", "$W\x\a8\data\ncc-validation.json",
  "$B\A2-P2-SECURITY-CONTINUE-20261206.zip", "$B\A2-P2-SECURITY-EVIDENCE-20261206.zip", "$B\A4-HIDDEN-TRIAL-REFUND-20261206.zip",
  "$W\cw1cand\ui.bundle", "$W\cw1cand\legal08.bundle", "$W\cw1cand\webnext.bundle", "$W\cw1cand\addonnext.bundle")
$in | ForEach-Object { '{0}  {1}' -f (Get-FileHash -LiteralPath $_).Hash.ToLower(), (Split-Path $_ -Leaf) } | Out-File -Encoding ascii "$D\INPUTS-SHA256.txt"
# guards
if (Get-ChildItem $D -Recurse -File -Include *.key, *.pem, *.pfx, *.zip, *.bundle) { throw 'forbidden file type in package' }
if (Get-ChildItem $D -Recurse -File -Exclude pack_hd01.ps1 | Select-String -SimpleMatch 'class="toc"', 'solveSvgCaptcha(', '"url": "http', '"MaTraCuu"' -List) { throw 'private body/source/data in package' }
$dl = (Resolve-Path $D).Path
Get-ChildItem $dl -Recurse -File | Where-Object Name -ne 'SHA256SUMS' | Sort-Object FullName | ForEach-Object {
  '{0}  {1}' -f (Get-FileHash -LiteralPath $_.FullName).Hash.ToLower(), $_.FullName.Substring($dl.Length + 1).Replace('\', '/')
} | Out-File -Encoding ascii "$D\SHA256SUMS"
Get-ChildItem $D -Recurse -File | Measure-Object Length -Sum | ForEach-Object { "files=$($_.Count) bytes=$($_.Sum)" }
