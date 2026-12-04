-- Read-only assertion after isolated migration, no RPC invocation.
begin read only;
do $broker_acl_gate$
declare role_oid oid := 'autotax_vault_broker'::regrole; broker_oid oid := 'public.autotax_vault_broker_v1(text,uuid,uuid,integer,jsonb)'::regprocedure;
begin
 if exists(select 1 from pg_roles where oid=role_oid and (rolcanlogin or rolinherit or rolbypassrls or rolsuper or rolcreaterole or rolcreatedb or rolreplication)) then raise exception 'broker role attributes unsafe'; end if;
 if exists(select 1 from pg_auth_members where member=role_oid) then raise exception 'broker unexpected membership'; end if;
 if not exists(select 1 from pg_auth_members where roleid=role_oid and member='authenticator'::regrole and set_option and not inherit_option and not admin_option) then raise exception 'authenticator membership wrong'; end if;
 if exists(select 1 from pg_auth_members where roleid=role_oid and member<>'authenticator'::regrole and (set_option or inherit_option)) then raise exception 'unexpected broker role member'; end if;
 if pg_has_role('anon',role_oid,'SET') or pg_has_role('authenticated',role_oid,'SET') or pg_has_role('service_role',role_oid,'SET') then raise exception 'untrusted role can SET broker'; end if;
 if not has_function_privilege(role_oid,broker_oid,'EXECUTE') or has_function_privilege('anon',broker_oid,'EXECUTE') or has_function_privilege('authenticated',broker_oid,'EXECUTE') or has_function_privilege('service_role',broker_oid,'EXECUTE') then raise exception 'broker RPC ACL incorrect'; end if;
 -- Include all user schemas accessible to this role, not just direct grants.
 if exists(select from pg_proc p join pg_namespace n on n.oid=p.pronamespace where n.nspname not like 'pg_%' and n.nspname<>'information_schema' and p.oid<>broker_oid and has_schema_privilege(role_oid,n.oid,'USAGE') and has_function_privilege(role_oid,p.oid,'EXECUTE')) then raise exception 'broker inherits another user routine'; end if;
 if exists(select from pg_class c join pg_namespace n on n.oid=c.relnamespace where n.nspname not like 'pg_%' and n.nspname<>'information_schema' and c.relkind in ('r','p','v','m','f') and (has_table_privilege(role_oid,c.oid,'SELECT,INSERT,UPDATE,DELETE,TRUNCATE,REFERENCES,TRIGGER') or has_any_column_privilege(role_oid,c.oid,'SELECT,INSERT,UPDATE,REFERENCES'))) then raise exception 'broker has direct table/column privileges'; end if;
 if exists(select from pg_class c join pg_namespace n on n.oid=c.relnamespace where n.nspname not like 'pg_%' and c.relkind='S' and has_sequence_privilege(role_oid,c.oid,'USAGE,SELECT,UPDATE')) then raise exception 'broker has sequence privilege'; end if;
 if exists(select from pg_namespace n where n.nspname not like 'pg_%' and n.nspname<>'information_schema' and has_schema_privilege(role_oid,n.oid,'CREATE')) then raise exception 'broker has schema CREATE'; end if;
 if exists(select from pg_class c where c.oid in ('autotax_private.mst_vault_envelopes_v1'::regclass,'autotax_private.mst_vault_challenges_v1'::regclass,'autotax_private.mst_vault_writer_fence_v1'::regclass) and not c.relrowsecurity) then raise exception 'broker private RLS disabled'; end if;
 if exists(select from pg_class c join pg_namespace n on n.oid=c.relnamespace where n.nspname='autotax_private' and c.relname in ('mst_vault_envelopes_v1','mst_vault_challenges_v1','mst_vault_writer_fence_v1') and (has_table_privilege('anon',c.oid,'SELECT,INSERT,UPDATE,DELETE,TRUNCATE,REFERENCES,TRIGGER') or has_table_privilege('authenticated',c.oid,'SELECT,INSERT,UPDATE,DELETE,TRUNCATE,REFERENCES,TRIGGER') or has_table_privilege('service_role',c.oid,'SELECT,INSERT,UPDATE,DELETE,TRUNCATE,REFERENCES,TRIGGER'))) then raise exception 'private table ACL incorrect'; end if;
end
$broker_acl_gate$;

rollback;
