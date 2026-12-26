// The Erie Canal route, in the CNY grid map's place. [grid replacements, 24 Dec 2026]
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { TOUR_BY_ID } from '../js/race/tours.js';

const text = (p) => readFileSync(new URL(`../${p}`, import.meta.url), 'utf8'), S = JSON.parse(text('routes/scenes/eriecanal.json'));
const P = [...text('routes/parks/eriecanal.gpx').matchAll(/lat="([\d.-]+)" lon="([\d.-]+)"><ele>([\d.-]+)/g)].map((m) => m.slice(1).map(Number));

test('the canal lies level, just under a level towpath', () => {
  const C = S.streams.filter((s) => s.levelM != null); assert.equal(C.length, 3); assert.equal(new Set(C.map((s) => s.levelM)).size, 1); const w = C[0].levelM;
  for (const [a, b] of [[2000, 5200], [16000, 18800]]) for (let m = a; m <= b; m += 100) { const d = P[m / 10][2] - w; assert.ok(d > .5 && d < 1.2, `${m} m: ${d.toFixed(2)} m over the water`); }
});
test('the aqueduct carries the canal’s own water, and the road has a bridge there', () => {
  const a = S.place.find((p) => p.asset === 'er_aqueduct'); assert.ok(Math.abs(a.yAbs - S.streams[0].levelM) < .1); assert.ok(S.bridges.some((b) => b.fromM < 17130 && b.toM > 17130));
});
test('no other route gets still canal water unasked', () => {
  for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url)).filter((f) => f.endsWith('.json') && !/-far|^eriecanal|^roubaix/.test(f))) assert.ok(!(JSON.parse(text(`routes/scenes/${f}`)).streams || []).some((s) => s.levelM != null), f);
});
test('segments and a tour', () => {
  assert.deepEqual(JSON.parse(text('routes/cities/eriecanal-segments.json')).segments.filter((s) => s.kind === 'climb').map((s) => s.name), ['Pottery Hill', 'Camillus Forest']);
  assert.ok(TOUR_BY_ID['upstate-ny'].stages.some((s) => s.item === 'builtin-park-eriecanal'));
});
