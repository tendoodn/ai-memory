begin;

do $preimage$
begin
  if to_regprocedure('public.autotax_vault_write_fence_v1()') is null
     or to_regprocedure('public.autotax_vault_snapshot_v2()') is null then
    raise exception 'AutoTax vault broker requires the approved Vault V2 writer fence';
  end if;
end
$preimage$;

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
notify pgrst, 'reload schema';
commit;
