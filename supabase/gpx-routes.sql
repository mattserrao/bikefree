-- [gpx upload, stage 7] Shared routes: a rider's uploaded route as its recipe (the cleaned line, the choices, a seed, two version numbers; a few tens of KB),
-- so a friend's browser can build the same road and its world (js/compiler/). NOT APPLIED to the live project: the owner runs this once (steps: the Project doc
-- claude/gpx-upload-plan-2027-01-01.md, "For the owner"). Safe to run again.
--   shared_routes   one row per shared route, owned by an account. The row's id is the link: long, random, not guessable.
--   Row-level security: a rider reads, writes and deletes only their own rows. Nobody can list other riders' routes.
--   shared_route(link)   the one door for a friend: a signed-in rider who holds the link gets that one recipe (not the owner's id or e-mail).
-- A share link needs an account on both sides (the owner's decision, 1 Jan 2027): nothing here is granted to anon.
create table if not exists public.shared_routes (
  id uuid primary key default gen_random_uuid(),
  owner uuid not null default auth.uid() references auth.users (id) on delete cascade,
  name text not null check (char_length(name) between 1 and 80),
  recipe jsonb not null check (pg_column_size(recipe) < 400000 and recipe ? 'line' and recipe ? 'roadV' and recipe ? 'worldV'),
  road_rev text not null check (road_rev ~ '^r[0-9]+-[0-9a-f]{8}$'),      -- the room's "route revision": the same value, the same metres (races, drop-in rooms)
  km numeric(6, 2) not null check (km > 0 and km <= 80),
  place text check (char_length(place) <= 120),                           -- "Rheinland-Pfalz, Germany": for the friend's route card; never a home address
  trimmed_m int[] not null default '{0,0}',                               -- metres cut from the start and the end before sharing (privacy)
  revoked boolean not null default false,
  opened int not null default 0,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create index if not exists shared_routes_owner on public.shared_routes (owner);

create or replace function public.shared_routes_touch() returns trigger language plpgsql set search_path = '' as $$
begin
  new.updated_at := now();
  if tg_op = 'UPDATE' then new.owner := old.owner; new.created_at := old.created_at; end if;      -- (a route never changes hands)
  return new;
end $$;
drop trigger if exists shared_routes_touch on public.shared_routes;
create trigger shared_routes_touch before insert or update on public.shared_routes for each row execute function public.shared_routes_touch();

-- at most 200 shared routes a rider (a recipe is small, but the table is the project's)
create or replace function public.shared_routes_cap() returns trigger language plpgsql security definer set search_path = '' as $$
begin
  if (select count(*) from public.shared_routes where owner = new.owner) >= 200 then raise exception 'Too many shared routes (200): remove one first'; end if;
  return new;
end $$;
drop trigger if exists shared_routes_cap on public.shared_routes;
create trigger shared_routes_cap before insert on public.shared_routes for each row execute function public.shared_routes_cap();

alter table public.shared_routes enable row level security;
drop policy if exists "own shared routes" on public.shared_routes;
create policy "own shared routes" on public.shared_routes for all to authenticated
  using (owner = (select auth.uid())) with check (owner = (select auth.uid()));
revoke all on public.shared_routes from anon;
grant select, insert, update, delete on public.shared_routes to authenticated;

-- read by link: only the recipe and what a route card shows; counts the opening; a revoked link answers nothing
create or replace function public.shared_route(link uuid)
returns table (id uuid, name text, recipe jsonb, road_rev text, km numeric, place text)
language plpgsql security definer set search_path = '' as $$
begin
  if (select auth.uid()) is null then raise exception 'Sign in to open a shared route' using errcode = '28000'; end if;
  update public.shared_routes s set opened = s.opened + 1 where s.id = link and not s.revoked and s.owner <> (select auth.uid());
  return query select s.id, s.name, s.recipe, s.road_rev, s.km, s.place from public.shared_routes s where s.id = link and not s.revoked;
end $$;
revoke all on function public.shared_route(uuid) from public, anon;
grant execute on function public.shared_route(uuid) to authenticated;
