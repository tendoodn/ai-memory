-- CC1 PROPOSAL (TEST-NO-GO): operational TRUNCATE restriction on the MST Vault tables.
-- Owner decision (A8 record cebe7007/b2463922): prohibit operational vault TRUNCATE after the maintenance audit,
-- keep legitimate account deletion. No live execution authorized by this file.
--
-- Standalone: applies to the CURRENT production/staging catalog (A8 read-only 05-12: service_role TRUNCATE=true,
-- 0 TRUNCATE guard triggers) and also before or after the A4 V2 bundle + cc1/04. It uses its own function and
-- trigger names, so cc1/04 (forward and rollback) is unaffected and the two guards can coexist.
--  1) REVOKE TRUNCATE from service_role/authenticated/anon/PUBLIC on the vault tables (privilege layer).
--  2) BEFORE TRUNCATE statement trigger for every role, including the table owner and a TRUNCATE ... CASCADE
--     reached from auth.users (trigger layer; table owner/superuser keep the privilege, so the trigger is the
--     only control for them).
-- Account deletion is a row DELETE on auth.users -> ON DELETE CASCADE row deletes: not affected.
begin;
set local lock_timeout = '5s';
set local statement_timeout = '60s';

do $cc1_preimage$
declare t text;
begin
  foreach t in array array['public.addon_profiles', 'public.addon_mst_password_v118'] loop
    if to_regclass(t) is null then
      raise exception 'CC1 06 preimage: % missing', t;
    end if;
  end loop;
  if to_regprocedure('autotax_private.guard_mst_vault_truncate_ops_v1()') is not null
     or exists (select from pg_trigger where tgname = 'autotax_mst_vault_truncate_ops_guard_v1') then
    raise exception 'CC1 06 preimage: operational TRUNCATE guard already present';
  end if;
  if to_regnamespace('autotax_private') is null then
    raise exception 'CC1 06 preimage: schema autotax_private missing';
  end if;
end
$cc1_preimage$;

lock table public.addon_profiles, public.addon_mst_password_v118 in share row exclusive mode;

create function autotax_private.guard_mst_vault_truncate_ops_v1()
returns trigger
language plpgsql security definer set search_path = ''
as $function$
begin
  raise sqlstate 'PT409' using message = 'MST_VAULT_TRUNCATE_FORBIDDEN',
    detail = TG_TABLE_SCHEMA || '.' || TG_TABLE_NAME,
    hint = 'Vault rows are removed only by account deletion (auth.users row DELETE cascade) or the Vault RPCs.';
end
$function$;
revoke all on function autotax_private.guard_mst_vault_truncate_ops_v1() from public, anon, authenticated, service_role;

do $cc1_apply$
declare t text;
begin
  foreach t in array array['public.addon_profiles', 'public.addon_mst_password_v118', 'public.autotax_tendoo_identity_v1'] loop
    continue when to_regclass(t) is null;
    execute format('revoke truncate on table %s from public, anon, authenticated, service_role', t);
    execute format('create trigger autotax_mst_vault_truncate_ops_guard_v1 before truncate on %s '
                   'for each statement execute function autotax_private.guard_mst_vault_truncate_ops_v1()', t);
  end loop;
end
$cc1_apply$;

do $cc1_postimage$
declare t text; n integer := 0;
begin
  foreach t in array array['public.addon_profiles', 'public.addon_mst_password_v118', 'public.autotax_tendoo_identity_v1'] loop
    continue when to_regclass(t) is null;
    n := n + 1;
    if has_table_privilege('service_role', t, 'TRUNCATE') or has_table_privilege('authenticated', t, 'TRUNCATE')
       or has_table_privilege('anon', t, 'TRUNCATE') then
      raise exception 'CC1 06 postimage: TRUNCATE privilege still held on %', t;
    end if;
    if not exists (select from pg_trigger where tgrelid = t::regclass and tgname = 'autotax_mst_vault_truncate_ops_guard_v1'
                   and tgenabled = 'O' and tgfoid = 'autotax_private.guard_mst_vault_truncate_ops_v1()'::regprocedure) then
      raise exception 'CC1 06 postimage: guard trigger missing on %', t;
    end if;
  end loop;
  if n < 2 then raise exception 'CC1 06 postimage: expected at least 2 vault tables'; end if;
end
$cc1_postimage$;

notify pgrst, 'reload schema';
commit;
