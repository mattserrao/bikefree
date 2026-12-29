// Marrakech's own parts (25 Dec 2026): the lamps that come on one after the other, and what the route promises on both laps.
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync, readdirSync } from 'node:fs';
import { riseAt } from '../js/world/toolbox/effects/lamp-rise.js';
import { ENGINE_ROUTES } from '../js/engine/routes.js';
const read = (f) => JSON.parse(readFileSync(new URL(`../${f}`, import.meta.url), 'utf8')), S = read('routes/scenes/marrakech.json');

test('the lamps come on ahead of the rider and never go out again', () => {
  const o = { fromM: 9730, fullM: 9860 }; assert.equal(riseAt(9000, 0, o), 0); const h = riseAt(9795, 0, o); assert.ok(h > .4 && h < .6); assert.equal(riseAt(9900, h, o), 1); assert.equal(riseAt(60, 1, o), 1); assert.equal(riseAt(9740, h, o), h); });
test('the tower is lit before the square, and all is lit before the lap ends', () => {
  const [f] = S.lampRise.flood, L = S.lampRise.lamps; assert.ok(f.fullM < L.fromM && L.fullM < 10353 && L.points.length > 100); assert.ok(L.points.every((p) => p.length === 3 && p[2] > 2.5)); });
test('one evening: gold at the start, night at the end of the first lap, and the second lap stays in it', () => {
  const E = ENGINE_ROUTES.marrakech, K = E.rideLight.keys || E.rideLight; assert.ok(Array.isArray(K) && K.length > 5); for (let i = 1; i < K.length; i++) assert.ok(K[i].atM > K[i - 1].atM); assert.ok(K.at(-1).atM < 10353); });
test('both endings look at the tower: the lap at its end, the race a hundred metres on', () => { const F = S.finishView; assert.ok(Math.abs(F.bearingDeg - F.lap.bearingDeg) < 60 && F.pushM < 0 && F.lap.pushM < 0); assert.equal(S.raceDay.finishM, 60); });
test('four city gates, a market in two halves, a blue villa, a pool with its pavilion', () => {
  const H = S.oldTown.stretches.flatMap((q) => q.houses); for (const n of ['mkpointe', 'mkahmar', 'mkagnaou', 'mkronde', 'mksouk0', 'mkvilla', 'mkblue']) assert.ok(H.includes(n), n); const A = S.street.items.map((q) => q.asset); assert.equal(A.filter((n) => n === 'mk_pavilion').length, 1); });
test('no other route asks for the lamps', () => { for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url))) if (/^[a-z]+\.json$/.test(f) && f !== 'marrakech.json' && f !== 'giants.json' && f !== 'rastro.json' && f !== 'guanajuato.json') { const q = read(`routes/scenes/${f}`); assert.ok(!q.lampRise && !q.oldTown?.lamplit, f); } });
