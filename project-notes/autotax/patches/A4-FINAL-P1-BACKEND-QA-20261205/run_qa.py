#!/usr/bin/env python3
"""Production-target synthetic PostgreSQL 17 QA. No remote connection option.
Independent A4 assertions; CC1 R5b DDL/stubs reused as explicitly adapted fixture.
All test databases are disposable clones inside a freshly initialized cluster.
"""
import argparse, ast, hashlib, json, os, pathlib, re, socket, subprocess, sys, time, traceback, uuid
from concurrent.futures import ThreadPoolExecutor

ROOT='project-notes/autotax/patches/'
R5B='fbf73fb57036185303840e29ca3211367c6afa4f'
CAT='88c365d19ac4e00187e474fe6383bda56f58f8a6'
LIVE='2ad13741'
PREFIX=ROOT+'CC1-R5B-WRITERS-SW-20261205/'
INPUTS={
 'fixture':(R5B,ROOT+'CC1-A4-PG17-20261205/fixture/production-fixture.sql','683c605e78d84f062cd1498b9e09dfe675232168'),
 'ddl_source':(R5B,PREFIX+'tools/r5_writers.py','dfeae6c52fbc5a660d906e12a3ce2eba54a7729a'),
 'stubs':(R5B,PREFIX+'tools/repro-v211-stubs.sql','ca12b918dc3a8ea790a53081fdad2ed2547e1369'),
 'triggers':(R5B,PREFIX+'runs/r5-writers/live-trigger-catalog-readonly.json','7ecdc57712eed773a41f75e4d0f5053e005d721e'),
 'grace':(R5B,PREFIX+'runs/r5-writers/grace-lock-catalog-readonly.json','7dd56400059f541665cc23aaa1b2a24956574f6a'),
 'live':(LIVE,ROOT+'A8-TEAM3-R4-INTAKE-20261205/live-catalog-readonly.json','67aef989736e313bdcc1db45b4a65680240731b0'),
 'red':(CAT,ROOT+'A8-TEAM-P1-FINAL-20261205/red2-red3-l3-catalog-readonly.json','6c4ba1ef20a27f0c87564ed1b3067b82197d245b'),
}
ADM='ad000000-0000-4000-8000-0000000000ad'; A='a4000000-0000-4000-8000-000000000001'; B='a4000000-0000-4000-8000-000000000002'
M1='0100000001'; M2='0100000002'; M3='0100000003'; M9='0100000009'
LOT='a4000000-0000-4000-8000-000000000011'; ORD='a4000000-0000-4000-8000-000000000012'
EMAIL={ADM:'admin@example.invalid',A:'a@example.invalid',B:'b@example.invalid'}
TABLES=['auth.users','public.addon_profiles','public.addon_admins','public.addon_mst_assignments','public.addon_package_lots','public.addon_orders','public.addon_package_revocations','public.autotax_combo_lot_links_v118','public.autotax_combo_suspensions_v118','public.autotax_mst_renewal_allocations_v120','public.addon_audit_logs','autotax_cloud_private.mst_grace','autotax_cloud_private.paid_entitlements']
CASES=['D0-plain-admin','D1-combo-admin','D2-combo-auth','D3-mixed-admin','D4-mixed-auth','D5-preview','D6-bad-confirm','D7-forced-rollback','D8-reversed-heap-admin','D9-reversed-heap-auth','R1-combo-restore','R2-duration-restore','R3-duration-replay','R4-expired-restore','R5-nonadmin','Q1-combo-capacity-rollback','Q2-combo-capacity-ok','Q3-cross-owner','L1-grant-first','L2-claim-first','L3-opposite','L3-reverse','L4-revoke-grant','RB-schema-data']

def sha(b): return hashlib.sha256(b).hexdigest()
def blob(b): return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def lit(s): return "'"+str(s).replace("'","''")+"'"
def ident(s): return '"'+s.replace('"','""')+'"'
def rel(s): return '.'.join(ident(x) for x in s.split('.'))
def pg_env(): return {k:v for k,v in os.environ.items() if not k.upper().startswith('PG')}
def read_inputs(repo):
 out={}; manifest={}
 for key,(ref,path,expected) in INPUTS.items():
  b=subprocess.check_output(['git','-C',str(repo),'show',ref+':'+path]); assert blob(b)==expected, (key,blob(b),expected)
  out[key]=b; manifest[key]={'commit':ref,'path':path,'git_blob':expected,'sha256':sha(b)}
 return out,manifest

def ddl_only(src):
 tree=ast.parse(src.decode('utf-8-sig'))
 for n in tree.body:
  if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='SRC_DDL' for t in n.targets):
   x=ast.literal_eval(n.value); assert isinstance(x,str) and 'create table' in x.lower(); return x
 raise ValueError('SRC_DDL missing')

def routines(inputs):
 trig=json.loads(inputs['triggers'])['targets']['production']; grace=json.loads(inputs['grace'])['targets']['production']; red=json.loads(inputs['red'])['targets']['production']; live=json.loads(inputs['live'])['production']
 assert trig['read_only'] in (True,'on') or str(trig['read_only']).lower()=='true'
 assert len(red['rows'])==5 and all(x['ro']=='on' for x in red['rows'])
 out={}
 for r in trig['routines']+grace['rows']+red['rows']:
  s=r.get('definition') or r.get('body'); assert hashlib.md5(s.encode()).hexdigest()==r['md5'], r['name']
  key=r['schema']+'.'+r['name']; assert key not in out or out[key]['md5']==r['md5']; out[key]={**r,'body':s}
 a=next(r for r in live if r['sig']=='public.addon_is_admin()'); assert a['read_only']=='on' and hashlib.md5(a['source'].encode()).hexdigest()==a['fingerprint']
 out['public.addon_is_admin']={'schema':'public','name':'addon_is_admin','body':a['source'],'md5':a['fingerprint'],'acl':'{postgres=X/postgres,authenticated=X/postgres,service_role=X/postgres}'}
 assert len(out)==14, list(out)
 return out,trig['triggers']

class Cluster:
 def __init__(self, binpath, out):
  self.bin=binpath; self.out=out; self.data=out/'cluster'; self.log=out/'raw.jsonl'; self.env=pg_env(); self.started=False
  with socket.socket() as s: s.bind(('127.0.0.1',0)); self.port=s.getsockname()[1]
 def exe(self,n):
  p=self.bin/(n+('.exe' if os.name=='nt' else '')); assert p.is_file(),str(p); return str(p)
 def record(self,d):
  with self.log.open('a',encoding='utf-8') as f: f.write(json.dumps(d,ensure_ascii=False,default=str)+'\n')
 def cmd(self,args,inp=None,timeout=90,check=False):
  t=time.monotonic(); p=subprocess.run(args,input=inp,capture_output=True,text=True,encoding='utf-8',errors='replace',env=self.env,timeout=timeout)
  self.record({'argv':args,'sql':inp,'rc':p.returncode,'stdout':p.stdout,'stderr':p.stderr,'seconds':round(time.monotonic()-t,4)})
  if check and p.returncode: raise RuntimeError(p.stderr)
  return p
 def start(self):
  for n in ('postgres','initdb','pg_ctl','psql'): self.exe(n)
  ver=self.cmd([self.exe('postgres'),'--version'],check=True).stdout
  assert re.search(r'\b17\.11\b',ver),ver
  self.cmd([self.exe('initdb'),'-D',str(self.data),'-U','postgres','-A','trust','--no-locale','-E','UTF8'],check=True)
  (self.data/'pg_hba.conf').write_text('host all all 127.0.0.1/32 trust\n',encoding='utf-8')
  with (self.data/'postgresql.auto.conf').open('a') as f: f.write(f"\nlisten_addresses='127.0.0.1'\nport={self.port}\nmax_connections=30\ndeadlock_timeout='250ms'\nlog_lock_waits=on\n")
  self.cmd([self.exe('pg_ctl'),'-D',str(self.data),'-l',str(self.out/'server.log'),'-w','start'],check=True); self.started=True
  x=self.scalar('postgres','select current_setting(\'data_directory\')'); assert pathlib.Path(x).resolve()==self.data.resolve(),x
 def argv(self,db): return [self.exe('psql'),'-X','-q','-At','-v','ON_ERROR_STOP=1','-v','VERBOSITY=verbose','-h','127.0.0.1','-p',str(self.port),'-U','postgres','-d',db]
 def sql(self,db,s,check=True): return self.cmd(self.argv(db),'set statement_timeout=15000; set lock_timeout=10000; set timezone=\'UTC\';\n'+s,check=check)
 def scalar(self,db,s): return self.sql(db,s).stdout.strip()
 def json(self,db,s): return json.loads(self.scalar(db,s))
 def file(self,db,p): return self.cmd(self.argv(db)+['-f',str(p)],check=True)
 def clone(self,db,base='baseline'): self.sql('postgres',f'create database {ident(db)} template {ident(base)};')
 def stop(self):
  if self.started: self.cmd([self.exe('pg_ctl'),'-D',str(self.data),'-m','fast','-w','stop']); self.started=False

def exact_load(c,db,rows,triggers):
 for name,r in rows.items(): c.sql(db,r['body'].rstrip()+';')
 for name,r in rows.items():
  sig=c.scalar(db,f"select p.oid::regprocedure::text from pg_proc p join pg_namespace n on n.oid=p.pronamespace where n.nspname={lit(r['schema'])} and p.proname={lit(r['name'])}")
  assert sig and '\n' not in sig,(name,sig)
  # regprocedure rendering depends on search_path; same default used for all queries.
  acl=r['acl']; sql=f'alter function {sig} owner to postgres; revoke all on function {sig} from public,anon,authenticated,service_role;'
  if acl is None: sql+=f' grant execute on function {sig} to public;'
  else:
   for ent in acl.strip('{}').split(','):
    role,grant=ent.split('=',1)
    if role!='postgres':
     assert grant=='X/postgres',ent; sql+=f' grant execute on function {sig} to {ident(role)};'
  c.sql(db,sql)
  md5=c.scalar(db,f'select md5(pg_get_functiondef({lit(sig)}::regprocedure));'); assert md5==r['md5'],(name,md5,r['md5'])
  for role in ('anon','authenticated','service_role'):
   expected=r.get(role+'_execute',r.get('service_execute') if role=='service_role' else None)
   if expected is not None:
    actual=c.scalar(db,f"select has_function_privilege({lit(role)},{lit(sig)},'EXECUTE');")=='t'; assert actual==expected,(sig,role,actual,expected)
  c.record({'fingerprint':name,'signature':sig,'actual_md5':md5,'expected_md5':r['md5'],'acl':acl})
 for r in triggers:
  got=c.json(db,f"select json_build_array(pg_get_triggerdef(oid),tgenabled::text) from pg_trigger where tgrelid={lit(r['schema']+'.'+r['table'])}::regclass and tgname={lit(r['name'])};")
  assert got==[r['definition'],r['enabled']],(r['name'],got)

def seed(c,d,combo=False,plain=False,reverse=False):
 c.sql(d, f"""insert into auth.users(id,email) values {','.join('('+lit(u)+','+lit(e)+')' for u,e in EMAIL.items())};
 insert into public.addon_profiles(user_id,email) values {','.join('('+lit(u)+','+lit(e)+')' for u,e in EMAIL.items())};
 insert into public.addon_admins(user_id) values ('{ADM}');
 insert into public.addon_package_catalog(code,family,quantity,validity_days,active) values ('MST1','mst',1,365,true),('MST3','mst',3,365,true),('COMBO1','mst',1,365,true),('MSTDUR','mst',2,365,true),('T100','invoice',100,null,true) on conflict(code) do update set family=excluded.family,quantity=excluded.quantity,validity_days=excluded.validity_days,active=true;
 insert into public.autotax_combo_catalog_v118(package_code,invoice_quantity,invoice_validity_days) values ('COMBO1',50,30);
 insert into public.addon_mst_assignments(user_id,mst,mst_allowed) values ('{A}','{M1}',false),('{A}','{M2}',false),('{A}','{M3}',false),('{B}','{M9}',false);
 insert into autotax_cloud_private.paid_entitlements(user_id,mst,expires_at,version) values ('{A}','{M1}',now()+interval '365 days',1),('{B}','{M9}',now()+interval '365 days',1);
 insert into public.addon_package_lots(user_id,package_code,family,quantity,remaining,price_snapshot,starts_at,grant_kind) values ('{B}','COMBO1','mst',1,1,0,now(),'gift');
 """)
 if combo: c.sql(d,f"insert into public.addon_package_lots(id,user_id,package_code,family,quantity,remaining,price_snapshot,starts_at,grant_kind) values ('{LOT}','{A}','COMBO1','mst',1,1,0,now(),'gift');")
 if plain: c.sql(d,f"insert into public.addon_package_lots(user_id,package_code,family,quantity,remaining,price_snapshot,starts_at,grant_kind) values ('{A}','MST1','mst',1,1,0,now(),'gift');")
 if reverse: c.sql(d,"create index a4_heap_order on public.addon_package_lots (family asc,id); cluster public.addon_package_lots using a4_heap_order;")

def snap(c,d,owner=None,tables=TABLES):
 # Stable whole-row comparison; owner predicate applies only to tables with an owner column.
 out={}
 for t in tables:
  q=rel(t); where=''
  if owner:
   col='id' if t=='auth.users' else 'user_id'
   if t=='public.autotax_combo_lot_links_v118': where=f' where primary_lot_id in (select id from public.addon_package_lots where user_id={lit(owner)})'
   elif t=='public.addon_audit_logs': where=f' where actor_id={lit(owner)} or target_user_id={lit(owner)}'
   else:
    exists=c.scalar(d,f"select exists(select from pg_attribute where attrelid={lit(t)}::regclass and attname={lit(col)} and not attisdropped);")=='t'
    if not exists: continue
    where=f' where {ident(col)}={lit(owner)}'
  out[t]=c.json(d,f"select coalesce(jsonb_agg(to_jsonb(r) order by to_jsonb(r)::text),'[]'::jsonb) from {q} r{where};")
 return out

def actor(uid,expr,role='authenticated'):
 return f"set request.jwt.claims={lit(json.dumps({'sub':uid,'role':role}))}; set role {role}; select {expr};"
def v127(ms,package='MST3',uid=A,who=ADM): return actor(who,f"public.autotax_admin_grant_selected_msts_v127('{uid}','{package}',ARRAY[{','.join(lit(m) for m in ms)}]::text[])")
def adjust(lot,action,who=ADM): return actor(who,f"public.addon_admin_adjust_package_lot_v32('{lot}','{action}','A4 independent synthetic QA')")
def hard(execute=True,confirm=True): return f"set role service_role; select public.autotax_admin_hard_delete_v211('{ADM}','{A}','{EMAIL[A]}',{lit('XOA VINH VIEN:'+EMAIL[A] if confirm else 'invalid')},{str(execute).lower()});"
def ok(p): return p.returncode==0
def require(x,msg):
 if not x: raise AssertionError(msg)
def residual(c,d,uid):
 # Include all user UUID columns (including actor/target), not just named FK tables.
 cols=c.json(d,"select coalesce(jsonb_agg(jsonb_build_array(table_schema,table_name,column_name)),'[]') from information_schema.columns where data_type='uuid' and table_schema in ('public','auth','autotax_private','autotax_cloud_private','storage') and (table_schema,table_name) in (select table_schema,table_name from information_schema.tables where table_type='BASE TABLE');")
 return [s+'.'+t+'.'+col for s,t,col in cols if c.scalar(d,f'select exists(select from {rel(s+"."+t)} where {ident(col)}={lit(uid)});')=='t']

def test_delete(c,d,case):
 seed(c,d,combo=case not in ('D0-plain-admin','D7-forced-rollback'),plain='mixed' in case or case in ('D0-plain-admin','D7-forced-rollback'),reverse='reversed' in case)
 c.sql(d,f"update public.addon_mst_assignments set mst_allowed=true where user_id='{A}' and mst='{M1}'; insert into autotax_cloud_private.mst_grace(user_id,mst,delete_at,reason) values ('{A}','{M3}',now()+interval '3 days','grant_revoked');")
 before=snap(c,d); other=snap(c,d,B)
 if case=='D5-preview':
  p=c.sql(d,hard(False)); require('"preview": true' in p.stdout,'preview receipt'); require(snap(c,d)==before,'preview mutated rows'); return
 if case=='D6-bad-confirm':
  p=c.sql(d,hard(True,False),False); require(not ok(p) and 'explicit_permanent_delete_confirmation_required' in p.stderr,'wrong failure'); require(snap(c,d)==before,'bad confirm mutated'); return
 if case=='D7-forced-rollback':
  c.sql(d,"create function public.a4_abort_delete() returns trigger language plpgsql as $$begin if old.id='"+A+"' then raise exception 'a4_injected_late_abort'; end if; return old; end$$; create trigger a4_abort_delete before delete on auth.users for each row execute function public.a4_abort_delete();")
  p=c.sql(d,hard(),False); require(not ok(p) and 'a4_injected_late_abort' in p.stderr,'late abort not reached'); require(snap(c,d)==before,'rollback not whole-row'); return
 p=c.sql(d,f"delete from auth.users where id='{A}';" if case.endswith('auth') else hard(),False)
 if not ok(p):
  require(snap(c,d)==before,'deletion failure left partial changes'); raise AssertionError('delete failed; rollback preserved: '+p.stderr)
 require(not residual(c,d,A),'residual target UUIDs '+str(residual(c,d,A))); require(snap(c,d,B)==other,'owner B changed')

def lots(c,d,uid=A): return snap(c,d,uid,['public.addon_package_lots'])['public.addon_package_lots']
def test_restore(c,d,case):
 seed(c,d,combo=case in ('R1-combo-restore','R4-expired-restore','R5-nonadmin'))
 other=snap(c,d,B)
 if case=='R5-nonadmin':
  before=snap(c,d); p=c.sql(d,adjust(LOT,'revoke',B),False); require(not ok(p) and 'admin_required' in p.stderr,'nonadmin not denied'); require(snap(c,d)==before,'nonadmin modified rows'); return
 if case=='R4-expired-restore':
  c.sql(d,f"update public.addon_package_lots set expires_at=now()-interval '1 day' where id='{LOT}';"); c.sql(d,adjust(LOT,'revoke')); before=snap(c,d); p=c.sql(d,adjust(LOT,'restore'),False); require(not ok(p) and 'expired_mst_restore_requires_new_grant' in p.stderr,'expired restore accepted or wrong rejection'); require(snap(c,d)==before,'expired restore mutated'); return
 if case=='R1-combo-restore':
  before=lots(c,d); c.sql(d,adjust(LOT,'revoke')); mid=lots(c,d); require(len(mid)==1 and mid[0]['family']=='invoice' and mid[0]['remaining']==0,'companion not suspended'); c.sql(d,adjust(LOT,'restore')); require(lots(c,d)==before,'combo lot id, quantity, expiry, quota or snapshot changed'); require(c.scalar(d,f"select count(*) from public.autotax_combo_lot_links_v118 where primary_lot_id='{LOT}';")=='1','link not restored'); require(snap(c,d,B)==other,'B changed'); return
 c.sql(d,f"""insert into public.addon_package_lots(id,user_id,package_code,family,quantity,remaining,price_snapshot,starts_at,expires_at,grant_kind) values ('{LOT}','{A}','MST1','mst',1,1,100,now()-interval '1 day',now()+interval '100 days','paid');
 insert into public.addon_orders(id,user_id,status,package_code,package_validity_days_snapshot,mst_purchase_mode) values ('{ORD}','{A}','paid','MSTDUR',365,'duration');
 insert into public.addon_package_lots(user_id,package_code,family,quantity,remaining,price_snapshot,starts_at,grant_kind,order_id) values ('{A}','MSTDUR','mst',2,2,200,now(),'paid','{ORD}');""")
 before=lots(c,d); alloc=snap(c,d,A,['public.autotax_mst_renewal_allocations_v120']); rem=next(x for x in before if x['order_id']==ORD); require(len(before)==2 and rem['quantity']==1 and len(alloc['public.autotax_mst_renewal_allocations_v120'])==1,'duration initial shape invalid'); c.sql(d,adjust(rem['id'],'revoke')); c.sql(d,adjust(rem['id'],'restore'))
 require(lots(c,d)==before,'restored paid lot lost or expiry/slot/price changed: '+str(lots(c,d))); require(snap(c,d,A,['public.autotax_mst_renewal_allocations_v120'])==alloc,'allocation replay'); require(snap(c,d,B)==other,'owner B changed')
 if case=='R3-duration-replay':
  after=snap(c,d); p=c.sql(d,adjust(rem['id'],'restore'),False); require(not ok(p) and 'package_already_restored' in p.stderr,'second restore accepted'); require(snap(c,d)==after,'repeat restore mutated')

def test_quota(c,d,case):
 seed(c,d); other=snap(c,d,B)
 if case=='Q1-combo-capacity-rollback': c.sql(d,f"update public.addon_mst_assignments set mst_allowed=true where user_id='{A}' and mst in ('{M1}','{M2}');")
 before=snap(c,d)
 p=c.sql(d,v127([M9] if case=='Q3-cross-owner' else [M3],'COMBO1'),False)
 if case!='Q2-combo-capacity-ok':
  want='mst_not_linked_to_user' if case=='Q3-cross-owner' else 'mst_capacity_reached'; require(not ok(p) and want in p.stderr,'wrong cap/owner rejection '+p.stderr); require(snap(c,d)==before,'grant error did not roll back entire write-set')
 else:
  require(ok(p),p.stderr); ls=lots(c,d); require(len(ls)==2 and sum(x['quantity'] for x in ls if x['family']=='mst')==1 and sum(x['remaining'] for x in ls if x['family']=='invoice')==50,'combo counted as extra MST or quota wrong'); require(c.scalar(d,f"select count(*) from public.addon_mst_assignments where user_id='{A}' and mst_allowed;")=='1','allowed count')
 require(snap(c,d,B)==other,'owner B changed')

def wait_query(c,d,sql,timeout=5):
 end=time.monotonic()+timeout
 while time.monotonic()<end:
  if c.scalar(d,sql)=='t': return
  time.sleep(.05)
 raise RuntimeError('barrier not reached: '+sql)
def test_locks(c,d,case):
 seed(c,d,plain=case=='L4-revoke-grant'); other=snap(c,d,B)
 if case=='L4-revoke-grant':
  lot=lots(c,d)[0]['id']; first=adjust(lot,'revoke'); second=v127([M1],'MST1')
 else:
  first_mst,second_mst=(M2,M1) if case=='L3-opposite' else (M1,M2)
  c.sql(d,f"insert into autotax_cloud_private.mst_grace(user_id,mst,delete_at,reason) values ('{A}','{first_mst}',now()-interval '2 days','grant_revoked'),('{A}','{second_mst}',now()-interval '1 day','grant_revoked');")
  claim="set role service_role; select count(*) from public.autotax_cloud_claim_purges_v2(10);"; grant=v127([M1,M2] if case.startswith('L3') else [M1]); first,second=(grant,claim) if case=='L1-grant-first' else (claim,grant)
 if case.startswith('L3'):
  # Use ONLY a fixture row lock to pause the actual claim UPDATE. No synthetic
  # pre-acquisition of grace locks (that could introduce false candidate deadlocks).
  # Force the assignment heap scan order, record ctids and actual blocking PIDs.
  c.sql(d,"create index a4_assignment_order on public.addon_mst_assignments(user_id,mst); cluster public.addon_mst_assignments using a4_assignment_order;")
  c.record({'case':case,'heap_order':c.json(d,f"select jsonb_agg(jsonb_build_array(mst,ctid::text) order by ctid) from public.addon_mst_assignments where user_id='{A}';")})
  blocker=subprocess.Popen(c.argv(d),stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,text=True,encoding='utf-8',env=c.env)
  block_sql=f"set application_name='a4-row-blocker'; begin; select 1 from autotax_cloud_private.mst_grace where user_id='{A}' and mst='{first_mst}' for update;\n"
  blocker.stdin.write(block_sql); blocker.stdin.flush(); c.record({'case':case,'blocker_sql':block_sql})
  def graph(): return c.json(d,"select coalesce(jsonb_agg(jsonb_build_object('pid',pid,'app',application_name,'wait',wait_event,'blocking',pg_blocking_pids(pid))),'[]') from pg_stat_activity where application_name in ('a4-row-blocker','a4-holder','a4-contender');")
  def observe(future,app):
   deadline=time.monotonic()+5
   while time.monotonic()<deadline:
    g=graph(); r=next((x for x in g if x['app']==app),None)
    if future.done() or (r and r['blocking']): return g
    time.sleep(.05)
   raise RuntimeError('concurrency barrier not reached '+app)
  with ThreadPoolExecutor(max_workers=2) as pool:
   try:
    wait_query(c,d,"select exists(select from pg_stat_activity where application_name='a4-row-blocker' and state='idle in transaction' and wait_event='ClientRead');")
    a=pool.submit(c.sql,d,"set application_name='a4-holder'; begin; "+first+' commit;',False)
    ga=observe(a,'a4-holder'); c.record({'case':case,'actual_claim_barrier':ga})
    if a.done(): raise RuntimeError('claim completed before required row-lock barrier; schedule not exercised')
    b=pool.submit(c.sql,d,"set application_name='a4-contender'; set enable_indexscan=off; set enable_bitmapscan=off; set enable_indexonlyscan=off; begin; "+second+' commit;',False)
    gb=observe(b,'a4-contender'); c.record({'case':case,'actual_grant_barrier':gb})
   finally:
    if blocker.poll() is None:
     blocker.stdin.write('commit;\n\\q\n'); blocker.stdin.flush(); blocker.stdin.close(); blocker.wait(timeout=15)
    c.record({'case':case,'blocker_rc':blocker.returncode,'stderr':blocker.stderr.read()})
   p,q=a.result(),b.result()
 else:
  with ThreadPoolExecutor(max_workers=2) as pool:
   a=pool.submit(c.sql,d,"set application_name='a4-holder'; begin; "+first+' select pg_sleep(2); commit;',False)
   wait_query(c,d,"select exists(select from pg_stat_activity where application_name='a4-holder' and wait_event='PgSleep');")
   b=pool.submit(c.sql,d,"set application_name='a4-contender'; begin; "+second+' commit;',False)
   c.record({'case':case,'wait_graph':c.json(d,"select coalesce(jsonb_agg(jsonb_build_object('app',application_name,'wait',wait_event,'blocking',pg_blocking_pids(pid))),'[]') from pg_stat_activity where application_name in ('a4-holder','a4-contender');")})
   p,q=a.result(),b.result()
 require(snap(c,d,B)==other,'B changed'); require(ok(p) and ok(q),'concurrent transaction failed: '+p.stderr+' | '+q.stderr); require('deadlock detected' not in p.stderr+q.stderr,'deadlock')
 if case.startswith('L3'): require(c.scalar(d,f"select count(*) from public.addon_mst_assignments where user_id='{A}' and mst_allowed and mst in ('{M1}','{M2}');")=='2','grant lost')

# Exact candidate patch acceptance: no patch construction here; only immutable CC1 forward/reverse with hashes.
def validate_post(c,d,manifest):
 require(bool(manifest) and all(isinstance(v,str) and re.fullmatch(r'[0-9a-f]{32}',v) for v in manifest.values()),'invalid post fingerprint manifest')
 for sig,md5 in manifest.items(): require(c.scalar(d,f'select md5(pg_get_functiondef({lit(sig)}::regprocedure));')==md5,'post fingerprint mismatch '+sig)
def schema_dump(c,d):
 # compare routine body/ACL, constraints and triggers for the complete fixture scope (no data/sequence changes inferred).
 return c.json(d,"""select jsonb_build_object('fn',(select jsonb_agg(jsonb_build_array(n.nspname,p.proname,pg_get_function_identity_arguments(p.oid),md5(pg_get_functiondef(p.oid)),p.proacl::text) order by n.nspname,p.proname,pg_get_function_identity_arguments(p.oid)) from pg_proc p join pg_namespace n on n.oid=p.pronamespace where n.nspname in ('public','autotax_cloud_private','autotax_private','auth') and p.prokind='f'),'triggers',(select jsonb_agg(jsonb_build_array(tgrelid::regclass::text,tgname,pg_get_triggerdef(oid),tgenabled) order by tgrelid::regclass::text,tgname) from pg_trigger where not tgisinternal),'constraints',(select jsonb_agg(jsonb_build_array(conrelid::regclass::text,conname,pg_get_constraintdef(oid)) order by conrelid::regclass::text,conname) from pg_constraint where connamespace in ('public'::regnamespace,'auth'::regnamespace,'autotax_cloud_private'::regnamespace,'autotax_private'::regnamespace)));""")
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--memory-repo',type=pathlib.Path); ap.add_argument('--pg-bin',type=pathlib.Path,required=True); ap.add_argument('--out',type=pathlib.Path,required=True); ap.add_argument('--forward',type=pathlib.Path); ap.add_argument('--forward-sha256'); ap.add_argument('--rollback',type=pathlib.Path); ap.add_argument('--rollback-sha256'); ap.add_argument('--post-md5',type=pathlib.Path); ap.add_argument('--post-md5-sha256'); ap.add_argument('--preflight',action='store_true'); ap.add_argument('--input-dir',type=pathlib.Path,help='offline exact files named by INPUTS keys, instead of Git checkout'); a=ap.parse_args(); a.out=a.out.resolve(); a.out.mkdir(parents=True,exist_ok=False); c=Cluster(a.pg_bin.resolve(),a.out); results=[]; phase='candidate' if a.forward else 'baseline'; blocked=None
 try:
  c.record({'scope':'production-shape synthetic only','phase':phase,'native_pg_required':'17.11','cases':CASES})
  if a.preflight:
   for name in ('postgres','initdb','pg_ctl','psql'): c.cmd([c.exe(name),'--version'],check=True)
   print('preflight PASS (not SQL test)'); return 0
  require(bool(a.memory_repo) != bool(a.input_dir),'specify one verified input source')
  if a.input_dir:
   inputs={k:(a.input_dir/k).read_bytes() for k in INPUTS}; manifest={k:{'commit':v[0],'path':v[1],'git_blob':v[2],'sha256':sha(inputs[k])} for k,v in INPUTS.items()}; require(all(blob(inputs[k])==v[2] for k,v in INPUTS.items()),'input blob mismatch')
  else: inputs,manifest=read_inputs(a.memory_repo)
  (a.out/'inputs.json').write_text(json.dumps(manifest,indent=2)); rows,triggers=routines(inputs); c.record({'catalog_routines':{k:v['md5'] for k,v in rows.items()},'triggers':triggers});
  if a.forward:
   for p,h in [(a.forward,a.forward_sha256),(a.rollback,a.rollback_sha256),(a.post_md5,a.post_md5_sha256)]: require(p and h and sha(p.read_bytes())==h,'missing or mismatched CC1 patch/hash')
  c.start(); c.sql('postgres','create database baseline;'); fixture=a.out/'production-fixture.sql'; fixture.write_bytes(inputs['fixture']); c.file('baseline',fixture); c.sql('baseline',ddl_only(inputs['ddl_source'])); c.sql('baseline',inputs['stubs'].decode('utf-8-sig')); exact_load(c,'baseline',rows,triggers)
  base='baseline'
  if a.forward:
   c.clone('candidate'); c.file('candidate',a.forward.resolve()); validate_post(c,'candidate',json.loads(a.post_md5.read_text())); base='candidate'
  for i,case in enumerate(CASES):
   if case=='RB-schema-data' and not a.forward: results.append({'id':case,'status':'NOT_RUN','reason':'no CC1 forward/rollback received'}); continue
   d='case_'+str(i); c.clone(d,base)
   try:
    if case.startswith('D'): test_delete(c,d,case)
    elif case.startswith('R') and case!='RB-schema-data': test_restore(c,d,case)
    elif case.startswith('Q'): test_quota(c,d,case)
    elif case.startswith('L'): test_locks(c,d,case)
    else:
     c.clone('rb_reference','baseline'); seed(c,'rb_reference',combo=True,plain=True); seed(c,d,combo=True,plain=True); before=snap(c,d); c.file(d,a.rollback.resolve()); require(snap(c,d)==before,'rollback changed data'); require(schema_dump(c,d)==schema_dump(c,'rb_reference'),'rollback routine/trigger/constraint mismatch')
    results.append({'id':case,'status':'PASS'})
   except AssertionError as e: results.append({'id':case,'status':'FAIL','detail':str(e)})
   except Exception as e: results.append({'id':case,'status':'BLOCKED','detail':str(e)}); c.record({'case':case,'exception':traceback.format_exc()})
 except Exception as e:
  blocked=str(e); c.record({'setup':'BLOCKED','exception':traceback.format_exc()})
 finally:
  c.stop()
  if blocked:
   seen={r['id'] for r in results}; results.extend({'id':x,'status':'BLOCKED','reason':blocked} for x in CASES if x not in seen)
  (a.out/'results.json').write_text(json.dumps({'phase':phase,'fixture':'exact captured routine bodies + adapted CC1 fixture DDL/stubs; not complete hosted schema','setup_blocker':blocked,'results':results},indent=2)); print(json.dumps({'phase':phase,'counts':{s:sum(r['status']==s for r in results) for s in ('PASS','FAIL','BLOCKED','NOT_RUN')},'blocker':blocked}))
 return 2 if blocked or any(x['status']=='BLOCKED' for x in results) else 1 if any(x['status']=='FAIL' for x in results) else 0
if __name__=='__main__': sys.exit(main())
