-- bikefree on Supabase (11 Dec 2026): riders, ride summaries, timed segments and their efforts, achievements, the shared
-- leaderboards and the riders' stats. Not live yet: the app keeps everything on the device (js/data/local-adapter.js);
-- js/data/supabase-adapter.js talks to these tables over PostgREST when it's switched on (docs/supabase.md).
--
-- Run once in the project's SQL editor (or `supabase db push` with this file as a migration). Idempotent where Postgres
-- allows it (create … if not exists; policies dropped and made again).
--
-- Row-level security everywhere:
--   segments, achievements          everyone reads; only the service role writes (loaded from the map files by a script)
--   profiles                        everyone reads (the leaderboards' names); each rider writes their own
--   rides, user_achievements        each rider reads and writes their own only
--   segment_efforts                 each rider writes their own; their own are readable to them, and real (non-demo)
--                                   efforts are readable to everyone — the times on the shared leaderboards
-- Column names are snake_case; the adapter maps them to the app's camelCase.

create extension if not exists pgcrypto;

-- ---------------------------------------------------------------------------------------------------------------------
-- Riders: one profile per auth user (made by the trigger below when someone signs up)
create table if not exists public.profiles (
  id            uuid primary key references auth.users (id) on delete cascade,
  display_name  text not null default '' check (char_length(display_name) <= 40),
  weight_kg     numeric check (weight_kg is null or weight_kg between 20 and 250),
  ftp_w         integer check (ftp_w is null or ftp_w between 30 and 700),
  created_at    timestamptz not null default now(),
  updated_at    timestamptz not null default now()
);

create or replace function public.handle_new_user() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  insert into public.profiles (id, display_name)
  values (new.id, coalesce(new.raw_user_meta_data ->> 'name', ''))
  on conflict (id) do nothing;
  return new;
end $$;

drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created after insert on auth.users
  for each row execute function public.handle_new_user();

-- ---------------------------------------------------------------------------------------------------------------------
-- Ride summaries (the ride's totals; the full track stays on the device / in the .fit)
create table if not exists public.rides (
  id            uuid primary key default gen_random_uuid(),
  user_id       uuid not null default auth.uid() references public.profiles (id) on delete cascade,
  client_id     text not null,                      -- the device's own id for the ride (its start time): idempotent sync
  map           text,                               -- 'longvalley', … (null: a park route, a free ride without a map)
  route_id      text,
  name          text not null default '',
  started_at    timestamptz not null,
  timer_s       numeric not null default 0 check (timer_s >= 0),
  distance_m    numeric not null default 0 check (distance_m >= 0),
  ascent_m      numeric not null default 0 check (ascent_m >= 0),
  avg_power     numeric,
  demo          boolean not null default false,
  created_at    timestamptz not null default now(),
  unique (user_id, client_id)
);
create index if not exists rides_user_started on public.rides (user_id, started_at desc);
create index if not exists rides_user_map on public.rides (user_id, map);

-- ---------------------------------------------------------------------------------------------------------------------
-- Segment definitions (routes/cities/<map>-segments.json, "bikefree-segments-1")
create table if not exists public.segments (
  id              text primary key,                 -- 'longvalley-climb-montee-du-pic'
  map             text not null,
  name            text not null,
  sub             text,
  kind            text not null check (kind in ('climb', 'sprint')),
  length_m        numeric not null check (length_m > 0),
  gain_m          numeric not null default 0,
  avg_grade_pct   numeric not null default 0,
  max_grade_pct   numeric,
  start_lat       double precision not null,
  start_lon       double precision not null,
  end_lat         double precision not null,
  end_lon         double precision not null,
  edges           jsonb not null default '[]'::jsonb,   -- [{ edge, dir, fromM, toM }]
  path            jsonb not null,                       -- [[lat, lon], …] ~10 m apart: the line the detection follows
  active          boolean not null default true,
  updated_at      timestamptz not null default now()
);
create index if not exists segments_map on public.segments (map) where active;

-- Efforts: one timed pass over a segment
create table if not exists public.segment_efforts (
  id              uuid primary key default gen_random_uuid(),
  user_id         uuid not null default auth.uid() references public.profiles (id) on delete cascade,
  client_id       text,                             -- the device's own id for the effort: idempotent sync
  segment_id      text not null references public.segments (id) on delete cascade,
  map             text,
  ride_client_id  text,                             -- the ride it was part of (rides.client_id)
  elapsed_s       numeric not null check (elapsed_s > 0 and elapsed_s < 86400),
  avg_w           numeric check (avg_w is null or avg_w >= 0),
  length_m        numeric,
  splits          jsonb,                            -- [s…]: the times at k / n of the way, k = 1 … n − 1 (js/segments.js timeAt)
  started_at      timestamptz not null default now(),
  created_at      timestamptz not null default now(),
  demo            boolean not null default false,
  unique (user_id, client_id)
);
alter table public.segment_efforts add column if not exists splits jsonb;   -- (a project made before 11 Dec)
create index if not exists efforts_user_segment_created on public.segment_efforts (user_id, segment_id, created_at desc);
create index if not exists efforts_user_segment_fastest on public.segment_efforts (user_id, segment_id, elapsed_s);
create index if not exists efforts_segment_fastest on public.segment_efforts (segment_id, elapsed_s) where not demo;

-- ---------------------------------------------------------------------------------------------------------------------
-- Achievements (routes/cities/<map>-achievements.json) and each rider's progress on them
create table if not exists public.achievements (
  id            text primary key,                   -- 'lv-chapels'
  map           text,
  name          text not null,
  description   text not null default '',
  icon          text,
  criteria      jsonb not null,                     -- { type: 'visit' | 'segments' | 'distance', … }
  sort          integer not null default 0,
  updated_at    timestamptz not null default now()
);

create table if not exists public.user_achievements (
  user_id         uuid not null default auth.uid() references public.profiles (id) on delete cascade,
  achievement_id  text not null references public.achievements (id) on delete cascade,
  unlocked_at     timestamptz,                      -- null: progress only
  ride_client_id  text,
  progress        jsonb,                            -- { visited: [ids] } / { done: [segment ids] } / { m: metres }
  updated_at      timestamptz not null default now(),
  primary key (user_id, achievement_id)
);
create index if not exists user_achievements_unlocked on public.user_achievements (user_id, unlocked_at desc);

-- ---------------------------------------------------------------------------------------------------------------------
-- [features, 12 Dec 2026] XP: one award per saved ride (js/xp.js rideAward: its lines and total). The level is worked
-- out from the total on the device (js/xp.js levelFor); a discarded ride never gets a row.
create table if not exists public.xp_awards (
  id              uuid primary key default gen_random_uuid(),
  user_id         uuid not null default auth.uid() references public.profiles (id) on delete cascade,
  client_id       text not null,                    -- the device's id for the award ('xp-<ride id>'): idempotent sync
  ride_client_id  text,
  xp              integer not null check (xp >= 0),
  items           jsonb not null default '[]',      -- [{ kind, label, xp }]: distance, finish, segment, achievement, race
  map             text,
  awarded_at      timestamptz not null default now(),
  demo            boolean not null default false,
  created_at      timestamptz not null default now(),
  unique (user_id, client_id)
);
create index if not exists xp_awards_user on public.xp_awards (user_id, awarded_at desc);

-- ---------------------------------------------------------------------------------------------------------------------
-- Views (security_invoker: the reader's own row-level security applies)

-- Each rider's best real effort on each segment, ranked
create or replace view public.segment_leaderboard with (security_invoker = true) as
select segment_id, user_id, display_name, elapsed_s, effort_id, started_at,
       rank() over (partition by segment_id order by elapsed_s, started_at) as rank
from (
  select distinct on (e.segment_id, e.user_id)
         e.segment_id, e.user_id, p.display_name, e.elapsed_s, e.id as effort_id, e.started_at
  from public.segment_efforts e
  join public.profiles p on p.id = e.user_id
  where not e.demo
  order by e.segment_id, e.user_id, e.elapsed_s, e.started_at
) best;

-- The same, over this calendar month's efforts only (the leaderboards' "This month" tab; the month in UTC)
create or replace view public.segment_leaderboard_month with (security_invoker = true) as
select segment_id, user_id, display_name, elapsed_s, effort_id, started_at,
       rank() over (partition by segment_id order by elapsed_s, started_at) as rank
from (
  select distinct on (e.segment_id, e.user_id)
         e.segment_id, e.user_id, p.display_name, e.elapsed_s, e.id as effort_id, e.started_at
  from public.segment_efforts e
  join public.profiles p on p.id = e.user_id
  where not e.demo and e.started_at >= date_trunc('month', now())
  order by e.segment_id, e.user_id, e.elapsed_s, e.started_at
) best;

-- Who has unlocked the most achievements on a map (p_map null: every map). A function, not a view: each rider's
-- user_achievements rows are private to them (row-level security), so this runs as its owner and returns only the counts
-- and the public display names — never a rider's progress or which achievements they have.
create or replace function public.achievement_counts(p_map text default null, p_limit integer default 10)
returns table (user_id uuid, display_name text, unlocked integer, rank bigint)
language sql stable security definer set search_path = public as $$
  select c.user_id, p.display_name, c.unlocked, rank() over (order by c.unlocked desc, c.last_at) as rank
  from (
    select ua.user_id, count(*)::integer as unlocked, max(ua.unlocked_at) as last_at
    from public.user_achievements ua
    join public.achievements a on a.id = ua.achievement_id
    where ua.unlocked_at is not null and (p_map is null or a.map = p_map)
    group by ua.user_id
  ) c
  join public.profiles p on p.id = c.user_id
  order by rank, p.display_name
  limit greatest(1, least(coalesce(p_limit, 10), 100));
$$;
revoke all on function public.achievement_counts(text, integer) from public;
grant execute on function public.achievement_counts(text, integer) to anon, authenticated;

-- A rider's totals, all maps (map 'all') and per map (a ride on no map: map '')
create or replace view public.user_stats with (security_invoker = true) as
select user_id, case when grouping(map) = 1 then 'all' else coalesce(map, '') end as map, count(*)::integer as rides, coalesce(sum(distance_m), 0) as distance_m,
       coalesce(sum(timer_s), 0) as timer_s, coalesce(sum(ascent_m), 0) as ascent_m
from public.rides
group by grouping sets ((user_id), (user_id, map));

-- [features, 12 Dec] each rider's XP total (real rides only)
create or replace view public.user_xp with (security_invoker = true) as
select user_id, sum(xp)::bigint as xp, count(*)::bigint as awards
from public.xp_awards
where not demo
group by user_id;

-- ---------------------------------------------------------------------------------------------------------------------
-- Row-level security
alter table public.profiles enable row level security;
alter table public.rides enable row level security;
alter table public.segments enable row level security;
alter table public.segment_efforts enable row level security;
alter table public.achievements enable row level security;
alter table public.user_achievements enable row level security;
alter table public.xp_awards enable row level security;

drop policy if exists "profiles: everyone reads" on public.profiles;
create policy "profiles: everyone reads" on public.profiles for select using (true);
drop policy if exists "profiles: own insert" on public.profiles;
create policy "profiles: own insert" on public.profiles for insert to authenticated with check (id = (select auth.uid()));
drop policy if exists "profiles: own update" on public.profiles;
create policy "profiles: own update" on public.profiles for update to authenticated
  using (id = (select auth.uid())) with check (id = (select auth.uid()));

drop policy if exists "rides: own" on public.rides;
create policy "rides: own" on public.rides for all to authenticated
  using (user_id = (select auth.uid())) with check (user_id = (select auth.uid()));

drop policy if exists "segments: everyone reads" on public.segments;
create policy "segments: everyone reads" on public.segments for select using (true);

drop policy if exists "efforts: read own and real ones" on public.segment_efforts;
create policy "efforts: read own and real ones" on public.segment_efforts for select
  using (not demo or user_id = (select auth.uid()));
drop policy if exists "efforts: own insert" on public.segment_efforts;
create policy "efforts: own insert" on public.segment_efforts for insert to authenticated
  with check (user_id = (select auth.uid()));
drop policy if exists "efforts: own delete" on public.segment_efforts;
create policy "efforts: own delete" on public.segment_efforts for delete to authenticated
  using (user_id = (select auth.uid()));
-- (no update: an effort is a record of a ride; a wrong one is deleted)

drop policy if exists "achievements: everyone reads" on public.achievements;
create policy "achievements: everyone reads" on public.achievements for select using (true);

drop policy if exists "user achievements: own" on public.user_achievements;
create policy "user achievements: own" on public.user_achievements for all to authenticated
  using (user_id = (select auth.uid())) with check (user_id = (select auth.uid()));

drop policy if exists "xp: own" on public.xp_awards;
create policy "xp: own" on public.xp_awards for all to authenticated
  using (user_id = (select auth.uid())) with check (user_id = (select auth.uid()));

-- the API roles: reads for everyone on the public tables and views, writes for signed-in riders (RLS decides which rows)
grant select on public.profiles, public.segments, public.segment_efforts, public.achievements, public.segment_leaderboard, public.segment_leaderboard_month to anon, authenticated;
grant select, insert, update on public.profiles to authenticated;
grant select, insert, update, delete on public.rides, public.user_achievements to authenticated;
grant insert, delete on public.segment_efforts to authenticated;
grant select on public.user_stats to authenticated;
grant select, insert, update on public.xp_awards to authenticated;   -- [features, 12 Dec]
grant select on public.user_xp to authenticated;
