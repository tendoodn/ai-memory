-- CC1 ADAPTED repro-only stubs: minimal columns referenced by the EXACT v211 body (md5 b16b8756...).
-- Not part of the catalog-faithful fixture; created only when absent. Synthetic, no rows except seed.
create table if not exists public.addon_admins (user_id uuid primary key);
create table if not exists public.addon_orders (id uuid primary key default gen_random_uuid(), user_id uuid, status text, qr_expires_at timestamptz);
create table if not exists public.autotax_tendoo_orders_v125 (id uuid primary key default gen_random_uuid(), user_id uuid, status text, qr_expires_at timestamptz);
create table if not exists storage.objects (id uuid primary key default gen_random_uuid(), owner uuid, owner_id text);
create table if not exists public.autotax_tendoo_mutations_v125 (id uuid primary key default gen_random_uuid(), user_id uuid);
create table if not exists public.autotax_tendoo_completed_invoices_v125 (mutation_id uuid);
create table if not exists public.autotax_tendoo_resource_locks_v125 (mutation_id uuid);
create table if not exists public.autotax_tendoo_payment_events_v125 (order_id uuid);
create table if not exists public.autotax_tendoo_entitlements_v125 (user_id uuid);
create table if not exists autotax_private.sepay_one_time_trial_v204 (user_id uuid);
create table if not exists public.autotax_sepay_receipts_v200 (order_id uuid);
create table if not exists public.addon_payment_events (order_id uuid);
create table if not exists public.autotax_combo_suspensions_v118 (user_id uuid);
create table if not exists public.addon_package_revocations (user_id uuid);
create table if not exists public.addon_gift_redemptions (user_id uuid);
create table if not exists public.addon_trial_claims (user_id uuid);
create table if not exists public.addon_subscriptions (user_id uuid, created_by uuid);
create table if not exists public.addon_package_unlock_codes (redeemed_by uuid, created_by uuid);
create table if not exists public.addon_gift_codes (created_by uuid);
create table if not exists public.addon_trial_email_registry (email_normalized text, first_user_id uuid);
create table if not exists public.addon_trial_mst_registry (first_user_id uuid);
create table if not exists public.autotax_tendoo_feature_grants_v125 (granted_by uuid);
create table if not exists public.autotax_tendoo_store_bindings_v125 (verified_by uuid);
alter table public.addon_orders add column if not exists user_id uuid, add column if not exists status text, add column if not exists qr_expires_at timestamptz;
