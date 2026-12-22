// [pittsburgh showcase, 22 Dec 2026] the second lap of Pittsburgh: it closes, goes where the owner asked, runs through the glasshouse, is drawn by the new engine, and leaves the Christmas lap on the old one.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
const read = (p) => JSON.parse(readFileSync(new URL(`../${p}`, import.meta.url), 'utf8')), S = read('routes/scenes/pghoakland.json');
const pts = [...readFileSync(new URL('../routes/parks/pghoakland.gpx', import.meta.url), 'utf8').matchAll(/lat="([\d.-]+)" lon="([\d.-]+)"><ele>([\d.-]+)/g)].map((m) => [+m[1], +m[2], +m[3]]), k = Math.cos(40.44 * Math.PI / 180), d = (a, b) => Math.hypot((a[0] - b[0]) * 111320, (a[1] - b[1]) * 111320 * k);

test('one closed lap of about 19 km from the great tree and back, no wall to climb', () => {
  assert.deepEqual(pts[0], pts.at(-1)); const L = pts.slice(1).reduce((t, p, i) => t + d(p, pts[i]), 0); assert.ok(L > 18800 && L < 20000, `${L}`); assert.ok(d(pts[6], [40.43983, -80.003312]) < 40);
  for (let i = 1; i < pts.length; i++) assert.ok(Math.abs(pts[i][2] - pts[i - 1][2]) / Math.max(5, d(pts[i], pts[i - 1])) < .13, `grade at point ${i}`);
  const c = read('routes/catalog.json').find((r) => r.id === 'pghoakland'); assert.equal(c.lapLoop, true);
});
test('two of the Three Sisters, downtown, both campuses, Phipps, the market', () => {
  for (const [n, p, r] of [['the Clemente Bridge', [40.4456, -80.0034], 60], ['the Warhol Bridge', [40.4462, -80.0014], 60], ['Grant Street', [40.4412, -79.9952], 60], ['the Cathedral of Learning', [40.4443, -79.9532], 160], ['Carnegie Mellon', [40.4427, -79.9436], 60], ['Phipps', [40.4390, -79.9478], 60], ['the Hot Metal Bridge', [40.4284, -79.9604], 60], ['East Carson Street', [40.4287, -79.9790], 60], ['the Smithfield Street Bridge', [40.4346, -80.0023], 60], ['Market Square', [40.4406, -80.0026], 120]]) assert.ok(pts.some((q) => d(p, q) < r), n);
});
test('under the glass the ground lies level with the path, and nothing of the land comes up through it', async () => {
  const { buildCatalogRoute } = await import('../js/routes.js'), { makeProjection, makeRouteIndex } = await import('../js/world/geo.js'), { makeGlasshousePads } = await import('../js/world/toolbox/structures/glasshouse-pads.js');
  const item = read('routes/catalog.json').find((r) => r.id === 'pghoakland'), route = buildCatalogRoute(readFileSync(new URL('../routes/parks/pghoakland.gpx', import.meta.url), 'utf8'), item), proj = makeProjection(route.lat.reduce((a, b) => a + b) / route.lat.length, route.lon.reduce((a, b) => a + b) / route.lon.length), index = makeRouteIndex(route, proj), pads = makeGlasshousePads(S, proj, route, index);
  let inside = 0; for (let i = 0; i < route.dist.length; i++) { const x = index.xs[i], z = index.zs[i]; if (!pads.sheltered(x, z)) continue; inside += 10; const g = pads.at(x, z); assert.equal(g.w, 1); assert.ok(g.y < route.ele[i] && g.y > route.ele[i] - 1.5, `${i}: ${g.y} ${route.ele[i]}`); } assert.ok(inside > 400, `${inside} m under glass`);
});
test('every street thing the scene names is in one of its kits; the new engine draws this lap, not the Christmas one', async () => {
  const kit = Object.assign({}, ...[S.street.kit, ...(S.street.kits || [])].map((f) => read(f).assets)); for (const q of [...S.street.items, ...S.street.every.flatMap((e) => (e.assets || [e.asset]).map((asset) => ({ asset }))), ...S.street.fences]) assert.ok(kit[q.asset], q.asset); assert.ok(existsSync(new URL(`../${S.cityBlocks.baked.file}`, import.meta.url)));
  const { engineFor } = await import('../js/engine/routes.js'), on = (id) => engineFor({ id, sceneUrl: 'x' }, {}); assert.equal(on('pghoakland'), true); assert.equal(on('pghchristmas'), false);
});
