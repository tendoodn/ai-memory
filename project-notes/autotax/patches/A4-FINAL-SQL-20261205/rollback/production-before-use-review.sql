-- REVIEW ONLY: no live execution authorized. Run on disposable PostgreSQL 17 first.
begin;
set local lock_timeout='5s';
set local statement_timeout='90s';
-- Run only with exact verified forward postimages and stopped writers. Keep security revocations and legacy identity rows.
lock table public.autotax_tendoo_identity_v1 in access exclusive mode;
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
drop trigger autotax_vault_write_guard_v2 on public.addon_mst_password_v118;
do $a4_guard$
begin
if md5(pg_get_functiondef(to_regprocedure('public.autotax_vault_snapshot_v2()'))) is distinct from 'e65e2e82f43b7914996a4b0a5442e838' then raise exception 'A4 fingerprint mismatch: public.autotax_vault_snapshot_v2()'; end if;
if md5(pg_get_functiondef(to_regprocedure('public.autotax_vault_write_guard_v2()'))) is distinct from 'e64d995037a7dbdc86cf2b76d926e0af' then raise exception 'A4 fingerprint mismatch: public.autotax_vault_write_guard_v2()'; end if;
end
$a4_guard$;

drop function public.autotax_vault_replace_v2(jsonb,jsonb,boolean),public.autotax_vault_snapshot_v2(),public.autotax_vault_write_guard_v2();
alter policy v118_select_owner on public.addon_mst_password_v118 using ((( SELECT auth.uid() AS uid) = user_id));
alter table public.addon_mst_password_v118 drop constraint mst_vault_identity_length_v2,drop constraint mst_vault_identity_pair_v2,drop constraint mst_vault_key_epoch_v2,drop constraint mst_vault_nonempty_v2,drop constraint mst_vault_password_pair_v2, alter column iv set not null, alter column ciphertext set not null, drop column identity_iv, drop column identity_ciphertext, add constraint addon_mst_password_v118_key_version_check check (key_version=1);
alter table public.addon_profiles drop column mst_vault_epoch;

notify pgrst, 'reload schema';
commit;
