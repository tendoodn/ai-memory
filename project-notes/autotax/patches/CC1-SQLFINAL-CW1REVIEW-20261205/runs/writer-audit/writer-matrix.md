# CC1 effective writer matrix after candidate FORWARD (isolated PG17, synthetic)

## production (fixture + CC1 FORWARD + cc1/04)

### privileges

```
public.addon_mst_assignments | service_role | DELETE,INSERT,TRUNCATE,UPDATE
public.addon_mst_password_v118 | authenticated | DELETE,INSERT,UPDATE
public.addon_mst_password_v118 | service_role | DELETE,INSERT,TRUNCATE,UPDATE
public.addon_package_lots | service_role | DELETE,INSERT,TRUNCATE,UPDATE
public.addon_profiles | service_role | DELETE,INSERT,TRUNCATE,UPDATE
public.addon_usage_modes | service_role | DELETE,INSERT,TRUNCATE,UPDATE
public.autotax_mst_consent_v128 | service_role | DELETE,INSERT,TRUNCATE,UPDATE
public.autotax_tendoo_identity_v1 | authenticated | DELETE,INSERT,UPDATE
public.autotax_tendoo_identity_v1 | service_role | DELETE,INSERT,TRUNCATE,UPDATE
```

### column_update

```
(none)
```

### triggers

```
addon_mst_assignments | autotax_cloud_mst_grace | O | INSERT/DELETE/UPDATE | ROW | autotax_cloud_private.track_mst_grace
addon_mst_password_v118 | autotax_mst_vault_truncate_guard_v1 | O | TRUNCATE | STATEMENT | autotax_private.guard_mst_vault_truncate_v1
addon_mst_password_v118 | autotax_mst_vault_writer_fence_v1 | O | INSERT/DELETE/UPDATE | ROW | autotax_private.guard_mst_vault_legacy_write_v1
addon_mst_password_v118 | autotax_vault_write_guard_v2 | O | INSERT/DELETE/UPDATE | ROW | autotax_vault_write_guard_v2
addon_package_lots | autotax_apply_package_validity_v118 | O | INSERT | ROW | autotax_apply_package_validity_v118
addon_package_lots | autotax_combo_companion_lot_v118 | O | INSERT | ROW | autotax_combo_companion_lot_v118
addon_package_lots | autotax_combo_suspend_companion_v118 | O | DELETE | ROW | autotax_combo_suspend_companion_v118
addon_package_lots | zz_autotax_allocate_mst_renewal_v120 | O | INSERT | ROW | autotax_allocate_mst_renewal_v120
addon_profiles | autotax_mst_vault_epoch_guard_v1 | O | INSERT/DELETE/UPDATE | ROW | autotax_private.guard_mst_vault_epoch_v1
addon_profiles | autotax_mst_vault_truncate_guard_v1 | O | TRUNCATE | STATEMENT | autotax_private.guard_mst_vault_truncate_v1
autotax_tendoo_identity_v1 | autotax_mst_vault_truncate_guard_v1 | O | TRUNCATE | STATEMENT | autotax_private.guard_mst_vault_truncate_v1
autotax_tendoo_identity_v1 | autotax_mst_vault_writer_fence_v1 | O | INSERT/DELETE/UPDATE | ROW | autotax_private.guard_mst_vault_legacy_write_v1
```

### write_policies

```
public.addon_mst_password_v118 | v118_delete_owner | DELETE | {authenticated} | (( SELECT auth.uid() AS uid) = user_id)
public.addon_mst_password_v118 | v118_insert_owner | INSERT | {authenticated} | (( SELECT auth.uid() AS uid) = user_id)
public.addon_mst_password_v118 | v118_update_owner | UPDATE | {authenticated} | (( SELECT auth.uid() AS uid) = user_id)
public.autotax_tendoo_identity_v1 | identity_owner_delete | DELETE | {authenticated} | (( SELECT auth.uid() AS uid) = user_id)
public.autotax_tendoo_identity_v1 | identity_owner_insert | INSERT | {authenticated} | (( SELECT auth.uid() AS uid) = user_id)
public.autotax_tendoo_identity_v1 | identity_owner_update | UPDATE | {authenticated} | (( SELECT auth.uid() AS uid) = user_id)
```

### definer_writers

```
autotax_private.auto_dual_trial_v121(uuid,text) |  | addon_package_lots,addon_usage_modes
addon_register_gdt_signin_v115(text) | authenticated,service_role | addon_mst_assignments
addon_remove_mst_profile_v113(text,boolean) | authenticated,service_role | addon_mst_assignments
addon_remove_mst_profile_v33(text) | authenticated,service_role | addon_mst_assignments
addon_set_allowed_msts_v115(text[]) | authenticated,service_role | addon_mst_assignments
addon_start_dual_trial() | authenticated,service_role | addon_package_lots,addon_usage_modes
addon_unlink_mst(text,uuid) | authenticated,service_role | addon_mst_assignments
autotax_admin_hard_delete_v211(uuid,uuid,text,text,boolean) | service_role | addon_package_lots
autotax_mst_consent_decide_v128(text,boolean) | authenticated,service_role | addon_mst_assignments,autotax_mst_consent_v128
autotax_mst_permission_set_v129(text,boolean) | authenticated,service_role | addon_mst_assignments,autotax_mst_consent_v128
autotax_private.autotax_vault_replace_v2(jsonb,jsonb,boolean) |  | addon_mst_password_v118,addon_profiles
autotax_private.lock_mst_vault_writer_v1(uuid) |  | mst_vault_writer_fence_v1
autotax_vault_replace_v2(jsonb,jsonb,boolean) | authenticated,service_role | mst_vault_writer_fence_v1
autotax_vault_broker_v1(text,uuid,uuid,integer,jsonb) | autotax_vault_broker | mst_vault_challenges_v1,mst_vault_envelopes_v1
```

### fk_cascade_from_auth_users

```
addon_mst_assignments | addon_mst_assignments_user_id_fkey | c
addon_mst_password_v118 | addon_mst_password_v118_user_id_fkey | c
addon_package_lots | addon_package_lots_user_id_fkey | c
addon_profiles | addon_profiles_user_id_fkey | c
addon_usage_modes | addon_usage_modes_user_id_fkey | c
autotax_mst_consent_v128 | autotax_mst_consent_v128_user_id_fkey | c
autotax_tendoo_identity_v1 | autotax_tendoo_identity_v1_user_id_fkey | c
autotax_private.mst_vault_writer_fence_v1 | mst_vault_writer_fence_v1_user_id_fkey | c
autotax_private.mst_vault_envelopes_v1 | mst_vault_envelopes_v1_user_id_fkey | c
autotax_private.mst_vault_challenges_v1 | mst_vault_challenges_v1_user_id_fkey | c
```

## staging (fixture + CC1 FORWARD + cc1/04)

### privileges

```
public.addon_mst_assignments | service_role | DELETE,INSERT,TRUNCATE,UPDATE
public.addon_mst_password_v118 | authenticated | DELETE,INSERT,UPDATE
public.addon_mst_password_v118 | service_role | DELETE,INSERT,TRUNCATE,UPDATE
public.addon_package_lots | service_role | DELETE,INSERT,TRUNCATE,UPDATE
public.addon_profiles | service_role | DELETE,INSERT,TRUNCATE,UPDATE
public.addon_usage_modes | service_role | DELETE,INSERT,TRUNCATE,UPDATE
public.autotax_mst_consent_v128 | service_role | DELETE,INSERT,TRUNCATE,UPDATE
```

### column_update

```
(none)
```

### triggers

```
addon_mst_assignments | autotax_cloud_mst_grace | O | INSERT/DELETE/UPDATE | ROW | autotax_cloud_private.track_mst_grace
addon_mst_password_v118 | autotax_mst_vault_truncate_guard_v1 | O | TRUNCATE | STATEMENT | autotax_private.guard_mst_vault_truncate_v1
addon_mst_password_v118 | autotax_mst_vault_writer_fence_v1 | O | INSERT/DELETE/UPDATE | ROW | autotax_private.guard_mst_vault_legacy_write_v1
addon_mst_password_v118 | autotax_vault_write_guard_v2 | O | INSERT/DELETE/UPDATE | ROW | autotax_vault_write_guard_v2
addon_package_lots | autotax_apply_package_validity_v118 | O | INSERT | ROW | autotax_apply_package_validity_v118
addon_package_lots | autotax_combo_companion_lot_v118 | O | INSERT | ROW | autotax_combo_companion_lot_v118
addon_package_lots | autotax_combo_suspend_companion_v118 | O | DELETE | ROW | autotax_combo_suspend_companion_v118
addon_package_lots | zz_autotax_allocate_mst_renewal_v120 | O | INSERT | ROW | autotax_allocate_mst_renewal_v120
addon_profiles | autotax_mst_vault_epoch_guard_v1 | O | INSERT/DELETE/UPDATE | ROW | autotax_private.guard_mst_vault_epoch_v1
addon_profiles | autotax_mst_vault_truncate_guard_v1 | O | TRUNCATE | STATEMENT | autotax_private.guard_mst_vault_truncate_v1
```

### write_policies

```
public.addon_mst_password_v118 | v118_delete_owner | DELETE | {authenticated} | (( SELECT auth.uid() AS uid) = user_id)
public.addon_mst_password_v118 | v118_insert_owner | INSERT | {authenticated} | (( SELECT auth.uid() AS uid) = user_id)
public.addon_mst_password_v118 | v118_update_owner | UPDATE | {authenticated} | (( SELECT auth.uid() AS uid) = user_id)
```

### definer_writers

```
addon_register_gdt_signin_v115(text) | authenticated,service_role | addon_mst_assignments
addon_remove_mst_profile_v113(text,boolean) | authenticated,service_role | addon_mst_assignments
addon_remove_mst_profile_v33(text) | authenticated,service_role | addon_mst_assignments
addon_set_allowed_msts_v115(text[]) | authenticated,service_role | addon_mst_assignments
addon_start_dual_trial() | authenticated,service_role | addon_package_lots,addon_usage_modes
addon_unlink_mst(text,uuid) | authenticated,service_role | addon_mst_assignments
autotax_admin_hard_delete_v211(uuid,uuid,text,text,boolean) | service_role | addon_package_lots
autotax_mst_consent_decide_v128(text,boolean) | authenticated,service_role | addon_mst_assignments,autotax_mst_consent_v128
autotax_private.autotax_vault_replace_v2(jsonb,jsonb,boolean) |  | addon_mst_password_v118,addon_profiles
autotax_mst_permission_set_v129(text,boolean) | authenticated,service_role | addon_mst_assignments,autotax_mst_consent_v128
autotax_private.lock_mst_vault_writer_v1(uuid) |  | mst_vault_writer_fence_v1
autotax_vault_replace_v2(jsonb,jsonb,boolean) | authenticated,service_role | mst_vault_writer_fence_v1
autotax_vault_broker_v1(text,uuid,uuid,integer,jsonb) | autotax_vault_broker | mst_vault_challenges_v1,mst_vault_envelopes_v1
```

### fk_cascade_from_auth_users

```
addon_mst_assignments | addon_mst_assignments_user_id_fkey | c
addon_mst_password_v118 | addon_mst_password_v118_user_id_fkey | c
addon_package_lots | addon_package_lots_user_id_fkey | c
addon_profiles | addon_profiles_user_id_fkey | c
addon_usage_modes | addon_usage_modes_user_id_fkey | c
autotax_mst_consent_v128 | autotax_mst_consent_v128_user_id_fkey | c
autotax_private.mst_vault_writer_fence_v1 | mst_vault_writer_fence_v1_user_id_fkey | c
autotax_private.mst_vault_envelopes_v1 | mst_vault_envelopes_v1_user_id_fkey | c
autotax_private.mst_vault_challenges_v1 | mst_vault_challenges_v1_user_id_fkey | c
```

