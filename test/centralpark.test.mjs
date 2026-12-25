// [central park, 19 Dec 2026] the Park Drive as one route: it closes, its line is at Tavern on the Green, what it stands on exists, and the old NYC map's riders keep what they had.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
const read = (p) => JSON.parse(readFileSync(new URL(`../${p}`, import.meta.url), 'utf8')), S = read('routes/scenes/centralpark.json');
const pts = [...readFileSync(new URL('../routes/parks/centralpark.gpx', import.meta.url), 'utf8').matchAll(/lat="([\d.-]+)" lon="([\d.-]+)"/g)].map((m) => [+m[1], +m[2]]), k = Math.cos(40.782 * Math.PI / 180), d = (a, b) => Math.hypot((a[0] - b[0]) * 111320, (a[1] - b[1]) * 111320 * k);

test('one closed lap of about 10 km, the line beside Tavern on the Green, counter-clockwise', () => {
  assert.deepEqual(pts[0], pts.at(-1)); const L = pts.slice(1).reduce((t, p, i) => t + d(p, pts[i]), 0); assert.ok(L > 9500 && L < 10300, `${L}`);
  assert.ok(d(pts[6], [40.7722, -73.97762]) < 80); let A = 0; for (let i = 1; i < pts.length; i++) A += pts[i - 1][1] * pts[i][0] - pts[i][1] * pts[i - 1][0]; assert.ok(A > 0, 'counter-clockwise');
  const c = read('routes/catalog.json').find((r) => r.id === 'centralpark'); assert.equal(c.lapLoop, true); assert.equal(c.raceLaps, 3);
});
test('no tree of the park stands on the drive', () => {
  const P = read(S.parkGrounds.file); assert.ok(P.trees.length > 5000);
  for (const t of P.trees) if (pts.some((p) => Math.abs(p[0] - t[0]) < 1e-4 && d(p, t) < 8.5)) assert.fail(`${t}`);
});
test('every placed model and street thing is in a kit the scene loads', () => {
  const kits = new Set(S.kits.flatMap((f) => Object.keys(read(f).assets))), street = new Set([S.street.kit, ...(S.street.kits || [])].flatMap((f) => Object.keys(read(f).assets)));
  for (const q of S.place) assert.ok(kits.has(q.asset), q.asset); for (const q of [...S.street.items, ...S.street.every, ...S.street.fences]) assert.ok(street.has(q.asset), q.asset);
  const sky = read(S.cityBlocks.skyline.kit).assets; for (const q of S.cityBlocks.skyline.items) assert.ok(sky[q.asset], q.asset);
});
test('the old map is gone; what it gave stays with who earned it', () => {
  assert.ok(!existsSync(new URL('../routes/cities/nyc.json', import.meta.url))); const A = read('routes/cities/centralpark-achievements.json'); assert.equal(A.retired.length, 11); assert.ok(A.retired.some((a) => a.id === 'nyc-bow-bridge'));
  const G = read('routes/general-achievements.json'); assert.ok(G.regions.US.includes('centralpark') && !G.regions.US.includes('nyc'));
});

test('no route has two entries in the engine\'s list: the later one would silently take the earlier one\'s light away (25 Dec 2026, a merge)', async () => {
  const src = readFileSync(new URL('../js/engine/routes.js', import.meta.url), 'utf8'), { ENGINE_ROUTES } = await import('../js/engine/routes.js');
  const ids = Object.keys(ENGINE_ROUTES), twice = ids.filter((id) => (src.match(new RegExp(`(?:^|[\\s,{])${id}: \\{ `, 'gm')) || []).length > 1); assert.deepEqual(twice.filter((id) => !['lemmon', 'windypoint'].includes(id)), []);      // (those two are named a second time in a table of their own)
  for (const k of ['look', 'rideLight', 'flecks', 'trees']) assert.ok(ENGINE_ROUTES.centralpark[k], k);
});
