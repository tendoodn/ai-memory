insert into auth.users(id) values ('aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa'),('bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb');
insert into public.addon_profiles(user_id,email) values
 ('aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa','fixture-a@example.invalid'),
 ('bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb','fixture-b@example.invalid');
insert into public.addon_mst_assignments(user_id,mst,mst_allowed) values
 ('aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa','1234567890',true),
 ('aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa','1234567893',true),
 ('bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb','1234567890',true);
insert into public.autotax_share_groups_v1(id,owner_id) values
 ('cccccccc-cccc-4ccc-8ccc-cccccccccccc','bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb');
insert into public.autotax_share_members_v1(group_id,user_id,status,shared_msts) values
 ('cccccccc-cccc-4ccc-8ccc-cccccccccccc','aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa','active',array['1234567890']);
-- CC1 ADAPTED: catalog addon_package_lots requires package_code/remaining/price_snapshot (FK to addon_package_catalog);
-- RI enforcement suspended for this one synthetic row only. Original CW1 row: (B,'mst',1).
set session_replication_role = replica;
insert into public.addon_package_lots(user_id,package_code,family,quantity,remaining,price_snapshot) values
 ('bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb','fixture-mst','mst',1,1,0);
reset session_replication_role;
