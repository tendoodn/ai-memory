# A4-R10-SQL-PREP-01 — baseline-only parity proposal (NOT AUTHORIZED TO EXECUTE)
Manual Run Now 16:29 ICT. Exact production definition recovered from blob1ad12da416d05ea6013aefe603f1e87e97b9efd3; fresh dependency metadata blob90f74be18432ad37e6300be334a48ec2145ff3ab. Stage lacks permission RPC v129; same v115, v128 and share_authorized fingerprints. Trial differs and stage vault stronger: do NOT overwrite either. No data mutation, no product patch, no approved migration. This narrowly restores baseline for *disposable isolated PG17 clone* review only, NOT a concurrency fix and NOT a parity claim. Both directions deliberately fail closed with unconditional review stop; A8/A3 must approve a separately hashed runnable form, actual isolated target, full schema/ACL preimage, synthetic fixture provenance, no external trigger/webhook/cron routes. Never remove guard merely to run against hosted production or current shared staging. Catalog dependencies null is not proof of zero callers.

## Forward draft (never execute this review block)
```sql
BEGIN;
DO $review$ BEGIN RAISE EXCEPTION 'REVIEW_ONLY_A8_A3_EXECUTION_NOT_APPROVED'; END $review$;
DO $preflight$ BEGIN
  IF to_regprocedure('public.autotax_mst_permission_set_v129(text,boolean)') IS NOT NULL THEN RAISE EXCEPTION 'expected absent v129'; END IF;
  IF (SELECT md5(pg_get_functiondef(to_regprocedure('public.addon_set_allowed_msts_v115(text[])')))) IS DISTINCT FROM '79064d854be853014410909be15e10ca' THEN RAISE EXCEPTION 'dependency fingerprint mismatch: addon_set_allowed_msts_v115(text[])'; END IF;
  IF (SELECT md5(pg_get_functiondef(to_regprocedure('public.autotax_mst_consent_decide_v128(text,boolean)')))) IS DISTINCT FROM 'fd05b5018fb98cb405320f762ad9d1e8' THEN RAISE EXCEPTION 'dependency fingerprint mismatch: autotax_mst_consent_decide_v128(text,boolean)'; END IF;
  IF (SELECT md5(pg_get_functiondef(to_regprocedure('public.autotax_share_authorized_v1(text)')))) IS DISTINCT FROM 'd7fa3499a3826c07f88a1d480be7e392' THEN RAISE EXCEPTION 'dependency fingerprint mismatch: autotax_share_authorized_v1(text)'; END IF;
  IF (SELECT md5(pg_get_functiondef(to_regprocedure('public.addon_start_mst_trial(text)')))) IS DISTINCT FROM '94a34712936f5867b4f1ccbb040669ed' THEN RAISE EXCEPTION 'stage trial drift'; END IF;
END $preflight$;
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
ALTER FUNCTION public.autotax_mst_permission_set_v129(text,boolean) OWNER TO postgres;
REVOKE ALL ON FUNCTION public.autotax_mst_permission_set_v129(text,boolean) FROM PUBLIC, anon, authenticated, service_role;
GRANT EXECUTE ON FUNCTION public.autotax_mst_permission_set_v129(text,boolean) TO authenticated, service_role;
DO $postflight$ BEGIN
 IF (SELECT md5(pg_get_functiondef(to_regprocedure('public.autotax_mst_permission_set_v129(text,boolean)')))) IS DISTINCT FROM '2e5b67e500b3ff1135f96f3fed07e068' THEN RAISE EXCEPTION 'body mismatch'; END IF;
 IF has_function_privilege('anon','public.autotax_mst_permission_set_v129(text,boolean)','EXECUTE') OR NOT has_function_privilege('authenticated','public.autotax_mst_permission_set_v129(text,boolean)','EXECUTE') OR NOT has_function_privilege('service_role','public.autotax_mst_permission_set_v129(text,boolean)','EXECUTE') THEN RAISE EXCEPTION 'effective ACL mismatch'; END IF;
END $postflight$;
ROLLBACK; -- review form never commits
```
Full owner/ACL comparison using aclexplode and role inheritance required in approved runnable version; custom default ACL roles and PUBLIC must be checked, not silently revoked. Table preimages saved; exact columns/constraint and triggers/cron/external routes require review before deployment. No other objects changed. Definition contains full-list grant via v115 and old lock order, intentionally not repaired here.

## Reverse draft (review only)
```sql
BEGIN;
DO $review$ BEGIN RAISE EXCEPTION 'REVIEW_ONLY_A8_A3_EXECUTION_NOT_APPROVED'; END $review$;
DO $preflight$ BEGIN
 IF (SELECT md5(pg_get_functiondef(to_regprocedure('public.autotax_mst_permission_set_v129(text,boolean)')))) IS DISTINCT FROM '2e5b67e500b3ff1135f96f3fed07e068' THEN RAISE EXCEPTION 'unexpected v129 state'; END IF;
 IF EXISTS(SELECT 1 FROM pg_depend WHERE refclassid='pg_proc'::regclass AND refobjid=to_regprocedure('public.autotax_mst_permission_set_v129(text,boolean)') AND deptype<>'p') THEN RAISE EXCEPTION 'catalog dependents exist'; END IF;
END $preflight$;
DROP FUNCTION public.autotax_mst_permission_set_v129(text,boolean) RESTRICT;
ROLLBACK;
```
Before approved rollback stop external callers and verify exact ACL/ownership, runtime dependencies, new writes and isolated snapshot. DROP RESTRICT only restores missing-function schema, never reverses business DML or R2 deletion. No use on live or shared stage. 

## Two-session baseline design — actual fixture SQL pending
Use two independent psql sessions on same disposable clone, synthetic fixture owner authorized by A8, no network egress. Set lock_timeout and statement_timeout, verify distinct pg_backend_pid and exact server identity; authenticated JWT claim fixture verified by auth.uid(). A3 must approve fixture construction and barrier orchestration first. RED4 baseline: A reads saved whitelist, B revokes MST A via v129 and commits, A submits earlier v115 full list; record actual permission, consent and audit after commit, assert A remains revoked for fixed version. RED11 baseline: A and B independently snapshot list, A adds C, B adds D with old list, commit both; record actual allowed set; fixed version must conflict/retry or preserve both, cap-one variant must reject over-capacity. Baseline tests may expose bug but no results claimed. Distinguish old-v115 replay from direct v129 atomic single-MST calls. To prove true concurrent blocked schedules, barrier must observe lock wait across distinct sessions, not assume from sleep. Exact synthetic data, request ledger, canonical owner-first lock and legacy/direct writer strategy pending. Full E01–09/PG27 manifest not re-extracted yet. No test run, no schema activation.
