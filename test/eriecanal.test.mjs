// The Erie Canal route, in the CNY grid map's place. [grid replacements, 24 Dec 2026]
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { TOUR_BY_ID } from '../js/race/tours.js';

const text = (p) => readFileSync(new URL(`../${p}`, import.meta.url), 'utf8'), S = JSON.parse(text('routes/scenes/eriecanal.json'));
const P = [...text('routes/parks/eriecanal.gpx').matchAll(/lat="([\d.-]+)" lon="([\d.-]+)"><ele>([\d.-]+)/g)].map((m) => m.slice(1).map(Number));

const CANAL = S.streams.filter((s) => /^Erie Canal/.test(s.name)), LAID = S.roadKit.items, one = (n) => LAID.filter((q) => q.asset === n);
test('the canal lies level, just under a level towpath', () => {
  assert.equal(CANAL.length, 7); assert.equal(new Set(CANAL.map((s) => s.levelM)).size, 1); const w = CANAL[0].levelM;
  for (const [a, b] of [[2000, 5200], [16000, 18800]]) for (let m = a; m <= b; m += 100) { const d = P[m / 10][2] - w; assert.ok(d > .5 && d < 1.2, `${m} m: ${d.toFixed(2)} m over the water`); }
});
test('the aqueduct lies under the road and between the canal’s two ends; the road has its bridges there and at Amboy', () => {
  const [a] = one('aqueduct'); assert.equal(one('aqueduct').length, 1); assert.equal(a.lat, 0); assert.ok(Math.abs(a.y - P[1713][2]) < .1); for (const q of [a, one('coveredbridge')[0]]) assert.ok(S.bridges.some((b) => b.fromM < q.atM && b.toM > q.atM), q.asset);
  const B = S.towBoat[0]; assert.ok(B.fromM < a.atM - 300 && B.toM > a.atM + 150); assert.equal(B.waterM, CANAL[0].levelM);
});
test('nothing of the route’s own stands in the lane', () => {
  const over = new Set(['aqueduct', 'coveredbridge', 'lowbridge', 'festarch', 'startroad', 'railcross']); for (const q of LAID) assert.ok(q.ll || over.has(q.asset) || q.lat >= 4.4, `${q.asset} ${q.atM}: ${q.lat} m`); assert.ok(S.place.length, 'without a placed model the game draws no animals');
});
test('no other route gets still canal water unasked', () => {
  for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url)).filter((f) => f.endsWith('.json') && !/-far|^eriecanal|^roubaix|^lemmon/.test(f))) assert.ok(!(JSON.parse(text(`routes/scenes/${f}`)).streams || []).some((s) => s.levelM != null), f);
});
test('segments and a tour', () => {
  assert.deepEqual(JSON.parse(text('routes/cities/eriecanal-segments.json')).segments.filter((s) => s.kind === 'climb').map((s) => s.name), ['Pottery Hill', 'Camillus Forest']);
  assert.ok(TOUR_BY_ID['upstate-ny'].stages.some((s) => s.item === 'builtin-park-eriecanal'));
});
