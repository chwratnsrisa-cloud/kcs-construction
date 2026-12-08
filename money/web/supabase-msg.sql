-- Aom-T website: chat with the developer through Wawa
-- Run once in Supabase > SQL Editor > New query > Run, after supabase-aomt.sql (it uses the same developer code).
-- Safe to run again.
--
-- Each person's thread is keyed by sha256 of a random token that only their own (locked) app data holds,
-- so nobody else can read or write their thread. The developer reads and answers with the developer code.

create table if not exists public.aomt_msg (
  id bigserial primary key,
  th text not null,                    -- sha256(token) of the person's thread
  nm text,                             -- nickname the person chose to show (optional)
  dev boolean not null default false,  -- true = written by the developer
  body text not null,
  at timestamptz not null default now()
);
create index if not exists aomt_msg_th on public.aomt_msg (th, at);
alter table public.aomt_msg enable row level security;   -- no policies: only the functions below can touch it

-- the person sends a message (at most 30 a day, 1000 characters each)
create or replace function public.aomt_msg_send(p_tok text, p_name text, p_body text)
returns void language plpgsql security definer set search_path = public as $$
declare h text;
begin
  if p_tok is null or length(p_tok) < 24 or length(p_tok) > 64 then raise exception 'no token' using errcode = '42501'; end if;
  if p_body is null or length(btrim(p_body)) = 0 then return; end if;
  h := encode(sha256(convert_to(p_tok, 'UTF8')), 'hex');
  if (select count(*) from aomt_msg where th = h and not dev and at > now() - interval '1 day') >= 30 then
    raise exception 'too many' using errcode = '42501';
  end if;
  insert into aomt_msg(th, nm, dev, body) values (h, left(nullif(btrim(coalesce(p_name, '')), ''), 30), false, left(p_body, 1000));
end $$;

-- the person reads their own thread
create or replace function public.aomt_msg_mine(p_tok text)
returns setof jsonb language plpgsql stable security definer set search_path = public as $$
begin
  if p_tok is null or length(p_tok) < 24 then return; end if;
  return query select jsonb_build_object('f', case when dev then 'd' else 'u' end, 't', body, 'at', (extract(epoch from at) * 1000)::bigint)
    from aomt_msg where th = encode(sha256(convert_to(p_tok, 'UTF8')), 'hex') order by at, id limit 300;
end $$;

-- the developer reads every thread
create or replace function public.aomt_msg_all(p_key text)
returns setof jsonb language plpgsql stable security definer set search_path = public as $$
begin
  if p_key is null or length(p_key) < 8 or not exists (select 1 from aomt_dev where k = p_key) then
    raise exception 'wrong code' using errcode = '42501';
  end if;
  return query select jsonb_build_object('th', th, 'nm', nm, 'f', case when dev then 'd' else 'u' end, 't', body, 'at', (extract(epoch from at) * 1000)::bigint)
    from aomt_msg where at > now() - interval '180 days' order by at, id limit 5000;
end $$;

-- the developer answers one thread
create or replace function public.aomt_msg_reply(p_key text, p_th text, p_body text)
returns void language plpgsql security definer set search_path = public as $$
begin
  if p_key is null or length(p_key) < 8 or not exists (select 1 from aomt_dev where k = p_key) then
    raise exception 'wrong code' using errcode = '42501';
  end if;
  if p_th is null or p_th !~ '^[0-9a-f]{64}$' or not exists (select 1 from aomt_msg where th = p_th) then raise exception 'no thread'; end if;
  if p_body is null or length(btrim(p_body)) = 0 then return; end if;
  insert into aomt_msg(th, dev, body) values (p_th, true, left(p_body, 1000));
end $$;

revoke all on function public.aomt_msg_send(text, text, text) from public;
revoke all on function public.aomt_msg_mine(text) from public;
revoke all on function public.aomt_msg_all(text) from public;
revoke all on function public.aomt_msg_reply(text, text, text) from public;
grant execute on function public.aomt_msg_send(text, text, text) to anon, authenticated;
grant execute on function public.aomt_msg_mine(text) to anon, authenticated;
grant execute on function public.aomt_msg_all(text) to anon, authenticated;
grant execute on function public.aomt_msg_reply(text, text, text) to anon, authenticated;
