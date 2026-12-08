-- Aom-T website: phone notifications when a stock price reaches one of my ladder steps, even with the app closed
-- Run once in Supabase > SQL Editor > New query > Run, after supabase-aomt.sql (it uses the same developer code).
-- Safe to run again.
--
-- A phone that turns notifications on saves its push address and the steps it waits for, keyed by sha256 of the
-- same random token as the developer chat (only that phone knows it). The stock data job on GitHub reads them with
-- the developer code, compares with the new prices, and sends a push. Nobody else can read or change a row.

create table if not exists public.aomt_push (
  th text primary key,                       -- sha256(token)
  sub jsonb not null,                        -- the browser's push address and keys
  lad jsonb not null default '[]'::jsonb,    -- [{s,d,u,k,lv:[[step,price],...],al}]
  al jsonb not null default '{}'::jsonb,     -- what was already said: stock -> "step@steps"
  at timestamptz not null default now()
);
alter table public.aomt_push enable row level security;   -- no policies: only the functions below can touch it

create or replace function public.aomt_push_save(p_tok text, p_sub jsonb, p_lad jsonb)
returns void language plpgsql security definer set search_path = public as $$
declare h text; n jsonb;
begin
  if p_tok is null or length(p_tok) < 24 or length(p_tok) > 64 then raise exception 'no token' using errcode = '42501'; end if;
  if p_sub is null or jsonb_typeof(p_sub) <> 'object' or coalesce(p_sub->>'endpoint', '') !~ '^https://' or length(p_sub->>'endpoint') > 1000
     or coalesce(p_sub->'keys'->>'p256dh', '') = '' or coalesce(p_sub->'keys'->>'auth', '') = '' or length(p_sub::text) > 2000 then
    raise exception 'bad subscription';
  end if;
  if p_lad is null or jsonb_typeof(p_lad) <> 'array' or jsonb_array_length(p_lad) > 30 or length(p_lad::text) > 20000 then raise exception 'bad steps'; end if;
  h := encode(sha256(convert_to(p_tok, 'UTF8')), 'hex');
  select coalesce(jsonb_object_agg(x->>'s', x->>'al'), '{}'::jsonb) into n
    from jsonb_array_elements(p_lad) x where coalesce(x->>'s', '') <> '' and coalesce(x->>'al', '') <> '';
  insert into aomt_push(th, sub, lad, al, at) values (h, p_sub, p_lad, n, now())
    on conflict (th) do update set sub = excluded.sub, lad = excluded.lad, al = n || aomt_push.al, at = now();
  delete from aomt_push where at < now() - interval '120 days';
end $$;

create or replace function public.aomt_push_off(p_tok text)
returns void language plpgsql security definer set search_path = public as $$
begin
  if p_tok is null or length(p_tok) < 24 then return; end if;
  delete from aomt_push where th = encode(sha256(convert_to(p_tok, 'UTF8')), 'hex');
end $$;

-- the stock data job: every phone that waits for a step
create or replace function public.aomt_push_all(p_key text)
returns setof jsonb language plpgsql stable security definer set search_path = public as $$
begin
  if p_key is null or length(p_key) < 8 or not exists (select 1 from aomt_dev where k = p_key) then
    raise exception 'wrong code' using errcode = '42501';
  end if;
  return query select jsonb_build_object('th', th, 'sub', sub, 'lad', lad, 'al', al) from aomt_push
    where jsonb_array_length(lad) > 0 order by at desc limit 5000;
end $$;

-- the job sent something (p_al: stock -> "step@steps"), or the phone's address is gone (p_drop)
create or replace function public.aomt_push_mark(p_key text, p_th text, p_al jsonb, p_drop boolean)
returns void language plpgsql security definer set search_path = public as $$
begin
  if p_key is null or length(p_key) < 8 or not exists (select 1 from aomt_dev where k = p_key) then
    raise exception 'wrong code' using errcode = '42501';
  end if;
  if coalesce(p_drop, false) then delete from aomt_push where th = p_th; return; end if;
  if p_al is not null and jsonb_typeof(p_al) = 'object' then update aomt_push set al = al || p_al where th = p_th; end if;
end $$;

revoke all on function public.aomt_push_save(text, jsonb, jsonb) from public;
revoke all on function public.aomt_push_off(text) from public;
revoke all on function public.aomt_push_all(text) from public;
revoke all on function public.aomt_push_mark(text, text, jsonb, boolean) from public;
grant execute on function public.aomt_push_save(text, jsonb, jsonb) to anon, authenticated;
grant execute on function public.aomt_push_off(text) to anon, authenticated;
grant execute on function public.aomt_push_all(text) to anon, authenticated;
grant execute on function public.aomt_push_mark(text, text, jsonb, boolean) to anon, authenticated;
