-- CC1 PROPOSAL (TEST-NO-GO), STAGING ONLY: align Trial eligibility with production.
-- Drift: staging refuses a second Trial only by email; production also refuses when the account already has a
-- Trial registry row (first_user_id) or a Trial claim under any email. The single condition is copied verbatim
-- from trial/production/forward.sql. Everything else in the staging body is unchanged (exact pg_get_functiondef).
-- Apply after trial/staging/forward.sql. Grants are preserved by CREATE OR REPLACE.
begin;
set local lock_timeout = '5s';
do $cc1_preimage$
begin
  if md5(pg_get_functiondef(to_regprocedure('public.addon_start_dual_trial()'))) is distinct from '3d10432018228ecd91d798f385d18214' then
    raise exception 'CC1 09 preimage: unexpected public.addon_start_dual_trial() definition';
  end if;
end
$cc1_preimage$;
CREATE OR REPLACE FUNCTION public.addon_start_dual_trial()
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare u uuid:=auth.uid(); e text; v_mode text; expired timestamptz:=now()+interval '7 days';
begin
 if u is null then raise exception 'authentication_required'; end if;
 select lower(btrim(email)) into e from auth.users where id=u;
 if e is null or e='' then raise exception 'email_required'; end if;
 perform pg_advisory_xact_lock(hashtextextended('trial-email:'||e,20));
 perform pg_advisory_xact_lock(hashtextextended(u::text,0));
 if exists(select 1 from public.addon_trial_email_registry where email_normalized=e or first_user_id=u) or exists(select 1 from public.addon_trial_claims where email_normalized=e or user_id=u)
 then raise exception 'trial_email_already_used'; end if;
 if exists(select 1 from public.addon_package_lots where user_id=u)
 or exists(select 1 from public.addon_package_revocations where user_id=u)
 then raise exception 'existing_package_account_not_eligible_for_trial'; end if;
 if not exists(select 1 from public.addon_package_catalog where code='MST1' and family='mst')
 or not exists(select 1 from public.addon_package_catalog where code='T100' and family='invoice')
 then raise exception 'trial_catalog_package_missing'; end if;
 insert into public.addon_trial_email_registry(email_normalized,first_user_id) values(e,u);
 insert into public.addon_package_lots
  (user_id,package_code,family,quantity,remaining,price_snapshot,starts_at,expires_at,grant_kind)
 values (u,'MST1','mst',1,1,0,now(),expired,'trial'),
        (u,'T100','invoice',100,100,0,now(),expired,'trial');
 insert into public.addon_usage_modes(user_id,mode) values(u,'mst')
 on conflict(user_id) do nothing;
 insert into public.addon_audit_logs(actor_id,target_user_id,action,details)
 values(u,u,'trial_dual_started_v113',jsonb_build_object('mst_limit',1,'invoice_limit',100,'expires_at',expired));
 select mode into strict v_mode from public.addon_usage_modes where user_id=u;
 return jsonb_build_object('success',true,'mst_limit',1,'invoice_limit',100,
  'expires_at',expired,'days',7,'mode',v_mode);
end
$function$;
do $cc1_postimage$
begin
  if md5(pg_get_functiondef(to_regprocedure('public.addon_start_dual_trial()'))) is distinct from 'e5388b8dedd16a22bc2d6b60025ae594' then
    raise exception 'CC1 09 postimage: unexpected public.addon_start_dual_trial() definition';
  end if;
end
$cc1_postimage$;
notify pgrst, 'reload schema';
commit;
