-- Aom-T website: tell the developer's phone when someone new signs up (even with the app closed)
-- Run once in Supabase > SQL Editor > New query > Run, after supabase-aomt.sql and supabase-push.sql
-- (it uses the same developer code). Safe to run again.
--
-- The developer turns it on in the website's developer dashboard: that phone saves its push address here
-- (only with the developer code). The stock data job on GitHub (every ~10 minutes on weekdays) counts the
-- online accounts, and when there are more than last time it sends one push. Only counts are used: no names,
-- no e-mail, nothing about the new person.

create table if not exists public.aomt_devnews (
  id int primary key default 1 check (id = 1),
  sub jsonb,                                   -- the developer phone's push address (null = off)
  n bigint,                                    -- how many accounts there were at the last news
  at timestamptz not null default now()
);
alter table public.aomt_devnews enable row level security;   -- no policies: only the functions below can touch it

create or replace function public.aomt_dev_ok(p_key text) returns boolean
language sql stable security definer set search_path = public as $$
  select p_key is not null and length(p_key) >= 8 and exists (select 1 from aomt_dev where k = p_key)
$$;

-- the developer's phone: save (or with null, remove) its push address; returns how many accounts there are now
create or replace function public.aomt_dev_sub(p_key text, p_sub jsonb)
returns bigint language plpgsql security definer set search_path = public as $$
declare c bigint;
begin
  if not aomt_dev_ok(p_key) then raise exception 'wrong code' using errcode = '42501'; end if;
  if p_sub is not null and (jsonb_typeof(p_sub) <> 'object' or coalesce(p_sub->>'endpoint', '') !~ '^https://'
     or length(p_sub->>'endpoint') > 1000 or coalesce(p_sub->'keys'->>'p256dh', '') = '' or coalesce(p_sub->'keys'->>'auth', '') = ''
     or length(p_sub::text) > 2000) then
    raise exception 'bad subscription';
  end if;
  select count(*) into c from aomt_owner;
  insert into aomt_devnews(id, sub, n, at) values (1, p_sub, c, now())
    on conflict (id) do update set sub = excluded.sub, n = coalesce(aomt_devnews.n, excluded.n), at = now();
  return c;
end $$;

-- the job (and the open app): accounts now, accounts at the last news, new in the last day, and the push address
create or replace function public.aomt_dev_news(p_key text)
returns jsonb language plpgsql stable security definer set search_path = public as $$
begin
  if not aomt_dev_ok(p_key) then raise exception 'wrong code' using errcode = '42501'; end if;
  return jsonb_build_object(
    'now', (select count(*) from aomt_owner),
    'day', (select count(*) from aomt_owner where created_at > now() - interval '1 day'),
    'seen', (select n from aomt_devnews where id = 1),
    'sub', (select sub from aomt_devnews where id = 1));
end $$;

-- the news was given (by push, or seen in the open app); p_drop: the phone's push address is gone
create or replace function public.aomt_dev_seen(p_key text, p_n bigint, p_drop boolean)
returns void language plpgsql security definer set search_path = public as $$
begin
  if not aomt_dev_ok(p_key) then raise exception 'wrong code' using errcode = '42501'; end if;
  insert into aomt_devnews(id, n) values (1, p_n) on conflict (id) do update set n = greatest(coalesce(aomt_devnews.n, 0), p_n);
  if coalesce(p_drop, false) then update aomt_devnews set sub = null where id = 1; end if;
end $$;

revoke all on function public.aomt_dev_ok(text) from public;
revoke all on function public.aomt_dev_sub(text, jsonb) from public;
revoke all on function public.aomt_dev_news(text) from public;
revoke all on function public.aomt_dev_seen(text, bigint, boolean) from public;
grant execute on function public.aomt_dev_sub(text, jsonb) to anon, authenticated;
grant execute on function public.aomt_dev_news(text) to anon, authenticated;
grant execute on function public.aomt_dev_seen(text, bigint, boolean) to anon, authenticated;
