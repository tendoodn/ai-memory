-- CC1 P1 backend (production target): RED-2 account erasure with Combo, RED-3 restore vs renewal, L3 purge-claim lock order.
-- Fingerprint-gated, single transaction. Preimage = exact live bodies (A8 catalogs e2df6c21, 2f1e1d3c, 88c365d1).
-- ACL/owner of replaced functions are kept by CREATE OR REPLACE; new helper is postgres-only like grace_lock.
begin;
set local lock_timeout = '5s';
do $pre$ begin
 if md5(pg_get_functiondef(to_regprocedure('public.autotax_combo_suspend_companion_v118()'))) is distinct from 'ad8dbb798dfb8f41b808da556fd92ab7' then raise exception 'CC1_P1_PREIMAGE_MISMATCH %', 'public.autotax_combo_suspend_companion_v118()'; end if;
 if md5(pg_get_functiondef(to_regprocedure('public.autotax_allocate_mst_renewal_v120()'))) is distinct from '0ac117aa032044907588c0ac943633b1' then raise exception 'CC1_P1_PREIMAGE_MISMATCH %', 'public.autotax_allocate_mst_renewal_v120()'; end if;
 if md5(pg_get_functiondef(to_regprocedure('public.autotax_admin_hard_delete_v211(uuid,uuid,text,text,boolean)'))) is distinct from 'b16b8756d459269e5832b79f8322891f' then raise exception 'CC1_P1_PREIMAGE_MISMATCH %', 'public.autotax_admin_hard_delete_v211(uuid,uuid,text,text,boolean)'; end if;
 if md5(pg_get_functiondef(to_regprocedure('public.autotax_cloud_claim_purges_v2(integer)'))) is distinct from 'b078caa46889d868185858bc0a72d83c' then raise exception 'CC1_P1_PREIMAGE_MISMATCH %', 'public.autotax_cloud_claim_purges_v2(integer)'; end if;
 if md5(pg_get_functiondef(to_regprocedure('autotax_cloud_private.grace_lock(uuid,text)'))) is distinct from '61ead0de360ab22e90f96a8cb281db7c' then raise exception 'CC1_P1_PREIMAGE_MISMATCH %', 'autotax_cloud_private.grace_lock(uuid,text)'; end if;
 if to_regprocedure('autotax_cloud_private.grace_try_lock(uuid,text)') is not null or exists(select 1 from pg_constraint where conname in ('cc1_p1_suspensions_user_fk','cc1_p1_revocations_user_fk')) then raise exception 'CC1_P1_ALREADY_APPLIED'; end if;
end $pre$;
CREATE OR REPLACE FUNCTION public.autotax_combo_suspend_companion_v118()
 RETURNS trigger
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare v_lot public.addon_package_lots%rowtype;
begin
 if old.family<>'mst' then return old; end if;
 -- CC1 P1 RED-2: account erasure (auth.users row already deleted by the cascade) never suspends.
 if not exists(select 1 from auth.users u where u.id=old.user_id) then return old; end if;
 select l.* into v_lot from public.autotax_combo_lot_links_v118 x
 join public.addon_package_lots l on l.id=x.companion_lot_id
 where x.primary_lot_id=old.id for update of l;
 if not found then return old; end if;
 insert into public.autotax_combo_suspensions_v118
  (primary_lot_id,companion_lot_id,user_id,package_code,quantity,remaining,
   price_snapshot,starts_at,expires_at,grant_kind,suspended_at,restored_at)
 values(old.id,v_lot.id,v_lot.user_id,v_lot.package_code,v_lot.quantity,v_lot.remaining,
  v_lot.price_snapshot,v_lot.starts_at,v_lot.expires_at,v_lot.grant_kind,now(),null)
 on conflict(primary_lot_id) do update set
  companion_lot_id=excluded.companion_lot_id,user_id=excluded.user_id,
  package_code=excluded.package_code,quantity=excluded.quantity,
  remaining=excluded.remaining,price_snapshot=excluded.price_snapshot,
  starts_at=excluded.starts_at,expires_at=excluded.expires_at,
  grant_kind=excluded.grant_kind,suspended_at=now(),restored_at=null;
 update public.addon_package_lots set remaining=0,expires_at=now() where id=v_lot.id;
 return old;
end $function$;
CREATE OR REPLACE FUNCTION public.autotax_allocate_mst_renewal_v120()
 RETURNS trigger
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare v_mode text;v_days integer;v_order_status text;v_remaining integer;v_take integer;
 v_old public.addon_package_lots%rowtype;v_split_id uuid;v_split_price bigint;v_new_expiry timestamptz;
begin
 if pg_trigger_depth()>1 or new.family<>'mst' or new.order_id is null then return new;end if;
 -- CC1 P1 RED-3: admin restore of a revoked lot (revocation still open) is not a renewal purchase.
 if exists(select 1 from public.addon_package_revocations r where r.lot_id=new.id and r.restored_at is null)
 then return new;end if;
 select o.mst_purchase_mode,o.package_validity_days_snapshot,o.status into v_mode,v_days,v_order_status
 from public.addon_orders o where o.id=new.order_id and o.user_id=new.user_id;
 -- Cancelled/refunded/unpaid orders and admin gift compensation must never renew.
 if v_mode is distinct from 'duration' or v_order_status is distinct from 'paid'
    or new.grant_kind is distinct from 'paid' then return new;end if;
 if v_days is null or v_days<1 or v_days>3650 then raise exception 'invalid_mst_renewal_days';end if;
 v_remaining:=new.quantity;
 for v_old in
  select l.* from public.addon_package_lots l
  where l.user_id=new.user_id and l.family='mst' and l.expires_at>now()
    and l.starts_at<=now() and l.id<>new.id
    and not exists(select 1 from public.autotax_combo_catalog_v118 c where c.package_code=l.package_code)
    and not exists(select 1 from public.autotax_combo_lot_links_v118 link where link.primary_lot_id=l.id)
  order by l.expires_at,l.id for update of l
 loop
  exit when v_remaining<=0;
  v_take:=least(v_remaining,v_old.quantity);
  v_new_expiry:=v_old.expires_at+pg_catalog.make_interval(days=>v_days);
  if v_take=v_old.quantity then
    update public.addon_package_lots set expires_at=v_new_expiry where id=v_old.id;
    v_split_id:=v_old.id;
  else
    -- Keep old expiring capacity separate; renewed units become a new lot.
    v_split_price:=v_old.price_snapshot -
       pg_catalog.floor((v_old.price_snapshot::numeric*(v_old.quantity-v_take))/v_old.quantity)::bigint;
    update public.addon_package_lots
      set quantity=v_old.quantity-v_take,
          remaining=greatest(0,v_old.remaining-v_take),
          price_snapshot=v_old.price_snapshot-v_split_price
    where id=v_old.id;
    insert into public.addon_package_lots
       (user_id,package_code,family,quantity,remaining,price_snapshot,
        starts_at,expires_at,grant_kind)
    values(v_old.user_id,v_old.package_code,'mst',v_take,v_take,v_split_price,
       v_old.starts_at,v_old.expires_at,v_old.grant_kind)
    returning id into v_split_id;
    -- The existing validity trigger initially applies catalog terms; restore
    -- the precise original expiry plus the purchased term after insertion.
    update public.addon_package_lots set expires_at=v_new_expiry where id=v_split_id;
  end if;
  insert into public.autotax_mst_renewal_allocations_v120
    (order_id,user_id,lot_id,quantity,old_expiry,new_expiry)
  values(new.order_id,new.user_id,v_split_id,v_take,v_old.expires_at,v_new_expiry);
  v_remaining:=v_remaining-v_take;
 end loop;
 if v_remaining=new.quantity then
  raise exception 'no_eligible_mst_lot_for_duration';
 end if;
 if v_remaining=0 then return null;end if;
 -- Remainder of a purchased MST5, for example, becomes four new one-year slots.
 new.quantity:=v_remaining;new.remaining:=v_remaining;
 return new;
end;$function$;
CREATE OR REPLACE FUNCTION autotax_cloud_private.grace_try_lock(p_user uuid, p_mst text)
 RETURNS boolean
 LANGUAGE sql
 SET search_path TO ''
AS $function$
 select pg_try_advisory_xact_lock(hashtextextended('autotax_cloud_grace|'||p_user::text||'|'||p_mst, 0));
$function$;
revoke all on function autotax_cloud_private.grace_try_lock(uuid,text) from public, anon, authenticated, service_role;
CREATE OR REPLACE FUNCTION public.autotax_cloud_claim_purges_v2(p_limit integer DEFAULT 10)
 RETURNS TABLE(user_id uuid, mst text, claim_id uuid, fenced_at timestamp with time zone)
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
#variable_conflict use_column
declare r record; n integer := 0; lim integer := least(greatest(coalesce(p_limit,10),1),50);
begin
 for r in select g.user_id, g.mst from autotax_cloud_private.mst_grace g
          where g.purged_at is null and g.delete_at <= now()
            and (g.claim_id is null or g.claimed_at < now() - interval '2 hours')
          order by g.delete_at limit lim*2 loop
  exit when n >= lim;
  -- CC1 P1 L3: try-lock, skip a row whose grace lock is held (no lock-order cycle with grant triggers).
  continue when not autotax_cloud_private.grace_try_lock(r.user_id, r.mst);
  return query
   update autotax_cloud_private.mst_grace g
   set claim_id=gen_random_uuid(), claimed_at=now()
   where g.user_id=r.user_id and g.mst=r.mst and g.purged_at is null and g.delete_at<=now()
     and (g.claim_id is null or g.claimed_at < now() - interval '2 hours')
     and (g.claim_id is not null or not exists(select 1 from public.addon_mst_assignments a
          where a.user_id=g.user_id and a.mst=g.mst and a.mst_allowed is true))
   returning g.user_id, g.mst, g.claim_id, g.fenced_at;
  if found then n := n + 1; end if;
 end loop;
end
$function$;
CREATE OR REPLACE FUNCTION public.autotax_admin_hard_delete_v211(p_actor uuid, p_target uuid, p_expected_email text, p_confirmation text DEFAULT ''::text, p_execute boolean DEFAULT false)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
DECLARE
 v_auth_email text;v_email text;v_deleted_at timestamptz;
 v_pending bigint;v_paid bigint;v_tendoo_paid bigint;
 v_orders bigint;v_lots bigint;v_audit bigint;v_share_other bigint;v_storage bigint;
 v_stats jsonb;
BEGIN
 IF p_actor IS NULL OR p_target IS NULL OR p_actor=p_target
 OR NOT EXISTS(SELECT 1 FROM public.addon_admins a WHERE a.user_id=p_actor)
 OR EXISTS(SELECT 1 FROM public.addon_admins a WHERE a.user_id=p_target)
 THEN RAISE EXCEPTION 'admin_or_target_not_allowed';END IF;
 SELECT lower(btrim(email)),deleted_at INTO v_auth_email,v_deleted_at
 FROM auth.users WHERE id=p_target;
 IF NOT FOUND THEN RAISE EXCEPTION 'target_not_found';END IF;
 SELECT lower(btrim(email)) INTO v_email FROM public.addon_profiles WHERE user_id=p_target;
 v_email:=coalesce(v_email,v_auth_email);
 IF v_email IS NULL OR v_email<>lower(btrim(coalesce(p_expected_email,'')))
 THEN RAISE EXCEPTION 'email_confirmation_mismatch'; END IF;
 -- Prevent incoming transfers from crediting a deleted account.
 SELECT count(*) INTO v_pending FROM public.addon_orders
 WHERE user_id=p_target AND status='pending'
   AND qr_expires_at>now()-interval '24 hours';
 IF v_pending>0 OR EXISTS(SELECT 1 FROM public.autotax_tendoo_orders_v125
  WHERE user_id=p_target AND status='pending' AND qr_expires_at>now()-interval '24 hours')
 THEN RAISE EXCEPTION 'pending_bank_payment_must_settle_first';END IF;
 -- Prevent deletion of owner with active MST-sharing members until permissions are revoked.
 SELECT count(*) INTO v_share_other FROM public.autotax_share_members_v1 m
 JOIN public.autotax_share_groups_v1 g ON g.id=m.group_id
 WHERE g.owner_id=p_target AND m.status='active';
 IF v_share_other>0 THEN RAISE EXCEPTION 'revoke_shared_mst_access_before_delete';END IF;
 -- Supabase Storage requires using the Storage API to delete the file bytes.
 -- Never silently remove only metadata and strand storage files.
 SELECT count(*) INTO v_storage FROM storage.objects o
 WHERE o.owner=p_target OR o.owner_id=p_target::text;
 IF v_storage>0 THEN RAISE EXCEPTION 'delete_owned_storage_objects_first';END IF;
 SELECT count(*) INTO v_orders FROM public.addon_orders WHERE user_id=p_target;
 SELECT count(*) INTO v_paid FROM public.addon_orders WHERE user_id=p_target AND status='paid';
 SELECT count(*) INTO v_tendoo_paid FROM public.autotax_tendoo_orders_v125
  WHERE user_id=p_target AND status='paid';
 SELECT count(*) INTO v_lots FROM public.addon_package_lots WHERE user_id=p_target;
 SELECT count(*) INTO v_audit FROM public.addon_audit_logs
  WHERE actor_id=p_target OR target_user_id=p_target;
 v_stats:=jsonb_build_object(
  'email',v_email,'user_id',p_target,'soft_deleted',v_deleted_at IS NOT NULL,
  'auto_tax_orders',v_orders,'paid_auto_tax_orders',v_paid,
  'paid_tendoo_orders',v_tendoo_paid,
  'package_lots',v_lots,'linked_admin_audit_events',v_audit,
  'warning','Xóa không thể hoàn tác. Ngân hàng, SePay và bản sao lưu độc lập không thuộc database này.'
 );
 IF NOT p_execute THEN RETURN v_stats||'{"preview":true,"deleted":false}'::jsonb;END IF;
 IF p_confirmation IS DISTINCT FROM 'XOA VINH VIEN:'||v_email
 THEN RAISE EXCEPTION 'explicit_permanent_delete_confirmation_required';END IF;
 -- Lock the target row; all deletions below run in this ONE PostgreSQL
 -- transaction and roll back together on ANY FK/trigger error.
 PERFORM 1 FROM auth.users WHERE id=p_target FOR UPDATE;
 IF NOT FOUND THEN RAISE EXCEPTION 'target_changed';END IF;

 -- 1: TENDOO365 children before parent orders, keep unrelated users untouched.
 DELETE FROM public.autotax_tendoo_completed_invoices_v125
  WHERE mutation_id IN (SELECT id FROM public.autotax_tendoo_mutations_v125 WHERE user_id=p_target);
 DELETE FROM public.autotax_tendoo_resource_locks_v125
  WHERE mutation_id IN (SELECT id FROM public.autotax_tendoo_mutations_v125 WHERE user_id=p_target);
 DELETE FROM public.autotax_tendoo_payment_events_v125
  WHERE order_id IN (SELECT id FROM public.autotax_tendoo_orders_v125 WHERE user_id=p_target);
 DELETE FROM public.autotax_tendoo_entitlements_v125 WHERE user_id=p_target;
 DELETE FROM public.autotax_tendoo_mutations_v125 WHERE user_id=p_target;
 DELETE FROM public.autotax_tendoo_orders_v125 WHERE user_id=p_target;

 -- 2: AutoTax payment and package history before order deletion.
 DELETE FROM autotax_private.sepay_one_time_trial_v204 WHERE user_id=p_target;
 DELETE FROM public.autotax_sepay_receipts_v200
  WHERE order_id IN (SELECT id FROM public.addon_orders WHERE user_id=p_target);
 DELETE FROM public.addon_payment_events
  WHERE order_id IN (SELECT id FROM public.addon_orders WHERE user_id=p_target);
 -- CC1 P1 RED-2: companion invoice lots first (link rows cascade), then the rest; no suspension is created.
 DELETE FROM public.addon_package_lots l WHERE l.user_id=p_target AND EXISTS(
  SELECT 1 FROM public.autotax_combo_lot_links_v118 x WHERE x.companion_lot_id=l.id);
 DELETE FROM public.autotax_combo_suspensions_v118 WHERE user_id=p_target;
 DELETE FROM public.addon_package_revocations WHERE user_id=p_target;
 DELETE FROM public.addon_gift_redemptions WHERE user_id=p_target;
 DELETE FROM public.addon_trial_claims WHERE user_id=p_target;
 DELETE FROM public.addon_package_lots WHERE user_id=p_target;
 DELETE FROM public.addon_subscriptions WHERE user_id=p_target;
 DELETE FROM public.addon_orders WHERE user_id=p_target;

 -- 3: Personal activity, identity/username and token histories.
 DELETE FROM public.addon_package_unlock_codes
 WHERE redeemed_by=p_target OR created_by=p_target;
 DELETE FROM public.addon_gift_codes WHERE created_by=p_target;
 DELETE FROM public.addon_trial_email_registry
 WHERE email_normalized=v_email OR first_user_id=p_target;
 -- Tax number trial use remains globally restricted, without retaining a user ID.
 UPDATE public.addon_trial_mst_registry
 SET first_user_id=NULL WHERE first_user_id=p_target;
 DELETE FROM public.addon_audit_logs
 WHERE actor_id=p_target OR target_user_id=p_target;
 UPDATE public.addon_subscriptions SET created_by=NULL WHERE created_by=p_target;
 UPDATE public.autotax_tendoo_feature_grants_v125 SET granted_by=NULL WHERE granted_by=p_target;
 UPDATE public.autotax_tendoo_store_bindings_v125 SET verified_by=NULL WHERE verified_by=p_target;
 -- Auth deletion cascades user-owned rows, MST sharing groups/memberships, devices,
 -- profiles, email aliases, private vaults, invoice reads and usage counters.
 -- On a restrictive FK, the entire transaction is rolled back automatically.
 DELETE FROM auth.users WHERE id=p_target;
 IF EXISTS(SELECT 1 FROM auth.users WHERE id=p_target)
 THEN RAISE EXCEPTION 'hard_delete_not_completed';END IF;
 -- Do not retain customer email/UUID in new audit records after erasure.
 INSERT INTO public.addon_audit_logs(actor_id,action,details)
 VALUES(p_actor,'admin_permanent_account_erasure_v211',
  jsonb_build_object('deleted_customer_count',1,
   'paid_orders_removed',v_paid,'paid_tendoo_orders_removed',v_tendoo_paid));
 RETURN jsonb_build_object('deleted',true,'preview',false,
   'auto_tax_orders_removed',v_orders,'package_lots_removed',v_lots);
END;
$function$;
-- RED-2 (Auth path): rows without a user FK must not outlive the account (NOT VALID: existing rows not rescanned).
alter table public.autotax_combo_suspensions_v118 add constraint cc1_p1_suspensions_user_fk foreign key (user_id) references auth.users(id) on delete cascade not valid;
alter table public.addon_package_revocations add constraint cc1_p1_revocations_user_fk foreign key (user_id) references auth.users(id) on delete cascade not valid;
do $post$ begin
 if md5(pg_get_functiondef(to_regprocedure('public.autotax_combo_suspend_companion_v118()'))) is distinct from 'fd51fc1a0e05cd8ddcfa830d9d2c1b2e' then raise exception 'CC1_P1_POSTIMAGE_MISMATCH %', 'public.autotax_combo_suspend_companion_v118()'; end if;
 if md5(pg_get_functiondef(to_regprocedure('public.autotax_allocate_mst_renewal_v120()'))) is distinct from '9b0c8a6b650286ac6bbd6afec30e720f' then raise exception 'CC1_P1_POSTIMAGE_MISMATCH %', 'public.autotax_allocate_mst_renewal_v120()'; end if;
 if md5(pg_get_functiondef(to_regprocedure('public.autotax_admin_hard_delete_v211(uuid,uuid,text,text,boolean)'))) is distinct from '65ed68b67e5924235c7f7bdd6348467d' then raise exception 'CC1_P1_POSTIMAGE_MISMATCH %', 'public.autotax_admin_hard_delete_v211(uuid,uuid,text,text,boolean)'; end if;
 if md5(pg_get_functiondef(to_regprocedure('public.autotax_cloud_claim_purges_v2(integer)'))) is distinct from '1578b27e68826e0c92c435068f71fc72' then raise exception 'CC1_P1_POSTIMAGE_MISMATCH %', 'public.autotax_cloud_claim_purges_v2(integer)'; end if;
 if md5(pg_get_functiondef(to_regprocedure('autotax_cloud_private.grace_try_lock(uuid,text)'))) is distinct from '855fd9727b1a9fdfe2a24baff1e2c44b' then raise exception 'CC1_P1_POSTIMAGE_MISMATCH %', 'autotax_cloud_private.grace_try_lock(uuid,text)'; end if;
end $post$;
commit;
