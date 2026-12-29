// [passport, 27 Dec 2026] The passport's facts (js/passport.js) and its stamps (js/passport-stamps.js).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { passportOf, shown, kitFor } from '../js/passport.js';
import { MOTIFS, stampSvg, lookOf } from '../js/passport-stamps.js';

const read = (p) => readFileSync(new URL(`../${p}`, import.meta.url), 'utf8'), json = (p) => JSON.parse(read(p));
const flags = [{ code: 'IT', name: 'Italy' }, { code: 'FR', name: 'France' }, { code: 'BR', name: 'Côte des Brumes' }];
const codeOf = { siena: 'IT', venice: 'IT', windy: 'IT', paris: 'FR', longvalley: 'BR' };
const routes = [{ id: 'p-siena', place: 'siena', name: 'Siena', km: 20 }, { id: 'p-venice', place: 'venice', name: 'Venice (built-in)', km: 15 }, { id: 'p-paris', place: 'paris', name: 'Paris', km: 16 },
  { id: 'g-a', place: 'longvalley', name: 'Côte des Brumes · A', km: 10 }, { id: 'g-b', place: 'longvalley', name: 'Côte des Brumes · B', km: 10 }];
const ride = (o) => ({ startedAt: 1000, distanceM: 5000, ascentM: 50, timerS: 600, ...o });

test('countries A to Z; any ride stamps one, a route that has gone too; the first ride is the stamp\'s day', () => {
  const P = passportOf({ flags, codeOf, routes, rides: [ride({ place: 'siena', itemId: 'p-siena', startedAt: 3000 }), ride({ place: 'windy', name: 'Windy', startedAt: 2000 }), ride({ place: null, name: 'My GPX' })] });
  assert.deepEqual(P.map((c) => c.name), ['Côte des Brumes', 'France', 'Italy']);
  const it = P[2];
  assert.equal(it.been, true); assert.equal(it.rides, 2); assert.equal(it.firstAt, 2000); assert.equal(it.distanceM, 10000);
  assert.equal(it.ridden, 1); assert.equal(it.total, 2);
  assert.deepEqual(shown(P, 'not').map((c) => c.code), ['BR', 'FR']); assert.deepEqual(shown(P, 'been').map((c) => c.code), ['IT']);
});

test('a star once the rides on a route add up to its full length', () => {
  const st = (...km) => passportOf({ flags, codeOf, routes, rides: km.map((k) => ride({ place: 'paris', name: 'Paris', distanceM: k * 1000 })) })[1].routes[0].state;
  assert.equal(st(), 'open'); assert.equal(st(9), 'ridden'); assert.equal(st(9, 7), 'finished'); assert.equal(st(16.2), 'finished');
});

test('a map of many routes: the ride\'s own one, by its id or its name', () => {
  const br = passportOf({ flags, codeOf, routes, rides: [ride({ place: 'longvalley', itemId: 'g-b' }), ride({ place: 'longvalley', name: 'Côte des Brumes · Free ride' })] })[0];
  assert.deepEqual(br.routes.map((r) => r.rides), [0, 1]); assert.equal(br.rides, 2);
});

test('the kit a country still has to give', () => {
  const items = [{ id: 'a', unlock: [{ type: 'achievement', ids: ['x-stage'] }] }, { id: 'b', unlock: [{ type: 'level', level: 3 }] }, { id: 'c', unlock: [{ type: 'achievement', ids: ['*-stage'] }] }];
  assert.deepEqual(kitFor(['x-stage'], items, () => false).map((i) => i.id), ['a']); assert.deepEqual(kitFor(['x-stage'], items, () => true), []);
});

test('every flag has its own drawing, every route on the menu a country', () => {
  const codes = [...read('js/app/flags.js').matchAll(/\{ code: '(\w+)', name: '([^']+)'/g)].map((m) => [m[1], m[2]]);
  assert.ok(codes.length > 35);
  for (const [c, n] of codes) { assert.ok(MOTIFS[c], n); assert.match(stampSvg({ code: c, name: n, date: '1 Jan 2027' }), /class="p-stamp inked"/); assert.deepEqual(lookOf(c, n), lookOf(c, n)); }
  assert.doesNotMatch(stampSvg({ code: 'FR', name: 'France' }), /not yet/i); assert.match(stampSvg({ code: 'FR', name: 'France' }), /p-stamp blank/);
  const map = json('routes/general-achievements.json').countries, have = new Set(codes.map((x) => x[0]));
  for (const p of json('routes/parks/index.json').filter((x) => !x.retired && !x.area)) assert.ok(have.has(map[p.id]), p.id);
});
