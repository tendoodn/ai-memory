-- REVIEW ONLY: no live execution authorized. Run on disposable PostgreSQL 17 first.
begin;
set local lock_timeout='5s';
set local statement_timeout='90s';
-- Run only with exact verified forward postimages and stopped writers. Keep security revocations.
lock table public.addon_profiles,public.addon_mst_password_v118,autotax_private.mst_vault_writer_fence_v1,autotax_private.mst_vault_envelopes_v1,autotax_private.mst_vault_challenges_v1 in access exclusive mode;
do $a4_guard$
begin
if exists(select from autotax_private.mst_vault_envelopes_v1) or exists(select from autotax_private.mst_vault_challenges_v1) or exists(select from autotax_private.mst_vault_writer_fence_v1 where sealed or replace_xid is not null) or exists(select from public.addon_profiles where mst_vault_epoch<>1) or exists(select from public.addon_mst_password_v118 where key_version<>1 or iv is null or ciphertext is null or identity_iv is not null or identity_ciphertext is not null) then raise exception 'A4 rollback blocked: V2/broker use or nonlegacy data; operational stop only'; end if;
end
$a4_guard$;

revoke execute on function public.autotax_vault_broker_v1(text,uuid,uuid,integer,jsonb) from autotax_vault_broker;
revoke autotax_vault_broker from authenticator;
drop function public.autotax_vault_broker_v1(text,uuid,uuid,integer,jsonb);
drop table autotax_private.mst_vault_challenges_v1,autotax_private.mst_vault_envelopes_v1;
-- Keep unused role dormant unless complete external dependency inventory explicitly permits its removal.
drop trigger autotax_mst_vault_writer_fence_v1 on public.addon_mst_password_v118;
do $legacy$ begin if to_regclass('public.autotax_tendoo_identity_v1') is not null then execute 'drop trigger autotax_mst_vault_writer_fence_v1 on public.autotax_tendoo_identity_v1'; end if; end $legacy$;
drop function public.autotax_vault_write_fence_v1();
drop function public.autotax_vault_replace_v2(jsonb,jsonb,boolean);
alter function autotax_private.autotax_vault_replace_v2(jsonb,jsonb,boolean) set schema public;
revoke all on function public.autotax_vault_replace_v2(jsonb,jsonb,boolean) from public,anon;
grant execute on function public.autotax_vault_replace_v2(jsonb,jsonb,boolean) to authenticated,service_role;
do $a4_guard$
begin
if md5(pg_get_functiondef(to_regprocedure('public.autotax_vault_replace_v2(jsonb,jsonb,boolean)'))) is distinct from '6a8395aa90fb51abec901668806fad65' then raise exception 'A4 fingerprint mismatch: public.autotax_vault_replace_v2(jsonb,jsonb,boolean)'; end if;
end
$a4_guard$;

drop function autotax_private.guard_mst_vault_legacy_write_v1();
drop function autotax_private.lock_mst_vault_writer_v1(uuid);
drop table autotax_private.mst_vault_writer_fence_v1;
-- Keep pre-existing V2 objects. Remove v129 only if no v129 audit event was created.
do $a4_guard$
begin
if md5(pg_get_functiondef(to_regprocedure('public.autotax_mst_permission_set_v129(text,boolean)'))) is distinct from '2e5b67e500b3ff1135f96f3fed07e068' then raise exception 'A4 fingerprint mismatch: public.autotax_mst_permission_set_v129(text,boolean)'; end if;
if exists(select from public.addon_audit_logs where action='mst_permission_set_v129') then raise exception 'v129 already used; keep RPC and data'; end if;
end
$a4_guard$;

drop function public.autotax_mst_permission_set_v129(text,boolean);

notify pgrst, 'reload schema';
commit;
