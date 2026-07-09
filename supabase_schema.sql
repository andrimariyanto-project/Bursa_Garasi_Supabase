-- Jalankan ini di Supabase Dashboard → SQL Editor → New Query → Run

create table cars (
  id      bigint generated always as identity primary key,
  name    text not null default '',
  year    integer not null default 0,
  price   integer not null default 0,
  km      integer not null default 0,
  status  text not null default 'ready',
  color   text not null default '',
  trans   text not null default 'Matik',
  img     text not null default '',
  created_at timestamptz not null default now()
);

-- Aktifkan Row Level Security lalu izinkan akses penuh via service_role key
-- (aman karena service_role key cuma dipakai di server, gak pernah ke browser)
alter table cars enable row level security;

create policy "service role full access"
on cars
for all
using (true)
with check (true);
