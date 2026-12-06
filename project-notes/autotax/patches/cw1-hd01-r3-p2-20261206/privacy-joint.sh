#!/bin/bash
set -euo pipefail
q=/dev/shm/autotax-hd01-r3
basis=/dev/shm/autotax-hd01/intake
h=/workspace/cw1-a4-pg17/input/verified-root/usr
export PATH="$h/lib/postgresql/17/bin:$PATH" LD_LIBRARY_PATH="$h/lib/x86_64-linux-gnu"
export PGHOST="$q/pg/sock" PGPORT=55291 PGUSER=postgres
chmod 700 "$q/pg/sock"
test -d "$q/pg/db" || initdb -D "$q/pg/db" -A trust -U postgres --no-locale -E UTF8 >/dev/null
trap 'pg_ctl -D "$q/pg/db" -m fast -w stop' EXIT
pg_ctl -D "$q/pg/db" -l "$q/pg/server.log" -o "-c listen_addresses= -c unix_socket_directories=$PGHOST -p $PGPORT" -w start
db="a7_support_fixture_joint_${1:-first}"
createdb "$db"
psql -X -v ON_ERROR_STOP=1 -d "$db" -c "SELECT version(),current_database(),inet_server_addr()"
psql -X -d "$db" -f "$basis/a7-v2/tests/fixture.sql"
psql -X -v ON_ERROR_STOP=1 -d "$db" <<'SQL'
CREATE SCHEMA autotax_private;
CREATE SCHEMA autotax_cloud_private;
ALTER TABLE auth.users ADD COLUMN email_confirmed_at timestamptz DEFAULT now(), ADD COLUMN deleted_at timestamptz, ADD COLUMN is_anonymous boolean, ADD COLUMN banned_until timestamptz;
ALTER TABLE auth.sessions ADD COLUMN aal text DEFAULT 'aal1';
SQL
w=/dev/shm/autotax-hd01/web/supabase
psql -X -d "$db" -v ON_ERROR_STOP=1 -f "$w/privacy-rights/forward.sql"
psql -X -d "$db" -v ON_ERROR_STOP=1 -f "$w/support-proposals/a7-v2/privacy-link.forward.sql"
psql -X -d "$db" -v ON_ERROR_STOP=1 -f "$q/qa/privacy-joint.sql"
