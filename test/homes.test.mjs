// The free-standing houses (js/world/toolbox/city/homes.js): opt-in, off the road, out of each other, every model at three levels of detail.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { planHomes, HOME_SETS, homeModels, touch, setKits, setKeys, homeSet } from '../js/world/toolbox/city/homes.js';
import { HOME_MODELS } from '../js/world/toolbox/city/home-models.js';
const xs = Array.from({ length: 401 }, (_, i) => i * 2), zs = xs.map(() => 0), index = { xs, zs, nearest(x, z, r) { const i = Math.max(0, Math.min(400, Math.round(x / 2))), d = Math.hypot(xs[i] - x, z); return d <= r ? { d, i } : null; } };
const env = { frameAt: (s) => ({ x: s, y: 0, z: 0, fx: 1, fz: 0 }), index, dist: xs }, rect = (h) => ({ x: h.x - h.fx * h.d / 2, z: h.z - h.fz * h.d / 2, ux: -h.fz, uz: h.fx, w: h.w, d: h.d });
const box = (x, z, w, d, more = {}) => ({ x, z, s: x, r: Math.hypot(w, d) / 2, pts: [[x - w / 2, z - d / 2], [x + w / 2, z - d / 2], [x + w / 2, z + d / 2], [x - w / 2, z + d / 2]], levels: 0, kind: 'house', height: 0, name: '', ...more });

// ([route QC, 20 Dec 2026] far level 1000 → 1100 for a house: its roof keeps its edges and ridge at every level, so it has no slot open to the sky)
test('every set: its kit on disk, three levels, within the budget; the list is the kit\'s', () => {
  for (const S of Object.values(HOME_SETS)) {
    const a = Object.assign({}, ...setKits(S).map((k) => JSON.parse(readFileSync(new URL(`../${k}`, import.meta.url))).assets)); assert.deepEqual(Object.keys(a).sort(), homeModels(setKeys(S)).map((m) => m.name).sort());
    for (const [n, m] of Object.entries(a)) { assert.equal(m.lods.length, 3); assert.deepEqual(m.triangles, HOME_MODELS[n].tri, n); assert.ok(m.triangles[0] <= (m.cls === 'centre' ? 15000 : 12500) && m.triangles[2] <= (m.cls === 'centre' ? 1800 : 1100) && m.triangles[2] <= m.triangles[0], `${n}: ${m.triangles}`); }
    for (const c of ['house', 'out', 'centre']) assert.ok(homeModels(S.key, c).length, `${S.key} ${c}`);
    for (const f of S.farm || []) assert.ok(HOME_MODELS[f], f);
  }
});
test('a route with houses takes a set that exists (run 2: switched on route by route, tools/finish.py HOMES)', () => {
  for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url))) if (f.endsWith('.json')) { const h = JSON.parse(readFileSync(new URL(`../routes/scenes/${f}`, import.meta.url))).homes; if (h) assert.doesNotThrow(() => homeSet(h), f); }
});
test('a village: the middle is there, all off the road and out of each other, the same every time', () => {
  const cfg = { set: 'patagonia', villages: [{ fromM: 100, toM: 600, centre: homeModels('pt', 'centre').map((m) => m.name) }] }, p = planHomes(cfg, env); assert.ok(p.houses.length > 40); assert.deepEqual(p.missed, []);
  for (const h of p.houses) { const r = rect(h); assert.ok(Math.abs(r.z) - (Math.abs(r.ux) * r.d + Math.abs(r.uz) * r.w) / 2 > 4, `${h.asset} off the road`); }
  for (let i = 0; i < p.houses.length; i++) for (let j = 0; j < i; j++) assert.ok(!touch(rect(p.houses[i]), rect(p.houses[j])), `${p.houses[i].asset} in ${p.houses[j].asset}`);
  assert.deepEqual(planHomes(cfg, env).houses, p.houses); assert.ok(new Set(p.houses.map((h) => h.asset)).size >= 12);
});
test('the map\'s buildings: a house, a shed too small for one and a plan with a wing all find a model; a church stays', () => {
  const L = { ...box(300, -18, 13, 11), pts: [[293.5, -23.5], [306.5, -23.5], [306.5, -17], [299, -17], [299, -12.5], [293.5, -12.5]] }, list = [box(100, 14, 9, 9), box(200, 12, 3.2, 2.8, { kind: 'shed' }), L, box(400, 16, 8, 14, { kind: 'church' })], p = planHomes({ set: 'patagonia', map: true, yards: false }, { ...env, buildings: list });
  assert.equal(p.keep.length, 1); assert.equal(p.keep[0].kind, 'church'); assert.equal(p.houses.length, 3); assert.ok(p.houses.some((h) => h.cls === 'out'));
});
test('a model nobody made is reported, not thrown', () => { assert.equal(planHomes({ set: 'patagonia', place: [{ asset: 'pt_nada', atM: 50 }] }, env).missed.length, 1); });
test('fields: farm pieces in rows off the road; every role a yard asks for has a piece', () => {
  const p = planHomes({ set: 'patagonia', fields: [{ fromM: 100, toM: 400, side: 'left', offM: [8, 40], asset: ['fm_vigna'] }] }, env); assert.ok(p.things.length > 30); assert.ok(p.things.every((t) => t.z < -8));
  for (const r of ['fence', 'gate', 'wall', 'drive', 'garage', 'woodshed', 'shed', 'greenhouse', 'wood', 'washing', 'bottles', 'flowers']) assert.ok(Object.values(HOME_MODELS).some((m) => m.role === r && ['pt', 'yd'].includes(m.set)), r);
});
test('every region: a village with its middle and fields of its own farm, nothing missing, nothing on the road', () => {
  for (const [name, S] of Object.entries(HOME_SETS)) {
    const centre = homeModels(S.key, 'centre').map((m) => m.name), p = planHomes({ set: name, villages: [{ fromM: 100, toM: 500, centre }], fields: [{ fromM: 520, toM: 760, side: 'left' }, { fromM: 520, toM: 760, side: 'right' }] }, env);
    assert.deepEqual(p.missed, [], name); assert.ok(p.houses.length > 20, `${name}: ${p.houses.length} houses`); assert.ok(p.things.filter((t) => HOME_MODELS[t.asset].cls === 'farm').length > 10, `${name}: fields`);
    assert.ok(S.native?.length, `${name}: where it belongs`); assert.ok(S.walls?.length && S.trims?.length, `${name}: colours`);
  }
});
