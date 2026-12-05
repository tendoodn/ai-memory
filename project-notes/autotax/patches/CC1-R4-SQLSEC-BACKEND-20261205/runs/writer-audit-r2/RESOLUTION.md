# CC1 r4 · all-writer audit: the routines left without source in r3

The r3 static audit (tax@517bb0df tree + Web) left 3 production and 2 staging routines without source (UNRESOLVED). r4 searched the full history of `tax` and `hddv` (`git log --all -S`) and saved byte-exact copies under `src/`.

| routine | target(s) | source found | writes | Vault/rights write | result |
|---|---|---|---|---|---|
| `public.autotax_cancel_expired_qr_orders_v12412()` | prod + staging | tax `58697f07` `supabase/sql/20261118_autotax_v12412_expire_unpaid_qr_orders.sql` | `addon_orders.status` → cancelled (SECURITY INVOKER, cron as postgres, REVOKE from API roles) | none | RESOLVED: not a Vault/rights writer |
| `public.autotax_tendoo_checkout_v127(text,text,uuid)` | prod | tax `650c4fde` `supabase/sql/20261118_tendoo_checkout_42883_production_snapshot.sql` | tendoo orders / coupon redemptions / entitlements / audit | none | RESOLVED: not a Vault writer. **Drift:** the A6 read-only snapshot of v126/v127 differs from this 18-11 source; the A6 version drops the "3 pending QR" limit (diff in `runs/legal-fp`). cc1/08 gates on the A6 fingerprint `cd1849f2…`. |
| `public.autotax_cloud_share_allowed_v1(text,uuid,uuid)` | staging | hddv `5dbd7f20` `cloudflare/xml-sync/shared-rights.staging.sql` | none (STABLE SQL, returns boolean) | none | RESOLVED: read-only |
| `public.autotax_admin_grant_selected_msts_v127(uuid,text,text[])` | prod | **no CREATE in any repo or history**. Only tax `ff9bf36e`, a hotfix that rewrites the live body through `pg_get_functiondef`. Called directly from `docs/admin/index.html` (hddv `e20e47b0`/`ea818e8b`) as authenticated. | unknown | unknown | **BLOCKED / RED-PENDING**: SECURITY DEFINER with EXECUTE for authenticated. The admin check and its writes cannot be verified without its live body. A8 must take a read-only `pg_get_functiondef` export (no live write). |

Net result: production 1 of 67 routines unresolved (was 3), staging 0 of 65 (was 2).
