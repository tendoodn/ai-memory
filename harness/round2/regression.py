"""Run exactly the 52 baseline Node tests only after verifying both full trees."""
import argparse, json, os, pathlib, re, subprocess
import prepare
P=pathlib.Path

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--sources',type=P,required=True);ap.add_argument('--locks',type=P,default=prepare.HERE/'locks');ap.add_argument('--fetch-api',action='store_true');ap.add_argument('--log',type=P,default=P('regression.log'));a=ap.parse_args();roots=a.sources.resolve();records={};bad=False
    for name in ('tax-unified','web-p0'):
        lock=prepare.load_lock(a.locks,name+'-full');assert len(lock['files'])==lock['allBlobCount'] and not lock['submodules']
        errors=prepare.recover(lock,roots/name,a.fetch_api);records[name]={'required':len(lock['files']),'errors':errors};bad|=bool(errors)
        if name=='tax-unified':tests=sorted(x[0] for x in lock['files'] if re.fullmatch(r'tests/.*\.test\.(mjs|cjs|js)',x[0]))
    assert len(tests)==52
    a.log.parent.mkdir(parents=True,exist_ok=True)
    if bad:a.log.write_text('NOT_RUN: full checkout incomplete\n'+json.dumps(records,indent=2));print('NOT_RUN full checkout incomplete');return 2
    # Node and dependencies must already be installed locally; never install or use CI here.
    env=os.environ.copy();env['AUTOTAX_WEB_ROOT']=str(roots/'web-p0');cmd=['node','--test',*tests];v=subprocess.check_output(['node','-v'],text=True).strip()
    with a.log.open('w') as f:
        f.write('Node '+v+'\nAUTOTAX_WEB_ROOT='+env['AUTOTAX_WEB_ROOT']+'\n'+json.dumps(cmd)+'\n');f.flush();r=subprocess.run(cmd,cwd=roots/'tax-unified',env=env,stdout=f,stderr=subprocess.STDOUT);f.write('\nexit='+str(r.returncode)+'\n')
    print('Node exit',r.returncode,'log',a.log);return r.returncode
if __name__=='__main__':raise SystemExit(main())
