-- CW1 / A3 review candidate. Requires the verified A4 vault V2 preimage.
-- The existing V2 RPC continues to own authorization, encryption metadata and row replacement.
begin;

do $preimage$
declare
  replace_oid regprocedure := to_regprocedure('public.autotax_vault_replace_v2(jsonb,jsonb,boolean)');
  snapshot_oid regprocedure := to_regprocedure('public.autotax_vault_snapshot_v2()');
  guard_oid regprocedure := to_regprocedure('public.autotax_vault_write_guard_v2()');
begin
  if replace_oid is null or snapshot_oid is null or guard_oid is null
    or md5(pg_get_functiondef(replace_oid)) <> '6a8395aa90fb51abec901668806fad65'
    or md5(pg_get_functiondef(snapshot_oid)) <> 'e65e2e82f43b7914996a4b0a5442e838'
    or md5(pg_get_functiondef(guard_oid)) <> 'e64d995037a7dbdc86cf2b76d926e0af'
    or (select prorettype from pg_proc where oid = replace_oid) <> 'jsonb'::regtype
    or (select prorettype from pg_proc where oid = snapshot_oid) <> 'jsonb'::regtype
    or not exists (
      select from pg_trigger
      where tgrelid = to_regclass('public.addon_mst_password_v118')
        and tgname = 'autotax_vault_write_guard_v2'
        and tgfoid = guard_oid and tgenabled in ('O', 'A')
    )
    or not exists (
      select from pg_attribute
      where attrelid = to_regclass('public.addon_profiles')
        and attname = 'mst_vault_epoch' and not attisdropped
    ) then
    raise exception 'Vault V2 preimage does not match A4 staging evidence';
  end if;
end
$preimage$;

create table autotax_private.mst_vault_writer_fence_v1 (
  user_id uuid primary key references auth.users(id) on delete cascade,
  sealed boolean not null default false,
  replace_xid xid8
);
alter table autotax_private.mst_vault_writer_fence_v1 enable row level security;
revoke all on autotax_private.mst_vault_writer_fence_v1 from public, anon, authenticated, service_role;

create function autotax_private.lock_mst_vault_writer_v1(p_user uuid)
returns autotax_private.mst_vault_writer_fence_v1
language plpgsql security definer set search_path = ''
as $function$
declare
  fence autotax_private.mst_vault_writer_fence_v1;
begin
  -- Share the lock already used by the A4 V2 RPC. A legacy UPDATE may have
  -- taken a row lock before its trigger, so contention must fail immediately.
  if not pg_catalog.pg_try_advisory_xact_lock(pg_catalog.hashtextextended('mst-vault:' || p_user::text, 0)) then
    raise sqlstate 'PT409' using message = 'MST_VAULT_WRITE_CONFLICT';
  end if;
  -- Upsert also detects stale REPEATABLE READ snapshots after a competing commit.
  insert into autotax_private.mst_vault_writer_fence_v1 as current_fence (user_id)
  values (p_user)
  on conflict (user_id) do update set sealed = current_fence.sealed
  returning * into strict fence;
  return fence;
end
$function$;

create function autotax_private.guard_mst_vault_legacy_write_v1()
returns trigger
language plpgsql security definer set search_path = ''
as $function$
declare
  owner_id uuid := case when TG_OP = 'DELETE' then old.user_id else new.user_id end;
  fence autotax_private.mst_vault_writer_fence_v1;
begin
  if TG_OP = 'UPDATE' and old.user_id is distinct from new.user_id then
    raise sqlstate 'PT409' using message = 'MST_VAULT_OWNER_IMMUTABLE';
  end if;
  -- Keep the existing auth.users FK cascade working on account deletion.
  if TG_OP = 'DELETE' and not exists (select from auth.users where id = owner_id) then
    return old;
  end if;
  fence := autotax_private.lock_mst_vault_writer_v1(owner_id);
  if fence.replace_xid is distinct from pg_catalog.pg_current_xact_id() and
     (fence.sealed or exists (
       select from public.addon_profiles where user_id = owner_id and mst_vault_epoch > 1
     )) then
    raise sqlstate 'PT409' using message = 'MST_VAULT_CLIENT_UPDATE_REQUIRED';
  end if;
  if TG_OP = 'DELETE' then
    return old;
  end if;
  return new;
end
$function$;

revoke all on function autotax_private.lock_mst_vault_writer_v1(uuid) from public, anon, authenticated, service_role;
revoke all on function autotax_private.guard_mst_vault_legacy_write_v1() from public, anon, authenticated, service_role;

create trigger autotax_mst_vault_writer_fence_v1
before insert or update or delete on public.addon_mst_password_v118
for each row execute function autotax_private.guard_mst_vault_legacy_write_v1();

-- Like the V2 snapshot, support both schemas. Deployments that add the legacy
-- relation later must attach its fence in the same migration that creates it.
do $legacy_identity$
begin
  if to_regclass('public.autotax_tendoo_identity_v1') is not null then
    create trigger autotax_mst_vault_writer_fence_v1
    before insert or update or delete on public.autotax_tendoo_identity_v1
    for each row execute function autotax_private.guard_mst_vault_legacy_write_v1();
  end if;
end
$legacy_identity$;

alter function public.autotax_vault_replace_v2(jsonb,jsonb,boolean) set schema autotax_private;
revoke all on function autotax_private.autotax_vault_replace_v2(jsonb,jsonb,boolean)
from public, anon, authenticated, service_role;

create function public.autotax_vault_replace_v2(p_expected jsonb, p_rows jsonb, p_rotate boolean default false)
returns jsonb
language plpgsql security definer set search_path = ''
as $function$
declare
  owner_id uuid := auth.uid();
  baseline jsonb;
  result jsonb;
begin
  if owner_id is null then
    raise insufficient_privilege using message = 'MST_VAULT_AUTH_REQUIRED';
  end if;
  perform autotax_private.lock_mst_vault_writer_v1(owner_id);
  baseline := public.autotax_vault_snapshot_v2();
  if p_expected is null or baseline is null or baseline is distinct from p_expected then
    raise sqlstate 'PT409' using message = 'MST_VAULT_SNAPSHOT_CHANGED';
  end if;
  update autotax_private.mst_vault_writer_fence_v1
  set replace_xid = pg_catalog.pg_current_xact_id()
  where user_id = owner_id;
  result := autotax_private.autotax_vault_replace_v2(p_expected, p_rows, p_rotate);
  if (result->>'epoch')::integer is distinct from
     ((baseline->>'epoch')::integer + case when (baseline->>'epoch')::integer = 1 or p_rotate then 1 else 0 end) then
    raise exception 'MST_VAULT_EPOCH_MISMATCH';
  end if;
  update autotax_private.mst_vault_writer_fence_v1
  set sealed = true, replace_xid = null
  where user_id = owner_id;
  return result;
end
$function$;

create function public.autotax_vault_write_fence_v1()
returns integer
language plpgsql stable security invoker set search_path = ''
as $function$
begin
  if auth.uid() is null then
    raise insufficient_privilege using message = 'MST_VAULT_AUTH_REQUIRED';
  end if;
  return 1;
end
$function$;

revoke all on function public.autotax_vault_replace_v2(jsonb,jsonb,boolean) from public, anon;
grant execute on function public.autotax_vault_replace_v2(jsonb,jsonb,boolean) to authenticated, service_role;
revoke all on function public.autotax_vault_write_fence_v1() from public, anon;
grant execute on function public.autotax_vault_write_fence_v1() to authenticated, service_role;
notify pgrst, 'reload schema';

commit;
