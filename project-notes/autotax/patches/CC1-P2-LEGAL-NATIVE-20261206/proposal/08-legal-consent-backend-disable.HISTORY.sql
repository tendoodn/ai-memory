-- CC1 PROPOSAL (TEST-NO-GO): rollback of cc1/08 AFTER use. Keeps every consent receipt and quote (evidence),
-- disables the enabled policy so the status RPC returns null (clients fall back to the legacy checkout), and
-- removes authenticated access to quote/confirm. Legacy checkout RPCs and grants are untouched.
-- Re-enable = a new separately approved enable step plus re-grant; this file never deletes data.
begin;
set local lock_timeout = '5s';
set local statement_timeout = '60s';

do $cc1_preimage$
begin
  if to_regnamespace('autotax_legal_private') is null
     or to_regprocedure('public.autotax_legal_confirm_v1(uuid,text,boolean)') is null then
    raise exception 'CC1 08 disable: legal backend not present';
  end if;
end
$cc1_preimage$;

update autotax_legal_private.policy_versions set enabled = false where enabled;
revoke execute on function public.autotax_legal_quote_v1(text, text, text, text, uuid, text, text),
  public.autotax_legal_confirm_v1(uuid, text, boolean) from authenticated;
revoke execute on function autotax_legal_api_private.issue_quote(text, text, text, text, uuid, text, text),
  autotax_legal_api_private.confirm_quote(uuid, text, boolean) from authenticated;
do $cc1_r5_pending$
begin
  if to_regprocedure('public.autotax_legal_checkout_pending_v1()') is not null then
    revoke execute on function public.autotax_legal_checkout_pending_v1(), autotax_legal_api_private.pending_checkouts() from authenticated;
  end if;
end
$cc1_r5_pending$;
-- CC1 P2 (A6 history): keep schema USAGE when the owner-only receipt history RPC is installed, so disabling the policy
-- does not hide an owner's own past receipts. Every other function in the schema stays without EXECUTE for authenticated.
do $cc1_a6_history$
begin
  if to_regprocedure('public.autotax_legal_receipt_history_v1(timestamptz,uuid)') is null then
    revoke usage on schema autotax_legal_api_private from authenticated;
  end if;
end
$cc1_a6_history$;

do $cc1_postimage$
begin
  if exists (select from autotax_legal_private.policy_versions where enabled)
     or has_function_privilege('authenticated', 'public.autotax_legal_confirm_v1(uuid,text,boolean)', 'EXECUTE')
     or has_function_privilege('authenticated', 'public.autotax_legal_quote_v1(text,text,text,text,uuid,text,text)', 'EXECUTE')
     or public.autotax_legal_policy_current_v1() is not null then
    raise exception 'CC1 08 disable postimage failed';
  end if;
end
$cc1_postimage$;

notify pgrst, 'reload schema';
commit;
