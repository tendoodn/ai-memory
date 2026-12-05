"""CC1 r5: build cc1/08 per target from A6's reviewed prototype (core.sql + checkout.sql).

Changes vs r4 (tools/build_legal_migration.py):
  * per-target legacy fingerprint gates from A8's read-only live catalog (ai-memory 2ad13741):
      production: v200 3c66f785, cloud v1 7e0d1c52, Tendoo v127 cd1849f2 (3/3 live match, unchanged);
      staging:    v200 3c66f785, cloud v1 b689fcc4 (source = hddv 0c73ee86 cloud-checkout.staging.sql),
                  Tendoo v127 ABSENT -> the staging variant sells no Tendoo through the legal path.
  * cross-client checkout contract (Web + Add-on + several sessions of one owner):
      - confirm serialises per owner (AT_LEGAL_CHECKOUT lock) and, when the owner already holds a legal receipt for
        the same kind and request scope (package/MST/coupon/mode) whose order is still pending and unexpired, returns that receipt
        (replayed=true, pending_existing=true) instead of creating a second order; an explicit replacement quote
        (replace_order_id = that order) still goes to the legacy RPC;
      - public.autotax_legal_checkout_pending_v1(): owner-wide authoritative lookup of pending legal checkouts
        (any live session of the owner), so either client can recover the other's order.
A6 bodies verbatim except: session_owner() (expired session, r4), confirm_quote() (guard above), and in the
staging variant issue_quote()'s Tendoo branch (raises tendoo_sale_not_ready; no Tendoo table at compile time).
usage: build_legal_migration_r5.py <a6_src_dir> <out_production_sql> <out_staging_sql>
"""
import hashlib
import sys

SRC, OUT_P, OUT_S = sys.argv[1:4]


def body(name):
    raw = open(f"{SRC}/{name}", "rb").read()
    text = raw.decode("utf-8").replace("\r\n", "\n")
    start = text.index("\nbegin;\n") + len("\nbegin;\n")
    end = text.rindex("\ncommit;\n")
    return hashlib.sha256(raw).hexdigest(), text[start:end].strip("\n") + "\n"


def must_replace(text, old, new):
    assert text.count(old) == 1, old[:80]
    return text.replace(old, new)


core_sha, core = body("core.sql")
chk_sha, chk0 = body("checkout.sql")
chk0 = must_replace(chk0,
    (" if not exists(select 1 from auth.sessions s where s.id=sid::uuid and s.user_id=u)\n"
     " then raise exception 'legal_session_required'; end if;"),
    (" -- CC1: also refuse an expired Auth session (not_after), not only a deleted one.\n"
     " if not exists(select 1 from auth.sessions s where s.id=sid::uuid and s.user_id=u\n"
     "   and (s.not_after is null or s.not_after>clock_timestamp()))\n"
     " then raise exception 'legal_session_required'; end if;"))

PENDING = {
    "production": ("(r2.transaction_kind in ('package','cloud') and exists(select 1 from public.addon_orders o\n"
                   "     where o.id=r2.transaction_id and o.user_id=u and o.status='pending' and o.qr_expires_at>now()))\n"
                   "   or (r2.transaction_kind='tendoo_order' and exists(select 1 from public.autotax_tendoo_orders_v125 o\n"
                   "     where o.id=r2.transaction_id and o.user_id=u and o.status='pending' and o.qr_expires_at>now()))"),
    "staging": ("(r2.transaction_kind in ('package','cloud') and exists(select 1 from public.addon_orders o\n"
                "     where o.id=r2.transaction_id and o.user_id=u and o.status='pending' and o.qr_expires_at>now()))"),
}


def guard(target):
    return (" -- CC1 r5: one open legal checkout per owner and identical request scope (kind/package/MST/coupon/mode) across Web, Add-on and sessions.\n"
            " perform pg_advisory_xact_lock(hashtextextended('AT_LEGAL_CHECKOUT:'||u::text,0));\n"
            " select r2.* into r from autotax_legal_private.receipts r2\n"
            "  join autotax_legal_private.quotes q2 on q2.receipt_id=r2.id\n"
            "  where r2.owner_id=u and q2.kind=q.kind\n"
            "   and (q2.scope - 'replace_order_id') = (q.scope - 'replace_order_id')\n"
            f"   and ({PENDING[target]})\n"
            "  order by r2.accepted_at desc limit 1;\n"
            " if found and (q.scope->>'replace_order_id') is distinct from r.transaction_id::text then\n"
            "  return jsonb_build_object('replayed',true,'pending_existing',true,'receipt_id',r.id,\n"
            "   'transaction_id',r.transaction_id,'transaction_kind',r.transaction_kind);\n"
            " end if;\n")


ANCHOR = (" perform 1 from autotax_legal_private.policy_versions where version=q.policy_version and enabled for share;\n"
          " if not found then raise exception 'legal_policy_not_current';end if;\n")


def checkout(target):
    c = must_replace(chk0, ANCHOR, ANCHOR + guard(target))
    if target == "staging":
        c = must_replace(c, " tp public.autotax_tendoo_plans_v125%rowtype;\n", "")
        start = c.index(" else\n  if p_package_code<>'TENDOO365'")
        end = c.index("  original:=tp.price_vnd;\n", start) + len("  original:=tp.price_vnd;\n")
        c = c[:start] + (" else\n  -- CC1 r5 staging: Tendoo v127 is absent on staging; no Tendoo sale through the legal path.\n"
                         "  raise exception 'tendoo_sale_not_ready';\n") + c[end:]
    return c


LEGACY = {
    "production": {"public.autotax_create_package_order_v200(text,text,uuid,text)": "3c66f78544396cf323cafeb93d0cd9ef",
                   "public.autotax_create_cloud_order_v1(text,text)": "7e0d1c52927341f05f82cd55df30e091",
                   "public.autotax_tendoo_checkout_v127(text,text,uuid)": "cd1849f2a98acde5fe8c8f5edbf4c517"},
    "staging": {"public.autotax_create_package_order_v200(text,text,uuid,text)": "3c66f78544396cf323cafeb93d0cd9ef",
                "public.autotax_create_cloud_order_v1(text,text)": "b689fcc4143f5914914340602b61e7e6"},
}
TABLES = {
    "production": ['auth.users', 'auth.sessions', 'public.addon_orders', 'autotax_cloud_private.checkout_scope',
                   'public.autotax_tendoo_orders_v125', 'public.autotax_tendoo_entitlements_v125',
                   'public.autotax_tendoo_coupon_redemptions_v127', 'public.addon_package_catalog',
                   'public.autotax_tendoo_plans_v125', 'public.autotax_discount_coupons_v119', 'public.addon_usage_modes',
                   'public.addon_mst_assignments'],
    "staging": ['auth.users', 'auth.sessions', 'public.addon_orders', 'autotax_cloud_private.checkout_scope',
                'public.addon_package_catalog', 'public.autotax_discount_coupons_v119', 'public.addon_usage_modes',
                'public.addon_mst_assignments'],
}
ABSENT = {"production": [], "staging": ["public.autotax_tendoo_checkout_v127(text,text,uuid)"]}


def header(target):
    rows = ",\n    ".join(f"('{k}','{v}')" for k, v in LEGACY[target].items())
    tables = ",".join(f"'{t}'" for t in TABLES[target])
    absent = "".join(
        f"  if to_regprocedure('{s}') is not null then\n"
        f"    raise exception 'CC1 08 preimage: % present: this is the {target} variant', '{s}';\n  end if;\n"
        for s in ABSENT[target])
    return f"""-- CC1 PROPOSAL (TEST-NO-GO), TARGET = {target.upper()} ONLY: server-side legal consent + quote/confirm checkout backend.
-- Built by tools/build_legal_migration_r5.py from A6 prototype (reports/legal-consent-prototype):
--   core.sql sha256 {core_sha}
--   checkout.sql sha256 {chk_sha}
-- A6 bodies verbatim, except: session_owner() also refuses an expired session (not_after); confirm_quote() adds the
-- CC1 r5 cross-client guard (one open legal checkout per owner and identical scope; replay of the pending receipt){'; issue_quote() sells no Tendoo (v127 absent on staging)' if target == 'staging' else ''}.
--
-- Backend-first and inert: no policy version is inserted or enabled, no auth.users trigger is created, no legacy
-- checkout RPC or grant is changed. Until a separately approved enable step publishes FINAL policy hashes:
--   * public.autotax_legal_policy_current_v1() returns null  -> new clients keep the legacy checkout path;
--   * quote/confirm raise legal_policy_not_current             -> nothing can be confirmed against a draft.
-- Old Web/Add-on clients (legacy RPC/Edge checkout) keep working unchanged before and after this migration.
-- Activation order: (1) this migration, (2) Owner-approved policy publish+enable, (3) Web/Add-on with
-- quote/confirm, (4) only after old clients retire: separately reviewed legacy enforcement.
-- Gate: legacy RPC fingerprints = A8 read-only live catalog of {target} (ai-memory 2ad13741). Mismatch = refuse.
begin;
set local lock_timeout = '5s';
set local statement_timeout = '90s';

create temp table cc1_legal_legacy_acl on commit drop as
  select p.oid::regprocedure::text sig, md5(pg_get_functiondef(p.oid)) fp, coalesce(p.proacl::text, 'default') acl
  from pg_proc p where p.oid in (select to_regprocedure(s) from (values
    {rows}) v(s, f));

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
  foreach t in array array[{tables}] loop
    if to_regclass(t) is null then raise exception 'CC1 08 preimage: % missing', t; end if;
  end loop;
  if not exists (select from pg_attribute where attrelid = 'auth.sessions'::regclass and attname = 'not_after'
                 and not attisdropped) then
    raise exception 'CC1 08 preimage: auth.sessions.not_after missing';
  end if;
  if to_regprocedure('public.autotax_cloud_personal_allowed_v1(text)') is null then
    raise exception 'CC1 08 preimage: autotax_cloud_personal_allowed_v1 missing';
  end if;
{absent}  for r in select * from (values
    {rows}) v(s, f) loop
    if to_regprocedure(r.s) is null or md5(pg_get_functiondef(to_regprocedure(r.s))) is distinct from r.f then
      raise exception 'CC1 08 preimage: legacy checkout RPC % does not match the reviewed snapshot ({target})', r.s;
    end if;
  end loop;
end
$cc1_legal_preimage$;

-- ===================== A6 core.sql (verbatim) =====================
"""


def tail(target):
    return f"""
-- ===================== CC1 additions =====================
-- Policy status for clients: null = no enabled policy (keep legacy checkout); never exposes drafts.
create function public.autotax_legal_policy_current_v1()
returns jsonb language sql stable security definer set search_path='' as $$
 select jsonb_build_object('version',v.version,'terms_sha256',v.terms_sha256,'privacy_sha256',v.privacy_sha256)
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
  from autotax_legal_private.receipts r2 join autotax_legal_private.quotes q2 on q2.receipt_id=r2.id
  where r2.owner_id=u and ({PENDING[target]})),'[]'::jsonb);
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
     or (select count(*) from cc1_legal_legacy_acl) <> {len(LEGACY[target])} then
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
"""


for target, out in (("production", OUT_P), ("staging", OUT_S)):
    with open(out, "w", encoding="utf-8", newline="\n") as h:
        h.write(header(target) + core + "\n-- ===================== A6 checkout.sql (CC1-modified functions marked above) =====================\n"
                + checkout(target) + tail(target))
    print(out, hashlib.sha256(open(out, "rb").read()).hexdigest())
