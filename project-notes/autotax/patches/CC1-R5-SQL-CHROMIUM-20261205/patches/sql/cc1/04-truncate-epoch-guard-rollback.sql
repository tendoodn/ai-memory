-- CC1 PROPOSAL (TEST-NO-GO): exact rollback of cc1/04-truncate-epoch-guard.sql. Safe before or after V2 use:
-- it removes only the guard triggers/functions and touches no data. Reopens the TRUNCATE/epoch gap.
begin;
set local lock_timeout = '5s';
set local statement_timeout = '90s';

do $cc1_guard$
begin
  if to_regprocedure('autotax_private.guard_mst_vault_truncate_v1()') is null
     or to_regprocedure('autotax_private.guard_mst_vault_epoch_v1()') is null then
    raise exception 'CC1 rollback: truncate/epoch guard not present';
  end if;
  if exists (select from pg_trigger t
             where t.tgfoid in ('autotax_private.guard_mst_vault_truncate_v1()'::regprocedure,
                                'autotax_private.guard_mst_vault_epoch_v1()'::regprocedure)
               and (t.tgname not in ('autotax_mst_vault_truncate_guard_v1', 'autotax_mst_vault_epoch_guard_v1')
                    or t.tgrelid not in ('public.addon_mst_password_v118'::regclass, 'public.addon_profiles'::regclass,
                                         coalesce(to_regclass('public.autotax_tendoo_identity_v1'), 0::oid)))) then
    raise exception 'CC1 rollback: unexpected trigger uses the guard functions';
  end if;
end
$cc1_guard$;

drop trigger autotax_mst_vault_truncate_guard_v1 on public.addon_mst_password_v118;
drop trigger autotax_mst_vault_truncate_guard_v1 on public.addon_profiles;
drop trigger autotax_mst_vault_epoch_guard_v1 on public.addon_profiles;
do $legacy_identity$
begin
  if to_regclass('public.autotax_tendoo_identity_v1') is not null then
    execute 'drop trigger autotax_mst_vault_truncate_guard_v1 on public.autotax_tendoo_identity_v1';
  end if;
end
$legacy_identity$;
drop function autotax_private.guard_mst_vault_truncate_v1();
drop function autotax_private.guard_mst_vault_epoch_v1();

notify pgrst, 'reload schema';
commit;
