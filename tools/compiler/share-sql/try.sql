\set ON_ERROR_STOP off
\set rec '{"v":1,"roadV":1,"worldV":1,"name":"Mosel","line":"abc","seed":3,"choices":{}}'
set role authenticated; set request.jwt.claim.sub = '11111111-1111-1111-1111-111111111111';
\echo == owner inserts (expect 1 row, owner filled in)
insert into shared_routes (name, recipe, road_rev, km) values ('Mosel', :'rec', 'r1-0a1b2c3d', 23.2) returning id as link, owner \gset
select :'owner' = '11111111-1111-1111-1111-111111111111' as owner_is_me;
\echo == owner cannot insert for someone else (expect error)
insert into shared_routes (owner, name, recipe, road_rev, km) values ('22222222-2222-2222-2222-222222222222', 'x', :'rec', 'r1-0a1b2c3d', 5);
\echo == bad revision refused (expect error)
insert into shared_routes (name, recipe, road_rev, km) values ('x', :'rec', 'nonsense', 5);
\echo == friend: cannot list (expect 0), can open by link (expect 1), cannot change or delete (expect 0 rows each)
set request.jwt.claim.sub = '22222222-2222-2222-2222-222222222222';
select count(*) as friend_sees from shared_routes;
select name, road_rev, km from shared_route(:'link');
update shared_routes set name = 'stolen' where id = :'link';
delete from shared_routes where id = :'link';
\echo == unknown link (expect 0 rows)
select count(*) from shared_route('00000000-0000-0000-0000-000000000000');
\echo == owner: sees it, opened counted once, owner cannot be changed
set request.jwt.claim.sub = '11111111-1111-1111-1111-111111111111';
select name, opened from shared_routes;
update shared_routes set owner = '22222222-2222-2222-2222-222222222222' where id = :'link'; select owner = '11111111-1111-1111-1111-111111111111' as still_mine from shared_routes;
\echo == revoked: friend gets nothing (expect 0)
update shared_routes set revoked = true where id = :'link';
set request.jwt.claim.sub = '22222222-2222-2222-2222-222222222222'; select count(*) from shared_route(:'link');
\echo == anon: no table, no function (expect 2 errors)
reset role; set role anon; set request.jwt.claim.sub = '';
select count(*) from shared_routes; select * from shared_route(:'link');
\echo == signed in without a user id (expect error)
reset role; set role authenticated; select * from shared_route(:'link');
