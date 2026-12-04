begin;

do $preimage$
begin
  if to_regprocedure('public.autotax_vault_write_fence_v1()') is null
     or to_regprocedure('public.autotax_vault_snapshot_v2()') is null then
    raise exception 'AutoTax vault broker requires the approved Vault V2 writer fence';
  end if;
end
$preimage$;

do $a4_guard$
begin
if md5(pg_get_functiondef(to_regprocedure('public.autotax_admin_customer_activity_v209(uuid,integer,text)'))) is distinct from '23f6eb8c52fc41ddac6eb35c65b643f1' then raise exception 'A4 fingerprint mismatch: public.autotax_admin_customer_activity_v209(uuid,integer,text)'; end if;
end
$a4_guard$;

revoke execute on function public.autotax_admin_customer_activity_v209(uuid,integer,text) from public,anon;
do $a4_guard$
begin
if md5(pg_get_functiondef(to_regprocedure('public.autotax_admin_customer_consumption_v206(uuid,integer)'))) is distinct from '5249d34c31ab722c669e3c5950c69bdd' then raise exception 'A4 fingerprint mismatch: public.autotax_admin_customer_consumption_v206(uuid,integer)'; end if;
end
$a4_guard$;

revoke execute on function public.autotax_admin_customer_consumption_v206(uuid,integer) from public,anon;
do $a4_guard$
begin
if md5(pg_get_functiondef(to_regprocedure('public.autotax_admin_hard_delete_v211(uuid,uuid,text,text,boolean)'))) is distinct from 'b16b8756d459269e5832b79f8322891f' then raise exception 'A4 fingerprint mismatch: public.autotax_admin_hard_delete_v211(uuid,uuid,text,text,boolean)'; end if;
end
$a4_guard$;

revoke execute on function public.autotax_admin_hard_delete_v211(uuid,uuid,text,text,boolean) from public,anon,authenticated;
do $a4_guard$
begin
if md5(pg_get_functiondef(to_regprocedure('public.autotax_order_cancelled_at_v136()'))) is distinct from 'ff5b80d0f2e53dceb91eb8cb7be596b8' then raise exception 'A4 fingerprint mismatch: public.autotax_order_cancelled_at_v136()'; end if;
end
$a4_guard$;

revoke execute on function public.autotax_order_cancelled_at_v136() from public;
do $a4_guard$
begin
if md5(pg_get_functiondef(to_regprocedure('public.autotax_tracuu_no_mst_reset_v2()'))) is distinct from 'b8fd87d03b62c05ca451ca7f63c4d448' then raise exception 'A4 fingerprint mismatch: public.autotax_tracuu_no_mst_reset_v2()'; end if;
end
$a4_guard$;

revoke execute on function public.autotax_tracuu_no_mst_reset_v2() from public;
do $a4_guard$
begin
if md5(pg_get_functiondef(to_regprocedure('public.autotax_vault_write_guard_v2()'))) is distinct from 'e64d995037a7dbdc86cf2b76d926e0af' then raise exception 'A4 fingerprint mismatch: public.autotax_vault_write_guard_v2()'; end if;
end
$a4_guard$;

revoke execute on function public.autotax_vault_write_guard_v2() from public,anon;

create role autotax_vault_broker nologin noinherit nobypassrls;
grant autotax_vault_broker to authenticator with inherit false, set true;
grant usage on schema public to autotax_vault_broker;

create table autotax_private.mst_vault_envelopes_v1 (
  user_id uuid not null references auth.users(id) on delete cascade,
  epoch integer not null check (epoch >= 1),
  envelope text not null check (envelope ~ '^cfk1[.]v[1-9][0-9]{0,8}[.][A-Za-z0-9+/]{80}$'),
  created_at timestamptz not null default clock_timestamp(),
  primary key (user_id, epoch)
);

create table autotax_private.mst_vault_challenges_v1 (
  challenge_id uuid primary key,
  user_id uuid not null references auth.users(id) on delete cascade,
  session_id uuid not null,
  epoch integer not null check (epoch >= 1),
  purpose text not null check (purpose in ('enroll','recover')),
  public_key text not null check (length(public_key) between 300 and 800),
  nonce_hash text not null check (nonce_hash ~ '^[0-9a-f]{64}$'),
  expires_at timestamptz not null
);

create index mst_vault_challenges_v1_expiry on autotax_private.mst_vault_challenges_v1 (user_id, expires_at);
alter table autotax_private.mst_vault_envelopes_v1 enable row level security;
alter table autotax_private.mst_vault_challenges_v1 enable row level security;
revoke all on autotax_private.mst_vault_envelopes_v1, autotax_private.mst_vault_challenges_v1
from public, anon, authenticated, service_role, autotax_vault_broker;

create function public.autotax_vault_broker_v1(p_op text, p_owner uuid, p_session uuid, p_epoch integer, p_data jsonb)
returns jsonb
language plpgsql security definer set search_path = ''
as $function$
declare
  challenge autotax_private.mst_vault_challenges_v1;
  found_envelope text;
begin
  -- The vault broker authenticates the signed JWT; the DB checks its current session.
  if not exists (
    select from auth.sessions
    where id = p_session and user_id = p_owner and aal::text = 'aal2'
      and (not_after is null or not_after > pg_catalog.clock_timestamp())
  ) then
    raise insufficient_privilege using message = 'MST_DEVICE_SESSION_REQUIRED';
  end if;

  -- Coordinate with the authoritative V2 writer for this owner, including rotation.
  perform pg_catalog.pg_advisory_xact_lock(pg_catalog.hashtextextended('mst-vault:' || p_owner::text, 0));
  -- Recheck the live session after waiting for the owner lock.
  if not exists (
    select from auth.sessions
    where id = p_session and user_id = p_owner and aal::text = 'aal2'
      and (not_after is null or not_after > pg_catalog.clock_timestamp())
  ) then
    raise insufficient_privilege using message = 'MST_DEVICE_SESSION_REQUIRED';
  end if;
  if p_epoch is null or not exists (
    select from public.addon_profiles where user_id = p_owner and mst_vault_epoch = p_epoch
  ) then
    raise sqlstate 'PT409' using message = 'MST_DEVICE_EPOCH_CHANGED';
  end if;

  if p_op = 'check' then return '{}'::jsonb; end if;

  if p_op = 'issue' then
    if p_data->>'purpose' = 'recover' and not exists (
      select from autotax_private.mst_vault_envelopes_v1
      where user_id = p_owner and epoch = p_epoch
    ) then raise sqlstate 'PT404' using message = 'MST_RECOVERY_NOT_ENROLLED'; end if;

    delete from autotax_private.mst_vault_challenges_v1
    where user_id = p_owner and expires_at <= pg_catalog.clock_timestamp();
    if (select count(*) from autotax_private.mst_vault_challenges_v1 where user_id = p_owner) >= 8 then
      raise sqlstate 'PT429' using message = 'MST_DEVICE_CHALLENGE_LIMIT';
    end if;

    insert into autotax_private.mst_vault_challenges_v1
      (challenge_id,user_id,session_id,epoch,purpose,public_key,nonce_hash,expires_at)
    values ((p_data->>'id')::uuid,p_owner,p_session,p_epoch,p_data->>'purpose',p_data->>'public_key',
      p_data->>'nonce_hash',pg_catalog.clock_timestamp()+interval '90 seconds');
    return '{}'::jsonb;
  end if;

  if p_op = 'consume' then
    delete from autotax_private.mst_vault_challenges_v1
    where challenge_id = (p_data->>'id')::uuid and user_id = p_owner and session_id = p_session
      and epoch = p_epoch and expires_at > pg_catalog.clock_timestamp() and nonce_hash = p_data->>'nonce_hash'
    returning * into challenge;
    if not found then raise insufficient_privilege using message = 'MST_DEVICE_PROOF_REJECTED'; end if;
    if challenge.purpose = 'recover' then
      select envelope into strict found_envelope from autotax_private.mst_vault_envelopes_v1
      where user_id = p_owner and epoch = p_epoch;
    end if;
    return jsonb_build_object('purpose',challenge.purpose,'public_key',challenge.public_key,'envelope',found_envelope);
  end if;

  if p_op = 'save' then
    -- Only the authenticated broker calls this after consuming an enrollment
    -- proof and verifying that the candidate key opens the exact V2 snapshot.
    insert into autotax_private.mst_vault_envelopes_v1 (user_id,epoch,envelope)
    values (p_owner,p_epoch,p_data->>'envelope')
    on conflict (user_id,epoch) do nothing;
    return '{}'::jsonb;
  end if;

  if p_op = 'rewrap' then
    -- The broker verified the recovered key before rotating the KEK. A stale
    -- recovery must leave a newer wrapping version in place.
    if coalesce(p_data->>'expected','') !~ '^cfk1[.]v[1-9][0-9]{0,8}[.][A-Za-z0-9+/]{80}$'
       or coalesce(p_data->>'envelope','') !~ '^cfk1[.]v[1-9][0-9]{0,8}[.][A-Za-z0-9+/]{80}$' then
      raise invalid_parameter_value using message = 'MST_DEVICE_INVALID_OPERATION';
    end if;
    if substr(split_part(p_data->>'envelope','.',2),2)::integer <=
       substr(split_part(p_data->>'expected','.',2),2)::integer then
      raise invalid_parameter_value using message = 'MST_DEVICE_INVALID_OPERATION';
    end if;
    update autotax_private.mst_vault_envelopes_v1
    set envelope = p_data->>'envelope'
    where user_id = p_owner and epoch = p_epoch and envelope = p_data->>'expected';
    return '{}'::jsonb;
  end if;

  raise invalid_parameter_value using message = 'MST_DEVICE_INVALID_OPERATION';
end
$function$;

revoke all on function public.autotax_vault_broker_v1(text,uuid,uuid,integer,jsonb)
from public, anon, authenticated, service_role;
grant execute on function public.autotax_vault_broker_v1(text,uuid,uuid,integer,jsonb) to autotax_vault_broker;
do $broker_acl_gate$
declare role_oid oid := 'autotax_vault_broker'::regrole; broker_oid oid := 'public.autotax_vault_broker_v1(text,uuid,uuid,integer,jsonb)'::regprocedure;
begin
 if exists(select 1 from pg_roles where oid=role_oid and (rolcanlogin or rolinherit or rolbypassrls or rolsuper or rolcreaterole or rolcreatedb or rolreplication)) then raise exception 'broker role attributes unsafe'; end if;
 if exists(select 1 from pg_auth_members where member=role_oid) then raise exception 'broker unexpected membership'; end if;
 if not exists(select 1 from pg_auth_members where roleid=role_oid and member='authenticator'::regrole and set_option and not inherit_option and not admin_option) then raise exception 'authenticator membership wrong'; end if;
 if exists(select 1 from pg_auth_members where roleid=role_oid and member<>'authenticator'::regrole and (set_option or inherit_option)) then raise exception 'unexpected broker role member'; end if;
 if pg_has_role('anon',role_oid,'SET') or pg_has_role('authenticated',role_oid,'SET') or pg_has_role('service_role',role_oid,'SET') then raise exception 'untrusted role can SET broker'; end if;
 if not has_function_privilege(role_oid,broker_oid,'EXECUTE') or has_function_privilege('anon',broker_oid,'EXECUTE') or has_function_privilege('authenticated',broker_oid,'EXECUTE') or has_function_privilege('service_role',broker_oid,'EXECUTE') then raise exception 'broker RPC ACL incorrect'; end if;
 -- Include all user schemas accessible to this role, not just direct grants.
 if exists(select from pg_proc p join pg_namespace n on n.oid=p.pronamespace where n.nspname not like 'pg_%' and n.nspname<>'information_schema' and p.oid<>broker_oid and has_schema_privilege(role_oid,n.oid,'USAGE') and has_function_privilege(role_oid,p.oid,'EXECUTE')) then raise exception 'broker inherits another user routine'; end if;
 if exists(select from pg_class c join pg_namespace n on n.oid=c.relnamespace where n.nspname not like 'pg_%' and n.nspname<>'information_schema' and c.relkind in ('r','p','v','m','f') and (has_table_privilege(role_oid,c.oid,'SELECT,INSERT,UPDATE,DELETE,TRUNCATE,REFERENCES,TRIGGER') or has_any_column_privilege(role_oid,c.oid,'SELECT,INSERT,UPDATE,REFERENCES'))) then raise exception 'broker has direct table/column privileges'; end if;
 if exists(select from pg_class c join pg_namespace n on n.oid=c.relnamespace where n.nspname not like 'pg_%' and c.relkind='S' and has_sequence_privilege(role_oid,c.oid,'USAGE,SELECT,UPDATE')) then raise exception 'broker has sequence privilege'; end if;
 if exists(select from pg_namespace n where n.nspname not like 'pg_%' and n.nspname<>'information_schema' and has_schema_privilege(role_oid,n.oid,'CREATE')) then raise exception 'broker has schema CREATE'; end if;
 if exists(select from pg_class c where c.oid in ('autotax_private.mst_vault_envelopes_v1'::regclass,'autotax_private.mst_vault_challenges_v1'::regclass,'autotax_private.mst_vault_writer_fence_v1'::regclass) and not c.relrowsecurity) then raise exception 'broker private RLS disabled'; end if;
 if exists(select from pg_class c join pg_namespace n on n.oid=c.relnamespace where n.nspname='autotax_private' and c.relname in ('mst_vault_envelopes_v1','mst_vault_challenges_v1','mst_vault_writer_fence_v1') and (has_table_privilege('anon',c.oid,'SELECT,INSERT,UPDATE,DELETE,TRUNCATE,REFERENCES,TRIGGER') or has_table_privilege('authenticated',c.oid,'SELECT,INSERT,UPDATE,DELETE,TRUNCATE,REFERENCES,TRIGGER') or has_table_privilege('service_role',c.oid,'SELECT,INSERT,UPDATE,DELETE,TRUNCATE,REFERENCES,TRIGGER'))) then raise exception 'private table ACL incorrect'; end if;
end
$broker_acl_gate$;

notify pgrst, 'reload schema';
commit;
