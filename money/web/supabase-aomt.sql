-- Aom T website (https://aom-t.github.io): online accounts + anonymous usage stats
-- Paste ALL of this into Supabase > SQL Editor > New query, change the developer code on the last line, then Run.
-- Safe to run again later (it only adds what is missing and updates the functions).

create table if not exists public.aomt_stats (
  id text primary key,
  data jsonb not null,
  updated_at timestamptz not null default now()
);
alter table public.aomt_stats enable row level security;   -- no policies: nobody can read or write the table directly

create table if not exists public.aomt_dev (k text not null);
alter table public.aomt_dev enable row level security;

-- the app sends (or removes) one anonymous row per account
create or replace function public.aomt_ping(p_id text, p_data jsonb)
returns void language plpgsql security definer set search_path = public as $$
begin
  if p_id is null or p_id !~ '^[0-9a-f]{16}$' then return; end if;
  if p_data is null then delete from aomt_stats where id = p_id; return; end if;
  if jsonb_typeof(p_data) <> 'object' or pg_column_size(p_data) > 3000 then return; end if;
  insert into aomt_stats(id, data, updated_at) values (p_id, p_data, now())
  on conflict (id) do update set data = excluded.data, updated_at = now();
end $$;

-- the developer dashboard reads everything, only with the developer code
create or replace function public.aomt_stats_read(p_key text)
returns setof jsonb language plpgsql security definer set search_path = public as $$
begin
  if p_key is null or length(p_key) < 8 or not exists (select 1 from aomt_dev where k = p_key) then
    raise exception 'wrong code' using errcode = '42501';
  end if;
  return query select data from aomt_stats order by updated_at desc limit 20000;
end $$;

revoke all on function public.aomt_ping(text, jsonb) from public;
revoke all on function public.aomt_stats_read(text) from public;
grant execute on function public.aomt_ping(text, jsonb) to anon, authenticated;
grant execute on function public.aomt_stats_read(text) to anon, authenticated;


-- ================== ONLINE ACCOUNTS ==================
-- Each account's data is locked in the browser with the owner's password (AES-GCM) before it is sent,
-- so this table only ever holds locked boxes. Writing needs the account's write secret, which is
-- itself inside the locked box: nobody else can change or delete someone's data.
create table if not exists public.aomt_docs (
  path text primary key,
  coll text not null,
  acc text not null,
  data jsonb not null,
  updated_at timestamptz not null default now()
);
create index if not exists aomt_docs_coll_acc on public.aomt_docs (coll, acc);
alter table public.aomt_docs enable row level security;   -- no policies: only the functions below can touch it

create table if not exists public.aomt_owner (
  acc text primary key,
  wh text not null,                       -- sha256 of the write secret
  created_at timestamptz not null default now()
);
alter table public.aomt_owner enable row level security;

-- path -> (collection, account): accounts/<acc>, v/<acc>-<key>, lb/<acc>
create or replace function public.aomt_doc_split(p_path text, out coll text, out acc text)
language plpgsql immutable set search_path = public as $$
begin
  if p_path ~ '^accounts/a[0-9a-f]{30}$' then coll := 'accounts'; acc := substr(p_path, 10);
  elsif p_path ~ '^v/a[0-9a-f]{30}-[A-Za-z0-9_-]{1,40}$' then coll := 'v'; acc := substr(p_path, 3, 31);
  elsif p_path ~ '^lb/a[0-9a-f]{30}$' then coll := 'lb'; acc := substr(p_path, 4);
  else raise exception 'bad path' using errcode = '22023';
  end if;
end $$;

create or replace function public.aomt_doc_get(p_path text)
returns jsonb language plpgsql stable security definer set search_path = public as $$
declare r jsonb;
begin
  perform public.aomt_doc_split(p_path);
  select data into r from aomt_docs where path = p_path;
  return r;
end $$;

create or replace function public.aomt_doc_set(p_path text, p_data jsonb, p_secret text)
returns void language plpgsql security definer set search_path = public as $$
declare s record; h text; o text;
begin
  select * into s from public.aomt_doc_split(p_path);
  if p_data is null or jsonb_typeof(p_data) <> 'object' or pg_column_size(p_data) > 600000 then
    raise exception 'bad data' using errcode = '22023';
  end if;
  if p_secret is null or length(p_secret) < 32 then raise exception 'no secret' using errcode = '42501'; end if;
  h := encode(sha256(convert_to(p_secret, 'UTF8')), 'hex');
  select wh into o from aomt_owner where acc = s.acc;
  if o is null then
    if s.coll <> 'accounts' then raise exception 'no account' using errcode = '42501'; end if;
    insert into aomt_owner(acc, wh) values (s.acc, h) on conflict (acc) do nothing;
    select wh into o from aomt_owner where acc = s.acc;
  end if;
  if o <> h then raise exception 'not yours' using errcode = '42501'; end if;
  insert into aomt_docs(path, coll, acc, data, updated_at) values (p_path, s.coll, s.acc, p_data, now())
  on conflict (path) do update set data = excluded.data, updated_at = now();
end $$;

create or replace function public.aomt_doc_del(p_path text, p_secret text)
returns void language plpgsql security definer set search_path = public as $$
declare s record; o text;
begin
  select * into s from public.aomt_doc_split(p_path);
  select wh into o from aomt_owner where acc = s.acc;
  if o is null or p_secret is null or o <> encode(sha256(convert_to(p_secret, 'UTF8')), 'hex') then
    raise exception 'not yours' using errcode = '42501';
  end if;
  if s.coll = 'accounts' then   -- deleting the account removes everything of it and frees the name
    delete from aomt_docs where acc = s.acc; delete from aomt_owner where acc = s.acc;
  else delete from aomt_docs where path = p_path; end if;
end $$;

-- the list of one account's locked boxes, or the whole leaderboard
create or replace function public.aomt_doc_list(p_coll text, p_acc text)
returns table(path text, data jsonb) language plpgsql stable security definer set search_path = public as $$
begin
  if p_coll = 'v' and p_acc ~ '^a[0-9a-f]{30}$' then
    return query select d.path, d.data from aomt_docs d where d.coll = 'v' and d.acc = p_acc;
  elsif p_coll = 'lb' then
    return query select d.path, d.data from aomt_docs d where d.coll = 'lb' order by d.updated_at desc limit 2000;
  else raise exception 'not allowed' using errcode = '42501';
  end if;
end $$;

revoke all on function public.aomt_doc_split(text) from public;
revoke all on function public.aomt_doc_get(text) from public;
revoke all on function public.aomt_doc_set(text, jsonb, text) from public;
revoke all on function public.aomt_doc_del(text, text) from public;
revoke all on function public.aomt_doc_list(text, text) from public;
grant execute on function public.aomt_doc_get(text) to anon, authenticated;
grant execute on function public.aomt_doc_set(text, jsonb, text) to anon, authenticated;
grant execute on function public.aomt_doc_del(text, text) to anon, authenticated;
grant execute on function public.aomt_doc_list(text, text) to anon, authenticated;

-- the developer dashboard also counts how many online accounts exist
create or replace function public.aomt_accounts_count(p_key text)
returns bigint language plpgsql stable security definer set search_path = public as $$
begin
  if p_key is null or length(p_key) < 8 or not exists (select 1 from aomt_dev where k = p_key) then
    raise exception 'wrong code' using errcode = '42501';
  end if;
  return (select count(*) from aomt_owner);
end $$;
revoke all on function public.aomt_accounts_count(text) from public;
grant execute on function public.aomt_accounts_count(text) to anon, authenticated;

-- your developer code (at least 8 characters, keep it secret). Change it before running:
delete from public.aomt_dev;
insert into public.aomt_dev(k) values ('CHANGE-ME-to-your-own-code');
