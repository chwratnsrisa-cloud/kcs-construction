-- กระปุก 6 ใบ: ตารางเก็บข้อมูลของสมาชิก (รันครั้งเดียวใน Supabase → SQL Editor)
-- แต่ละคนอ่าน/เขียนได้เฉพาะแถวของตัวเอง (Row Level Security)

create table if not exists public.app_kv (
  user_id    uuid        not null default auth.uid() references auth.users(id) on delete cascade,
  key        text        not null check (char_length(key) <= 40),
  value      jsonb       not null,
  updated_at timestamptz not null default now(),
  primary key (user_id, key)
);

alter table public.app_kv enable row level security;

drop policy if exists "read own"   on public.app_kv;
drop policy if exists "insert own" on public.app_kv;
drop policy if exists "update own" on public.app_kv;
drop policy if exists "delete own" on public.app_kv;

create policy "read own"   on public.app_kv for select using (auth.uid() = user_id);
create policy "insert own" on public.app_kv for insert with check (auth.uid() = user_id);
create policy "update own" on public.app_kv for update using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy "delete own" on public.app_kv for delete using (auth.uid() = user_id);
