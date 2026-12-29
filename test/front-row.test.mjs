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

// the regions of 22 Dec 2026 have houses of their own instead (models/homes, scene "homes") and no old streets of fronts
const OWN_HOMES = ['canaries', 'vietnam', 'kenya', 'rwanda', 'iceland', 'brazil', 'britain', 'pakistan', 'kyrgyzstan', 'srilanka', 'emirates', 'montenegro', 'egypt', 'mexico'];

test('every country has its sets, every set its kit, every model its three levels of detail', () => {
  const kits = {};
  for (const c of Object.keys(REGIONS).filter((k) => !['usa', 'canada', 'taiwan', 'isleofman', 'default', ...OWN_HOMES].includes(k))) assert.ok(frontSets(c).length, `${c} has a set`);
  for (const [n, m] of Object.entries(FRONT_MODELS)) {
    const f = new URL(`../models/fronts/${m.set}.json`, import.meta.url); assert.ok(existsSync(f), m.set);
    const a = (kits[m.set] ||= JSON.parse(readFileSync(f)).assets);
    for (const k of [n, `${n}-lod1`, `${n}-lod2`]) assert.ok(a[m.mirror ? k.replace(n, m.mirror) : k], k);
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

test('the regions’ animals: every kind named is in the kit, herds stand clear of the road, the houses and the water', async () => {
  const { ANIMALS, animalGeometry } = await import('../js/world/toolbox/life/figures/animals.js');
  const { planHerds, herdsFor } = await import('../js/world/toolbox/life/regional-herds.js');
  for (const c of Object.keys(REGIONS).filter((k) => !['usa', 'taiwan', 'isleofman', 'default'].includes(k))) for (const g of herdsFor(c)) for (const k of g.k) { assert.ok(ANIMALS[k], k); assert.ok(animalGeometry(k).index.count / 3 < 1800, k); }
  const long = { xs: Array.from({ length: 1001 }, (_, i) => i * 10), zs: new Array(1001).fill(0) };
  const ix = { ...long, nearest: (x, z, r) => (Math.abs(z) <= r ? { d: Math.abs(z), i: Math.max(0, Math.min(1000, Math.round(x / 10))) } : null) }, L = { heightAt: () => 5, isWater: (x) => x > 4000 && x < 6000, frameAt: (s) => ({ x: s, y: 5, z: 0, fx: 1, fz: 0 }) };
  const plan = planHerds(L, { total: 10000, dist: long.xs }, ix, { groups: herdsFor('peru'), buildings: [{ x: 1000, z: 20, r: 10 }] });
  assert.ok(plan.length >= 5); for (const g of plan) for (const a of g.list) { assert.ok(Math.abs(a.z) > 8.5); assert.ok(!(a.x > 4000 && a.x < 6000)); assert.ok(Math.hypot(a.x - 1000, a.z - 20) > 20); }
});

test('the road goes on past the end, except where the real one stops', async () => {
  const { roadReallyEnds, planRoadOn } = await import('../js/world/toolbox/roadside/road-on.js');
  assert.ok(roadReallyEnds('angliru-places.bin.gz') && roadReallyEnds('athens-places.bin.gz') && !roadReallyEnds('crownrange-places.bin.gz'));
  const n = 101, dist = Array.from({ length: n }, (_, i) => i * 10), route = { turnS: 1000, turnIdx: 100, total: 2000, dist, ele: new Array(n).fill(20), scene: {} }, L = { heightAt: (x) => 20 + Math.max(0, x - 1000) * .03 };
  const ix = { xs: dist, zs: new Array(n).fill(0), nearest: (x, z, r) => (x > 1000 ? null : Math.abs(z) < r ? { d: Math.abs(z), i: Math.round(x / 10) } : null) };
  const p = planRoadOn(L, route, ix); assert.ok(p.length > 60); assert.ok(p.at(-1).x > 1200);
  for (let i = 1; i < p.length; i++) assert.ok(Math.abs(p[i].y - p[i - 1].y) < .5);
  assert.ok(Math.abs(L.heightAt(1100, 0) - (p.find((q) => q.x >= 1100).y - .14)) < .2, 'the land is level with it');
});

test('a city: towers stretched to the map’s storeys, a wide block in a row, a corner house at a street’s end, a narrow plot', () => {
  const tower = planFrontRow([box(400, 18, 24, 22, { levels: 17, kind: 'commercial' })], index, { sets: ['au', 'sydney'] }).place;
  assert.equal(tower.length, 1); assert.ok(Math.abs(FRONT_MODELS[tower[0].asset].h * tower[0].sy - 17 * 3.4) < 4, 'as high as the map says');
  assert.ok(planFrontRow([box(400, 22, 70, 30, { levels: 12 })], index, { sets: ['au', 'sydney'] }).place.length >= 2, 'a wide one: several');
  const row = Array.from({ length: 10 }, (_, i) => box(200 + i * 16, 13, 16, 15, { levels: 3 })), at = planFrontRow([...row, ...Array.from({ length: 24 }, (_, i) => box(150 + i * 10, 36, 8, 8))], index, { sets: ['au', 'sydney'] }).place;
  const cut = at.filter((p) => FRONT_MODELS[p.asset].corner); assert.ok(cut.length >= 1 && cut.every((p) => p.x < 210 || p.x > 340), 'only the ends are corners');
  for (const p of cut) assert.equal(FRONT_MODELS[p.asset].corner, (p.x < 210) === (-p.fz > 0) ? 'L' : 'R', 'cut on the open side');
  const thin = planFrontRow(Array.from({ length: 6 }, (_, i) => box(200 + i * 4.5, 12, 4.5, 11)), index, { sets: ['jp'] }).place; assert.equal(thin.length, 6);
});

test('street furniture: every region has its own from the kit, on the walks, off the road and the houses, none in a race day’s crowd', async () => {
  const { planFurniture, furnitureSet, crowded } = await import('../js/world/toolbox/roadside/street-furniture.js'), { STREET_MODELS } = await import('../js/world/toolbox/city/street-models.js');
  const kit = JSON.parse(readFileSync(new URL('../models/fronts/street.json', import.meta.url))).assets;
  for (const [n, m] of Object.entries(STREET_MODELS)) { assert.ok(kit[n] && kit[`${n}-lod1`], n); assert.ok(m[4] <= 700 && m[5] <= 260, `${n}: ${m}`); }
  for (const c of Object.keys(REGIONS).filter((k) => !['usa', 'taiwan', 'default', ...OWN_HOMES].includes(k))) for (const [n] of furnitureSet(c)) assert.ok(STREET_MODELS[`sf_${n}`], `${c}: ${n}`);
  const route = { total: 1000, dist: xs.map((x) => x), ele: xs.map(() => 5) }, walks = { built: [new Uint8Array(250).fill(1), new Uint8Array(250).fill(1)], BIN: 4, W: 2.4, fromM: 0, end: 998 };
  const houses = Array.from({ length: 60 }, (_, i) => box(20 + i * 16, 14, 14, 12)), skip = crowded({ crowd: [{ fromM: 400, toM: 600, rows: 2, perM: .5 }] });
  const list = planFurniture({ country: 'australia', andenes: walks, route, index, buildings: houses, skip, heightAt: () => 5 });
  assert.ok(list.length > 40, `${list.length}`); assert.ok(new Set(list.map((p) => p.asset)).size >= 8);
  for (const p of list) { const [, , front] = STREET_MODELS[p.asset]; assert.ok(Math.abs(p.z) - front > 3.7, 'off the road'); assert.ok(p.s < 395 || p.s > 605, 'not in the crowd'); if (p.z > 0) assert.ok(p.z < 8.2, 'before the houses'); }
});
