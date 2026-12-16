// [peru-bolivia, 15 Dec] The Peru and Bolivia row: its plants exist, its kit hangs on real achievements and its tour, the Death Road
// can be started halfway, the Salar is flat and mirrored only on the way home, and the light that changes along a ride eases.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { PACK_META } from '../js/world/toolbox/packs/meta.js';
import { KIT_ITEMS } from '../js/kit/catalog.js';
import { TOURS } from '../js/race/tours.js';
import { countryOf } from '../js/app/place-map.js';

const read = (p) => JSON.parse(readFileSync(new URL(`../${p}`, import.meta.url), 'utf8'));
const IDS = ['vallesagrado', 'machupicchu', 'deathroad', 'uyuni'];
const PARK = Object.fromEntries(read('routes/parks/index.json').map((p) => [p.id, p]));

test('every planted species has its variants', () => {
  const known = new Set(Object.values(PACK_META).flatMap((m) => Object.keys(m.variants || {})));
  for (const id of IDS) {
    const z = read(`routes/scenes/${id}.json`).vegetation.zones;
    for (const m of [...z.bands.flatMap((b) => [b.mix, b.sunny, b.shady, b.wet]), z.town, z.broadleaf, z.conifer].filter(Boolean)) for (const s of Object.keys(m)) assert.ok(known.has(s), `${id}: ${s}`);
  }
});

test('the kit hangs on achievements and a tour that exist', () => {
  const ach = new Set([...IDS.flatMap((id) => read(`routes/cities/${id}-achievements.json`).achievements.map((a) => a.id)), ...read('routes/general-achievements.json').achievements.map((a) => a.id)]);
  const mine = KIT_ITEMS.flatMap((i) => i.unlock.map((u) => [i.id, u])).filter(([, u]) => u.type === 'achievement' && u.ids.some((a) => IDS.some((id) => a.startsWith(`${id}-`)) || a === 'general-region-an'));
  assert.ok(mine.length >= 12);
  for (const [id, u] of mine) for (const a of u.ids) assert.ok(ach.has(a), `${id}: ${a}`);
  assert.deepEqual(TOURS.find((t) => t.id === 'vuelta-altiplano').stages.map((s) => s.item), IDS.map((id) => `builtin-park-${id}`));
});

test('the Death Road offers its upper half as a start; the countries are told apart', () => {
  const half = PARK.deathroad.stops.find((s) => /upper half/.test(s.name));
  assert.ok(half && half.atM > 13000 && half.atM < 15000, JSON.stringify(half));
  assert.deepEqual(IDS.map((id) => countryOf(PARK[id].park)), ['Peru', 'Peru', 'Bolivia', 'Bolivia']);
});

test('the Salar: out and back, flat on the salt, dry to the monument and wet after it', () => {
  const s = read('routes/scenes/uyuni.json'), f = s.effects.saltFlat;
  assert.equal(PARK.uyuni.outAndBack, true);
  const ele = [...readFileSync(new URL('../routes/parks/uyuni.gpx', import.meta.url), 'utf8').matchAll(/<ele>([\d.]+)/g)].map((m) => +m[1]);
  const salt = ele.slice(Math.ceil(5000 / 10), ele.length - Math.ceil(5000 / 10));
  assert.ok(Math.max(...salt) - Math.min(...salt) < .05, 'the salt is level');
  assert.ok(f.levelM > salt[0] && f.levelM < salt[0] + .3, 'the plane lies just over the road');
  const turn = 11840;
  assert.ok(f.wet[0] >= turn - 400 && f.wet[1] > turn);
  for (const [a, b] of s.rideLight.slice(1).map((r, i) => [s.rideLight[i], r])) assert.ok(b.fromM >= a.toM, 'one light after the other');
});
