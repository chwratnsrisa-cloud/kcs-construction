-- Aom-T: sign in with Google (run once in Supabase > SQL Editor; safe to run again).
-- It does not touch your developer code or anything else.
-- One row per Google account: which Aom-T account it opens. The row is locked with the
-- person's own 6-digit PIN inside the app, so the row alone cannot open their money data.
create table if not exists public.aomt_glink (
  uid uuid primary key,
  email text,
  data jsonb not null,
  updated_at timestamptz not null default now()
);
alter table public.aomt_glink enable row level security;
revoke all on public.aomt_glink from anon, authenticated;

-- read my own link (only with a signed-in Google session)
create or replace function public.aomt_glink_get()
returns jsonb language plpgsql stable security definer set search_path = public as $$
begin
  if auth.uid() is null then raise exception 'not signed in' using errcode = '42501'; end if;
  return (select data from aomt_glink where uid = auth.uid());
end $$;

-- save my link, or remove it with null
create or replace function public.aomt_glink_set(p_data jsonb)
returns void language plpgsql security definer set search_path = public as $$
begin
  if auth.uid() is null then raise exception 'not signed in' using errcode = '42501'; end if;
  if p_data is null then delete from aomt_glink where uid = auth.uid(); return; end if;
  if jsonb_typeof(p_data) <> 'object' or pg_column_size(p_data) > 4000 then
    raise exception 'bad data' using errcode = '22023';
  end if;
  insert into aomt_glink(uid, email, data, updated_at) values (auth.uid(), auth.jwt() ->> 'email', p_data, now())
  on conflict (uid) do update set email = excluded.email, data = excluded.data, updated_at = now();
end $$;

revoke all on function public.aomt_glink_get() from public;
revoke all on function public.aomt_glink_set(jsonb) from public;
grant execute on function public.aomt_glink_get() to authenticated;
grant execute on function public.aomt_glink_set(jsonb) to authenticated;
