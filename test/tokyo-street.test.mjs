import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, statSync } from 'node:fs';
import { planStreet, SETS } from '../js/world/toolbox/city/tokyo-street.js';
import { StreetLight } from '../js/world/toolbox/city/street-light.js';
import { planCity } from '../js/world/toolbox/city/city-blocks.js';

const read = (p) => JSON.parse(readFileSync(new URL(`../${p}`, import.meta.url))), kit = read('models/nippon/tokyo-street.json'), scene = read('routes/scenes/tokyo.json');
// a straight street 400 m north, 7.5 m to each kerb, 4 m pavements
const frameAt = (s) => ({ x: 0, y: 2, z: -s, fx: 0, fz: -1 }), A = { end: 400, step: 10, fr: Array.from({ length: 41 }, (_, i) => ({ ...frameAt(i * 10), s: i * 10 })), profile: () => ({ left: 7.5, right: 7.5, walkL: 4, walkR: 4 }), sites: [{ s: 200, left: 7.5, right: 7.5 }], stubs: [], groundAt: () => 2.25 };
const house = { x: 22, z: -100, r: 14, pts: [[12, -110], [32, -110], [32, -90], [12, -90]], height: 30, near: 12, y: 2.2 };
const plan = (o = {}) => planStreet({ zones: [{ fromM: 0, toM: 400, set: 'shops' }], lamps: [{ fromM: 0, toM: 400, everyM: 30 }], cars: [{ fromM: 0, toM: 400, gapM: 30 }], ...o.cfg }, { A, frameAt, buildings: [house], ...o });

test('every model the plans and the scene ask for is in the kit, and all it holds is sound', () => {
  const ask = new Set([...Object.values(SETS).flatMap((s) => [...s.kerb, ...s.wall].map((q) => q[0])), ...scene.street.items.map((q) => q.asset), ...scene.street.fences.map((q) => q.asset || 'saku'), 'lamp', 'gaslamp', 'signal', 'motobike', 'mon']);
  const all = Object.assign({}, kit.assets, ...(scene.street.kits || []).map((p) => read(p).assets)); for (const n of ask) assert.ok(all[n], n); for (const [n, lods] of Object.entries(kit.assets)) { assert.equal(lods.length, 2, n); for (const L of lods) assert.ok(L.n > 3 && L.n < 65536, n); }
});
test('nothing but cars, cones and signal arms stands in the road; nothing stands in a house', () => {
  for (const q of plan()) { if (['shitsugaiki', 'suiso', 'antena'].includes(q.asset)) continue; const car = ['taxi', 'sedan', 'hatch', 'suv', 'kei', 'truck', 'bus', 'scooter'].includes(q.asset), d = Math.abs(q.x); if (car && d < 7.5) assert.ok(d > 5.4, `${q.asset} ${d}`); else assert.ok(d > 7.5, `${q.asset} ${d}`); assert.ok(!(q.x > 12.2 && q.x < 31.8 && q.z > -109.8 && q.z < -90.2), q.asset); }
});
test('crossings and the race\'s own people are left clear', () => {
  for (const q of plan({ crowd: (s) => s < 100 })) { if (['signal', 'shitsugaiki', 'suiso', 'antena'].includes(q.asset)) continue; if (Math.abs(-q.z - 200) < 2) assert.fail(`${q.asset} on the crossing`); if (-q.z < 98 && q.asset !== 'lamp') assert.ok(Math.abs(q.x) > 10.5, `${q.asset} among the crowd`); }
});
test('light falls where a lamp stands, and not far from it', () => {
  const L = new StreetLight({ x0: -100, z0: -100, x1: 100, z1: 100 }, { cellM: 2 }); L.spot(10, 10, 12, '#ffffff', 1); L.ground(() => 3); L.bake(); assert.ok(L.at(10, 10) > .8); assert.equal(L.at(40, 40), 0); assert.ok(L.at(16, 10) < L.at(10, 10));
});
test('a park\'s houses stay low, and a kept view stays open', () => {
  const index = { xs: Array(41).fill(0), zs: Array.from({ length: 41 }, (_, i) => -i * 10), nearest(x, z, r) { let b = null; for (let i = 0; i < 41; i++) { const d = Math.hypot(x, z + i * 10); if (d < r && (!b || d < b.d)) b = { d, i }; } return b; } }, B = { x: 40, z: -100, r: 14, pts: [[30, -110], [50, -110], [50, -90], [30, -90]], levels: 0, height: 0, kind: 'house', name: '' }, to = (x, z) => ({ x, z });
  const zones = [{ fromM: 0, toM: 400, kind: 'hibiya' }]; assert.ok(planCity([B], index, { zones }, to)[0].H > 30); assert.ok(planCity([B], index, { zones, areas: [{ kind: 'pavilion', maxM: 8, pts: [[20, -130], [60, -130], [60, -70], [20, -70]] }] }, to)[0].H <= 9);
  assert.ok(planCity([B], index, { zones, sights: [{ atM: 100, lat: 900, lon: -100, halfDeg: 2, underDeg: 4 }] }, to)[0].H <= 6);
});
test('the rendered sheets are there and light enough to load', () => { for (const [f, kb] of [['models/nippon/city-rooms.webp', 900], ['models/nippon/city-rooms-low.webp', 300], ['models/nippon/tokyo-street.webp', 300], ['models/nippon/tokyo-street.json', 5600], ['models/nippon/sakura.json', 2500], ['models/nippon/sakura-bloom.webp', 500]]) assert.ok(statSync(new URL(`../${f}`, import.meta.url)).size < kb * 1024, f); });
test('what stands in the street takes its light: every lit material under it is patched, once', async () => {
  const T = await import('../vendor/three.js'), L = new StreetLight({ x0: 0, z0: 0, x1: 9, z1: 9 }), g = new T.Group(), a = new T.MeshStandardMaterial(), b = new T.MeshPhysicalMaterial(); g.add(new T.Mesh(new T.BufferGeometry(), a), new T.Mesh(new T.BufferGeometry(), b)); L.light(g, { pale: .5 }); L.light(g); L.light(new T.MeshStandardMaterial());
  for (const m of [a, b]) { const s = { uniforms: {}, fragmentShader: '#include <common>\n#include <opaque_fragment>' }; m.onBeforeCompile(s); assert.equal(s.fragmentShader.split('slT = slTex').length, 2); assert.ok(s.uniforms.uSlMap); } assert.equal(L.mats.length, 3);
});
