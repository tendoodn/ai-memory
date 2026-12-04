-- Target: production. Reviewed execution only. No user data backfill.

begin;

set local lock_timeout = '5s';

do $trial_guard$
begin
 if md5(pg_get_functiondef(to_regprocedure('public.addon_start_dual_trial()'))) is distinct from 'f0640cc09f925b029db396c40719de6e' then
  raise exception 'Unexpected Trial definition: public.addon_start_dual_trial()';
 end if;
 if md5(pg_get_functiondef(to_regprocedure('autotax_private.auto_dual_trial_v121(uuid,text)'))) is distinct from '40ddc0f9801905a1fa617d7e22b346cb' then
  raise exception 'Unexpected Trial definition: autotax_private.auto_dual_trial_v121(uuid,text)';
 end if;
end
$trial_guard$;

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

CREATE OR REPLACE FUNCTION autotax_private.auto_dual_trial_v121(u uuid, e text)
 RETURNS boolean
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare expiry timestamptz:=now()+interval '7 days';
begin
 e:=lower(btrim(e));
 if u is null or e is null or e='' then return false;end if;
 perform pg_advisory_xact_lock(hashtextextended('trial-email:'||e,20));
 perform pg_advisory_xact_lock(hashtextextended(u::text,0));
 if exists(select 1 from public.addon_admins where user_id=u)
 or exists(select 1 from public.addon_trial_email_registry where email_normalized=e or first_user_id=u)
 or exists(select 1 from public.addon_trial_claims where email_normalized=e or user_id=u)
 or exists(select 1 from public.addon_package_lots where user_id=u)
 or exists(select 1 from public.addon_package_revocations where user_id=u)
 or exists(select 1 from public.addon_subscriptions where user_id=u)
 then return false;end if;
 if not exists(select 1 from public.addon_package_catalog where code='MST1' and family='mst')
 or not exists(select 1 from public.addon_package_catalog where code='T100' and family='invoice') then return false;end if;
 insert into public.addon_trial_email_registry(email_normalized,first_user_id) values(e,u);
 insert into public.addon_package_lots(user_id,package_code,family,quantity,remaining,price_snapshot,starts_at,expires_at,grant_kind)
 values(u,'MST1','mst',1,1,0,now(),expiry,'trial'),(u,'T100','invoice',100,100,0,now(),expiry,'trial');
 insert into public.addon_usage_modes(user_id,mode) values(u,'mst') on conflict(user_id) do nothing;
 insert into public.addon_audit_logs(actor_id,target_user_id,action,details) values(u,u,'trial_dual_auto_started_v121',jsonb_build_object('mst_limit',1,'invoice_limit',100,'expires_at',expiry));
 return true;
end $function$;

do $trial_guard$
begin
 if md5(pg_get_functiondef(to_regprocedure('public.addon_start_dual_trial()'))) is distinct from 'e5388b8dedd16a22bc2d6b60025ae594' then
  raise exception 'Unexpected Trial definition: public.addon_start_dual_trial()';
 end if;
 if md5(pg_get_functiondef(to_regprocedure('autotax_private.auto_dual_trial_v121(uuid,text)'))) is distinct from '1a761ab80c4de74d09edd95520d58f0f' then
  raise exception 'Unexpected Trial definition: autotax_private.auto_dual_trial_v121(uuid,text)';
 end if;
end
$trial_guard$;

commit;
