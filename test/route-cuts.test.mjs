// Highlights (js/route-cuts.js): the best stretches of a longer lap, with the snow over the cuts between them.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { buildCatalogRoute } from '../js/routes.js';
import { cutAhead, baseNear, cutRoute } from '../js/route-cuts.js';
import { routeAt, baseM, pieceAt, averageGradeAhead, ascentRemaining, haversine } from '../js/gpx.js';
import { simulateRide, lapLineM } from '../js/route-plan.js';
import { segmentsOnLine } from '../js/segments.js';

const json = (p) => JSON.parse(readFileSync(new URL(`../${p}`, import.meta.url), 'utf8'));
const item = json('routes/parks/index.json').find((r) => r.id === 'pghhighlights');
const r = buildCatalogRoute(readFileSync(new URL(`../${item.file}`, import.meta.url), 'utf8'), { ...item, routeId: item.id }), B = r.base, P = r.pieces;

test('the route: closed, on the 10 m grid, its own length and climb; the world is the whole lap', () => {
  assert.equal(r.id, 'pghhighlights'); assert.equal(B.id, 'pghoakland'); assert.ok(r.closed && r.lapLoop && B.total > 19000);
  assert.ok(Math.abs(r.total - P.reduce((a, p) => a + p.to - p.from, 0)) < 1e-6); assert.ok(r.total > 7000 && r.total < 8500);
  for (let i = 0; i < r.dist.length - 1; i++) assert.equal(r.dist[i], i * 10);
  assert.ok(Math.abs(r.dist.at(-1) - r.total) < 1e-6 && r.lat.at(-1) === r.lat[0]);
  assert.ok(r.ascent < B.ascent && r.ascent > 30, String(r.ascent));
  assert.equal(P.length, 4); assert.deepEqual(r.stops.map((s) => s.name), ['PPG Place', 'Clemente Bridge', 'Warhol Bridge', 'Grant Street', 'Cathedral of Learning', 'Carnegie Mellon', 'Phipps Conservatory', 'Market Square']);
  r.scene = json(item.scene); assert.equal(lapLineM(r), 60);
});
test('a metre of the route is that place on the lap, up to the cut and from it on', () => {
  for (const p of P) for (const d of [0, 5, 1234.5]) if (d < p.to - p.from) { const a = routeAt(r, p.at + d), b = routeAt(B, p.from + d); assert.ok(haversine(a, b) < .01); assert.equal(pieceAt(r, p.at + d), P.indexOf(p)); }
  const p = P[1], a = routeAt(r, p.at - .5), b = routeAt(r, p.at + .5); assert.ok(haversine(a, routeAt(B, P[0].to)) < 1 && haversine(b, routeAt(B, p.from)) < 1);   // (nothing halfway)
  assert.equal(baseM(r, r.total + 10), 10); assert.equal(baseM(B, 777), 777);
  assert.deepEqual(cutAhead(r, p.at - 100), { inM: 100, toM: p.from, index: 1 }); assert.equal(cutAhead(r, P.at(-1).at + 5), null);
});
test('the step in height at a cut is no hill and no climb', () => {
  const p = P[1], step = Math.abs(routeAt(r, p.at).ele - routeAt(r, p.at - 1).ele); assert.ok(step > 30, 'there is one');
  assert.ok(Math.abs(averageGradeAhead(r, p.at - 100, 200)) < 6);
  assert.ok(Math.abs(ascentRemaining(r, 0) - r.ascent) < 2); assert.ok(simulateRide(r, 0, { distM: r.total }).climbM < r.ascent + 3);
});
test('riders near you keep to your stretch of road; the rest are where they are', () => {
  const at = P[1].at; assert.equal(baseNear(r, at + 20, at - 10), P[0].to + 20); assert.equal(baseNear(r, at - 20, at + 10), P[1].from - 20); assert.equal(baseNear(r, at + 900, at - 10), P[1].from + 900);
  assert.ok(Math.abs(baseNear(r, r.total - 5, 5) - (B.total - 5)) < 1e-6);
});
test('timed segments: the one through Phipps is whole; none runs across a cut', () => {
  const pts = []; for (let i = 0; i < r.dist.length; i += 2) pts.push({ lat: r.lat[i], lon: r.lon[i], m: r.dist[i] });
  const S = segmentsOnLine(json('routes/cities/pghoakland-segments.json').segments, pts); assert.deepEqual(S.map((s) => s.def.id), ['pghoakland-sprint-phipps-conservatory']);
  assert.ok(Math.abs(S[0].toM - S[0].fromM - 1000) < 30);
});
test('stretches off the grid or out of order are refused', () => {
  for (const keep of [[[0, 3555], [7000, null]], [[0, 5000], [4000, null]], [[0, 99990], [99995, null]]]) assert.throws(() => cutRoute(B, { id: 'x', cuts: { of: 'pghoakland', keep } }));
});
