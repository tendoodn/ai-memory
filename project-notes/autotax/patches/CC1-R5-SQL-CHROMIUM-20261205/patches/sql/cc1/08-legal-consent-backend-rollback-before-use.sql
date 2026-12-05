-- CC1 PROPOSAL (TEST-NO-GO): exact rollback of cc1/08 (production or staging variant, r4 or r5) BEFORE use. Refuses when any consent receipt or quote exists
-- (use 08-legal-consent-backend-disable.sql after use: it keeps the receipts as evidence). Legacy checkout untouched.
begin;
set local lock_timeout = '5s';
set local statement_timeout = '60s';

do $cc1_preimage$
begin
  if to_regnamespace('autotax_legal_private') is null or to_regnamespace('autotax_legal_api_private') is null
     or to_regprocedure('public.autotax_legal_policy_current_v1()') is null then
    raise exception 'CC1 08 rollback: legal backend not present';
  end if;
  if exists (select from autotax_legal_private.receipts) or exists (select from autotax_legal_private.quotes)
     or exists (select from autotax_legal_private.policy_versions where enabled) then
    raise exception 'CC1 08 rollback: legal backend already used (receipts/quotes/enabled policy); use the disable file';
  end if;
  if exists (select from pg_trigger where tgfoid = 'autotax_legal_private.capture_signup()'::regprocedure) then
    raise exception 'CC1 08 rollback: signup capture trigger was activated separately; remove it first';
  end if;
  if exists (select from pg_class c join pg_namespace n on n.oid = c.relnamespace
             where n.nspname in ('autotax_legal_private', 'autotax_legal_api_private')
               and c.relname not in ('policy_versions', 'policy_versions_pkey', 'legal_one_active_policy', 'receipts',
                                     'receipts_pkey', 'receipts_transaction_kind_transaction_id_key', 'quotes', 'quotes_pkey',
                                     'legal_quotes_owner_expiry'))
     or exists (select from pg_proc p join pg_namespace n on n.oid = p.pronamespace
                where n.nspname in ('autotax_legal_private', 'autotax_legal_api_private')
                  and p.proname not in ('protect_policy', 'capture_signup', 'record_checkout', 'session_owner',
                                        'issue_quote', 'confirm_quote', 'pending_checkouts')) then
    raise exception 'CC1 08 rollback: unexpected objects in the legal schemas';
  end if;
end
$cc1_preimage$;

drop function public.autotax_legal_policy_current_v1();
drop function if exists public.autotax_legal_checkout_pending_v1();
drop function if exists autotax_legal_api_private.pending_checkouts();
drop function public.autotax_legal_confirm_v1(uuid, text, boolean);
drop function public.autotax_legal_quote_v1(text, text, text, text, uuid, text, text);
drop function autotax_legal_api_private.confirm_quote(uuid, text, boolean);
drop function autotax_legal_api_private.issue_quote(text, text, text, text, uuid, text, text);
drop function autotax_legal_api_private.session_owner();
drop schema autotax_legal_api_private;
drop table autotax_legal_private.quotes;
drop table autotax_legal_private.receipts;
drop trigger legal_policy_immutable on autotax_legal_private.policy_versions;
drop table autotax_legal_private.policy_versions;
drop function autotax_legal_private.record_checkout(text, text, uuid, jsonb, boolean);
drop function autotax_legal_private.capture_signup();
drop function autotax_legal_private.protect_policy();
drop schema autotax_legal_private;

notify pgrst, 'reload schema';
commit;
