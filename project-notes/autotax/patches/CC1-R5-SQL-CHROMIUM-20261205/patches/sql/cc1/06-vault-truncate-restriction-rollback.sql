-- CC1 PROPOSAL (TEST-NO-GO): rollback of cc1/06. Removes only the operational TRUNCATE trigger layer.
-- The narrowed TRUNCATE privilege is RETAINED on purpose (Owner F3 policy: never restore an unsafe ACL during
-- rollback). Touches no data. Safe before or after use, and independent of cc1/04.
begin;
set local lock_timeout = '5s';
set local statement_timeout = '60s';

do $cc1_preimage$
begin
  if to_regprocedure('autotax_private.guard_mst_vault_truncate_ops_v1()') is null then
    raise exception 'CC1 06 rollback: operational TRUNCATE guard not present';
  end if;
  if exists (select from pg_trigger t
             where t.tgfoid = 'autotax_private.guard_mst_vault_truncate_ops_v1()'::regprocedure
               and (t.tgname <> 'autotax_mst_vault_truncate_ops_guard_v1'
                    or t.tgrelid not in ('public.addon_profiles'::regclass, 'public.addon_mst_password_v118'::regclass,
                                         coalesce(to_regclass('public.autotax_tendoo_identity_v1'), 0::oid)))) then
    raise exception 'CC1 06 rollback: unexpected trigger uses the guard function';
  end if;
end
$cc1_preimage$;

do $cc1_drop$
declare t text;
begin
  foreach t in array array['public.addon_profiles', 'public.addon_mst_password_v118', 'public.autotax_tendoo_identity_v1'] loop
    continue when to_regclass(t) is null;
    execute format('drop trigger if exists autotax_mst_vault_truncate_ops_guard_v1 on %s', t);
  end loop;
end
$cc1_drop$;
drop function autotax_private.guard_mst_vault_truncate_ops_v1();

do $cc1_postimage$
declare t text;
begin
  foreach t in array array['public.addon_profiles', 'public.addon_mst_password_v118', 'public.autotax_tendoo_identity_v1'] loop
    continue when to_regclass(t) is null;
    if has_table_privilege('service_role', t, 'TRUNCATE') then
      raise exception 'CC1 06 rollback postimage: TRUNCATE privilege unexpectedly present on %', t;
    end if;
  end loop;
end
$cc1_postimage$;

notify pgrst, 'reload schema';
commit;
