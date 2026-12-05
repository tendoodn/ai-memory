-- CC1 candidate (TEST-NO-GO, review-only): DESTRUCTIVE rollback of cc1/05, BEFORE USE ONLY.
-- Refuses once any device credential is registered (data-preserving: an enrolled authenticator is never dropped by
-- a migration rollback). After use, run 05-vault-ceremony-store-operational-stop.sql instead.
begin;
set local lock_timeout = '5s';
do $pre$
begin
  if to_regprocedure('public.autotax_vault_ceremony_v1(text,jsonb)') is null
     or to_regclass('autotax_private.mst_vault_device_credentials_v1') is null
     or to_regclass('autotax_private.mst_vault_ceremony_tickets_v1') is null
     or not exists (select from pg_roles where rolname = 'autotax_vault_ceremony') then
    raise exception 'CC1_CEREMONY_ROLLBACK_PREIMAGE: ceremony store not present';
  end if;
end
$pre$;
lock table autotax_private.mst_vault_device_credentials_v1, autotax_private.mst_vault_ceremony_tickets_v1
  in access exclusive mode;
do $use$
begin
  if exists (select from autotax_private.mst_vault_device_credentials_v1) then
    raise exception 'CC1_CEREMONY_ROLLBACK_REFUSED_IN_USE: device credentials exist; use operational stop';
  end if;
end
$use$;
drop function public.autotax_vault_ceremony_v1(text, jsonb);
drop table autotax_private.mst_vault_ceremony_tickets_v1;
drop table autotax_private.mst_vault_device_credentials_v1;
revoke usage on schema public from autotax_vault_ceremony;
drop role autotax_vault_ceremony;
do $post$
begin
  if exists (select from pg_roles where rolname = 'autotax_vault_ceremony')
     or to_regprocedure('public.autotax_vault_ceremony_v1(text,jsonb)') is not null then
    raise exception 'CC1_CEREMONY_ROLLBACK_POSTIMAGE';
  end if;
end
$post$;
notify pgrst, 'reload schema';
commit;
