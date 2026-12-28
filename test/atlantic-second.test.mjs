// The Atlantic Road's second round (28 Dec 2026): what the owner asked for, held fast.
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync } from 'node:fs';
const read = (p) => readFileSync(new URL(`../${p}`, import.meta.url), 'utf8'), S = JSON.parse(read('routes/scenes/atlantic.json')), L = JSON.parse(read('tools/atlantic/line.json')), pts = (f) => [...read(f).matchAll(/lat="([-\d.]+)" lon="([-\d.]+)"><ele>([-\d.]+)/g)].map((m) => m.slice(1).map(Number));
const at = (m) => { const i = Math.min(L.x.length - 1, Math.round(m / L.step)); return [L.x[i], L.z[i]]; }, brg = (a, b) => Math.atan2(b[0] - a[0], a[1] - b[1]) * 180 / Math.PI, off = (m, p) => { const h = brg(at(m - 10), at(m)); return ((brg(at(m), p) - h + 540) % 360) - 180; };
const wide = (m) => Math.abs(((off(m, at(19400)) - off(m, at(19770)) + 540) % 360) - 180);

test('the last six kilometres run on a new road of the same length, the first seventeen as they were', () => {
  const a = pts('tools/atlantic/first.gpx'), b = pts('routes/parks/atlantic.gpx'); assert.equal(a.length, b.length); for (let i = 0; i < 1700; i++) assert.deepEqual(b[i], a[i]);
  const len = (P) => P.slice(1).reduce((s, p, i) => s + Math.hypot((p[0] - P[i][0]) * 111319, (p[1] - P[i][1]) * 111319 * Math.cos(p[0] * Math.PI / 180)), 0); assert.ok(Math.abs(len(a) - len(b)) < 30); for (let i = 1940; i < 1978; i++) assert.equal(b[i][2], a[i][2]);
});
test('the great bridge is seen from its side on the way out and from the finish', () => {
  assert.ok(wide(18500) > 14 && wide(18900) > 14, `${wide(18500)} ${wide(18900)}`); assert.ok(Math.abs(off(18100, at(19585))) < 40); for (const m of [22700, 23000, 23430]) { assert.ok(Math.abs(off(m, at(19585))) < 14, `${m}`); assert.ok(wide(m) > 12, `${m} ${wide(m)}`); }
  assert.ok(Math.abs(S.finishView.bearingDeg - brg(at(23440), at(19585)) - 360) < 12);
});
test('waves over every low bridge, orcas beside the road, a boat under the great bridge', () => {
  for (const [a, b] of [[16840, 16990], [18810, 19035], [19045, 19145], [21300, 21370]]) assert.ok(S.swellBursts.filter((q) => q.atM >= a && q.atM <= b && q.right > -20 && q.right < 0).length >= 4, `${a}`);
  assert.ok(S.seaPods.length === 2 && S.breach.every((q) => q.asset === 'at_orca' && Math.abs(q.right) < 70)); const p = S.rideBoats.list[0].path, i = p.findIndex(([m]) => m > 19580); assert.ok(i > 0); const k = 111319, [, la, lo] = p[i]; const z = (L.lat - la) * k, x = (lo - L.lon) * k * Math.cos(L.lat * Math.PI / 180), b = at(19585); assert.ok(Math.hypot(x - b[0], z - b[1]) < 15);
});
test('nothing of the old last kilometres is left lying in the sea', () => { for (const p of S.place) if (p.atM != null) assert.ok(p.atM <= 23440 && Math.abs(p.lateralM) < 420, JSON.stringify(p)); assert.ok(S.places.none.length > 300); });
