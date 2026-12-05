# CC1: first execution of A6's legal-consent SQL prototype (README says tests NOT_RUN, no PG available to A6).
# One disposable initdb loopback PG17 cluster per scenario; files run RAW from the rebased candidate
# (reports/legal-consent-prototype) via psql -X -v ON_ERROR_STOP=1. No staging/production connection.
import os, sys, subprocess, shutil, pathlib, time, json, hashlib
BIN = pathlib.Path(r'G:\AutoTax\tools\pg17\pgsql\bin')
SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
SCEN = {
  'unit':            (55801, ['setup.sql', 'core.sql', 'tests.sql']),
  'integration':     (55802, ['setup.sql', 'core.sql', 'integration-fixture.sql', 'checkout.sql', 'integration-tests.sql']),
  'production-body': (55803, ['setup.sql', 'core.sql', 'production-body-fixture.sql', 'production-rpc-snapshot.sql', 'checkout.sql', 'production-body-tests.sql']),
}
only = sys.argv[3:] or list(SCEN)
summary = {}
for name in only:
    port, files = SCEN[name]
    data = OUT / f'data-{name}'; log = OUT / f'{name}.log'
    shutil.rmtree(data, ignore_errors=True)
    env = dict(os.environ, PGPORT=str(port), PGHOST='127.0.0.1', PGUSER='postgres', PGDATABASE='postgres')
    with open(log, 'w', encoding='utf-8', newline='\n') as L:
        def run(cmd, **kw):
            p = subprocess.run(cmd, env=env, capture_output=True, text=True, encoding='utf-8', errors='replace', **kw)
            L.write(f'$ {" ".join(map(str, cmd))}\n{p.stdout.replace(chr(13), "")}{p.stderr.replace(chr(13), "")}exit={p.returncode}\n'); L.flush()
            return p.returncode
        run([BIN / 'initdb', '-D', data, '-U', 'postgres', '--auth=trust', '-E', 'UTF8', '--no-locale'])
        # pg_ctl start: postgres inherits pipe handles on Windows, so never capture its output (would hang).
        rc = subprocess.run([BIN / 'pg_ctl', '-D', data, '-o', f'-p {port} -c listen_addresses=127.0.0.1', '-l', OUT / f'pg-{name}.log', '-w', 'start'],
                            env=env, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode
        L.write(f'$ pg_ctl start port={port}\nexit={rc}\n')
        if rc != 0:
            summary[name] = {'result': 'INFRA_FAIL', 'failed_at': 'pg_ctl start', 'files': files}; print(name, 'INFRA_FAIL'); continue
        ok = True; failed_at = None
        try:
            for f in files:
                sha = hashlib.sha256((SRC / f).read_bytes()).hexdigest()
                L.write(f'## {f} sha256={sha}\n')
                if run([BIN / 'psql', '-X', '-v', 'ON_ERROR_STOP=1', '-f', SRC / f]) != 0:
                    ok = False; failed_at = f; break
        finally:
            run([BIN / 'pg_ctl', '-D', data, '-m', 'fast', '-w', 'stop'])
    summary[name] = {'result': 'PASS' if ok else 'FAIL', 'failed_at': failed_at, 'files': files}
    print(name, summary[name]['result'], failed_at or '')
(OUT / 'summary.json').write_text(json.dumps(summary, indent=1))
