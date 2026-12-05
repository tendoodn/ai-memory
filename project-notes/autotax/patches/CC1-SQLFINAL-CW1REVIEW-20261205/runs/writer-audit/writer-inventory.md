# CC1 all-writer inventory (static)

Sources: captured metadata catalogs (read-only, no rows); Web clone migrations; Web/Add-on call sites.

## production

Routines referencing vault/rights tables: 67 (catalog writes_detected=34); unresolved source: 3

| routine | secdef | executors | writes (source) | client call sites |
|---|---|---|---|---|
| `autotax_private.auto_dual_trial_v121(u uuid, e text)` | True | postgres | addon_package_lots, addon_usage_modes (catalog-definition) | 0 |
| `public.addon_add_mst_profile_v33(p_mst text)` | True | authenticated, postgres, service_role | addon_mst_assignments (migration:tax@517bb0df:addon-portal/supabase/migrations/041_v115_explicit_mst_whitelist.sql) | 1 |
| `public.addon_admin_adjust_package_lot_v32(p_lot_id uuid, p_action text, p_reason text)` | True | authenticated, postgres, service_role | addon_package_lots (migration:tax@517bb0df:addon-portal/supabase/migrations/025_admin_revoke_restore_compensation_and_transaction_codes.sql) | 0 |
| `public.addon_admin_compensate_failed_order_v32(p_order_id uuid, p_reason text)` | True | authenticated, postgres, service_role | addon_package_lots (migration:tax@517bb0df:addon-portal/supabase/migrations/025_admin_revoke_restore_compensation_and_transaction_codes.sql) | 0 |
| `public.addon_admin_delete_custom_package(p_code text)` | True | authenticated, postgres, service_role |  (migration:tax@517bb0df:addon-portal/supabase/migrations/030_custom_package_delete_and_order.sql) | 1 |
| `public.addon_admin_grant_package_v32(p_user_id uuid, p_package_code text)` | True | authenticated, postgres, service_role | addon_package_lots (migration:tax@517bb0df:addon-portal/supabase/migrations/021_admin_direct_package_grant.sql) | 1 |
| `public.addon_admin_hide_package_history_v32(p_event_type text, p_event_id text, p_legacy boolean, p_reason text)` | True | authenticated, postgres, service_role |  (migration:tax@517bb0df:addon-portal/supabase/migrations/083_v207_admin_history_live_only.sql) | 0 |
| `public.addon_admin_list_mst_assignments(p_user_id uuid)` | True | authenticated, postgres, service_role |  (migration:tax@517bb0df:addon-portal/supabase/migrations/042_v115_mst_whitelist_mode_admin.sql) | 2 |
| `public.addon_admin_list_package_history_v32()` | True | authenticated, postgres, service_role |  (migration:tax@517bb0df:addon-portal/supabase/migrations/083_v207_admin_history_live_only.sql) | 0 |
| `public.addon_admin_list_users_v32(p_search text)` | True | authenticated, postgres, service_role |  (migration:tax@517bb0df:addon-portal/supabase/migrations/016_admin_customer_v32_snapshot.sql) | 1 |
| `public.addon_admin_package_transactions_v32(p_page integer, p_kind text, p_user_id uuid)` | True | authenticated, postgres, service_role |  (migration:tax@517bb0df:addon-portal/supabase/migrations/083_v207_admin_history_live_only.sql) | 0 |
| `public.addon_admin_search_package_transactions_v32(p_page integer, p_kind text, p_user_id uuid, p_order_query text)` | True | authenticated, postgres, service_role |  (migration:tax@517bb0df:addon-portal/supabase/migrations/083_v207_admin_history_live_only.sql) | 1 |
| `public.addon_admin_set_mst_profile_name(p_user_id uuid, p_mst text, p_display_name text)` | True | authenticated, postgres, service_role | addon_mst_assignments (migration:tax@517bb0df:addon-portal/supabase/migrations/037_admin_mst_profile_rename.sql) | 1 |
| `public.addon_admin_set_usage_mode_v120(p_user_id uuid, p_mode text)` | True | authenticated, postgres, service_role | addon_usage_modes (migration:tax@517bb0df:addon-portal/supabase/migrations/055_v1120_admin_customer_mode.sql) | 1 |
| `public.addon_claim_trial()` | True | postgres, service_role |  (migration:tax@517bb0df:addon-portal/supabase/migrations/001_addon_license_portal.sql) | 0 |
| `public.addon_confirm_gdt_mst_name(p_mst text, p_display_name text)` | True | authenticated, postgres, service_role | addon_mst_assignments (migration:tax@517bb0df:addon-portal/supabase/migrations/040_v113_verified_taxpayer_name.sql) | 0 |
| `public.addon_list_my_mst_assignments()` | True | authenticated, postgres, service_role |  (migration:tax@517bb0df:addon-portal/supabase/migrations/041_v115_explicit_mst_whitelist.sql) | 5 |
| `public.addon_mark_mst_password_updated(p_mst text)` | True | authenticated, postgres, service_role | addon_mst_assignments (migration:tax@517bb0df:addon-portal/supabase/migrations/039_v113_dual_trial_invoice_mode_profile_metadata.sql) | 1 |
| `public.addon_my_mst_deletion_allowed_v115()` | True | authenticated, postgres, service_role |  (migration:tax@517bb0df:addon-portal/supabase/migrations/046_v115_trial_mst_status_and_delete_permission.sql) | 0 |
| `public.addon_process_sepay_payment(p_payment_reference text, p_provider_event_id text, p_amount bigint, p_payload jsonb)` | True | postgres, service_role | addon_package_lots (migration:tax@517bb0df:addon-portal/supabase/migrations/008_order_snapshot_and_expiry_display.sql) | 0 |
| `public.addon_redeem_package_unlock(p_code text)` | True | postgres, service_role | addon_package_lots (migration:tax@517bb0df:addon-portal/supabase/migrations/010_package_unlock_codes.sql) | 0 |
| `public.addon_register_gdt_signin_v115(p_mst text)` | True | authenticated, postgres, service_role | addon_mst_assignments (catalog-definition) | 0 |
| `public.addon_remove_mst_profile_v113(p_mst text, p_confirm boolean)` | True | authenticated, postgres, service_role | addon_mst_assignments (catalog-definition) | 0 |
| `public.addon_remove_mst_profile_v33(p_mst text)` | True | authenticated, postgres, service_role | addon_mst_assignments (catalog-definition) | 0 |
| `public.addon_set_allowed_msts_v115(p_msts text[])` | True | authenticated, postgres, service_role | addon_mst_assignments (catalog-definition) | 0 |
| `public.addon_set_mst_profile_name(p_mst text, p_display_name text)` | True | authenticated, postgres, service_role | addon_mst_assignments (migration:tax@517bb0df:addon-portal/supabase/migrations/036_account_mst_profile_names.sql) | 0 |
| `public.addon_set_usage_mode(p_mode text)` | True | authenticated, postgres, service_role | addon_usage_modes (migration:tax@517bb0df:addon-portal/supabase/migrations/047_v117_shared_invoice_history.sql) | 0 |
| `public.addon_start_dual_trial()` | True | authenticated, postgres, service_role | addon_package_lots, addon_usage_modes (catalog-definition) | 0 |
| `public.addon_start_mst_trial(p_mst text)` | True | authenticated, postgres, service_role | addon_mst_assignments, addon_package_lots, addon_usage_modes (migration:tax@517bb0df:addon-portal/supabase/migrations/025_admin_revoke_restore_compensation_and_transaction_codes.sql) | 0 |
| `public.addon_trial_mst_status_v115(p_mst text)` | True | authenticated, postgres, service_role |  (migration:tax@517bb0df:addon-portal/supabase/migrations/046_v115_trial_mst_status_and_delete_permission.sql) | 0 |
| `public.addon_unlink_mst(p_mst text, p_user_id uuid)` | True | authenticated, postgres, service_role | addon_mst_assignments (catalog-definition) | 1 |
| `public.autotax_admin_compensate_failed_order_v118(p_order_id uuid, p_reason text)` | True | authenticated, postgres, service_role | addon_package_lots (migration:tax@517bb0df:docs/security/staging-baseline-20261115/20261115073626_autotax_staging_003_functions_batch_04.sql) | 0 |
| `public.autotax_admin_customer_activity_v209(p_user_id uuid, p_page integer, p_filter text)` | True | authenticated, postgres, service_role |  (catalog-definition) | 0 |
| `public.autotax_admin_customer_packages_v208(p_user_id uuid, p_page integer)` | True | authenticated, postgres, service_role |  (migration:tax@517bb0df:addon-portal/supabase/migrations/084_v208_admin_customer_package_lots.sql) | 1 |
| `public.autotax_admin_grant_selected_msts_v127(p_user_id uuid, p_package_code text, p_msts text[])` | True | authenticated, postgres, service_role | ? (UNRESOLVED) | 1 |
| `public.autotax_admin_hard_delete_v211(p_actor uuid, p_target uuid, p_expected_email text, p_confirmation text, p_execute boolean)` | True | postgres, service_role | addon_package_lots (catalog-definition) | 0 |
| `public.autotax_admin_sepay_trial_status_v205()` | True | authenticated, postgres, service_role |  (migration:tax@517bb0df:addon-portal/supabase/migrations/081_v205_sepay_trial_status_readonly.sql) | 0 |
| `public.autotax_admin_set_tendoo_mst_v126(p_user_id uuid, p_mst text, p_enabled boolean, p_expires_at timestamp with time zone)` | True | authenticated, postgres, service_role |  (migration:tax@517bb0df:docs/security/staging-baseline-20261115/20261115073638_autotax_staging_003_functions_batch_05.sql) | 0 |
| `public.autotax_allocate_mst_renewal_v120()` | True | postgres, service_role | addon_package_lots (migration:tax@517bb0df:addon-portal/supabase/migrations/063_v120_mst_purchase_mode_duration.sql) | 0 |
| `public.autotax_cancel_expired_qr_orders_v12412()` | False | postgres, service_role | ? (UNRESOLVED) | 0 |
| `public.autotax_claim_invoice_quota_v118(p_items jsonb)` | True | authenticated, postgres, service_role |  (migration:web:supabase/migrations/100_mst_share_contract_hardening.sql) | 3 |
| `public.autotax_cloud_claim_purges_v2(p_limit integer)` | True | postgres, service_role |  (migration:web:supabase/migrations/20261128090000_autotax_cloud_purge_claim_v2.sql) | 1 |
| `public.autotax_cloud_due_purges_v1(p_limit integer)` | True | postgres |  (migration:web:supabase/migrations/20261127180000_autotax_cloud_purge_rpc_v1.sql) | 0 |
| `public.autotax_combo_companion_lot_v118()` | True | postgres, service_role | addon_package_lots (migration:tax@517bb0df:docs/security/staging-baseline-20261115/20261115073638_autotax_staging_003_functions_batch_05.sql) | 0 |
| `public.autotax_combo_suspend_companion_v118()` | True | postgres, service_role | addon_package_lots (migration:tax@517bb0df:docs/security/staging-baseline-20261115/20261115073638_autotax_staging_003_functions_batch_05.sql) | 0 |
| `public.autotax_create_package_order_v119(p_package_code text, p_coupon_code text, p_replace_order_id uuid)` | True | postgres, service_role | addon_package_lots (migration:tax@517bb0df:docs/security/staging-baseline-20261115/20261115073638_autotax_staging_003_functions_batch_05.sql) | 0 |
| `public.autotax_create_package_order_v123a(p_package_code text, p_coupon_code text, p_replace_order_id uuid, p_mst_purchase_mode text)` | True | postgres, service_role | addon_package_lots (migration:tax@517bb0df:addon-portal/supabase/migrations/066_v123a_zero_coupon_footer_links.sql) | 0 |
| `public.autotax_mst_consent_decide_v128(p_mst text, p_grant boolean)` | True | authenticated, postgres, service_role | addon_mst_assignments, autotax_mst_consent_v128 (catalog-definition) | 1 |
| `public.autotax_mst_consent_status_v128(p_mst text)` | True | authenticated, postgres, service_role |  (catalog-definition) | 1 |
| `public.autotax_mst_permission_set_v129(p_mst text, p_grant boolean)` | True | authenticated, postgres, service_role | addon_mst_assignments, autotax_mst_consent_v128 (catalog-definition) | 2 |
| `public.autotax_my_entitlements_v118()` | True | authenticated, postgres, service_role | addon_usage_modes (migration:web:supabase/migrations/100_mst_share_contract_hardening.sql) | 7 |
| `public.autotax_personal_claim_invoice_quota_v119(p_items jsonb)` | True | authenticated, postgres, service_role | addon_package_lots (migration:tax@517bb0df:docs/security/staging-baseline-20261115/20261115073645_autotax_staging_003_functions_batch_07.sql) | 0 |
| `public.autotax_personal_entitlements_v119()` | True | authenticated, postgres, service_role |  (migration:tax@517bb0df:docs/security/staging-baseline-20261115/20261115073645_autotax_staging_003_functions_batch_07.sql) | 0 |
| `public.autotax_personal_verify_mst_v119(p_mst text)` | True | authenticated, postgres, service_role |  (migration:tax@517bb0df:docs/security/staging-baseline-20261115/20261115073645_autotax_staging_003_functions_batch_07.sql) | 0 |
| `public.autotax_sepay_credit_v200(p_payment_reference text, p_provider_event_id text, p_amount_vnd bigint, p_bank_account text, p_payload_sha256 text)` | True | postgres, service_role | addon_package_lots (migration:tax@517bb0df:docs/security/staging-baseline-20261115/20261115073645_autotax_staging_003_functions_batch_07.sql) | 0 |
| `public.autotax_set_mst_purchase_mode_v120(p_order_id uuid, p_mode text)` | True | postgres, service_role |  (migration:tax@517bb0df:addon-portal/supabase/migrations/063_v120_mst_purchase_mode_duration.sql) | 0 |
| `public.autotax_set_usage_mode_v118(p_mode text)` | True | authenticated, postgres, service_role | addon_usage_modes (migration:tax@517bb0df:docs/security/staging-baseline-20261115/20261115073645_autotax_staging_003_functions_batch_07.sql) | 1 |
| `public.autotax_share_authorized_v1(p_mst text)` | True | authenticated, postgres, service_role |  (catalog-definition) | 0 |
| `public.autotax_share_capacity_v1()` | True | authenticated, postgres, service_role |  (migration:web:supabase/migrations/096_mst_share_cleanroom_v1.sql) | 2 |
| `public.autotax_share_password_write_v1(p_group uuid, p_mst text, p_password text)` | True | authenticated, postgres, service_role |  (migration:web:supabase/migrations/096_mst_share_cleanroom_v1.sql) | 0 |
| `public.autotax_share_profiles_v1()` | True | authenticated, postgres, service_role |  (migration:web:supabase/migrations/096_mst_share_cleanroom_v1.sql) | 2 |
| `public.autotax_share_set_msts_v1(p_group uuid, p_user uuid, p_msts text[])` | True | authenticated, postgres, service_role |  (migration:web:supabase/migrations/096_mst_share_cleanroom_v1.sql) | 0 |
| `public.autotax_tendoo_checkout_v126(p_mst text)` | True | authenticated, postgres, service_role |  (migration:tax@517bb0df:docs/security/staging-baseline-20261115/20261115073648_autotax_staging_003_functions_batch_08.sql) | 0 |
| `public.autotax_tendoo_checkout_v127(p_mst text, p_coupon_code text, p_replace_order_id uuid)` | True | authenticated, postgres, service_role | ? (UNRESOLVED) | 0 |
| `public.autotax_tendoo_entitlement_v125(p_mst text)` | False | authenticated, postgres, service_role |  (migration:tax@517bb0df:docs/security/staging-baseline-20261115/20261115073648_autotax_staging_003_functions_batch_08.sql) | 5 |
| `public.autotax_tendoo_reserve_mutation_v125(p_user_id uuid, p_mst text, p_store_id text, p_action text, p_request_id uuid, p_payload_sha256 text, p_resources text[])` | False | postgres, service_role |  (migration:tax@517bb0df:docs/security/staging-baseline-20261115/20261115073648_autotax_staging_003_functions_batch_08.sql) | 0 |
| `public.autotax_tracuu_access_v1()` | True | authenticated, postgres, service_role |  (migration:tax@517bb0df:addon-portal/supabase/migrations/093_tracuu_one_immutable_mst.sql) | 4 |

### Table privileges / RLS / triggers (catalog)

- `auth.sessions` rls=True acl=`{postgres=ar*wdDxtm/supabase_auth_admin,supabase_auth_admin=arwdDxtm/supabase_auth_admin,dashboard_user=arwdDxtm/supabase_auth_admin}` triggers=0
- `public.addon_mst_assignments` rls=True acl=`{postgres=arwdDxtm/postgres,service_role=arwdDxtm/postgres,authenticated=r/postgres}` triggers=1
- `public.addon_mst_password_v118` rls=True acl=`{postgres=arwdDxtm/postgres,service_role=arwdDxtm/postgres,authenticated=arwd/postgres}` triggers=0
- `public.addon_package_lots` rls=True acl=`{postgres=arwdDxtm/postgres,service_role=arwdDxtm/postgres,authenticated=r/postgres}` triggers=4
- `public.addon_profiles` rls=True acl=`{postgres=arwdDxtm/postgres,service_role=arwdDxtm/postgres,authenticated=r/postgres}` triggers=0
- `public.addon_usage_modes` rls=True acl=`{postgres=arwdDxtm/postgres,service_role=arwdDxtm/postgres}` triggers=0
- `public.autotax_mst_consent_v128` rls=True acl=`{postgres=arwdDxtm/postgres,service_role=arwdDxtm/postgres}` triggers=0
- `public.autotax_tendoo_identity_v1` rls=True acl=`{postgres=arwdDxtm/postgres,service_role=arwdDxtm/postgres,authenticated=arwd/postgres}` triggers=0

### Policies

- addon_mst_assignments.addon_mst_assignments_read SELECT ['authenticated']
- addon_mst_password_v118.v118_delete_owner DELETE ['authenticated']
- addon_mst_password_v118.v118_insert_owner INSERT ['authenticated']
- addon_mst_password_v118.v118_select_owner SELECT ['authenticated']
- addon_mst_password_v118.v118_update_owner UPDATE ['authenticated']
- addon_package_lots.addon_lots_read SELECT ['authenticated']
- addon_profiles.profile self or admin SELECT ['authenticated']
- addon_usage_modes.tendoo126_usage_mode_read_own SELECT ['authenticated']
- autotax_tendoo_identity_v1.identity_owner_delete DELETE ['authenticated']
- autotax_tendoo_identity_v1.identity_owner_insert INSERT ['authenticated']
- autotax_tendoo_identity_v1.identity_owner_select SELECT ['authenticated']
- autotax_tendoo_identity_v1.identity_owner_update UPDATE ['authenticated']

PUBLIC-executable: ['public.autotax_order_cancelled_at_v136', 'public.autotax_tracuu_no_mst_reset_v2']

## staging

Routines referencing vault/rights tables: 65 (catalog writes_detected=32); unresolved source: 2

| routine | secdef | executors | writes (source) | client call sites |
|---|---|---|---|---|
| `public.addon_add_mst_profile_v33(p_mst text)` | True | authenticated, postgres, service_role | addon_mst_assignments (migration:tax@517bb0df:addon-portal/supabase/migrations/041_v115_explicit_mst_whitelist.sql) | 1 |
| `public.addon_admin_adjust_package_lot_v32(p_lot_id uuid, p_action text, p_reason text)` | True | authenticated, postgres, service_role | addon_package_lots (migration:tax@517bb0df:addon-portal/supabase/migrations/025_admin_revoke_restore_compensation_and_transaction_codes.sql) | 0 |
| `public.addon_admin_compensate_failed_order_v32(p_order_id uuid, p_reason text)` | True | authenticated, postgres, service_role | addon_package_lots (migration:tax@517bb0df:addon-portal/supabase/migrations/025_admin_revoke_restore_compensation_and_transaction_codes.sql) | 0 |
| `public.addon_admin_delete_custom_package(p_code text)` | True | authenticated, postgres, service_role |  (migration:tax@517bb0df:addon-portal/supabase/migrations/030_custom_package_delete_and_order.sql) | 1 |
| `public.addon_admin_grant_package_v32(p_user_id uuid, p_package_code text)` | True | authenticated, postgres, service_role | addon_package_lots (migration:tax@517bb0df:addon-portal/supabase/migrations/021_admin_direct_package_grant.sql) | 1 |
| `public.addon_admin_hide_package_history_v32(p_event_type text, p_event_id text, p_legacy boolean, p_reason text)` | True | authenticated, postgres, service_role |  (migration:tax@517bb0df:addon-portal/supabase/migrations/083_v207_admin_history_live_only.sql) | 0 |
| `public.addon_admin_list_mst_assignments(p_user_id uuid)` | True | authenticated, postgres, service_role |  (migration:tax@517bb0df:addon-portal/supabase/migrations/042_v115_mst_whitelist_mode_admin.sql) | 2 |
| `public.addon_admin_list_package_history_v32()` | True | authenticated, postgres, service_role |  (migration:tax@517bb0df:addon-portal/supabase/migrations/083_v207_admin_history_live_only.sql) | 0 |
| `public.addon_admin_list_users_v32(p_search text)` | True | authenticated, postgres, service_role |  (migration:tax@517bb0df:addon-portal/supabase/migrations/016_admin_customer_v32_snapshot.sql) | 1 |
| `public.addon_admin_package_transactions_v32(p_page integer, p_kind text, p_user_id uuid)` | True | authenticated, postgres, service_role |  (migration:tax@517bb0df:addon-portal/supabase/migrations/083_v207_admin_history_live_only.sql) | 0 |
| `public.addon_admin_search_package_transactions_v32(p_page integer, p_kind text, p_user_id uuid, p_order_query text)` | True | authenticated, postgres, service_role |  (migration:tax@517bb0df:addon-portal/supabase/migrations/083_v207_admin_history_live_only.sql) | 1 |
| `public.addon_admin_set_mst_profile_name(p_user_id uuid, p_mst text, p_display_name text)` | True | authenticated, postgres, service_role | addon_mst_assignments (migration:tax@517bb0df:addon-portal/supabase/migrations/037_admin_mst_profile_rename.sql) | 1 |
| `public.addon_admin_set_usage_mode_v120(p_user_id uuid, p_mode text)` | True | authenticated, postgres, service_role | addon_usage_modes (migration:tax@517bb0df:addon-portal/supabase/migrations/055_v1120_admin_customer_mode.sql) | 1 |
| `public.addon_confirm_gdt_mst_name(p_mst text, p_display_name text)` | True | authenticated, postgres, service_role | addon_mst_assignments (migration:tax@517bb0df:addon-portal/supabase/migrations/040_v113_verified_taxpayer_name.sql) | 0 |
| `public.addon_has_data_storage()` | False | postgres, service_role |  (migration:tax@517bb0df:addon-portal/supabase/migrations/038_data_storage_catalog_plan.sql) | 0 |
| `public.addon_list_my_mst_assignments()` | True | authenticated, postgres, service_role |  (migration:tax@517bb0df:addon-portal/supabase/migrations/041_v115_explicit_mst_whitelist.sql) | 5 |
| `public.addon_mark_mst_password_updated(p_mst text)` | True | authenticated, postgres, service_role | addon_mst_assignments (migration:tax@517bb0df:addon-portal/supabase/migrations/039_v113_dual_trial_invoice_mode_profile_metadata.sql) | 1 |
| `public.addon_my_mst_deletion_allowed_v115()` | True | authenticated, postgres, service_role |  (migration:tax@517bb0df:addon-portal/supabase/migrations/046_v115_trial_mst_status_and_delete_permission.sql) | 0 |
| `public.addon_process_sepay_payment(p_payment_reference text, p_provider_event_id text, p_amount bigint, p_payload jsonb)` | True | postgres, service_role | addon_package_lots (migration:tax@517bb0df:addon-portal/supabase/migrations/008_order_snapshot_and_expiry_display.sql) | 0 |
| `public.addon_redeem_package_unlock(p_code text)` | True | authenticated, postgres, service_role | addon_package_lots (migration:tax@517bb0df:addon-portal/supabase/migrations/010_package_unlock_codes.sql) | 0 |
| `public.addon_register_gdt_signin_v115(p_mst text)` | True | authenticated, postgres, service_role | addon_mst_assignments (catalog-definition) | 0 |
| `public.addon_remove_mst_profile_v113(p_mst text, p_confirm boolean)` | True | authenticated, postgres, service_role | addon_mst_assignments (catalog-definition) | 0 |
| `public.addon_remove_mst_profile_v33(p_mst text)` | True | authenticated, postgres, service_role | addon_mst_assignments (catalog-definition) | 0 |
| `public.addon_set_allowed_msts_v115(p_msts text[])` | True | authenticated, postgres, service_role | addon_mst_assignments (catalog-definition) | 0 |
| `public.addon_set_mst_profile_name(p_mst text, p_display_name text)` | True | authenticated, postgres, service_role | addon_mst_assignments (migration:tax@517bb0df:addon-portal/supabase/migrations/036_account_mst_profile_names.sql) | 0 |
| `public.addon_set_usage_mode(p_mode text)` | True | authenticated, postgres, service_role | addon_usage_modes (migration:tax@517bb0df:addon-portal/supabase/migrations/047_v117_shared_invoice_history.sql) | 0 |
| `public.addon_start_dual_trial()` | True | authenticated, postgres, service_role | addon_package_lots, addon_usage_modes (catalog-definition) | 0 |
| `public.addon_start_mst_trial(p_mst text)` | True | authenticated, postgres, service_role | addon_mst_assignments, addon_package_lots, addon_usage_modes (migration:tax@517bb0df:addon-portal/supabase/migrations/025_admin_revoke_restore_compensation_and_transaction_codes.sql) | 0 |
| `public.addon_trial_mst_status_v115(p_mst text)` | True | authenticated, postgres, service_role |  (migration:tax@517bb0df:addon-portal/supabase/migrations/046_v115_trial_mst_status_and_delete_permission.sql) | 0 |
| `public.addon_unlink_mst(p_mst text, p_user_id uuid)` | True | authenticated, postgres, service_role | addon_mst_assignments (catalog-definition) | 1 |
| `public.autotax_admin_compensate_failed_order_v118(p_order_id uuid, p_reason text)` | True | authenticated, postgres, service_role | addon_package_lots (migration:tax@517bb0df:docs/security/staging-baseline-20261115/20261115073626_autotax_staging_003_functions_batch_04.sql) | 0 |
| `public.autotax_admin_customer_activity_v209(p_user_id uuid, p_page integer, p_filter text)` | True | PUBLIC, anon, authenticated, postgres, service_role |  (catalog-definition) | 0 |
| `public.autotax_admin_hard_delete_v211(p_actor uuid, p_target uuid, p_expected_email text, p_confirmation text, p_execute boolean)` | True | PUBLIC, anon, authenticated, postgres, service_role | addon_package_lots (catalog-definition) | 0 |
| `public.autotax_admin_set_tendoo_mst_v126(p_user_id uuid, p_mst text, p_enabled boolean, p_expires_at timestamp with time zone)` | True | authenticated, postgres, service_role |  (migration:tax@517bb0df:docs/security/staging-baseline-20261115/20261115073638_autotax_staging_003_functions_batch_05.sql) | 0 |
| `public.autotax_allocate_mst_renewal_v120()` | True | postgres, service_role | addon_package_lots (migration:tax@517bb0df:addon-portal/supabase/migrations/063_v120_mst_purchase_mode_duration.sql) | 0 |
| `public.autotax_cancel_expired_qr_orders_v12412()` | False | postgres, service_role | ? (UNRESOLVED) | 0 |
| `public.autotax_claim_invoice_quota_v118(p_items jsonb)` | True | authenticated, postgres, service_role |  (migration:web:supabase/migrations/100_mst_share_contract_hardening.sql) | 3 |
| `public.autotax_cloud_claim_purges_v2(p_limit integer)` | True | postgres, service_role |  (migration:web:supabase/migrations/20261128090000_autotax_cloud_purge_claim_v2.sql) | 1 |
| `public.autotax_cloud_due_purges_v1(p_limit integer)` | True | postgres |  (migration:web:supabase/migrations/20261127180000_autotax_cloud_purge_rpc_v1.sql) | 0 |
| `public.autotax_cloud_share_allowed_v1(p_mst text, p_owner uuid, p_group uuid)` | True | authenticated, postgres, service_role | ? (UNRESOLVED) | 1 |
| `public.autotax_combo_companion_lot_v118()` | True | postgres, service_role | addon_package_lots (migration:tax@517bb0df:docs/security/staging-baseline-20261115/20261115073638_autotax_staging_003_functions_batch_05.sql) | 0 |
| `public.autotax_combo_suspend_companion_v118()` | True | postgres, service_role | addon_package_lots (migration:tax@517bb0df:docs/security/staging-baseline-20261115/20261115073638_autotax_staging_003_functions_batch_05.sql) | 0 |
| `public.autotax_create_package_order_v119(p_package_code text, p_coupon_code text, p_replace_order_id uuid)` | True | postgres, service_role | addon_package_lots (migration:tax@517bb0df:docs/security/staging-baseline-20261115/20261115073638_autotax_staging_003_functions_batch_05.sql) | 0 |
| `public.autotax_create_package_order_v123a(p_package_code text, p_coupon_code text, p_replace_order_id uuid, p_mst_purchase_mode text)` | True | postgres, service_role | addon_package_lots (migration:tax@517bb0df:addon-portal/supabase/migrations/066_v123a_zero_coupon_footer_links.sql) | 0 |
| `public.autotax_mst_consent_decide_v128(p_mst text, p_grant boolean)` | True | authenticated, postgres, service_role | addon_mst_assignments, autotax_mst_consent_v128 (catalog-definition) | 1 |
| `public.autotax_mst_consent_status_v128(p_mst text)` | True | authenticated, postgres, service_role |  (catalog-definition) | 1 |
| `public.autotax_my_entitlements_v118()` | True | authenticated, postgres, service_role | addon_usage_modes (migration:web:supabase/migrations/100_mst_share_contract_hardening.sql) | 7 |
| `public.autotax_personal_claim_invoice_quota_v119(p_items jsonb)` | True | authenticated, postgres, service_role | addon_package_lots (migration:tax@517bb0df:docs/security/staging-baseline-20261115/20261115073645_autotax_staging_003_functions_batch_07.sql) | 0 |
| `public.autotax_personal_entitlements_v119()` | True | authenticated, postgres, service_role |  (migration:tax@517bb0df:docs/security/staging-baseline-20261115/20261115073645_autotax_staging_003_functions_batch_07.sql) | 0 |
| `public.autotax_personal_verify_mst_v119(p_mst text)` | True | authenticated, postgres, service_role |  (migration:tax@517bb0df:docs/security/staging-baseline-20261115/20261115073645_autotax_staging_003_functions_batch_07.sql) | 0 |
| `public.autotax_sepay_credit_v200(p_payment_reference text, p_provider_event_id text, p_amount_vnd bigint, p_bank_account text, p_payload_sha256 text)` | True | postgres, service_role | addon_package_lots (migration:tax@517bb0df:docs/security/staging-baseline-20261115/20261115073645_autotax_staging_003_functions_batch_07.sql) | 0 |
| `public.autotax_set_mst_purchase_mode_v120(p_order_id uuid, p_mode text)` | True | postgres, service_role |  (migration:tax@517bb0df:addon-portal/supabase/migrations/063_v120_mst_purchase_mode_duration.sql) | 0 |
| `public.autotax_set_usage_mode_v118(p_mode text)` | True | authenticated, postgres, service_role | addon_usage_modes (migration:tax@517bb0df:docs/security/staging-baseline-20261115/20261115073645_autotax_staging_003_functions_batch_07.sql) | 1 |
| `public.autotax_share_authorized_v1(p_mst text)` | True | authenticated, postgres, service_role |  (catalog-definition) | 0 |
| `public.autotax_share_capacity_v1()` | True | authenticated, postgres, service_role |  (migration:web:supabase/migrations/096_mst_share_cleanroom_v1.sql) | 2 |
| `public.autotax_share_password_write_v1(p_group uuid, p_mst text, p_password text)` | True | authenticated, postgres, service_role |  (migration:web:supabase/migrations/096_mst_share_cleanroom_v1.sql) | 0 |
| `public.autotax_share_profiles_v1()` | True | authenticated, postgres, service_role |  (migration:web:supabase/migrations/096_mst_share_cleanroom_v1.sql) | 2 |
| `public.autotax_share_set_msts_v1(p_group uuid, p_user uuid, p_msts text[])` | True | authenticated, postgres, service_role |  (migration:web:supabase/migrations/096_mst_share_cleanroom_v1.sql) | 0 |
| `public.autotax_tendoo_checkout_v126(p_mst text)` | True | authenticated, postgres, service_role |  (migration:tax@517bb0df:docs/security/staging-baseline-20261115/20261115073648_autotax_staging_003_functions_batch_08.sql) | 0 |
| `public.autotax_tendoo_entitlement_v125(p_mst text)` | False | authenticated, postgres, service_role |  (migration:tax@517bb0df:docs/security/staging-baseline-20261115/20261115073648_autotax_staging_003_functions_batch_08.sql) | 5 |
| `public.autotax_tendoo_reserve_mutation_v125(p_user_id uuid, p_mst text, p_store_id text, p_action text, p_request_id uuid, p_payload_sha256 text, p_resources text[])` | False | postgres, service_role |  (migration:tax@517bb0df:docs/security/staging-baseline-20261115/20261115073648_autotax_staging_003_functions_batch_08.sql) | 0 |
| `public.autotax_tracuu_access_v1()` | True | authenticated, postgres, service_role |  (migration:tax@517bb0df:addon-portal/supabase/migrations/093_tracuu_one_immutable_mst.sql) | 4 |
| `public.autotax_vault_replace_v2(p_expected jsonb, p_rows jsonb, p_rotate boolean)` | True | authenticated, postgres, service_role | addon_mst_password_v118, addon_profiles (catalog-definition) | 2 |
| `public.autotax_vault_snapshot_v2()` | True | authenticated, postgres, service_role |  (catalog-definition) | 2 |
| `public.autotax_vault_write_guard_v2()` | False | PUBLIC, anon, authenticated, postgres, service_role |  (catalog-definition) | 0 |

### Table privileges / RLS / triggers (catalog)

- `public.addon_mst_assignments` rls=True acl=`{postgres=arwdDxtm/postgres,authenticated=r/postgres,service_role=arwdDxt/postgres}` triggers=1
- `public.addon_mst_password_v118` rls=True acl=`{postgres=arwdDxtm/postgres,authenticated=arwd/postgres,service_role=arwdDxt/postgres}` triggers=1
- `public.addon_package_lots` rls=True acl=`{postgres=arwdDxtm/postgres,authenticated=r/postgres,service_role=arwdDxt/postgres}` triggers=4
- `public.addon_profiles` rls=True acl=`{postgres=arwdDxtm/postgres,authenticated=r/postgres,service_role=arwdDxt/postgres}` triggers=0
- `public.addon_usage_modes` rls=True acl=`{postgres=arwdDxtm/postgres,service_role=arwdDxt/postgres}` triggers=0
- `public.autotax_mst_consent_v128` rls=True acl=`{postgres=arwdDxtm/postgres,service_role=arwdDxt/postgres}` triggers=0
- `auth.sessions` rls=True acl=`{postgres=ar*wdDxtm/supabase_auth_admin,supabase_auth_admin=arwdDxtm/supabase_auth_admin,dashboard_user=arwdDxtm/supabase_auth_admin}` triggers=0

### Policies

- addon_mst_assignments.addon_mst_assignments_read SELECT ['authenticated']
- addon_mst_password_v118.v118_delete_owner DELETE ['authenticated']
- addon_mst_password_v118.v118_insert_owner INSERT ['authenticated']
- addon_mst_password_v118.v118_select_owner SELECT ['authenticated']
- addon_mst_password_v118.v118_update_owner UPDATE ['authenticated']
- addon_package_lots.addon_lots_read SELECT ['authenticated']
- addon_profiles.profile self or admin SELECT ['authenticated']
- addon_usage_modes.tendoo126_usage_mode_read_own SELECT ['authenticated']

PUBLIC-executable: ['public.autotax_order_cancelled_at_v136', 'public.autotax_tracuu_no_mst_reset_v2', 'public.autotax_admin_customer_activity_v209', 'public.autotax_admin_customer_consumption_v206', 'public.autotax_admin_hard_delete_v211', 'public.autotax_vault_write_guard_v2']

## Client direct table access to vault/rights tables

| repo | file:line | kind | target | op |
|---|---|---|---|---|
| web | docs/mst-share-v1.js:154 | table | addon_mst_assignments | select |
| web | docs/mst-sync.js:8 | rest | addon_mst_password_v118 |  |
| web | docs/web/web.js:642 | table | addon_mst_assignments | select |
| addon | mst-sync.js:8 | rest | addon_mst_password_v118 |  |
| addon | mst-sync.js:9 | rest | autotax_tendoo_identity_v1 |  |
