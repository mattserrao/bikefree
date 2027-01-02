-- a stand-in for what Supabase provides: the auth schema, auth.uid() from the request's claims, the two roles
create schema auth; create table auth.users (id uuid primary key, email text);
create role anon nologin; create role authenticated nologin;
create function auth.uid() returns uuid language sql stable as $$ select nullif(current_setting('request.jwt.claim.sub', true), '')::uuid $$;
grant usage on schema public, auth to anon, authenticated;
insert into auth.users values ('11111111-1111-1111-1111-111111111111', 'owner@x'), ('22222222-2222-2222-2222-222222222222', 'friend@x');
