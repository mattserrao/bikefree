-- [1.5.1] Syncing a rider across devices (js/data/device-sync.js): one account = one rider. Safe to run again.
--   sync_kv     one row per synced key: the profile, settings, kit, team, ghosts, records, tours, efforts, achievements,
--               ride summaries, XP; 'lib.<id>' a route or workout made on a device (null: deleted)
--   sync_rides  each saved ride: its summary and its track (gzipped JSON, base64); deleted = a tombstone
-- Row-level security: a rider reads and writes only their own rows.
create table if not exists public.sync_kv (
  user_id uuid not null default auth.uid() references auth.users (id) on delete cascade,
  key text not null,
  value jsonb,
  updated_at timestamptz not null default now(),
  primary key (user_id, key)
);
create table if not exists public.sync_rides (
  user_id uuid not null default auth.uid() references auth.users (id) on delete cascade,
  id text not null,
  summary jsonb,
  track text,
  deleted boolean not null default false,
  updated_at timestamptz not null default now(),
  primary key (user_id, id)
);
create or replace function public.sync_touch() returns trigger language plpgsql set search_path = '' as $$
begin new.updated_at := now(); return new; end $$;
drop trigger if exists sync_kv_touch on public.sync_kv;
create trigger sync_kv_touch before update on public.sync_kv for each row execute function public.sync_touch();
drop trigger if exists sync_rides_touch on public.sync_rides;
create trigger sync_rides_touch before update on public.sync_rides for each row execute function public.sync_touch();

alter table public.sync_kv enable row level security;
alter table public.sync_rides enable row level security;
drop policy if exists "own kv" on public.sync_kv;
create policy "own kv" on public.sync_kv for all to authenticated
  using (user_id = (select auth.uid())) with check (user_id = (select auth.uid()));
drop policy if exists "own rides" on public.sync_rides;
create policy "own rides" on public.sync_rides for all to authenticated
  using (user_id = (select auth.uid())) with check (user_id = (select auth.uid()));
