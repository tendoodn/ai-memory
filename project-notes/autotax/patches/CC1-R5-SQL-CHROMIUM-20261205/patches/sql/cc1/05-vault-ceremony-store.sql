-- CC1 candidate (TEST-NO-GO, review-only): atomic Vault device-proof ceremony store for CW1's
-- createTrustedGrantIssuer (cloudflare/vault-key-service/issuer/trusted-grant-issuer.mjs, Web cd2870ca).
--
-- Contract (README "ceremony store"): ops pendingBinding, trustedCredentials, credential, issue, read,
-- consumeAuthorized, discard (r3); RPC body {args:[...]}. Every ticket is bound to the pending broker challenge and to
-- owner/session/epoch/purpose/public-key hash and to the credential revisions it was issued for.
-- consumeAuthorized deletes the ticket, rechecks live Auth + epoch + broker challenge and CAS-updates the
-- authenticator counter in ONE transaction under the same per-owner advisory lock used by the V2 writer and
-- the broker ('mst-vault:'||owner).
-- r3 (CC1 r5 bundle), replaces r2 owner-only 'burn':
--  * op discard [{ticket, binding}] (CW1 store.discard contract, Web 4c1d279a / 74f3545f): removes exactly one
--    ticket whose stored six-field binding (challenge/owner/session/epoch/purpose/publicKeyHash) equals the
--    supplied binding. Atomic under the per-owner lock, idempotent (one true, every later/concurrent call false),
--    never touches credentials or the authenticator counter. Returns true only for a ticket that was still live.
--    It only removes capability, so it needs no live Auth; the issuer authorises the caller before calling it.
--  * The clock used for every under-lock decision is refreshed AFTER the owner advisory lock is acquired
--    (CW1 stale-expiry FAIL 2/2 on r2: a queued call decided against a pre-wait timestamp).
--  * Operational stop / re-forward are separate data-preserving scripts; the destructive rollback refuses
--    once any credential exists (rollback-before-use only).
--
-- No enrollment API is created: credential provisioning ("independently-approved") stays a separately
-- reviewed path (A8/CW1). No PIN design (A4). Apply only after 02/03 (+ cc1/04) on a target that has the
-- broker; never on live targets without A8 authorization.
begin;
set local lock_timeout = '5s';

do $pre$
begin
  if to_regprocedure('public.autotax_vault_broker_v1(text,uuid,uuid,integer,jsonb)') is null
     or to_regclass('autotax_private.mst_vault_challenges_v1') is null
     or to_regclass('auth.sessions') is null
     or not exists (select from pg_roles where rolname = 'autotax_vault_broker')
     or not exists (select from pg_roles where rolname = 'authenticator') then
    raise exception 'CC1_CEREMONY_PREIMAGE: Vault broker v1 must be installed first';
  end if;
  if exists (select from pg_roles where rolname = 'autotax_vault_ceremony')
     or to_regclass('autotax_private.mst_vault_device_credentials_v1') is not null
     or to_regclass('autotax_private.mst_vault_ceremony_tickets_v1') is not null
     or to_regprocedure('public.autotax_vault_ceremony_v1(text,jsonb)') is not null then
    raise exception 'CC1_CEREMONY_PREIMAGE: ceremony store already present';
  end if;
  if (select string_agg(attname || ':' || format_type(atttypid, atttypmod), ',' order by attnum)
      from pg_attribute where attrelid = 'autotax_private.mst_vault_challenges_v1'::regclass
        and attnum > 0 and not attisdropped)
     <> 'challenge_id:uuid,user_id:uuid,session_id:uuid,epoch:integer,purpose:text,public_key:text,nonce_hash:text,expires_at:timestamp with time zone' then
    raise exception 'CC1_CEREMONY_PREIMAGE: unexpected broker challenge table shape';
  end if;
end
$pre$;

create role autotax_vault_ceremony nologin noinherit nobypassrls;
grant autotax_vault_ceremony to authenticator with inherit false, set true;
grant usage on schema public to autotax_vault_ceremony;

create table autotax_private.mst_vault_device_credentials_v1 (
  user_id uuid not null references auth.users(id) on delete cascade,
  credential_id text not null check (credential_id ~ '^[A-Za-z0-9_-]+$' and length(credential_id) <= 1024),
  cose_public_key bytea not null check (octet_length(cose_public_key) between 16 and 1536),
  user_handle text not null check (user_handle ~ '^[A-Za-z0-9_-]{1,86}$'),
  transports text[] not null default '{}' check (cardinality(transports) <= 8),
  enrollment_trust text not null check (enrollment_trust in ('independently-approved', 'unapproved')),
  device_type text not null check (device_type in ('singleDevice', 'multiDevice')),
  backed_up boolean not null,
  active boolean not null default true,
  revision integer not null default 1 check (revision >= 1),
  counter bigint not null default 0 check (counter between 0 and 4294967295),
  created_at timestamptz not null default clock_timestamp(),
  updated_at timestamptz not null default clock_timestamp(),
  primary key (user_id, credential_id),
  unique (credential_id)
);

create table autotax_private.mst_vault_ceremony_tickets_v1 (
  ticket_id uuid primary key,
  user_id uuid not null references auth.users(id) on delete cascade,
  session_id uuid not null,
  epoch integer not null check (epoch between 1 and 2147483647),
  purpose text not null check (purpose in ('enroll', 'recover')),
  -- A consumed, expired-and-purged or deleted broker challenge removes the ticket with it.
  challenge_id uuid not null references autotax_private.mst_vault_challenges_v1(challenge_id) on delete cascade,
  public_key_hash text not null check (public_key_hash ~ '^[0-9a-f]{64}$'),
  webauthn_challenge text not null check (webauthn_challenge ~ '^[A-Za-z0-9_-]{43}$'),
  credentials jsonb not null check (jsonb_typeof(credentials) = 'array'
    and jsonb_array_length(credentials) between 1 and 16),
  expires_at timestamptz not null,
  created_at timestamptz not null default clock_timestamp()
);
create index mst_vault_ceremony_tickets_v1_owner on autotax_private.mst_vault_ceremony_tickets_v1 (user_id, expires_at);
create index mst_vault_ceremony_tickets_v1_challenge on autotax_private.mst_vault_ceremony_tickets_v1 (challenge_id);

alter table autotax_private.mst_vault_device_credentials_v1 enable row level security;
alter table autotax_private.mst_vault_ceremony_tickets_v1 enable row level security;
revoke all on autotax_private.mst_vault_device_credentials_v1, autotax_private.mst_vault_ceremony_tickets_v1
  from public, anon, authenticated, service_role, autotax_vault_broker, autotax_vault_ceremony;

create function public.autotax_vault_ceremony_v1(p_op text, p_args jsonb)
returns jsonb
language plpgsql
security definer
set search_path = ''
as $function$
declare
  uuid_re constant text := '^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$';
  cred_re constant text := '^[A-Za-z0-9_-]+$';  -- plus length <= 1024 (PG regex bound max is 255)
  a jsonb;
  b jsonb;
  v_owner uuid; v_session uuid; v_challenge uuid; v_epoch integer; v_purpose text; v_hash text;
  v_now timestamptz := pg_catalog.clock_timestamp();
  v_ch autotax_private.mst_vault_challenges_v1;
  v_t autotax_private.mst_vault_ceremony_tickets_v1;
  v_c autotax_private.mst_vault_device_credentials_v1;
  v_exp timestamptz; v_ms bigint; v_n bigint; v_rev bigint; v_prev bigint; v_new bigint; v_id text;
  v_result jsonb;
begin
  if p_op is null or jsonb_typeof(p_args) is distinct from 'array' then
    raise invalid_parameter_value using message = 'MST_DEVICE_INVALID_OPERATION';
  end if;
  a := p_args -> 0;

  -- ---------- read-only lookups ----------
  if p_op = 'trustedCredentials' then
    if jsonb_array_length(p_args) <> 1 or jsonb_typeof(a) <> 'string' or (a #>> '{}') !~* uuid_re then
      return '[]'::jsonb;
    end if;
    select coalesce(jsonb_agg(jsonb_build_object('id', c.credential_id, 'owner', c.user_id, 'active', c.active,
             'enrollmentTrust', c.enrollment_trust, 'deviceType', c.device_type, 'backedUp', c.backed_up,
             'revision', c.revision, 'counter', c.counter) order by c.created_at, c.credential_id), '[]'::jsonb)
      into v_result
      from (select * from autotax_private.mst_vault_device_credentials_v1
            where user_id = (a #>> '{}')::uuid and active order by created_at, credential_id limit 17) c;
    return v_result;
  end if;

  if p_op = 'credential' then
    if jsonb_array_length(p_args) <> 2 or jsonb_typeof(a) <> 'string' or (a #>> '{}') !~* uuid_re
       or jsonb_typeof(p_args -> 1) <> 'string' or (p_args ->> 1) !~ cred_re or length(p_args ->> 1) > 1024 then
      return 'null'::jsonb;
    end if;
    select * into v_c from autotax_private.mst_vault_device_credentials_v1
      where user_id = (a #>> '{}')::uuid and credential_id = p_args ->> 1;
    if not found then return 'null'::jsonb; end if;
    return jsonb_build_object('id', v_c.credential_id, 'owner', v_c.user_id, 'active', v_c.active,
      'enrollmentTrust', v_c.enrollment_trust, 'deviceType', v_c.device_type, 'backedUp', v_c.backed_up,
      'revision', v_c.revision, 'counter', v_c.counter, 'userHandle', v_c.user_handle,
      'transports', to_jsonb(v_c.transports),
      'cosePublicKey', rtrim(translate(encode(v_c.cose_public_key, 'base64'), E'+/\n', '-_'), '='));
  end if;

  if p_op = 'read' then
    if jsonb_array_length(p_args) <> 1 or jsonb_typeof(a) <> 'string' or (a #>> '{}') !~* uuid_re then
      return 'null'::jsonb;
    end if;
    select * into v_t from autotax_private.mst_vault_ceremony_tickets_v1
      where ticket_id = (a #>> '{}')::uuid and expires_at > v_now;
    if not found then return 'null'::jsonb; end if;
    return jsonb_build_object(
      'binding', jsonb_build_object('challenge', v_t.challenge_id, 'owner', v_t.user_id, 'session', v_t.session_id,
                                    'epoch', v_t.epoch, 'purpose', v_t.purpose, 'publicKeyHash', v_t.public_key_hash),
      'challenge', v_t.webauthn_challenge,
      'expiresAt', floor(extract(epoch from v_t.expires_at) * 1000)::bigint,
      'credentials', v_t.credentials);
  end if;

  -- ---------- binding-scoped ops: parse and validate the six-field tuple ----------
  if p_op not in ('pendingBinding', 'issue', 'consumeAuthorized', 'discard') or jsonb_array_length(p_args) <> 1
     or jsonb_typeof(a) <> 'object' then
    raise invalid_parameter_value using message = 'MST_DEVICE_INVALID_OPERATION';
  end if;
  b := case when p_op = 'pendingBinding' then a else a -> 'binding' end;
  if jsonb_typeof(b) is distinct from 'object'
     or jsonb_typeof(b -> 'challenge') is distinct from 'string' or (b ->> 'challenge') !~* uuid_re
     or jsonb_typeof(b -> 'owner') is distinct from 'string' or (b ->> 'owner') !~* uuid_re
     or jsonb_typeof(b -> 'session') is distinct from 'string' or (b ->> 'session') !~* uuid_re
     or jsonb_typeof(b -> 'epoch') is distinct from 'number' or (b ->> 'epoch') !~ '^[1-9][0-9]{0,9}$'
     or (b ->> 'epoch')::bigint > 2147483647
     or (b ->> 'purpose') is null or (b ->> 'purpose') not in ('enroll', 'recover')
     or jsonb_typeof(b -> 'publicKeyHash') is distinct from 'string' or (b ->> 'publicKeyHash') !~ '^[0-9a-f]{64}$' then
    return case when p_op = 'pendingBinding' then 'null'::jsonb else 'false'::jsonb end;
  end if;
  v_challenge := (b ->> 'challenge')::uuid; v_owner := (b ->> 'owner')::uuid; v_session := (b ->> 'session')::uuid;
  v_epoch := (b ->> 'epoch')::integer; v_purpose := b ->> 'purpose'; v_hash := b ->> 'publicKeyHash';

  -- Serialise with the V2 writer (epoch changes), the broker (challenge consume/issue) and other ceremonies.
  perform pg_catalog.pg_advisory_xact_lock(pg_catalog.hashtextextended('mst-vault:' || v_owner::text, 0));
  -- r3: every expiry decision below uses the time after the (possibly queued) lock wait.
  v_now := pg_catalog.clock_timestamp();

  -- discard: binding-scoped, one-shot removal of a single ticket; no Auth/credential/counter access.
  if p_op = 'discard' then
    if jsonb_typeof(a -> 'ticket') is distinct from 'string' or (a ->> 'ticket') !~* uuid_re then
      return 'false'::jsonb;
    end if;
    delete from autotax_private.mst_vault_ceremony_tickets_v1 t
      where t.ticket_id = (a ->> 'ticket')::uuid and t.user_id = v_owner and t.session_id = v_session
        and t.epoch = v_epoch and t.purpose = v_purpose and t.challenge_id = v_challenge
        and t.public_key_hash = v_hash
      returning * into v_t;
    return to_jsonb(found and v_t.expires_at > v_now);
  end if;

  -- Live Auth: the exact session must still exist, belong to the owner, be AAL2 and unexpired.
  if not exists (select from auth.sessions s where s.id = v_session and s.user_id = v_owner
                 and s.aal::text = 'aal2' and (s.not_after is null or s.not_after > v_now))
     -- Live Vault epoch.
     or not exists (select from public.addon_profiles p where p.user_id = v_owner and p.mst_vault_epoch = v_epoch) then
    v_ch := null;
  else
    select * into v_ch from autotax_private.mst_vault_challenges_v1 c
      where c.challenge_id = v_challenge and c.user_id = v_owner and c.session_id = v_session
        and c.epoch = v_epoch and c.purpose = v_purpose and c.expires_at > v_now;
    if found then
      begin
        if encode(sha256(decode(v_ch.public_key, 'base64')), 'hex') <> v_hash then v_ch := null; end if;
      exception when others then v_ch := null;
      end;
    end if;
  end if;

  if p_op = 'pendingBinding' then
    if v_ch.challenge_id is null then return 'null'::jsonb; end if;
    return jsonb_build_object('challenge', v_challenge, 'owner', v_owner, 'session', v_session, 'epoch', v_epoch,
      'purpose', v_purpose, 'publicKeyHash', v_hash,
      'expiresAt', floor(extract(epoch from v_ch.expires_at) * 1000)::bigint);
  end if;

  if p_op = 'issue' then
    if v_ch.challenge_id is null
       or jsonb_typeof(a -> 'ticket') is distinct from 'string' or (a ->> 'ticket') !~* uuid_re
       or jsonb_typeof(a -> 'challenge') is distinct from 'string' or (a ->> 'challenge') !~ '^[A-Za-z0-9_-]{43}$'
       or jsonb_typeof(a -> 'expiresAt') is distinct from 'number' or (a ->> 'expiresAt') !~ '^[1-9][0-9]{0,15}$'
       or jsonb_typeof(a -> 'credentials') is distinct from 'array'
       or jsonb_array_length(a -> 'credentials') not between 1 and 16 then
      return 'false'::jsonb;
    end if;
    v_ms := (a ->> 'expiresAt')::bigint;
    v_exp := to_timestamp(v_ms / 1000.0);
    -- Ticket lifetime: in the future, <= 45 s (+1 s clock slack), never beyond the broker challenge.
    if v_exp <= v_now or v_exp > v_now + interval '46 seconds' or v_exp > v_ch.expires_at then
      return 'false'::jsonb;
    end if;
    -- Every listed credential: unique, owner's, active, independently approved single-device, revision exact.
    select count(*), count(distinct x ->> 'id') into v_n, v_rev from jsonb_array_elements(a -> 'credentials') x;
    if v_n <> v_rev then return 'false'::jsonb; end if;
    if exists (
      select from jsonb_array_elements(a -> 'credentials') x
      where jsonb_typeof(x) <> 'object' or jsonb_typeof(x -> 'id') is distinct from 'string'
         or (x ->> 'id') !~ cred_re or length(x ->> 'id') > 1024 or jsonb_typeof(x -> 'revision') is distinct from 'number'
         or (x ->> 'revision') !~ '^[1-9][0-9]{0,9}$' or (x ->> 'revision')::bigint > 2147483647
         or not exists (select from autotax_private.mst_vault_device_credentials_v1 c
                        where c.user_id = v_owner and c.credential_id = x ->> 'id' and c.active
                          and c.enrollment_trust = 'independently-approved' and c.device_type = 'singleDevice'
                          and not c.backed_up and c.revision = (x ->> 'revision')::integer)) then
      return 'false'::jsonb;
    end if;
    delete from autotax_private.mst_vault_ceremony_tickets_v1 where user_id = v_owner and expires_at <= v_now;
    -- A retried begin for the same broker challenge supersedes the earlier ticket (one live ceremony/challenge).
    delete from autotax_private.mst_vault_ceremony_tickets_v1 where challenge_id = v_challenge;
    if (select count(*) from autotax_private.mst_vault_ceremony_tickets_v1 where user_id = v_owner) >= 4 then
      return 'false'::jsonb;
    end if;
    insert into autotax_private.mst_vault_ceremony_tickets_v1
      (ticket_id, user_id, session_id, epoch, purpose, challenge_id, public_key_hash, webauthn_challenge,
       credentials, expires_at)
    values ((a ->> 'ticket')::uuid, v_owner, v_session, v_epoch, v_purpose, v_challenge, v_hash, a ->> 'challenge',
            (select jsonb_agg(jsonb_build_object('id', x ->> 'id', 'revision', (x ->> 'revision')::integer))
             from jsonb_array_elements(a -> 'credentials') x), v_exp)
    on conflict (ticket_id) do nothing;
    return to_jsonb(found);
  end if;

  -- consumeAuthorized: one-shot. The ticket is deleted first and stays deleted on every refusal below.
  delete from autotax_private.mst_vault_ceremony_tickets_v1
    where ticket_id = case when (a ->> 'ticket') ~* uuid_re then (a ->> 'ticket')::uuid end
    returning * into v_t;
  if not found then return 'false'::jsonb; end if;
  if v_t.expires_at <= v_now or v_ch.challenge_id is null
     or v_t.user_id <> v_owner or v_t.session_id <> v_session or v_t.epoch <> v_epoch or v_t.purpose <> v_purpose
     or v_t.challenge_id <> v_challenge or v_t.public_key_hash <> v_hash
     or jsonb_typeof(a -> 'credentialId') is distinct from 'string' or (a ->> 'credentialId') !~ cred_re or length(a ->> 'credentialId') > 1024
     or jsonb_typeof(a -> 'revision') is distinct from 'number' or (a ->> 'revision') !~ '^[1-9][0-9]{0,9}$'
     or jsonb_typeof(a -> 'previousCounter') is distinct from 'number' or (a ->> 'previousCounter') !~ '^(0|[1-9][0-9]{0,9})$'
     or jsonb_typeof(a -> 'newCounter') is distinct from 'number' or (a ->> 'newCounter') !~ '^(0|[1-9][0-9]{0,9})$' then
    return 'false'::jsonb;
  end if;
  v_id := a ->> 'credentialId'; v_rev := (a ->> 'revision')::bigint;
  v_prev := (a ->> 'previousCounter')::bigint; v_new := (a ->> 'newCounter')::bigint;
  if v_new > 4294967295 or v_rev > 2147483647
     or not (v_new > v_prev or (v_new = 0 and v_prev = 0))
     or not exists (select from jsonb_array_elements(v_t.credentials) x
                    where x ->> 'id' = v_id and (x ->> 'revision')::bigint = v_rev) then
    return 'false'::jsonb;
  end if;
  update autotax_private.mst_vault_device_credentials_v1 c
     set counter = v_new, updated_at = v_now
   where c.user_id = v_owner and c.credential_id = v_id and c.active
     and c.enrollment_trust = 'independently-approved' and c.device_type = 'singleDevice' and not c.backed_up
     and c.revision = v_rev and c.counter = v_prev;
  return to_jsonb(found);
end
$function$;

revoke all on function public.autotax_vault_ceremony_v1(text, jsonb)
  from public, anon, authenticated, service_role, autotax_vault_broker;
grant execute on function public.autotax_vault_ceremony_v1(text, jsonb) to autotax_vault_ceremony;

do $post$
declare f constant text := 'public.autotax_vault_ceremony_v1(text,jsonb)';
begin
  if has_function_privilege('anon', f, 'execute') or has_function_privilege('authenticated', f, 'execute')
     or has_function_privilege('service_role', f, 'execute')
     or has_function_privilege('autotax_vault_broker', f, 'execute')
     or not has_function_privilege('autotax_vault_ceremony', f, 'execute')
     or has_function_privilege('autotax_vault_ceremony', 'public.autotax_vault_broker_v1(text,uuid,uuid,integer,jsonb)', 'execute')
     or exists (select from unnest(array['anon','authenticated','service_role','autotax_vault_broker','autotax_vault_ceremony']) r,
                unnest(array['autotax_private.mst_vault_device_credentials_v1','autotax_private.mst_vault_ceremony_tickets_v1']) t,
                unnest(array['SELECT','INSERT','UPDATE','DELETE','TRUNCATE']) p
                where has_table_privilege(r, t, p)) then
    raise exception 'CC1_CEREMONY_POSTIMAGE: privilege check failed';
  end if;
end
$post$;

notify pgrst, 'reload schema';
commit;
