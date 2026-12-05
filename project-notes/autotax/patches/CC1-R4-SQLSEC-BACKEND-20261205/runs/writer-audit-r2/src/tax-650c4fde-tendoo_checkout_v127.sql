-- AutoTax production checkout SQL fix, captured from lggtdlxztweyyzdcjkbg on 2026-11-18.
-- Root error: 42883 for qualified SQL special forms
-- pg_catalog.nullif / coalesce / greatest / least.
-- v126 carries a server-only request-header compatibility dispatcher to v127
-- while preserving authenticated authorization and license/account checks.
-- This is a source-of-truth snapshot; applied to production already.
BEGIN;

CREATE OR REPLACE FUNCTION public.autotax_tendoo_checkout_v126(p_mst text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
DECLARE v_autotax_headers jsonb;v_autotax_coupon text;v_autotax_replace text;v_uid uuid:=auth.uid();v_mode text;
 v_amount integer;v_code text;v_acct text;v_holder text;
 v_order uuid;v_ref text;v_bankhash text;v_expires timestamptz;
BEGIN
 -- Compatibility dispatcher for cached v126 RPC route; authorization stays
 -- inside v127 based on auth.uid(), account/MST and server-side coupons.
 IF pg_catalog.current_setting('request.headers',true) IS NOT NULL THEN
  BEGIN
   v_autotax_headers := pg_catalog.current_setting('request.headers',true)::jsonb;
  EXCEPTION WHEN others THEN
   v_autotax_headers := '{}'::jsonb;
  END;
  IF v_autotax_headers->>'x-autotax-checkout-fallback'='v127' THEN
   v_autotax_coupon:=NULLIF(pg_catalog.btrim(v_autotax_headers->>'x-autotax-coupon-code'),'');
   v_autotax_replace:=NULLIF(pg_catalog.btrim(v_autotax_headers->>'x-autotax-replace-order-id'),'');
   IF v_autotax_replace IS NOT NULL AND v_autotax_replace !~ '^[0-9a-fA-F-]{36}$' THEN
    RAISE EXCEPTION 'old_order_not_replaceable';
   END IF;
   RETURN public.autotax_tendoo_checkout_v127(p_mst,v_autotax_coupon,v_autotax_replace::uuid);
  END IF;
 END IF;
 IF v_uid IS NULL OR p_mst IS NULL OR
  p_mst !~ '^([0-9]{10}|[0-9]{12}|[0-9]{13})$'
 THEN RAISE EXCEPTION 'invalid_checkout_scope'; END IF;
 SELECT mode INTO v_mode FROM public.addon_usage_modes WHERE user_id=v_uid;
 IF v_mode IS DISTINCT FROM 'mst' THEN RAISE EXCEPTION 'mst_mode_required'; END IF;
 IF NOT EXISTS(SELECT 1 FROM public.addon_mst_assignments m
  WHERE m.user_id=v_uid AND m.mst=p_mst)
 THEN RAISE EXCEPTION 'mst_not_authorized'; END IF;
 -- Snapshot the current allowed price; later admin edits cannot change it.
 SELECT price_vnd INTO v_amount FROM public.autotax_tendoo_plans_v125
  WHERE code='TENDOO365' AND active IS TRUE
    AND validity_days=365 AND feature='tendoo_import_stock'
    AND price_vnd BETWEEN 1000 AND 100000000 FOR SHARE;
 IF NOT FOUND THEN RAISE EXCEPTION 'tendoo_sale_not_ready'; END IF;
 -- Only NEW v200 bank schema is supported, never old bank credentials.
 -- A missing private table/key will fail closed; no empty/fake QR.
 SELECT bank_code,account_number,account_name
  INTO v_code,v_acct,v_holder
 FROM autotax_private.sepay_channel_v200
 WHERE id=1 AND enabled IS TRUE FOR SHARE;
 IF NOT FOUND OR v_acct IS NULL OR v_code IS NULL OR v_holder IS NULL
 THEN RAISE EXCEPTION 'sepay_channel_disabled'; END IF;
 -- Limit abandoned QR creation without using any browser-supplied timers.
 IF (SELECT pg_catalog.count(*) FROM public.autotax_tendoo_orders_v125
   WHERE user_id=v_uid AND mst=p_mst AND status='pending'
     AND qr_expires_at>pg_catalog.now()) >= 3
 THEN RAISE EXCEPTION 'too_many_pending_tendoo_orders'; END IF;
 v_bankhash:=pg_catalog.encode(extensions.digest(v_acct,'sha256'),'hex');
 v_expires:=pg_catalog.now()+interval '10 minutes';
 LOOP
  v_ref:='TDO'||pg_catalog.upper(pg_catalog.encode(extensions.gen_random_bytes(7),'hex'));
  EXIT WHEN NOT EXISTS(SELECT 1 FROM public.autotax_tendoo_orders_v125
   WHERE payment_reference=v_ref);
 END LOOP;
 INSERT INTO public.autotax_tendoo_orders_v125(
  user_id,mst,package_code,amount_vnd,currency,status,payment_reference,
  provider,expected_bank_sha256,qr_expires_at
 ) VALUES(v_uid,p_mst,'TENDOO365',v_amount,'VND','pending',v_ref,
   'sepay',v_bankhash,v_expires) RETURNING id INTO v_order;
 RETURN pg_catalog.jsonb_build_object('success',true,
  'order_id',v_order,'mst',p_mst,'package_code','TENDOO365',
  'amount_vnd',v_amount,'validity_days',365,
  'payment',pg_catalog.jsonb_build_object(
   'bank_code',v_code,'bank_account',v_acct,'account_name',v_holder,
   'transfer_content',v_ref,'amount_vnd',v_amount,'expires_at',v_expires));
END;
$function$;

CREATE OR REPLACE FUNCTION public.autotax_tendoo_checkout_v127(p_mst text, p_coupon_code text DEFAULT NULL::text, p_replace_order_id uuid DEFAULT NULL::uuid)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
DECLARE
 v_uid uuid:=auth.uid();v_mode text;
 v_original integer;v_amount integer;v_discount bigint:=0;
 v_code text:=NULLIF(pg_catalog.upper(pg_catalog.btrim(COALESCE(p_coupon_code,''))),'');
 v_coupon public.autotax_discount_coupons_v119%rowtype;
 v_used bigint;v_bank_code text;v_account text;v_holder text;v_bankhash text;
 v_order uuid;v_reference text;v_exp timestamptz;
 v_old public.autotax_tendoo_orders_v125%rowtype;
 v_last timestamptz;v_start timestamptz;v_end timestamptz;
 v_redemption uuid;v_grant uuid;
BEGIN
 IF v_uid IS NULL OR p_mst IS NULL OR p_mst !~ '^([0-9]{10}|[0-9]{12}|[0-9]{13})$'
 THEN RAISE EXCEPTION 'invalid_checkout_scope'; END IF;
 SELECT mode INTO v_mode FROM public.addon_usage_modes WHERE user_id=v_uid;
 IF v_mode IS DISTINCT FROM 'mst' THEN RAISE EXCEPTION 'mst_mode_required'; END IF;
 IF NOT EXISTS(SELECT 1 FROM public.addon_mst_assignments m
   WHERE m.user_id=v_uid AND m.mst=p_mst) THEN RAISE EXCEPTION 'mst_not_authorized'; END IF;
 PERFORM pg_catalog.pg_advisory_xact_lock(pg_catalog.hashtextextended(v_uid::text||':'||p_mst,0));
 SELECT price_vnd INTO v_original FROM public.autotax_tendoo_plans_v125
  WHERE code='TENDOO365' AND active IS TRUE AND validity_days=365
   AND feature='tendoo_import_stock' AND price_vnd BETWEEN 1000 AND 100000000
  FOR SHARE;
 IF NOT FOUND THEN RAISE EXCEPTION 'tendoo_sale_not_ready'; END IF;
 v_amount:=v_original;
 IF v_code IS NOT NULL THEN
  IF v_code !~ '^[A-Z0-9_-]{3,32}$' THEN RAISE EXCEPTION 'coupon_invalid_or_expired'; END IF;
  SELECT * INTO v_coupon FROM public.autotax_discount_coupons_v119
   WHERE code=v_code FOR UPDATE;
  IF NOT FOUND OR v_coupon.active IS NOT TRUE OR
    v_coupon.valid_from>pg_catalog.now() OR
    (v_coupon.valid_until IS NOT NULL AND v_coupon.valid_until<=pg_catalog.now())
   THEN RAISE EXCEPTION 'coupon_invalid_or_expired'; END IF;
  v_used:=(SELECT pg_catalog.count(*) FROM public.addon_orders a
    WHERE a.coupon_code=v_code AND (a.status='paid' OR
       (a.status='pending' AND a.qr_expires_at>pg_catalog.now())))+
   (SELECT pg_catalog.count(*) FROM public.autotax_tendoo_orders_v125 t
    WHERE t.coupon_code=v_code AND t.id IS DISTINCT FROM p_replace_order_id AND
       (t.status='paid' OR (t.status='pending' AND t.qr_expires_at>pg_catalog.now())))+
   (SELECT pg_catalog.count(*) FROM public.autotax_tendoo_coupon_redemptions_v127 c
    WHERE c.coupon_code=v_code);
  IF v_coupon.max_redemptions IS NOT NULL AND v_used>=v_coupon.max_redemptions
   THEN RAISE EXCEPTION 'coupon_limit_reached'; END IF;
  v_discount:=CASE WHEN v_coupon.discount_type='percent'
   THEN pg_catalog.floor(v_original::numeric*v_coupon.discount_value/100)::bigint
   ELSE v_coupon.discount_value END;
  IF v_discount<=0 THEN RAISE EXCEPTION 'coupon_amount_not_eligible'; END IF;
  v_amount:=GREATEST(0,v_original-v_discount);
  IF v_amount>0 AND v_amount<1000 THEN RAISE EXCEPTION 'coupon_amount_not_eligible'; END IF;
 END IF;
 IF p_replace_order_id IS NOT NULL THEN
  SELECT * INTO v_old FROM public.autotax_tendoo_orders_v125
   WHERE id=p_replace_order_id AND user_id=v_uid AND mst=p_mst FOR UPDATE;
  IF NOT FOUND OR v_old.status<>'pending' OR v_old.qr_expires_at<=pg_catalog.now()
   THEN RAISE EXCEPTION 'old_order_not_replaceable'; END IF;
  UPDATE public.autotax_tendoo_orders_v125 SET status='cancelled' WHERE id=v_old.id;
 END IF;
 IF v_amount=0 THEN
  INSERT INTO public.autotax_tendoo_coupon_redemptions_v127(
    user_id,mst,coupon_code,original_amount_vnd,discount_amount_vnd)
   VALUES(v_uid,p_mst,v_code,v_original,v_original)
   ON CONFLICT (user_id,mst,coupon_code) DO NOTHING RETURNING id INTO v_redemption;
  IF v_redemption IS NULL THEN RAISE EXCEPTION 'coupon_already_redeemed_for_mst'; END IF;
  SELECT pg_catalog.max(ends_at) INTO v_last FROM public.autotax_tendoo_entitlements_v125
   WHERE user_id=v_uid AND mst=p_mst AND package_code='TENDOO365'
    AND status='active' AND ends_at>pg_catalog.now();
  v_start:=GREATEST(pg_catalog.now(),COALESCE(v_last,pg_catalog.now()));
  v_end:=v_start+INTERVAL '365 days';
  INSERT INTO public.autotax_tendoo_entitlements_v125(
   user_id,mst,package_code,starts_at,ends_at,status,issued_by,paid_order_id)
   VALUES(v_uid,p_mst,'TENDOO365',v_start,v_end,'active','coupon',NULL)
   RETURNING id INTO v_grant;
  UPDATE public.autotax_tendoo_coupon_redemptions_v127 SET entitlement_id=v_grant
   WHERE id=v_redemption;
  INSERT INTO public.addon_audit_logs(actor_id,target_user_id,action,details)
   VALUES(v_uid,v_uid,'tendoo365_coupon_auto_activated_v127',
    pg_catalog.jsonb_build_object('redemption_id',v_redemption,'mst',p_mst,
      'coupon_code',v_code,'original_amount_vnd',v_original,
      'discount_amount_vnd',v_original,'entitlement_id',v_grant,'expires_at',v_end));
  RETURN pg_catalog.jsonb_build_object('success',true,'mst',p_mst,'package_code','TENDOO365',
   'auto_activated',true,'amount_vnd',0,'original_amount_vnd',v_original,
   'discount_amount_vnd',v_original,'coupon_code',v_code,
   'entitlement_id',v_grant,'expires_at',v_end,'validity_days',365);
 END IF;
 SELECT bank_code,account_number,account_name
  INTO v_bank_code,v_account,v_holder FROM autotax_private.sepay_channel_v200
  WHERE id=1 AND enabled IS TRUE FOR SHARE;
 IF NOT FOUND OR v_account IS NULL OR v_bank_code IS NULL OR v_holder IS NULL
  THEN RAISE EXCEPTION 'sepay_channel_disabled'; END IF;
 IF (SELECT pg_catalog.count(*) FROM public.autotax_tendoo_orders_v125
   WHERE user_id=v_uid AND mst=p_mst AND status='pending'
    AND qr_expires_at>pg_catalog.now())>=3
  THEN RAISE EXCEPTION 'too_many_pending_tendoo_orders'; END IF;
 v_bankhash:=pg_catalog.encode(extensions.digest(v_account,'sha256'),'hex');
 v_exp:=pg_catalog.now()+INTERVAL '10 minutes';
 LOOP
  v_reference:='TDO'||pg_catalog.upper(pg_catalog.encode(extensions.gen_random_bytes(7),'hex'));
  EXIT WHEN NOT EXISTS(SELECT 1 FROM public.autotax_tendoo_orders_v125
   WHERE payment_reference=v_reference);
 END LOOP;
 INSERT INTO public.autotax_tendoo_orders_v125(
  user_id,mst,package_code,amount_vnd,currency,status,payment_reference,
  provider,expected_bank_sha256,qr_expires_at,coupon_code,
  original_amount_vnd,discount_amount_vnd)
 VALUES(v_uid,p_mst,'TENDOO365',v_amount,'VND','pending',v_reference,
  'sepay',v_bankhash,v_exp,v_code,v_original,
  LEAST(v_original,v_discount)::integer)
 RETURNING id INTO v_order;
 RETURN pg_catalog.jsonb_build_object('success',true,
  'order_id',v_order,'mst',p_mst,'package_code','TENDOO365','amount_vnd',v_amount,
  'original_amount_vnd',v_original,'discount_amount_vnd',v_original-v_amount,
  'coupon_code',v_code,'validity_days',365,
  'payment',pg_catalog.jsonb_build_object(
   'bank_code',v_bank_code,'bank_account',v_account,'account_name',v_holder,
   'transfer_content',v_reference,'amount_vnd',v_amount,'expires_at',v_exp));
END;
$function$;

REVOKE EXECUTE ON FUNCTION public.autotax_tendoo_checkout_v126(text) FROM PUBLIC,anon;
GRANT EXECUTE ON FUNCTION public.autotax_tendoo_checkout_v126(text) TO authenticated;
REVOKE EXECUTE ON FUNCTION public.autotax_tendoo_checkout_v127(text,text,uuid) FROM PUBLIC,anon;
GRANT EXECUTE ON FUNCTION public.autotax_tendoo_checkout_v127(text,text,uuid) TO authenticated;
COMMIT;
