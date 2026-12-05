-- AutoTax production PostgreSQL hotfix (18/11/2026).
-- Fix genuine SQL error 42883: pg_catalog.greatest(timestamptz,timestamptz)
-- is invalid because GREATEST is an SQL expression, not a pg_catalog function.
-- Likewise COALESCE must not be schema-qualified.
--
-- This migration preserves the exact function definitions, SECURITY DEFINER,
-- search_path, GRANT/REVOKE and business validations, changing ONLY the
-- wrongly-qualified special SQL forms.
--
-- Deployed to production project lggtdlxztweyyzdcjkbg on 18/11/2026.
-- Intentionally idempotent when run later by a release migration.
DO $repair_autotax_special_forms$
DECLARE
  v_signature text;
  v_ddl text;
BEGIN
  FOREACH v_signature IN ARRAY ARRAY[
    'public.autotax_admin_grant_selected_msts_v127(uuid,text,text[])',
    'public.autotax_tendoo_entitlement_v125(text)'
  ] LOOP
    v_ddl:=pg_get_functiondef(v_signature::regprocedure);
    v_ddl:=replace(v_ddl,'pg_catalog.greatest(','GREATEST(');
    v_ddl:=replace(v_ddl,'pg_catalog.least(','LEAST(');
    v_ddl:=replace(v_ddl,'pg_catalog.coalesce(','COALESCE(');
    v_ddl:=replace(v_ddl,'pg_catalog.nullif(','NULLIF(');
    EXECUTE v_ddl;
  END LOOP;
END $repair_autotax_special_forms$;

SELECT p.oid::regprocedure::text signature,
  strpos(lower(pg_get_functiondef(p.oid)),'pg_catalog.greatest(')=0
  AND strpos(lower(pg_get_functiondef(p.oid)),'pg_catalog.coalesce(')=0
  AND strpos(lower(pg_get_functiondef(p.oid)),'pg_catalog.nullif(')=0
    AS sql_special_forms_valid,
  has_function_privilege('authenticated',p.oid,'EXECUTE') authenticated_execute,
  has_function_privilege('anon',p.oid,'EXECUTE') anonymous_execute
FROM pg_proc p
WHERE p.oid IN (
 'public.autotax_admin_grant_selected_msts_v127(uuid,text,text[])'::regprocedure,
 'public.autotax_tendoo_entitlement_v125(text)'::regprocedure
)
ORDER BY signature;
