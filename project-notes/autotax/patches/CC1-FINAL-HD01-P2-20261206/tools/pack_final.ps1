$ErrorActionPreference = 'Stop'
$W = 'G:\AutoTax\work\cc1-final'
$D = 'G:\AutoTax\ai-memory\project-notes\autotax\patches\CC1-FINAL-HD01-P2-20261206'
if (Test-Path $D) { throw "exists: $D" }
New-Item -ItemType Directory -Force "$D\tools", "$D\fix", "$D\runs\public", "$D\runs\calendar", "$D\runs\taxprint" | Out-Null
Get-ChildItem "$W\tools" -File -Include *.py, *.ps1, *.mjs -Recurse | ForEach-Object { Copy-Item $_.FullName "$D\tools\" }
Copy-Item "$W\runs\fix\CC1-FIX-DATE-1-panel.patch", "$W\runs\fix\date-unit.log", "$W\runs\fix\date-unit-tzutc.log" "$D\fix\"
Copy-Item "$W\runs\live\public\*" "$D\runs\public\"
Copy-Item "$W\runs\calendar\*.json", "$W\runs\calendar\*.log" "$D\runs\calendar\"
foreach ($s in 'shot-bb49884d-320x480-from.png', 'shot-bb49884d-360x420-to.png', 'shot-bb49884d-400x720-from.png') { Copy-Item "$W\runs\calendar\$s" "$D\runs\calendar\" }
Copy-Item "$W\runs\taxprint\*" "$D\runs\taxprint\"
Copy-Item "$W\REPORT-FINAL-HD01-P2-A8-A3-CW1.md", "$W\SESSION-RECOVERY.md" "$D\"
# custody: hashes of candidate inputs and of private outputs (contents never committed)
$in = @("$W\web-hd01.patch", "$W\addon-hd01.patch", "$W\SHA256SUMS", "$W\ADDON-PAYLOAD-SHA256SUMS", "$W\runs\fix\panel.js.bb49884d.orig", "$W\ext\addon\panel.js") + (Get-ChildItem "$W\runs\live\private\out\*.zip").FullName
$in | ForEach-Object { '{0}  {1}' -f (Get-FileHash -LiteralPath $_).Hash.ToLower(), (Split-Path $_ -Leaf) } | Out-File -Encoding ascii "$D\INPUTS-SHA256.txt"
# guards: no archives/keys, no invoice/MST/supplier data, no tokens
if (Get-ChildItem $D -Recurse -File -Include *.key, *.pem, *.pfx, *.zip, *.bundle, *.jpg) { throw 'forbidden file type in package' }
# private identifiers (MST, store/supplier names) are read from a private file so this script itself leaks nothing
$priv = Get-Content "$W\runs\live\private\pack-guard-patterns.txt" | Where-Object { $_ }
$bad = Get-ChildItem $D -Recurse -File -Exclude *.png | Select-String -SimpleMatch -Pattern $priv -List
$bad = @($bad) + @(Get-ChildItem $D -Recurse -File -Exclude *.png, pack_final.ps1 | Select-String -Pattern 'gdtToken"\s*:', 'Bearer ey', '"MaTraCuu"', 'qrcodeContent" value="[^"]' -List) | Where-Object { $_ }
if ($bad) { $bad | ForEach-Object { $_.Path + ':' + $_.LineNumber }; throw 'private data in package' }
$dl = (Resolve-Path $D).Path
Get-ChildItem $dl -Recurse -File | Where-Object Name -ne 'SHA256SUMS' | Sort-Object FullName | ForEach-Object {
  '{0}  {1}' -f (Get-FileHash -LiteralPath $_.FullName).Hash.ToLower(), $_.FullName.Substring($dl.Length + 1).Replace('\', '/')
} | Out-File -Encoding ascii "$D\SHA256SUMS"
Get-ChildItem $D -Recurse -File | Measure-Object Length -Sum | ForEach-Object { "files=$($_.Count) bytes=$($_.Sum)" }
