// The light that goes from late sun to the blue hour in one ride (js/engine/ride-light.js), the city's lamps with it (toolbox/city/live-light.js) and the fly-past (toolbox/effects/flypast.js).
import test from 'node:test';
import assert from 'node:assert/strict';
import * as THREE from '../vendor/three.js';
import { RideLight, fullKeys, spanAt, between } from '../js/engine/ride-light.js';
import { G, SUN } from '../js/engine/lit.js';
import { ENGINE_ROUTES } from '../js/engine/routes.js';
import { feedLamps } from '../js/world/toolbox/city/live-light.js';
import { StreetLight } from '../js/world/toolbox/city/street-light.js';
import { Flypast, trailOf } from '../js/world/toolbox/effects/flypast.js';

test('ride light: keys go on from one another, the span is found, no step of a whole lap can be seen', async () => {
  assert.equal(between(1, 3, .5), 2); assert.deepEqual(between([0, 2], [2, 4], .5), [1, 3]); const own = ENGINE_ROUTES.paris, K = fullKeys(own.look, own.rideLight.keys); assert.equal(K.at(-1).look.dusk, 1); assert.equal(K[0].look.exp, own.look.exp); assert.deepEqual(spanAt(K, 0), [0, 0]); assert.deepEqual(spanAt(K, 1e5), [K.length - 2, 1]);
  const w = { looks: { own: { ...own.look } }, lookKey2: 'own', s: 0, route: { turnS: 16170, dist: [0, 16170] }, _setLook() { const l = this.look2 = this.looks.own, e = l.sun[0] * Math.PI / 180, a = l.sun[1] * Math.PI / 180; SUN.set(Math.sin(a) * Math.cos(e), Math.sin(e), -Math.cos(a) * Math.cos(e)); }, _light() { this.L.sky(); }, _sunLight() {} };
  w.L = new RideLight(w, own.rideLight); await w.L.prepare(); const F = THREE.DataUtils.fromHalfFloat, mean = () => { const h = G.uSky.value.image.data; let s = 0; for (let i = 0; i < h.length; i += 16) s += F(h[i]) * .3 + F(h[i + 1]) * .6 + F(h[i + 2]) * .1; return s; };
  let was = mean(), first = was, lamps = 0; for (let s = 0; s < 16170; s += 6) { w.s = s; w.L.frame(); const m = mean(); assert.ok(m > 0 && Math.abs(Math.log(m / was)) < .03, `${s} m: the sky jumps`); assert.ok(w.look2.lamps >= lamps - 1e-9); lamps = w.look2.lamps; was = m; } assert.ok(was < first * .4 && lamps === 1);
});
test('lamps: a kit\'s own glow or a lamp by its name, and no black road between two', () => {
  const L = new StreetLight({ x0: 0, z0: 0, x1: 200, z1: 40 }, { cellM: 2 }), n = feedLamps(L, { list: [{ asset: 'lamp_x', x: 10, y: 0, z: 20 }, { asset: 'bench', x: 60, y: 0, z: 20 }], kit: { glow: {}, get: () => null }, frameAt: (s) => ({ x: s, z: 20 }), end: 200, fill: { min: .5, r: 12 } }); assert.equal(n, 1); assert.equal(L.src.length, 1); L.ground(() => 0); L.bake(); for (let x = 20; x < 190; x += 10) assert.ok(L.at(x, 20) > .3);
});
test('fly-past: nine, three colours, once a lap, over by itself', () => {
  assert.deepEqual([0, 1, 2].map((c) => Array.from({ length: 9 }, (_, i) => trailOf(i)).filter((q) => q === c).length), [3, 3, 3]); const F = new Flypast(new THREE.Group(), { fromM: 500, atM: 700, lingerS: 5 }, { frameAt: () => ({ x: 0, y: 0, z: 0, fx: 1, fz: 0 }) }); let n = 0, on = false; for (let s = 400; s < 3000; s += .8) { F.tick(.08, { fov: 60 }, 900, s); if (F.trail.visible && !on) n++; on = F.trail.visible; } assert.equal(n, 1); assert.equal(on, false); F.dispose();
});
