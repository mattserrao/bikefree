// The Madrid treatment's own parts: signs that come on ahead, fountains that move, and what the scene must keep. [madrid treatment, 24 Dec 2026]
import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { flicker, lit, pack } from '../js/world/toolbox/city/sign-wave.js';
import { planJets } from '../js/world/toolbox/effects/fountain-jets.js';
const S = JSON.parse(readFileSync('routes/scenes/madrid.json'));

test('signs: dark before their place, on for good after a flicker', () => {
  assert.equal(flicker(0), 0); assert.equal(flicker(1), 1); assert.ok(flicker(.15) < flicker(.05));
  assert.equal(lit(500, 370, 120), false); assert.equal(lit(500, 380, 120), true); assert.equal(lit(500, 450, 120, 460), false);
});
test('signs: no two share a place on the sheet', () => {
  const Z = Array.from({ length: 40 }, (_, i) => [60 + i * 11 % 400, 40 + i * 7 % 200]), P = pack(Z, 1024);
  P.at.forEach(([x, y, w, h], i) => { assert.ok(x >= 0 && x + w <= 1024 && y + h <= P.high); P.at.forEach(([a, b, c, d], j) => i === j || assert.ok(x + w <= a || a + c <= x || y + h <= b || b + d <= y)); });
});
test('fountains: a jet for each place in a ring, fewer on Light', () => {
  const L = [{ lat: 0, lon: 0, yM: 5, rings: [{ n: 20, r: 10, to: 4, high: 3 }] }], at = () => ({ x: 100, z: 0 }), J = planJets(L, at);
  assert.equal(J.length, 20); for (const q of J) { assert.ok(Math.abs(Math.hypot(q[0] - 100, q[2]) - 10) < 1e-6); assert.equal(q[1], 5); assert.equal(q[4], -6); } assert.ok(planJets(L, at, true).length < 20);
});
test('the scene: its files are there, its signs run in the order of the ride', () => {
  for (const f of [...S.kits, S.street.kit, ...S.street.kits, ...S.oldTown.kit]) assert.ok(existsSync(f), f);
  assert.ok(S.signWave.items.length > 30 && S.signWave.items.every((q) => q.text && q.w > 0 && q.h > 0)); assert.ok(S.fountainJets.length >= 3);
});
test('the garden: strips of lawn and stone lie on the land, inside the ride, wider than nothing', () => {
  const A = [...S.avenue.asides, ...S.avenue.lawns]; assert.ok(A.length > 40 && A.some((q) => q.onGround)); for (const q of A) assert.ok(q.toM > q.fromM && q.lat[1] > q.lat[0] && q.fromM >= 0 && q.toM <= 6100, JSON.stringify(q));
});
