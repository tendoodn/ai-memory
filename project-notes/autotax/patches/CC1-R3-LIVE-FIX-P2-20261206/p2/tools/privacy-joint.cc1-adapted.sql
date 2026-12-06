\set ON_ERROR_STOP on
\set A '10000000-0000-4000-8000-000000000001'
\set B '10000000-0000-4000-8000-000000000002'
\set JA '{"sub":"10000000-0000-4000-8000-000000000001","session_id":"20000000-0000-4000-8000-000000000001","role":"authenticated","aal":"aal1"}'
\set JB '{"sub":"10000000-0000-4000-8000-000000000002","session_id":"20000000-0000-4000-8000-000000000002","role":"authenticated","aal":"aal1"}'
\set N1 '30000000-0000-4000-8000-000000000001'
\set N2 '30000000-0000-4000-8000-000000000002'
\set N3 '30000000-0000-4000-8000-000000000003'

SET ROLE authenticated; SET request.jwt.claims=:'JA';
SELECT public.autotax_privacy_submit_v1(:'A',:'N1','access','account')->>'request_id' AS legacy \gset
RESET ROLE;
SELECT fixture.ok(NOT EXISTS(SELECT 1 FROM autotax_support_private.ticket WHERE feedback_id=:'legacy'),'A7 off keeps existing A5 path');
UPDATE autotax_support_private.config SET intake_enabled=true, privacy_enabled=true WHERE singleton;
SET ROLE authenticated; SET request.jwt.claims=:'JA';
SELECT public.autotax_privacy_submit_v1(:'A',:'N2','access','account')->>'request_id' AS linked \gset
SELECT fixture.ok(public.autotax_privacy_submit_v1(:'A',:'N2','access','account')->>'request_id'=:'linked','A5 replay returns original ticket ID');
SELECT fixture.ok(EXISTS(SELECT 1 FROM jsonb_array_elements(public.autotax_support_inbox_v2(:'A','20000000-0000-4000-8000-000000000001')->'rows') AS x WHERE x->>'id'=:'linked' AND x#>>'{workflow,category}'='privacy'),'same feedback ID visible as privacy in the unified inbox');
SELECT fixture.error(format('SELECT public.autotax_support_link_v2(%L,%L,%L,%L)',:'linked','privacy','bad',:'A'),'permission denied','client cannot invoke internal adopt');
SET request.jwt.claims=:'JB';
SELECT fixture.ok(NOT EXISTS(SELECT 1 FROM jsonb_array_elements(public.autotax_support_inbox_v2(:'B','20000000-0000-4000-8000-000000000002')->'rows') AS x WHERE x->>'id'=:'linked'),'B cannot see A ticket');
RESET ROLE;
SELECT fixture.ok((SELECT count(*) FROM public.addon_customer_feedback WHERE user_id=:'A')=2,'one canonical row per A5 request');
SELECT fixture.ok((SELECT count(*) FROM autotax_support_private.link WHERE feedback_id=:'linked' AND external_ref=:'linked')=1,'no duplicate authority link');
SELECT fixture.ok((SELECT count(*) FROM autotax_support_private.event WHERE feedback_id=:'linked' AND action='link')=1,'no duplicate adoption event');
\i G:/AutoTax/work/cc1-r3/r3-web/supabase/support-proposals/a7-v2/privacy-link.rollback.sql
SET ROLE authenticated; SET request.jwt.claims=:'JA';
SELECT public.autotax_privacy_submit_v1(:'A',:'N3','access','account')->>'request_id' AS afterrollback \gset
RESET ROLE;
SELECT fixture.ok(NOT EXISTS(SELECT 1 FROM autotax_support_private.ticket WHERE feedback_id=:'afterrollback'),'warm rollback stops new links');
SELECT fixture.ok(EXISTS(SELECT 1 FROM autotax_support_private.ticket WHERE feedback_id=:'linked'),'warm rollback preserves linked ticket');
