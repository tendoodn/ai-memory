-- CC1 candidate (TEST-NO-GO, review-only): data-preserving OPERATIONAL STOP of the cc1/05 ceremony store.
-- Stop issuer traffic first (Worker flag/route), then run this. Effect: the ceremony role can no longer execute the
-- store RPC, outstanding ceremony tickets (ephemeral, <= 45 s, no key material) are cleared so none can complete
-- after a later re-forward. KEPT: role, membership, function body, credential registrations (incl. counters and
-- revisions), broker challenges/envelopes, V2 data, epoch, fence. Re-enable with 05-...-reforward.sql.
begin;
set local lock_timeout = '5s';
do $pre$
begin
  if to_regprocedure('public.autotax_vault_ceremony_v1(text,jsonb)') is null
     or to_regclass('autotax_private.mst_vault_device_credentials_v1') is null
     or to_regclass('autotax_private.mst_vault_ceremony_tickets_v1') is null
     or not exists (select from pg_roles where rolname = 'autotax_vault_ceremony') then
    raise exception 'CC1_CEREMONY_STOP_PREIMAGE: ceremony store not present';
  end if;
  if not has_function_privilege('autotax_vault_ceremony', 'public.autotax_vault_ceremony_v1(text,jsonb)', 'execute') then
    raise exception 'CC1_CEREMONY_STOP_PREIMAGE: already stopped';
  end if;
end
$pre$;
-- Block concurrent store calls for the duration (they queue on the ticket table, then see no privilege).
lock table autotax_private.mst_vault_ceremony_tickets_v1 in share row exclusive mode;
revoke execute on function public.autotax_vault_ceremony_v1(text, jsonb) from autotax_vault_ceremony;
delete from autotax_private.mst_vault_ceremony_tickets_v1;
do $post$
declare f constant text := 'public.autotax_vault_ceremony_v1(text,jsonb)';
begin
  if exists (select from unnest(array['public','anon','authenticated','service_role','autotax_vault_broker',
                                      'autotax_vault_ceremony','authenticator']) r
             where r <> 'public' and has_function_privilege(r, f, 'execute'))
     or exists (select from autotax_private.mst_vault_ceremony_tickets_v1)
     or to_regclass('autotax_private.mst_vault_device_credentials_v1') is null then
    raise exception 'CC1_CEREMONY_STOP_POSTIMAGE';
  end if;
end
$post$;
notify pgrst, 'reload schema';
commit;
