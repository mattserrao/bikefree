// What London left in the toolbox: the bridge that opens (city/drawbridge.js), British building styles (city/kinds-britain.js), a road's own colour (js/engine/one-road.js), a river that follows the evening (city/river-lights.js). [london treatment, 23 Dec 2026]
import test from 'node:test';
import assert from 'node:assert/strict';
import * as THREE from '../vendor/three.js';
import { step } from '../js/world/toolbox/city/drawbridge.js';
import { BRITAIN } from '../js/world/toolbox/city/kinds-britain.js';
import { KINDS } from '../js/world/toolbox/city/city-blocks.js';
import { ONE_PARS, onePars, oneKey } from '../js/engine/one-road.js';
import { followEvening } from '../js/world/toolbox/city/river-lights.js';

test('the bridge opens for the rider, the ship waits for it, and it never shuts on the ship', () => {
  const cfg = { fromM: 100, toM: 300, secs: 12, ship: { gateM: 60, clearM: 200, mps: 6 } }; let st = { open: 0, ship: 0 }; const run = (s, n) => { for (let i = 0; i < n * 10; i++) { const was = st; st = step(st, cfg, s, .1, 400); assert.ok(st.open >= 0 && st.open <= 1 && st.ship <= 400); if (st.ship > 60.7 && st.ship < 200) assert.ok(st.open > .69, `ship at ${st.ship}, open ${st.open}`); assert.ok(st.ship >= was.ship || st.ship === 0); } };
  run(50, 5); assert.deepEqual(st, { open: 0, ship: 0 }); run(150, 14); assert.equal(st.open, 1); assert.ok(st.ship > 60); run(310, 6); assert.equal(st.open, 1); run(310, 60); assert.deepEqual(st, { open: 0, ship: 0 });
  st = { open: 0, ship: 0 }; for (let i = 0; i < 300; i++) st = step(st, { fromM: 0, toM: 9 }, 5, .1); assert.equal(st.open, 1);      // (one without a ship)
});
test('British styles: whole, drawn without balconies or shutters, and none of them another\'s name', () => {
  for (const [k, v] of Object.entries(BRITAIN)) { assert.ok(k.startsWith('gb-')); assert.equal(KINDS[k], v); assert.ok(Math.abs(v.mix.reduce((a, q) => a + q[1], 0) - 1) < 1e-6); assert.ok(v.minM < v.maxM && v.walls.length > 2); for (const [t] of v.mix) assert.ok(t < 8.9 || t > 9.15, `${k}: ${t}`); }
});
test('a road\'s own colour is in the shader of a scene that asks, and only there', () => {
  assert.equal(onePars({ road: { one: 1 } }), ONE_PARS); assert.equal(oneKey({ road: {} }), ''); const s = { road: { one: 1, colour: [[0, 850, '#a8604c'], [900, 1000, '#ffffff']] } }, g = onePars(s); assert.ok(g.length > ONE_PARS.length && g.includes('step(0.0, s) * step(s, 850.0)')); assert.notEqual(oneKey(s), oneKey({ road: { colour: [[0, 850, '#a8604d']] } }));
});
test('the river holds the day\'s sky first and the evening\'s after', () => {
  let dusk = 0; const m = { uniforms: { uRlTop: { value: new THREE.Color('#000040') }, uRlHor: { value: new THREE.Color('#400000') }, uRlK: { value: 1 }, uRlBox: { value: new THREE.Vector4(1, 2, 3, 4) } } }; followEvening(m, { day: ['#ffffff', '#ffffff'], k: 1 }, () => dusk);
  assert.equal(m.uniforms.uRlTop.value.r, 1); assert.ok(m.uniforms.uRlK.value < .1 && m.uniforms.uRlBox.value.x > 1e6); dusk = 1; assert.ok(m.uniforms.uRlTop.value.r < .001 && m.uniforms.uRlK.value > .99 && m.uniforms.uRlBox.value.x === 1);
});
