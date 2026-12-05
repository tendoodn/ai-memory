-- CC1 catalog-faithful synthetic fixture, target=staging, catalog server_version=17.11
\set ON_ERROR_STOP on
SET check_function_bodies = off;
SET client_min_messages = warning;
DO $r$BEGIN IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='anon') THEN CREATE ROLE "anon" NOLOGIN INHERIT NOBYPASSRLS NOCREATEROLE; END IF; END$r$;
ALTER ROLE "anon" NOLOGIN INHERIT NOBYPASSRLS NOCREATEROLE;
DO $r$BEGIN IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='authenticated') THEN CREATE ROLE "authenticated" NOLOGIN INHERIT NOBYPASSRLS NOCREATEROLE; END IF; END$r$;
ALTER ROLE "authenticated" NOLOGIN INHERIT NOBYPASSRLS NOCREATEROLE;
DO $r$BEGIN IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='authenticator') THEN CREATE ROLE "authenticator" LOGIN NOINHERIT NOBYPASSRLS NOCREATEROLE; END IF; END$r$;
ALTER ROLE "authenticator" LOGIN NOINHERIT NOBYPASSRLS NOCREATEROLE;
DO $r$BEGIN IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='dashboard_user') THEN CREATE ROLE "dashboard_user" NOLOGIN INHERIT NOBYPASSRLS NOCREATEROLE; END IF; END$r$;
ALTER ROLE "dashboard_user" NOLOGIN INHERIT NOBYPASSRLS NOCREATEROLE;
DO $r$BEGIN IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='service_role') THEN CREATE ROLE "service_role" NOLOGIN INHERIT BYPASSRLS NOCREATEROLE; END IF; END$r$;
ALTER ROLE "service_role" NOLOGIN INHERIT BYPASSRLS NOCREATEROLE;
DO $r$BEGIN IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='supabase_admin') THEN CREATE ROLE "supabase_admin" NOLOGIN INHERIT NOBYPASSRLS NOCREATEROLE; END IF; END$r$;
ALTER ROLE "supabase_admin" NOLOGIN INHERIT NOBYPASSRLS NOCREATEROLE;
DO $r$BEGIN IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='supabase_auth_admin') THEN CREATE ROLE "supabase_auth_admin" NOLOGIN INHERIT NOBYPASSRLS NOCREATEROLE; END IF; END$r$;
ALTER ROLE "supabase_auth_admin" NOLOGIN INHERIT NOBYPASSRLS NOCREATEROLE;
DO $r$BEGIN IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='supabase_realtime_admin') THEN CREATE ROLE "supabase_realtime_admin" NOLOGIN INHERIT NOBYPASSRLS NOCREATEROLE; END IF; END$r$;
ALTER ROLE "supabase_realtime_admin" NOLOGIN INHERIT NOBYPASSRLS NOCREATEROLE;
DO $r$BEGIN IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='supabase_storage_admin') THEN CREATE ROLE "supabase_storage_admin" NOLOGIN INHERIT NOBYPASSRLS NOCREATEROLE; END IF; END$r$;
ALTER ROLE "supabase_storage_admin" NOLOGIN INHERIT NOBYPASSRLS NOCREATEROLE;
GRANT "anon" TO "authenticator" WITH INHERIT FALSE, SET TRUE, ADMIN FALSE;
GRANT "authenticated" TO "authenticator" WITH INHERIT FALSE, SET TRUE, ADMIN FALSE;
GRANT "service_role" TO "authenticator" WITH INHERIT FALSE, SET TRUE, ADMIN FALSE;
CREATE SCHEMA IF NOT EXISTS "realtime" AUTHORIZATION "supabase_admin";
CREATE SCHEMA IF NOT EXISTS "supabase_migrations" AUTHORIZATION "postgres";
CREATE SCHEMA IF NOT EXISTS "autotax_private" AUTHORIZATION "postgres";
CREATE SCHEMA IF NOT EXISTS "extensions" AUTHORIZATION "postgres";
CREATE SCHEMA IF NOT EXISTS "cron" AUTHORIZATION "supabase_admin";
CREATE SCHEMA IF NOT EXISTS "vault" AUTHORIZATION "supabase_admin";
CREATE SCHEMA IF NOT EXISTS "graphql_public" AUTHORIZATION "supabase_admin";
CREATE SCHEMA IF NOT EXISTS "graphql" AUTHORIZATION "supabase_admin";
CREATE SCHEMA IF NOT EXISTS "auth" AUTHORIZATION "supabase_admin";
CREATE SCHEMA IF NOT EXISTS "storage" AUTHORIZATION "supabase_admin";
CREATE SCHEMA IF NOT EXISTS "autotax_cloud_private" AUTHORIZATION "postgres";
CREATE SCHEMA IF NOT EXISTS "autotax_chat_private" AUTHORIZATION "postgres";
REVOKE ALL ON SCHEMA "realtime" FROM PUBLIC;
GRANT USAGE, CREATE ON SCHEMA "realtime" TO "supabase_admin";
GRANT USAGE ON SCHEMA "realtime" TO "postgres" WITH GRANT OPTION;
GRANT USAGE ON SCHEMA "realtime" TO "anon";
GRANT USAGE ON SCHEMA "realtime" TO "service_role";
GRANT USAGE, CREATE ON SCHEMA "realtime" TO "supabase_realtime_admin";
GRANT USAGE ON SCHEMA "realtime" TO "authenticated";
REVOKE ALL ON SCHEMA "autotax_private" FROM PUBLIC;
GRANT USAGE, CREATE ON SCHEMA "autotax_private" TO "postgres";
REVOKE ALL ON SCHEMA "extensions" FROM PUBLIC;
GRANT USAGE, CREATE ON SCHEMA "extensions" TO "postgres";
GRANT USAGE ON SCHEMA "extensions" TO "anon";
GRANT USAGE ON SCHEMA "extensions" TO "authenticated";
GRANT USAGE ON SCHEMA "extensions" TO "service_role";
GRANT USAGE, CREATE ON SCHEMA "extensions" TO "dashboard_user";
REVOKE ALL ON SCHEMA "cron" FROM PUBLIC;
GRANT USAGE, CREATE ON SCHEMA "cron" TO "supabase_admin";
GRANT USAGE ON SCHEMA "cron" TO "postgres" WITH GRANT OPTION;
REVOKE ALL ON SCHEMA "vault" FROM PUBLIC;
GRANT USAGE, CREATE ON SCHEMA "vault" TO "supabase_admin";
GRANT USAGE ON SCHEMA "vault" TO "postgres" WITH GRANT OPTION;
GRANT USAGE ON SCHEMA "vault" TO "service_role";
REVOKE ALL ON SCHEMA "graphql_public" FROM PUBLIC;
GRANT USAGE, CREATE ON SCHEMA "graphql_public" TO "supabase_admin";
GRANT USAGE ON SCHEMA "graphql_public" TO "postgres" WITH GRANT OPTION;
GRANT USAGE ON SCHEMA "graphql_public" TO "anon";
GRANT USAGE ON SCHEMA "graphql_public" TO "authenticated";
GRANT USAGE ON SCHEMA "graphql_public" TO "service_role";
REVOKE ALL ON SCHEMA "graphql" FROM PUBLIC;
GRANT USAGE, CREATE ON SCHEMA "graphql" TO "supabase_admin";
GRANT USAGE ON SCHEMA "graphql" TO "postgres" WITH GRANT OPTION;
GRANT USAGE ON SCHEMA "graphql" TO "anon";
GRANT USAGE ON SCHEMA "graphql" TO "authenticated";
GRANT USAGE ON SCHEMA "graphql" TO "service_role";
REVOKE ALL ON SCHEMA "auth" FROM PUBLIC;
GRANT USAGE, CREATE ON SCHEMA "auth" TO "supabase_admin";
GRANT USAGE ON SCHEMA "auth" TO "anon";
GRANT USAGE ON SCHEMA "auth" TO "authenticated";
GRANT USAGE ON SCHEMA "auth" TO "service_role";
GRANT USAGE, CREATE ON SCHEMA "auth" TO "supabase_auth_admin";
GRANT USAGE, CREATE ON SCHEMA "auth" TO "dashboard_user";
GRANT USAGE ON SCHEMA "auth" TO "postgres";
REVOKE ALL ON SCHEMA "storage" FROM PUBLIC;
GRANT USAGE, CREATE ON SCHEMA "storage" TO "supabase_admin";
GRANT USAGE ON SCHEMA "storage" TO "postgres" WITH GRANT OPTION;
GRANT USAGE ON SCHEMA "storage" TO "anon";
GRANT USAGE ON SCHEMA "storage" TO "authenticated";
GRANT USAGE ON SCHEMA "storage" TO "service_role";
GRANT USAGE, CREATE ON SCHEMA "storage" TO "supabase_storage_admin" WITH GRANT OPTION;
GRANT USAGE, CREATE ON SCHEMA "storage" TO "dashboard_user";
REVOKE ALL ON SCHEMA "autotax_cloud_private" FROM PUBLIC;
GRANT USAGE, CREATE ON SCHEMA "autotax_cloud_private" TO "postgres";
GRANT USAGE ON SCHEMA "autotax_cloud_private" TO "authenticated";
REVOKE ALL ON SCHEMA "autotax_chat_private" FROM PUBLIC;
GRANT USAGE, CREATE ON SCHEMA "autotax_chat_private" TO "postgres";
GRANT USAGE ON SCHEMA "autotax_chat_private" TO "authenticated";
GRANT USAGE ON SCHEMA public TO "postgres";
GRANT USAGE ON SCHEMA public TO "anon";
GRANT USAGE ON SCHEMA public TO "authenticated";
GRANT USAGE ON SCHEMA public TO "service_role";
-- ADAPTED: Supabase auth surface (public upstream definitions; not captured by catalog)
DO $t$BEGIN IF to_regtype('auth.aal_level') IS NULL THEN CREATE TYPE auth.aal_level AS ENUM ('aal1','aal2','aal3'); END IF; END$t$;
CREATE TABLE IF NOT EXISTS auth.users (id uuid PRIMARY KEY, email text, email_confirmed_at timestamptz,
  created_at timestamptz DEFAULT now(), updated_at timestamptz DEFAULT now(), last_sign_in_at timestamptz,
  raw_app_meta_data jsonb DEFAULT '{}'::jsonb, raw_user_meta_data jsonb DEFAULT '{}'::jsonb,
  is_anonymous boolean NOT NULL DEFAULT false, is_sso_user boolean NOT NULL DEFAULT false,
  banned_until timestamptz, deleted_at timestamptz, phone text);
CREATE TABLE IF NOT EXISTS auth.oauth_clients (id uuid PRIMARY KEY);
ALTER TABLE auth.users OWNER TO supabase_auth_admin; ALTER TABLE auth.oauth_clients OWNER TO supabase_auth_admin;
CREATE OR REPLACE FUNCTION auth.uid() RETURNS uuid LANGUAGE sql STABLE AS $f$
  select coalesce(nullif(current_setting('request.jwt.claim.sub', true), ''),
    (nullif(current_setting('request.jwt.claims', true), '')::jsonb ->> 'sub'))::uuid $f$;
CREATE OR REPLACE FUNCTION auth.role() RETURNS text LANGUAGE sql STABLE AS $f$
  select coalesce(nullif(current_setting('request.jwt.claim.role', true), ''),
    (nullif(current_setting('request.jwt.claims', true), '')::jsonb ->> 'role'))::text $f$;
CREATE OR REPLACE FUNCTION auth.jwt() RETURNS jsonb LANGUAGE sql STABLE AS $f$
  select coalesce(nullif(current_setting('request.jwt.claim', true), ''),
    nullif(current_setting('request.jwt.claims', true), ''))::jsonb $f$;
GRANT EXECUTE ON FUNCTION auth.uid(), auth.role(), auth.jwt() TO anon, authenticated, service_role;
CREATE TABLE IF NOT EXISTS public.addon_orders (id uuid PRIMARY KEY DEFAULT gen_random_uuid());
CREATE TABLE IF NOT EXISTS public.addon_package_catalog (code text PRIMARY KEY);
CREATE OR REPLACE FUNCTION public.addon_is_admin() RETURNS boolean LANGUAGE sql STABLE SECURITY DEFINER SET search_path TO '' AS $f$ select coalesce((auth.jwt() -> 'app_metadata' ->> 'autotax_admin')::boolean, false) $f$;
REVOKE ALL ON FUNCTION public.addon_is_admin() FROM PUBLIC; GRANT EXECUTE ON FUNCTION public.addon_is_admin() TO authenticated, service_role;
CREATE TABLE IF NOT EXISTS public.addon_audit_logs (id bigint GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY, actor_id uuid, target_user_id uuid, action text NOT NULL, details jsonb, created_at timestamptz NOT NULL DEFAULT now());
REVOKE ALL ON TABLE public.addon_audit_logs FROM PUBLIC;
CREATE TABLE IF NOT EXISTS public.autotax_share_groups_v1 (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), owner_id uuid NOT NULL);
REVOKE ALL ON TABLE public.autotax_share_groups_v1 FROM PUBLIC;
CREATE TABLE IF NOT EXISTS public.autotax_share_members_v1 (group_id uuid NOT NULL REFERENCES public.autotax_share_groups_v1(id) ON DELETE CASCADE, user_id uuid NOT NULL, status text NOT NULL, shared_msts text[] NOT NULL DEFAULT '{}', PRIMARY KEY (group_id, user_id));
REVOKE ALL ON TABLE public.autotax_share_members_v1 FROM PUBLIC;
-- ADAPTED stub trigger function (definition not captured): autotax_cloud_private.track_mst_grace
CREATE OR REPLACE FUNCTION autotax_cloud_private.track_mst_grace() RETURNS trigger LANGUAGE plpgsql AS $f$BEGIN RETURN COALESCE(NEW, OLD); END$f$;
REVOKE ALL ON FUNCTION autotax_cloud_private.track_mst_grace() FROM PUBLIC;
-- ADAPTED stub trigger function (definition not captured): public.autotax_allocate_mst_renewal_v120
CREATE OR REPLACE FUNCTION public.autotax_allocate_mst_renewal_v120() RETURNS trigger LANGUAGE plpgsql AS $f$BEGIN RETURN COALESCE(NEW, OLD); END$f$;
REVOKE ALL ON FUNCTION public.autotax_allocate_mst_renewal_v120() FROM PUBLIC;
-- ADAPTED stub trigger function (definition not captured): public.autotax_apply_package_validity_v118
CREATE OR REPLACE FUNCTION public.autotax_apply_package_validity_v118() RETURNS trigger LANGUAGE plpgsql AS $f$BEGIN RETURN COALESCE(NEW, OLD); END$f$;
REVOKE ALL ON FUNCTION public.autotax_apply_package_validity_v118() FROM PUBLIC;
-- ADAPTED stub trigger function (definition not captured): public.autotax_combo_companion_lot_v118
CREATE OR REPLACE FUNCTION public.autotax_combo_companion_lot_v118() RETURNS trigger LANGUAGE plpgsql AS $f$BEGIN RETURN COALESCE(NEW, OLD); END$f$;
REVOKE ALL ON FUNCTION public.autotax_combo_companion_lot_v118() FROM PUBLIC;
-- ADAPTED stub trigger function (definition not captured): public.autotax_combo_suspend_companion_v118
CREATE OR REPLACE FUNCTION public.autotax_combo_suspend_companion_v118() RETURNS trigger LANGUAGE plpgsql AS $f$BEGIN RETURN COALESCE(NEW, OLD); END$f$;
REVOKE ALL ON FUNCTION public.autotax_combo_suspend_companion_v118() FROM PUBLIC;
CREATE TABLE "public"."addon_mst_assignments" (
  "id" bigint GENERATED BY DEFAULT AS IDENTITY NOT NULL,
  "user_id" uuid NOT NULL,
  "mst" text NOT NULL,
  "assigned_at" timestamp with time zone DEFAULT now() NOT NULL,
  "display_name" text DEFAULT ''::text NOT NULL,
  "password_updated_at" timestamp with time zone,
  "name_verified_at" timestamp with time zone,
  "mst_allowed" boolean DEFAULT false NOT NULL
);
ALTER TABLE "public"."addon_mst_assignments" OWNER TO "postgres";
ALTER TABLE "public"."addon_mst_assignments" ADD CONSTRAINT "addon_mst_assignments_display_name_length" CHECK ((char_length(display_name) <= 120));
ALTER TABLE "public"."addon_mst_assignments" ADD CONSTRAINT "addon_mst_assignments_pkey" PRIMARY KEY (id);
ALTER TABLE "public"."addon_mst_assignments" ADD CONSTRAINT "addon_mst_assignments_user_id_mst_key" UNIQUE (user_id, mst);
CREATE TABLE "public"."addon_mst_password_v118" (
  "user_id" uuid NOT NULL,
  "mst" text NOT NULL,
  "iv" text,
  "ciphertext" text,
  "key_version" integer DEFAULT 1 NOT NULL,
  "updated_at" timestamp with time zone DEFAULT now() NOT NULL,
  "identity_iv" text,
  "identity_ciphertext" text
);
ALTER TABLE "public"."addon_mst_password_v118" OWNER TO "postgres";
ALTER TABLE "public"."addon_mst_password_v118" ADD CONSTRAINT "addon_mst_password_v118_ciphertext_check" CHECK (((length(ciphertext) >= 24) AND (length(ciphertext) <= 1500)));
ALTER TABLE "public"."addon_mst_password_v118" ADD CONSTRAINT "addon_mst_password_v118_iv_check" CHECK (((length(iv) >= 16) AND (length(iv) <= 60)));
ALTER TABLE "public"."addon_mst_password_v118" ADD CONSTRAINT "addon_mst_password_v118_mst_check" CHECK ((mst ~ '^([0-9]{10}|[0-9]{12}|[0-9]{13})$'::text));
ALTER TABLE "public"."addon_mst_password_v118" ADD CONSTRAINT "addon_mst_password_v118_pkey" PRIMARY KEY (user_id, mst);
ALTER TABLE "public"."addon_mst_password_v118" ADD CONSTRAINT "mst_vault_identity_length_v2" CHECK (((identity_iv IS NULL) OR ((length(identity_iv) = 16) AND ((length(identity_ciphertext) >= 24) AND (length(identity_ciphertext) <= 8192)))));
ALTER TABLE "public"."addon_mst_password_v118" ADD CONSTRAINT "mst_vault_identity_pair_v2" CHECK (((identity_iv IS NULL) = (identity_ciphertext IS NULL)));
ALTER TABLE "public"."addon_mst_password_v118" ADD CONSTRAINT "mst_vault_key_epoch_v2" CHECK ((key_version >= 1));
ALTER TABLE "public"."addon_mst_password_v118" ADD CONSTRAINT "mst_vault_nonempty_v2" CHECK (((ciphertext IS NOT NULL) OR (identity_ciphertext IS NOT NULL)));
ALTER TABLE "public"."addon_mst_password_v118" ADD CONSTRAINT "mst_vault_password_pair_v2" CHECK (((iv IS NULL) = (ciphertext IS NULL)));
CREATE TABLE "public"."addon_package_lots" (
  "id" uuid DEFAULT gen_random_uuid() NOT NULL,
  "user_id" uuid NOT NULL,
  "package_code" text NOT NULL,
  "family" text NOT NULL,
  "quantity" integer NOT NULL,
  "remaining" integer NOT NULL,
  "price_snapshot" bigint NOT NULL,
  "starts_at" timestamp with time zone DEFAULT now() NOT NULL,
  "expires_at" timestamp with time zone,
  "order_id" uuid,
  "created_at" timestamp with time zone DEFAULT now() NOT NULL,
  "grant_kind" text DEFAULT 'paid'::text NOT NULL
);
ALTER TABLE "public"."addon_package_lots" OWNER TO "postgres";
ALTER TABLE "public"."addon_package_lots" ADD CONSTRAINT "addon_package_lots_family_check" CHECK ((family = ANY (ARRAY['invoice'::text, 'mst'::text, 'storage'::text])));
ALTER TABLE "public"."addon_package_lots" ADD CONSTRAINT "addon_package_lots_grant_kind_check" CHECK ((grant_kind = ANY (ARRAY['paid'::text, 'gift'::text, 'trial'::text])));
ALTER TABLE "public"."addon_package_lots" ADD CONSTRAINT "addon_package_lots_order_id_key" UNIQUE (order_id);
ALTER TABLE "public"."addon_package_lots" ADD CONSTRAINT "addon_package_lots_pkey" PRIMARY KEY (id);
ALTER TABLE "public"."addon_package_lots" ADD CONSTRAINT "addon_package_lots_quantity_check" CHECK ((quantity > 0));
ALTER TABLE "public"."addon_package_lots" ADD CONSTRAINT "addon_package_lots_remaining_check" CHECK ((remaining >= 0));
CREATE TABLE "public"."addon_profiles" (
  "user_id" uuid NOT NULL,
  "email" text NOT NULL,
  "display_name" text,
  "created_at" timestamp with time zone DEFAULT now() NOT NULL,
  "mst_vault_epoch" integer DEFAULT 1 NOT NULL
);
ALTER TABLE "public"."addon_profiles" OWNER TO "postgres";
ALTER TABLE "public"."addon_profiles" ADD CONSTRAINT "addon_profiles_mst_vault_epoch_check" CHECK ((mst_vault_epoch >= 1));
ALTER TABLE "public"."addon_profiles" ADD CONSTRAINT "addon_profiles_pkey" PRIMARY KEY (user_id);
CREATE TABLE "public"."addon_usage_modes" (
  "user_id" uuid NOT NULL,
  "mode" text NOT NULL,
  "updated_at" timestamp with time zone DEFAULT now() NOT NULL
);
ALTER TABLE "public"."addon_usage_modes" OWNER TO "postgres";
ALTER TABLE "public"."addon_usage_modes" ADD CONSTRAINT "addon_usage_modes_mode_check" CHECK ((mode = ANY (ARRAY['invoice'::text, 'mst'::text])));
ALTER TABLE "public"."addon_usage_modes" ADD CONSTRAINT "addon_usage_modes_pkey" PRIMARY KEY (user_id);
CREATE TABLE "public"."autotax_mst_consent_v128" (
  "user_id" uuid NOT NULL,
  "mst" text NOT NULL,
  "choice" boolean NOT NULL,
  "decided_at" timestamp with time zone DEFAULT now() NOT NULL
);
ALTER TABLE "public"."autotax_mst_consent_v128" OWNER TO "postgres";
ALTER TABLE "public"."autotax_mst_consent_v128" ADD CONSTRAINT "autotax_mst_consent_v128_mst_check" CHECK ((mst ~ '^(?:[0-9]{10}|[0-9]{12}|[0-9]{13})$'::text));
ALTER TABLE "public"."autotax_mst_consent_v128" ADD CONSTRAINT "autotax_mst_consent_v128_pkey" PRIMARY KEY (user_id, mst);
CREATE TABLE "auth"."sessions" (
  "id" uuid NOT NULL,
  "user_id" uuid NOT NULL,
  "created_at" timestamp with time zone,
  "updated_at" timestamp with time zone,
  "factor_id" uuid,
  "aal" auth.aal_level,
  "not_after" timestamp with time zone,
  "refreshed_at" timestamp without time zone,
  "user_agent" text,
  "ip" inet,
  "tag" text,
  "oauth_client_id" uuid,
  "refresh_token_hmac_key" text,
  "refresh_token_counter" bigint,
  "scopes" text
);
ALTER TABLE "auth"."sessions" OWNER TO "supabase_auth_admin";
ALTER TABLE "auth"."sessions" ADD CONSTRAINT "sessions_pkey" PRIMARY KEY (id);
ALTER TABLE "auth"."sessions" ADD CONSTRAINT "sessions_scopes_length" CHECK ((char_length(scopes) <= 4096));
SET search_path TO public; ALTER TABLE "public"."addon_mst_assignments" ADD CONSTRAINT "addon_mst_assignments_user_id_fkey" FOREIGN KEY (user_id) REFERENCES auth.users(id) ON DELETE CASCADE; RESET search_path;
SET search_path TO public; ALTER TABLE "public"."addon_mst_password_v118" ADD CONSTRAINT "addon_mst_password_v118_user_id_fkey" FOREIGN KEY (user_id) REFERENCES auth.users(id) ON DELETE CASCADE; RESET search_path;
SET search_path TO public; ALTER TABLE "public"."addon_package_lots" ADD CONSTRAINT "addon_package_lots_order_id_fkey" FOREIGN KEY (order_id) REFERENCES addon_orders(id); RESET search_path;
SET search_path TO public; ALTER TABLE "public"."addon_package_lots" ADD CONSTRAINT "addon_package_lots_package_code_fkey" FOREIGN KEY (package_code) REFERENCES addon_package_catalog(code); RESET search_path;
SET search_path TO public; ALTER TABLE "public"."addon_package_lots" ADD CONSTRAINT "addon_package_lots_user_id_fkey" FOREIGN KEY (user_id) REFERENCES auth.users(id) ON DELETE CASCADE; RESET search_path;
SET search_path TO public; ALTER TABLE "public"."addon_profiles" ADD CONSTRAINT "addon_profiles_user_id_fkey" FOREIGN KEY (user_id) REFERENCES auth.users(id) ON DELETE CASCADE; RESET search_path;
SET search_path TO public; ALTER TABLE "public"."addon_usage_modes" ADD CONSTRAINT "addon_usage_modes_user_id_fkey" FOREIGN KEY (user_id) REFERENCES auth.users(id) ON DELETE CASCADE; RESET search_path;
SET search_path TO public; ALTER TABLE "public"."autotax_mst_consent_v128" ADD CONSTRAINT "autotax_mst_consent_v128_user_id_fkey" FOREIGN KEY (user_id) REFERENCES auth.users(id) ON DELETE CASCADE; RESET search_path;
SET search_path TO public; ALTER TABLE "auth"."sessions" ADD CONSTRAINT "sessions_oauth_client_id_fkey" FOREIGN KEY (oauth_client_id) REFERENCES auth.oauth_clients(id) ON DELETE CASCADE; RESET search_path;
SET search_path TO public; ALTER TABLE "auth"."sessions" ADD CONSTRAINT "sessions_user_id_fkey" FOREIGN KEY (user_id) REFERENCES auth.users(id) ON DELETE CASCADE; RESET search_path;
-- EXACT definition public.addon_admin_reset_vault(p_user_id uuid) md5=aa2b0f711e8c924c763b4032748f1b79
CREATE OR REPLACE FUNCTION public.addon_admin_reset_vault(p_user_id uuid)
 RETURNS bigint
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public', 'auth'
AS $function$
DECLARE new_generation bigint;
BEGIN
  IF (SELECT auth.uid()) IS NULL OR NOT public.addon_is_admin() THEN
    RAISE EXCEPTION 'admin_required';
  END IF;
  IF p_user_id IS NULL OR NOT EXISTS(SELECT 1 FROM auth.users WHERE id=p_user_id) THEN
    RAISE EXCEPTION 'user_not_found';
  END IF;
  INSERT INTO public.addon_vault_reset_state(user_id,generation,updated_at)
    VALUES (p_user_id,1,now())
  ON CONFLICT (user_id) DO UPDATE
    SET generation=public.addon_vault_reset_state.generation+1,updated_at=now()
  RETURNING generation INTO new_generation;
  INSERT INTO public.addon_audit_logs(actor_id,target_user_id,action,details)
    VALUES(auth.uid(),p_user_id,'vault_reset_requested',
      jsonb_build_object('generation',new_generation,
        'note','Reset notification only. Local AES-GCM passwords cannot be decrypted/recovered.'));
  RETURN new_generation;
END;
$function$;
ALTER FUNCTION "public"."addon_admin_reset_vault"(p_user_id uuid) OWNER TO "postgres";
REVOKE ALL ON FUNCTION "public"."addon_admin_reset_vault"(p_user_id uuid) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION "public"."addon_admin_reset_vault"(p_user_id uuid) TO "postgres";
GRANT EXECUTE ON FUNCTION "public"."addon_admin_reset_vault"(p_user_id uuid) TO "service_role";
-- EXACT definition public.addon_register_gdt_signin_v115(p_mst text) md5=0a219f14885b9188ccc5a47b361bf4a6
CREATE OR REPLACE FUNCTION public.addon_register_gdt_signin_v115(p_mst text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare
 u uuid:=auth.uid();
 m text:=regexp_replace(coalesce(p_mst,''),'[^0-9]','','g');
 current_mode text;
 cap int:=0;
 used int:=0;
 is_allowed boolean:=false;
 is_trial_only boolean:=false;
 owner_id uuid;
 warning text:='';
begin
 if u is null then raise exception 'authentication_required'; end if;
 if m !~ '^([0-9]{10}|[0-9]{12}|[0-9]{13})$' then raise exception 'invalid_mst'; end if;
 perform pg_advisory_xact_lock(hashtextextended(u::text,0));
 insert into public.addon_mst_assignments(user_id,mst,mst_allowed)
 values(u,m,false) on conflict (user_id,mst) do nothing;
 select coalesce((select mode from public.addon_usage_modes where user_id=u),'mst')
 into current_mode;
 select mst_allowed into is_allowed from public.addon_mst_assignments
 where user_id=u and mst=m;
 if current_mode <> 'mst' then
  return jsonb_build_object('success',true,'mst',m,'mode',current_mode,
    'allowed',is_allowed,'auto_granted',false,'warning','invoice_mode_no_mst_grant');
 end if;
 select coalesce(sum(quantity),0)::int into cap
 from public.addon_package_lots where user_id=u and family='mst'
  and (expires_at is null or expires_at>now());
 select count(*) into used from public.addon_mst_assignments
 where user_id=u and mst_allowed=true;
 if is_allowed then
  return jsonb_build_object('success',true,'mst',m,'mode',current_mode,
   'allowed',true,'auto_granted',false,'capacity',cap,'used',used);
 end if;
 if cap=0 or used>=cap then
  return jsonb_build_object('success',true,'mst',m,'mode',current_mode,
   'allowed',false,'auto_granted',false,'warning','mst_capacity_reached',
   'capacity',cap,'used',used);
 end if;
 select not exists(select 1 from public.addon_package_lots
  where user_id=u and family='mst' and grant_kind<>'trial'
   and (expires_at is null or expires_at>now())) into is_trial_only;
 if is_trial_only then
  perform pg_advisory_xact_lock(hashtextextended('trial-mst:'||m,20));
  select first_user_id into owner_id from public.addon_trial_mst_registry
  where mst=m;
  if owner_id is not null and owner_id<>u then
   return jsonb_build_object('success',true,'mst',m,'mode',current_mode,
    'allowed',false,'auto_granted',false,'warning','trial_mst_already_used',
    'invoice_mode_available',true);
  end if;
  insert into public.addon_trial_mst_registry(mst,first_user_id)
  values(m,u) on conflict (mst) do nothing;
 end if;
 update public.addon_mst_assignments set mst_allowed=true
 where user_id=u and mst=m and mst_allowed=false;
 insert into public.addon_audit_logs(actor_id,target_user_id,action,details)
 values(u,u,'mst_auto_allowed_after_gdt_login_v115',
  jsonb_build_object('mst',m,'capacity',cap,'trial',is_trial_only));
 return jsonb_build_object('success',true,'mst',m,'mode',current_mode,
  'allowed',true,'auto_granted',true,'capacity',cap,'used',used+1);
end
$function$;
ALTER FUNCTION "public"."addon_register_gdt_signin_v115"(p_mst text) OWNER TO "postgres";
REVOKE ALL ON FUNCTION "public"."addon_register_gdt_signin_v115"(p_mst text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION "public"."addon_register_gdt_signin_v115"(p_mst text) TO "postgres";
GRANT EXECUTE ON FUNCTION "public"."addon_register_gdt_signin_v115"(p_mst text) TO "authenticated";
GRANT EXECUTE ON FUNCTION "public"."addon_register_gdt_signin_v115"(p_mst text) TO "service_role";
-- EXACT definition public.addon_remove_mst_profile_v113(p_mst text, p_confirm boolean) md5=5276aa288d2c3e6bb3729b4703addeda
CREATE OR REPLACE FUNCTION public.addon_remove_mst_profile_v113(p_mst text, p_confirm boolean DEFAULT false)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare u uuid:=auth.uid();
 m text:=regexp_replace(coalesce(p_mst,''),'[^0-9]','','g');
 deleted_items int:=0;
begin
 if u is null then raise exception 'authentication_required'; end if;
 if not p_confirm then raise exception 'confirm_profile_history_deletion_required'; end if;
 if m !~ '^([0-9]{10}|[0-9]{12}|[0-9]{13})$' then raise exception 'invalid_mst'; end if;
 perform pg_advisory_xact_lock(hashtextextended(u::text,0));
 if not exists(select 1 from public.addon_package_lots
    where user_id=u and grant_kind<>'trial'
      and (expires_at is null or expires_at>now())) then
  raise exception 'mst_delete_requires_active_paid_package';
 end if;
 delete from public.addon_mst_assignments where user_id=u and mst=m;
 if not found then raise exception 'mst_assignment_not_found'; end if;
 delete from public.addon_invoice_deductions where user_id=u and mst=m;
 get diagnostics deleted_items=row_count;
 insert into public.addon_audit_logs(actor_id,target_user_id,action,details)
 values(u,u,'mst_profile_removed_with_history_v115',
 jsonb_build_object('mst',m,'deleted_invoice_read_history',deleted_items,
 'refunded_quota',false));
 return jsonb_build_object('success',true,'mst',m,'deleted_history',deleted_items,
 'refunded_quota',false);
end
$function$;
ALTER FUNCTION "public"."addon_remove_mst_profile_v113"(p_mst text, p_confirm boolean) OWNER TO "postgres";
REVOKE ALL ON FUNCTION "public"."addon_remove_mst_profile_v113"(p_mst text, p_confirm boolean) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION "public"."addon_remove_mst_profile_v113"(p_mst text, p_confirm boolean) TO "postgres";
GRANT EXECUTE ON FUNCTION "public"."addon_remove_mst_profile_v113"(p_mst text, p_confirm boolean) TO "authenticated";
GRANT EXECUTE ON FUNCTION "public"."addon_remove_mst_profile_v113"(p_mst text, p_confirm boolean) TO "service_role";
-- EXACT definition public.addon_remove_mst_profile_v33(p_mst text) md5=c5b93ea3327a23fe7c3a1233ea9e3d9e
CREATE OR REPLACE FUNCTION public.addon_remove_mst_profile_v33(p_mst text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare
 v_user uuid:=auth.uid();
 v_mst text:=regexp_replace(coalesce(p_mst,''),'[^0-9]','','g');
 v_count int;
begin
 if v_user is null then raise exception 'authentication_required'; end if;
 if v_mst !~ '^([0-9]{10}|[0-9]{12}|[0-9]{13})$' then
  raise exception 'invalid_mst'; end if;
 perform pg_advisory_xact_lock(hashtextextended(v_user::text,0));
 delete from public.addon_mst_assignments where user_id=v_user and mst=v_mst;
 get diagnostics v_count=row_count;
 if v_count=0 then raise exception 'mst_assignment_not_found'; end if;
 insert into public.addon_audit_logs(actor_id,target_user_id,action,details)
 values(v_user,v_user,'mst_profile_removed_v33',jsonb_build_object('mst',v_mst));
 return jsonb_build_object('success',true,'mst',v_mst);
end $function$;
ALTER FUNCTION "public"."addon_remove_mst_profile_v33"(p_mst text) OWNER TO "postgres";
REVOKE ALL ON FUNCTION "public"."addon_remove_mst_profile_v33"(p_mst text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION "public"."addon_remove_mst_profile_v33"(p_mst text) TO "postgres";
GRANT EXECUTE ON FUNCTION "public"."addon_remove_mst_profile_v33"(p_mst text) TO "authenticated";
GRANT EXECUTE ON FUNCTION "public"."addon_remove_mst_profile_v33"(p_mst text) TO "service_role";
-- EXACT definition public.addon_set_allowed_msts_v115(p_msts text[]) md5=79064d854be853014410909be15e10ca
CREATE OR REPLACE FUNCTION public.addon_set_allowed_msts_v115(p_msts text[])
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare
 u uuid:=auth.uid(); chosen text[]; cap int; count_saved int; trial_only boolean; rec record;
begin
 if u is null then raise exception 'authentication_required'; end if;
 -- Whitelist management is independent of the active lookup mode.
 if p_msts is null then p_msts:=array[]::text[]; end if;
 if cardinality(p_msts)>10000 then raise exception 'too_many_msts'; end if;
 select coalesce(array_agg(distinct v order by v),array[]::text[]) into chosen
 from unnest(p_msts) t(v);
 if exists(select 1 from unnest(chosen) t(v) where v !~ '^([0-9]{10}|[0-9]{12}|[0-9]{13})$')
 then raise exception 'invalid_mst'; end if;
 perform pg_advisory_xact_lock(hashtextextended(u::text,0));
 select coalesce(sum(quantity),0)::int into cap from public.addon_package_lots
 where user_id=u and family='mst' and (expires_at is null or expires_at>now());
 if cardinality(chosen)>cap then raise exception 'mst_capacity_reached'; end if;
 select count(*) into count_saved from public.addon_mst_assignments
 where user_id=u and mst=any(chosen);
 if count_saved<>cardinality(chosen) then raise exception 'mst_profile_not_saved'; end if;
 select not exists(select 1 from public.addon_package_lots
  where user_id=u and family='mst' and grant_kind<>'trial'
   and (expires_at is null or expires_at>now())) into trial_only;
 if trial_only then
  for rec in select v from unnest(chosen) t(v) order by v loop
   perform pg_advisory_xact_lock(hashtextextended('trial-mst:'||rec.v,20));
   if exists(select 1 from public.addon_trial_mst_registry
    where mst=rec.v and first_user_id<>u) then
    raise exception 'trial_mst_already_used';
   end if;
   insert into public.addon_trial_mst_registry(mst,first_user_id)
   values(rec.v,u) on conflict(mst) do nothing;
  end loop;
 end if;
 update public.addon_mst_assignments set mst_allowed=(mst=any(chosen))
 where user_id=u and mst_allowed is distinct from (mst=any(chosen));
 insert into public.addon_audit_logs(actor_id,target_user_id,action,details)
 values(u,u,'mst_allowed_list_set_v115',jsonb_build_object(
  'msts',to_jsonb(chosen),'capacity',cap,'count',cardinality(chosen)));
 return jsonb_build_object('success',true,'msts',to_jsonb(chosen),
  'count',cardinality(chosen),'capacity',cap);
end
$function$;
ALTER FUNCTION "public"."addon_set_allowed_msts_v115"(p_msts text[]) OWNER TO "postgres";
REVOKE ALL ON FUNCTION "public"."addon_set_allowed_msts_v115"(p_msts text[]) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION "public"."addon_set_allowed_msts_v115"(p_msts text[]) TO "postgres";
GRANT EXECUTE ON FUNCTION "public"."addon_set_allowed_msts_v115"(p_msts text[]) TO "authenticated";
GRANT EXECUTE ON FUNCTION "public"."addon_set_allowed_msts_v115"(p_msts text[]) TO "service_role";
-- EXACT definition public.addon_start_dual_trial() md5=652c2bb968db650cf4bfdd663b5856c2
CREATE OR REPLACE FUNCTION public.addon_start_dual_trial()
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare u uuid:=auth.uid(); e text; expired timestamptz:=now()+interval '7 days';
begin
 if u is null then raise exception 'authentication_required'; end if;
 select lower(btrim(email)) into e from auth.users where id=u;
 if e is null or e='' then raise exception 'email_required'; end if;
 perform pg_advisory_xact_lock(hashtextextended('trial-email:'||e,20));
 perform pg_advisory_xact_lock(hashtextextended(u::text,0));
 if exists(select 1 from public.addon_trial_email_registry where email_normalized=e)
 then raise exception 'trial_email_already_used'; end if;
 if exists(select 1 from public.addon_package_lots where user_id=u)
 or exists(select 1 from public.addon_package_revocations where user_id=u)
 then raise exception 'existing_package_account_not_eligible_for_trial'; end if;
 if not exists(select 1 from public.addon_package_catalog where code='MST1' and family='mst')
 or not exists(select 1 from public.addon_package_catalog where code='T100' and family='invoice')
 then raise exception 'trial_catalog_package_missing'; end if;
 insert into public.addon_trial_email_registry(email_normalized,first_user_id) values(e,u);
 insert into public.addon_package_lots
  (user_id,package_code,family,quantity,remaining,price_snapshot,starts_at,expires_at,grant_kind)
 values (u,'MST1','mst',1,1,0,now(),expired,'trial'),
        (u,'T100','invoice',100,100,0,now(),expired,'trial');
 insert into public.addon_usage_modes(user_id,mode) values(u,'invoice')
 on conflict(user_id) do update set mode='invoice',updated_at=now();
 insert into public.addon_audit_logs(actor_id,target_user_id,action,details)
 values(u,u,'trial_dual_started_v113',jsonb_build_object('mst_limit',1,'invoice_limit',100,'expires_at',expired));
 return jsonb_build_object('success',true,'mst_limit',1,'invoice_limit',100,
  'expires_at',expired,'days',7,'mode','invoice');
end
$function$;
ALTER FUNCTION "public"."addon_start_dual_trial"() OWNER TO "postgres";
REVOKE ALL ON FUNCTION "public"."addon_start_dual_trial"() FROM PUBLIC;
GRANT EXECUTE ON FUNCTION "public"."addon_start_dual_trial"() TO "postgres";
GRANT EXECUTE ON FUNCTION "public"."addon_start_dual_trial"() TO "authenticated";
GRANT EXECUTE ON FUNCTION "public"."addon_start_dual_trial"() TO "service_role";
-- EXACT definition public.addon_unlink_mst(p_mst text, p_user_id uuid) md5=18b23c5815d7c15d80d72227ef59c669
CREATE OR REPLACE FUNCTION public.addon_unlink_mst(p_mst text, p_user_id uuid DEFAULT NULL::uuid)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public', 'auth'
AS $function$
declare actor uuid:=auth.uid(); target uuid; m text; deleted_count int; admin_mode boolean;
begin
 if actor is null then raise exception 'authentication_required'; end if;
 admin_mode:=public.addon_is_admin();
 target:=coalesce(p_user_id,actor);
 if target<>actor and not admin_mode then raise exception 'admin_required'; end if;
 if not admin_mode then
  if not exists(select 1 from public.addon_package_lots where user_id=target and family='mst'
   and (expires_at is null or expires_at>now())) then
   raise exception 'mst_unlink_requires_active_package';
  end if;
 end if;
 m:=upper(regexp_replace(coalesce(p_mst,''),'[[:space:]-]','','g'));
 if m='' then raise exception 'mst_required'; end if;
 perform pg_advisory_xact_lock(hashtextextended(target::text,0));
 delete from public.addon_mst_assignments where user_id=target and mst=m;
 get diagnostics deleted_count=row_count;
 if deleted_count=0 then raise exception 'mst_assignment_not_found'; end if;
 insert into public.addon_audit_logs(actor_id,target_user_id,action,details)
 values(actor,target,'mst_assignment_removed',jsonb_build_object('mst',m,'by_admin',admin_mode));
 -- Historical trial identity remains reserved, preventing trial farming.
 return jsonb_build_object('success',true,'mst',m);
end $function$;
ALTER FUNCTION "public"."addon_unlink_mst"(p_mst text, p_user_id uuid) OWNER TO "postgres";
REVOKE ALL ON FUNCTION "public"."addon_unlink_mst"(p_mst text, p_user_id uuid) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION "public"."addon_unlink_mst"(p_mst text, p_user_id uuid) TO "postgres";
GRANT EXECUTE ON FUNCTION "public"."addon_unlink_mst"(p_mst text, p_user_id uuid) TO "authenticated";
GRANT EXECUTE ON FUNCTION "public"."addon_unlink_mst"(p_mst text, p_user_id uuid) TO "service_role";
-- EXACT definition public.autotax_admin_customer_activity_v209(p_user_id uuid, p_page integer, p_filter text) md5=23f6eb8c52fc41ddac6eb35c65b643f1
CREATE OR REPLACE FUNCTION public.autotax_admin_customer_activity_v209(p_user_id uuid, p_page integer DEFAULT 1, p_filter text DEFAULT 'all'::text)
 RETURNS jsonb
 LANGUAGE plpgsql
 STABLE SECURITY DEFINER
 SET search_path TO ''
AS $function$
DECLARE
 actor uuid:=auth.uid();
 page_num integer:=greatest(1,least(coalesce(p_page,1),100000));
 result jsonb;
BEGIN
 IF actor IS NULL OR NOT EXISTS(SELECT 1 FROM public.addon_admins a WHERE a.user_id=actor)
 THEN RAISE EXCEPTION 'admin_required';END IF;
 IF p_user_id IS NULL THEN RAISE EXCEPTION 'user_required';END IF;
 IF coalesce(p_filter,'') NOT IN ('all','packages','consumption')
 THEN RAISE EXCEPTION 'invalid_activity_filter';END IF;
 WITH all_events AS (
  SELECT l.created_at AS occurred_at,l.id::text AS event_key,'package'::text AS category,
    pg_catalog.jsonb_build_object(
    'category','package','event_type','package_granted','occurred_at',l.created_at,
    'lot_id',l.id,'package_code',l.package_code,'family',l.family,'grant_kind',l.grant_kind,
    'quantity',l.quantity,'remaining',l.remaining,'expires_at',l.expires_at,
    'revoked',false,'can_restore',false,'status',
    CASE WHEN l.expires_at IS NOT NULL AND l.expires_at<=now() THEN 'expired'
      WHEN l.family='invoice' AND l.remaining<=0 THEN 'used_up'
      ELSE 'active' END,
    'order_id',l.order_id,'revoke_reason',null) AS payload
  FROM public.addon_package_lots l WHERE l.user_id=p_user_id
  UNION ALL
  SELECT r.revoked_at,r.lot_id::text,'package',
    pg_catalog.jsonb_build_object(
    'category','package','event_type','package_revoked','occurred_at',r.revoked_at,
    'lot_id',r.lot_id,'package_code',r.package_code,
    'family',r.lot_snapshot->>'family','grant_kind',r.lot_snapshot->>'grant_kind',
    'quantity',(r.lot_snapshot->>'quantity')::integer,
    'remaining',(r.lot_snapshot->>'remaining')::integer,
    'expires_at',(r.lot_snapshot->>'expires_at')::timestamptz,
    'revoked',true,'can_restore',NOT (
      r.lot_snapshot->>'family'='mst' AND
      (r.lot_snapshot->>'expires_at')::timestamptz<=now()),
    'status','revoked','order_id',r.order_id,'revoke_reason',r.revoke_reason)
  FROM public.addon_package_revocations r
  WHERE r.user_id=p_user_id AND r.restored_at IS NULL
  UNION ALL
  SELECT d.deducted_at,'debit-'||d.id::text,'consumption',
    pg_catalog.jsonb_build_object(
    'category','consumption','event_type','invoice_deducted','occurred_at',d.deducted_at,
    'mst',d.mst,'direction',d.direction,'form_code',d.form_code,
    'series',d.series,'invoice_number',d.invoice_number)
  FROM public.addon_invoice_deductions d WHERE d.user_id=p_user_id
  UNION ALL
  SELECT s.first_read_at,'seen-'||pg_catalog.md5(s.mst||':'||s.form_code||':'||s.series||':'||s.invoice_number),
   'consumption',pg_catalog.jsonb_build_object(
    'category','consumption','event_type','invoice_seen','occurred_at',s.first_read_at,
    'mst',s.mst,'form_code',s.form_code,'series',s.series,
    'invoice_number',s.invoice_number,'first_mode',s.first_mode)
  FROM public.addon_invoice_seen_v117 s WHERE s.user_id=p_user_id

 ), stats AS (
  SELECT count(*)::bigint total,
    count(*) FILTER(WHERE category='package')::bigint package_events,
    count(*) FILTER(WHERE category='consumption')::bigint consumption_events
  FROM all_events
 ), filtered AS (
  SELECT * FROM all_events
  WHERE p_filter='all' OR
    (p_filter='packages' AND category='package') OR
    (p_filter='consumption' AND category='consumption')
 ), filtered_stats AS (SELECT count(*)::bigint total FROM filtered),
 page_rows AS (
  SELECT * FROM filtered ORDER BY occurred_at DESC,event_key DESC
  LIMIT 10 OFFSET (page_num-1)*10
 )
 SELECT pg_catalog.jsonb_build_object(
  'page',page_num,'page_size',10,'total',f.total,
  'pages',greatest(1,ceil(f.total::numeric/10)::integer),
  'package_events',s.package_events,'consumption_events',s.consumption_events,
  'items',coalesce((
    SELECT pg_catalog.jsonb_agg(r.payload ORDER BY r.occurred_at DESC,r.event_key DESC)
    FROM page_rows r),'[]'::jsonb)
 ) INTO result FROM filtered_stats f CROSS JOIN stats s;
 RETURN result;
END;
$function$;
ALTER FUNCTION "public"."autotax_admin_customer_activity_v209"(p_user_id uuid, p_page integer, p_filter text) OWNER TO "postgres";
REVOKE ALL ON FUNCTION "public"."autotax_admin_customer_activity_v209"(p_user_id uuid, p_page integer, p_filter text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION "public"."autotax_admin_customer_activity_v209"(p_user_id uuid, p_page integer, p_filter text) TO PUBLIC;
GRANT EXECUTE ON FUNCTION "public"."autotax_admin_customer_activity_v209"(p_user_id uuid, p_page integer, p_filter text) TO "postgres";
GRANT EXECUTE ON FUNCTION "public"."autotax_admin_customer_activity_v209"(p_user_id uuid, p_page integer, p_filter text) TO "anon";
GRANT EXECUTE ON FUNCTION "public"."autotax_admin_customer_activity_v209"(p_user_id uuid, p_page integer, p_filter text) TO "authenticated";
GRANT EXECUTE ON FUNCTION "public"."autotax_admin_customer_activity_v209"(p_user_id uuid, p_page integer, p_filter text) TO "service_role";
-- EXACT definition public.autotax_admin_customer_consumption_v206(p_user_id uuid, p_page integer) md5=5249d34c31ab722c669e3c5950c69bdd
CREATE OR REPLACE FUNCTION public.autotax_admin_customer_consumption_v206(p_user_id uuid, p_page integer DEFAULT 1)
 RETURNS jsonb
 LANGUAGE plpgsql
 STABLE SECURITY DEFINER
 SET search_path TO ''
AS $function$
DECLARE
  actor uuid:=auth.uid();
  requested_page integer:=greatest(1,least(coalesce(p_page,1),100000));
  result jsonb;
BEGIN
 IF actor IS NULL OR NOT EXISTS(SELECT 1 FROM public.addon_admins a WHERE a.user_id=actor)
 THEN RAISE EXCEPTION 'admin_required'; END IF;
 IF p_user_id IS NULL THEN RAISE EXCEPTION 'user_required'; END IF;
 WITH events AS (
  SELECT 'invoice_deducted'::text AS event_type,d.deducted_at AS occurred_at,
    d.mst,d.direction,d.form_code,d.series,d.invoice_number,
    null::text AS first_mode
  FROM public.addon_invoice_deductions d WHERE d.user_id=p_user_id
  UNION ALL
  SELECT 'invoice_seen',s.first_read_at,s.mst,null::text,s.form_code,
    s.series,s.invoice_number,s.first_mode
  FROM public.addon_invoice_seen_v117 s WHERE s.user_id=p_user_id

 ), meta AS (
  SELECT count(*)::bigint AS total,
    count(*) FILTER(WHERE event_type='invoice_deducted')::bigint AS personal_deductions,
    count(*) FILTER(WHERE event_type='invoice_seen')::bigint AS invoice_reads
  FROM events
 ), page_rows AS (
  SELECT * FROM events ORDER BY occurred_at DESC,event_type,mst,invoice_number
  LIMIT 10 OFFSET (requested_page-1)*10
 )
 SELECT pg_catalog.jsonb_build_object(
  'page',requested_page,
  'page_size',10,
  'total',m.total,
  'pages',greatest(1,ceil(m.total::numeric/10)::integer),
  'personal_deductions',m.personal_deductions,
  'invoice_reads',m.invoice_reads,
  'items',coalesce((SELECT pg_catalog.jsonb_agg(
    pg_catalog.jsonb_build_object(
      'event_type',r.event_type,'occurred_at',r.occurred_at,
      'mst',r.mst,'direction',r.direction,'form_code',r.form_code,
      'series',r.series,'invoice_number',r.invoice_number,
      'first_mode',r.first_mode
    ) ORDER BY r.occurred_at DESC,r.event_type,r.mst,r.invoice_number)
    FROM page_rows r),'[]'::jsonb)
 ) INTO result FROM meta m;
 RETURN result;
END;
$function$;
ALTER FUNCTION "public"."autotax_admin_customer_consumption_v206"(p_user_id uuid, p_page integer) OWNER TO "postgres";
REVOKE ALL ON FUNCTION "public"."autotax_admin_customer_consumption_v206"(p_user_id uuid, p_page integer) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION "public"."autotax_admin_customer_consumption_v206"(p_user_id uuid, p_page integer) TO PUBLIC;
GRANT EXECUTE ON FUNCTION "public"."autotax_admin_customer_consumption_v206"(p_user_id uuid, p_page integer) TO "postgres";
GRANT EXECUTE ON FUNCTION "public"."autotax_admin_customer_consumption_v206"(p_user_id uuid, p_page integer) TO "anon";
GRANT EXECUTE ON FUNCTION "public"."autotax_admin_customer_consumption_v206"(p_user_id uuid, p_page integer) TO "authenticated";
GRANT EXECUTE ON FUNCTION "public"."autotax_admin_customer_consumption_v206"(p_user_id uuid, p_page integer) TO "service_role";
-- EXACT definition public.autotax_admin_hard_delete_v211(p_actor uuid, p_target uuid, p_expected_email text, p_confirmation text, p_execute boolean) md5=b16b8756d459269e5832b79f8322891f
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
ALTER FUNCTION "public"."autotax_admin_hard_delete_v211"(p_actor uuid, p_target uuid, p_expected_email text, p_confirmation text, p_execute boolean) OWNER TO "postgres";
REVOKE ALL ON FUNCTION "public"."autotax_admin_hard_delete_v211"(p_actor uuid, p_target uuid, p_expected_email text, p_confirmation text, p_execute boolean) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION "public"."autotax_admin_hard_delete_v211"(p_actor uuid, p_target uuid, p_expected_email text, p_confirmation text, p_execute boolean) TO PUBLIC;
GRANT EXECUTE ON FUNCTION "public"."autotax_admin_hard_delete_v211"(p_actor uuid, p_target uuid, p_expected_email text, p_confirmation text, p_execute boolean) TO "postgres";
GRANT EXECUTE ON FUNCTION "public"."autotax_admin_hard_delete_v211"(p_actor uuid, p_target uuid, p_expected_email text, p_confirmation text, p_execute boolean) TO "anon";
GRANT EXECUTE ON FUNCTION "public"."autotax_admin_hard_delete_v211"(p_actor uuid, p_target uuid, p_expected_email text, p_confirmation text, p_execute boolean) TO "authenticated";
GRANT EXECUTE ON FUNCTION "public"."autotax_admin_hard_delete_v211"(p_actor uuid, p_target uuid, p_expected_email text, p_confirmation text, p_execute boolean) TO "service_role";
-- EXACT definition public.autotax_mst_consent_decide_v128(p_mst text, p_grant boolean) md5=fd05b5018fb98cb405320f762ad9d1e8
CREATE OR REPLACE FUNCTION public.autotax_mst_consent_decide_v128(p_mst text, p_grant boolean)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare
 u uuid:=auth.uid(); m text:=regexp_replace(coalesce(p_mst,''),'[^0-9]','','g');
 v_grant jsonb;v_allowed boolean;v_existing boolean;v_current text[];
begin
 if u is null then raise exception 'authentication_required';end if;
 if m !~ '^(?:[0-9]{10}|[0-9]{12}|[0-9]{13})$' or p_grant is null
 then raise exception 'invalid_mst_or_choice';end if;
 perform pg_advisory_xact_lock(hashtextextended('consent-mst:'||u::text||':'||m,0));
 select exists(select 1 from public.addon_mst_assignments
   where user_id=u and mst=m and mst_allowed=true)
    or public.autotax_share_authorized_v1(m)
 into v_allowed;
 if v_allowed then return jsonb_build_object('mst',m,'allowed',true,'already_allowed',true);end if;
 select exists(select 1 from public.autotax_mst_consent_v128 where user_id=u and mst=m) into v_existing;
 if v_existing then return public.autotax_mst_consent_status_v128(m);end if;
 if p_grant then
   -- Do not consume the consent forever before the actual MST grant has
   -- succeeded. This RPC respects per-account capacity and trial registry,
   -- independent of the user's current invoice/MST mode.
   insert into public.addon_mst_assignments(user_id,mst,mst_allowed)
   values(u,m,false) on conflict(user_id,mst) do nothing;
   select coalesce(array_agg(a.mst order by a.mst),array[]::text[])
   into v_current from public.addon_mst_assignments a
   where a.user_id=u and a.mst_allowed;
   v_grant:=public.addon_set_allowed_msts_v115(v_current||array[m]);
   if (v_grant->>'success')::boolean is distinct from true then
     raise exception 'mst_grant_failed';
   end if;
 end if;
 insert into public.autotax_mst_consent_v128(user_id,mst,choice) values(u,m,p_grant);
 return jsonb_build_object('mst',m,'allowed',p_grant,'asked',true,'choice',p_grant);
end $function$;
ALTER FUNCTION "public"."autotax_mst_consent_decide_v128"(p_mst text, p_grant boolean) OWNER TO "postgres";
REVOKE ALL ON FUNCTION "public"."autotax_mst_consent_decide_v128"(p_mst text, p_grant boolean) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION "public"."autotax_mst_consent_decide_v128"(p_mst text, p_grant boolean) TO "postgres";
GRANT EXECUTE ON FUNCTION "public"."autotax_mst_consent_decide_v128"(p_mst text, p_grant boolean) TO "authenticated";
GRANT EXECUTE ON FUNCTION "public"."autotax_mst_consent_decide_v128"(p_mst text, p_grant boolean) TO "service_role";
-- EXACT definition public.autotax_mst_consent_status_v128(p_mst text) md5=b5dbf2a6df86746ed52bf7549f86837c
CREATE OR REPLACE FUNCTION public.autotax_mst_consent_status_v128(p_mst text)
 RETURNS jsonb
 LANGUAGE plpgsql
 STABLE SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare u uuid:=auth.uid();m text:=regexp_replace(coalesce(p_mst,''),'[^0-9]','','g');v_allowed boolean:=false;v_asked boolean:=false;v_choice boolean;
begin
 if u is null then raise exception 'authentication_required'; end if;
 if m !~ '^(?:[0-9]{10}|[0-9]{12}|[0-9]{13})$' then raise exception 'invalid_mst';end if;
 select exists(select 1 from public.addon_mst_assignments a
   where a.user_id=u and a.mst=m and a.mst_allowed=true)
    or public.autotax_share_authorized_v1(m)
 into v_allowed;
 select true,choice into v_asked,v_choice from public.autotax_mst_consent_v128
 where user_id=u and mst=m;
 return jsonb_build_object('mst',m,'allowed',v_allowed,
  'asked',coalesce(v_asked,false),'choice',v_choice,
  'should_ask',not v_allowed and not coalesce(v_asked,false));
end;
$function$;
ALTER FUNCTION "public"."autotax_mst_consent_status_v128"(p_mst text) OWNER TO "postgres";
REVOKE ALL ON FUNCTION "public"."autotax_mst_consent_status_v128"(p_mst text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION "public"."autotax_mst_consent_status_v128"(p_mst text) TO "postgres";
GRANT EXECUTE ON FUNCTION "public"."autotax_mst_consent_status_v128"(p_mst text) TO "authenticated";
GRANT EXECUTE ON FUNCTION "public"."autotax_mst_consent_status_v128"(p_mst text) TO "service_role";
-- EXACT definition public.autotax_order_cancelled_at_v136() md5=ff5b80d0f2e53dceb91eb8cb7be596b8
CREATE OR REPLACE FUNCTION public.autotax_order_cancelled_at_v136()
 RETURNS trigger
 LANGUAGE plpgsql
 SET search_path TO ''
AS $function$
begin
  if tg_op='INSERT' then
    if new.status in ('cancelled','canceled') then
      new.cancelled_at=clock_timestamp();
    end if;
  elsif new.status is distinct from old.status then
    if new.status in ('cancelled','canceled') then
      new.cancelled_at=clock_timestamp();
    else
      new.cancelled_at=null;
    end if;
  end if;
  return new;
end
$function$;
ALTER FUNCTION "public"."autotax_order_cancelled_at_v136"() OWNER TO "postgres";
REVOKE ALL ON FUNCTION "public"."autotax_order_cancelled_at_v136"() FROM PUBLIC;
GRANT EXECUTE ON FUNCTION "public"."autotax_order_cancelled_at_v136"() TO PUBLIC;
GRANT EXECUTE ON FUNCTION "public"."autotax_order_cancelled_at_v136"() TO "postgres";
GRANT EXECUTE ON FUNCTION "public"."autotax_order_cancelled_at_v136"() TO "anon";
GRANT EXECUTE ON FUNCTION "public"."autotax_order_cancelled_at_v136"() TO "authenticated";
GRANT EXECUTE ON FUNCTION "public"."autotax_order_cancelled_at_v136"() TO "service_role";
-- EXACT definition public.autotax_share_authorized_v1(p_mst text) md5=d7fa3499a3826c07f88a1d480be7e392
CREATE OR REPLACE FUNCTION public.autotax_share_authorized_v1(p_mst text)
 RETURNS boolean
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO ''
AS $function$
 select auth.uid() is not null and exists(
  select 1 from public.autotax_share_members_v1 m
  join public.autotax_share_groups_v1 g on g.id=m.group_id
  join public.addon_mst_assignments a
    on a.user_id=g.owner_id and a.mst=p_mst and a.mst_allowed=true
  where m.user_id=auth.uid() and m.status='active'
    and p_mst=any(m.shared_msts)
    and exists(select 1 from public.addon_package_lots l
      where l.user_id=g.owner_id and l.family='mst'
      and l.quantity>0 and (l.expires_at is null or l.expires_at>now()))
 );
$function$;
ALTER FUNCTION "public"."autotax_share_authorized_v1"(p_mst text) OWNER TO "postgres";
REVOKE ALL ON FUNCTION "public"."autotax_share_authorized_v1"(p_mst text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION "public"."autotax_share_authorized_v1"(p_mst text) TO "postgres";
GRANT EXECUTE ON FUNCTION "public"."autotax_share_authorized_v1"(p_mst text) TO "authenticated";
GRANT EXECUTE ON FUNCTION "public"."autotax_share_authorized_v1"(p_mst text) TO "service_role";
-- EXACT definition public.autotax_tracuu_no_mst_reset_v2() md5=b8fd87d03b62c05ca451ca7f63c4d448
CREATE OR REPLACE FUNCTION public.autotax_tracuu_no_mst_reset_v2()
 RETURNS trigger
 LANGUAGE plpgsql
 SET search_path TO ''
AS $function$
begin
  if old.bound_mst is not null and new.bound_mst is distinct from old.bound_mst then
    raise exception 'tracuu_mst_immutable';
  end if;
  return new;
end;
$function$;
ALTER FUNCTION "public"."autotax_tracuu_no_mst_reset_v2"() OWNER TO "postgres";
REVOKE ALL ON FUNCTION "public"."autotax_tracuu_no_mst_reset_v2"() FROM PUBLIC;
GRANT EXECUTE ON FUNCTION "public"."autotax_tracuu_no_mst_reset_v2"() TO PUBLIC;
GRANT EXECUTE ON FUNCTION "public"."autotax_tracuu_no_mst_reset_v2"() TO "postgres";
GRANT EXECUTE ON FUNCTION "public"."autotax_tracuu_no_mst_reset_v2"() TO "anon";
GRANT EXECUTE ON FUNCTION "public"."autotax_tracuu_no_mst_reset_v2"() TO "authenticated";
GRANT EXECUTE ON FUNCTION "public"."autotax_tracuu_no_mst_reset_v2"() TO "service_role";
-- EXACT definition public.autotax_vault_replace_v2(p_expected jsonb, p_rows jsonb, p_rotate boolean) md5=6a8395aa90fb51abec901668806fad65
CREATE OR REPLACE FUNCTION public.autotax_vault_replace_v2(p_expected jsonb, p_rows jsonb, p_rotate boolean DEFAULT false)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare u uuid:=auth.uid(); actual jsonb; e integer; next_e integer; item jsonb; m text; old_row jsonb;
begin
 if u is null then raise exception 'authentication_required'; end if;
 if p_expected is null or p_rows is null or jsonb_typeof(p_rows)<>'array' or jsonb_array_length(p_rows)>200 or p_rotate is null then raise exception 'invalid_vault_snapshot'; end if;
 perform pg_catalog.pg_advisory_xact_lock(pg_catalog.hashtextextended('mst-vault:'||u::text,0));
 actual:=public.autotax_vault_snapshot_v2();
 if actual is distinct from p_expected then raise exception 'vault_snapshot_conflict'; end if;
 e:=(actual->>'epoch')::integer; next_e:=case when e=1 or p_rotate then e+1 else e end;
 if (select count(distinct v->>'mst') from jsonb_array_elements(p_rows) v)<>jsonb_array_length(p_rows) then raise exception 'invalid_vault_rows'; end if;
 for item in select value from jsonb_array_elements(p_rows) loop
  m:=item->>'mst';
  if m is null or m !~ '^(?:[0-9]{10}|[0-9]{12}|[0-9]{13})$' then raise exception 'invalid_mst'; end if;
  select value into old_row from jsonb_array_elements(actual->'rows') where value->>'mst'=m;
  if old_row is null and not exists(select 1 from public.addon_mst_assignments a where a.user_id=u and a.mst=m) and not public.autotax_share_authorized_v1(m)
    and not exists(select 1 from jsonb_array_elements(actual->'legacy') v where v->>'mst'=m) then raise exception 'mst_profile_not_saved'; end if;
  -- Shared members may store their own encrypted metadata, never a new Tax password.
  if item->>'ciphertext' is not null and coalesce(old_row->>'ciphertext','')='' and not exists(select 1 from public.addon_mst_assignments a where a.user_id=u and a.mst=m) then raise exception 'shared_mst_readonly'; end if;
 end loop;
 -- Preserve legacy data on the first upgrade. Explicit deletes happen only later.
 if e=1 and exists(select 1 from jsonb_array_elements(actual->'legacy') l where not exists(select 1 from jsonb_array_elements(p_rows) n where n->>'mst'=l->>'mst' and n->>'identity_ciphertext' is not null)) then raise exception 'legacy_identity_not_preserved'; end if;
 -- Rotation never changes the set of records or the presence of credentials.
 if p_rotate and exists(select 1 from jsonb_array_elements(actual->'rows') a where not exists(select 1 from jsonb_array_elements(p_rows) n where n->>'mst'=a->>'mst' and (n->>'ciphertext' is null)=(a->>'ciphertext' is null) and (a->>'identity_ciphertext' is null or n->>'identity_ciphertext' is not null))) then raise exception 'vault_rotation_incomplete'; end if;
 update public.addon_profiles set mst_vault_epoch=next_e where user_id=u;
 delete from public.addon_mst_password_v118 a where a.user_id=u and not exists(select 1 from jsonb_array_elements(p_rows) n where n->>'mst'=a.mst);
 for item in select value from jsonb_array_elements(p_rows) loop
  insert into public.addon_mst_password_v118(user_id,mst,iv,ciphertext,identity_iv,identity_ciphertext,key_version,updated_at)
  values(u,item->>'mst',item->>'iv',item->>'ciphertext',item->>'identity_iv',item->>'identity_ciphertext',next_e,now())
  on conflict(user_id,mst) do update set iv=excluded.iv,ciphertext=excluded.ciphertext,identity_iv=excluded.identity_iv,identity_ciphertext=excluded.identity_ciphertext,key_version=excluded.key_version,updated_at=excluded.updated_at;
 end loop;
 return public.autotax_vault_snapshot_v2();
end $function$;
ALTER FUNCTION "public"."autotax_vault_replace_v2"(p_expected jsonb, p_rows jsonb, p_rotate boolean) OWNER TO "postgres";
REVOKE ALL ON FUNCTION "public"."autotax_vault_replace_v2"(p_expected jsonb, p_rows jsonb, p_rotate boolean) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION "public"."autotax_vault_replace_v2"(p_expected jsonb, p_rows jsonb, p_rotate boolean) TO "postgres";
GRANT EXECUTE ON FUNCTION "public"."autotax_vault_replace_v2"(p_expected jsonb, p_rows jsonb, p_rotate boolean) TO "authenticated";
GRANT EXECUTE ON FUNCTION "public"."autotax_vault_replace_v2"(p_expected jsonb, p_rows jsonb, p_rotate boolean) TO "service_role";
-- EXACT definition public.autotax_vault_snapshot_v2() md5=e65e2e82f43b7914996a4b0a5442e838
CREATE OR REPLACE FUNCTION public.autotax_vault_snapshot_v2()
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare u uuid:=auth.uid(); e integer; r jsonb; legacy jsonb:='[]'::jsonb;
begin
 if u is null then raise exception 'authentication_required'; end if;
 perform pg_catalog.pg_advisory_xact_lock(pg_catalog.hashtextextended('mst-vault:'||u::text,0));
 select mst_vault_epoch into e from public.addon_profiles where user_id=u;
 if e is null then raise exception 'vault_profile_missing'; end if;
 select coalesce(jsonb_agg(jsonb_build_object('mst',mst,'iv',iv,'ciphertext',ciphertext,'identity_iv',identity_iv,'identity_ciphertext',identity_ciphertext,'key_version',key_version,'updated_at',updated_at) order by mst),'[]'::jsonb)
 into r from public.addon_mst_password_v118 where user_id=u;
 if e=1 and to_regclass('public.autotax_tendoo_identity_v1') is not null then
  execute 'select coalesce(jsonb_agg(jsonb_build_object(''mst'',mst,''iv'',iv,''ciphertext'',ciphertext,''key_version'',key_version,''updated_at'',updated_at) order by mst),''[]''::jsonb) from public.autotax_tendoo_identity_v1 where user_id=$1' into legacy using u;
 end if;
 return jsonb_build_object('epoch',e,'rows',r,'legacy',legacy);
end $function$;
ALTER FUNCTION "public"."autotax_vault_snapshot_v2"() OWNER TO "postgres";
REVOKE ALL ON FUNCTION "public"."autotax_vault_snapshot_v2"() FROM PUBLIC;
GRANT EXECUTE ON FUNCTION "public"."autotax_vault_snapshot_v2"() TO "postgres";
GRANT EXECUTE ON FUNCTION "public"."autotax_vault_snapshot_v2"() TO "authenticated";
GRANT EXECUTE ON FUNCTION "public"."autotax_vault_snapshot_v2"() TO "service_role";
-- EXACT definition public.autotax_vault_write_guard_v2() md5=e64d995037a7dbdc86cf2b76d926e0af
CREATE OR REPLACE FUNCTION public.autotax_vault_write_guard_v2()
 RETURNS trigger
 LANGUAGE plpgsql
 SET search_path TO ''
AS $function$
declare u uuid; e integer;
begin
 if tg_op='DELETE' then u:=old.user_id; else u:=new.user_id; end if;
 perform pg_catalog.pg_advisory_xact_lock(pg_catalog.hashtextextended('mst-vault:'||u::text,0));
 if current_user='authenticated' then
  if auth.uid() is distinct from u then raise exception 'vault_owner_required'; end if;
  select mst_vault_epoch into e from public.addon_profiles where user_id=u;
  if coalesce(e,1)>1 then raise exception 'vault_client_upgrade_required'; end if;
  if tg_table_name='addon_mst_password_v118' and tg_op<>'DELETE' then
   if new.key_version<>1 or new.identity_iv is not null or new.identity_ciphertext is not null or new.ciphertext is null then raise exception 'vault_v2_rpc_required'; end if;
  end if;
 end if;
 if tg_op='DELETE' then return old; else return new; end if;
end $function$;
ALTER FUNCTION "public"."autotax_vault_write_guard_v2"() OWNER TO "postgres";
REVOKE ALL ON FUNCTION "public"."autotax_vault_write_guard_v2"() FROM PUBLIC;
GRANT EXECUTE ON FUNCTION "public"."autotax_vault_write_guard_v2"() TO PUBLIC;
GRANT EXECUTE ON FUNCTION "public"."autotax_vault_write_guard_v2"() TO "postgres";
GRANT EXECUTE ON FUNCTION "public"."autotax_vault_write_guard_v2"() TO "anon";
GRANT EXECUTE ON FUNCTION "public"."autotax_vault_write_guard_v2"() TO "authenticated";
GRANT EXECUTE ON FUNCTION "public"."autotax_vault_write_guard_v2"() TO "service_role";
SET search_path TO public; CREATE TRIGGER autotax_cloud_mst_grace AFTER INSERT OR DELETE OR UPDATE OF mst_allowed ON public.addon_mst_assignments FOR EACH ROW EXECUTE FUNCTION autotax_cloud_private.track_mst_grace(); RESET search_path;
ALTER TABLE "public"."addon_mst_assignments" ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON TABLE "public"."addon_mst_assignments" FROM PUBLIC;
GRANT INSERT, SELECT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER, MAINTAIN ON TABLE "public"."addon_mst_assignments" TO "postgres";
GRANT SELECT ON TABLE "public"."addon_mst_assignments" TO "authenticated";
GRANT INSERT, SELECT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."addon_mst_assignments" TO "service_role";
SET search_path TO public; CREATE TRIGGER autotax_vault_write_guard_v2 BEFORE INSERT OR DELETE OR UPDATE ON public.addon_mst_password_v118 FOR EACH ROW EXECUTE FUNCTION autotax_vault_write_guard_v2(); RESET search_path;
ALTER TABLE "public"."addon_mst_password_v118" ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON TABLE "public"."addon_mst_password_v118" FROM PUBLIC;
GRANT INSERT, SELECT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER, MAINTAIN ON TABLE "public"."addon_mst_password_v118" TO "postgres";
GRANT INSERT, SELECT, UPDATE, DELETE ON TABLE "public"."addon_mst_password_v118" TO "authenticated";
GRANT INSERT, SELECT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."addon_mst_password_v118" TO "service_role";
SET search_path TO public; CREATE TRIGGER autotax_apply_package_validity_v118 BEFORE INSERT ON public.addon_package_lots FOR EACH ROW EXECUTE FUNCTION autotax_apply_package_validity_v118(); RESET search_path;
SET search_path TO public; CREATE TRIGGER autotax_combo_companion_lot_v118 AFTER INSERT ON public.addon_package_lots FOR EACH ROW EXECUTE FUNCTION autotax_combo_companion_lot_v118(); RESET search_path;
SET search_path TO public; CREATE TRIGGER autotax_combo_suspend_companion_v118 BEFORE DELETE ON public.addon_package_lots FOR EACH ROW EXECUTE FUNCTION autotax_combo_suspend_companion_v118(); RESET search_path;
SET search_path TO public; CREATE TRIGGER zz_autotax_allocate_mst_renewal_v120 BEFORE INSERT ON public.addon_package_lots FOR EACH ROW EXECUTE FUNCTION autotax_allocate_mst_renewal_v120(); RESET search_path;
ALTER TABLE "public"."addon_package_lots" ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON TABLE "public"."addon_package_lots" FROM PUBLIC;
GRANT INSERT, SELECT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER, MAINTAIN ON TABLE "public"."addon_package_lots" TO "postgres";
GRANT SELECT ON TABLE "public"."addon_package_lots" TO "authenticated";
GRANT INSERT, SELECT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."addon_package_lots" TO "service_role";
ALTER TABLE "public"."addon_profiles" ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON TABLE "public"."addon_profiles" FROM PUBLIC;
GRANT INSERT, SELECT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER, MAINTAIN ON TABLE "public"."addon_profiles" TO "postgres";
GRANT SELECT ON TABLE "public"."addon_profiles" TO "authenticated";
GRANT INSERT, SELECT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."addon_profiles" TO "service_role";
ALTER TABLE "public"."addon_usage_modes" ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON TABLE "public"."addon_usage_modes" FROM PUBLIC;
GRANT INSERT, SELECT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER, MAINTAIN ON TABLE "public"."addon_usage_modes" TO "postgres";
GRANT INSERT, SELECT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."addon_usage_modes" TO "service_role";
ALTER TABLE "public"."autotax_mst_consent_v128" ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON TABLE "public"."autotax_mst_consent_v128" FROM PUBLIC;
GRANT INSERT, SELECT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER, MAINTAIN ON TABLE "public"."autotax_mst_consent_v128" TO "postgres";
GRANT INSERT, SELECT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."autotax_mst_consent_v128" TO "service_role";
ALTER TABLE "auth"."sessions" ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON TABLE "auth"."sessions" FROM PUBLIC;
GRANT INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER, MAINTAIN ON TABLE "auth"."sessions" TO "postgres";
GRANT SELECT ON TABLE "auth"."sessions" TO "postgres" WITH GRANT OPTION;
GRANT INSERT, SELECT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER, MAINTAIN ON TABLE "auth"."sessions" TO "supabase_auth_admin";
GRANT INSERT, SELECT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER, MAINTAIN ON TABLE "auth"."sessions" TO "dashboard_user";
SET search_path TO public; CREATE POLICY "addon_mst_assignments_read" ON "public"."addon_mst_assignments" AS PERMISSIVE FOR SELECT TO "authenticated" USING (((user_id = ( SELECT auth.uid() AS uid)) OR ( SELECT addon_is_admin() AS addon_is_admin))); RESET search_path;
SET search_path TO public; CREATE POLICY "v118_delete_owner" ON "public"."addon_mst_password_v118" AS PERMISSIVE FOR DELETE TO "authenticated" USING ((( SELECT auth.uid() AS uid) = user_id)); RESET search_path;
SET search_path TO public; CREATE POLICY "v118_insert_owner" ON "public"."addon_mst_password_v118" AS PERMISSIVE FOR INSERT TO "authenticated" WITH CHECK ((( SELECT auth.uid() AS uid) = user_id)); RESET search_path;
SET search_path TO public; CREATE POLICY "v118_select_owner" ON "public"."addon_mst_password_v118" AS PERMISSIVE FOR SELECT TO "authenticated" USING (((( SELECT auth.uid() AS uid) = user_id) AND (ciphertext IS NOT NULL))); RESET search_path;
SET search_path TO public; CREATE POLICY "v118_update_owner" ON "public"."addon_mst_password_v118" AS PERMISSIVE FOR UPDATE TO "authenticated" USING ((( SELECT auth.uid() AS uid) = user_id)) WITH CHECK ((( SELECT auth.uid() AS uid) = user_id)); RESET search_path;
SET search_path TO public; CREATE POLICY "addon_lots_read" ON "public"."addon_package_lots" AS PERMISSIVE FOR SELECT TO "authenticated" USING (((user_id = ( SELECT auth.uid() AS uid)) OR ( SELECT addon_is_admin() AS addon_is_admin))); RESET search_path;
SET search_path TO public; CREATE POLICY "profile self or admin" ON "public"."addon_profiles" AS PERMISSIVE FOR SELECT TO "authenticated" USING (((user_id = ( SELECT auth.uid() AS uid)) OR addon_is_admin())); RESET search_path;
SET search_path TO public; CREATE POLICY "tendoo126_usage_mode_read_own" ON "public"."addon_usage_modes" AS PERMISSIVE FOR SELECT TO "authenticated" USING ((user_id = ( SELECT auth.uid() AS uid))); RESET search_path;
RESET check_function_bodies;
