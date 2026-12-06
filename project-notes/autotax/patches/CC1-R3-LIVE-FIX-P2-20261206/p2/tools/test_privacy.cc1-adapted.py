import subprocess,os,json,concurrent.futures
from pathlib import Path
root=Path(os.environ['A5_ROOT'])
base=Path(os.environ.get('PG_ROOT','/tmp/a5privacy/pg'))
env=dict(os.environ)
cmd=['psql','-h','127.0.0.1','-p','55417','-U','postgres','-d',os.environ['PG_DATABASE'],'-X','-qAt','-v','ON_ERROR_STOP=1']
U=lambda i:f'00000000-0000-0000-0000-00000000000{i}'
S=lambda i:f'10000000-0000-0000-0000-00000000000{i}'
N=lambda i:f'20000000-0000-0000-0000-{i:012d}'
E=lambda i:f'30000000-0000-0000-0000-{i:012d}'
results=[]
def query(sql,i=None,aal='aal2',role='authenticated',sid=None):
 if i is not None: sql=f"SET ROLE {role}; SET request.jwt.claim.sub='{U(i)}'; SET request.jwt.claims='{json.dumps({'session_id':sid or S(i),'aal':aal})}';"+sql
 r=subprocess.run(cmd,input=sql,text=True,capture_output=True,env=env);return r

def run(label,sql,i=None,check=lambda v:True,error=None,**kw):
 r=query(sql,i,**kw); out=r.stdout.strip(); ok=(r.returncode!=0 and error in r.stderr) if error else (r.returncode==0 and check(out));results.append((label,ok));print(('PASS' if ok else 'FAIL')+' '+label+((' | '+r.stderr.strip()[:300]) if not ok else ''),flush=True);return out

def rpc(name,args):return 'SELECT public.autotax_privacy_'+name+'_v1('+args+');'
def submit(i,n,kind='access',scope='all'):return rpc('submit',f"'{U(i)}','{N(n)}','{kind}','{scope}'")
def obj(s):return json.loads(s)
def trans(i,r,rev,nxt,e=None,reason=None):return rpc('admin_transition',f"'{U(i)}','{r}',{rev},'{nxt}',"+(f"'{E(e)}'" if e else 'NULL')+','+(f"'{reason}'" if reason else 'NULL'))
a=obj(run('intake AAL1',submit(1,1,'deletion'),1,aal='aal1',check=lambda s:obj(s)['status']=='received')); rid=a['request_id']
run('retry same nonce',submit(1,1,'deletion'),1,check=lambda s:obj(s)['request_id']==rid)
run('nonce mismatch',submit(1,1,'access'),1,error='privacy_nonce_conflict')
run('stale owner',submit(1,2),2,error='privacy_stale_owner')
run('cross owner list',rpc('my_requests',f"'{U(2)}'"),2,check=lambda s:obj(s)==[])
run('invalid scope',submit(1,3,'access','secret'),1,error='privacy_invalid_request')
run('wrong session',submit(1,4),1,sid=S(2),error='privacy_session_or_proof_required')
run('anonymous denied',submit(1,4),1,role='anon',error='permission denied')
run('service role denied',submit(1,4),1,role='service_role',error='permission denied')
run('direct private access denied','SELECT * FROM autotax_private.privacy_requests_v1;',1,error='permission denied')
run('non admin queue',rpc('admin_queue',f"'{U(1)}'"),1,error='privacy_admin_required')
run('admin AAL1 denied',rpc('admin_queue',f"'{U(3)}'"),3,aal='aal1',error='privacy_session_or_proof_required')
run('admin queue scoped',rpc('admin_queue',f"'{U(3)}'"),3,check=lambda s:obj(s)[0]['request_id']==rid and 'owner_id' not in obj(s)[0])
run('export AAL1 denied',rpc('export_page',f"'{U(1)}','profile'"),1,aal='aal1',error='privacy_session_or_proof_required')
run('export profile excludes others and secrets',rpc('export_page',f"'{U(1)}','profile'"),1,check=lambda s:'owner@example.invalid' in s and 'other@example.invalid' not in s and 'SECRET' not in s and obj(s)['full_response'] is False)
run('export orders allowlist',rpc('export_page',f"'{U(1)}','orders'"),1,check=lambda s:len(obj(s)['items'])==1 and 'SECRET' not in s and 'OTHER' not in s)
run('export pagination',rpc('export_page',f"'{U(1)}','mst',0,1"),1,check=lambda s:len(obj(s)['items'])==1 and obj(s)['next_offset']==1 and 'SECRET' not in s)
run('export page2',rpc('export_page',f"'{U(1)}','mst',1,1"),1,check=lambda s:obj(s)['items'][0]['mst']=='TEST-2' and obj(s)['next_offset'] is None)
run('export invalid section',rpc('export_page',f"'{U(1)}','auth.users'"),1,error='privacy_section_not_allowed')
run('export stale owner',rpc('export_page',f"'{U(1)}','profile'"),2,error='privacy_stale_owner')
run('preflight unverified denied',rpc('deletion_preflight',f"'{U(3)}','{rid}',0"),3,error='privacy_preflight_not_verified')
run('ack persisted',trans(3,rid,0,'acknowledged'),3,check=lambda s:obj(s)['revision']==1 and obj(s)['acknowledged_at'] is not None)
run('stale revision',trans(3,rid,0,'acknowledged'),3,error='privacy_stale_revision')
run('skip verification denied',trans(3,rid,1,'in_progress',1,'scope_reviewed'),3,error='privacy_invalid_transition')
run('verified requires evidence',trans(3,rid,1,'verified',None,'identity_verified'),3,error='privacy_evidence_required')
run('verified',trans(3,rid,1,'verified',1,'identity_verified'),3,check=lambda s:obj(s)['revision']==2)
run('preflight no execute and own paid count',rpc('deletion_preflight',f"'{U(3)}','{rid}',2"),3,check=lambda s:obj(s)['can_execute'] is False and obj(s)['paid_orders']==1)
run('evidence replay denied',trans(3,rid,2,'in_progress',1,'scope_reviewed'),3,error='privacy_evidence_replay')
run('in progress',trans(3,rid,2,'in_progress',2,'scope_reviewed'),3)
run('await retention',trans(3,rid,3,'awaiting_execution',3,'retention_review'),3)
run('outcome attestation',trans(3,rid,4,'outcome_reported',4,'action_reported'),3,check=lambda s:obj(s)['execution_confirmed'] is False)
run('same admin final review denied',trans(3,rid,5,'reviewed',5,'outcome_reviewed'),3,error='privacy_independent_review_required')
run('second admin review not completion',trans(4,rid,5,'reviewed',5,'outcome_reviewed'),4,check=lambda s:obj(s)['status']=='reviewed' and obj(s)['execution_confirmed'] is False)
run('one feedback and one reply',f"SELECT (SELECT count(*) FROM public.addon_customer_feedback WHERE id='{rid}'),(SELECT count(*) FROM public.addon_feedback_replies WHERE feedback_id='{rid}');",check=lambda s:s=='1|1')
run('privacy feedback protected',f"DELETE FROM public.addon_customer_feedback WHERE id='{rid}';",error='privacy_reply_retention_hold')
run('paid rows and auth preserved','SELECT (SELECT count(*) FROM public.addon_orders),(SELECT count(*) FROM auth.users);',check=lambda s:s=='2|4')
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
 rs=list(ex.map(lambda _:query(submit(1,50),1),range(2)))
ok=all(r.returncode==0 for r in rs) and len({obj(r.stdout)['request_id'] for r in rs})==1;results.append(('concurrent retry same nonce',ok));print(('PASS' if ok else 'FAIL')+' concurrent retry same nonce')
run('pagination my requests',rpc('my_requests',f"'{U(1)}',NULL,NULL,1"),1,check=lambda s:len(obj(s))==1)
run('snapshot projected 21 sections',rpc('export_snapshot',f"'{U(1)}'"),1,check=lambda s:len(obj(s)['sections'])==21 and obj(s)['snapshot_consistent'] and not obj(s)['full_response'] and 'SECRET' not in s and 'OTHER' not in s)
run('snapshot wrong owner',rpc('export_snapshot',f"'{U(1)}'"),2,error='privacy_stale_owner')
run('snapshot AAL1 denied',rpc('export_snapshot',f"'{U(1)}'"),1,aal='aal1',error='privacy_session_or_proof_required')
run('snapshot excludes direct service role',rpc('export_snapshot',f"'{U(1)}'"),1,role='service_role',error='permission denied')
run('device metadata safe',rpc('export_page',f"'{U(1)}','devices'"),1,check=lambda s:'own device' in s and 'SECRET' not in s and 'OTHER' not in s)
run('share membership own only',rpc('export_page',f"'{U(1)}','share_memberships'"),1,check=lambda s:len(obj(s)['items'])==1 and 'OWN_SHARE' not in s and 'OTHER_SHARE' not in s)
run('XML index no path',rpc('export_page',f"'{U(1)}','xml_contribution_index'"),1,check=lambda s:'synthetic' in s and 'SECRET_PATH' not in s)
run('ticket meta actual canonical',rpc('ticket_meta',f"'{U(1)}','{rid}',false"),1,check=lambda s:obj(s)['category']=='privacy')
run('ticket meta cross owner returns null',rpc('ticket_meta',f"'{U(2)}','{rid}',false"),2,check=lambda s:s=='')
run('ticket meta fake admin denied',rpc('ticket_meta',f"'{U(2)}','{rid}',true"),2,error='privacy_admin_required')
run('ticket meta admin',rpc('ticket_meta',f"'{U(3)}','{rid}',true"),3,check=lambda s:obj(s)['managed'] is True)
run('reply retention hold',f"DELETE FROM public.addon_feedback_replies WHERE feedback_id='{rid}';",error='privacy_reply_retention_hold')
run('ordinary feedback delete unchanged',"WITH f AS (INSERT INTO public.addon_customer_feedback(user_id,body) VALUES('00000000-0000-0000-0000-000000000001','ordinary') RETURNING id) INSERT INTO public.addon_feedback_replies(feedback_id,body) SELECT id,'ordinary' FROM f; DELETE FROM public.addon_feedback_replies WHERE body='ordinary';",check=lambda s:s=='')
run('managed account deletion rolls back',f"DELETE FROM auth.users WHERE id='{U(1)}';",error='privacy_reply_retention_hold')
run('paid rows preserved after cascade failure','SELECT count(*) FROM public.addon_orders;',check=lambda s:s=='2')
run('snapshot row cap fail closed',f"INSERT INTO public.addon_device_sessions(user_id,device_label) SELECT '{U(1)}','synthetic' FROM generate_series(1,100);",check=lambda s:s=='')
run('snapshot over cap no partial success',rpc('export_snapshot',f"'{U(1)}'"),1,error='privacy_snapshot_row_limit_use_managed_export')
run('cleanup synthetic cap fixture',"DELETE FROM public.addon_device_sessions WHERE device_label='synthetic';")
r2=obj(query(submit(1,50),1).stdout)['request_id']
run('cancel reviewed denied',rpc('cancel_request',f"'{U(1)}','{rid}',6"),1,error='privacy_cancel_requires_review')
run('cancel cross owner denied',rpc('cancel_request',f"'{U(2)}','{r2}',0"),2,error='privacy_request_not_found')
run('cancel stale revision denied',rpc('cancel_request',f"'{U(1)}','{r2}',7"),1,error='privacy_stale_revision')
run('cancel persists',rpc('cancel_request',f"'{U(1)}','{r2}',0"),1,check=lambda s:obj(s)['status']=='withdrawn' and obj(s)['revision']==1)
run('cancel retry idempotent',rpc('cancel_request',f"'{U(1)}','{r2}',0"),1,check=lambda s:obj(s)['status']=='withdrawn' and obj(s)['revision']==1)
run('withdrawn cannot advance',trans(3,r2,1,'acknowledged'),3,error='privacy_invalid_transition')
run('rollback populated fails closed',(root/'rollback.sql').read_text(),error='privacy_rollback_requires_retention_plan')
run('disable preserves records',(root/'disable.sql').read_text())
run('disabled submit denied',submit(1,99),1,error='permission denied')
run('disabled export denied',rpc('export_snapshot',f"'{U(1)}'"),1,error='permission denied')
run('disabled status still available',rpc('my_requests',f"'{U(1)}'"),1,check=lambda s:len(obj(s))==2)
run('ledger retained after disable','SELECT count(*) FROM autotax_private.privacy_requests_v1;',check=lambda s:s=='2')
print(f'TOTAL {sum(ok for _,ok in results)}/{len(results)} PASS');raise SystemExit(not all(ok for _,ok in results))
