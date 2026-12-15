// [1.4.0] (owner: "Shadow on bike is stuttering / flashing", Pico on High) the reflection capture leaves the frame's shadow
// map to the frame: a map asked for (needsUpdate) isn't drawn — and used up — by a capture that hides the rider.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import * as THREE from '../vendor/three.js';
import { ReflectProbe } from '../js/world/toolbox/atmosphere/reflect-probe.js';

test('a capture frame: the shadow map isn\'t drawn with the rider hidden; it waits for the frame\'s own draw', () => {
  const P = new ReflectProbe();
  const seen = [];
  const rider = new THREE.Group();
  const renderer = { shadowMap: { autoUpdate: false, needsUpdate: true }, getRenderTarget: () => null, setRenderTarget() {},
    render() { seen.push({ shadowDrawn: this.shadowMap.needsUpdate || this.shadowMap.autoUpdate, riderShown: rider.visible }); } };
  const camera = new THREE.PerspectiveCamera();
  P.update(renderer, new THREE.Scene(), camera, [rider]);
  assert.equal(seen.length, 1, 'a face captured');
  assert.deepEqual(seen[0], { shadowDrawn: false, riderShown: false }, 'no shadow map drawn without the rider');
  assert.equal(renderer.shadowMap.needsUpdate, true, 'still asked for, for the frame');
  assert.equal(rider.visible, true);
});

test('[1.4.0] a race\'s bunch on the full rider model (owner: "They need to be on the modern model")', async () => {
  const { RACE_NEAR } = await import('../js/world/toolbox/life/race-riders.js');
  assert.ok(RACE_NEAR.low >= 8 && RACE_NEAR.balanced >= 16 && RACE_NEAR.high >= 16);
});
