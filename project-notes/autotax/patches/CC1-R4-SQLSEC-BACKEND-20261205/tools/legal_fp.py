# CC1: md5(pg_get_functiondef) fingerprints of the legacy checkout RPCs as captured in A6's read-only snapshot,
# plus a cross-check that tax@650c4fde's production snapshot of v126/v127 yields the same definitions.
import os, subprocess, shutil
BIN = r'G:\AutoTax\tools\pg17\pgsql\bin'
SRC = r'G:\AutoTax\work\cc1-pg17\out\a6-sql-r2-adapted-src'
TAX = r'G:\AutoTax\work\cc1-pg17\out\writer-audit-r2\src\tax-650c4fde-tendoo_checkout_v127.sql'
OUT = r'G:\AutoTax\work\cc1-pg17\out\legal-fp'
D = os.path.join(OUT, 'data')
shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
env = {k: v for k, v in os.environ.items() if not k.startswith('PG')}
env.update(PGPORT='55830', PGHOST='127.0.0.1', PGUSER='postgres')
log = open(os.path.join(OUT, 'legal-fp.log'), 'w', encoding='utf-8', newline='\n')
def run(args, **kw):
    p = subprocess.run(args, capture_output=True, text=True, encoding='utf-8', env=env, **kw)
    log.write(f"$ {' '.join(args[1:])}\n{p.stdout}{p.stderr}exit={p.returncode}\n"); log.flush()
    return p
subprocess.run([BIN + r'\initdb', '-D', D, '-U', 'postgres', '-A', 'trust', '--no-locale', '-E', 'UTF8'], check=True, capture_output=True, env=env)
subprocess.run([BIN + r'\pg_ctl', '-D', D, '-o', '-p 55830 -c listen_addresses=127.0.0.1', '-l', os.path.join(OUT, 'pg.log'), '-w', 'start'],
               check=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env)
Q = ("select p.oid::regprocedure||' '||md5(pg_get_functiondef(p.oid)) from pg_proc p where p.proname in "
     "('autotax_create_package_order_v200','autotax_create_cloud_order_v1','autotax_tendoo_checkout_v127',"
     "'autotax_tendoo_checkout_v126','autotax_create_package_order_v123a') order by 1")
try:
    for f in ['setup.sql', 'production-body-fixture.sql', 'production-rpc-snapshot.sql']:
        print(f, run([BIN + r'\psql', '-X', '-q', '-v', 'ON_ERROR_STOP=1', '-f', os.path.join(SRC, f)]).returncode)
    a6 = run([BIN + r'\psql', '-X', '-At', '-c', Q]).stdout
    print('A6 snapshot:\n' + a6)
    print('tax650c4fde', run([BIN + r'\psql', '-X', '-q', '-v', 'ON_ERROR_STOP=1', '-f', TAX]).returncode)
    tx = run([BIN + r'\psql', '-X', '-At', '-c', Q]).stdout
    print('after tax@650c4fde v126/v127 reload:\n' + tx)
    print('IDENTICAL' if a6 == tx else 'DIFFERENT')
finally:
    run([BIN + r'\pg_ctl', '-D', D, '-m', 'fast', '-w', 'stop'])
    shutil.rmtree(D, ignore_errors=True)
