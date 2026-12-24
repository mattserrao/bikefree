// People at one place beside any road (toolbox/life/roadside-people.js) and the river that runs over stones (details.js "riffle"): Pico de Águila's.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as THREE from '../vendor/three.js';
import { RoadsidePeople, group, POSES } from '../js/world/toolbox/life/roadside-people.js';
import { randomSequence } from '../js/world/toolbox/core/random.js';
import { CLIP } from '../js/world/toolbox/life/figures/people.js';
import { townStretches } from '../js/engine/shoulder.js';

const S = JSON.parse(readFileSync(new URL('../routes/scenes/picodeaguila.json', import.meta.url)));
test('a group: apart from one another, off the road, its own poses', () => {
  for (const pose of Object.keys(POSES)) { const G = group({ lat: [3, 9], count: 10, pose, face: 'around' }, randomSequence(3)); assert.equal(G.length, 10); for (const p of G) { assert.ok(p.l >= 4.4 && Math.abs(p.s) <= 5); assert.ok(CLIP[p.clip] != null, p.clip); assert.ok(POSES[pose].some(([c]) => c === p.clip)); }
    for (let i = 0; i < 10; i++) for (let j = 0; j < i; j++) assert.ok(Math.hypot(G[i].s - G[j].s, G[i].l - G[j].l) >= .62); }
});
test('they stand on the ground, on a deck, in the water to the waist; nobody else in the river', () => {
  const frameAt = (s) => ({ x: s, z: 0, y: 10, fx: 1, fz: 0 }), o = { frameAt, heightAt: () => 9.6, waterAt: (x, z) => (z < -20 ? 10.1 : -Infinity), uTime: { value: 0 } };
  const P = new RoadsidePeople(new THREE.Group(), [{ atM: 0, side: 'right', lat: 8, count: 4 }, { atM: 0, side: 'left', lat: [24, 30], count: 5, pose: 'swim', kids: 0 }, { atM: 0, side: 'left', lat: [24, 30], count: 5 }, { atM: 40, side: 'left', lat: 8, count: 3, roadYM: -.9 }], o);
  assert.equal(P.people.length, 12); assert.ok(P.people.filter((p) => p.z > 0).every((p) => p.y >= 9.6 && p.y < 9.8)); assert.ok(P.people.filter((p) => p.swim).every((p) => Math.abs(p.y - 9.4) < 1e-9)); assert.ok(P.people.filter((p) => p.x > 30).every((p) => Math.abs(p.y - 9.1) < 1e-9)); P.tick(.02, { x: 0, y: 12, z: 0 }); P.dispose();
});
test('Pico de Águila: people where the owner missed them, KM18\'s streets gone, one line on a country road', () => {
  const near = (a, b) => S.roadsidePeople.filter((q) => q.atM >= a && q.atM <= b).reduce((n, q) => n + q.count, 0); assert.ok(near(0, 130) >= 30, 'the start'); assert.ok(near(7070, 7350) >= 40, 'La Vorágine'); assert.ok(near(13560, 13720) >= 80, 'the summit');
  const wide = townStretches(S).filter(([a, b]) => a >= 4000 && !S.oldTown.stretches.some((o) => o.fromM <= a && o.toM >= b)); assert.deepEqual(wide, []); assert.ok(S.streams[0].riffle > 0 && S.streams[0].path.length > 60);
});
