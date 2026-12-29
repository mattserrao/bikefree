// [siena treatment, 24 Dec 2026] the thrown flags, the ripe wheat, the white road, people at a place on the map, models shown on a part of the ride; off for every route that does not ask
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync } from 'node:fs'; import * as THREE from '../vendor/three.js';
import { FlagToss, silk, tossAt } from '../js/world/toolbox/effects/flag-toss.js'; import { RoadsidePeople } from '../js/world/toolbox/life/roadside-people.js'; import { placeKitAssets } from '../js/world/toolbox/city/kit-place.js'; import { FIELD_GLSL, softPlough } from '../js/engine/land-fields.js'; import { ENGINE_ROUTES } from '../js/engine/routes.js';

test('a flag stays in the hand, flies up and comes back to it', () => {
  let top = 0; for (let t = 0; t < 12.8; t += .05) { const [y] = tossAt(t, 15); assert.ok(y >= 0 && y <= 15 + 1e-9); top = Math.max(top, y); } assert.ok(top > 14.5); assert.equal(tossAt(0, 15)[0], 0);
  const s = silk(1.7); assert.equal(s.length % 3, 0); assert.ok(s.some((q) => q[2] === 0) && s.some((q) => q[2] === 1));
  const F = new FlagToss(new THREE.Group(), [{ lat: 1, lon: 2, yM: 300, count: 5 }], { toLocal: () => ({ x: 0, z: 0 }) }); assert.equal(F.parts.length, 2); F.tick(.1); F.dispose();
});
test('a pinned model shows only while the ride is on its metres', () => {
  const g = new THREE.BoxGeometry(1, 1, 1).toNonIndexed(), P = placeKitAssets(new Map([['a', g]]), [{ asset: 'a', x: 0, z: 0, yAbs: 0, rideM: [100, 200] }], { sAt: (x) => x }), cam = (x) => ({ position: new THREE.Vector3(x, 0, 0) }), n = () => P.sets[0].meshes[0].count;
  P.tick(cam(150), true); assert.equal(n(), 1); P.tick(cam(250), true); assert.equal(n(), 0); P.tick(cam(NaN), true); assert.equal(n(), 0);
});
test('the softened furrows change the shader in all three places', () => { const s = softPlough(.2); assert.notEqual(s, FIELD_GLSL); assert.ok(s.includes('near * 0.180)') && s.includes('* -0.110 * near') && s.includes('near * 0.200)')); });
test('only Siena takes them', () => {
  for (const [id, r] of Object.entries(ENGINE_ROUTES)) if (id !== 'siena' && id !== 'songkul') assert.ok((!r.road?.dusty || id === 'buttevalley' || id === 'swartberg' || id === 'dades' || id === 'hellsgate' || id === 'iten' || id === 'cairo' || id === 'sleepyhollow') && !r.ground?.fields?.ripe && (id === 'dades' || r.ground?.fields?.clods == null), id);
  const S = JSON.parse(readFileSync(new URL('../routes/scenes/siena.json', import.meta.url))); assert.equal(S.flagToss.length, 3); assert.ok(S.roadsidePeople.filter((q) => q.at).length > 40); assert.ok(typeof RoadsidePeople === 'function');
});
