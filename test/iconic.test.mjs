// [iconic, 17 Dec] The World Classics: their plants, styles and models exist, their kit hangs on real achievements and its tour, every distance in a scene is a
// metre of its road, the Stelvio has its 48 stones at its 48 bends, and the cloud lies under the roads that ride over it.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { PACK_META } from '../js/world/toolbox/packs/meta.js';
import { PACKS } from '../js/world/toolbox/packs/index.js';
import { STYLE_PRESETS } from '../js/world/toolbox/structures/buildings/presets.js';
import { KIT_ITEMS } from '../js/kit/catalog.js';
import { TOURS } from '../js/race/tours.js';
import { countryOf } from '../js/app/place-map.js';

const read = (p) => JSON.parse(readFileSync(new URL(`../${p}`, import.meta.url), 'utf8'));
const IDS = ['stelvio', 'haleakala', 'wuling', 'snaefell'];
const PARK = Object.fromEntries(read('routes/parks/index.json').map((p) => [p.id, p]));
const points = (id) => [...readFileSync(new URL(`../routes/parks/${id}.gpx`, import.meta.url), 'utf8').matchAll(/lat="([\d.-]+)" lon="([\d.-]+)"><ele>([\d.-]+)/g)].map((m) => m.slice(1, 4).map(Number));
const lengthM = (L) => { const k = Math.cos(L[0][0] * Math.PI / 180); let s = 0; for (let i = 1; i < L.length; i++) s += Math.hypot(L[i][0] - L[i - 1][0], (L[i][1] - L[i - 1][1]) * k) * 111195; return s; };

test('every planted species, building style and placed model exists', () => {
  const known = new Set(Object.values(PACK_META).flatMap((m) => Object.keys(m.variants || {}))), parts = new Set(Object.values(PACK_META).flatMap((m) => Object.values(m.models).flat()));
  for (const id of IDS) {
    const s = read(`routes/scenes/${id}.json`), z = s.vegetation.zones, models = new Set(s.kits.flatMap((k) => Object.keys(read(k.file || k).assets)));
    for (const m of [...z.bands.flatMap((b) => [b.mix, b.sunny, b.shady, b.wet]), z.town, z.broadleaf, z.conifer].filter(Boolean)) for (const k of Object.keys(m)) assert.ok(known.has(k), `${id}: ${k}`);
    for (const k of [...s.vegetation.cover, ...(s.vegetation.coverBands || []).flatMap((b) => b.cover)]) assert.ok(k === 'grass' || parts.has(k), `${id}: ${k}`);
    for (const st of s.buildingKit.styles) assert.ok(STYLE_PRESETS[st.preset], `${id}: ${st.preset}`);
    for (const p of s.place) assert.ok(models.has(p.asset), `${id}: ${p.asset}`);
  }
});

test('the three small packs build every model they list', () => {
  for (const p of ['pacific', 'formosa', 'manx']) { const g = PACKS[p].make({}); for (const k of Object.values(PACK_META[p].models).flat()) assert.ok(g[k]?.attributes.position.count, `${p}: ${k}`); }
});

test('the kit hangs on achievements and a tour that exist', () => {
  const ach = new Set([...IDS.flatMap((id) => read(`routes/cities/${id}-achievements.json`).achievements.map((a) => a.id)), ...read('routes/general-achievements.json').achievements.map((a) => a.id)]);
  const mine = KIT_ITEMS.flatMap((i) => i.unlock.map((u) => [i.id, u])).filter(([, u]) => u.type === 'achievement' && u.ids.some((a) => IDS.some((id) => a.startsWith(`${id}-`)) || a === 'general-region-wc'));
  assert.ok(mine.length >= 12, String(mine.length));
  for (const [id, u] of mine) for (const a of u.ids) assert.ok(ach.has(a), `${id}: ${a}`);
  assert.deepEqual(TOURS.find((t) => t.id === 'tour-world-classics').stages.map((s) => s.item).sort(), IDS.map((id) => `builtin-park-${id}`).sort());
  assert.deepEqual(IDS.map((id) => countryOf(PARK[id].park)), ['Italy', 'Hawaii', 'Taiwan', 'Isle of Man']);
});

test('every distance in a scene is a metre of its road, and the race ends 60 m before the road does', () => {
  for (const id of IDS) { const s = read(`routes/scenes/${id}.json`), m = lengthM(points(id)); assert.ok(Math.abs(m - 60 - s.raceDay.finishM) < 12, `${id}: ${s.raceDay.finishM} of ${m}`); for (const p of [...s.place, ...s.boards]) if (p.atM != null) assert.ok(p.atM <= m + 2, `${id}: ${p.asset || p.title} at ${p.atM}`); }
});

test('the Stelvio: 48 stones, each at a bend; its easing is capped so it loads', () => {
  const s = read('routes/scenes/stelvio.json'), L = points('stelvio'), k = Math.cos(46.5 * Math.PI / 180), S = s.roadKit.items.filter((p) => /^sv_nr\d\d$/.test(p.asset)).sort((a, b) => a.atM - b.atM); assert.deepEqual(S.map((p) => +p.asset.slice(5)), Array.from({ length: 48 }, (_, i) => 48 - i)); assert.ok(s.roadAlign.turns.maxSteps <= 5000);
  const t = [0]; for (let i = 1; i < L.length; i++) t.push(t[i - 1] + Math.hypot(L[i][0] - L[i - 1][0], (L[i][1] - L[i - 1][1]) * k) * 111195);
  const at = (m) => Math.max(0, Math.min(L.length - 1, t.findIndex((v) => v >= m))), head = (a, b) => Math.atan2((L[b][1] - L[a][1]) * k, L[b][0] - L[a][0]);
  const turn = (m, r) => { const i = at(m - r), j = at(m + r), d = Math.abs(head(i, i + 1) - head(j - 1, j)); return d > Math.PI ? 2 * Math.PI - d : d; };   // (two of them are 55 m apart: no one width fits all)
  for (const p of S) { const d = Math.max(...[16, 22, 28, 36, 45].map((r) => turn(p.atM, r))); assert.ok(d > 1.4, `${p.atM} m turns ${(d * 57.3).toFixed(0)}°`); }
  assert.ok(Math.max(...L.map((p) => p[2])) > 2740);
});

test('the cloud lies under the roads that ride over it', () => {
  for (const id of ['haleakala', 'wuling']) { const s = read(`routes/scenes/${id}.json`), low = Math.min(...points(id).map((p) => p[2])); assert.ok(s.cloudSea.topM < low && s.farLand.file, `${id}: ${s.cloudSea.topM} under ${low}`); }
});
