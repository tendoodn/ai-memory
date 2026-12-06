-- CC1 PROPOSAL (TEST-NO-GO), TARGET = PRODUCTION ONLY: server-side legal consent + quote/confirm checkout backend.
-- Built by tools/build_legal_migration_r5.py from A6 prototype (reports/legal-consent-prototype):
--   core.sql sha256 4027f07a5d104b1a322dd08d40f7565c92f08e1e4da12a3e01bed26607f48f54
--   checkout.sql sha256 1070688a325151b17ed2f2aa00efe089e4abae9000122e32c71d7e55c0a96db7
-- A6 bodies verbatim, except: session_owner() also refuses an expired session (not_after); confirm_quote() adds the
-- CC1 r5 cross-client guard (one open legal checkout per owner and identical scope; replay of the pending receipt).
--
-- Backend-first and inert: no policy version is inserted or enabled, no auth.users trigger is created, no legacy
-- checkout RPC or grant is changed. Until a separately approved enable step publishes FINAL policy hashes:
--   * public.autotax_legal_policy_current_v1() returns null  -> new clients keep the legacy checkout path;
--   * quote/confirm raise legal_policy_not_current             -> nothing can be confirmed against a draft.
-- Old Web/Add-on clients (legacy RPC/Edge checkout) keep working unchanged before and after this migration.
-- Activation order: (1) this migration, (2) Owner-approved policy publish+enable, (3) Web/Add-on with
-- quote/confirm, (4) only after old clients retire: separately reviewed legacy enforcement.
-- Gate: legacy RPC fingerprints = A8 read-only live catalog of production (ai-memory 2ad13741). Mismatch = refuse.
begin;
set local lock_timeout = '5s';
set local statement_timeout = '90s';

create temp table cc1_legal_legacy_acl on commit drop as
  select p.oid::regprocedure::text sig, md5(pg_get_functiondef(p.oid)) fp, coalesce(p.proacl::text, 'default') acl
  from pg_proc p where p.oid in (select to_regprocedure(s) from (values
    ('public.autotax_create_package_order_v200(text,text,uuid,text)','3c66f78544396cf323cafeb93d0cd9ef'),
    ('public.autotax_create_cloud_order_v1(text,text)','7e0d1c52927341f05f82cd55df30e091'),
    ('public.autotax_tendoo_checkout_v127(text,text,uuid)','cd1849f2a98acde5fe8c8f5edbf4c517')) v(s, f));

do $cc1_legal_preimage$
declare r record; t text;
begin
  if to_regnamespace('autotax_legal_private') is not null or to_regnamespace('autotax_legal_api_private') is not null
     or to_regprocedure('public.autotax_legal_quote_v1(text,text,text,text,uuid,text,text)') is not null
     or to_regprocedure('public.autotax_legal_confirm_v1(uuid,text,boolean)') is not null
     or to_regprocedure('public.autotax_legal_policy_current_v1()') is not null
     or to_regprocedure('public.autotax_legal_checkout_pending_v1()') is not null then
    raise exception 'CC1 08 preimage: legal backend already present';
  end if;
  foreach t in array array['auth.users','auth.sessions','public.addon_orders','autotax_cloud_private.checkout_scope','public.autotax_tendoo_orders_v125','public.autotax_tendoo_entitlements_v125','public.autotax_tendoo_coupon_redemptions_v127','public.addon_package_catalog','public.autotax_tendoo_plans_v125','public.autotax_discount_coupons_v119','public.addon_usage_modes','public.addon_mst_assignments'] loop
    if to_regclass(t) is null then raise exception 'CC1 08 preimage: % missing', t; end if;
  end loop;
  if not exists (select from pg_attribute where attrelid = 'auth.sessions'::regclass and attname = 'not_after'
                 and not attisdropped) then
    raise exception 'CC1 08 preimage: auth.sessions.not_after missing';
  end if;
  if to_regprocedure('public.autotax_cloud_personal_allowed_v1(text)') is null then
    raise exception 'CC1 08 preimage: autotax_cloud_personal_allowed_v1 missing';
  end if;
  for r in select * from (values
    ('public.autotax_create_package_order_v200(text,text,uuid,text)','3c66f78544396cf323cafeb93d0cd9ef'),
    ('public.autotax_create_cloud_order_v1(text,text)','7e0d1c52927341f05f82cd55df30e091'),
    ('public.autotax_tendoo_checkout_v127(text,text,uuid)','cd1849f2a98acde5fe8c8f5edbf4c517')) v(s, f) loop
    if to_regprocedure(r.s) is null or md5(pg_get_functiondef(to_regprocedure(r.s))) is distinct from r.f then
      raise exception 'CC1 08 preimage: legacy checkout RPC % does not match the reviewed snapshot (production)', r.s;
    end if;
  end loop;
end
$cc1_legal_preimage$;

-- ===================== A6 core.sql (verbatim) =====================
create schema autotax_legal_private;
revoke all on schema autotax_legal_private from public, anon, authenticated, service_role;
create table autotax_legal_private.policy_versions (
 version text primary key check (length(version) between 1 and 64),
 terms_sha256 text not null check (terms_sha256 ~ '^[0-9a-f]{64}$'),
 privacy_sha256 text not null check (privacy_sha256 ~ '^[0-9a-f]{64}$'),
 payment_sha256 text not null check (payment_sha256 ~ '^[0-9a-f]{64}$'),
 enabled boolean not null default false,
 created_at timestamptz not null default clock_timestamp()
);
create unique index legal_one_active_policy on autotax_legal_private.policy_versions ((enabled)) where enabled;
create table autotax_legal_private.receipts (
 id uuid primary key default gen_random_uuid(),
 owner_id uuid not null references auth.users(id) on delete cascade,
 policy_version text not null references autotax_legal_private.policy_versions(version),
 terms_sha256 text not null check (terms_sha256 ~ '^[0-9a-f]{64}$'),
 privacy_sha256 text not null check (privacy_sha256 ~ '^[0-9a-f]{64}$'),
 payment_sha256 text not null check (payment_sha256 ~ '^[0-9a-f]{64}$'),
 accepted_at timestamptz not null default clock_timestamp(),
 purpose text not null check (purpose in ('signup','checkout')),
 transaction_kind text not null check (transaction_kind in ('signup','package','cloud','tendoo_order','tendoo_grant')),
 transaction_id uuid not null,
 amount_vnd bigint,
 offer jsonb,
 constraint legal_receipt_shape check (
  (purpose='signup' and transaction_kind='signup' and transaction_id=owner_id and amount_vnd is null and offer is null)
  or
  (purpose='checkout' and transaction_kind<>'signup' and amount_vnd is not null and amount_vnd>=0 and offer is not null and jsonb_typeof(offer)='object')
 ),
 unique(transaction_kind,transaction_id)
);
alter table autotax_legal_private.policy_versions enable row level security;
alter table autotax_legal_private.receipts enable row level security;
revoke all on all tables in schema autotax_legal_private from public, anon, authenticated, service_role;
-- No policy enabled by default: draft pages must never become effective silently.
-- Immutable version registry: insert a new version for revised content.
create function autotax_legal_private.protect_policy() returns trigger
language plpgsql set search_path='' as $$
begin
 if new.version is distinct from old.version or new.terms_sha256 is distinct from old.terms_sha256
 or new.privacy_sha256 is distinct from old.privacy_sha256
 or new.payment_sha256 is distinct from old.payment_sha256 then
  raise exception 'legal_version_immutable';
 end if;
 return new;
end;
$$;
create trigger legal_policy_immutable before update on autotax_legal_private.policy_versions
for each row execute function autotax_legal_private.protect_policy();

-- Optional AFTER INSERT auth.users trigger, activation deliberately excluded.
-- Records only the signup-time client assertion; never authorizes using metadata.
-- Legacy signup without assertion is not retroactively recorded or blocked.
create function autotax_legal_private.capture_signup() returns trigger
language plpgsql security definer set search_path='' as $$
declare v autotax_legal_private.policy_versions%rowtype;
begin
 if new.raw_user_meta_data->'terms_accepted' is distinct from 'true'::jsonb then return new; end if;
 select * into v from autotax_legal_private.policy_versions
 where enabled and version=new.raw_user_meta_data->>'terms_version'
   and terms_sha256=new.raw_user_meta_data->>'terms_sha256'
   and privacy_sha256=new.raw_user_meta_data->>'privacy_sha256'
   and payment_sha256=new.raw_user_meta_data->>'payment_sha256' for share;
 if not found then return new; end if;
 insert into autotax_legal_private.receipts(owner_id,policy_version,terms_sha256,privacy_sha256,payment_sha256,
  purpose,transaction_kind,transaction_id)
 values(new.id,v.version,v.terms_sha256,v.privacy_sha256,v.payment_sha256,'signup','signup',new.id)
 on conflict(transaction_kind,transaction_id) do nothing;
 return new;
end;
$$;

-- Trusted database integration helper; callable only by its owner/authorized
-- DB code, not directly by the browser. Verify actual persisted transaction.
-- Confirmed offer is an exact JSON object from authoritative quote path.
-- Store only commercial fields, not MST, invoice, bank account or credentials.
create function autotax_legal_private.record_checkout(
 p_version text,p_kind text,p_id uuid,p_confirmed jsonb,p_accepted boolean
) returns uuid language plpgsql set search_path='' as $$
declare v_uid uuid:=auth.uid(); v autotax_legal_private.policy_versions%rowtype;
 actual jsonb; existing autotax_legal_private.receipts%rowtype; receipt_id uuid;
begin
 if v_uid is null or p_id is null or p_accepted is distinct from true or p_kind is null
 or p_kind not in ('package','cloud','tendoo_order','tendoo_grant')
 or p_confirmed is null or jsonb_typeof(p_confirmed)<>'object'
 or pg_column_size(p_confirmed)>2048 then
  raise exception 'legal_invalid_confirmation';
 end if;
 -- Lock policy and actual transaction identity. Do not trust caller owner/time.
 select * into v from autotax_legal_private.policy_versions where version=p_version and enabled for share;
 if not found then raise exception 'legal_policy_not_current'; end if;
 if p_kind in ('package','cloud') then
  select jsonb_build_object('package_code',o.package_code,'amount_vnd',o.amount_vnd,
    'currency',o.currency,'quantity',o.package_quantity_snapshot,'validity_days',o.package_validity_days_snapshot,
    'purchase_mode',o.mst_purchase_mode,'coupon_code',o.coupon_code)
  into actual from public.addon_orders o
  where o.id=p_id and o.user_id=v_uid and o.status in ('pending','paid')
    and (exists(select 1 from autotax_cloud_private.checkout_scope s where s.order_id=o.id))=(p_kind='cloud')
  for share of o;
 elsif p_kind='tendoo_order' then
  select jsonb_build_object('package_code',o.package_code,'amount_vnd',o.amount_vnd,
   'currency',o.currency,'validity_days',365,'coupon_code',o.coupon_code)
  into actual from public.autotax_tendoo_orders_v125 o
  where o.id=p_id and o.user_id=v_uid and o.status in ('pending','paid') for share of o;
 else
  select jsonb_build_object('package_code',e.package_code,'amount_vnd',0,'currency','VND',
   'validity_days',365,'coupon_code',r.coupon_code)
  into actual from public.autotax_tendoo_entitlements_v125 e
  join public.autotax_tendoo_coupon_redemptions_v127 r on r.entitlement_id=e.id
   and r.user_id=e.user_id and r.mst=e.mst and r.package_code=e.package_code
  where e.id=p_id and e.user_id=v_uid and e.status='active'
   and e.issued_by='coupon' and r.original_amount_vnd=r.discount_amount_vnd
  for share of e,r;
 end if;
 if actual is null then raise exception 'legal_transaction_missing'; end if;
 if actual->>'currency' is distinct from 'VND' or actual is distinct from p_confirmed then
  raise exception 'legal_offer_changed';
 end if;
 insert into autotax_legal_private.receipts(owner_id,policy_version,terms_sha256,privacy_sha256,payment_sha256,
  purpose,transaction_kind,transaction_id,amount_vnd,offer)
 values(v_uid,v.version,v.terms_sha256,v.privacy_sha256,v.payment_sha256,'checkout',p_kind,p_id,
  (actual->>'amount_vnd')::bigint,actual)
 on conflict(transaction_kind,transaction_id) do nothing returning id into receipt_id;
 if receipt_id is not null then return receipt_id; end if;
 select * into existing from autotax_legal_private.receipts where transaction_kind=p_kind and transaction_id=p_id;
 if not found or existing.owner_id is distinct from v_uid or existing.policy_version is distinct from v.version
 or existing.terms_sha256 is distinct from v.terms_sha256
 or existing.privacy_sha256 is distinct from v.privacy_sha256
 or existing.payment_sha256 is distinct from v.payment_sha256
 or existing.offer is distinct from actual then raise exception 'legal_receipt_conflict'; end if;
 return existing.id;
end;
$$;
revoke all on all functions in schema autotax_legal_private from public, anon, authenticated, service_role;

-- ===================== A6 checkout.sql (CC1-modified functions marked above) =====================
create schema autotax_legal_api_private;
revoke all on schema autotax_legal_api_private from public, anon, authenticated, service_role;
create table autotax_legal_private.quotes (
 id uuid primary key default gen_random_uuid(),
 owner_id uuid not null references auth.users(id) on delete cascade,
 session_id uuid not null,
 policy_version text not null references autotax_legal_private.policy_versions(version),
 kind text not null check(kind in ('package','cloud','tendoo')),
 scope jsonb not null,
 offer jsonb not null,
 created_at timestamptz not null default clock_timestamp(),
 expires_at timestamptz not null,
 receipt_id uuid references autotax_legal_private.receipts(id) on delete cascade
);
create index legal_quotes_owner_expiry on autotax_legal_private.quotes(owner_id,expires_at);
alter table autotax_legal_private.quotes enable row level security;
revoke all on autotax_legal_private.quotes from public,anon,authenticated,service_role;

create function autotax_legal_api_private.session_owner() returns uuid
language plpgsql security definer set search_path='' as $$
declare u uuid:=auth.uid(); sid text:=auth.jwt()->>'session_id';
begin
 if u is null or sid is null or sid !~ '^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$'
 then raise exception 'legal_session_required'; end if;
 -- CC1: also refuse an expired Auth session (not_after), not only a deleted one.
 if not exists(select 1 from auth.sessions s where s.id=sid::uuid and s.user_id=u
   and (s.not_after is null or s.not_after>clock_timestamp()))
 then raise exception 'legal_session_required'; end if;
 return u;
end $$;

-- Non-binding preview. The actual existing checkout RPC remains the only
-- authority for order/grant creation and all eligibility/discount limits.
-- A mismatch causes rollback of that entire transaction, not a second price engine.
create function autotax_legal_api_private.issue_quote(
 p_kind text,p_package_code text,p_mst text,p_coupon text,p_replace uuid,p_mode text,p_version text
) returns jsonb language plpgsql security definer set search_path='' as $$
declare
 u uuid:=autotax_legal_api_private.session_owner();
 sid uuid:=(auth.jwt()->>'session_id')::uuid;
 v autotax_legal_private.policy_versions%rowtype;
 c public.autotax_discount_coupons_v119%rowtype;
 plan public.addon_package_catalog%rowtype;
 pending public.addon_orders%rowtype;
 tp public.autotax_tendoo_plans_v125%rowtype;
 amt bigint; original bigint; disc bigint:=0;
 v_coupon_code text:=nullif(upper(btrim(coalesce(p_coupon,''))),'');
 mode text:=coalesce(nullif(btrim(coalesce(p_mode,'')),''),'capacity');
 snapshot jsonb; request_scope jsonb; q autotax_legal_private.quotes%rowtype;
begin
 if p_kind is null or p_kind not in ('package','cloud','tendoo')
 or p_package_code is null or p_package_code !~ '^[A-Z0-9_]{2,24}$'
 or (v_coupon_code is not null and v_coupon_code !~ '^[A-Z0-9_-]{3,32}$')
 or mode not in ('capacity','duration')
 then raise exception 'legal_invalid_scope';end if;
 select * into v from autotax_legal_private.policy_versions where enabled and version=p_version for share;
 if not found then raise exception 'legal_policy_not_current';end if;
 -- All quote writes serialized per owner; at most 8 outstanding quotes.
 perform pg_advisory_xact_lock(hashtextextended('AT_LEGAL_QUOTE:'||u::text,0));
 delete from autotax_legal_private.quotes where owner_id=u and
 ((receipt_id is null and expires_at<clock_timestamp()) or (receipt_id is not null and expires_at<clock_timestamp()-interval '1 day'));
 if (select count(*) from autotax_legal_private.quotes where owner_id=u and receipt_id is null)>=8
 then raise exception 'legal_too_many_quotes';end if;
 if p_kind='package' then
  if p_mst is not null or p_package_code in ('DATA365','CLOUDXML30','CLOUDXML365','TENDOO365') then raise exception 'legal_invalid_scope';end if;
  select * into plan from public.addon_package_catalog where addon_package_catalog.code=p_package_code and active and archived_at is null;
  if not found or plan.price_vnd<=0 then raise exception 'package_unavailable';end if;
  if plan.family in ('mst','storage') and coalesce(plan.validity_days,0)<1 then raise exception 'mst_validity_not_configured';end if;
  if plan.family<>'mst' then mode:='capacity';end if;
  original:=plan.price_vnd;
 elsif p_kind='cloud' then
  if p_mst is null or p_mst !~ '^([0-9]{10}|[0-9]{12}|[0-9]{13})$'
  or p_package_code not in ('CLOUDXML30','CLOUDXML365') or v_coupon_code is not null or p_replace is not null or mode<>'capacity'
  then raise exception 'legal_invalid_scope';end if;
  if public.autotax_cloud_personal_allowed_v1(p_mst) is distinct from true then raise exception 'cloud_mst_not_authorized';end if;
  select * into plan from public.addon_package_catalog where addon_package_catalog.code=p_package_code and family='storage' and not active
   and archived_at is null and quantity=1 and price_vnd between 1000 and 100000000
   and validity_days=case p_package_code when 'CLOUDXML30' then 30 else 365 end;
  if not found then raise exception 'cloud_plan_unavailable';end if;
  select o.* into pending from public.addon_orders o join autotax_cloud_private.checkout_scope s on s.order_id=o.id
   where o.user_id=u and s.mst=p_mst and o.status='pending' and o.qr_expires_at>now()
   order by o.created_at desc limit 1;
  if found then
   if pending.package_code is distinct from plan.code then raise exception 'cloud_checkout_already_pending';end if;
   snapshot:=jsonb_build_object('package_code',pending.package_code,'amount_vnd',pending.amount_vnd,'currency',pending.currency,
    'quantity',pending.package_quantity_snapshot,'validity_days',pending.package_validity_days_snapshot,'purchase_mode',pending.mst_purchase_mode,'coupon_code',pending.coupon_code);
  end if;
  original:=plan.price_vnd;
 else
  if p_package_code<>'TENDOO365' or p_mst is null or p_mst !~ '^([0-9]{10}|[0-9]{12}|[0-9]{13})$' or mode<>'capacity'
  then raise exception 'legal_invalid_scope';end if;
  if not exists(select 1 from public.addon_usage_modes where user_id=u and addon_usage_modes.mode='mst')
  then raise exception 'mst_mode_required';end if;
  if not exists(select 1 from public.addon_mst_assignments where user_id=u and mst=p_mst)
  then raise exception 'mst_not_authorized';end if;
  select * into tp from public.autotax_tendoo_plans_v125 where autotax_tendoo_plans_v125.code='TENDOO365' and active and validity_days=365
   and feature='tendoo_import_stock' and price_vnd between 1000 and 100000000;
  if not found then raise exception 'tendoo_sale_not_ready';end if;
  original:=tp.price_vnd;
 end if;
 amt:=original;
 if v_coupon_code is not null then
  select * into c from public.autotax_discount_coupons_v119 where autotax_discount_coupons_v119.code=v_coupon_code;
  if not found or not c.active or c.valid_from>now() or (c.valid_until is not null and c.valid_until<=now())
  then raise exception 'coupon_invalid_or_expired';end if;
  disc:=case when c.discount_type='percent' then floor(original::numeric*c.discount_value/100)::bigint else c.discount_value end;
  amt:=greatest(0,original-disc);
  if disc<=0 or (amt>0 and amt<1000) then raise exception 'coupon_amount_not_eligible';end if;
 end if;
 if snapshot is null then
  if p_kind='tendoo' then
   snapshot:=jsonb_build_object('package_code',p_package_code,'amount_vnd',amt,'currency','VND','validity_days',365,'coupon_code',v_coupon_code);
  else
   snapshot:=jsonb_build_object('package_code',p_package_code,'amount_vnd',amt,'currency','VND',
    'quantity',plan.quantity,'validity_days',plan.validity_days,'purchase_mode',mode,'coupon_code',v_coupon_code);
  end if;
 end if;
 if snapshot->>'currency' is distinct from 'VND' or (snapshot->>'amount_vnd')::bigint not between 0 and 100000000
 then raise exception 'legal_invalid_offer';end if;
 request_scope:=jsonb_build_object('package_code',p_package_code,'mst',p_mst,'coupon_code',v_coupon_code,'replace_order_id',p_replace,'purchase_mode',mode);
 -- Invalidate only identical unused scope in this session; no effect on prior orders.
 delete from autotax_legal_private.quotes where owner_id=u and session_id=sid and kind=p_kind and scope=request_scope and receipt_id is null;
 insert into autotax_legal_private.quotes(owner_id,session_id,policy_version,kind,scope,offer,expires_at)
 values(u,sid,v.version,p_kind,request_scope,snapshot,clock_timestamp()+interval '2 minutes') returning * into q;
 return jsonb_build_object('quote_id',q.id,'kind',q.kind,'scope',q.scope,'offer',q.offer,'policy_version',v.version,
 'terms_sha256',v.terms_sha256,'privacy_sha256',v.privacy_sha256,'payment_sha256',v.payment_sha256,'expires_at',q.expires_at);
end $$;

create function autotax_legal_api_private.confirm_quote(p_quote_id uuid,p_version text,p_accepted boolean)
returns jsonb language plpgsql security definer set search_path='' as $$
declare u uuid:=autotax_legal_api_private.session_owner(); sid uuid:=(auth.jwt()->>'session_id')::uuid;
 q autotax_legal_private.quotes%rowtype; result jsonb; r autotax_legal_private.receipts%rowtype;
 k text; tx uuid; rid uuid; v_mst text; pkg text; coupon text; repl uuid; mode text;
begin
 if p_quote_id is null or p_accepted is distinct from true then raise exception 'legal_invalid_confirmation';end if;
 select * into q from autotax_legal_private.quotes where id=p_quote_id and owner_id=u and session_id=sid for update;
 if not found then raise exception 'legal_quote_missing';end if;
 if q.policy_version is distinct from p_version then raise exception 'legal_policy_not_current';end if;
 if q.receipt_id is not null then
  select * into r from autotax_legal_private.receipts where id=q.receipt_id and owner_id=u;
  if not found then raise exception 'legal_receipt_conflict';end if;
  return jsonb_build_object('replayed',true,'receipt_id',r.id,'transaction_id',r.transaction_id,'transaction_kind',r.transaction_kind);
 end if;
 if q.expires_at<=clock_timestamp() then raise exception 'legal_quote_expired';end if;
 -- Hold the same active version through the order transaction.
 perform 1 from autotax_legal_private.policy_versions where version=q.policy_version and enabled for share;
 if not found then raise exception 'legal_policy_not_current';end if;
 -- CC1 r5: one open legal checkout per owner and identical request scope (kind/package/MST/coupon/mode) across Web, Add-on and sessions.
 perform pg_advisory_xact_lock(hashtextextended('AT_LEGAL_CHECKOUT:'||u::text,0));
 select r2.* into r from autotax_legal_private.receipts r2
  join autotax_legal_private.quotes q2 on q2.receipt_id=r2.id
  where r2.owner_id=u and q2.kind=q.kind
   and (q2.scope - 'replace_order_id') = (q.scope - 'replace_order_id')
   and ((r2.transaction_kind in ('package','cloud') and exists(select 1 from public.addon_orders o
     where o.id=r2.transaction_id and o.user_id=u and o.status='pending' and o.qr_expires_at>now()))
   or (r2.transaction_kind='tendoo_order' and exists(select 1 from public.autotax_tendoo_orders_v125 o
     where o.id=r2.transaction_id and o.user_id=u and o.status='pending' and o.qr_expires_at>now())))
  order by r2.accepted_at desc limit 1;
 if found and (q.scope->>'replace_order_id') is distinct from r.transaction_id::text then
  -- Persist confirmation of this exact quote before returning a reused receipt.
  if r.policy_version is distinct from q.policy_version or q.scope->>'replace_order_id' is not null
   or not exists(select 1 from autotax_legal_private.quotes q2
     where q2.receipt_id=r.id and q2.owner_id=u and q2.kind=q.kind
       and (q2.scope - 'replace_order_id') = (q.scope - 'replace_order_id') and q2.offer=q.offer)
  then raise exception 'legal_pending_incompatible';end if;
  update autotax_legal_private.quotes set receipt_id=r.id where id=q.id;
  return jsonb_build_object('replayed',true,'pending_existing',true,'receipt_id',r.id,
   'transaction_id',r.transaction_id,'transaction_kind',r.transaction_kind);
 end if;
 pkg:=q.scope->>'package_code';v_mst:=q.scope->>'mst';coupon:=q.scope->>'coupon_code';
 repl:=(q.scope->>'replace_order_id')::uuid;mode:=q.scope->>'purchase_mode';
 if q.kind='package' then
  result:=public.autotax_create_package_order_v200(pkg,coupon,repl,mode);
  k:='package';tx:=(result->>'order_id')::uuid;
 elsif q.kind='cloud' then
  result:=public.autotax_create_cloud_order_v1(pkg,v_mst);
  k:='cloud';tx:=(result->>'order_id')::uuid;
  if not exists(select 1 from autotax_cloud_private.checkout_scope s where s.order_id=tx and s.mst=v_mst)
  then raise exception 'legal_scope_changed';end if;
 else
  -- Never delegate to the legacy v126 header dispatcher: only the stored quote may select a replacement.
  result:=public.autotax_tendoo_checkout_v127(v_mst,coupon,repl);
  if result->'auto_activated'='true'::jsonb then
   k:='tendoo_grant';tx:=(result->>'entitlement_id')::uuid;
   if not exists(select 1 from public.autotax_tendoo_entitlements_v125 e where e.id=tx and e.user_id=u and e.mst=v_mst)
   then raise exception 'legal_scope_changed';end if;
  else
   k:='tendoo_order';tx:=(result->>'order_id')::uuid;
   if not exists(select 1 from public.autotax_tendoo_orders_v125 o where o.id=tx and o.user_id=u and o.mst=v_mst)
   then raise exception 'legal_scope_changed';end if;
  end if;
 end if;
 if result->'success' is distinct from 'true'::jsonb or tx is null then raise exception 'legal_transaction_missing';end if;
 if autotax_legal_api_private.session_owner() is distinct from u then raise exception 'legal_session_required';end if;
 -- All side effects above remain uncommitted until receipt verification succeeds.
 rid:=autotax_legal_private.record_checkout(q.policy_version,k,tx,q.offer,true);
 update autotax_legal_private.quotes set receipt_id=rid where id=q.id;
 return jsonb_build_object('replayed',false,'receipt_id',rid,'transaction_kind',k,'transaction_id',tx,'server_time',clock_timestamp(),'result',result);
end $$;

-- Restricted private definer functions, public invoker entry points.
revoke all on all functions in schema autotax_legal_api_private from public,anon,authenticated,service_role;
grant usage on schema autotax_legal_api_private to authenticated;
grant execute on function autotax_legal_api_private.issue_quote(text,text,text,text,uuid,text,text),
 autotax_legal_api_private.confirm_quote(uuid,text,boolean) to authenticated;
create function public.autotax_legal_quote_v1(p_kind text,p_package_code text,p_mst text,p_coupon text,p_replace uuid,p_mode text,p_version text)
returns jsonb language sql security invoker set search_path='' as $$
 select autotax_legal_api_private.issue_quote(p_kind,p_package_code,p_mst,p_coupon,p_replace,p_mode,p_version)
$$;
create function public.autotax_legal_confirm_v1(p_quote_id uuid,p_version text,p_accepted boolean)
returns jsonb language sql security invoker set search_path='' as $$
 select autotax_legal_api_private.confirm_quote(p_quote_id,p_version,p_accepted)
$$;
revoke all on function public.autotax_legal_quote_v1(text,text,text,text,uuid,text,text),
 public.autotax_legal_confirm_v1(uuid,text,boolean) from public,anon,authenticated,service_role;
grant execute on function public.autotax_legal_quote_v1(text,text,text,text,uuid,text,text),
 public.autotax_legal_confirm_v1(uuid,text,boolean) to authenticated;

-- ===================== CC1 additions =====================
-- Policy status for clients: null = no enabled policy (keep legacy checkout); never exposes drafts.
create function public.autotax_legal_policy_current_v1()
returns jsonb language sql stable security definer set search_path='' as $$
 select jsonb_build_object('version',v.version,'terms_sha256',v.terms_sha256,'privacy_sha256',v.privacy_sha256,'payment_sha256',v.payment_sha256)
 from autotax_legal_private.policy_versions v where v.enabled
$$;
revoke all on function public.autotax_legal_policy_current_v1() from public, anon, authenticated, service_role;
grant execute on function public.autotax_legal_policy_current_v1() to anon, authenticated;

-- r5: authoritative pending-checkout lookup for cross-client recovery (owner-wide, any live session of the owner).
-- Commercial fields only; never bank account or payment reference.
create function autotax_legal_api_private.pending_checkouts() returns jsonb
language plpgsql stable security definer set search_path='' as $$
declare u uuid:=autotax_legal_api_private.session_owner();
begin
 return coalesce((select jsonb_agg(jsonb_build_object('receipt_id',r2.id,'transaction_kind',r2.transaction_kind,
   'transaction_id',r2.transaction_id,'kind',q2.kind,'package_code',q2.scope->>'package_code','mst',q2.scope->>'mst',
   'amount_vnd',r2.amount_vnd,'policy_version',r2.policy_version,'accepted_at',r2.accepted_at) order by r2.accepted_at desc)
  from autotax_legal_private.receipts r2
  join lateral (select q3.kind,q3.scope from autotax_legal_private.quotes q3
    where q3.receipt_id=r2.id and q3.owner_id=u
    order by q3.created_at,q3.id limit 1) q2 on true
  where r2.owner_id=u and ((r2.transaction_kind in ('package','cloud') and exists(select 1 from public.addon_orders o
     where o.id=r2.transaction_id and o.user_id=u and o.status='pending' and o.qr_expires_at>now()))
   or (r2.transaction_kind='tendoo_order' and exists(select 1 from public.autotax_tendoo_orders_v125 o
     where o.id=r2.transaction_id and o.user_id=u and o.status='pending' and o.qr_expires_at>now())))),'[]'::jsonb);
end $$;
revoke all on function autotax_legal_api_private.pending_checkouts() from public, anon, authenticated, service_role;
grant execute on function autotax_legal_api_private.pending_checkouts() to authenticated;
create function public.autotax_legal_checkout_pending_v1()
returns jsonb language sql stable security invoker set search_path='' as $$
 select autotax_legal_api_private.pending_checkouts()
$$;
revoke all on function public.autotax_legal_checkout_pending_v1() from public, anon, authenticated, service_role;
grant execute on function public.autotax_legal_checkout_pending_v1() to authenticated;

do $cc1_legal_postimage$
declare f text;
begin
  if exists (select from autotax_legal_private.policy_versions) then
    raise exception 'CC1 08 postimage: no policy version may be created by this migration';
  end if;
  if exists (select from pg_trigger where tgfoid = 'autotax_legal_private.capture_signup()'::regprocedure) then
    raise exception 'CC1 08 postimage: signup capture must stay inactive';
  end if;
  if exists (select from cc1_legal_legacy_acl c join pg_proc p on p.oid = to_regprocedure(c.sig)
             where md5(pg_get_functiondef(p.oid)) <> c.fp or coalesce(p.proacl::text, 'default') <> c.acl)
     or (select count(*) from cc1_legal_legacy_acl) <> 3 then
    raise exception 'CC1 08 postimage: legacy checkout RPC body/ACL changed';
  end if;
  foreach f in array array['public.autotax_legal_quote_v1(text,text,text,text,uuid,text,text)',
                           'public.autotax_legal_confirm_v1(uuid,text,boolean)',
                           'public.autotax_legal_checkout_pending_v1()'] loop
    if not has_function_privilege('authenticated', f, 'EXECUTE') or has_function_privilege('anon', f, 'EXECUTE')
       or has_function_privilege('service_role', f, 'EXECUTE') then
      raise exception 'CC1 08 postimage: wrong EXECUTE on %', f;
    end if;
  end loop;
  if has_schema_privilege('authenticated', 'autotax_legal_private', 'USAGE')
     or has_schema_privilege('anon', 'autotax_legal_api_private', 'USAGE')
     or has_schema_privilege('service_role', 'autotax_legal_private', 'USAGE')
     or exists (select from pg_class c join pg_namespace n on n.oid = c.relnamespace,
                unnest(array['anon','authenticated','service_role']) r, unnest(array['SELECT','INSERT','UPDATE','DELETE','TRUNCATE']) p
                where n.nspname = 'autotax_legal_private' and c.relkind = 'r' and has_table_privilege(r, c.oid, p)) then
    raise exception 'CC1 08 postimage: legal tables reachable by an API role';
  end if;
end
$cc1_legal_postimage$;

notify pgrst, 'reload schema';
commit;
