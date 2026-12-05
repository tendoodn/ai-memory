# CC1 maintenance audit — operational Vault TRUNCATE (static, exact trees)

- web commit `cd2870ca0007679a1cb815e5ce2fe06dba0ede6f` tree `779154d97f8467f7b946e8e7ceb3776c02319938`
- addon commit `51429508ef9c022df633bec549f6569ad2d20dbb` tree `2ffdbcadb73e3587655e571d6d8deef470a90215`
- tax commit `517bb0df5ccbec333bdb17c1c892dc2c6da50b4d` tree `2d66f1d865ada83313aa24d5890cd58ddcce2136`

| tree/pattern | hits |
|---|---|
| web/truncate_sql | 4 |
| web/replication_role | 0 |
| web/trigger_toggle | 1 |
| web/dynamic_sql | 5 |
| web/mass_grant | 0 |
| web/default_priv | 0 |
| web/cron | 1 |
| web/client_vault_delete | 0 |
| web/fk_into_vault | 0 |
| addon/truncate_sql | 2 |
| addon/replication_role | 0 |
| addon/trigger_toggle | 0 |
| addon/dynamic_sql | 0 |
| addon/mass_grant | 0 |
| addon/default_priv | 0 |
| addon/cron | 0 |
| addon/client_vault_delete | 0 |
| addon/fk_into_vault | 0 |
| tax/truncate_sql | 60 |
| tax/replication_role | 0 |
| tax/trigger_toggle | 0 |
| tax/dynamic_sql | 7 |
| tax/mass_grant | 3 |
| tax/default_priv | 0 |
| tax/cron | 8 |
| tax/client_vault_delete | 0 |
| tax/fk_into_vault | 0 |

## Hit lines (raw, git grep)

### web/truncate_sql
```
cd2870ca0007679a1cb815e5ce2fe06dba0ede6f:docs/tp/vendor/pdfjs-4.6.82/pdf.worker.mjs:41875:    this.truncate = getInteger({
cd2870ca0007679a1cb815e5ce2fe06dba0ede6f:docs/tp/vendor/pdfjs-4.6.82/pdf.worker.mjs:41876:      data: attributes.truncate,
cd2870ca0007679a1cb815e5ce2fe06dba0ede6f:docs/web/vendor/pdfjs-4.6.82/pdf.worker.mjs:41875:    this.truncate = getInteger({
cd2870ca0007679a1cb815e5ce2fe06dba0ede6f:docs/web/vendor/pdfjs-4.6.82/pdf.worker.mjs:41876:      data: attributes.truncate,
```

### web/trigger_toggle
```
cd2870ca0007679a1cb815e5ce2fe06dba0ede6f:cloudflare/xml-sync/CHECKPOINT.md:400:- Staging D1 `autotax-xml-staging` already had migrations 001–006, zero cap and zero vaults. Applied `007-vault-lifecycle.sql` from commit `a80600bcd4d61484fd560f36289f945f1b342dfd`: four statements succeeded. Readback verified table, due index and two access-disable triggers. Real remote D1 synthetic test: active enabl
```

### web/dynamic_sql
```
cd2870ca0007679a1cb815e5ce2fe06dba0ede6f:supabase/migrations/096_mst_share_cleanroom_v1.sql:363:  execute format('revoke all on function %s from public,anon',fn.signature);
cd2870ca0007679a1cb815e5ce2fe06dba0ede6f:supabase/migrations/096_mst_share_cleanroom_v1.sql:364:  execute format('grant execute on function %s to authenticated',fn.signature);
cd2870ca0007679a1cb815e5ce2fe06dba0ede6f:supabase/migrations/099_drop_legacy_team_v1.sql:23: loop execute format('drop function %s',r.signature); end loop;
cd2870ca0007679a1cb815e5ce2fe06dba0ede6f:supabase/migrations/20261128100000_r138_fk_indexes.sql:19:   execute format('create index if not exists %I on %I.%I(%I)',r.t||'_'||r.c||'_idx',r.s,r.t,r.c);
cd2870ca0007679a1cb815e5ce2fe06dba0ede6f:supabase/tp/20261125165956_tp_temporary_passwords.sql:32:    execute format(
```

### web/cron
```
cd2870ca0007679a1cb815e5ce2fe06dba0ede6f:supabase/migrations/20261124121113_autotax_chat_retention_profile_v1.sql:55:select cron.schedule('autotax-chat-retention-v1','*/10 * * * *',$job$delete from autotax_private.chat_messages_v1 where created_at <= now()-interval '7 days'$job$);
```

### addon/truncate_sql
```
51429508ef9c022df633bec549f6569ad2d20dbb:web/vendor/pdfjs-4.6.82/pdf.worker.mjs:41875:    this.truncate = getInteger({
51429508ef9c022df633bec549f6569ad2d20dbb:web/vendor/pdfjs-4.6.82/pdf.worker.mjs:41876:      data: attributes.truncate,
```

### tax/truncate_sql
```
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:addon-portal/supabase/PRODUCTION_UPGRADE_V32_ONE_TIME.sql:5:-- Uses an atomic transaction and TRUNCATE ... RESTRICT; NEVER uses DROP ... CASCADE.
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:addon-portal/supabase/PRODUCTION_UPGRADE_V32_ONE_TIME.sql:1238:truncate table
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:7:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."addon_admins" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:8:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."addon_audit_logs" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:9:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."addon_customer_feedback" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:11:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."addon_device_sessions" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:12:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."addon_feedback_replies" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:13:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."addon_gift_codes" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:14:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."addon_gift_redemptions" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:15:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."addon_hidden_package_history" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:17:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."addon_invoice_deductions" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:18:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."addon_invoice_seen_v117" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:20:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."addon_mst_assignments" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:22:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."addon_mst_password_v118" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:24:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."addon_orders" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:26:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."addon_package_catalog" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:28:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."addon_package_lots" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:29:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."addon_package_revocations" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:31:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."addon_package_unlock_codes" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:32:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."addon_payment_events" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:34:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."addon_plans" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:36:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."addon_profiles" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:39:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."addon_public_settings" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:40:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."addon_site_links_v118" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:42:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."addon_subscriptions" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:45:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."addon_system_announcements" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:47:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."addon_trial_claims" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:48:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."addon_trial_email_registry" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:49:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."addon_trial_mst_registry" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:50:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."addon_usage_modes" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:51:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."addon_user_sku_mappings" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:53:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."addon_user_spn_counters_v123a" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:54:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."addon_user_stock_catalogs" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:55:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."addon_vault_reset_state" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:58:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."autotax_combo_catalog_v118" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:59:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."autotax_combo_lot_links_v118" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:60:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."autotax_combo_suspensions_v118" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:61:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."autotax_discount_coupons_v119" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:62:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."autotax_issuer_adapters_v118" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:63:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."autotax_mst_consent_v128" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:64:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."autotax_mst_renewal_allocations_v120" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:65:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."autotax_pdf_retrieval_jobs_v118" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:66:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."autotax_sepay_receipts_v200" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:68:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."autotax_team_invoice_usage_v118" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:70:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."autotax_team_members_v118" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:72:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."autotax_team_mst_usage_v118" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:74:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."autotax_teams_v118" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:76:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."autotax_tendoo_admin_access_v126" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:77:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."autotax_tendoo_completed_invoices_v125" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:79:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."autotax_tendoo_entitlements_v125" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:80:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."autotax_tendoo_feature_grants_v125" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:82:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."autotax_tendoo_mutations_v125" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:84:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."autotax_tendoo_orders_v125" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:85:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."autotax_tendoo_payment_events_v125" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:87:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."autotax_tendoo_plans_v125" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:88:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."autotax_tendoo_resource_locks_v125" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:89:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."autotax_tendoo_store_bindings_v125" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:90:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."autotax_xml_column_presets_v129" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074033_autotax_staging_010_table_grants.sql:91:GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE "public"."autotax_xml_contributions_v118" TO "service_role";
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:tests/v32/sql/050_create_external_fk.sql:2:-- Upgrader must refuse TRUNCATE ... RESTRICT and roll back every change.
```

### tax/dynamic_sql
```
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:addon-portal/supabase/PRODUCTION_UPGRADE_V32_ONE_TIME.sql:86:  execute format('select count(*) from public.%I',t) into v_original;
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:addon-portal/supabase/PRODUCTION_UPGRADE_V32_ONE_TIME.sql:87:  execute format('select count(*) from autotax_backup_20261101.%I',t) into v_copy;
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:addon-portal/supabase/PRODUCTION_UPGRADE_V32_ONE_TIME.sql:94:  execute format(
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:addon-portal/supabase/PRODUCTION_UPGRADE_V32_ONE_TIME.sql:1284:  execute format('revoke all on function %s from public, anon, authenticated',r.signature);
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:addon-portal/supabase/migrations/044_v115_customer_feedback_inbox.sql:177:  execute format('revoke all on function public.%s from public,anon',f);
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:addon-portal/supabase/migrations/044_v115_customer_feedback_inbox.sql:178:  execute format('grant execute on function public.%s to authenticated',f);
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:supabase/sql/20261118_admin_grant_tendoo_sql_special_forms_hotfix.sql:26:    EXECUTE v_ddl;
```

### tax/mass_grant
```
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/applied-new-supabase/070_v125_retire_data365_tendoo365_server_entitlement.sql:33:GRANT ALL ON TABLE public.autotax_tendoo_plans_v125 TO service_role;
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/applied-new-supabase/070_v125_retire_data365_tendoo365_server_entitlement.sql:58:GRANT ALL ON TABLE public.autotax_tendoo_entitlements_v125 TO service_role;
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/applied-new-supabase/070_v125_retire_data365_tendoo365_server_entitlement.sql:86:GRANT ALL ON TABLE public.autotax_tendoo_mutations_v125 TO service_role;
```

### tax/cron
```
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:addon-portal/supabase/migrations/045_v115_feedback_auto_expiry_cron.sql:3:create extension if not exists pg_cron with schema pg_catalog;
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:addon-portal/supabase/migrations/045_v115_feedback_auto_expiry_cron.sql:4:select cron.schedule('autotax-feedback-replies-expire-7d','0 */2 * * *',
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/NEON_MIGRATION_AUTOTAX_12418.md:35:- Extensions installed include pgcrypto, uuid-ossp, pg_cron, pg_stat_statements, supabase_vault
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/NEON_MIGRATION_AUTOTAX_12418.md:44:6. **Database extensions:** Check availability of pg_cron and Supabase Vault functionality in Neon; replace provider-specific components rather than blindly restoring extension DDL.
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/AUTOTAX_STAGING_FREE_20261115.md:13:- 23 migrations trong lịch sử Supabase staging, từ `autotax_staging_001_empty_tables` đến `autotax_staging_015_pg_cron_extension_no_schedules` (có 9 batch phục hồi hàm).
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/AUTOTAX_STAGING_FREE_20261115.md:19:- Bật extension `pg_cron` nhưng **không sao chép các lịch cron production**.
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:docs/security/staging-baseline-20261115/20261115074705_autotax_staging_015_pg_cron_extension_no_schedules.sql:2:CREATE EXTENSION IF NOT EXISTS pg_cron WITH SCHEMA pg_catalog;
517bb0df5ccbec333bdb17c1c892dc2c6da50b4d:supabase/sql/20261118_autotax_v12412_expire_unpaid_qr_orders.sql:33:SELECT cron.schedule('autotax-cancel-expired-qr-10m','* * * * *',
```

## History: SQL ever matching TRUNCATE ... <vault table>

- tax: 0 commit(s)
- hddv: 0 commit(s)

## Errors

- none

## Catalog FK / ACL / triggers (A4 read-only JSON)

### production
- {"table": "auth.sessions", "constraint": "sessions_oauth_client_id_fkey", "definition": "FOREIGN KEY (oauth_client_id) REFERENCES auth.oauth_clients(id) ON DELETE CASCADE"}
- {"table": "auth.sessions", "constraint": "sessions_user_id_fkey", "definition": "FOREIGN KEY (user_id) REFERENCES auth.users(id) ON DELETE CASCADE"}
- {"table": "auth.sessions", "acl": "{postgres=ar*wdDxtm/supabase_auth_admin,supabase_auth_admin=arwdDxtm/supabase_auth_admin,dashboard_user=arwdDxtm/supabase_auth_admin}", "triggers": null}
- {"table": "public.addon_mst_assignments", "constraint": "addon_mst_assignments_user_id_fkey", "definition": "FOREIGN KEY (user_id) REFERENCES auth.users(id) ON DELETE CASCADE"}
- {"table": "public.addon_mst_assignments", "acl": "{postgres=arwdDxtm/postgres,service_role=arwdDxtm/postgres,authenticated=r/postgres}", "triggers": [{"enabled": "O", "definition": "CREATE TRIGGER autotax_cloud_mst_grace AFTER INSERT OR DELETE OR UPDATE OF mst_allowed ON public.addon_mst_assignments FOR EACH ROW EXECUTE FUNCTION autotax_cloud_private.track_mst_grace()"}]}
- {"table": "public.addon_mst_password_v118", "constraint": "addon_mst_password_v118_user_id_fkey", "definition": "FOREIGN KEY (user_id) REFERENCES auth.users(id) ON DELETE CASCADE"}
- {"table": "public.addon_mst_password_v118", "acl": "{postgres=arwdDxtm/postgres,service_role=arwdDxtm/postgres,authenticated=arwd/postgres}", "triggers": null}
- {"table": "public.addon_package_lots", "constraint": "addon_package_lots_order_id_fkey", "definition": "FOREIGN KEY (order_id) REFERENCES addon_orders(id)"}
- {"table": "public.addon_package_lots", "constraint": "addon_package_lots_package_code_fkey", "definition": "FOREIGN KEY (package_code) REFERENCES addon_package_catalog(code)"}
- {"table": "public.addon_package_lots", "constraint": "addon_package_lots_user_id_fkey", "definition": "FOREIGN KEY (user_id) REFERENCES auth.users(id) ON DELETE CASCADE"}
- {"table": "public.addon_package_lots", "acl": "{postgres=arwdDxtm/postgres,service_role=arwdDxtm/postgres,authenticated=r/postgres}", "triggers": [{"enabled": "O", "definition": "CREATE TRIGGER autotax_apply_package_validity_v118 BEFORE INSERT ON public.addon_package_lots FOR EACH ROW EXECUTE FUNCTION autotax_apply_package_validity_v118()"}, {"enabled": "O", "definition": "CREATE TRIGGER autotax_combo_companion_lot_v118 AFTER INSERT ON public.addon_package_lots FOR EACH ROW EXECUTE FUNCTION auto
- {"table": "public.addon_profiles", "constraint": "addon_profiles_user_id_fkey", "definition": "FOREIGN KEY (user_id) REFERENCES auth.users(id) ON DELETE CASCADE"}
- {"table": "public.addon_profiles", "acl": "{postgres=arwdDxtm/postgres,service_role=arwdDxtm/postgres,authenticated=r/postgres}", "triggers": null}
- {"table": "public.addon_usage_modes", "constraint": "addon_usage_modes_user_id_fkey", "definition": "FOREIGN KEY (user_id) REFERENCES auth.users(id) ON DELETE CASCADE"}
- {"table": "public.addon_usage_modes", "acl": "{postgres=arwdDxtm/postgres,service_role=arwdDxtm/postgres}", "triggers": null}
- {"table": "public.autotax_mst_consent_v128", "constraint": "autotax_mst_consent_v128_user_id_fkey", "definition": "FOREIGN KEY (user_id) REFERENCES auth.users(id) ON DELETE CASCADE"}
- {"table": "public.autotax_mst_consent_v128", "acl": "{postgres=arwdDxtm/postgres,service_role=arwdDxtm/postgres}", "triggers": null}
- {"table": "public.autotax_tendoo_identity_v1", "constraint": "autotax_tendoo_identity_v1_user_id_fkey", "definition": "FOREIGN KEY (user_id) REFERENCES auth.users(id) ON DELETE CASCADE"}
- {"table": "public.autotax_tendoo_identity_v1", "acl": "{postgres=arwdDxtm/postgres,service_role=arwdDxtm/postgres,authenticated=arwd/postgres}", "triggers": null}
### staging
- {"table": "public.addon_mst_assignments", "constraint": "addon_mst_assignments_user_id_fkey", "definition": "FOREIGN KEY (user_id) REFERENCES auth.users(id) ON DELETE CASCADE"}
- {"table": "public.addon_mst_assignments", "acl": "{postgres=arwdDxtm/postgres,authenticated=r/postgres,service_role=arwdDxt/postgres}", "triggers": [{"enabled": "O", "definition": "CREATE TRIGGER autotax_cloud_mst_grace AFTER INSERT OR DELETE OR UPDATE OF mst_allowed ON public.addon_mst_assignments FOR EACH ROW EXECUTE FUNCTION autotax_cloud_private.track_mst_grace()"}]}
- {"table": "public.addon_mst_password_v118", "constraint": "addon_mst_password_v118_user_id_fkey", "definition": "FOREIGN KEY (user_id) REFERENCES auth.users(id) ON DELETE CASCADE"}
- {"table": "public.addon_mst_password_v118", "acl": "{postgres=arwdDxtm/postgres,authenticated=arwd/postgres,service_role=arwdDxt/postgres}", "triggers": [{"enabled": "O", "definition": "CREATE TRIGGER autotax_vault_write_guard_v2 BEFORE INSERT OR DELETE OR UPDATE ON public.addon_mst_password_v118 FOR EACH ROW EXECUTE FUNCTION autotax_vault_write_guard_v2()"}]}
- {"table": "public.addon_package_lots", "constraint": "addon_package_lots_order_id_fkey", "definition": "FOREIGN KEY (order_id) REFERENCES addon_orders(id)"}
- {"table": "public.addon_package_lots", "constraint": "addon_package_lots_package_code_fkey", "definition": "FOREIGN KEY (package_code) REFERENCES addon_package_catalog(code)"}
- {"table": "public.addon_package_lots", "constraint": "addon_package_lots_user_id_fkey", "definition": "FOREIGN KEY (user_id) REFERENCES auth.users(id) ON DELETE CASCADE"}
- {"table": "public.addon_package_lots", "acl": "{postgres=arwdDxtm/postgres,authenticated=r/postgres,service_role=arwdDxt/postgres}", "triggers": [{"enabled": "O", "definition": "CREATE TRIGGER autotax_apply_package_validity_v118 BEFORE INSERT ON public.addon_package_lots FOR EACH ROW EXECUTE FUNCTION autotax_apply_package_validity_v118()"}, {"enabled": "O", "definition": "CREATE TRIGGER autotax_combo_companion_lot_v118 AFTER INSERT ON public.addon_package_lots FOR EACH ROW EXECUTE FUNCTION autot
- {"table": "public.addon_profiles", "constraint": "addon_profiles_user_id_fkey", "definition": "FOREIGN KEY (user_id) REFERENCES auth.users(id) ON DELETE CASCADE"}
- {"table": "public.addon_profiles", "acl": "{postgres=arwdDxtm/postgres,authenticated=r/postgres,service_role=arwdDxt/postgres}", "triggers": null}
- {"table": "public.addon_usage_modes", "constraint": "addon_usage_modes_user_id_fkey", "definition": "FOREIGN KEY (user_id) REFERENCES auth.users(id) ON DELETE CASCADE"}
- {"table": "public.addon_usage_modes", "acl": "{postgres=arwdDxtm/postgres,service_role=arwdDxt/postgres}", "triggers": null}
- {"table": "public.autotax_mst_consent_v128", "constraint": "autotax_mst_consent_v128_user_id_fkey", "definition": "FOREIGN KEY (user_id) REFERENCES auth.users(id) ON DELETE CASCADE"}
- {"table": "public.autotax_mst_consent_v128", "acl": "{postgres=arwdDxtm/postgres,service_role=arwdDxt/postgres}", "triggers": null}
- {"table": "auth.sessions", "constraint": "sessions_oauth_client_id_fkey", "definition": "FOREIGN KEY (oauth_client_id) REFERENCES auth.oauth_clients(id) ON DELETE CASCADE"}
- {"table": "auth.sessions", "constraint": "sessions_user_id_fkey", "definition": "FOREIGN KEY (user_id) REFERENCES auth.users(id) ON DELETE CASCADE"}
- {"table": "auth.sessions", "acl": "{postgres=ar*wdDxtm/supabase_auth_admin,supabase_auth_admin=arwdDxtm/supabase_auth_admin,dashboard_user=arwdDxtm/supabase_auth_admin}", "triggers": null}
