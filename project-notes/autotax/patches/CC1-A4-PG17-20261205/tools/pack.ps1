param([string]$Dest = 'G:\AutoTax\ai-memory\project-notes\autotax\patches\CC1-A4-PG17-20261205')
# Assemble CC1 PG17 evidence into AI Memory (synthetic data only). LF bytes are copied as-is.
$ErrorActionPreference = 'Stop'
$W = 'G:\AutoTax\work\cc1-pg17'
New-Item -ItemType Directory -Force $Dest | Out-Null
foreach ($d in 'tools','fixture','patches','runs') { New-Item -ItemType Directory -Force "$Dest\$d" | Out-Null }
Copy-Item "$W\tools\build_fixture.py","$W\tools\run_a4.py","$W\tools\map_guards.py","$W\tools\load.ps1","$W\tools\pack.ps1" "$Dest\tools"
Copy-Item "$W\fixture\*.sql" "$Dest\fixture"
Copy-Item "$W\out\cc1-broker-sequence-gate.patch","$W\out\cc1-rollback-broker-role.patch","$W\out\cc1-truncate-epoch-guard.patch" "$Dest\patches"
Copy-Item "$W\bundle-cc1r\review-only\acl-schema-scope.patch" "$Dest\patches\a4-d0a6389c0-acl-schema-scope.patch"
foreach ($r in 'run1','run2','final-a4-original','final-cc1-candidate','final-cc1-candidate-r2') {
  New-Item -ItemType Directory -Force "$Dest\runs\$r" | Out-Null
  Get-ChildItem "$W\$r" -File | Where-Object { $_.Name -match '\.(log|json|txt)$' } | Copy-Item -Destination "$Dest\runs\$r"
}
# Candidate bundle manifest: every file of A4 bundle + d0a6389c0 ACL + CC1 deltas (bytes in A4 path are unchanged).
$lines = Get-ChildItem "$W\bundle-cc1r" -Recurse -File | Sort-Object FullName | ForEach-Object {
  $rel = $_.FullName.Substring("$W\bundle-cc1r\".Length).Replace('\','/')
  "{0}  {1}" -f (Get-FileHash $_.FullName -Algorithm SHA256).Hash.ToLower(), $rel }
[IO.File]::WriteAllText("$Dest\CANDIDATE-BUNDLE-SHA256SUMS", ($lines -join "`n") + "`n")
