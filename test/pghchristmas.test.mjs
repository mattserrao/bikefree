// [pittsburgh, 21 Dec 2026] one Christmas lap of the city: it closes, runs through the market to the line under the great tree, what it stands on exists, and the old PGH map's riders keep what they had.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
const read = (p) => JSON.parse(readFileSync(new URL(`../${p}`, import.meta.url), 'utf8')), S = read('routes/scenes/pghchristmas.json');
const pts = [...readFileSync(new URL('../routes/parks/pghchristmas.gpx', import.meta.url), 'utf8').matchAll(/lat="([\d.-]+)" lon="([\d.-]+)"/g)].map((m) => [+m[1], +m[2]]), k = Math.cos(40.44 * Math.PI / 180), d = (a, b) => Math.hypot((a[0] - b[0]) * 111320, (a[1] - b[1]) * 111320 * k);

test('one closed lap of about 29 km, the line beside the great tree, straight out of the market', () => {
  assert.deepEqual(pts[0], pts.at(-1)); const L = pts.slice(1).reduce((t, p, i) => t + d(p, pts[i]), 0); assert.ok(L > 28500 && L < 29500, `${L}`);
  assert.ok(d(pts[6], [40.43983, -80.003312]) < 40); const c = read('routes/catalog.json').find((r) => r.id === 'pghchristmas'); assert.equal(c.lapLoop, true); assert.equal(c.raceLaps, 1);
  const M = S.street.items.filter((q) => /^chalet/.test(q.asset)); assert.ok(M.length >= 12); assert.ok(M.every((q) => q.atM > L - 320), 'the market is the last thing before the line');
});
test('it passes the places it was planned for', () => {
  for (const [n, p, r] of [['the Clemente Bridge', [40.4456, -80.0034], 60], ['the West End Bridge', [40.4463, -80.0270], 250], ['Grandview Avenue', [40.4326, -80.0125], 700], ['East Carson Street', [40.4285, -79.9790], 250], ['the Bloomfield Bridge', [40.4612, -79.9550], 250], ['the Strip', [40.4510, -79.9850], 300], ['Market Square', [40.4406, -80.0026], 120]]) assert.ok(pts.some((q) => d(p, q) < r), n);
});
test('every street thing and landmark the scene names is there; the lights go the whole way', () => {
  const kit = read(S.street.kit).assets; for (const q of [...S.street.items, ...S.street.every.flatMap((e) => (e.assets || [e.asset]).map((asset) => ({ asset }))), ...S.street.fences]) assert.ok(kit[q.asset], q.asset);
  const A = read(S.cityBlocks.baked.file).assets; for (const id of ['ppg-place', 'u-s-steel-tower', 'bridge-roberto-clemente-bridge', 'bridge-west-end-bridge', 'bridge-birmingham-bridge', 'bridge-bloomfield-bridge']) assert.ok(A[id], id);
  const Z = S.festive.zones; for (let m = 50; m < 28900; m += 100) assert.ok(Z.some((z) => m >= z.fromM && m <= z.toM), `no lights at ${m} m`);
});
test('the old map is gone; what it gave stays with who earned it', () => {
  assert.ok(!existsSync(new URL('../routes/cities/pgh.json', import.meta.url))); assert.ok(!read('routes/cities/graph-cities.json').some((c) => c.id === 'pgh'));
  const A = read('routes/cities/pghchristmas-achievements.json'); assert.equal(A.retired.length, 13); assert.ok(A.retired.some((a) => a.id === 'pgh-three-rivers')); const G = read('routes/general-achievements.json'); assert.ok(G.regions.US.includes('pghchristmas') && !G.regions.US.includes('pgh'));
});
