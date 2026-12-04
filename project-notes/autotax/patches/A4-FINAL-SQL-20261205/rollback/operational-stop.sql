-- REVIEW ONLY: no live execution authorized. Run on disposable PostgreSQL 17 first.
begin;
set local lock_timeout='5s';
set local statement_timeout='90s';
-- Stop Worker/issuer traffic first, then revoke broker route. Keep data, V2 and fence.
revoke execute on function public.autotax_vault_broker_v1(text,uuid,uuid,integer,jsonb) from autotax_vault_broker;
revoke autotax_vault_broker from authenticator;
-- Do not drop role, envelope tables, challenges, ciphertext, legacy rows or KEK versions.

notify pgrst, 'reload schema';
commit;
