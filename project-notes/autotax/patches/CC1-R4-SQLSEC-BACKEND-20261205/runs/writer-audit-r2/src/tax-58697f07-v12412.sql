-- AutoTax 1.2.30.4.12 | expire SePay QR orders after 10 minutes.
-- The order remains for reconciliation/history, but no package entitlement is created.
-- Applied to staging vzunqerkttcctnxzmfot then production lggtdlxztweyyzdcjkbg.
CREATE OR REPLACE FUNCTION public.autotax_cancel_expired_qr_orders_v12412()
RETURNS integer
LANGUAGE plpgsql
SECURITY INVOKER
SET search_path = ''
AS $autotax_qr_expire$
DECLARE
  v_count integer;
BEGIN
  UPDATE public.addon_orders AS o
     SET status = 'cancelled'
   WHERE o.status = 'pending'
     AND o.paid_at IS NULL
     AND o.payment_provider = 'sepay'
     AND o.qr_expires_at IS NOT NULL
     AND o.qr_expires_at <= clock_timestamp()
     AND NOT EXISTS (
       SELECT 1 FROM public.addon_payment_events pe
        WHERE pe.order_id = o.id AND pe.processed_at IS NOT NULL
     )
     AND NOT EXISTS (
       SELECT 1 FROM public.addon_package_lots l
        WHERE l.order_id = o.id
     );
  GET DIAGNOSTICS v_count = ROW_COUNT;
  RETURN v_count;
END;
$autotax_qr_expire$;
REVOKE ALL ON FUNCTION public.autotax_cancel_expired_qr_orders_v12412() FROM PUBLIC, anon, authenticated;
SELECT cron.schedule('autotax-cancel-expired-qr-10m','* * * * *',
  'SELECT public.autotax_cancel_expired_qr_orders_v12412();');