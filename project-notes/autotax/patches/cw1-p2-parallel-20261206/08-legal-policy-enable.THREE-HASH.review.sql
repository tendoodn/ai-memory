-- REVIEW ONLY TEMPLATE (TEST-NO-GO). Not part of the cc1/08 migration and never run by CC1.
-- Owner/A8 step (2) of the activation order: publish FINAL approved policy text, then record its hashes.
-- Run with psql variables taken from the FINAL published bytes (sha256 of the exact served HTML/text):
--   psql -v policy_version=... -v terms_sha256=... -v privacy_sha256=... -v payment_sha256=... -f 08-legal-policy-enable.TEMPLATE.sql
-- Draft (noindex) pages must never be enabled. The registry is immutable: a revised text = a new version row.
\set ON_ERROR_STOP on
begin;
set local lock_timeout = '5s';
select set_config('cc1.policy_version', :'policy_version', true),
       set_config('cc1.terms_sha256', :'terms_sha256', true),
       set_config('cc1.privacy_sha256', :'privacy_sha256', true),
       set_config('cc1.payment_sha256', :'payment_sha256', true);
do $enable$
declare v text := current_setting('cc1.policy_version'); t text := current_setting('cc1.terms_sha256');
        p text := current_setting('cc1.privacy_sha256');
        m text := current_setting('cc1.payment_sha256');
begin
  if v !~ '^[A-Za-z0-9._-]{1,64}$' or t !~ '^[0-9a-f]{64}$' or p !~ '^[0-9a-f]{64}$' or m !~ '^[0-9a-f]{64}$' then
    raise exception 'enable: invalid version/hash';
  end if;
  if v ilike '%draft%' or v ilike '%test%' then raise exception 'enable: draft/test versions are never enabled'; end if;
  update autotax_legal_private.policy_versions set enabled = false where enabled and version <> v;
  insert into autotax_legal_private.policy_versions(version, terms_sha256, privacy_sha256, payment_sha256, enabled)
  values (v, t, p, m, true)
  on conflict (version) do update set enabled = true
    where autotax_legal_private.policy_versions.terms_sha256 = excluded.terms_sha256
      and autotax_legal_private.policy_versions.privacy_sha256 = excluded.privacy_sha256
      and autotax_legal_private.policy_versions.payment_sha256 = excluded.payment_sha256;
  if (select count(*) from autotax_legal_private.policy_versions where enabled and version = v
        and terms_sha256 = t and privacy_sha256 = p and payment_sha256 = m) <> 1 then
    raise exception 'enable: version exists with different hashes (immutable registry)';
  end if;
end
$enable$;
notify pgrst, 'reload schema';
commit;
