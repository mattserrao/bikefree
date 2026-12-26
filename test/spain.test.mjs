// [spain, 16 Dec] The Spain row: its plants exist, its kit hangs on real achievements and its tour; Sa Calobra keeps its knot, the
// road passing well over itself; the Angliru keeps its real gradients; Madrid is a lap, raced four times.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { PACK_META } from '../js/world/toolbox/packs/meta.js';
import { STYLE_PRESETS } from '../js/world/toolbox/structures/buildings/presets.js';
import { KIT_ITEMS } from '../js/kit/catalog.js';
import { TOURS } from '../js/race/tours.js';
import { countryOf } from '../js/app/place-map.js';

const read = (p) => JSON.parse(readFileSync(new URL(`../${p}`, import.meta.url), 'utf8'));
const IDS = ['jaizkibel', 'sacalobra', 'angliru', 'madrid'];
const PARK = Object.fromEntries(read('routes/parks/index.json').map((p) => [p.id, p]));
const points = (id) => [...readFileSync(new URL(`../routes/parks/${id}.gpx`, import.meta.url), 'utf8').matchAll(/lat="([\d.-]+)" lon="([\d.-]+)"><ele>([\d.-]+)/g)].map((m) => m.slice(1, 4).map(Number));

test('every planted species and building style exists', () => {
  const known = new Set(Object.values(PACK_META).flatMap((m) => Object.keys(m.variants || {})));
  for (const id of IDS) {
    const s = read(`routes/scenes/${id}.json`), z = s.vegetation.zones;
    for (const m of [...z.bands.flatMap((b) => [b.mix, b.sunny, b.shady, b.wet]), z.town, z.broadleaf, z.conifer].filter(Boolean)) for (const k of Object.keys(m)) assert.ok(known.has(k), `${id}: ${k}`);
    for (const st of (s.buildingKit?.styles || [])) assert.ok(STYLE_PRESETS[st.preset], `${id}: ${st.preset}`);
  }
});

test('the kit hangs on achievements and a tour that exist', () => {
  const ach = new Set([...IDS.flatMap((id) => [...read(`routes/cities/${id}-achievements.json`).achievements, ...(read(`routes/cities/${id}-achievements.json`).retired || [])].map((a) => a.id)), ...read('routes/general-achievements.json').achievements.map((a) => a.id)]);
  const mine = KIT_ITEMS.flatMap((i) => i.unlock.map((u) => [i.id, u])).filter(([, u]) => u.type === 'achievement' && u.ids.some((a) => IDS.some((id) => a.startsWith(`${id}-`)) || a === 'general-region-es'));
  assert.ok(mine.length >= 12);
  for (const [id, u] of mine) for (const a of u.ids) assert.ok(ach.has(a), `${id}: ${a}`);
  assert.deepEqual(TOURS.find((t) => t.id === 'vuelta-cuatro-vientos').stages.map((s) => s.item), IDS.filter((id) => id !== 'jaizkibel').map((id) => `builtin-park-${id}`));
  for (const id of IDS) assert.equal(countryOf(PARK[id].park), 'Spain');
});

test('Sa Calobra keeps the knot: the road crosses over itself with room for a rider under the arch', () => {
  const P = points('sacalobra'), k = Math.cos(39.83 * Math.PI / 180), X = P.map(([la, lo]) => [lo * k * 111320, la * 111320]), hits = [];
  for (let i = 0; i < X.length - 1; i++) for (let j = i + 5; j < X.length - 1; j++) {
    const [[a, b], [c, d], [e, f], [g, h]] = [X[i], X[i + 1], X[j], X[j + 1]], D = (c - a) * (h - f) - (d - b) * (g - e); if (!D) continue;
    const t = ((e - a) * (h - f) - (f - b) * (g - e)) / D, u = ((e - a) * (d - b) - (f - b) * (c - a)) / D;
    if (t >= 0 && t < 1 && u >= 0 && u < 1) hits.push([i, j]);
  }
  assert.equal(hits.length, 1);
  const [[i, j]] = hits; assert.ok(P[j][2] - P[i][2] > 7.5, `${P[j][2] - P[i][2]} m between the two`);
  // (metres as ridden, not the point's number times ten: by that count the bridge stood 48 m down the road from its own arch)
  let m = 0; for (let n = 1; n <= j; n++) m += Math.hypot(X[n][0] - X[n - 1][0], X[n][1] - X[n - 1][1]);
  const br = read('routes/scenes/sacalobra.json').bridges[0]; assert.ok(br.fromM < m && br.toM > m, `${m} m`);
});

test('the Angliru is the real one: over 22 % on the Cueña les Cabres, 13 % over the last six kilometres to the top', () => {
  const e = points('angliru').map((p) => p[2]), top = e.indexOf(Math.max(...e));
  const worst = Math.max(...e.slice(1000, 1080).map((v, i) => e[1000 + i + 10] - v));
  assert.ok(worst > 22 && worst < 24.6, `${worst} %`);
  const last = (e[1229] - e[629]) / 60; assert.ok(last > 12 && last < 14.5, `${last} %`);
  assert.ok(top > 1150);
});

test('Madrid: a closed lap, ridden as laps, four in a race and in the tour', () => {
  assert.equal(PARK.madrid.lapLoop, true); assert.equal(PARK.madrid.raceLaps, 4);
  const st = TOURS.find((t) => t.id === 'vuelta-cuatro-vientos').stages[2]; assert.equal(st.laps, 4);
  const P = points('madrid'), km = P.length / 100; assert.ok(km > 5.8 && km < 6.4);
  assert.ok(Math.abs(P[0][2] - P.at(-1)[2]) < 1);
});
