"""CC1: build cc1/08 legal-consent backend migration from A6's reviewed prototype (core.sql + checkout.sql).

A6 object bodies are spliced verbatim; the only change to an A6 body is session_owner(), which additionally
refuses an expired Auth session (not_after). CC1 adds: one transaction, preimage/postimage gates, legacy
checkout RPC fingerprint + ACL invariance, an inert-by-default policy status RPC, and no policy row.
usage: build_legal_migration.py <a6_src_dir> <out_sql>
"""
import hashlib
import sys

SRC, OUT = sys.argv[1:3]


def body(name):
    raw = open(f"{SRC}/{name}", "rb").read()
    text = raw.decode("utf-8").replace("\r\n", "\n")
    start = text.index("\nbegin;\n") + len("\nbegin;\n")
    end = text.rindex("\ncommit;\n")
    return hashlib.sha256(raw).hexdigest(), text[start:end].strip("\n") + "\n"


core_sha, core = body("core.sql")
chk_sha, chk = body("checkout.sql")

OLD_SESSION = (" if not exists(select 1 from auth.sessions s where s.id=sid::uuid and s.user_id=u)\n"
               " then raise exception 'legal_session_required'; end if;")
NEW_SESSION = (" -- CC1: also refuse an expired Auth session (not_after), not only a deleted one.\n"
               " if not exists(select 1 from auth.sessions s where s.id=sid::uuid and s.user_id=u\n"
               "   and (s.not_after is null or s.not_after>clock_timestamp()))\n"
               " then raise exception 'legal_session_required'; end if;")
assert chk.count(OLD_SESSION) == 1
chk = chk.replace(OLD_SESSION, NEW_SESSION)

LEGACY = {  # md5(pg_get_functiondef) as captured in A6 production-rpc-snapshot.sql (CC1 out/legal-fp).
    "public.autotax_create_package_order_v200(text,text,uuid,text)": "3c66f78544396cf323cafeb93d0cd9ef",
    "public.autotax_create_cloud_order_v1(text,text)": "7e0d1c52927341f05f82cd55df30e091",
    "public.autotax_tendoo_checkout_v127(text,text,uuid)": "cd1849f2a98acde5fe8c8f5edbf4c517",
}
legacy_rows = ",\n    ".join(f"('{k}','{v}')" for k, v in LEGACY.items())

HEADER = f"""-- CC1 PROPOSAL (TEST-NO-GO): server-side legal consent + quote/confirm checkout backend, migration form.
-- Built by tools/build_legal_migration.py from A6 prototype (reports/legal-consent-prototype):
--   core.sql sha256 {core_sha}
--   checkout.sql sha256 {chk_sha}
-- A6 bodies verbatim, except session_owner() also refuses an expired session (not_after).
--
-- Backend-first and inert: no policy version is inserted or enabled, no auth.users trigger is created, no legacy
-- checkout RPC or grant is changed. Until a separately approved enable step publishes FINAL policy hashes:
--   * public.autotax_legal_policy_current_v1() returns null  -> new clients keep the legacy checkout path;
--   * quote/confirm raise legal_policy_not_current             -> nothing can be confirmed against a draft.
-- Old Web/Add-on clients (legacy RPC/Edge checkout) keep working unchanged before and after this migration.
-- Activation order: (1) this migration, (2) Owner-approved policy publish+enable, (3) Web/Add-on with
-- quote/confirm, (4) only after old clients retire: separately reviewed legacy enforcement.
-- Gate: the three legacy RPC fingerprints below come from A6's read-only snapshot; A8 must confirm them
-- read-only on the target (md5(pg_get_functiondef)) before any apply. Mismatch = refuse, by design.
begin;
set local lock_timeout = '5s';
set local statement_timeout = '90s';

create temp table cc1_legal_legacy_acl on commit drop as
  select p.oid::regprocedure::text sig, md5(pg_get_functiondef(p.oid)) fp, coalesce(p.proacl::text, 'default') acl
  from pg_proc p where p.oid in (select to_regprocedure(s) from (values
    {legacy_rows}) v(s, f));

do $cc1_legal_preimage$
declare r record; t text;
begin
  if to_regnamespace('autotax_legal_private') is not null or to_regnamespace('autotax_legal_api_private') is not null
     or to_regprocedure('public.autotax_legal_quote_v1(text,text,text,text,uuid,text,text)') is not null
     or to_regprocedure('public.autotax_legal_confirm_v1(uuid,text,boolean)') is not null
     or to_regprocedure('public.autotax_legal_policy_current_v1()') is not null then
    raise exception 'CC1 08 preimage: legal backend already present';
  end if;
  foreach t in array array['auth.users','auth.sessions','public.addon_orders','autotax_cloud_private.checkout_scope',
      'public.autotax_tendoo_orders_v125','public.autotax_tendoo_entitlements_v125',
      'public.autotax_tendoo_coupon_redemptions_v127','public.addon_package_catalog','public.autotax_tendoo_plans_v125',
      'public.autotax_discount_coupons_v119','public.addon_usage_modes','public.addon_mst_assignments'] loop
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
    {legacy_rows}) v(s, f) loop
    if to_regprocedure(r.s) is null or md5(pg_get_functiondef(to_regprocedure(r.s))) is distinct from r.f then
      raise exception 'CC1 08 preimage: legacy checkout RPC % does not match the reviewed snapshot', r.s;
    end if;
  end loop;
end
$cc1_legal_preimage$;

-- ===================== A6 core.sql (verbatim) =====================
"""

TAIL = """
-- ===================== CC1 additions =====================
-- Policy status for clients: null = no enabled policy (keep legacy checkout); never exposes drafts.
create function public.autotax_legal_policy_current_v1()
returns jsonb language sql stable security definer set search_path='' as $$
 select jsonb_build_object('version',v.version,'terms_sha256',v.terms_sha256,'privacy_sha256',v.privacy_sha256)
 from autotax_legal_private.policy_versions v where v.enabled
$$;
revoke all on function public.autotax_legal_policy_current_v1() from public, anon, authenticated, service_role;
grant execute on function public.autotax_legal_policy_current_v1() to anon, authenticated;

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
                           'public.autotax_legal_confirm_v1(uuid,text,boolean)'] loop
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

with open(OUT, "w", encoding="utf-8", newline="\n") as h:
    h.write(HEADER + core + "\n-- ===================== A6 checkout.sql (verbatim except session_owner) =====================\n"
            + chk + TAIL)
print(OUT, core_sha, chk_sha)
