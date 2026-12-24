// [norway, 17 Dec] The Norway row: its plants, styles and models exist, its kit hangs on real achievements and its tour; the Atlantic Road climbs its
// bent bridge; Trollstigen turns back on itself; Dalsnibba goes from the fjord to 1,465 m with a start halfway; Lofoten is ridden at night.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { PACK_META } from '../js/world/toolbox/packs/meta.js';
import { PACKS } from '../js/world/toolbox/packs/index.js';
import { makeUpstateTrees } from '../js/world/toolbox/vegetation/upstate-trees.js';
import { STYLE_PRESETS } from '../js/world/toolbox/structures/buildings/presets.js';
import { KIT_ITEMS } from '../js/kit/catalog.js';
import { TOURS } from '../js/race/tours.js';
import { countryOf } from '../js/app/place-map.js';

const read = (p) => JSON.parse(readFileSync(new URL(`../${p}`, import.meta.url), 'utf8'));
const IDS = ['atlantic', 'trollstigen', 'dalsnibba', 'lofoten'];
const PARK = Object.fromEntries(read('routes/parks/index.json').map((p) => [p.id, p]));
const points = (id) => [...readFileSync(new URL(`../routes/parks/${id}.gpx`, import.meta.url), 'utf8').matchAll(/lat="([\d.-]+)" lon="([\d.-]+)"><ele>([\d.-]+)/g)].map((m) => m.slice(1, 4).map(Number));

test('every planted species, building style and placed model exists', () => {
  const known = new Set(Object.values(PACK_META).flatMap((m) => Object.keys(m.variants || {})));
  for (const id of IDS) {
    const s = read(`routes/scenes/${id}.json`), z = s.vegetation.zones, models = new Set(s.kits.flatMap((k) => Object.keys(read(k.file || k).assets)));
    for (const m of [...z.bands.flatMap((b) => [b.mix, b.sunny, b.shady, b.wet]), z.town, z.broadleaf, z.conifer].filter(Boolean)) for (const k of Object.keys(m)) assert.ok(known.has(k), `${id}: ${k}`);
    for (const st of s.buildingKit.styles) assert.ok(STYLE_PRESETS[st.preset], `${id}: ${st.preset}`);
    for (const p of s.place) assert.ok(models.has(p.asset), `${id}: ${p.asset}`);
  }
});

test('the pack builds every model it lists, and its trees are its own', () => {
  const g = PACKS.norge.make({}); for (const k of Object.values(PACK_META.norge.models).flat()) assert.ok(g[k], k);
  const want = new Set(Object.values(read('routes/scenes/trollstigen.json').suite.trees));
  const sp = makeUpstateTrees({ norge: true, only: want }).species; for (const k of want) assert.ok(sp[k], k);
  const others = makeUpstateTrees({ desert: true, andes: true, italia: true, japan: true, aotearoa: true, only: want }).species; assert.deepEqual(Object.keys(others), [], 'no other kit answers to their names');
});

test('the kit hangs on achievements and a tour that exist', () => {
  const ach = new Set([...IDS.flatMap((id) => read(`routes/cities/${id}-achievements.json`).achievements.map((a) => a.id)), ...read('routes/general-achievements.json').achievements.map((a) => a.id)]);
  const mine = KIT_ITEMS.flatMap((i) => i.unlock.map((u) => [i.id, u])).filter(([, u]) => u.type === 'achievement' && u.ids.some((a) => IDS.some((id) => a.startsWith(`${id}-`)) || a === 'general-region-no'));
  assert.ok(mine.length >= 12, String(mine.length));
  for (const [id, u] of mine) for (const a of u.ids) assert.ok(ach.has(a), `${id}: ${a}`);
  assert.deepEqual(TOURS.find((t) => t.id === 'tour-of-the-fjords').stages.map((s) => s.item), IDS.map((id) => `builtin-park-${id}`));
  for (const id of IDS) assert.equal(countryOf(PARK[id].park), 'Norway');
});

test('the Atlantic Road: up and over Storseisundet (28 m since 23 Dec 2026, his choice), the sea under every bridge, a finish by the water', () => {
  const s = read('routes/scenes/atlantic.json'), e = points('atlantic').map((p) => p[2]), b = s.bridges.find((x) => x.style === 'haunch');
  const top = Math.max(...e.slice(b.fromM / 10 | 0, b.toM / 10 | 0)); assert.ok(top > 26 && top < 30, String(top)); assert.equal(s.bridges.length, 5); assert.ok(b.piers.every((m) => m > b.fromM && m < b.toM)); assert.ok(e.at(-1) < 5);
});

test('Trollstigen: eight named bends that turn back on themselves', () => {
  const P = points('trollstigen'), brg = (i, j) => Math.atan2((P[j][1] - P[i][1]) * Math.cos(P[i][0] * Math.PI / 180), P[j][0] - P[i][0]) * 180 / Math.PI; let n = 0;
  for (const m of [14980, 15270, 15780, 16010, 16650, 17010, 17430, 18180]) { const i = m / 10; let t = 0; for (let k = -6; k <= 6; k++) { const d = Math.abs(((brg(i + k - 8, i + k - 4) - brg(i + k + 4, i + k + 8) + 540) % 360) - 180); t = Math.max(t, d); } if (t > 110) n++; }
  assert.ok(n >= 7, `${n} hairpins`); assert.ok(P.at(-1)[2] > 685);
});

test('Dalsnibba: from the fjord to the summit, and a start at the upper half', () => {
  const e = points('dalsnibba').map((p) => p[2]); assert.ok(e[0] < 12 && e.at(-1) > 1455 && e.at(-1) < 1485);
  const poi = read('routes/catalog.json').find((r) => r.id === 'dalsnibba').routing.pois; assert.ok(poi['The upper half']);
  const P = points('dalsnibba'), [la, lo] = poi['The upper half'], i = P.reduce((b, p, k) => (Math.hypot(p[0] - la, (p[1] - lo) * .47) < Math.hypot(P[b][0] - la, (P[b][1] - lo) * .47) ? k : b), 0); assert.ok(i > 900 && i < 1100, String(i * 10));
});

test('Lofoten: night, northern lights, a moonlight of its own, and no crowd in the galleries', () => {
  const s = read('routes/scenes/lofoten.json'); assert.equal(s.timeOfDay, 'night'); assert.ok(s.aurora); assert.ok(s.lighting.night.hemiI > .6);
  assert.equal(s.mountainRoad.tunnels.length, 4); for (const t of s.mountainRoad.tunnels) { assert.ok(t.windows); assert.ok(s.raceDay.noCrowd.some(([a, b]) => a < t.fromM && b > t.toM)); }
});
