// The Crown Range's own parts: the mob keeps out of the rider's lane, the beasts build, the tussock and the tilted snowline of the grass are off for every other route, the lake lies under its water. [crownrange treatment, 26 Dec 2026]
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync, readdirSync } from 'node:fs';
import { droveOf, droveAt } from '../js/world/toolbox/life/cattle-drove.js'; import { ANIMALS, animalGeometry } from '../js/world/toolbox/life/figures/animals.js'; import { SCENE_FIELDS } from '../js/world/toolbox/scene-schema.js'; import { ENGINE_ROUTES } from '../js/engine/routes.js';
import { tiltAt, tiltHigh, tiltBlades, tussockGround, tussockUniforms } from '../js/engine/red-tussock.js'; import { schistRock, beddedRock } from '../js/engine/weathered-rock.js';
const file = (f) => readFileSync(new URL(`../${f}`, import.meta.url), 'utf8'), S = JSON.parse(file('routes/scenes/crownrange.json')), R = ENGINE_ROUTES.crownrange;

test('the muster: a mob many abreast, and nobody of it in the rider\'s lane', () => {
  assert.equal(S.cattleDrove.length, 2);
  for (const c of S.cattleDrove) {
    const L = droveOf(c, 1), g = c.side === 'left' ? -1 : 1; assert.equal(L.length, c.count + c.dogs + c.with.length); let met = 0;
    for (let s = c.fromM - 300; s < c.toM + 200; s += 5) for (const q of L) { const p = droveAt(c, q, s), d = p.m - s; if (d > -25 && d < 45) { met++; assert.ok(p.lat * g > 2.9, `at ${s}: ${q.kind} ${p.lat.toFixed(1)} m from the middle, ${d.toFixed(0)} m off`); } }
    assert.ok(met > 200);
  }
});
test('merinos and musterers build, none too heavy', () => { for (const k of ['sheepMerino', 'sheepMerinoPale', 'sheepMerinoDust', 'sheepMerinoRam', 'musterBay', 'musterGrey', 'musterChestnut']) { assert.ok(ANIMALS[k], k); const g = animalGeometry(k), n = (g.index?.count || g.attributes.position.count) / 3; assert.ok(n > 200 && n < 6000, `${k}: ${n}`); } });
test('the tussock line follows the ride, and a route without one keeps its shaders to the letter', () => {
  const t = R.ground.high.tilt; assert.equal(tiltAt(null, 1, 2), 0); assert.ok(Math.abs(tiltAt(t, t[0], t[1]) - t[4]) < 1e-6 && Math.abs(tiltAt(t, t[2], t[3]) - t[5]) < 1e-6);
  for (const f of [tiltHigh, tiltBlades]) assert.equal(f('anything', {}), 'anything'); assert.deepEqual(tussockGround({}), { key: '', pars: '', late: '' }); assert.deepEqual(tussockUniforms({}), {}); const U = tussockUniforms(R.ground); assert.ok(U.uTiltP && U.uTiltH && U.uWaves);
  for (const [id, o] of Object.entries(ENGINE_ROUTES)) if (id !== 'crownrange') assert.ok(!o.ground?.windWaves && !o.ground?.high?.tilt && !o.under?.noShade && !o.under?.more?.includes('redtussock'), id);
});
test('schist is a skin of its own; the level beds of others keep theirs', () => { assert.notEqual(schistRock({}, '').key, beddedRock({}, '').key); assert.ok(!schistRock({}, '').after.includes('fwidth(u)')); for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url)).filter((f) => /^[a-z]+\.json$/.test(f) && f !== 'crownrange.json')) assert.ok(!/_vrachosschist|"abreast":\s*\d/.test(file(`routes/scenes/${f}`)), f); });
test('the ride: things of its own, known to the schema, nothing past the line', () => {
  for (const k of ['abreast', 'wideM', 'closeM', 'with']) assert.ok(SCENE_FIELDS.cattleDrove.keys.includes(k), k); const kit = JSON.parse(file('models/crownrange/street.json')), names = JSON.stringify(kit);
  for (const q of S.roadKit.items) { assert.ok(q.atM == null || (q.atM >= 0 && q.atM < 16110), q.asset); if (/^cr_/.test(q.asset)) assert.ok(names.includes(q.asset), q.asset); }
  assert.ok(S.finishView.pushM < 0, 'the camera stays behind the rider'); assert.ok(S.water.lakeReachM > 9000);
});
