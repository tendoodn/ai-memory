-- REVIEW ONLY: no live execution authorized. Run on disposable PostgreSQL 17 first.
begin;
set local lock_timeout='5s';
set local statement_timeout='90s';
do $a4_guard$
begin
if to_regprocedure('public.autotax_mst_permission_set_v129(text,boolean)') is not null then raise exception 'v129 already present'; end if;
if md5(pg_get_functiondef(to_regprocedure('public.addon_set_allowed_msts_v115(text[])'))) is distinct from '79064d854be853014410909be15e10ca' then raise exception 'A4 fingerprint mismatch: public.addon_set_allowed_msts_v115(text[])'; end if;
if md5(pg_get_functiondef(to_regprocedure('public.autotax_share_authorized_v1(text)'))) is distinct from 'd7fa3499a3826c07f88a1d480be7e392' then raise exception 'A4 fingerprint mismatch: public.autotax_share_authorized_v1(text)'; end if;
if md5(pg_get_functiondef(to_regprocedure('public.autotax_mst_consent_decide_v128(text,boolean)'))) is distinct from 'fd05b5018fb98cb405320f762ad9d1e8' then raise exception 'A4 fingerprint mismatch: public.autotax_mst_consent_decide_v128(text,boolean)'; end if;
if not exists(select from pg_class where oid='public.autotax_mst_consent_v128'::regclass and relrowsecurity) then raise exception 'Consent prerequisite missing'; end if;
end
$a4_guard$;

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

revoke all on function public.autotax_mst_permission_set_v129(text,boolean) from public,anon;
grant execute on function public.autotax_mst_permission_set_v129(text,boolean) to authenticated,service_role;
do $a4_guard$
begin
if md5(pg_get_functiondef(to_regprocedure('public.autotax_mst_permission_set_v129(text,boolean)'))) is distinct from '2e5b67e500b3ff1135f96f3fed07e068' then raise exception 'A4 fingerprint mismatch: public.autotax_mst_permission_set_v129(text,boolean)'; end if;
end
$a4_guard$;

notify pgrst, 'reload schema';
commit;
