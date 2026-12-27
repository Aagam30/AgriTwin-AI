begin;
create table public.farms (
  id uuid primary key default gen_random_uuid(),
  owner_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  name text not null check (char_length(btrim(name)) between 1 and 80),
  district text not null check (char_length(btrim(district)) between 1 and 80),
  crop text not null check (crop in ('Soyabean','Wheat')),
  area_ha numeric(10,3) not null check (area_ha > 0 and area_ha < 1000000),
  sowing_date date not null,
  created_at timestamptz not null default now()
);
create index farms_owner on public.farms(owner_id);
alter table public.farms enable row level security;
revoke all on public.farms from public, anon, authenticated;
grant select, insert, delete on public.farms to authenticated;
grant update(name,district,crop,area_ha,sowing_date) on public.farms to authenticated;
create policy own_farms on public.farms for all to authenticated
  using (owner_id = (select auth.uid()))
  with check (owner_id = (select auth.uid()));
commit;
