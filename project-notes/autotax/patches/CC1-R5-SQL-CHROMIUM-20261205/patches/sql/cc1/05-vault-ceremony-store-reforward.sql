-- CC1 candidate (TEST-NO-GO, review-only): RE-FORWARD after 05-vault-ceremony-store-operational-stop.sql.
-- Re-enables exactly the reviewed r3 store (function fingerprint gate b6baf9b250e6b9cff6d600c0643be370); refuses if the store is running,
-- missing, or its body drifted while stopped. Credential registrations and envelopes are untouched.
begin;
set local lock_timeout = '5s';
do $pre$
begin
  if to_regprocedure('public.autotax_vault_ceremony_v1(text,jsonb)') is null
     or to_regclass('autotax_private.mst_vault_device_credentials_v1') is null
     or to_regclass('autotax_private.mst_vault_ceremony_tickets_v1') is null
     or not exists (select from pg_roles where rolname = 'autotax_vault_ceremony') then
    raise exception 'CC1_CEREMONY_REFORWARD_PREIMAGE: ceremony store not present';
  end if;
  if has_function_privilege('autotax_vault_ceremony', 'public.autotax_vault_ceremony_v1(text,jsonb)', 'execute') then
    raise exception 'CC1_CEREMONY_REFORWARD_PREIMAGE: store is not stopped';
  end if;
  if md5(pg_get_functiondef(to_regprocedure('public.autotax_vault_ceremony_v1(text,jsonb)'))) is distinct from 'b6baf9b250e6b9cff6d600c0643be370' then
    raise exception 'CC1_CEREMONY_REFORWARD_PREIMAGE: unexpected store body';
  end if;
  if not exists (select from pg_auth_members m where m.roleid = 'autotax_vault_ceremony'::regrole
                 and m.member = 'authenticator'::regrole and not m.inherit_option and m.set_option) then
    raise exception 'CC1_CEREMONY_REFORWARD_PREIMAGE: unexpected role membership';
  end if;
end
$pre$;
grant execute on function public.autotax_vault_ceremony_v1(text, jsonb) to autotax_vault_ceremony;
do $post$
declare f constant text := 'public.autotax_vault_ceremony_v1(text,jsonb)';
begin
  if has_function_privilege('anon', f, 'execute') or has_function_privilege('authenticated', f, 'execute')
     or has_function_privilege('service_role', f, 'execute')
     or has_function_privilege('autotax_vault_broker', f, 'execute')
     or not has_function_privilege('autotax_vault_ceremony', f, 'execute')
     or exists (select from unnest(array['anon','authenticated','service_role','autotax_vault_broker','autotax_vault_ceremony']) r,
                unnest(array['autotax_private.mst_vault_device_credentials_v1','autotax_private.mst_vault_ceremony_tickets_v1']) t,
                unnest(array['SELECT','INSERT','UPDATE','DELETE','TRUNCATE']) p
                where has_table_privilege(r, t, p)) then
    raise exception 'CC1_CEREMONY_REFORWARD_POSTIMAGE: privilege check failed';
  end if;
end
$post$;
notify pgrst, 'reload schema';
commit;
