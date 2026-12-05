param([string[]]$Targets = @('production','staging'), [string]$Suffix = '')
# Rebuild catalog-faithful fixtures into fresh databases on the isolated CC1 PG17 lab (127.0.0.1:54917).
$ErrorActionPreference = 'Continue'
$B = 'G:\AutoTax\ai-memory\project-notes\autotax\patches\A4-FINAL-SQL-20261205'
$W = 'G:\AutoTax\work\cc1-pg17'
$psql = 'G:\AutoTax\tools\pg17\pgsql\bin\psql.exe'
foreach ($t in $Targets) {
  $db = "cc1_$t$Suffix"
  python -I "$W\tools\build_fixture.py" "$B\catalog\$t.json" $t "$W\fixture\$t-fixture.sql" "$W\fixture\$t-selfcheck.sql" | Out-Null
  & $psql -h 127.0.0.1 -p 54917 -U postgres -Xq -c "drop database if exists $db with (force)" -c "create database $db" 2>$null
  $load = & $psql -h 127.0.0.1 -p 54917 -U postgres -d $db -Xq -v ON_ERROR_STOP=1 -f "$W\fixture\$t-fixture.sql" 2>&1
  $code = $LASTEXITCODE
  $load | Where-Object { "$_" -match 'ERROR|FATAL' } | ForEach-Object { "LOAD $db : $_" }
  $chk = & $psql -h 127.0.0.1 -p 54917 -U postgres -d $db -X -f "$W\fixture\$t-selfcheck.sql" 2>&1
  $pass = ($chk | Where-Object { "$_" -match '\|PASS$' }).Count
  $fail = $chk | Where-Object { "$_" -notmatch '\|PASS$' -and "$_".Trim() -ne '' }
  "$db load_exit=$code selfcheck PASS=$pass NONPASS=$($fail.Count)"
  $fail | ForEach-Object { "  $_" }
}
