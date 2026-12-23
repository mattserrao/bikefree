import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import { SPOTS, spotsOf, spotNow, photoName } from '../js/ride-photo.js';
const cat = JSON.parse(fs.readFileSync('routes/parks/index.json', 'utf8'));
test('all three Pittsburgh routes have their views; highlights uses the long lap\'s', () => {
  assert.ok(spotsOf({ id: 'pghoakland' }) && spotsOf({ id: 'pghchristmas' })); assert.equal(spotsOf({ id: 'pghhighlights', base: { id: 'pghoakland' } }), SPOTS.pghoakland); assert.equal(spotsOf({ id: 'stelvio' }), null);
  const keep = cat.find((r) => r.id === 'pghhighlights').cuts.keep, on = SPOTS.pghoakland.filter((q) => q.atM != null && keep.some(([a, b]) => q.atM >= a && q.atM < (b ?? 1e9)));
  assert.equal(on.length, SPOTS.pghoakland.filter((q) => q.atM != null).length, 'every view of the long lap is on the highlights route');
  for (const [id, l] of Object.entries(SPOTS)) for (const q of l) if (q.atM != null) assert.ok(q.atM < cat.find((r) => r.id === id).km * 1000);
});
test('the best view ridden past is the one kept', () => {
  const S = SPOTS.pghoakland, ride = (from, to, st, L = 19261) => { let have = null, p = from; for (let r = from + st; r <= to; r += st) { const k = spotNow(S, { prevM: p % L, m: r % L, riddenM: r - from, have }); if (k != null) have = k; p = r; } return have == null ? null : S[have]; };
  assert.equal(ride(0, 600, 3).atM, 25); assert.equal(ride(0, 1700, 3).atM, 1200); assert.equal(ride(0, 9000, 3).atM, 7590); assert.equal(ride(0, 12000, 1.1).atM, 10780); assert.equal(ride(0, 19300, 3).atM, 14);
});
test('the finish view wins, once; a jump takes none', () => {
  const S = SPOTS.pghoakland; assert.equal(spotNow(S, { prevM: 50, m: 51, finished: true, have: 1 }), 0); assert.equal(spotNow(S, { prevM: 50, m: 51, finished: true, have: 0 }), null);
  assert.equal(spotNow(S, { prevM: 3550, m: 10900, riddenM: 5000 }), null); assert.equal(spotNow(S, { prevM: 7580, m: 7592, riddenM: 5000, have: 2 }), null);
});
test('the file is named after the route and the day', () => assert.equal(photoName({ name: 'Pittsburgh: Oakland' }, new Date(2026, 11, 23)), 'bikefree-pittsburgh-oakland-2026-12-23.jpg'));
