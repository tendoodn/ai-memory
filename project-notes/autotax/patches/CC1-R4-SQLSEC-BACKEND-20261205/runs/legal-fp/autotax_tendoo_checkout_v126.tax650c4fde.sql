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
$function$
