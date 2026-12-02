# A4 P0 E01–09 — v129 parity review delta — 2026-12-03
Manual Owner continuation; no slot claim. AI Memory HEAD 0d7dde1c4124a92eee99fafea0a1278a4a0433b5 ACTIVE-TEAM blob 1df5ae9ebfcfcf666c15c87cbd77cc58edd18f75. A8 sole leader, A3 VETO. Prior source ZIP and MST mock 7/7 unchanged, not rerun.
Fresh actual PostgreSQL catalog only BEGIN READ ONLY / ROLLBACK, staging vzunqerkttcctnxzmfot and prod lggtdlxztweyyzdcjkbg. Three matched function-definition MD5: v115 79064d854be853014410909be15e10ca, consent v128 fd05b5018fb98cb405320f762ad9d1e8, share v1 d7fa3499a3826c07f88a1d480be7e392. All three both projects SECURITY DEFINER, empty search_path, postgres owner, anon EXECUTE false, authenticated/service_role true. v129 absent staging, prod 2e5b67e500b3ff1135f96f3fed07e068, same ACL properties. This is catalog PASS, not row isolation test. Actual lock excerpts prod: v115 list setter and GDT register acquire account -> trial-MST; addon_start_mst_trial acquires trial-email -> trial-MST -> account; v129 consent -> account -> nested v115. Potential cycle account/trial-MST, conditional path feasibility and actual PG deadlock NOT_RUN. Do not assume new defect or deadlock reproduced. Need full all-writer graph, trigger/Edge and legacy full-list clients, A3/A8 review.
Forward/rollback proposal below exact catalog DDL with pre/post guards and explicit ROLLBACK, NOT executed, not full migration approval. Public security definer retained solely for exact parity; no change to authorization. Project identity and synthetic isolation must be independently checked before any execution. Schema rollback does not undo business mutations. No product edits, no production mutation, no build/merge/deploy/CI. P0 E01–09 PARTIAL; PG27/RED4/RED11 NOT_RUN; A8/A3 support required: verify isolation, review full dependencies/lock cycle and approve exact staging scope. Owner support NONE. Next CONTINUE static all-writer/rollback review. No scheduled receipt claimed.
## Forward dry-run draft
```sql
-- REVIEW ONLY. Do not execute until A8/A3 approve isolated synthetic staging.
-- Staging preimage: function absent. Production source MD5 2e5b67e500b3ff1135f96f3fed07e068.
-- Revalidate exact project, function absence, dependency definitions and owner before execution.
BEGIN;
DO $guard$
BEGIN
 IF to_regprocedure('public.autotax_mst_permission_set_v129(text,boolean)') IS NOT NULL THEN RAISE EXCEPTION 'preimage_changed'; END IF;
 IF current_user <> 'postgres' THEN RAISE EXCEPTION 'unexpected_owner'; END IF;
 IF md5(pg_get_functiondef(to_regprocedure('public.addon_set_allowed_msts_v115(text[])'))) IS DISTINCT FROM '79064d854be853014410909be15e10ca' OR md5(pg_get_functiondef(to_regprocedure('public.autotax_share_authorized_v1(text)'))) IS DISTINCT FROM 'd7fa3499a3826c07f88a1d480be7e392' THEN RAISE EXCEPTION 'dependency_changed'; END IF;
END $guard$;
CREATE OR REPLACE FUNCTION public.autotax_mst_permission_set_v129(p_mst text, p_grant boolean)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare u uuid:=auth.uid(); m text:=p_mst; chosen text[]; result jsonb;
begin
 if u is null then raise exception 'authentication_required'; end if;
 if m is null or m !~ '^(?:[0-9]{10}|[0-9]{12}|[0-9]{13})$' or p_grant is null then raise exception 'invalid_mst_or_choice'; end if;
 perform pg_catalog.pg_advisory_xact_lock(pg_catalog.hashtextextended('consent-mst:'||u::text||':'||m,0));
 perform pg_catalog.pg_advisory_xact_lock(pg_catalog.hashtextextended(u::text,0));
 if not exists(select 1 from public.addon_mst_assignments where user_id=u and mst=m) then raise exception 'mst_profile_not_saved'; end if;
 if public.autotax_share_authorized_v1(m) then raise exception 'shared_mst_readonly'; end if;
 if p_grant then
  if not exists(select 1 from public.addon_mst_assignments where user_id=u and mst=m and mst_allowed) then
   select coalesce(array_agg(a.mst order by a.mst),array[]::text[]) into chosen from public.addon_mst_assignments a where a.user_id=u and a.mst_allowed;
   result:=public.addon_set_allowed_msts_v115(chosen||array[m]);
   if (result->>'success')::boolean is distinct from true then raise exception 'mst_grant_failed'; end if;
  end if;
 else
  update public.addon_mst_assignments set mst_allowed=false where user_id=u and mst=m and mst_allowed;
 end if;
 insert into public.autotax_mst_consent_v128(user_id,mst,choice) values(u,m,p_grant)
 on conflict(user_id,mst) do update set choice=excluded.choice,decided_at=now();
 insert into public.addon_audit_logs(actor_id,target_user_id,action,details)
 values(u,u,'mst_permission_set_v129',jsonb_build_object('mst',m,'allowed',p_grant));
 return jsonb_build_object('success',true,'mst',m,'allowed',p_grant);
end $function$;
REVOKE ALL ON FUNCTION public.autotax_mst_permission_set_v129(text,boolean) FROM PUBLIC, anon, authenticated, service_role;
GRANT EXECUTE ON FUNCTION public.autotax_mst_permission_set_v129(text,boolean) TO authenticated, service_role;
DO $guard$
DECLARE f regprocedure := 'public.autotax_mst_permission_set_v129(text,boolean)'::regprocedure;
BEGIN
 IF md5(pg_get_functiondef(f)) IS DISTINCT FROM '2e5b67e500b3ff1135f96f3fed07e068' OR has_function_privilege('anon',f,'EXECUTE') OR NOT has_function_privilege('authenticated',f,'EXECUTE') OR NOT has_function_privilege('service_role',f,'EXECUTE') THEN RAISE EXCEPTION 'postimage_mismatch'; END IF;
END $guard$;
-- Dry-run proposal only, intentionally no COMMIT.
ROLLBACK;

```
## Reverse dry-run draft
```sql
-- REVIEW ONLY; only if an approved future deployment committed exactly the expected definition.
BEGIN;
DO $guard$
DECLARE f regprocedure := to_regprocedure('public.autotax_mst_permission_set_v129(text,boolean)');
BEGIN
 IF f IS NULL OR md5(pg_get_functiondef(f)) IS DISTINCT FROM '2e5b67e500b3ff1135f96f3fed07e068' THEN RAISE EXCEPTION 'rollback_preimage_mismatch'; END IF;
END $guard$;
DROP FUNCTION public.autotax_mst_permission_set_v129(text,boolean) RESTRICT;
-- This reverses schema only, NOT any business DML. Synthetic test data cleanup needs separate review.
ROLLBACK;

```
