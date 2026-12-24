import test from 'node:test'; import assert from 'node:assert/strict';
import { WalkProfile, standing } from '../js/world/toolbox/roadside/walk-profile.js';
import { layout, rowEnds, endWall, openSide } from '../js/world/toolbox/roadside/murals.js';
import { kiteShape } from '../js/world/toolbox/effects/kites.js';
import { crumpled } from '../js/world/toolbox/roadside/andenes.js';

const frameAt = (s) => ({ x: s, y: 100, z: 0, fx: 1, fz: 0 });      // (east; right of the road is +z)
test('a route without an avenue has the walks of its old streets, and none beside open ground', () => {
  const A = new WalkProfile({ config: { oldTown: { stretches: [{ fromM: 100, toM: 200, roadM: 3.5, walkM: 2.3 }] } }, route: { dist: [0, 150, 300] }, index: { nearest: () => ({ i: 1 }) }, frameAt });
  assert.equal(A.profile(150).walkL, 2.3); assert.equal(A.profile(250).walkR, 0); assert.deepEqual(A.road(152, 4), { s: 152, lat: 4 });
  assert.ok(A.topAt(250, 4.4) < 100 && A.topAt(250, 4.4) > 99.5); assert.equal(A.topAt(250, 9), null);
});
test('people who stay look at the road, on either side, and stand on what is said', () => {
  const o = { frameAt, topAt: () => null, heightAt: () => 90 }, [l, r] = standing([{ atM: 10, side: 'left', lat: 5 }, { atM: 10, side: 'right', lat: 5, upM: .1 }], o);
  assert.equal(l.z, -5); assert.ok(Math.cos(l.yaw) > .99); assert.equal(l.y, 90); assert.equal(r.z, 5); assert.ok(Math.cos(r.yaw) < -.99); assert.equal(r.y, 100.1);
});
test('a wall is filled from end to end and nothing hangs over it', () => {
  const L = layout(120, 5, ['CALI']); assert.ok(L.length > 18 && L.some((q) => q.word === 'CALI')); for (const [a, b] of L.slice(1).map((q, i) => [L[i], q])) assert.ok(b.m - b.wide / 2 >= a.m + a.wide / 2); assert.ok(L.at(-1).m + L.at(-1).wide / 2 <= 120);
  assert.ok(layout(8.5, 1, [], .35).length >= 1);
});
test('only the first and last house of a row have a free end', () => {
  const h = (a, b) => ({ sd: 1, a, b, rot: 0, tx: 1, tz: 0 }), E = rowEnds([h(0, 7), h(7, 14), h(14, 20)]); assert.equal(E.length, 2); assert.deepEqual(E.map((e) => e.sx), [-1, 1]);
  const P = []; for (const z of [0, 9]) for (const y of [-1.6, 6]) P.push(3.6, y, z); assert.deepEqual(endWall(P, 7.2, 1), { z0: 0, z1: 9, top: 6 }); assert.equal(endWall(P, 7.2, -1), null);
});
test('an apron over a bank is left out, one on level ground is laid', () => {
  assert.equal(crumpled(() => 10, 3, 6, 10.1, .16), false); assert.equal(crumpled((i, j) => 10 + j, 3, 6, 10, .16), true); assert.equal(crumpled((i, j) => 10 + (i === 1 && j === 1 ? .5 : 0), 3, 6, 10, .16), true); assert.equal(crumpled((i) => 10 + i * .3, 3, 6, 10.4, .16), false);
});
test('a kite is whole triangles', () => { assert.equal(kiteShape(1.5).length % 3, 0); });
test('the wedge under a shed roof is found, a flat parapet has none', () => {
  const P = []; for (const s of [-1, 1]) { for (const z of [0, 8]) for (const y of [-1.6, 3.3]) P.push(s * 3.9, y, z); P.push(s * 4.1, 3, -1, s * 4.1, 3.1, -1, s * 4.1, 4.2, 8, s * 4.1, 4.3, 8); }
  const o = openSide(P, 7.8); assert.ok(o && o.z1 === 8 && o.wall === 3.3 && o.back > 4.1 && o.front < 3.3); assert.equal(openSide(P.map((v, i) => (i % 3 === 1 && v > 3 ? 3.3 : v)), 7.8), null);
});
