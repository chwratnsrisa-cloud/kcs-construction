-- Tests for supabase-member.sql. Run ONLY on a local or test copy (it creates fake accounts): psql -d <testdb> -f supabase-member-test.sql
\set ON_ERROR_STOP 1
\set QUIET 1
\o /dev/null
-- helper: record a pass/fail line
create temp table r(n serial, name text, ok boolean, info text);
grant all on r to public; grant all on sequence r_n_seq to public;
create or replace function pg_temp.t(name text, ok boolean, info text default '') returns void language sql as
$$ insert into r(name, ok, info) values (name, coalesce(ok, false), info) $$;

-- two accounts with write secrets (the way the app creates them)
select aomt_doc_set('accounts/a' || repeat('1', 30), '{"x":1}', repeat('s', 40));
select aomt_doc_set('accounts/a' || repeat('2', 30), '{"x":1}', repeat('t', 40));
\set A '''a111111111111111111111111111111'''
\set SA '''ssssssssssssssssssssssssssssssssssssssss'''
\set B '''a222222222222222222222222222222'''
\set SB '''tttttttttttttttttttttttttttttttttttttttt'''

-- ===== membership =====
select pg_temp.t('new account gets TRIAL', (aomt_member_get(:A, :SA))->>'status' = 'TRIAL');
select pg_temp.t('trial is 5 months, dated by the server',
  (select trial_end = trial_start + interval '5 months' and trial_start > now() - interval '1 minute' from aomt_member where acc = :A));
select pg_temp.t('trial unlocks premium limits', ((aomt_member_get(:A, :SA))->'limits'->>'goals')::int = 50);
select pg_temp.t('days_left about 150', ((aomt_member_get(:A, :SA))->>'days_left')::int between 150 and 153);
-- trial ends
update aomt_member set trial_end = now() - interval '1 second' where acc = :A;
update aomt_trial_history set ends_at = now() - interval '1 second' where acc = :A;
select pg_temp.t('ended trial becomes FREE', (aomt_member_get(:A, :SA))->>'status' = 'FREE');
select pg_temp.t('FREE keeps 1 goal and 3 months of charts',
  ((aomt_member_get(:A, :SA))->'limits'->>'goals')::int = 1 and ((aomt_member_get(:A, :SA))->'limits'->>'chart_months')::int = 3);
select pg_temp.t('FREE AI 5 per month', ((aomt_member_get(:A, :SA))->'limits'->>'ai_per_month')::int = 5);
-- account deleted and made again with the same name: no second trial
select aomt_doc_del('accounts/' || :A, :SA);
delete from aomt_member where acc = :A;   -- simulate losing the member row too
select aomt_doc_set('accounts/' || :A, '{"x":1}', :SA);
select pg_temp.t('same name again: no new trial', (aomt_member_get(:A, :SA))->>'status' = 'FREE');

-- wrong secret / other account
do $$ begin perform aomt_member_get('a111111111111111111111111111111', repeat('x', 40));
  perform pg_temp.t('wrong secret refused', false);
exception when insufficient_privilege then perform pg_temp.t('wrong secret refused', true); end $$;
do $$ begin perform aomt_orders_list('a111111111111111111111111111111', repeat('t', 40));
  perform pg_temp.t('B cannot read A orders', false);
exception when insufficient_privilege then perform pg_temp.t('B cannot read A orders', true); end $$;

-- ===== payments =====
select (aomt_order_create(:A, :SA, 'm1'))->>'order_id' as o1 \gset
select pg_temp.t('monthly order is 19.00 baht', (select amount_satang = 1900 and status = 'pending' from aomt_orders where id = :'o1'));
select pg_temp.t('pending shows PAYMENT_PENDING flag, still FREE',
  (aomt_member_get(:A, :SA))->>'payment_pending' = 'true' and (aomt_member_get(:A, :SA))->>'status' = 'FREE');
select pg_temp.t('wrong amount does not unlock', aomt_pay_confirm('opn', 'ev1', :'o1', 'chrg_1', 100, true) = 'amount_mismatch'
  and (aomt_member_get(:A, :SA))->>'status' = 'FREE');
select pg_temp.t('failed payment does not unlock', aomt_pay_confirm('opn', 'ev2', :'o1', 'chrg_1', 1900, false) = 'failed'
  and (aomt_member_get(:A, :SA))->>'status' = 'FREE');
select (aomt_order_create(:A, :SA, 'm1'))->>'order_id' as o2 \gset
select aomt_pay_confirm('opn', 'ev3', :'o2', 'chrg_2', 1900, true) as res \gset
select pg_temp.t('paid monthly gives PREMIUM for 1 month', :'res' = 'paid'
  and (aomt_member_get(:A, :SA))->>'status' = 'PREMIUM'
  and (select premium_until between now() + interval '1 month' - interval '1 minute' and now() + interval '1 month' from aomt_member where acc = :A));
select pg_temp.t('same webhook twice is ignored', aomt_pay_confirm('opn', 'ev3', :'o2', 'chrg_2', 1900, true) = 'duplicate_event');
select aomt_pay_confirm('opn', 'ev4', :'o2', 'chrg_3', 1900, true) as res \gset
select pg_temp.t('second charge for paid order: flagged, no extra time', :'res' = 'already_paid'
  and (select status = 'paid_twice' from aomt_orders where id = :'o2')
  and (select premium_until < now() + interval '1 month' + interval '1 minute' from aomt_member where acc = :A));
select (aomt_order_create(:A, :SA, 'y1'))->>'order_id' as o3 \gset
select pg_temp.t('same charge id cannot pay another order', aomt_pay_confirm('opn', 'ev5', :'o3', 'chrg_2', 10800, true) = 'ref_used');
select aomt_pay_confirm('opn', 'ev6', :'o3', 'chrg_4', 10800, true) as res \gset
select pg_temp.t('yearly 108 baht adds 12 months to the end', :'res' = 'paid'
  and (select premium_until between now() + interval '13 months' - interval '1 minute' and now() + interval '13 months' from aomt_member where acc = :A));
select pg_temp.t('history lists 3 orders', jsonb_array_length(aomt_orders_list(:A, :SA)) = 3);
select aomt_refund(:'o3', 'test') as res \gset
select pg_temp.t('refund removes 12 months', :'res' = 'refunded'
  and (select premium_until < now() + interval '1 month' + interval '1 minute' from aomt_member where acc = :A));
do $$ begin perform aomt_order_create('a111111111111111111111111111111', repeat('s', 40), 'free_forever');
  perform pg_temp.t('unknown plan refused', false);
exception when invalid_parameter_value then perform pg_temp.t('unknown plan refused', true); end $$;
update aomt_member set premium_until = now() - interval '1 second' where acc = :A;
select pg_temp.t('paid period ends: EXPIRED, works as FREE', (aomt_member_get(:A, :SA))->>'status' = 'EXPIRED'
  and ((aomt_member_get(:A, :SA))->'limits'->>'goals')::int = 1);
do $$ declare i int; begin
  for i in 1..3 loop perform aomt_order_create('a111111111111111111111111111111', repeat('s', 40), 'm1'); end loop;
  perform pg_temp.t('more than 5 orders an hour refused', false);
exception when program_limit_exceeded then perform pg_temp.t('more than 5 orders an hour refused', true); end $$;

-- ===== Wawa nudges (account B: TRIAL, never paid) =====
select pg_temp.t('typing an entry: no nudge', (aomt_nudge_check(:B, :SB, 'entry'))->>'reason' = 'bad_context');
select pg_temp.t('debt screen: no nudge', (aomt_nudge_check(:B, :SB, 'debt'))->>'reason' = 'bad_context');
select pg_temp.t('goal reached: nudge allowed', (aomt_nudge_check(:B, :SB, 'goal_done'))->>'allowed' = 'true');
select (aomt_nudge_record(:B, :SB, 'goal_done', 'cute', 'happy', 'เก่งมากเลย ถึงเป้าแล้ว! ถ้าอยากให้วาวาช่วยวางเป้าต่อไป ลองดูแพ็กสมาชิกได้น้า'))->>'id' as n1 \gset
select pg_temp.t('first line saved', :'n1' is not null);
select pg_temp.t('second today: day limit', (aomt_nudge_check(:B, :SB, 'chart'))->>'reason' = 'day_limit');
update aomt_nudges set shown_at = now() - interval '2 days' where id = :'n1';
select pg_temp.t('exact repeat refused', (aomt_nudge_record(:B, :SB, 'chart', 'playful', 'playful', 'เก่งมากเลย ถึงเป้าแล้ว! ถ้าอยากให้วาวาช่วยวางเป้าต่อไป ลองดูแพ็กสมาชิกได้น้า'))->>'reason' = 'too_similar');
select pg_temp.t('small word change still refused', (aomt_nudge_record(:B, :SB, 'chart', 'playful', 'playful', 'เก่งมากๆ เลย ถึงเป้าแล้วน้า ถ้าอยากให้วาวาช่วยวางเป้าต่อไป ลองดูแพ็กสมาชิกได้นะ'))->>'reason' = 'too_similar');
select pg_temp.t('same persona twice refused', (aomt_nudge_record(:B, :SB, 'chart', 'cute', 'shy', 'กราฟเดือนนี้สวยจัง อยากเห็นย้อนหลังทั้งปีไหม สมาชิกดูได้ยาวสุด ๆ'))->>'reason' = 'same_persona');
select (aomt_nudge_record(:B, :SB, 'chart', 'informative', 'guide', 'กราฟเดือนนี้สวยจัง อยากเห็นย้อนหลังทั้งปีไหม สมาชิกดูได้ยาวสุด ๆ'))->>'id' as n2 \gset
select pg_temp.t('new different line accepted', :'n2' is not null);
select aomt_nudge_action(:B, :SB, :'n1', 'close');
select aomt_nudge_action(:B, :SB, :'n2', 'close');
update aomt_nudges set shown_at = now() - interval '1 day' where id = :'n2';
select (aomt_nudge_record(:B, :SB, 'streak', 'warm', 'supportive', 'จดครบเจ็ดวันติดแล้ว วาวาภูมิใจมาก ถ้าสะดวกเมื่อไรค่อยแวะดูสิทธิพิเศษก็ได้'))->>'id' as n3 \gset
select pg_temp.t('3rd this week is ok', :'n3' is not null);
select aomt_nudge_action(:B, :SB, :'n3', 'close');
update aomt_nudges set shown_at = shown_at - interval '1 day' where acc = :B;
select pg_temp.t('3 closes in a row: rest 14 days', (aomt_nudge_check(:B, :SB, 'explore'))->>'reason' in ('rest_14_days','week_limit'));
update aomt_nudges set shown_at = shown_at - interval '8 days' where acc = :B;
select pg_temp.t('after a week, still resting (closes < 14 days ago)', (aomt_nudge_check(:B, :SB, 'explore'))->>'reason' = 'rest_14_days');
update aomt_nudges set action_at = now() - interval '15 days' where acc = :B;
select pg_temp.t('after 14 days nudges come back', (aomt_nudge_check(:B, :SB, 'explore'))->>'allowed' = 'true');
-- week limit
delete from aomt_nudges where acc = :B;
insert into aomt_nudges(acc, context, persona, emotion, body, body_norm, shown_at) values
 (:B, 'chart', 'cute', 'happy', 'หนึ่ง', 'หนึ่ง', now() - interval '2 days'),
 (:B, 'chart', 'warm', 'happy', 'สอง', 'สอง', now() - interval '3 days'),
 (:B, 'chart', 'playful', 'happy', 'สาม', 'สาม', now() - interval '4 days');
select pg_temp.t('4th in 7 days: week limit', (aomt_nudge_check(:B, :SB, 'explore'))->>'reason' = 'week_limit');
delete from aomt_nudges where acc = :B;
select aomt_nudge_pref(:B, :SB, false);
select pg_temp.t('"don''t show again" is respected', (aomt_nudge_check(:B, :SB, 'explore'))->>'reason' = 'user_off');
select aomt_nudge_pref(:B, :SB, true);
-- premium is never nudged; past member is not chased
update aomt_member set premium_until = now() + interval '10 days', paid_before = true where acc = :B;
select pg_temp.t('PREMIUM: no nudge', (aomt_nudge_check(:B, :SB, 'explore'))->>'reason' = 'premium');
update aomt_member set premium_until = now() - interval '1 day' where acc = :B;
select pg_temp.t('past member: no nudge until they opt in', (aomt_nudge_check(:B, :SB, 'explore'))->>'reason' = 'paid_before');
select aomt_nudge_pref(:B, :SB, true);
select pg_temp.t('past member opted in again: allowed', (aomt_nudge_check(:B, :SB, 'explore'))->>'allowed' = 'true');

-- ===== AI budget =====
update aomt_member set premium_until = null, paid_before = false, trial_end = now() - interval '1 s' where acc = :B;
select pg_temp.t('FREE: 5 AI calls then stop',
  (select array_agg(aomt_ai_take(:B, 'chat')) from generate_series(1, 6)) = array[true,true,true,true,true,false]);
select pg_temp.t('app-wide daily cap stops everyone', aomt_ai_take(:A, 'nudge', 3) = false);
select pg_temp.t('usage is logged', (select calls from aomt_ai_usage where acc = :B and kind = 'chat') = 5);

-- ===== the browser (anon) cannot reach server-only parts =====
set role anon;
do $$ begin perform aomt_pay_confirm('opn', 'fake', gen_random_uuid(), 'x', 1900, true);
  perform pg_temp.t('browser cannot confirm a payment', false);
exception when insufficient_privilege then perform pg_temp.t('browser cannot confirm a payment', true); end $$;
do $$ begin update aomt_member set premium_until = now() + interval '9 years';
  perform pg_temp.t('browser cannot edit membership table', false);
exception when insufficient_privilege then perform pg_temp.t('browser cannot edit membership table', true); end $$;
do $$ begin perform * from aomt_orders;
  perform pg_temp.t('browser cannot read orders table', false);
exception when insufficient_privilege then perform pg_temp.t('browser cannot read orders table', true); end $$;
do $$ begin perform aomt_ai_take('a111111111111111111111111111111', 'chat', 9);
  perform pg_temp.t('browser cannot spend AI budget directly', false);
exception when insufficient_privilege then perform pg_temp.t('browser cannot spend AI budget directly', true); end $$;
select pg_temp.t('browser can read its own status', (aomt_member_get(:B, :SB))->>'status' = 'FREE');
reset role;
select (aomt_order_create(:B, :SB, 'm1'))->>'order_id' as o9 \gset
set role service_role;
select pg_temp.t('server can confirm a payment', aomt_pay_confirm('opn', 'ev9', :'o9', 'chrg_9', 1900, true) = 'paid');
reset role;
select pg_temp.t('audit log has payment events', (select count(*) from aomt_audit where action like 'pay_%') >= 7);

\set QUIET 0
\o
select n, case when ok then 'PASS' else 'FAIL' end res, name from r order by n;
select count(*) filter (where ok) pass, count(*) filter (where not ok) fail from r;
