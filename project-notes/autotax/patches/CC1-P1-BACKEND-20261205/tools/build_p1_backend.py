"""Generate cc1/10-p1-backend-red2-red3-l3.sql (forward) and its rollback from the EXACT live production bodies.

Inputs (A8 read-only captures):
  trigger catalog e2df6c21 (suspend/renewal), grace-lock catalog 2f1e1d3c, routine catalog 88c365d1 (v211, claim).
Forward: fingerprint-gated preimage -> repaired bodies -> postimage gate (md5 values passed in after measuring on PG17).
Rollback: postimage gate -> the exact live bodies verbatim -> drop helper + NOT VALID FKs -> preimage gate.
usage: build_p1_backend.py <trigger_json> <grace_json> <routine_json> <out_dir> [postimage_json]
"""
import json
import os
import sys

TRIG, GRACE, ROUT, OUT = sys.argv[1:5]
POST = json.load(open(sys.argv[5])) if len(sys.argv) > 5 else None
t = {r["name"]: r for r in json.load(open(TRIG, encoding="utf-8-sig"))["targets"]["production"]["routines"]}
g = {r["name"]: r for r in json.load(open(GRACE, encoding="utf-8-sig"))["targets"]["production"]["rows"]}
x = {r["name"]: r for r in json.load(open(ROUT, encoding="utf-8-sig"))["targets"]["production"]["rows"]}

SUSPEND, RENEW = t["autotax_combo_suspend_companion_v118"], t["autotax_allocate_mst_renewal_v120"]
V211, CLAIM = x["autotax_admin_hard_delete_v211"], x["autotax_cloud_claim_purges_v2"]
GL = g["grace_lock"]
SIGS = {
    "suspend": ("public.autotax_combo_suspend_companion_v118()", SUSPEND["md5"]),
    "renewal": ("public.autotax_allocate_mst_renewal_v120()", RENEW["md5"]),
    "v211": ("public.autotax_admin_hard_delete_v211(uuid,uuid,text,text,boolean)", V211["md5"]),
    "claim": ("public.autotax_cloud_claim_purges_v2(integer)", CLAIM["md5"]),
    "grace_lock": ("autotax_cloud_private.grace_lock(uuid,text)", GL["md5"]),
}


def body(r):
    return r.get("definition") or r["body"]


def must_replace(text, old, new):
    assert text.count(old) == 1, (old[:60], text.count(old))
    return text.replace(old, new)


# RED-2 (Auth cascade): the parent auth.users row is already gone when the FK cascade deletes the lots;
# do not suspend a companion of an account that no longer exists (the companion is deleted by the same cascade).
suspend_new = must_replace(body(SUSPEND), " if old.family<>'mst' then return old; end if;\n",
                           " if old.family<>'mst' then return old; end if;\n"
                           " -- CC1 P1 RED-2: account erasure (auth.users row already deleted by the cascade) never suspends.\n"
                           " if not exists(select 1 from auth.users u where u.id=old.user_id) then return old; end if;\n")
# RED-3: restoring a revoked lot re-inserts the saved row; it is not a new duration purchase.
renew_new = must_replace(body(RENEW),
                         " if pg_trigger_depth()>1 or new.family<>'mst' or new.order_id is null then return new;end if;\n",
                         " if pg_trigger_depth()>1 or new.family<>'mst' or new.order_id is null then return new;end if;\n"
                         " -- CC1 P1 RED-3: admin restore of a revoked lot (revocation still open) is not a renewal purchase.\n"
                         " if exists(select 1 from public.addon_package_revocations r where r.lot_id=new.id and r.restored_at is null)\n"
                         " then return new;end if;\n")
# RED-2 (admin path): delete combo companion lots first, so the BEFORE DELETE suspend trigger never edits a row
# that the following bulk lot delete removes.
v211_new = must_replace(body(V211), " DELETE FROM public.autotax_combo_suspensions_v118 WHERE user_id=p_target;\n",
                        " -- CC1 P1 RED-2: companion invoice lots first (link rows cascade), then the rest; no suspension is created.\n"
                        " DELETE FROM public.addon_package_lots l WHERE l.user_id=p_target AND EXISTS(\n"
                        "  SELECT 1 FROM public.autotax_combo_lot_links_v118 x WHERE x.companion_lot_id=l.id);\n"
                        " DELETE FROM public.autotax_combo_suspensions_v118 WHERE user_id=p_target;\n")
# L3: the purge claim must never wait on a grace lock while holding another one; skip a busy row (next run claims it).
claim_new = must_replace(body(CLAIM), "  perform autotax_cloud_private.grace_lock(r.user_id, r.mst);\n",
                         "  -- CC1 P1 L3: try-lock, skip a row whose grace lock is held (no lock-order cycle with grant triggers).\n"
                         "  continue when not autotax_cloud_private.grace_try_lock(r.user_id, r.mst);\n")
TRY = """CREATE OR REPLACE FUNCTION autotax_cloud_private.grace_try_lock(p_user uuid, p_mst text)
 RETURNS boolean
 LANGUAGE sql
 SET search_path TO ''
AS $function$
 select pg_try_advisory_xact_lock(hashtextextended('autotax_cloud_grace|'||p_user::text||'|'||p_mst, 0));
$function$"""


def gate(name, pairs, err):
    lines = [f"do ${name}$ begin"]
    for sig, md5 in pairs:
        lines.append(f" if md5(pg_get_functiondef(to_regprocedure('{sig}'))) is distinct from '{md5}' then"
                     f" raise exception '{err} %', '{sig}'; end if;")
    return lines


pre = gate("pre", [v for v in SIGS.values()], "CC1_P1_PREIMAGE_MISMATCH")
pre += [" if to_regprocedure('autotax_cloud_private.grace_try_lock(uuid,text)') is not null"
        " or exists(select 1 from pg_constraint where conname in ('cc1_p1_suspensions_user_fk','cc1_p1_revocations_user_fk'))"
        " then raise exception 'CC1_P1_ALREADY_APPLIED'; end if;", "end $pre$;"]
fwd = ["-- CC1 P1 backend (production target): RED-2 account erasure with Combo, RED-3 restore vs renewal, L3 purge-claim lock order.",
       "-- Fingerprint-gated, single transaction. Preimage = exact live bodies (A8 catalogs e2df6c21, 2f1e1d3c, 88c365d1).",
       "-- ACL/owner of replaced functions are kept by CREATE OR REPLACE; new helper is postgres-only like grace_lock.",
       "begin;", "set local lock_timeout = '5s';", *pre,
       suspend_new.rstrip("\n") + ";", renew_new.rstrip("\n") + ";", TRY + ";",
       "revoke all on function autotax_cloud_private.grace_try_lock(uuid,text) from public, anon, authenticated, service_role;",
       claim_new.rstrip("\n") + ";", v211_new.rstrip("\n") + ";",
       "-- RED-2 (Auth path): rows without a user FK must not outlive the account (NOT VALID: existing rows not rescanned).",
       "alter table public.autotax_combo_suspensions_v118 add constraint cc1_p1_suspensions_user_fk foreign key (user_id)"
       " references auth.users(id) on delete cascade not valid;",
       "alter table public.addon_package_revocations add constraint cc1_p1_revocations_user_fk foreign key (user_id)"
       " references auth.users(id) on delete cascade not valid;"]
if POST:
    fwd += gate("post", [(SIGS[k][0], POST[k]) for k in SIGS if k != "grace_lock"] +
                [("autotax_cloud_private.grace_try_lock(uuid,text)", POST["grace_try_lock"])], "CC1_P1_POSTIMAGE_MISMATCH") + ["end $post$;"]
fwd += ["commit;", ""]
rb = ["-- Rollback of CC1 P1 backend: restores the exact live bodies, drops the helper and the two NOT VALID FKs.", "begin;",
      "set local lock_timeout = '5s';"]
if POST:
    rb += gate("post", [(SIGS[k][0], POST[k]) for k in SIGS if k != "grace_lock"] +
               [("autotax_cloud_private.grace_try_lock(uuid,text)", POST["grace_try_lock"])], "CC1_P1_ROLLBACK_NOT_POSTIMAGE") + ["end $post$;"]
rb += ["alter table public.autotax_combo_suspensions_v118 drop constraint if exists cc1_p1_suspensions_user_fk;",
       "alter table public.addon_package_revocations drop constraint if exists cc1_p1_revocations_user_fk;",
       body(V211).rstrip("\n") + ";", body(CLAIM).rstrip("\n") + ";",
       "drop function autotax_cloud_private.grace_try_lock(uuid,text);",
       body(RENEW).rstrip("\n") + ";", body(SUSPEND).rstrip("\n") + ";",
       *gate("pre", [v for v in SIGS.values()], "CC1_P1_ROLLBACK_PREIMAGE_NOT_RESTORED"), "end $pre$;", "commit;", ""]
os.makedirs(OUT, exist_ok=True)
for name, lines in (("10-p1-backend-red2-red3-l3.sql", fwd), ("10-p1-backend-red2-red3-l3-rollback.sql", rb)):
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))
print(json.dumps({k: v[1] for k, v in SIGS.items()}))
