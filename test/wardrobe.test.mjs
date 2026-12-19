// The people's wardrobe: what is in it, what is worn where, and that a place's people are all in it. [people v2, 19 Dec 2026]
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync, statSync } from 'node:fs';
import { WARDROBE, CORNERS } from '../js/world/toolbox/life/figures/wardrobe-data.js';
import { dress, setClimate, wearOf, bodyGeometry, wornTriangles, walkBody, CUT, PIECE } from '../js/world/toolbox/life/figures/wardrobe.js';
import { climateOf } from '../js/world/toolbox/life/figures/climate.js';
import { randomLook, CLOSE_UP } from '../js/world/toolbox/life/figures/people.js';
import { sceneSpots } from '../js/world/toolbox/life/scene-people.js';
import { randomSequence } from '../js/world/toolbox/core/random.js';

const root = new URL('../', import.meta.url), crowd = (n, climate, y = 0, seed = 5) => { setClimate(climate); const R = randomSequence(seed), out = Array.from({ length: n }, () => { const l = randomLook(R); dress(l, y); return l; }); return out; }, share = (l, f) => l.filter((p) => f(dress(p), p)).length / l.length;

test('every cut has its corners at every level, with bones a person has', () => {
  const b = Buffer.from(CORNERS, 'base64'), n = b.length / 16; assert.equal(n, Math.floor(n));
  for (const L of WARDROBE.levels) for (const [p, q] of Object.entries(L.pieces)) { assert.equal(q.cuts.length, WARDROBE.cuts[p].length); for (const at of q.cuts) { assert.ok(at >= 0 && at + q.n <= n); for (let i = at; i < at + q.n; i++) { const k = b[i * 16 + 10]; assert.ok((k & 15) <= 13 && k >> 4 <= 13); const y = b.readInt16LE(i * 16 + 2) / 8000; assert.ok(y > -.1 && y < 2, `${p} ${y}`); } } }
  for (const p of WARDROBE.pieces) assert.ok(WARDROBE.cuts[p].length <= 16, p);
});
test('the net says which corner, not where; and its normals keep it from being shaded flat', () => { for (const l of [0, 1, 2, 3]) { const g = bodyGeometry(l); assert.ok(g.attributes.normal && g.attributes.position.count < 65536); } });
test('cold dresses people, heat undresses them, rain covers them', () => {
  const cold = crowd(300, { tempC: 2 }), hot = crowd(300, { tempC: 29 }), coat = (w) => ['coat', 'puffer', 'rain', 'hoodie', 'knit', 'shawl'].includes(w.top);
  setClimate({ tempC: 2 }); assert.ok(share(cold, coat) > .85); assert.equal(share(cold, (w) => w.legs === 'shorts' || w.legs === 'bare'), 0); setClimate({ tempC: 29 }); assert.ok(share(hot, coat) < .12); assert.ok(share(hot, (w) => w.legs === 'shorts') > .3); assert.equal(share(hot, (w) => w.hat === 'beanie'), 0);
  const wet = crowd(300, { tempC: 15, wet: 1 }); assert.ok(share(wet, (w) => w.top === 'rain') > .3); assert.ok(share(wet, (w) => w.hat === 'hood') > .15);
});
test('height counts: the same scene is summer in the valley and winter on the pass', () => {
  const c = climateOf({ region: 'South Tyrol, Italy' }), low = crowd(200, c, 400), high = crowd(200, c, 2750), long = (w) => ['coat', 'puffer', 'knit', 'shirt', 'blouse', 'hoodie', 'rain', 'suit', 'blazer'].includes(w.top); assert.ok(share(high, long) > share(low, long) + .25);
});
test('local dress is a minority everywhere, and only where it belongs', () => {
  for (const [region, top] of [['japan', 'kimono'], ['andes', 'shawl']]) { const l = crowd(600, { region, tempC: 14 }), s = share(l, (w) => w.top === top); assert.ok(s > .003 && s < .12, `${region} ${s}`); } assert.equal(share(crowd(300, { tempC: 14 }), (w) => ['kimono', 'shawl'].includes(w.top) || w.hat === 'bowler'), 0); setClimate();
});
test('a fan keeps his colours, a marshal his vest; the same look is the same clothes', () => {
  setClimate({ tempC: 3, wet: 1 }); const R = randomSequence(8); for (let i = 0; i < 60; i++) { const l = randomLook(R, { shirt: '#ff7a00' }); assert.equal(dress(l).shirt, l.shirt); assert.deepEqual(wearOf(l), wearOf({ ...l, _w: null })); }
  const m = Object.assign(randomLook(R), { top: 'vest', fixed: true }); assert.equal(dress(m).top, 'vest'); setClimate();
});
test('every scene has a climate, and cyclists are not the wardrobe\'s', () => {
  for (const f of readdirSync(new URL('routes/scenes/', root)).filter((n) => n.endsWith('.json'))) { const s = JSON.parse(readFileSync(new URL(`routes/scenes/${f}`, root))); if (s.style !== 'stylized') continue; const c = climateOf(s); assert.ok(c.tempC > -5 && c.tempC < 35, f); }
  assert.equal(climateOf({ region: 'Nordland, Norway', weather: { presets: ['snow'] } }).tempC, 1);
});
test('what is drawn near you stays inside the agreed cost', () => {
  const l = crowd(80, { tempC: 15 }), mean = (k) => l.reduce((n, p) => n + wornTriangles(p, k), 0) / l.length, all = CLOSE_UP.n * mean(0) + 24 * mean(1) + 80 * mean(2); assert.ok(all < 75000, `${Math.round(all)} triangles`); setClimate();
});
test('a piece not worn leaves nothing behind, a hem covers what is under it', () => {
  const l = Object.assign(randomLook(randomSequence(4)), { top: 'tee', hat: null }); let pieces = new Set(); const idx = walkBody(l, 1, (c) => pieces.add(c.piece)); assert.ok(idx.length > 600 && !pieces.has('HAT') && pieces.has('HEAD')); assert.ok(PIECE.TOP === 0 && CUT.TOP.tee === 0);
});
test('the sheets are light enough to load', () => { for (const [f, kb] of [['wardrobe-n.webp', 1500], ['wardrobe-m.webp', 60]]) assert.ok(statSync(new URL(`models/people/${f}`, root)).size < kb * 1024, f); });
test('who stood in a placed model stands beside it, turned with it', () => {
  const kits = { get: (n) => (n === 'a' ? { userData: { people: [[0, 0, -2, 180, 's'], [1, .5, 0, 90, 'c']] } } : null) }, s = sceneSpots(kits, [{ asset: 'a', x: 10, z: 20, rot: 90 }, { asset: 'b', x: 0, z: 0 }], () => 3);
  assert.equal(s.length, 2); assert.ok(Math.abs(s[0].x - 8) < 1e-6 && Math.abs(s[0].z - 20) < 1e-6 && s[0].y === 3); assert.ok(s[1].seat && s[1].y === 3.5);
});
