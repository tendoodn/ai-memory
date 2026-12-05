-- CC1 PROPOSAL (TEST-NO-GO): close the A4 residual "privileged TRUNCATE / direct epoch" gap.
-- Applies to production and staging after the target's 03-broker-acl-review.sql. No live execution authorized.
-- 1) TRUNCATE skips row triggers, so the Vault V2 row fence never sees it. A statement-level BEFORE TRUNCATE
--    trigger refuses it for every non-owner role (service_role holds TRUNCATE in both catalogs), including the
--    cascaded TRUNCATE reached through auth.users ... CASCADE.
-- 2) addon_profiles.mst_vault_epoch decides fence sealing and broker challenge/envelope validity. Only the V2
--    replace path (fence.replace_xid = current transaction) may change it, and only upwards. Deleting the
--    profile of a live account (which would reset the epoch to 1 on re-insert) is refused; the auth.users FK
--    cascade on account deletion keeps working, as in guard_mst_vault_legacy_write_v1.
begin;
set local lock_timeout = '5s';
set local statement_timeout = '90s';

do $cc1_guard$
begin
  if md5(pg_get_functiondef(to_regprocedure('autotax_private.guard_mst_vault_legacy_write_v1()'))) is distinct from '778d7dd81c0f612b3ff08188d69549e4'
     or md5(pg_get_functiondef(to_regprocedure('autotax_private.lock_mst_vault_writer_v1(uuid)'))) is distinct from 'c931845fe2ec8b1e4fb7ddce08a04634'
     or md5(pg_get_functiondef(to_regprocedure('public.autotax_vault_replace_v2(jsonb,jsonb,boolean)'))) is distinct from '35af252c9476fa4c74fd424ea202b847'
     or md5(pg_get_functiondef(to_regprocedure('autotax_private.autotax_vault_replace_v2(jsonb,jsonb,boolean)'))) is distinct from 'ff7ee0622d8f0fae52ab9c13dbb8d5e0'
     or to_regprocedure('public.autotax_vault_broker_v1(text,uuid,uuid,integer,jsonb)') is null then
    raise exception 'CC1 guard: Vault V2 fence/broker postimage does not match A4 + CC1 candidate';
  end if;
  if to_regprocedure('autotax_private.guard_mst_vault_truncate_v1()') is not null
     or to_regprocedure('autotax_private.guard_mst_vault_epoch_v1()') is not null then
    raise exception 'CC1 guard: truncate/epoch guard already present';
  end if;
end
$cc1_guard$;

lock table public.addon_profiles, public.addon_mst_password_v118 in share row exclusive mode;

create function autotax_private.guard_mst_vault_truncate_v1()
returns trigger
language plpgsql security definer set search_path = ''
as $function$
begin
  raise sqlstate 'PT409' using message = 'MST_VAULT_TRUNCATE_FORBIDDEN',
    detail = TG_TABLE_SCHEMA || '.' || TG_TABLE_NAME;
end
$function$;

create function autotax_private.guard_mst_vault_epoch_v1()
returns trigger
language plpgsql security definer set search_path = ''
as $function$
declare
  fence autotax_private.mst_vault_writer_fence_v1;
begin
  if TG_OP = 'INSERT' then
    -- A new profile starts at epoch 1; only the V2 replace path may raise it.
    if new.mst_vault_epoch is distinct from 1 then
      raise sqlstate 'PT409' using message = 'MST_VAULT_EPOCH_IMMUTABLE';
    end if;
    return new;
  end if;
  select * into fence from autotax_private.mst_vault_writer_fence_v1 where user_id = old.user_id;
  if TG_OP = 'DELETE' then
    -- Account deletion cascades from auth.users: allow, exactly like the row fence.
    if not exists (select from auth.users where id = old.user_id) then
      return old;
    end if;
    if old.mst_vault_epoch > 1 or coalesce(fence.sealed, false) then
      raise sqlstate 'PT409' using message = 'MST_VAULT_EPOCH_IMMUTABLE';
    end if;
    return old;
  end if;
  if new.user_id is distinct from old.user_id
     and (old.mst_vault_epoch > 1 or coalesce(fence.sealed, false)) then
    raise sqlstate 'PT409' using message = 'MST_VAULT_OWNER_IMMUTABLE';
  end if;
  if new.mst_vault_epoch is distinct from old.mst_vault_epoch then
    if new.mst_vault_epoch is null or new.mst_vault_epoch <= old.mst_vault_epoch
       or fence.replace_xid is distinct from pg_catalog.pg_current_xact_id() then
      raise sqlstate 'PT409' using message = 'MST_VAULT_EPOCH_IMMUTABLE';
    end if;
  end if;
  return new;
end
$function$;

revoke all on function autotax_private.guard_mst_vault_truncate_v1() from public, anon, authenticated, service_role;
revoke all on function autotax_private.guard_mst_vault_epoch_v1() from public, anon, authenticated, service_role;

create trigger autotax_mst_vault_truncate_guard_v1
before truncate on public.addon_mst_password_v118
for each statement execute function autotax_private.guard_mst_vault_truncate_v1();

create trigger autotax_mst_vault_truncate_guard_v1
before truncate on public.addon_profiles
for each statement execute function autotax_private.guard_mst_vault_truncate_v1();

create trigger autotax_mst_vault_epoch_guard_v1
before insert or update or delete on public.addon_profiles
for each row execute function autotax_private.guard_mst_vault_epoch_v1();

do $legacy_identity$
begin
  if to_regclass('public.autotax_tendoo_identity_v1') is not null then
    create trigger autotax_mst_vault_truncate_guard_v1
    before truncate on public.autotax_tendoo_identity_v1
    for each statement execute function autotax_private.guard_mst_vault_truncate_v1();
  end if;
end
$legacy_identity$;

do $cc1_post$
begin
  if (select count(*) from pg_trigger
      where tgname = 'autotax_mst_vault_truncate_guard_v1' and tgenabled = 'O'
        and tgfoid = 'autotax_private.guard_mst_vault_truncate_v1()'::regprocedure)
     <> 2 + (to_regclass('public.autotax_tendoo_identity_v1') is not null)::int
     or not exists (select from pg_trigger where tgname = 'autotax_mst_vault_epoch_guard_v1'
                    and tgrelid = 'public.addon_profiles'::regclass and tgenabled = 'O') then
    raise exception 'CC1 postimage: guard triggers missing';
  end if;
end
$cc1_post$;

notify pgrst, 'reload schema';
commit;
