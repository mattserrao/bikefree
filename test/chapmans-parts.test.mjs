// [chapmans treatment, 24 Dec 2026] the whale's leap, a town that begins partway along a country route, the seaboard's houses; and that no other route takes any of it unasked
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { SCENE_FIELDS } from '../js/world/toolbox/scene-schema.js';
import { leapAt, burstsOf } from '../js/world/toolbox/effects/breach.js';
import { KINDS } from '../js/world/toolbox/city/city-blocks.js';
import { CAPE, CAPE_SHOPS } from '../js/world/toolbox/city/kinds-cape.js';

const text = (p) => readFileSync(new URL(`../${p}`, import.meta.url), 'utf8'), S = JSON.parse(text('routes/scenes/chapmans.json'));

test('the whale starts and ends under water, rises to its height and comes down nose first', () => {
  assert.equal(leapAt(-.1).show, false); assert.equal(leapAt(3).show, false); assert.ok(leapAt(0, 9).y < -6 && leapAt(2.69, 9).y < 0);
  let top = -99; for (let t = 0; t < 2.7; t += .02) top = Math.max(top, leapAt(t, 9).y); assert.ok(Math.abs(top - 9) < .1); assert.ok(leapAt(.1).pitch > 1 && leapAt(2.6).pitch < 0);
  for (const q of S.breach) { for (const b of burstsOf(q)) assert.ok(b.phase > 0 && b.phase < 1 && b.everyS === q.everyS && b.everyS > 2 * Math.sqrt(2 * b.highM / 7.5)); assert.ok(q.fromM < q.atM && q.toM > q.atM && Math.abs(q.right) > 40); }
});

test('its model is in the route’s kit, and the kit’s rock is the engine’s own worn stone', () => {
  const kit = JSON.parse(text('models/chapmans/coast.json')).assets; for (const q of S.breach) assert.ok(kit[q.asset]);
  for (const n of Object.keys(kit)) if (/^cp_krans/.test(n)) assert.match(n, /_wornrock[a-z]?(-lod[12])?$/, n);
});

test('the seaboard’s houses are known to the city, with something to sell', () => { for (const k of Object.keys(CAPE)) { assert.equal(KINDS[k], CAPE[k]); assert.ok(CAPE_SHOPS[k].length); } for (const z of S.cityBlocks.zones) assert.ok(KINDS[z.kind], z.kind); });

test('a town that begins partway: road, houses and pavements begin at one metre; only this route asks (and Machu Picchu, its paved last stretch)', () => {
  assert.ok(SCENE_FIELDS.breach && SCENE_FIELDS.cityBlocks.keys.includes('fromM') && SCENE_FIELDS.road.keys.includes('oneFromM')); assert.equal(S.road.oneFromM, S.cityBlocks.fromM); assert.equal(Math.min(...S.avenue.stretches.map((q) => q.fromM)), S.cityBlocks.fromM);
  for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url)).filter((f) => f.endsWith('.json') && !['apostles.json', 'atlantic.json', 'chapmans.json', 'santorini.json', 'machupicchu.json'].includes(f))) { const t = text(`routes/scenes/${f}`); assert.ok(!t.includes('"breach"') && !t.includes('"oneFromM"') && !/"cityBlocks":\s*\{\s*"fromM"/.test(t), f); }
});
