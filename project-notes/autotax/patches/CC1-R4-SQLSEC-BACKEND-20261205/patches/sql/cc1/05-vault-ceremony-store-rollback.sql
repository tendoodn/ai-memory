-- CC1 candidate rollback for cc1/05 (before use or after use: ceremony tickets are ephemeral; credential rows
-- are dropped, so re-enrollment through the separately approved path would be required).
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
