-- Aom T: anonymous usage stats from the website (https://aom-t.github.io)
-- Paste all of this into Supabase > SQL Editor > New query, change the developer code on the last line, then Run.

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

-- your developer code (at least 8 characters, keep it secret). Change it before running:
delete from public.aomt_dev;
insert into public.aomt_dev(k) values ('CHANGE-ME-to-your-own-code');
