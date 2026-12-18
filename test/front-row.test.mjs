// The front row (js/world/toolbox/roadside/front-row.js): the regions' own houses in the place of the map's buildings nearest the road.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
import { planFrontRow, boxOf, frontSets, frontWithout } from '../js/world/toolbox/roadside/front-row.js';
import { FRONT_MODELS } from '../js/world/toolbox/city/front-models.js';
import { REGIONS } from '../js/world/toolbox/region.js';

// a straight road along x, a point every 10 m, answering like the route index
const xs = Array.from({ length: 101 }, (_, i) => i * 10), zs = xs.map(() => 0);
const index = { xs, zs, nearest(x, z, r) { let b = null; for (let i = 0; i < xs.length; i++) { const d = Math.hypot(xs[i] - x, z); if (d <= r && (!b || d < b.d)) b = { d, i }; } return b; } };
const box = (x, z, w, d, more = {}) => ({ x, z, s: x, r: Math.hypot(w, d) / 2, pts: [[x - w / 2, z - d / 2], [x + w / 2, z - d / 2], [x + w / 2, z + d / 2], [x - w / 2, z + d / 2]], levels: 0, kind: 'house', height: 0, name: '', ...more });

test('every country has its sets, every set its kit, every model its three levels of detail', () => {
  const kits = {};
  for (const c of Object.keys(REGIONS).filter((k) => k !== 'usa' && k !== 'default')) assert.ok(frontSets(c).length, `${c} has a set`);
  for (const [n, m] of Object.entries(FRONT_MODELS)) {
    const f = new URL(`../models/fronts/${m.set}.json`, import.meta.url); assert.ok(existsSync(f), m.set);
    const a = (kits[m.set] ||= JSON.parse(readFileSync(f)).assets);
    for (const k of [n, `${n}-lod1`, `${n}-lod2`]) assert.ok(a[k], k);
    assert.ok(m.tri[0] <= 13000 && m.tri[1] <= 2600 && m.tri[2] <= 400, `${n}: ${m.tri}`);
  }
});

test('a house near the road becomes a model that faces it; a church, a far house and one on the road stay', () => {
  const list = [box(200, 14, 11, 9), box(300, -14, 11, 9), box(400, 60, 11, 9), box(500, 14, 11, 9, { kind: 'church' })];
  const { keep, place } = planFrontRow(list, index, { sets: ['it'] });
  assert.equal(place.length, 2); assert.equal(keep.length, 2);
  for (const p of place) {
    assert.ok(Math.sign(p.fz) === -Math.sign(p.z), 'its front to the road');
    assert.ok(Math.abs(-Math.cos(p.rot) - p.fz) < 1e-6 && Math.abs(-Math.sin(p.rot) - p.fx) < 1e-6, 'turned that way');
    assert.ok(p.sx > .7 && p.sx < 1.35, 'stretched little'); assert.ok(Math.abs(p.z) - p.d / 2 > 3.5 + 1.2, 'off the road');
  }
  assert.deepEqual(planFrontRow(list, index, { sets: ['it'] }).place, place, 'the same every time');
});

test('a long building becomes a row of houses made to stand wall to wall; nothing known of it: no tower', () => {
  const { place } = planFrontRow([box(400, 16, 48, 10)], index, { sets: ['it'] });
  assert.ok(place.length >= 3); assert.ok(place.every((p) => FRONT_MODELS[p.asset].row));
  const jp = planFrontRow(Array.from({ length: 40 }, (_, i) => box(100 + i * 12, 14, 10, 11)), index, { sets: ['jp'] }).place;
  assert.ok(jp.length > 20 && jp.every((p) => FRONT_MODELS[p.asset].floors <= 4));
});

test('the map’s storeys and a town’s own heights are kept; a route can leave models out', () => {
  const t = planFrontRow([box(400, 16, 16, 14, { levels: 4 })], index, { sets: ['au'] }).place; assert.ok(t.length && t.every((p) => Math.abs(FRONT_MODELS[p.asset].floors - 4) <= 1.5));
  assert.equal(planFrontRow([box(400, 16, 16, 14, { levels: 14 })], index, { sets: ['au'] }).place.length, 0);
  const w = frontWithout('lavaux-places.bin.gz'); assert.ok(w.test('fr_al_chalet') && !w.test('fr_al_vigneron'));
  assert.ok(boxOf([[0, 0], [10, 0], [10, 5], [0, 5]]).fill > .99);
});
