SELECT md5(string_agg(x,E'\n' ORDER BY x)) FROM (
 SELECT 'F '||n.nspname||'.'||p.proname||'('||pg_get_function_identity_arguments(p.oid)||') '||md5(p.prosrc)||' '||coalesce(p.proacl::text,'')||' '||p.prosecdef::text FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname NOT IN ('pg_catalog','information_schema') AND n.nspname NOT LIKE 'pg_toast%'
 UNION ALL SELECT 'C '||n.nspname||'.'||c.relname||' '||c.relkind::text||' '||coalesce(c.relacl::text,'')||' '||c.relrowsecurity::text FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname NOT IN ('pg_catalog','information_schema') AND n.nspname NOT LIKE 'pg_toast%'
 UNION ALL SELECT 'A '||a.attrelid::regclass||'.'||a.attname||' '||format_type(a.atttypid,a.atttypmod) FROM pg_attribute a JOIN pg_class c ON c.oid=a.attrelid JOIN pg_namespace n ON n.oid=c.relnamespace WHERE a.attnum>0 AND NOT a.attisdropped AND n.nspname NOT IN ('pg_catalog','information_schema') AND n.nspname NOT LIKE 'pg_toast%'
 UNION ALL SELECT 'P '||polrelid::regclass||'.'||polname||' '||pg_get_expr(polqual,polrelid) FROM pg_policy
 UNION ALL SELECT 'T '||tgrelid::regclass||'.'||tgname||' '||tgfoid::regproc FROM pg_trigger WHERE NOT tgisinternal
 UNION ALL SELECT 'N '||nspname||' '||coalesce(nspacl::text,'') FROM pg_namespace WHERE nspname NOT IN ('pg_catalog','information_schema') AND nspname NOT LIKE 'pg_toast%' AND nspname NOT LIKE 'pg_temp%'
) s(x);
