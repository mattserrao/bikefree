// [hetch hetchy treatment, 24 Dec 2026] What the lap round the reservoir promises: clean granite only where a route asks, falls that run downhill under the bridges, a day that ends where it began, no camera turn that looks past its sight.
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
globalThis.document ||= { createElement: () => ({ getContext: () => null }) };
const { ENGINE_ROUTES } = await import('../js/engine/routes.js'), { slabUniforms, slabGround } = await import('../js/engine/slab-granite.js'), { rowsOf } = await import('../js/world/toolbox/landscape/step-falls.js'), { fullKeys } = await import('../js/engine/ride-light.js'), { kindOf } = await import('../js/engine/species.js');
const read = (f) => fs.readFileSync(new URL(`../${f}`, import.meta.url), 'utf8'), S = JSON.parse(read('routes/scenes/hetchhetchy.json')), O = ENGINE_ROUTES.hetchhetchy;

test('clean granite: off unless a route asks', () => {
  assert.deepEqual(slabUniforms({ rock: '#888' }), {}); assert.deepEqual(slabGround({}), { key: '', pars: '', late: '' }); const U = slabUniforms({ rock: '#888', slab: O.ground.slab }); assert.equal(slabGround(U).key, '-slab');
  assert.deepEqual(Object.entries(ENGINE_ROUTES).filter(([, o]) => o.ground?.slab).map(([id]) => id), ['sacalobra', 'haivan', 'hetchhetchy', 'dalsnibba', 'alpedhuez', 'angliru', 'tremola', 'furka', 'meteora', 'olympus']);
});
test('every fall runs downhill, and passes under its bridge', () => {
  for (const f of S.stepFalls) { const R = rowsOf(f.line, f.bedM); for (let i = 1; i < R.length; i++) assert.ok(R[i].y <= R[i - 1].y + 1e-6 && R[i].s >= R[i - 1].s - 1e-6, `${f.name} row ${i}`); assert.ok(S.bridges.some((b) => b.name.startsWith(f.name)), f.name); }
  assert.ok(S.stepFalls[0].flood > .5 && S.stepFalls[0].bow);
});
test('the lap’s light comes back to where it began', () => {
  const K = fullKeys(O.look, O.rideLight.keys), a = K[0].look, b = K.at(-1).look; for (const k of ['sun', 'deck', 'sunK', 'exp', 'haze', 'sat', 'wet', 'storm', 'hi', 'lo']) assert.deepEqual(b[k], a[k], k); assert.ok(O.rideLight.round);
});
test('start and finish on the dam; the tunnel and the trees the engine draws are the scene’s', () => {
  const d = S.bridges.find((b) => b.style === 'dam'), t = S.mountainRoad.tunnels[0]; assert.ok(S.raceDay.finishM > d.fromM && S.raceDay.finishM < d.toM); assert.deepEqual([t.fromM, t.toM], [O.bore.fromM, O.bore.toM]); for (const k of Object.values(O.trees)) assert.ok(kindOf(k), k);
});
test('past the falls the shore is wild: no people, no signs, nothing built but bridges', () => {
  for (const q of [...S.roadsidePeople, ...S.raceDay.crowd.map((c) => ({ atM: c.toM })), ...S.visitors.spots]) assert.ok(q.atM < 3700, String(q.atM)); assert.equal(S.boards.length + S.signs.length, 0); assert.ok(S.place.every((q) => /^hh_/.test(q.asset)));
});
test('the shared list of camera turns is the scene’s', () => assert.deepEqual(JSON.parse(read('tools/sights/glances.json')).hetchhetchy, S.glances));
