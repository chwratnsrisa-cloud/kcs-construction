-- Aom-T membership (FREE / TRIAL / PREMIUM), payments and Wawa nudge rules.
-- Run AFTER supabase-aomt.sql. Safe to run again: it only adds what is missing and updates the functions.
-- NOT YET RUN on the live project: it is tested on a local copy only.
--
-- Who is who: the web app has no e-mail login. An account is "acc" (a hash of the user name) and proves it
-- owns the account with its write secret, the same way aomt_doc_set already does. Every function a user
-- can call checks that secret. The user's own device clock is never used: all dates come from now() here.
--
-- Money rules: no automatic charging, ever. Each payment buys a fixed period (1 or 12 months).
-- PREMIUM is switched on only by aomt_pay_confirm, which only the server (service_role) can run,
-- after the payment provider's webhook has been checked. The browser can never switch it on.

-- ================== TABLES ==================
create table if not exists public.aomt_plans (
  code text primary key,                 -- 'm1' monthly, 'y1' yearly
  name text not null,
  amount_satang int not null check (amount_satang > 0),
  months int not null check (months between 1 and 24),
  active boolean not null default true
);
insert into public.aomt_plans(code, name, amount_satang, months) values
  ('m1', 'รายเดือน', 1900, 1), ('y1', 'รายปี', 10800, 12)
on conflict (code) do nothing;

create table if not exists public.aomt_member (
  acc text primary key,
  trial_start timestamptz,
  trial_end timestamptz,
  premium_until timestamptz,
  paid_before boolean not null default false,
  nudge_off boolean not null default false,     -- the user pressed "don't show again"
  created_at timestamptz not null default now()
);
-- kept even when an account is deleted, so deleting and re-creating the same name does not give a new trial
create table if not exists public.aomt_trial_history (
  acc text primary key,
  started_at timestamptz not null,
  ends_at timestamptz not null
);
create table if not exists public.aomt_orders (
  id uuid primary key default gen_random_uuid(),
  acc text not null,
  plan text not null references public.aomt_plans(code),
  amount_satang int not null,
  months int not null,
  status text not null default 'pending' check (status in ('pending','paid','failed','expired','refunded','paid_twice')),
  provider text,
  provider_ref text unique,              -- the provider's charge id: one charge can never be counted twice
  period_from timestamptz,
  period_to timestamptz,
  created_at timestamptz not null default now(),
  paid_at timestamptz
);
create index if not exists aomt_orders_acc on public.aomt_orders (acc, created_at desc);
create table if not exists public.aomt_webhook_events (
  provider text not null,
  event_id text not null,
  order_id uuid,
  result text not null,
  payload jsonb,
  received_at timestamptz not null default now(),
  primary key (provider, event_id)       -- the same webhook sent twice is only handled once
);
create table if not exists public.aomt_nudges (
  id bigserial primary key,
  acc text not null,
  context text not null,
  persona text not null,
  emotion text not null,
  body text not null,
  body_norm text not null,
  shown_at timestamptz not null default now(),
  action text check (action in ('later','close','never','open')),
  action_at timestamptz
);
create index if not exists aomt_nudges_acc on public.aomt_nudges (acc, shown_at desc);
create table if not exists public.aomt_ai_usage (
  day date not null,
  acc text not null,                     -- '*' is the whole app's total for the day
  kind text not null,
  calls int not null default 0,
  primary key (day, acc, kind)
);
create table if not exists public.aomt_audit (
  id bigserial primary key,
  at timestamptz not null default now(),
  acc text,
  action text not null,
  detail jsonb
);
alter table public.aomt_plans enable row level security;
alter table public.aomt_member enable row level security;
alter table public.aomt_trial_history enable row level security;
alter table public.aomt_orders enable row level security;
alter table public.aomt_webhook_events enable row level security;
alter table public.aomt_nudges enable row level security;
alter table public.aomt_ai_usage enable row level security;
alter table public.aomt_audit enable row level security;
-- no policies: nobody reads or writes these tables directly; only the functions below can

-- ================== HELPERS ==================
create or replace function public.aomt_auth(p_acc text, p_secret text)
returns void language plpgsql stable security definer set search_path = public as $$
declare o text;
begin
  if p_acc is null or p_acc !~ '^a[0-9a-f]{30}$' then raise exception 'bad account' using errcode = '22023'; end if;
  select wh into o from aomt_owner where acc = p_acc;
  if o is null or p_secret is null or o <> encode(sha256(convert_to(p_secret, 'UTF8')), 'hex') then
    raise exception 'not yours' using errcode = '42501';
  end if;
end $$;

-- Thai-safe text tools for the "don't repeat yourself" check (pg_trgm drops Thai letters in some setups)
create or replace function public.aomt_norm(t text)
returns text language sql immutable as $$
  select lower(regexp_replace(coalesce(t, ''), '[^[:alnum:]ก-๙]', '', 'g'))
$$;
create or replace function public.aomt_sim(a text, b text)
returns numeric language sql immutable as $$
  with x as (select distinct substr(a, i, 2) g from generate_series(1, greatest(length(a) - 1, 0)) i),
       y as (select distinct substr(b, i, 2) g from generate_series(1, greatest(length(b) - 1, 0)) i)
  select case when (select count(*) from (select g from x union select g from y) u) = 0 then 0
    else round((select count(*) from (select g from x intersect select g from y) i)::numeric
             / (select count(*) from (select g from x union select g from y) u), 3) end
$$;

-- the member row; a new account gets its 5-month trial here, dated by the server
create or replace function public.aomt_member_row(p_acc text)
returns public.aomt_member language plpgsql security definer set search_path = public as $$
declare m aomt_member; h aomt_trial_history;
begin
  select * into m from aomt_member where acc = p_acc;
  if found then return m; end if;
  select * into h from aomt_trial_history where acc = p_acc;
  if not found then
    insert into aomt_trial_history(acc, started_at, ends_at) values (p_acc, now(), now() + interval '5 months')
    returning * into h;
    insert into aomt_audit(acc, action, detail) values (p_acc, 'trial_start', jsonb_build_object('ends', h.ends_at));
  end if;
  insert into aomt_member(acc, trial_start, trial_end) values (p_acc, h.started_at, h.ends_at)
  on conflict (acc) do nothing;
  select * into m from aomt_member where acc = p_acc;
  return m;
end $$;

-- status and what it unlocks; computed from the server clock every time, so a trial or a paid period
-- ends by itself (no job needed) and nothing is ever deleted
create or replace function public.aomt_member_view(m public.aomt_member)
returns jsonb language plpgsql stable security definer set search_path = public as $$
declare st text; prem boolean; ends timestamptz; pend boolean;
begin
  if m.premium_until is not null and m.premium_until > now() then st := 'PREMIUM'; ends := m.premium_until;
  elsif m.trial_end is not null and m.trial_end > now() then st := 'TRIAL'; ends := m.trial_end;
  elsif m.paid_before then st := 'EXPIRED'; ends := m.premium_until;   -- was a member; works exactly like FREE
  else st := 'FREE'; ends := m.trial_end;
  end if;
  prem := st in ('PREMIUM','TRIAL');
  select exists(select 1 from aomt_orders where acc = m.acc and status = 'pending'
                and created_at > now() - interval '30 minutes') into pend;
  return jsonb_build_object(
    'status', st,
    'premium', prem,
    'payment_pending', pend,
    'trial_start', m.trial_start, 'trial_end', m.trial_end,
    'premium_until', m.premium_until,
    'ends', ends,
    'days_left', case when ends > now() then ceil(extract(epoch from ends - now()) / 86400)::int else 0 end,
    'server_now', now(),
    -- limits: FREE keeps every core feature; extra goals stay readable, they are never deleted
    'limits', jsonb_build_object(
      'goals', case when prem then 50 else 1 end,
      'chart_months', case when prem then 120 else 3 end,
      'ai_per_month', case when prem then null else 5 end,       -- null = no monthly cap (fair-use daily cap below)
      'ai_per_day', case when prem then 30 else 5 end,
      'stock_alerts', case when prem then 30 else 3 end,
      'calendar', prem, 'deep_report', prem, 'themes', prem, 'badge', st = 'PREMIUM'),
    'nudge_off', m.nudge_off);
end $$;

-- ================== CALLED BY THE APP (needs the account's write secret) ==================
create or replace function public.aomt_member_get(p_acc text, p_secret text)
returns jsonb language plpgsql security definer set search_path = public as $$
begin
  perform aomt_auth(p_acc, p_secret);
  return aomt_member_view(aomt_member_row(p_acc));
end $$;

-- start a purchase: the server fixes the price, the browser only picks the plan
create or replace function public.aomt_order_create(p_acc text, p_secret text, p_plan text)
returns jsonb language plpgsql security definer set search_path = public as $$
declare p aomt_plans; o aomt_orders; n int;
begin
  perform aomt_auth(p_acc, p_secret);
  perform aomt_member_row(p_acc);
  select * into p from aomt_plans where code = p_plan and active;
  if not found then raise exception 'bad plan' using errcode = '22023'; end if;
  select count(*) into n from aomt_orders where acc = p_acc and created_at > now() - interval '1 hour';
  if n >= 5 then raise exception 'too many orders, try again later' using errcode = '54000'; end if;
  update aomt_orders set status = 'expired' where acc = p_acc and status = 'pending'
    and created_at <= now() - interval '30 minutes';
  insert into aomt_orders(acc, plan, amount_satang, months) values (p_acc, p.code, p.amount_satang, p.months)
  returning * into o;
  insert into aomt_audit(acc, action, detail) values (p_acc, 'order_create', jsonb_build_object('order', o.id, 'plan', p.code));
  return jsonb_build_object('order_id', o.id, 'plan', p.code, 'amount_satang', o.amount_satang, 'months', o.months);
end $$;

create or replace function public.aomt_orders_list(p_acc text, p_secret text)
returns jsonb language plpgsql security definer set search_path = public as $$
begin
  perform aomt_auth(p_acc, p_secret);
  return coalesce((select jsonb_agg(jsonb_build_object('id', id, 'plan', plan, 'amount_satang', amount_satang,
      'status', status, 'created_at', created_at, 'paid_at', paid_at, 'period_from', period_from,
      'period_to', period_to, 'ref', provider_ref) order by created_at desc)
    from (select * from aomt_orders where acc = p_acc order by created_at desc limit 100) q), '[]'::jsonb);
end $$;

-- ================== CALLED ONLY BY THE SERVER (webhook handler, service_role) ==================
-- p_paid: the provider says the charge succeeded. Amount must match the order exactly.
create or replace function public.aomt_pay_confirm(p_provider text, p_event_id text, p_order_id uuid,
  p_provider_ref text, p_amount_satang int, p_paid boolean, p_payload jsonb default null)
returns text language plpgsql security definer set search_path = public as $$
declare o aomt_orders; m aomt_member; r text; base timestamptz;
begin
  insert into aomt_webhook_events(provider, event_id, order_id, result, payload)
  values (p_provider, p_event_id, p_order_id, 'received', p_payload) on conflict do nothing;
  if not found then return 'duplicate_event'; end if;

  select * into o from aomt_orders where id = p_order_id for update;
  if not found then r := 'no_order';
  elsif o.amount_satang <> p_amount_satang then r := 'amount_mismatch';
  elsif not p_paid then
    if o.status = 'pending' then update aomt_orders set status = 'failed', provider = p_provider where id = o.id; end if;
    r := 'failed';
  elsif o.status in ('paid','paid_twice') then
    -- a second successful charge for an order that is already paid: keep it for a refund, give nothing twice
    update aomt_orders set status = 'paid_twice' where id = o.id;
    r := 'already_paid';
  elsif exists(select 1 from aomt_orders where provider_ref = p_provider_ref) then r := 'ref_used';
  else
    m := aomt_member_row(o.acc);
    base := greatest(now(), coalesce(m.premium_until, now()));   -- paying early adds to the end, never loses days
    update aomt_orders set status = 'paid', provider = p_provider, provider_ref = p_provider_ref, paid_at = now(),
      period_from = base, period_to = base + make_interval(months => o.months) where id = o.id;
    update aomt_member set premium_until = base + make_interval(months => o.months), paid_before = true
      where acc = o.acc;
    r := 'paid';
  end if;
  update aomt_webhook_events set result = r where provider = p_provider and event_id = p_event_id;
  insert into aomt_audit(acc, action, detail) values (o.acc, 'pay_' || r,
    jsonb_build_object('order', p_order_id, 'event', p_event_id, 'ref', p_provider_ref, 'amount', p_amount_satang));
  return r;
end $$;

-- a refund removes that order's months from the end of the paid period
create or replace function public.aomt_refund(p_order_id uuid, p_note text)
returns text language plpgsql security definer set search_path = public as $$
declare o aomt_orders;
begin
  select * into o from aomt_orders where id = p_order_id for update;
  if not found or o.status <> 'paid' then return 'not_refundable'; end if;
  update aomt_orders set status = 'refunded' where id = o.id;
  update aomt_member set premium_until = premium_until - make_interval(months => o.months) where acc = o.acc;
  insert into aomt_audit(acc, action, detail) values (o.acc, 'refund', jsonb_build_object('order', o.id, 'note', p_note));
  return 'refunded';
end $$;

-- AI budget: one call allowed? Counts per user per day and for the whole app per day.
create or replace function public.aomt_ai_take(p_acc text, p_kind text, p_app_daily_cap int default 2000)
returns boolean language plpgsql security definer set search_path = public as $$
declare v jsonb; per_day int; per_month int; used_day int; used_month int; app_used int; d date;
begin
  d := (now() at time zone 'Asia/Bangkok')::date;
  v := aomt_member_view(aomt_member_row(p_acc));
  per_day := (v->'limits'->>'ai_per_day')::int;
  per_month := (v->'limits'->>'ai_per_month')::int;
  select coalesce(sum(calls), 0) into used_day from aomt_ai_usage where acc = p_acc and day = d and kind = p_kind;
  select coalesce(sum(calls), 0) into used_month from aomt_ai_usage where acc = p_acc and kind = p_kind
    and day >= date_trunc('month', d)::date;
  select coalesce(sum(calls), 0) into app_used from aomt_ai_usage where acc = '*' and day = d;
  if used_day >= per_day or (per_month is not null and used_month >= per_month) or app_used >= p_app_daily_cap then
    return false;
  end if;
  insert into aomt_ai_usage(day, acc, kind, calls) values (d, p_acc, p_kind, 1)
    on conflict (day, acc, kind) do update set calls = aomt_ai_usage.calls + 1;
  insert into aomt_ai_usage(day, acc, kind, calls) values (d, '*', p_kind, 1)
    on conflict (day, acc, kind) do update set calls = aomt_ai_usage.calls + 1;
  return true;
end $$;

-- ================== WAWA NUDGES: the rules always win over the AI ==================
-- contexts where a nudge may appear; anything else (entry, payment, debt, unknown) means no nudge
create or replace function public.aomt_nudge_why_not(p_acc text, p_context text)
returns text language plpgsql security definer set search_path = public as $$
declare m aomt_member; v jsonb; today date; n_day int; n_week int; last3 text[]; last_close timestamptz;
begin
  if p_context is null or p_context not in ('goal_done','streak','return','chart','explore','trial_info','income_saved') then
    return 'bad_context';
  end if;
  m := aomt_member_row(p_acc);
  v := aomt_member_view(m);
  if v->>'status' = 'PREMIUM' then return 'premium'; end if;
  if m.nudge_off then return 'user_off'; end if;
  if m.paid_before then return 'paid_before'; end if;          -- past members are not chased; they can turn it back on
  today := (now() at time zone 'Asia/Bangkok')::date;
  select count(*) into n_day from aomt_nudges where acc = p_acc and (shown_at at time zone 'Asia/Bangkok')::date = today;
  if n_day >= 1 then return 'day_limit'; end if;
  select count(*) into n_week from aomt_nudges where acc = p_acc and shown_at > now() - interval '7 days';
  if n_week >= 3 then return 'week_limit'; end if;
  select array_agg(coalesce(action, 'none') order by shown_at desc), max(action_at) filter (where action = 'close')
    into last3, last_close from (select * from aomt_nudges where acc = p_acc order by shown_at desc limit 3) q;
  if coalesce(array_length(last3, 1), 0) = 3 and last3 = array['close','close','close']
     and last_close > now() - interval '14 days' then return 'rest_14_days'; end if;
  return null;
end $$;

-- may Wawa say something now? If yes, also returns the last 30 days of lines so the AI can avoid them
create or replace function public.aomt_nudge_check(p_acc text, p_secret text, p_context text)
returns jsonb language plpgsql security definer set search_path = public as $$
declare why text;
begin
  perform aomt_auth(p_acc, p_secret);
  why := aomt_nudge_why_not(p_acc, p_context);
  if why is not null then return jsonb_build_object('allowed', false, 'reason', why); end if;
  return jsonb_build_object('allowed', true,
    'recent', coalesce((select jsonb_agg(jsonb_build_object('body', body, 'persona', persona) order by shown_at desc)
      from (select * from aomt_nudges where acc = p_acc and shown_at > now() - interval '30 days'
            order by shown_at desc limit 30) q), '[]'::jsonb));
end $$;

-- save a line before it is shown; refuses repeats and near-repeats from the last 30 days
create or replace function public.aomt_nudge_record(p_acc text, p_secret text, p_context text,
  p_persona text, p_emotion text, p_body text)
returns jsonb language plpgsql security definer set search_path = public as $$
declare why text; nb text; best numeric; last_persona text; id bigint;
begin
  perform aomt_auth(p_acc, p_secret);
  why := aomt_nudge_why_not(p_acc, p_context);
  if why is not null then return jsonb_build_object('ok', false, 'reason', why); end if;
  if p_persona not in ('cute','playful','supportive','informative','warm')
     or p_emotion not in ('happy','shy','playful','supportive','guide','rest')
     or p_body is null or length(p_body) < 8 or length(p_body) > 220 then
    return jsonb_build_object('ok', false, 'reason', 'bad_input');
  end if;
  nb := aomt_norm(p_body);
  select max(aomt_sim(nb, body_norm)) into best from aomt_nudges
    where acc = p_acc and shown_at > now() - interval '30 days';
  if coalesce(best, 0) >= 0.5 then return jsonb_build_object('ok', false, 'reason', 'too_similar', 'similarity', best); end if;
  select persona into last_persona from aomt_nudges where acc = p_acc order by shown_at desc limit 1;
  if last_persona = p_persona then return jsonb_build_object('ok', false, 'reason', 'same_persona'); end if;
  insert into aomt_nudges(acc, context, persona, emotion, body, body_norm)
    values (p_acc, p_context, p_persona, p_emotion, p_body, nb) returning aomt_nudges.id into id;
  return jsonb_build_object('ok', true, 'id', id);
end $$;

create or replace function public.aomt_nudge_action(p_acc text, p_secret text, p_id bigint, p_action text)
returns void language plpgsql security definer set search_path = public as $$
begin
  perform aomt_auth(p_acc, p_secret);
  if p_action not in ('later','close','never','open') then raise exception 'bad action' using errcode = '22023'; end if;
  update aomt_nudges set action = p_action, action_at = now() where id = p_id and acc = p_acc and action is null;
  if p_action = 'never' then update aomt_member set nudge_off = true where acc = p_acc; end if;
end $$;

-- the user's own switch in settings (also how a past member opts back in)
create or replace function public.aomt_nudge_pref(p_acc text, p_secret text, p_on boolean)
returns void language plpgsql security definer set search_path = public as $$
begin
  perform aomt_auth(p_acc, p_secret);
  perform aomt_member_row(p_acc);
  update aomt_member set nudge_off = not p_on, paid_before = case when p_on then false else paid_before end
    where acc = p_acc;
end $$;

-- ================== PERMISSIONS ==================
revoke all on function public.aomt_auth(text, text) from public;
revoke all on function public.aomt_member_row(text) from public;
revoke all on function public.aomt_member_view(public.aomt_member) from public;
revoke all on function public.aomt_member_get(text, text) from public;
revoke all on function public.aomt_order_create(text, text, text) from public;
revoke all on function public.aomt_orders_list(text, text) from public;
revoke all on function public.aomt_pay_confirm(text, text, uuid, text, int, boolean, jsonb) from public;
revoke all on function public.aomt_refund(uuid, text) from public;
revoke all on function public.aomt_ai_take(text, text, int) from public;
revoke all on function public.aomt_nudge_why_not(text, text) from public;
revoke all on function public.aomt_nudge_check(text, text, text) from public;
revoke all on function public.aomt_nudge_record(text, text, text, text, text, text) from public;
revoke all on function public.aomt_nudge_action(text, text, bigint, text) from public;
revoke all on function public.aomt_nudge_pref(text, text, boolean) from public;
grant execute on function public.aomt_member_get(text, text) to anon, authenticated;
grant execute on function public.aomt_order_create(text, text, text) to anon, authenticated;
grant execute on function public.aomt_orders_list(text, text) to anon, authenticated;
grant execute on function public.aomt_nudge_check(text, text, text) to anon, authenticated;
grant execute on function public.aomt_nudge_record(text, text, text, text, text, text) to anon, authenticated;
grant execute on function public.aomt_nudge_action(text, text, bigint, text) to anon, authenticated;
grant execute on function public.aomt_nudge_pref(text, text, boolean) to anon, authenticated;
-- server only:
grant execute on function public.aomt_pay_confirm(text, text, uuid, text, int, boolean, jsonb) to service_role;
grant execute on function public.aomt_refund(uuid, text) to service_role;
grant execute on function public.aomt_ai_take(text, text, int) to service_role;
