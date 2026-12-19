// [1.26.0] js/route-effort.js: the packed profiles (routes/effort.json), difficulty and the time at a steady power.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { packGrades, gradesOf, steepestKm, rating, rideTimeS } from '../js/route-effort.js';
import { buildCatalogRoute } from '../js/routes.js';
import { simulateRide } from '../js/route-plan.js';

const read = (p) => readFileSync(new URL(`../${p}`, import.meta.url), 'utf8');
const { routes } = JSON.parse(read('routes/effort.json'));
const parks = JSON.parse(read('routes/parks/index.json')).filter((p) => !p.retired && !p.area);

test('a profile packs and unpacks to half a percent; the steepest kilometre is uphill only', () => {
  const grade = Float32Array.from({ length: 300 }, (_, i) => (i < 100 ? 2 : i < 200 ? 8.3 : -12));
  const p = packGrades(grade, 2950);
  assert.equal(p.length, 30);
  assert.deepEqual([gradesOf(p)[0], gradesOf(p)[15], gradesOf(p)[29]], [2, 8.5, -12]);
  assert.equal(steepestKm(p), 8.5);
  assert.equal(steepestKm(packGrades(grade.map(() => -5), 2950)), 0);
});

test('every listed route has its profile, as long as the route', () => {
  for (const p of parks) assert.ok(Math.abs(routes[p.id]?.length * 100 - p.km * 1000) <= 160, p.id);
  for (const c of JSON.parse(read('routes/cities/graph-cities.json'))) {
    for (const r of JSON.parse(read(`routes/cities/${c.id}-presets.json`))) assert.ok(Math.abs(routes[r.id]?.length * 100 - r.lengthM) <= 160, r.id);
  }
});

test('difficulty counts steepness: the Angliru over Big Sur, a flat lap at 1', () => {
  const of = (id) => { const p = parks.find((x) => x.id === id); return rating(p.km, p.climbM, steepestKm(routes[id])); };
  assert.equal(of('angliru').level, 5);
  assert.ok(of('angliru').score > of('bigsur').score);
  assert.equal(of('tokyo').level, 1);
  assert.equal(rating(null), null);
});

test("a route's time is the ride planner's, within 4 %; more power is quicker", () => {
  for (const id of ['angliru', 'siena', 'salar', 'uyuni', 'stelvio', 'shimanami'].filter((x) => routes[x])) {
    const p = parks.find((x) => x.id === id), r = buildCatalogRoute(read(p.file), { ...p, mirror: false });
    const want = simulateRide({ ...r, closed: false }, 0, { watts: 150, maxM: r.total }).timeS, got = rideTimeS(routes[id], r.total, { watts: 150 });
    assert.ok(Math.abs(got / want - 1) < 0.04, `${id}: ${got} vs ${want}`);
    assert.ok(rideTimeS(routes[id], r.total, { watts: 220 }) < got);
  }
});
