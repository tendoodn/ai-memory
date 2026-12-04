-- REVIEW ONLY: no live execution authorized. Run on disposable PostgreSQL 17 first.
begin;
set local lock_timeout='5s';
set local statement_timeout='90s';
lock table public.addon_profiles,public.addon_mst_password_v118,public.autotax_tendoo_identity_v1 in access exclusive mode;
do $a4_guard$
begin
if current_user<>'postgres' then raise exception 'A4 requires reviewed postgres migration owner'; end if;
if to_regprocedure('public.autotax_vault_snapshot_v2()') is not null or to_regprocedure('public.autotax_vault_replace_v2(jsonb,jsonb,boolean)') is not null or to_regprocedure('public.autotax_vault_write_guard_v2()') is not null then raise exception 'V2 already present or partial'; end if;
if (select array_agg(attname::text order by attnum) from pg_attribute where attrelid=to_regclass('public.addon_mst_password_v118') and attnum>0 and not attisdropped) is distinct from array['user_id','mst','iv','ciphertext','key_version','updated_at']::text[] then raise exception 'A4 column preimage mismatch: addon_mst_password_v118'; end if;
if not exists(select 1 from pg_attribute a left join pg_attrdef d on d.adrelid=a.attrelid and d.adnum=a.attnum where a.attrelid=to_regclass('public.addon_mst_password_v118') and a.attname='user_id' and not a.attisdropped and format_type(a.atttypid,a.atttypmod)='uuid' and a.attnotnull=true and pg_get_expr(d.adbin,d.adrelid) is not distinct from null) then raise exception 'A4 column attributes mismatch: addon_mst_password_v118.user_id'; end if;
if not exists(select 1 from pg_attribute a left join pg_attrdef d on d.adrelid=a.attrelid and d.adnum=a.attnum where a.attrelid=to_regclass('public.addon_mst_password_v118') and a.attname='mst' and not a.attisdropped and format_type(a.atttypid,a.atttypmod)='text' and a.attnotnull=true and pg_get_expr(d.adbin,d.adrelid) is not distinct from null) then raise exception 'A4 column attributes mismatch: addon_mst_password_v118.mst'; end if;
if not exists(select 1 from pg_attribute a left join pg_attrdef d on d.adrelid=a.attrelid and d.adnum=a.attnum where a.attrelid=to_regclass('public.addon_mst_password_v118') and a.attname='iv' and not a.attisdropped and format_type(a.atttypid,a.atttypmod)='text' and a.attnotnull=true and pg_get_expr(d.adbin,d.adrelid) is not distinct from null) then raise exception 'A4 column attributes mismatch: addon_mst_password_v118.iv'; end if;
if not exists(select 1 from pg_attribute a left join pg_attrdef d on d.adrelid=a.attrelid and d.adnum=a.attnum where a.attrelid=to_regclass('public.addon_mst_password_v118') and a.attname='ciphertext' and not a.attisdropped and format_type(a.atttypid,a.atttypmod)='text' and a.attnotnull=true and pg_get_expr(d.adbin,d.adrelid) is not distinct from null) then raise exception 'A4 column attributes mismatch: addon_mst_password_v118.ciphertext'; end if;
if not exists(select 1 from pg_attribute a left join pg_attrdef d on d.adrelid=a.attrelid and d.adnum=a.attnum where a.attrelid=to_regclass('public.addon_mst_password_v118') and a.attname='key_version' and not a.attisdropped and format_type(a.atttypid,a.atttypmod)='integer' and a.attnotnull=true and pg_get_expr(d.adbin,d.adrelid) is not distinct from '1') then raise exception 'A4 column attributes mismatch: addon_mst_password_v118.key_version'; end if;
if not exists(select 1 from pg_attribute a left join pg_attrdef d on d.adrelid=a.attrelid and d.adnum=a.attnum where a.attrelid=to_regclass('public.addon_mst_password_v118') and a.attname='updated_at' and not a.attisdropped and format_type(a.atttypid,a.atttypmod)='timestamp with time zone' and a.attnotnull=true and pg_get_expr(d.adbin,d.adrelid) is not distinct from 'now()') then raise exception 'A4 column attributes mismatch: addon_mst_password_v118.updated_at'; end if;
if (select array_agg(attname::text order by attnum) from pg_attribute where attrelid=to_regclass('public.addon_profiles') and attnum>0 and not attisdropped) is distinct from array['user_id','email','display_name','created_at']::text[] then raise exception 'A4 column preimage mismatch: addon_profiles'; end if;
if not exists(select 1 from pg_attribute a left join pg_attrdef d on d.adrelid=a.attrelid and d.adnum=a.attnum where a.attrelid=to_regclass('public.addon_profiles') and a.attname='user_id' and not a.attisdropped and format_type(a.atttypid,a.atttypmod)='uuid' and a.attnotnull=true and pg_get_expr(d.adbin,d.adrelid) is not distinct from null) then raise exception 'A4 column attributes mismatch: addon_profiles.user_id'; end if;
if not exists(select 1 from pg_attribute a left join pg_attrdef d on d.adrelid=a.attrelid and d.adnum=a.attnum where a.attrelid=to_regclass('public.addon_profiles') and a.attname='email' and not a.attisdropped and format_type(a.atttypid,a.atttypmod)='text' and a.attnotnull=true and pg_get_expr(d.adbin,d.adrelid) is not distinct from null) then raise exception 'A4 column attributes mismatch: addon_profiles.email'; end if;
if not exists(select 1 from pg_attribute a left join pg_attrdef d on d.adrelid=a.attrelid and d.adnum=a.attnum where a.attrelid=to_regclass('public.addon_profiles') and a.attname='display_name' and not a.attisdropped and format_type(a.atttypid,a.atttypmod)='text' and a.attnotnull=false and pg_get_expr(d.adbin,d.adrelid) is not distinct from null) then raise exception 'A4 column attributes mismatch: addon_profiles.display_name'; end if;
if not exists(select 1 from pg_attribute a left join pg_attrdef d on d.adrelid=a.attrelid and d.adnum=a.attnum where a.attrelid=to_regclass('public.addon_profiles') and a.attname='created_at' and not a.attisdropped and format_type(a.atttypid,a.atttypmod)='timestamp with time zone' and a.attnotnull=true and pg_get_expr(d.adbin,d.adrelid) is not distinct from 'now()') then raise exception 'A4 column attributes mismatch: addon_profiles.created_at'; end if;
if (select array_agg(attname::text order by attnum) from pg_attribute where attrelid=to_regclass('public.autotax_tendoo_identity_v1') and attnum>0 and not attisdropped) is distinct from array['user_id','mst','iv','ciphertext','key_version','updated_at']::text[] then raise exception 'A4 column preimage mismatch: autotax_tendoo_identity_v1'; end if;
if not exists(select 1 from pg_attribute a left join pg_attrdef d on d.adrelid=a.attrelid and d.adnum=a.attnum where a.attrelid=to_regclass('public.autotax_tendoo_identity_v1') and a.attname='user_id' and not a.attisdropped and format_type(a.atttypid,a.atttypmod)='uuid' and a.attnotnull=true and pg_get_expr(d.adbin,d.adrelid) is not distinct from null) then raise exception 'A4 column attributes mismatch: autotax_tendoo_identity_v1.user_id'; end if;
if not exists(select 1 from pg_attribute a left join pg_attrdef d on d.adrelid=a.attrelid and d.adnum=a.attnum where a.attrelid=to_regclass('public.autotax_tendoo_identity_v1') and a.attname='mst' and not a.attisdropped and format_type(a.atttypid,a.atttypmod)='text' and a.attnotnull=true and pg_get_expr(d.adbin,d.adrelid) is not distinct from null) then raise exception 'A4 column attributes mismatch: autotax_tendoo_identity_v1.mst'; end if;
if not exists(select 1 from pg_attribute a left join pg_attrdef d on d.adrelid=a.attrelid and d.adnum=a.attnum where a.attrelid=to_regclass('public.autotax_tendoo_identity_v1') and a.attname='iv' and not a.attisdropped and format_type(a.atttypid,a.atttypmod)='text' and a.attnotnull=true and pg_get_expr(d.adbin,d.adrelid) is not distinct from null) then raise exception 'A4 column attributes mismatch: autotax_tendoo_identity_v1.iv'; end if;
if not exists(select 1 from pg_attribute a left join pg_attrdef d on d.adrelid=a.attrelid and d.adnum=a.attnum where a.attrelid=to_regclass('public.autotax_tendoo_identity_v1') and a.attname='ciphertext' and not a.attisdropped and format_type(a.atttypid,a.atttypmod)='text' and a.attnotnull=true and pg_get_expr(d.adbin,d.adrelid) is not distinct from null) then raise exception 'A4 column attributes mismatch: autotax_tendoo_identity_v1.ciphertext'; end if;
if not exists(select 1 from pg_attribute a left join pg_attrdef d on d.adrelid=a.attrelid and d.adnum=a.attnum where a.attrelid=to_regclass('public.autotax_tendoo_identity_v1') and a.attname='key_version' and not a.attisdropped and format_type(a.atttypid,a.atttypmod)='smallint' and a.attnotnull=true and pg_get_expr(d.adbin,d.adrelid) is not distinct from '1') then raise exception 'A4 column attributes mismatch: autotax_tendoo_identity_v1.key_version'; end if;
if not exists(select 1 from pg_attribute a left join pg_attrdef d on d.adrelid=a.attrelid and d.adnum=a.attnum where a.attrelid=to_regclass('public.autotax_tendoo_identity_v1') and a.attname='updated_at' and not a.attisdropped and format_type(a.atttypid,a.atttypmod)='timestamp with time zone' and a.attnotnull=true and pg_get_expr(d.adbin,d.adrelid) is not distinct from 'now()') then raise exception 'A4 column attributes mismatch: autotax_tendoo_identity_v1.updated_at'; end if;
if not exists(select 1 from pg_constraint where conrelid=to_regclass('public.addon_mst_password_v118') and conname='addon_mst_password_v118_ciphertext_check' and pg_get_constraintdef(oid)='CHECK (((length(ciphertext) >= 24) AND (length(ciphertext) <= 1500)))' and convalidated) then raise exception 'A4 constraint mismatch: addon_mst_password_v118_ciphertext_check'; end if;
if not exists(select 1 from pg_constraint where conrelid=to_regclass('public.addon_mst_password_v118') and conname='addon_mst_password_v118_iv_check' and pg_get_constraintdef(oid)='CHECK (((length(iv) >= 16) AND (length(iv) <= 60)))' and convalidated) then raise exception 'A4 constraint mismatch: addon_mst_password_v118_iv_check'; end if;
if not exists(select 1 from pg_constraint where conrelid=to_regclass('public.addon_mst_password_v118') and conname='addon_mst_password_v118_key_version_check' and pg_get_constraintdef(oid)='CHECK ((key_version = 1))' and convalidated) then raise exception 'A4 constraint mismatch: addon_mst_password_v118_key_version_check'; end if;
if not exists(select 1 from pg_constraint where conrelid=to_regclass('public.addon_mst_password_v118') and conname='addon_mst_password_v118_mst_check' and pg_get_constraintdef(oid)='CHECK ((mst ~ ''^([0-9]{10}|[0-9]{12}|[0-9]{13})$''::text))' and convalidated) then raise exception 'A4 constraint mismatch: addon_mst_password_v118_mst_check'; end if;
if not exists(select 1 from pg_constraint where conrelid=to_regclass('public.addon_mst_password_v118') and conname='addon_mst_password_v118_pkey' and pg_get_constraintdef(oid)='PRIMARY KEY (user_id, mst)' and convalidated) then raise exception 'A4 constraint mismatch: addon_mst_password_v118_pkey'; end if;
if not exists(select 1 from pg_constraint where conrelid=to_regclass('public.addon_mst_password_v118') and conname='addon_mst_password_v118_user_id_fkey' and pg_get_constraintdef(oid)='FOREIGN KEY (user_id) REFERENCES auth.users(id) ON DELETE CASCADE' and convalidated) then raise exception 'A4 constraint mismatch: addon_mst_password_v118_user_id_fkey'; end if;
if not exists(select 1 from pg_constraint where conrelid=to_regclass('public.addon_profiles') and conname='addon_profiles_pkey' and pg_get_constraintdef(oid)='PRIMARY KEY (user_id)' and convalidated) then raise exception 'A4 constraint mismatch: addon_profiles_pkey'; end if;
if not exists(select 1 from pg_constraint where conrelid=to_regclass('public.addon_profiles') and conname='addon_profiles_user_id_fkey' and pg_get_constraintdef(oid)='FOREIGN KEY (user_id) REFERENCES auth.users(id) ON DELETE CASCADE' and convalidated) then raise exception 'A4 constraint mismatch: addon_profiles_user_id_fkey'; end if;
if not exists(select 1 from pg_constraint where conrelid=to_regclass('public.autotax_tendoo_identity_v1') and conname='autotax_tendoo_identity_v1_ciphertext_check' and pg_get_constraintdef(oid)='CHECK (((length(ciphertext) >= 24) AND (length(ciphertext) <= 8192)))' and convalidated) then raise exception 'A4 constraint mismatch: autotax_tendoo_identity_v1_ciphertext_check'; end if;
if not exists(select 1 from pg_constraint where conrelid=to_regclass('public.autotax_tendoo_identity_v1') and conname='autotax_tendoo_identity_v1_iv_check' and pg_get_constraintdef(oid)='CHECK ((length(iv) = 16))' and convalidated) then raise exception 'A4 constraint mismatch: autotax_tendoo_identity_v1_iv_check'; end if;
if not exists(select 1 from pg_constraint where conrelid=to_regclass('public.autotax_tendoo_identity_v1') and conname='autotax_tendoo_identity_v1_key_version_check' and pg_get_constraintdef(oid)='CHECK ((key_version = 1))' and convalidated) then raise exception 'A4 constraint mismatch: autotax_tendoo_identity_v1_key_version_check'; end if;
if not exists(select 1 from pg_constraint where conrelid=to_regclass('public.autotax_tendoo_identity_v1') and conname='autotax_tendoo_identity_v1_mst_check' and pg_get_constraintdef(oid)='CHECK ((mst ~ ''^(\d{10}|\d{12}|\d{13})$''::text))' and convalidated) then raise exception 'A4 constraint mismatch: autotax_tendoo_identity_v1_mst_check'; end if;
if not exists(select 1 from pg_constraint where conrelid=to_regclass('public.autotax_tendoo_identity_v1') and conname='autotax_tendoo_identity_v1_pkey' and pg_get_constraintdef(oid)='PRIMARY KEY (user_id, mst)' and convalidated) then raise exception 'A4 constraint mismatch: autotax_tendoo_identity_v1_pkey'; end if;
if not exists(select 1 from pg_constraint where conrelid=to_regclass('public.autotax_tendoo_identity_v1') and conname='autotax_tendoo_identity_v1_user_id_fkey' and pg_get_constraintdef(oid)='FOREIGN KEY (user_id) REFERENCES auth.users(id) ON DELETE CASCADE' and convalidated) then raise exception 'A4 constraint mismatch: autotax_tendoo_identity_v1_user_id_fkey'; end if;
if exists(select 1 from pg_trigger where tgrelid in ('public.addon_mst_password_v118'::regclass,'public.autotax_tendoo_identity_v1'::regclass) and not tgisinternal) then raise exception 'Unexpected legacy trigger'; end if;
if not exists(select from pg_policies where schemaname='public' and tablename='addon_mst_password_v118' and policyname='v118_select_owner' and qual='(( SELECT auth.uid() AS uid) = user_id)' and roles=array['authenticated']::name[]) then raise exception 'Vault SELECT policy changed'; end if;
if exists(select from pg_class where oid in ('public.addon_profiles'::regclass,'public.addon_mst_password_v118'::regclass,'public.autotax_tendoo_identity_v1'::regclass) and (not relrowsecurity or relforcerowsecurity)) then raise exception 'Unexpected Vault RLS'; end if;
if md5(pg_get_functiondef(to_regprocedure('public.autotax_share_authorized_v1(text)'))) is distinct from 'd7fa3499a3826c07f88a1d480be7e392' then raise exception 'A4 fingerprint mismatch: public.autotax_share_authorized_v1(text)'; end if;
end
$a4_guard$;

alter table public.addon_profiles add column mst_vault_epoch integer not null default 1 check(mst_vault_epoch>=1);
alter table public.addon_mst_password_v118
 drop constraint addon_mst_password_v118_key_version_check,
 alter column iv drop not null,
 alter column ciphertext drop not null,
 add column identity_iv text,
 add column identity_ciphertext text;
alter table public.addon_mst_password_v118 add constraint mst_vault_identity_length_v2 CHECK (((identity_iv IS NULL) OR ((length(identity_iv) = 16) AND ((length(identity_ciphertext) >= 24) AND (length(identity_ciphertext) <= 8192)))));
alter table public.addon_mst_password_v118 add constraint mst_vault_identity_pair_v2 CHECK (((identity_iv IS NULL) = (identity_ciphertext IS NULL)));
alter table public.addon_mst_password_v118 add constraint mst_vault_key_epoch_v2 CHECK ((key_version >= 1));
alter table public.addon_mst_password_v118 add constraint mst_vault_nonempty_v2 CHECK (((ciphertext IS NOT NULL) OR (identity_ciphertext IS NOT NULL)));
alter table public.addon_mst_password_v118 add constraint mst_vault_password_pair_v2 CHECK (((iv IS NULL) = (ciphertext IS NULL)));
alter policy v118_select_owner on public.addon_mst_password_v118 using (((( SELECT auth.uid() AS uid) = user_id) AND (ciphertext IS NOT NULL)));
CREATE OR REPLACE FUNCTION public.autotax_vault_snapshot_v2()
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare u uuid:=auth.uid(); e integer; r jsonb; legacy jsonb:='[]'::jsonb;
begin
 if u is null then raise exception 'authentication_required'; end if;
 perform pg_catalog.pg_advisory_xact_lock(pg_catalog.hashtextextended('mst-vault:'||u::text,0));
 select mst_vault_epoch into e from public.addon_profiles where user_id=u;
 if e is null then raise exception 'vault_profile_missing'; end if;
 select coalesce(jsonb_agg(jsonb_build_object('mst',mst,'iv',iv,'ciphertext',ciphertext,'identity_iv',identity_iv,'identity_ciphertext',identity_ciphertext,'key_version',key_version,'updated_at',updated_at) order by mst),'[]'::jsonb)
 into r from public.addon_mst_password_v118 where user_id=u;
 if e=1 and to_regclass('public.autotax_tendoo_identity_v1') is not null then
  execute 'select coalesce(jsonb_agg(jsonb_build_object(''mst'',mst,''iv'',iv,''ciphertext'',ciphertext,''key_version'',key_version,''updated_at'',updated_at) order by mst),''[]''::jsonb) from public.autotax_tendoo_identity_v1 where user_id=$1' into legacy using u;
 end if;
 return jsonb_build_object('epoch',e,'rows',r,'legacy',legacy);
end $function$;

CREATE OR REPLACE FUNCTION public.autotax_vault_replace_v2(p_expected jsonb, p_rows jsonb, p_rotate boolean DEFAULT false)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare u uuid:=auth.uid(); actual jsonb; e integer; next_e integer; item jsonb; m text; old_row jsonb;
begin
 if u is null then raise exception 'authentication_required'; end if;
 if p_expected is null or p_rows is null or jsonb_typeof(p_rows)<>'array' or jsonb_array_length(p_rows)>200 or p_rotate is null then raise exception 'invalid_vault_snapshot'; end if;
 perform pg_catalog.pg_advisory_xact_lock(pg_catalog.hashtextextended('mst-vault:'||u::text,0));
 actual:=public.autotax_vault_snapshot_v2();
 if actual is distinct from p_expected then raise exception 'vault_snapshot_conflict'; end if;
 e:=(actual->>'epoch')::integer; next_e:=case when e=1 or p_rotate then e+1 else e end;
 if (select count(distinct v->>'mst') from jsonb_array_elements(p_rows) v)<>jsonb_array_length(p_rows) then raise exception 'invalid_vault_rows'; end if;
 for item in select value from jsonb_array_elements(p_rows) loop
  m:=item->>'mst';
  if m is null or m !~ '^(?:[0-9]{10}|[0-9]{12}|[0-9]{13})$' then raise exception 'invalid_mst'; end if;
  select value into old_row from jsonb_array_elements(actual->'rows') where value->>'mst'=m;
  if old_row is null and not exists(select 1 from public.addon_mst_assignments a where a.user_id=u and a.mst=m) and not public.autotax_share_authorized_v1(m)
    and not exists(select 1 from jsonb_array_elements(actual->'legacy') v where v->>'mst'=m) then raise exception 'mst_profile_not_saved'; end if;
  -- Shared members may store their own encrypted metadata, never a new Tax password.
  if item->>'ciphertext' is not null and coalesce(old_row->>'ciphertext','')='' and not exists(select 1 from public.addon_mst_assignments a where a.user_id=u and a.mst=m) then raise exception 'shared_mst_readonly'; end if;
 end loop;
 -- Preserve legacy data on the first upgrade. Explicit deletes happen only later.
 if e=1 and exists(select 1 from jsonb_array_elements(actual->'legacy') l where not exists(select 1 from jsonb_array_elements(p_rows) n where n->>'mst'=l->>'mst' and n->>'identity_ciphertext' is not null)) then raise exception 'legacy_identity_not_preserved'; end if;
 -- Rotation never changes the set of records or the presence of credentials.
 if p_rotate and exists(select 1 from jsonb_array_elements(actual->'rows') a where not exists(select 1 from jsonb_array_elements(p_rows) n where n->>'mst'=a->>'mst' and (n->>'ciphertext' is null)=(a->>'ciphertext' is null) and (a->>'identity_ciphertext' is null or n->>'identity_ciphertext' is not null))) then raise exception 'vault_rotation_incomplete'; end if;
 update public.addon_profiles set mst_vault_epoch=next_e where user_id=u;
 delete from public.addon_mst_password_v118 a where a.user_id=u and not exists(select 1 from jsonb_array_elements(p_rows) n where n->>'mst'=a.mst);
 for item in select value from jsonb_array_elements(p_rows) loop
  insert into public.addon_mst_password_v118(user_id,mst,iv,ciphertext,identity_iv,identity_ciphertext,key_version,updated_at)
  values(u,item->>'mst',item->>'iv',item->>'ciphertext',item->>'identity_iv',item->>'identity_ciphertext',next_e,now())
  on conflict(user_id,mst) do update set iv=excluded.iv,ciphertext=excluded.ciphertext,identity_iv=excluded.identity_iv,identity_ciphertext=excluded.identity_ciphertext,key_version=excluded.key_version,updated_at=excluded.updated_at;
 end loop;
 return public.autotax_vault_snapshot_v2();
end $function$;

CREATE OR REPLACE FUNCTION public.autotax_vault_write_guard_v2()
 RETURNS trigger
 LANGUAGE plpgsql
 SET search_path TO ''
AS $function$
declare u uuid; e integer;
begin
 if tg_op='DELETE' then u:=old.user_id; else u:=new.user_id; end if;
 perform pg_catalog.pg_advisory_xact_lock(pg_catalog.hashtextextended('mst-vault:'||u::text,0));
 if current_user='authenticated' then
  if auth.uid() is distinct from u then raise exception 'vault_owner_required'; end if;
  select mst_vault_epoch into e from public.addon_profiles where user_id=u;
  if coalesce(e,1)>1 then raise exception 'vault_client_upgrade_required'; end if;
  if tg_table_name='addon_mst_password_v118' and tg_op<>'DELETE' then
   if new.key_version<>1 or new.identity_iv is not null or new.identity_ciphertext is not null or new.ciphertext is null then raise exception 'vault_v2_rpc_required'; end if;
  end if;
 end if;
 if tg_op='DELETE' then return old; else return new; end if;
end $function$;

revoke all on function public.autotax_vault_snapshot_v2(),public.autotax_vault_replace_v2(jsonb,jsonb,boolean),public.autotax_vault_write_guard_v2() from public,anon;
grant execute on function public.autotax_vault_snapshot_v2(),public.autotax_vault_replace_v2(jsonb,jsonb,boolean),public.autotax_vault_write_guard_v2() to authenticated,service_role;
create trigger autotax_vault_write_guard_v2 before insert or delete or update on public.addon_mst_password_v118 for each row execute function public.autotax_vault_write_guard_v2();
do $a4_guard$
begin
if md5(pg_get_functiondef(to_regprocedure('public.autotax_vault_snapshot_v2()'))) is distinct from 'e65e2e82f43b7914996a4b0a5442e838' then raise exception 'A4 fingerprint mismatch: public.autotax_vault_snapshot_v2()'; end if;
if md5(pg_get_functiondef(to_regprocedure('public.autotax_vault_replace_v2(jsonb,jsonb,boolean)'))) is distinct from '6a8395aa90fb51abec901668806fad65' then raise exception 'A4 fingerprint mismatch: public.autotax_vault_replace_v2(jsonb,jsonb,boolean)'; end if;
if md5(pg_get_functiondef(to_regprocedure('public.autotax_vault_write_guard_v2()'))) is distinct from 'e64d995037a7dbdc86cf2b76d926e0af' then raise exception 'A4 fingerprint mismatch: public.autotax_vault_write_guard_v2()'; end if;
end
$a4_guard$;

-- Keep legacy identity table, rows and all existing bytes; first upgrade remains inside the V2 snapshot/replace protocol.


do $preimage$
declare
  replace_oid regprocedure := to_regprocedure('public.autotax_vault_replace_v2(jsonb,jsonb,boolean)');
  snapshot_oid regprocedure := to_regprocedure('public.autotax_vault_snapshot_v2()');
  guard_oid regprocedure := to_regprocedure('public.autotax_vault_write_guard_v2()');
begin
  if replace_oid is null or snapshot_oid is null or guard_oid is null
    or md5(pg_get_functiondef(replace_oid)) <> '6a8395aa90fb51abec901668806fad65'
    or md5(pg_get_functiondef(snapshot_oid)) <> 'e65e2e82f43b7914996a4b0a5442e838'
    or md5(pg_get_functiondef(guard_oid)) <> 'e64d995037a7dbdc86cf2b76d926e0af'
    or (select prorettype from pg_proc where oid = replace_oid) <> 'jsonb'::regtype
    or (select prorettype from pg_proc where oid = snapshot_oid) <> 'jsonb'::regtype
    or not exists (
      select from pg_trigger
      where tgrelid = to_regclass('public.addon_mst_password_v118')
        and tgname = 'autotax_vault_write_guard_v2'
        and tgfoid = guard_oid and tgenabled in ('O', 'A')
    )
    or not exists (
      select from pg_attribute
      where attrelid = to_regclass('public.addon_profiles')
        and attname = 'mst_vault_epoch' and not attisdropped
    ) then
    raise exception 'Vault V2 preimage does not match A4 staging evidence';
  end if;
end
$preimage$;

create table autotax_private.mst_vault_writer_fence_v1 (
  user_id uuid primary key references auth.users(id) on delete cascade,
  sealed boolean not null default false,
  replace_xid xid8
);
alter table autotax_private.mst_vault_writer_fence_v1 enable row level security;
revoke all on autotax_private.mst_vault_writer_fence_v1 from public, anon, authenticated, service_role;

create function autotax_private.lock_mst_vault_writer_v1(p_user uuid)
returns autotax_private.mst_vault_writer_fence_v1
language plpgsql security definer set search_path = ''
as $function$
declare
  fence autotax_private.mst_vault_writer_fence_v1;
begin
  -- Share the lock already used by the A4 V2 RPC. A legacy UPDATE may have
  -- taken a row lock before its trigger, so contention must fail immediately.
  if not pg_catalog.pg_try_advisory_xact_lock(pg_catalog.hashtextextended('mst-vault:' || p_user::text, 0)) then
    raise sqlstate 'PT409' using message = 'MST_VAULT_WRITE_CONFLICT';
  end if;
  -- Upsert also detects stale REPEATABLE READ snapshots after a competing commit.
  insert into autotax_private.mst_vault_writer_fence_v1 as current_fence (user_id)
  values (p_user)
  on conflict (user_id) do update set sealed = current_fence.sealed
  returning * into strict fence;
  return fence;
end
$function$;

create function autotax_private.guard_mst_vault_legacy_write_v1()
returns trigger
language plpgsql security definer set search_path = ''
as $function$
declare
  owner_id uuid := case when TG_OP = 'DELETE' then old.user_id else new.user_id end;
  fence autotax_private.mst_vault_writer_fence_v1;
begin
  if TG_OP = 'UPDATE' and old.user_id is distinct from new.user_id then
    raise sqlstate 'PT409' using message = 'MST_VAULT_OWNER_IMMUTABLE';
  end if;
  -- Keep the existing auth.users FK cascade working on account deletion.
  if TG_OP = 'DELETE' and not exists (select from auth.users where id = owner_id) then
    return old;
  end if;
  fence := autotax_private.lock_mst_vault_writer_v1(owner_id);
  if fence.replace_xid is distinct from pg_catalog.pg_current_xact_id() and
     (fence.sealed or exists (
       select from public.addon_profiles where user_id = owner_id and mst_vault_epoch > 1
     )) then
    raise sqlstate 'PT409' using message = 'MST_VAULT_CLIENT_UPDATE_REQUIRED';
  end if;
  if TG_OP = 'DELETE' then
    return old;
  end if;
  return new;
end
$function$;

revoke all on function autotax_private.lock_mst_vault_writer_v1(uuid) from public, anon, authenticated, service_role;
revoke all on function autotax_private.guard_mst_vault_legacy_write_v1() from public, anon, authenticated, service_role;

create trigger autotax_mst_vault_writer_fence_v1
before insert or update or delete on public.addon_mst_password_v118
for each row execute function autotax_private.guard_mst_vault_legacy_write_v1();

-- Like the V2 snapshot, support both schemas. Deployments that add the legacy
-- relation later must attach its fence in the same migration that creates it.
do $legacy_identity$
begin
  if to_regclass('public.autotax_tendoo_identity_v1') is not null then
    create trigger autotax_mst_vault_writer_fence_v1
    before insert or update or delete on public.autotax_tendoo_identity_v1
    for each row execute function autotax_private.guard_mst_vault_legacy_write_v1();
  end if;
end
$legacy_identity$;

alter function public.autotax_vault_replace_v2(jsonb,jsonb,boolean) set schema autotax_private;
revoke all on function autotax_private.autotax_vault_replace_v2(jsonb,jsonb,boolean)
from public, anon, authenticated, service_role;

create function public.autotax_vault_replace_v2(p_expected jsonb, p_rows jsonb, p_rotate boolean default false)
returns jsonb
language plpgsql security definer set search_path = ''
as $function$
declare
  owner_id uuid := auth.uid();
  baseline jsonb;
  result jsonb;
begin
  if owner_id is null then
    raise insufficient_privilege using message = 'MST_VAULT_AUTH_REQUIRED';
  end if;
  perform autotax_private.lock_mst_vault_writer_v1(owner_id);
  baseline := public.autotax_vault_snapshot_v2();
  if p_expected is null or baseline is null or baseline is distinct from p_expected then
    raise sqlstate 'PT409' using message = 'MST_VAULT_SNAPSHOT_CHANGED';
  end if;
  update autotax_private.mst_vault_writer_fence_v1
  set replace_xid = pg_catalog.pg_current_xact_id()
  where user_id = owner_id;
  result := autotax_private.autotax_vault_replace_v2(p_expected, p_rows, p_rotate);
  if (result->>'epoch')::integer is distinct from
     ((baseline->>'epoch')::integer + case when (baseline->>'epoch')::integer = 1 or p_rotate then 1 else 0 end) then
    raise exception 'MST_VAULT_EPOCH_MISMATCH';
  end if;
  update autotax_private.mst_vault_writer_fence_v1
  set sealed = true, replace_xid = null
  where user_id = owner_id;
  return result;
end
$function$;

create function public.autotax_vault_write_fence_v1()
returns integer
language plpgsql stable security invoker set search_path = ''
as $function$
begin
  if auth.uid() is null then
    raise insufficient_privilege using message = 'MST_VAULT_AUTH_REQUIRED';
  end if;
  return 1;
end
$function$;

revoke all on function public.autotax_vault_replace_v2(jsonb,jsonb,boolean) from public, anon;
grant execute on function public.autotax_vault_replace_v2(jsonb,jsonb,boolean) to authenticated, service_role;
revoke all on function public.autotax_vault_write_fence_v1() from public, anon;
grant execute on function public.autotax_vault_write_fence_v1() to authenticated, service_role;
notify pgrst, 'reload schema';
commit;
