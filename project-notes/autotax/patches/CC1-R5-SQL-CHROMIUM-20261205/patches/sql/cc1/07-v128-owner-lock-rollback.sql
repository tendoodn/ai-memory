-- REVIEW ONLY: no live execution authorized. Run on disposable PostgreSQL 17 first.
begin;
set local lock_timeout='5s';
set local statement_timeout='90s';
do $a4_guard$
begin
if pg_get_functiondef(to_regprocedure('public.autotax_mst_consent_decide_v128(text,boolean)')) is distinct from 'CREATE OR REPLACE FUNCTION public.autotax_mst_consent_decide_v128(p_mst text, p_grant boolean)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''''
AS $function$
declare
 u uuid:=auth.uid(); m text:=regexp_replace(coalesce(p_mst,''''),''[^0-9]'','''',''g'');
 v_grant jsonb;v_allowed boolean;v_existing boolean;v_current text[];
begin
 if u is null then raise exception ''authentication_required'';end if;
 if m !~ ''^(?:[0-9]{10}|[0-9]{12}|[0-9]{13})$'' or p_grant is null
 then raise exception ''invalid_mst_or_choice'';end if;
 perform pg_advisory_xact_lock(hashtextextended(''consent-mst:''||u::text||'':''||m,0));
 -- Match v129 lock order; serialize the allow-list read before invoking v115.
 perform pg_advisory_xact_lock(hashtextextended(u::text,0));
 select exists(select 1 from public.addon_mst_assignments
   where user_id=u and mst=m and mst_allowed=true)
    or public.autotax_share_authorized_v1(m)
 into v_allowed;
 if v_allowed then return jsonb_build_object(''mst'',m,''allowed'',true,''already_allowed'',true);end if;
 select exists(select 1 from public.autotax_mst_consent_v128 where user_id=u and mst=m) into v_existing;
 if v_existing then return public.autotax_mst_consent_status_v128(m);end if;
 if p_grant then
   -- Do not consume the consent forever before the actual MST grant has
   -- succeeded. This RPC respects per-account capacity and trial registry,
   -- independent of the user''s current invoice/MST mode.
   insert into public.addon_mst_assignments(user_id,mst,mst_allowed)
   values(u,m,false) on conflict(user_id,mst) do nothing;
   select coalesce(array_agg(a.mst order by a.mst),array[]::text[])
   into v_current from public.addon_mst_assignments a
   where a.user_id=u and a.mst_allowed;
   v_grant:=public.addon_set_allowed_msts_v115(v_current||array[m]);
   if (v_grant->>''success'')::boolean is distinct from true then
     raise exception ''mst_grant_failed'';
   end if;
 end if;
 insert into public.autotax_mst_consent_v128(user_id,mst,choice) values(u,m,p_grant);
 return jsonb_build_object(''mst'',m,''allowed'',p_grant,''asked'',true,''choice'',p_grant);
end $function$
' then raise exception 'v128 postimage not verified; do not overwrite'; end if;
end
$a4_guard$;
CREATE OR REPLACE FUNCTION public.autotax_mst_consent_decide_v128(p_mst text, p_grant boolean)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare
 u uuid:=auth.uid(); m text:=regexp_replace(coalesce(p_mst,''),'[^0-9]','','g');
 v_grant jsonb;v_allowed boolean;v_existing boolean;v_current text[];
begin
 if u is null then raise exception 'authentication_required';end if;
 if m !~ '^(?:[0-9]{10}|[0-9]{12}|[0-9]{13})$' or p_grant is null
 then raise exception 'invalid_mst_or_choice';end if;
 perform pg_advisory_xact_lock(hashtextextended('consent-mst:'||u::text||':'||m,0));
 select exists(select 1 from public.addon_mst_assignments
   where user_id=u and mst=m and mst_allowed=true)
    or public.autotax_share_authorized_v1(m)
 into v_allowed;
 if v_allowed then return jsonb_build_object('mst',m,'allowed',true,'already_allowed',true);end if;
 select exists(select 1 from public.autotax_mst_consent_v128 where user_id=u and mst=m) into v_existing;
 if v_existing then return public.autotax_mst_consent_status_v128(m);end if;
 if p_grant then
   -- Do not consume the consent forever before the actual MST grant has
   -- succeeded. This RPC respects per-account capacity and trial registry,
   -- independent of the user's current invoice/MST mode.
   insert into public.addon_mst_assignments(user_id,mst,mst_allowed)
   values(u,m,false) on conflict(user_id,mst) do nothing;
   select coalesce(array_agg(a.mst order by a.mst),array[]::text[])
   into v_current from public.addon_mst_assignments a
   where a.user_id=u and a.mst_allowed;
   v_grant:=public.addon_set_allowed_msts_v115(v_current||array[m]);
   if (v_grant->>'success')::boolean is distinct from true then
     raise exception 'mst_grant_failed';
   end if;
 end if;
 insert into public.autotax_mst_consent_v128(user_id,mst,choice) values(u,m,p_grant);
 return jsonb_build_object('mst',m,'allowed',p_grant,'asked',true,'choice',p_grant);
end $function$;

notify pgrst, 'reload schema';
commit;
