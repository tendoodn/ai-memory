-- CC1 ADAPTED Trial test stubs. The catalog-faithful fixture captures exact Trial routine definitions and the
-- real addon_package_lots / addon_usage_modes / addon_audit_logs tables, but not the registry/claim tables
-- the Trial bodies read. Minimal columns referenced by the EXACT bodies; created only when absent.
alter table public.addon_package_catalog add column if not exists family text;
create table if not exists public.addon_trial_email_registry (email_normalized text primary key, first_user_id uuid);
create table if not exists public.addon_trial_claims (user_id uuid, email_normalized text);
create table if not exists public.addon_admins (user_id uuid primary key);
create table if not exists public.addon_package_revocations (user_id uuid);
create table if not exists public.addon_subscriptions (user_id uuid, created_by uuid);
revoke all on public.addon_trial_email_registry, public.addon_trial_claims, public.addon_admins,
  public.addon_package_revocations, public.addon_subscriptions from public, anon, authenticated;
insert into public.addon_package_catalog(code, family) values ('MST1','mst'), ('T100','invoice'), ('PAID1','invoice')
  on conflict (code) do update set family = excluded.family;
