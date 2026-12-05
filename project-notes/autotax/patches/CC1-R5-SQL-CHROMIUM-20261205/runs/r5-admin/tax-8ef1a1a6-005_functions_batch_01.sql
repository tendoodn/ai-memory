-- AutoTax PG17 function restoration, batch 01/07; no customer data.
-- Revoke execute from untrusted roles until functions are reviewed and explicitly granted.
SET check_function_bodies = off;

CREATE OR REPLACE FUNCTION public.addon_add_mst_profile_v33(p_mst text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare
 u uuid:=auth.uid(); m text:=regexp_replace(coalesce(p_mst,''),'[^0-9]','','g');
 new_id bigint;
begin
 if u is null then raise exception 'authentication_required'; end if;
 if m !~ '^([0-9]{10}|[0-9]{12}|[0-9]{13})$' then raise exception 'invalid_mst'; end if;
 perform pg_advisory_xact_lock(hashtextextended(u::text,0));
 select id into new_id from public.addon_mst_assignments where user_id=u and mst=m;
 if new_id is not null then
  return jsonb_build_object('success',true,'mst',m,'already_linked',true,'allowed',false);
 end if;
 insert into public.addon_mst_assignments(user_id,mst,mst_allowed)
 values(u,m,false) returning id into new_id;
 insert into public.addon_audit_logs(actor_id,target_user_id,action,details)
 values(u,u,'mst_profile_saved_v115',jsonb_build_object('mst',m,'id',new_id,'allowed',false));
 return jsonb_build_object('success',true,'mst',m,'already_linked',false,'allowed',false);
end
$function$
;

CREATE OR REPLACE FUNCTION public.addon_admin_adjust_package_lot_v32(p_lot_id uuid, p_action text, p_reason text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare
 v_actor uuid:=auth.uid();
 v_reason text:=left(btrim(coalesce(p_reason,'')),500);
 v_lot public.addon_package_lots%rowtype;
 v_saved public.addon_package_revocations%rowtype;
 v_snapshot jsonb;
 v_user uuid;
 v_now timestamptz:=clock_timestamp();
begin
 if v_actor is null or not public.addon_is_admin() then raise exception 'admin_required'; end if;
 if p_lot_id is null or p_action is null or p_action not in ('revoke','restore') then
  raise exception 'invalid_package_action';
 end if;
 if length(v_reason)<6 then raise exception 'adjustment_reason_required'; end if;

 if p_action='revoke' then
  select user_id into v_user from public.addon_package_lots where id=p_lot_id;
  if v_user is null then raise exception 'active_package_lot_not_found'; end if;
  -- Serialize with concurrent invoice quota claims and MST usage checks.
  perform pg_advisory_xact_lock(hashtextextended(v_user::text,774219));
  perform pg_advisory_xact_lock(hashtextextended(v_user::text,0));
  select * into v_lot from public.addon_package_lots where id=p_lot_id for update;
  if not found then raise exception 'active_package_lot_not_found'; end if;
  if exists(select 1 from public.addon_package_revocations
    where lot_id=p_lot_id and restored_at is null)
  then raise exception 'already_revoked'; end if;
  insert into public.addon_package_revocations(
   lot_id,user_id,order_id,package_code,lot_snapshot,revoked_at,revoked_by,
   revoke_reason,restored_at,restored_by,restore_reason
  ) values (
   v_lot.id,v_lot.user_id,v_lot.order_id,v_lot.package_code,
   to_jsonb(v_lot),v_now,v_actor,v_reason,null,null,null
  ) on conflict(lot_id) do update set
   user_id=excluded.user_id,order_id=excluded.order_id,
   package_code=excluded.package_code,lot_snapshot=excluded.lot_snapshot,
   revoked_at=excluded.revoked_at,revoked_by=excluded.revoked_by,
   revoke_reason=excluded.revoke_reason,restored_at=null,
   restored_by=null,restore_reason=null;
  delete from public.addon_package_lots where id=v_lot.id;
  insert into public.addon_audit_logs(actor_id,target_user_id,action,details)
  values(v_actor,v_lot.user_id,'admin_package_revoked_v32',
   jsonb_build_object('lot_id',v_lot.id,'package_code',v_lot.package_code,
    'order_id',v_lot.order_id,'remaining',v_lot.remaining,
    'expires_at',v_lot.expires_at,'reason',v_reason));
  return jsonb_build_object('success',true,'action','revoke',
   'lot_id',v_lot.id,'package_code',v_lot.package_code);
 end if;

 select * into v_saved from public.addon_package_revocations
 where lot_id=p_lot_id for update;
 if not found then raise exception 'revoked_package_not_found'; end if;
 if v_saved.restored_at is not null then raise exception 'package_already_restored'; end if;
 v_snapshot:=v_saved.lot_snapshot;
 v_user:=v_saved.user_id;
 perform pg_advisory_xact_lock(hashtextextended(v_user::text,774219));
 perform pg_advisory_xact_lock(hashtextextended(v_user::text,0));
 if exists(select 1 from public.addon_package_lots where id=p_lot_id)
 then raise exception 'package_already_active'; end if;
 if v_snapshot->>'family'='mst'
  and (v_snapshot->>'expires_at')::timestamptz<=v_now
 then raise exception 'expired_mst_restore_requires_new_grant'; end if;
 insert into public.addon_package_lots(
  id,user_id,package_code,family,quantity,remaining,price_snapshot,
  starts_at,expires_at,order_id,created_at,grant_kind
 ) values (
  (v_snapshot->>'id')::uuid,(v_snapshot->>'user_id')::uuid,
  v_snapshot->>'package_code',v_snapshot->>'family',
  (v_snapshot->>'quantity')::integer,
  (v_snapshot->>'remaining')::integer,
  (v_snapshot->>'price_snapshot')::bigint,
  (v_snapshot->>'starts_at')::timestamptz,
  (v_snapshot->>'expires_at')::timestamptz,
  (v_snapshot->>'order_id')::uuid,
  (v_snapshot->>'created_at')::timestamptz,
  v_snapshot->>'grant_kind'
 );
 update public.addon_package_revocations
 set restored_at=v_now,restored_by=v_actor,restore_reason=v_reason
 where lot_id=p_lot_id;
 insert into public.addon_audit_logs(actor_id,target_user_id,action,details)
 values(v_actor,v_user,'admin_package_restored_v32',
  jsonb_build_object('lot_id',p_lot_id,'package_code',v_saved.package_code,
    'order_id',v_saved.order_id,'remaining',(v_snapshot->>'remaining')::integer,
    'expires_at',v_snapshot->>'expires_at','reason',v_reason));
 return jsonb_build_object('success',true,'action','restore',
  'lot_id',p_lot_id,'package_code',v_saved.package_code);
end $function$
;

CREATE OR REPLACE FUNCTION public.addon_admin_compensate_failed_order_v32(p_order_id uuid, p_reason text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare
 v_actor uuid:=auth.uid();
 v_reason text:=left(btrim(coalesce(p_reason,'')),500);
 v_order public.addon_orders%rowtype;
 v_product public.addon_package_catalog%rowtype;
 v_lot public.addon_package_lots%rowtype;
 v_expiry timestamptz;
 v_qty integer;
begin
 if v_actor is null or not public.addon_is_admin() then raise exception 'admin_required'; end if;
 if p_order_id is null or length(v_reason)<6 then raise exception 'adjustment_reason_required'; end if;
 select * into v_order from public.addon_orders where id=p_order_id for update;
 if not found then raise exception 'order_not_found'; end if;
 if v_order.status not in ('failed','refunded','cancelled')
 then raise exception 'only_failed_refunded_cancelled_orders_eligible'; end if;
 if v_order.package_code is null then raise exception 'legacy_order_not_eligible'; end if;
 if exists(select 1 from public.addon_audit_logs
  where action='admin_package_compensated_v32'
   and details->>'order_id'=p_order_id::text)
 then raise exception 'order_already_compensated'; end if;
 if exists(select 1 from public.addon_package_lots where order_id=p_order_id)
 then raise exception 'order_already_has_package'; end if;
 select * into v_product from public.addon_package_catalog
 where code=v_order.package_code;
 if not found then raise exception 'package_missing'; end if;
 v_qty:=coalesce(v_order.package_quantity_snapshot,v_product.quantity);
 if v_qty<1 then raise exception 'invalid_package_quantity'; end if;
 if v_product.family='mst' then
  v_expiry:=clock_timestamp()+make_interval(days=>365);
 end if;
 insert into public.addon_package_lots(
  user_id,package_code,family,quantity,remaining,price_snapshot,
  starts_at,expires_at,grant_kind
 ) values (
  v_order.user_id,v_product.code,v_product.family,v_qty,v_qty,0,
  clock_timestamp(),v_expiry,'gift'
 ) returning * into v_lot;
 insert into public.addon_audit_logs(actor_id,target_user_id,action,details)
 values(v_actor,v_order.user_id,'admin_package_compensated_v32',
  jsonb_build_object('order_id',p_order_id,'lot_id',v_lot.id,
   'package_code',v_lot.package_code,'reason',v_reason,
   'source_status',v_order.status,'quantity',v_qty,
   'expires_at',v_lot.expires_at));
 return jsonb_build_object('success',true,'package_code',v_lot.package_code,
  'lot_id',v_lot.id,'order_id',p_order_id,'quantity',v_qty,
  'expires_at',v_lot.expires_at);
end $function$
;

CREATE OR REPLACE FUNCTION public.addon_admin_create_gift(p_months integer, p_expires_at timestamp with time zone DEFAULT NULL::timestamp with time zone)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare
  v_code text;
begin
  if not public.addon_is_admin() then
    raise exception 'admin_required';
  end if;

  if p_months is null
     or p_months < 1
     or p_months > 120 then
    raise exception 'invalid_months';
  end if;

  if p_expires_at is not null
     and p_expires_at <= now() then
    raise exception 'invalid_expiry';
  end if;

  loop
    v_code := 'TENDOO-' ||
      upper(left(replace(gen_random_uuid()::text, '-', ''), 10));

    exit when not exists (
      select 1
      from public.addon_gift_codes
      where code = v_code
    );
  end loop;

  insert into public.addon_gift_codes(
    code,
    months,
    expires_at,
    created_by
  )
  values (
    v_code,
    p_months,
    p_expires_at,
    auth.uid()
  );

  insert into public.addon_audit_logs(
    actor_id,
    action,
    details
  )
  values (
    auth.uid(),
    'gift_code_created',
    jsonb_build_object(
      'code', v_code,
      'months', p_months,
      'expires_at', p_expires_at
    )
  );

  return jsonb_build_object(
    'success', true,
    'code', v_code,
    'months', p_months,
    'expires_at', p_expires_at
  );
end;
$function$
;

CREATE OR REPLACE FUNCTION public.addon_admin_create_package(p_code text, p_family text, p_name text, p_quantity integer, p_price_vnd bigint, p_description text, p_validity_days integer DEFAULT NULL::integer)
 RETURNS void
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public', 'auth'
AS $function$
begin
 if auth.uid() is null or not public.addon_is_admin() then raise exception 'admin_required'; end if;
 if p_code !~ '^[A-Z0-9_]{2,24}$' or p_family not in ('invoice','mst')
    or p_quantity is null or p_quantity<1
    or p_price_vnd is null or p_price_vnd<0
    or p_name is null or btrim(p_name)='' then
  raise exception 'invalid_package';
 end if;
 if p_family='mst' and p_validity_days is not null and p_validity_days<>365
 then raise exception 'mst_validity_fixed_365_days'; end if;
 if p_family='invoice' and p_validity_days is not null
 then raise exception 'invoice_package_has_no_expiry'; end if;
 insert into public.addon_package_catalog(
  code,family,name,quantity,price_vnd,description,validity_days)
 values(p_code,p_family,p_name,p_quantity,p_price_vnd,
  coalesce(p_description,''),
  case when p_family='mst' then 365 else null end);
 insert into public.addon_audit_logs(actor_id,action,details)
 values(auth.uid(),'package_created',
  jsonb_build_object('code',p_code,'family',p_family,
   'quantity',p_quantity,'price_vnd',p_price_vnd,
   'validity_days',case when p_family='mst' then 365 else null end));
end $function$
;

CREATE OR REPLACE FUNCTION public.addon_admin_create_package_unlock(p_package_code text, p_expires_at timestamp with time zone DEFAULT NULL::timestamp with time zone)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public', 'auth', 'extensions'
AS $function$
declare p public.addon_package_catalog%rowtype; v_code text; v_id uuid;
begin
 if not public.addon_is_admin() then raise exception 'admin_required'; end if;
 select * into p from public.addon_package_catalog where code=p_package_code and active;
 if not found then raise exception 'package_unavailable'; end if;
 if p.family='mst' and (p.validity_days is null or p.validity_days<1) then raise exception 'mst_validity_not_configured'; end if;
 loop v_code:='UNLOCK-'||upper(encode(gen_random_bytes(6),'hex'));
 exit when not exists(select 1 from public.addon_package_unlock_codes where code=v_code);
 end loop;
 insert into public.addon_package_unlock_codes(code,package_code,quantity_snapshot,validity_days_snapshot,expires_at,created_by)
 values(v_code,p.code,p.quantity,p.validity_days,p_expires_at,auth.uid()) returning id into v_id;
 insert into public.addon_audit_logs(actor_id,action,details)
 values(auth.uid(),'package_unlock_created',jsonb_build_object('unlock_id',v_id,'code',v_code,'package_code',p.code,'quantity',p.quantity,'validity_days',p.validity_days,'expires_at',p_expires_at));
 return jsonb_build_object('id',v_id,'code',v_code,'package_code',p.code,'quantity',p.quantity,'family',p.family,'expires_at',p_expires_at);
end $function$
;

CREATE OR REPLACE FUNCTION public.addon_admin_delete_custom_package(p_code text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public', 'auth'
AS $function$
declare v_package public.addon_package_catalog%rowtype;
 v_used boolean;
 v_mode text;
begin
 if auth.uid() is null or not public.addon_is_admin() then
  raise exception 'admin_required';
 end if;
 if p_code = any(array['T100','T200','T500','T1000','T5000',
                       'MST1','MST5','MST10','MST20','MST50','DATA365']) then
  raise exception 'default_package_cannot_be_deleted';
 end if;
 select * into v_package from public.addon_package_catalog
  where code=p_code for update;
 if not found then raise exception 'package_not_found'; end if;
 if v_package.archived_at is not null then return jsonb_build_object('mode','already_archived'); end if;
 select
  exists(select 1 from public.addon_orders where package_code=p_code)
  or exists(select 1 from public.addon_package_lots where package_code=p_code)
  or exists(select 1 from public.addon_package_unlock_codes where package_code=p_code)
  or exists(select 1 from public.addon_package_revocations where package_code=p_code)
  into v_used;
 if v_used then
  update public.addon_package_catalog
   set active=false,archived_at=now(),updated_at=now() where code=p_code;
  v_mode='archived';
 else
  delete from public.addon_package_catalog where code=p_code;
  v_mode='deleted';
 end if;
 insert into public.addon_audit_logs(actor_id,action,details)
  values(auth.uid(),'custom_package_removed',
   jsonb_build_object('code',p_code,'mode',v_mode,'had_history',v_used));
 return jsonb_build_object('code',p_code,'mode',v_mode,'history_preserved',v_used);
end;
$function$
;

CREATE OR REPLACE FUNCTION public.addon_admin_delete_gift(p_gift_id uuid)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare
  v_code text;
  v_used boolean;
begin
  if not public.addon_is_admin() then
    raise exception 'admin_required';
  end if;

  select code, used
  into v_code, v_used
  from public.addon_gift_codes
  where id = p_gift_id
  for update;

  if not found then
    raise exception 'gift_not_found';
  end if;

  -- FK ON DELETE SET NULL chỉ xóa liên kết gift_id.
  -- code_snapshot và subscription vẫn được bảo toàn.
  delete from public.addon_gift_codes
  where id = p_gift_id;

  insert into public.addon_audit_logs(
    actor_id,
    action,
    details
  )
  values (
    auth.uid(),
    'gift_code_deleted',
    jsonb_build_object(
      'gift_id', p_gift_id,
      'code', v_code,
      'was_used', v_used
    )
  );

  return jsonb_build_object(
    'success', true,
    'was_used', v_used
  );
end;
$function$
;

CREATE OR REPLACE FUNCTION public.addon_admin_feedback_delete(p_feedback_id uuid)
 RETURNS boolean
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
begin
 if not public.addon_is_admin() then raise exception 'admin_required'; end if;
 delete from public.addon_customer_feedback where id=p_feedback_id;
 if not found then raise exception 'feedback_not_found'; end if;
 return true;
end $function$
;

CREATE OR REPLACE FUNCTION public.addon_admin_feedback_delete_reply(p_reply_id uuid)
 RETURNS boolean
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
begin
 if not public.addon_is_admin() then raise exception 'admin_required'; end if;
 delete from public.addon_feedback_replies where id=p_reply_id;
 if not found then raise exception 'feedback_reply_not_found'; end if;
 return true;
end $function$
;

CREATE OR REPLACE FUNCTION public.addon_admin_feedback_list()
 RETURNS jsonb
 LANGUAGE plpgsql
 STABLE SECURITY DEFINER
 SET search_path TO ''
AS $function$
begin
 if not public.addon_is_admin() then raise exception 'admin_required'; end if;
 return coalesce((select jsonb_agg(jsonb_build_object(
  'id',f.id,'user_id',f.user_id,'email',u.email,
  'body',f.body,'status',f.status,'created_at',f.created_at,
  'replies',coalesce((select jsonb_agg(jsonb_build_object(
   'id',r.id,'body',r.body,'created_at',r.created_at,'expires_at',r.expires_at)
   order by r.created_at desc) from public.addon_feedback_replies r
   where r.feedback_id=f.id and r.expires_at>now()),'[]'::jsonb))
  order by f.created_at desc)
  from (select * from public.addon_customer_feedback order by created_at desc limit 300) f
  join auth.users u on u.id=f.user_id),'[]'::jsonb);
end $function$
;

CREATE OR REPLACE FUNCTION public.addon_admin_feedback_reply(p_feedback_id uuid, p_body text)
 RETURNS uuid
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare newid uuid;
begin
 if not public.addon_is_admin() then raise exception 'admin_required'; end if;
 if p_body is null or char_length(btrim(p_body))=0 or char_length(p_body)>4000
 then raise exception 'feedback_reply_invalid'; end if;
 if not exists(select 1 from public.addon_customer_feedback where id=p_feedback_id)
 then raise exception 'feedback_not_found'; end if;
 insert into public.addon_feedback_replies(feedback_id,admin_id,body)
 values(p_feedback_id,auth.uid(),btrim(p_body)) returning id into newid;
 update public.addon_customer_feedback set status='answered',updated_at=now()
 where id=p_feedback_id;
 return newid;
end $function$
;

CREATE OR REPLACE FUNCTION public.addon_admin_grant(p_user_id uuid, p_plan_code text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare
  v_start timestamptz;
  v_end timestamptz;
  v_existing timestamptz;
  v_sub_id uuid;
begin
  if not public.addon_is_admin() then
    raise exception 'admin_required';
  end if;

  if p_plan_code not in ('monthly','yearly') then
    raise exception 'invalid_paid_plan';
  end if;

  if not exists (select 1 from auth.users where id = p_user_id) then
    raise exception 'user_not_found';
  end if;

  select max(ends_at) into v_existing
  from public.addon_subscriptions
  where user_id = p_user_id
    and status = 'active'
    and ends_at > now();

  v_start := greatest(coalesce(v_existing,now()),now());

  if p_plan_code = 'monthly' then
    v_end := v_start + interval '1 month';
  else
    v_end := v_start + interval '1 year';
  end if;

  insert into public.addon_subscriptions
  (user_id,plan_code,starts_at,ends_at,source,created_by)
  values(p_user_id,p_plan_code,v_start,v_end,'admin',auth.uid())
  returning id into v_sub_id;

  insert into public.addon_audit_logs
  (actor_id,target_user_id,action,details)
  values(auth.uid(),p_user_id,'subscription_granted',
    jsonb_build_object(
      'subscription_id',v_sub_id,
      'plan_code',p_plan_code,
      'ends_at',v_end
    ));

  return jsonb_build_object(
    'success',true,
    'subscription_id',v_sub_id,
    'starts_at',v_start,
    'ends_at',v_end
  );
end;
$function$
;

CREATE OR REPLACE FUNCTION public.addon_admin_grant_package_v32(p_user_id uuid, p_package_code text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare
  v_actor uuid := auth.uid();
  v_package public.addon_package_catalog%rowtype;
  v_granted public.addon_package_lots%rowtype;
  v_expires timestamptz;
begin
  if v_actor is null or not public.addon_is_admin() then
    raise exception 'admin_required';
  end if;

  if p_user_id is null or not exists(
    select 1 from auth.users where id=p_user_id
  ) then
    raise exception 'customer_not_found';
  end if;

  if p_package_code is null or p_package_code !~ '^[A-Z0-9_]{2,24}$' then
    raise exception 'invalid_package_code';
  end if;

  select * into v_package
  from public.addon_package_catalog
  where code=p_package_code and active=true
  for share;
  if not found then raise exception 'package_unavailable'; end if;

  if v_package.family='mst' then
    if v_package.validity_days is null or v_package.validity_days not between 1 and 3650 then
      raise exception 'mst_validity_not_configured';
    end if;
    v_expires := pg_catalog.now() + pg_catalog.make_interval(days=>v_package.validity_days);
  elsif v_package.family='storage' then
    v_expires := pg_catalog.now() + pg_catalog.make_interval(days=>coalesce(v_package.validity_days,365));
  elsif v_package.family<>'invoice' then
    raise exception 'unsupported_package_family';
  end if;

  -- Admin direct grants have no charge or payment transaction.
  insert into public.addon_package_lots(
    user_id,package_code,family,quantity,remaining,
    price_snapshot,starts_at,expires_at,grant_kind
  ) values (
    p_user_id,v_package.code,v_package.family,
    v_package.quantity,v_package.quantity,0,
    pg_catalog.now(),v_expires,'gift'
  ) returning * into v_granted;

  insert into public.addon_audit_logs(
    actor_id,target_user_id,action,details
  ) values (
    v_actor,p_user_id,'admin_package_granted_v32',
    pg_catalog.jsonb_build_object(
      'lot_id',v_granted.id,
      'code',v_package.code,
      'family',v_package.family,
      'quantity',v_package.quantity,
      'starts_at',v_granted.starts_at,
      'expires_at',v_granted.expires_at
    )
  );

  return pg_catalog.jsonb_build_object(
    'success',true,
    'lot_id',v_granted.id,
    'package_code',v_package.code,
    'family',v_package.family,
    'quantity',v_package.quantity,
    'expires_at',v_granted.expires_at
  );
end $function$
;

CREATE OR REPLACE FUNCTION public.addon_admin_hide_package_history_v32(p_event_type text, p_event_id text, p_legacy boolean, p_reason text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare
 v_actor uuid:=auth.uid();
 v_reason text:=left(btrim(coalesce(p_reason,'')),500);
 v_owner uuid;
 v_code text;
 v_status text;
 v_order_id uuid;
 v_lot_id uuid;
 v_revoked boolean:=false;
 v_active boolean:=false;
 v_legacy boolean:=coalesce(p_legacy,false);
begin
 if v_actor is null or not public.addon_is_admin()
 then raise exception 'admin_required'; end if;
 if p_event_type is null or p_event_type not in ('purchase','admin_grant')
    or p_event_id is null
 then raise exception 'invalid_history_record'; end if;
 if length(v_reason)<6 then raise exception 'history_hide_reason_required'; end if;

 if p_event_type='purchase' then
  if p_event_id !~* '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
  then raise exception 'invalid_history_record'; end if;
  v_order_id:=p_event_id::uuid;
  if v_legacy then
   select o.user_id,o.plan_code,o.status
   into v_owner,v_code,v_status
   from autotax_backup_20261101.addon_orders o
   where o.id=v_order_id;
   if not found then raise exception 'history_record_not_found'; end if;
   if v_status not in ('cancelled','canceled','refunded')
   then raise exception 'active_package_must_be_revoked_first'; end if;
  else
   select o.user_id,o.package_code,o.status
   into v_owner,v_code,v_status
   from public.addon_orders o where o.id=v_order_id for update;
   if not found or v_code is null then
    raise exception 'history_record_not_found'; end if;

   -- Serialize against restoration of a revoked lot.
   select r.lot_id into v_lot_id
   from public.addon_package_revocations r
   where r.order_id=v_order_id and r.restored_at is null
   limit 1 for update;
   v_revoked:=found;

   -- Paid or compensated packages may not be hidden while usable.
   select exists(
    select 1 from public.addon_package_lots l where l.order_id=v_order_id
   ) or exists(
    select 1 from public.addon_audit_logs a
    join public.addon_package_lots l on l.id::text=a.details->>'lot_id'
    where a.action='admin_package_compensated_v32'
      and a.details->>'order_id'=v_order_id::text
   ) into v_active;
   if v_active then raise exception 'active_package_must_be_revoked_first'; end if;
   if not v_revoked and v_status not in ('cancelled','canceled','refunded')
   then raise exception 'history_not_cancelled_or_revoked'; end if;
  end if;
 else
  if v_legacy or p_event_id !~ '^[0-9]{1,19}$'
  then raise exception 'invalid_history_record'; end if;
  select a.target_user_id,
         a.details->>'package_code',
         (a.details->>'lot_id')::uuid
  into v_owner,v_code,v_lot_id
  from public.addon_audit_logs a
  where a.id=p_event_id::bigint
    and a.action in ('admin_package_granted_v32',
                     'admin_package_compensated_v32')
  for update;
  if not found or v_lot_id is null then
   raise exception 'history_record_not_found'; end if;

  select exists(
   select 1 from public.addon_package_lots l where l.id=v_lot_id
  ) into v_active;
  if v_active then raise exception 'active_package_must_be_revoked_first'; end if;
  perform 1 from public.addon_package_revocations r
    where r.lot_id=v_lot_id and r.restored_at is null
    for update;
  if not found then raise exception 'history_not_cancelled_or_revoked'; end if;
 end if;

 insert into public.addon_hidden_package_history(
  event_type,event_id,is_legacy,hidden_by,hide_reason
 ) values(p_event_type,p_event_id,v_legacy,v_actor,v_reason)
 on conflict(event_type,event_id,is_legacy) do nothing;
 if not found then raise exception 'history_already_hidden'; end if;

 insert into public.addon_audit_logs(
  actor_id,target_user_id,action,details
 ) values(
  v_actor,v_owner,'admin_package_history_hidden_v32',
  jsonb_build_object('event_type',p_event_type,
   'event_id',p_event_id,'legacy',v_legacy,'package_code',v_code,
   'order_id',v_order_id,'lot_id',v_lot_id,
   'reason',v_reason,'original_status',v_status)
 );
 return jsonb_build_object('success',true,
  'event_type',p_event_type,'event_id',p_event_id,
  'hidden',true,'financial_records_preserved',true);
end $function$
;

CREATE OR REPLACE FUNCTION public.addon_admin_list_gifts()
 RETURNS jsonb
 LANGUAGE plpgsql
 STABLE SECURITY DEFINER
 SET search_path TO ''
AS $function$
begin
  if not public.addon_is_admin() then
    raise exception 'admin_required';
  end if;

  return coalesce(
    (
      select jsonb_agg(
        to_jsonb(g)
        order by g.created_at desc
      )
      from public.addon_gift_codes g
    ),
    '[]'::jsonb
  );
end;
$function$
;

CREATE OR REPLACE FUNCTION public.addon_admin_list_logs(p_limit integer DEFAULT 50)
 RETURNS jsonb
 LANGUAGE plpgsql
 STABLE SECURITY DEFINER
 SET search_path TO 'public', 'auth'
AS $function$
begin
 if auth.uid() is null or not public.addon_is_admin() then raise exception 'admin_required'; end if;
 return coalesce((
  select jsonb_agg(jsonb_build_object(
   'id',x.id,'action',x.action,'details',x.details,
   'created_at',x.created_at,'actor_email',x.actor_email,
   'target_email',x.target_email
  ) order by x.created_at desc,x.id desc)
  from (
   select l.id,l.action,l.details,l.created_at,
    a.email as actor_email,t.email as target_email
   from public.addon_audit_logs l
   left join auth.users a on a.id=l.actor_id
   left join auth.users t on t.id=l.target_user_id
   order by l.created_at desc,l.id desc
   limit least(greatest(coalesce(p_limit,50),1),50)
  ) x
 ),'[]'::jsonb);
end $function$
;

CREATE OR REPLACE FUNCTION public.addon_admin_list_mst_assignments(p_user_id uuid DEFAULT NULL::uuid)
 RETURNS jsonb
 LANGUAGE plpgsql
 STABLE SECURITY DEFINER
 SET search_path TO ''
AS $function$
begin
 if not public.addon_is_admin() then raise exception 'admin_required'; end if;
 return coalesce((select jsonb_agg(jsonb_build_object(
  'id',a.id,'user_id',a.user_id,'email',u.email,'mst',a.mst,
  'display_name',a.display_name,'assigned_at',a.assigned_at,
  'mst_allowed',a.mst_allowed,'password_updated_at',a.password_updated_at)
  order by a.assigned_at,a.id)
  from public.addon_mst_assignments a join auth.users u on u.id=a.user_id
  where p_user_id is null or a.user_id=p_user_id),'[]'::jsonb);
end
$function$
;

CREATE OR REPLACE FUNCTION public.addon_admin_list_package_history_v32()
 RETURNS jsonb
 LANGUAGE plpgsql
 STABLE SECURITY DEFINER
 SET search_path TO 'public', 'auth'
AS $function$
declare v_history jsonb;
begin
 if auth.uid() is null or not public.addon_is_admin() then
  raise exception 'admin_required';
 end if;
 select coalesce(jsonb_agg(jsonb_build_object(
  'kind',h.kind,'email',h.email,'code',h.code,'family',h.family,
  'quantity',h.quantity,'remaining',h.remaining,'amount_vnd',h.amount_vnd,
  'grant_kind',h.grant_kind,'status',h.status,'event_at',h.event_at,
  'expires_at',h.expires_at,'reference',h.reference,'legacy',h.legacy
 ) order by h.event_at desc,h.sort_id desc),'[]'::jsonb)
 into v_history
 from (
  -- New package lots: paid purchases, gifts, unlocks and seven-day trials.
  select 'lot'::text kind,u.email,l.package_code code,l.family,
   l.quantity,l.remaining,l.price_snapshot amount_vnd,l.grant_kind,
   case when l.expires_at is not null and l.expires_at<=now() then 'expired'
        when l.family='invoice' and l.remaining=0 then 'used_up'
        else 'active' end::text status,
   l.created_at event_at,l.expires_at,o.payment_reference reference,
   false legacy,l.id::text sort_id
  from public.addon_package_lots l
  left join auth.users u on u.id=l.user_id
  left join public.addon_orders o on o.id=l.order_id

  union all
  -- Pending/failed/current orders not represented by granted lots.
  select 'order'::text,u.email,o.package_code,p.family,
   o.package_quantity_snapshot,null::integer,o.amount_vnd,
   null::text,o.status,o.created_at,null::timestamptz,
   o.payment_reference,false,o.id::text
  from public.addon_orders o
  left join auth.users u on u.id=o.user_id
  left join public.addon_package_catalog p on p.code=o.package_code
  where not exists(
   select 1 from public.addon_package_lots l where l.order_id=o.id
  )

  union all
  -- Archived pre-V3.2 billing orders remain visible as history only.
  select 'legacy_order'::text,u.email,o.plan_code,'legacy'::text,
   null::integer,null::integer,o.amount_vnd,null::text,o.status,
   o.created_at,null::timestamptz,o.payment_reference,true,o.id::text
  from autotax_backup_20261101.addon_orders o
  left join auth.users u on u.id=o.user_id

  union all
  -- Archived monthly/yearly subscriptions (historical; never reactivated).
  select 'legacy_subscription'::text,u.email,s.plan_code,'legacy'::text,
   null::integer,null::integer,null::bigint,s.source,s.status,
   s.created_at,s.ends_at,null::text,true,s.id::text
  from autotax_backup_20261101.addon_subscriptions s
  left join auth.users u on u.id=s.user_id
 ) h;
 return v_history;
end $function$
;

CREATE OR REPLACE FUNCTION public.addon_admin_list_package_unlocks()
 RETURNS jsonb
 LANGUAGE plpgsql
 STABLE SECURITY DEFINER
 SET search_path TO 'public', 'auth'
AS $function$
begin
 if not public.addon_is_admin() then raise exception 'admin_required'; end if;
 return coalesce((select jsonb_agg(jsonb_build_object('id',u.id,'code',u.code,'package_code',u.package_code,'quantity',u.quantity_snapshot,'validity_days',u.validity_days_snapshot,'expires_at',u.expires_at,'active',u.active,'redeemed_by',u.redeemed_by,'redeemed_at',u.redeemed_at,'created_at',u.created_at) order by u.created_at desc) from public.addon_package_unlock_codes u),'[]'::jsonb);
end $function$
;

CREATE OR REPLACE FUNCTION public.addon_admin_list_packages()
 RETURNS jsonb
 LANGUAGE plpgsql
 STABLE SECURITY DEFINER
 SET search_path TO 'public', 'auth'
AS $function$
begin
 if auth.uid() is null or not public.addon_is_admin() then raise exception 'admin_required'; end if;
 return coalesce((
  select jsonb_agg(jsonb_build_object(
   'code',p.code,'family',p.family,'name',p.name,'quantity',p.quantity,
   'price_vnd',p.price_vnd,'description',p.description,'active',p.active,
   'validity_days',p.validity_days,'is_custom',
     p.code <> all(array['T100','T200','T500','T1000','T5000',
                        'MST1','MST5','MST10','MST20','MST50'])
  ) order by
   case p.code
    when 'T100' then 1 when 'T200' then 2 when 'T500' then 3
    when 'T1000' then 4 when 'T5000' then 5
    when 'MST1' then 6 when 'MST5' then 7 when 'MST10' then 8
    when 'MST20' then 9 when 'MST50' then 10 else 100 end,
   p.created_at, p.code)
  from public.addon_package_catalog p where p.archived_at is null
 ),'[]'::jsonb);
end;
$function$
;

CREATE OR REPLACE FUNCTION public.addon_admin_list_users(p_search text DEFAULT ''::text)
 RETURNS jsonb
 LANGUAGE plpgsql
 STABLE SECURITY DEFINER
 SET search_path TO ''
AS $function$
DECLARE v_result jsonb;
BEGIN
  IF NOT public.addon_is_admin() THEN RAISE EXCEPTION 'admin_required'; END IF;

  SELECT COALESCE(jsonb_agg(row_to_json(x)), '[]'::jsonb) INTO v_result
  FROM (
    SELECT
      u.id AS user_id,
      u.email,
      COALESCE(
        jsonb_agg(
          jsonb_build_object(
            'id', s.id,
            'plan_code', s.plan_code,
            'plan_name', p.name,
            'status', s.status,
            'source', s.source,
            'starts_at', s.starts_at,
            'ends_at', s.ends_at,
            'created_at', s.created_at,
            'provider_event_id', pay.provider_event_id,
            'bank_reference', pay.bank_reference,
            'payment_reference', pay.payment_reference
          ) ORDER BY s.created_at DESC
        ) FILTER (WHERE s.id IS NOT NULL),
        '[]'::jsonb
      ) AS subscriptions,
      MAX(s.ends_at) FILTER (
        WHERE s.status = 'active' AND s.ends_at > pg_catalog.now()
      ) AS latest_active_until,
      COALESCE(
        bool_or(
          s.status = 'active'
          AND s.starts_at <= pg_catalog.now()
          AND s.ends_at > pg_catalog.now()
        ),
        false
      ) AS active_now
    FROM auth.users u
    LEFT JOIN public.addon_subscriptions s ON s.user_id = u.id
    LEFT JOIN public.addon_plans p ON p.code = s.plan_code
    LEFT JOIN LATERAL (
      SELECT
        pe.provider_event_id,
        pe.payload ->> 'referenceCode' AS bank_reference,
        o.payment_reference
      FROM public.addon_orders o
      LEFT JOIN public.addon_payment_events pe
        ON pe.order_id = o.id AND pe.provider = 'sepay'
      WHERE o.id = s.order_id
      ORDER BY pe.created_at DESC NULLS LAST
      LIMIT 1
    ) pay ON true
    WHERE COALESCE(p_search, '') = ''
       OR u.email ILIKE '%' || p_search || '%'
    GROUP BY u.id, u.email
    ORDER BY MAX(s.created_at) DESC NULLS LAST, u.created_at DESC
    LIMIT 500
  ) x;

  RETURN v_result;
END;
$function$
;

REVOKE ALL ON ALL FUNCTIONS IN SCHEMA public FROM PUBLIC, anon, authenticated;
