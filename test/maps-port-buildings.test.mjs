// [maps port, 11 Dec] The Long Valley variety and roadside ported to the other maps: the building styles' new keys reach
// the plans (recipe storeyStep, the house engine's floorHJitter), the neighbourhood and village styles exist, and the
// graph roadside planner finds climbs, village crossings and trail posts.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { planBuildings } from '../js/world/toolbox/structures/buildings/recipe.js';
import { STYLE_PRESETS, resolveStyle } from '../js/world/toolbox/structures/buildings/presets.js';
import { planHouse } from '../js/world/toolbox/structures/houses/house-plan.js';
import { chainEdges, planClimbs, planClimbSigns, planVillageSigns, planTrailMiles } from '../js/world/toolbox/roadside/graph-roadside.js';

// a straight street along x with a row of 12 attached footprints on its north side
function row(n = 12, w = 5.2, d = 11) {
  const buildings = [];
  for (let i = 0; i < n; i++) {
    const x0 = i * w, z0 = 6;
    const pts = [[x0, z0], [x0 + w, z0], [x0 + w, z0 + d], [x0, z0 + d]];
    buildings.push({ x: x0 + w / 2, z: z0 + d / 2, pts, r: Math.hypot(w, d) / 2, s: x0, kind: 'rowhouse', levels: 0, height: 10, key: i });
  }
  return buildings;
}
const index = (() => { const xs = [], zs = []; for (let x = -20; x <= 120; x += 2) { xs.push(x); zs.push(0); } return { xs, zs, nearest(x, z, r) { let best = null; xs.forEach((px, i) => { const d = Math.hypot(px - x, zs[i] - z); if (d < r && (!best || d < best.d)) best = { i, d }; }); return best; } }; })();

test('PGH row houses: storey heights and storey counts step along a row (floorHJitter, storeyStep)', () => {
  const plan = planBuildings({ buildings: row(24) }, { seed: 3 }, index, { styles: [{ preset: 'pittsburgh-rowhouse' }] });
  const B = plan.buildings;
  assert.ok(B.length >= 20);
  const eaves = new Set(B.map((R) => (R.floors * R.floorH).toFixed(2)));
  assert.ok(eaves.size >= 8, `eave heights vary (${eaves.size} distinct)`);
  assert.ok(new Set(B.map((R) => R.floors)).size >= 2, 'storey counts vary');
  assert.ok(B.every((R) => R.floors <= 4));
});

test('PGH neighbourhood styles and the upstate / Alpine variety keys are set', () => {
  for (const k of ['pgh-southside', 'pgh-lawrenceville', 'pgh-warstreets', 'pgh-polishhill', 'pgh-mtwashington']) {
    const st = resolveStyle({ preset: k });
    assert.ok(st.schemes.length >= 6 && st.floorHJitter > 0, k);
  }
  assert.ok(STYLE_PRESETS['pittsburgh-rowhouse'].walls.ashlar > 0, 'formstone');
  for (const k of ['cny-village', 'cny-suburban', 'cny-farmhouse', 'provence', 'dauphine', 'ski-resort']) assert.ok(STYLE_PRESETS[k].floorHJitter > 0, k);
  assert.ok(STYLE_PRESETS['cny-village'].greekWhite < .65);
  // Long Valley's own presets are untouched by the port (still its own jitter)
  assert.equal(STYLE_PRESETS['kerbrume-town'].floorHJitter, .08);
});

test('the house engine takes a style\'s floorHJitter (CNY, SKAN): storey heights differ house to house', () => {
  const style = resolveStyle({ preset: 'cny-village' });
  const fh = new Set();
  for (let k = 0; k < 30; k++) {
    const R = { kind: 'village-house', archetype: 'cottage', seed: (k * .6180339) % 1, front: 0, style, rects: [{ cx: 0, cz: 0, ux: 1, uz: 0, vx: 0, vz: 1, hu: 6, hv: 4.5 }] };
    const P = planHouse(R);
    if (P) fh.add(P.vols[0].fh.toFixed(3));
  }
  assert.ok(fh.size >= 15, `storey heights vary (${fh.size})`);
  // no jitter, no change (a style without the key)
  const R0 = { kind: 'village-house', archetype: 'cottage', seed: .3, front: 0, style: { ...style, floorHJitter: 0 }, rects: [{ cx: 0, cz: 0, ux: 1, uz: 0, vx: 0, vz: 1, hu: 6, hv: 4.5 }] };
  assert.equal(planHouse(R0).fhK, undefined);
});

// a synthetic graph: a 2 km hill road in three edges (90 m up), a main road through a village circle, a trail
function edge(id, from, to, name, kind, pts) { return { id, from, to, name, kind, n: pts.length - 1, x: pts.map((p) => p[0]), z: pts.map((p) => p[1]), ele: pts.map((p) => p[2]) }; }
const line = (x0, x1, y0, y1, z = 0) => { const n = Math.round(Math.abs(x1 - x0) / 10), o = []; for (let i = 0; i <= n; i++) o.push([x0 + (x1 - x0) * i / n, z, y0 + (y1 - y0) * i / n]); return o; };
const G = [
  edge('e1', 'a', 'b', 'Devoe Road', 'residential', line(0, 700, 100, 130)),
  edge('e2', 'b', 'c', 'Devoe Road', 'residential', line(700, 1400, 130, 165)),
  edge('e3', 'd', 'c', 'Devoe Road', 'residential', line(2000, 1400, 190, 165)),   // (drawn the other way)
  edge('e4', 'p', 'q', 'Genesee Street', 'primary', line(-3000, 3000, 120, 120, 500)),
  edge('e5', 'r', 's', 'Erie Canalway Trail', 'path', line(-2000, 2000, 120, 120, 900)),
];

test('roadside: named ways chain end to end, the climb is found and signed down from its top', () => {
  const chains = chainEdges(G);
  const devoe = chains.find((c) => c.name === 'Devoe Road');
  assert.ok(devoe && devoe.pts.length > 190, 'the three edges in one chain');
  const climbs = planClimbs(chains, { minGainM: 40, minGrade: 4, minLenM: 600 });
  assert.equal(climbs.length, 1);
  assert.ok(Math.abs(climbs[0].gainM - 90) < 8 && climbs[0].lenM > 1800);
  const signs = planClimbSigns(climbs, { everyM: 804.67, units: 'mi' });
  assert.equal(signs.length, 2);
  assert.equal(signs[0].face[0], 'DEVOE ROAD');
  assert.equal(signs[0].face[1], 'Summit ½ mi');
  assert.match(signs[0].face[2], /^Next ½ mi \d+%$/);
  assert.ok(signs[0].tx > 0.9, 'facing the riders going up (+x)');
});

test('roadside: village entry signs where a main road enters the circle, trail posts every half mile', () => {
  const v = planVillageSigns(G, [{ name: 'Camillus', x: 0, z: 500, r: 700, inc: '1852' }]);
  assert.equal(v.length, 2, 'both ends of Genesee Street');
  assert.deepEqual(v[0].face, ['VILLAGE OF', 'CAMILLUS', 'INC. 1852']);
  assert.ok(v.some((s) => s.tx > 0) && v.some((s) => s.tx < 0), 'each facing the traffic coming in');
  const t = planTrailMiles(G, { match: 'Trail', everyM: 804.67 });
  assert.equal(t.length, 4);
  assert.deepEqual(t[1].face, ['MILE', '1']);
});

test('map configs: the port\'s profile keys are in both the source and the built map', () => {
  for (const [m, keys] of Object.entries({ pgh: ['buildingStyles', 'kindColors', 'blockFlat', 'roadside'], skan: ['farmBarns', 'shopLabels', 'roadside', 'kindColors'], cny: ['roadside', 'poleStep'] })) {
    const src = JSON.parse(readFileSync(new URL(`../tools/city/${m}.json`, import.meta.url))).profile, built = JSON.parse(readFileSync(new URL(`../routes/cities/${m}.json`, import.meta.url))).profile;
    for (const k of keys) { assert.ok(k in src, `${m} source: ${k}`); assert.deepEqual(built[k], src[k], `${m}: ${k}`); }
  }
  const skan = JSON.parse(readFileSync(new URL('../routes/cities/skan.json', import.meta.url)));
  assert.ok(!('buildingStyles' in skan.profile), 'SKAN: no stale Pittsburgh styles');
  assert.ok(!skan.edges.some((e) => e.name === 'Street'), 'SKAN: no edge named just "Street"');
});
