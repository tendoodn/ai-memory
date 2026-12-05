-- CC1 REVIEW-ONLY (NOT APPLIED ANYWHERE LIVE). Staging ACL repair for autotax_admin_hard_delete_v211.
-- Defect: the function trusts caller-supplied p_actor for its admin check, and staging grants EXECUTE to
-- PUBLIC/anon/authenticated (web supabase/migrations/098a_prod_admin_dependency_cutover.sql creates it with
-- no REVOKE, so PostgreSQL's default PUBLIC EXECUTE applies). Production catalog is already
-- {postgres,service_role} only; this aligns staging to production. Owner of the admin path must approve.
begin;
set local lock_timeout = '3s';
do $g$
declare f regprocedure := 'public.autotax_admin_hard_delete_v211(uuid,uuid,text,text,boolean)'::regprocedure;
begin
  if md5(pg_get_functiondef(f)) <> 'b16b8756d459269e5832b79f8322891f' then
    raise exception 'CC1_V211_PREIMAGE_MISMATCH';
  end if;
end $g$;
revoke all on function public.autotax_admin_hard_delete_v211(uuid,uuid,text,text,boolean) from public, anon, authenticated;
grant execute on function public.autotax_admin_hard_delete_v211(uuid,uuid,text,text,boolean) to service_role;
do $p$
declare f text := 'public.autotax_admin_hard_delete_v211(uuid,uuid,text,text,boolean)';
begin
  if has_function_privilege('anon', f, 'execute') or has_function_privilege('authenticated', f, 'execute')
     or not has_function_privilege('service_role', f, 'execute')
     or exists (select 1 from pg_proc p, aclexplode(p.proacl) a
                where p.oid = f::regprocedure and a.grantee = 0) then
    raise exception 'CC1_V211_POSTIMAGE_MISMATCH';
  end if;
end $p$;
commit;
