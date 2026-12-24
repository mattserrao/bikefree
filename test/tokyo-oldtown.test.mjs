// Tokyo's old town on festival night, the bamboo grove and the clock gate: a lane closed on both sides, nothing standing in the road, lanterns let go in time. [tokyo, round 2, 24 Dec 2026]
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { planSkyLanterns } from '../js/world/toolbox/effects/sky-lanterns.js';

const read = (p) => JSON.parse(readFileSync(new URL(`../${p}`, import.meta.url))), scene = read('routes/scenes/tokyo.json'), kit = read('models/tokyo/oldtown.json');

test('every thing of the old town has its model, and every house stands beside the lane', () => {
  const own = scene.street.items.filter((q) => /^(ot_|tk_clockgate)/.test(q.asset)); assert.ok(own.length > 700, String(own.length)); for (const q of own) assert.ok(kit.assets[q.asset], q.asset);
  assert.ok(own.filter((q) => /^ot_h/.test(q.asset)).length > 150); assert.equal(own.filter((q) => q.asset === 'ot_pagoda').length, 1); assert.equal(own.filter((q) => q.asset === 'tk_clockgate').length, 1);
});
test('the lane is narrow and laid in stone, without a car', () => {
  const at = (m) => scene.avenue.stretches.find((q) => m >= q.fromM && m < q.toM); assert.equal(at(1800).left, 3.6); assert.equal(at(6250).right, 3.6); assert.ok(scene.road.zones.some((q) => q.surface === 'cobble' && q.fromM === 1500 && q.toM === 2215));
  for (const q of scene.street.cars) assert.ok(q.toM <= 1500 || q.fromM >= 2215, `${q.fromM}`); for (const c of scene.avenue.crossings) assert.ok(c < 1500 || c > 2215, String(c));
});
test('sky lanterns: as many as asked, half on Light, each inside its place, let go one after another', () => {
  const cfg = { count: 200, areas: [{ x: 10, z: 20, r: 5 }] }, L = planSkyLanterns(cfg); assert.equal(L.length, 200); assert.equal(planSkyLanterns(cfg, true).length, 100);
  for (const [x, z, t, k] of L) { assert.ok(Math.hypot(x - 10, z - 20) <= 5.001); assert.ok(t >= 0 && t <= 1.001 && k > .7 && k < 1.3); } assert.ok(L[0][2] < L[199][2]);
});
