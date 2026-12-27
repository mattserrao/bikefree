// [cairo, 25 Dec 2026] The invented evening ride to the pyramids: its shared parts are off unless a route asks, nobody rides into the horsemen, its things all have a model, its Arabic words are whole.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { pyramidMesh, lightAt } from '../js/world/toolbox/landmarks/cased-pyramids.js';
import { herdPath } from '../js/world/toolbox/life/stampede.js';
import { ANIMALS } from '../js/world/toolbox/life/figures/animals.js';
import { FIELD_GLSL, fieldsPast } from '../js/engine/land-fields.js';
import { ENGINE_ROUTES } from '../js/engine/routes.js';
const json = (p) => JSON.parse(readFileSync(new URL(`../${p}`, import.meta.url))), S = json('routes/scenes/cairo.json');

test('a pyramid\'s faces look outward and end in one point; one in steps has its terraces', () => {
  for (const q of [{ halfM: 150, highM: 200 }, { halfM: 100, highM: 100, steps: 6 }]) { const { P, N, I } = pyramidMesh(q); assert.equal(P.length, N.length); assert.ok(Math.abs(Math.max(...P.filter((_, i) => i % 3 === 1)) - q.highM) < 1e-6); for (let i = 0; i < P.length; i += 3) assert.ok(N[i + 1] > .99 || N[i] * P[i] + N[i + 2] * P[i + 2] > -1e-9, 'a face looks in'); assert.ok(I.length / 3 < 80); }
});
test('the light show comes up with the ride and never before', () => { const c = S.casedPyramids.show; assert.equal(lightAt(c, c.fromM - 1), 0); assert.equal(lightAt(c, c.fullM + 1), 1); assert.equal(lightAt(undefined, 5), 0); assert.ok(c.fromM > 20000); });
test('horsemen and caravan stay on their own side, clear of the lane, for the whole ride', () => {
  assert.equal(S.stampede.length, 2); for (const c of S.stampede) { assert.ok(c.stays); for (let s = c.fromM - 300; s < c.toM + 200; s += 3) { const h = herdPath(c, s); assert.ok(h.lat - c.wideM / 2 > 4.8, `at ${s} they are ${(h.lat - c.wideM / 2).toFixed(1)} m from the middle`); } for (const k of c.kind) assert.ok(ANIMALS[k], `${k}: an unknown animal silently becomes a cow`); }
  for (const h of S.herdSpots) assert.ok(ANIMALS[h.kind], h.kind);
});
test('every thing has its model', () => {
  const have = new Set([S.street.kit, ...S.street.kits].flatMap((f) => Object.keys(json(f).assets))), miss = [...new Set(S.street.items.map((q) => q.asset).filter((a) => !have.has(a)))]; assert.deepEqual(miss, []); for (const m of S.street.movers) for (const a of m.cars) assert.ok(have.has(a), a); assert.ok(!/NaN/.test(JSON.stringify(S)));
});
test('fields end at a line only where a route says so', () => { assert.equal(fieldsPast(FIELD_GLSL, undefined), FIELD_GLSL); assert.notEqual(fieldsPast(FIELD_GLSL, 10), FIELD_GLSL); assert.deepEqual(Object.entries(ENGINE_ROUTES).filter(([, r]) => r.ground?.fields?.past != null || r.ground?.noPush).map(([id]) => id), ['iten', 'bealach', 'crownrange', 'dalsnibba', 'alpedhuez', 'dades', 'swartberg', 'cairo', 'jebeljais']); });
test('other routes ask for no cased pyramids', () => { for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url)).filter((f) => /^[a-z0-9]+\.json$/.test(f) && f !== 'cairo.json')) assert.ok(!/"casedPyramids"/.test(readFileSync(new URL(`../routes/scenes/${f}`, import.meta.url), 'utf8')), f); });
test('its Arabic is written in whole letters, in reading order, not in joined shapes put down by hand', () => {
  const py = readFileSync(new URL('../tools/cairo/town_kit.py', import.meta.url), 'utf8') + JSON.stringify(S.raceDay.labels); assert.ok(!/[\uFB50-\uFDFF\uFE70-\uFEFC\u200E\u200F\u202A-\u202E]/.test(py)); assert.ok(py.includes('خان الخليلي') && S.raceDay.labels.finish === 'النهاية' && S.raceDay.labels.start === 'البداية');
});
test('the ride keeps its shape: 22 km, one climb of about 5 %', () => { const g = json('routes/cities/cairo-segments.json').segments, c = g.filter((q) => q.kind === 'climb'); assert.equal(c.length, 1); assert.ok(c[0].avgGradePct > 4 && c[0].maxGradePct < 9); const p = json('routes/parks/index.json'), r = (p.parks || p).find((q) => q.id === 'cairo'); assert.ok(r.km > 21 && r.km < 24 && r.climbM > 200 && r.climbM < 300); });
