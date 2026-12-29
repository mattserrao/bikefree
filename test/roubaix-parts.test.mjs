// Roubaix's own parts (25 Dec 2026): the stadium's crowd, dust over the stones, painted walls, and what the route promises.
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync, readdirSync } from 'node:fs';
import { places, roarAt } from '../js/world/toolbox/life/bowl-crowd.js';
import { dustAt } from '../js/world/toolbox/effects/road-dust.js';
import { decked } from '../js/engine/storm-deck.js'; import { SKY_GLSL } from '../js/engine/sky.js';
const read = (f) => JSON.parse(readFileSync(new URL(`../${f}`, import.meta.url), 'utf8')), S = read('routes/scenes/roubaix.json'), END = S.roadDust.at(-1).toM;

test('the bowl is full all round, nobody sits on the track, and the roar follows the rider', () => {
  const P = places(read(S.bowlCrowd.file)); assert.ok(P.length > 9000, String(P.length)); const part = new Array(12).fill(0);
  for (const p of P) { const x = Math.abs(p.x), z = Math.max(0, Math.abs(p.z) - 60.6); assert.ok(Math.hypot(x, z) > 47 && p.y > .3 && p.y < 20); part[Math.floor((Math.atan2(p.z, p.x) / Math.PI + 1) * 5.999)]++; } assert.ok(Math.min(...part) > 150, part.join());
  const r = S.bowlCrowd.roar; assert.ok(r.every((q, i) => !i || q[0] > r[i - 1][0])); assert.ok(roarAt(r, 0) < .2 && roarAt(r, 1e6) === 1); assert.equal(roarAt([], 5), 0); assert.equal(roarAt([[0, 0], [10, 1]], 5), .5); });
test('dust comes and goes softly, and only over the stones', () => { const L = [{ fromM: 100, toM: 500, amount: .5 }]; assert.deepEqual(dustAt(L, 50), [0, -1]); assert.deepEqual(dustAt(L, 300), [.5, 0]); assert.ok(dustAt(L, 110)[0] < .1); assert.ok(END > 0); });
test('the storm\u2019s rain: up to 1 as it always was, wider beyond', () => { const g = decked(SKY_GLSL); assert.ok(g.includes('low = max(uDeck.w - 1., 0.) * .3') && g.includes('min(uDeck.w, 1.)')); });
test('the ride: five cobbled sectors, one lap of the track, the middle line only, no camper vans', () => {
  assert.equal(S.road.zones.filter((q) => q.surface === 'cobble').length, 5); assert.ok(S.road.zones.every((q) => !q.edges)); const seg = read('routes/cities/roubaix-segments.json').segments; assert.equal(seg.length, 6); assert.ok(!/camper|motorhome/i.test(JSON.stringify(S))); });
test('no other route asks for them', () => { for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url))) if (/^[a-z]+\.json$/.test(f) && f !== 'roubaix.json' && f !== 'songkul.json' && f !== 'chicago.json') { const q = read(`routes/scenes/${f}`); assert.ok((!q.bowlCrowd || f === 'monaco.json' || f === 'lasvegas.json') && (!q.roadDust || f === 'merzouga.json') && (f === 'rastro.json' || !q.roadKit?.walls || f === 'angliru.json' || f === 'alpedhuez.json' || f === 'transfagarasan.json' || f === 'tourmalet.json') && ((q.vegetation?.loneTrees == null || f === 'crownrange.json' || f === 'bealach.json') || f === 'lemmon.json'), f); } });
