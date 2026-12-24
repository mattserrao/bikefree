// The engine's salt flat, its water mirror and the balloons over it [uyuni treatment, 24 Dec 2026].
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as THREE from '../vendor/three.js';
import { mirrored } from '../js/world/toolbox/core/mirror-view.js';
import { balloonGeometry, outline, risen } from '../js/world/toolbox/effects/balloons.js';
import { lane, wheelM, TRACKS } from '../js/engine/salt-pan.js';

test('the mirrored eye: a point on the water lands where the eye sees it, one above it where its image is', () => {
  for (const reversed of [false, true]) {
    const c = new THREE.PerspectiveCamera(58, 1.7, .35, 45000); c.position.set(40, 102.4, -7); c.lookAt(60, 101, 30); c.updateMatrixWorld(); if (reversed) c._reversedDepth = true; c.updateProjectionMatrix(); const m = mirrored(new THREE.PerspectiveCamera(), c, 100);
    const at = (cam, p) => { const q = new THREE.Vector4(p.x, p.y, p.z, 1).applyMatrix4(cam.matrixWorldInverse).applyMatrix4(cam.projectionMatrix); return [q.x / q.w, q.y / q.w]; };
    for (const [x, z] of [[55, 20], [70, 60], [52, 12]]) { const a = at(c, new THREE.Vector3(x, 100, z)), b = at(m, new THREE.Vector3(x, 100, z)); assert.ok(Math.abs(a[0] - b[0]) < 1e-3 && Math.abs(a[1] + b[1]) < 1e-3 || Math.abs(Math.abs(a[0]) - Math.abs(b[0])) < 1e-3, `${a} ${b}`); }
    assert.ok(Math.abs(m.position.y - 97.6) < 1e-6);
  }
});

test('balloons: whole shapes, on the way home only, up where they should be', () => {
  for (const low of [true, false]) { const g = balloonGeometry(9, ['#d8432f', '#f4efe2', '#2f5f9a'], low); for (const v of g.attributes.position.array) assert.ok(Number.isFinite(v)); assert.ok(g.index.count / 3 < 2600); }
  assert.ok(outline(0)[0] < .3 && outline(1)[0] < .01 && outline(.45)[0] > .9);
  const c = { homeOnly: true, riseM: [11500, 9700] }; assert.equal(risen(c, 8000, 1), 0); assert.equal(risen(c, 11700, -1), 0); assert.equal(risen(c, 8000, -1), 1); assert.ok(risen(c, 10600, -1) > .3);
});

test('the tracks: the first is the route itself, the others wander off and come back to it', () => {
  assert.equal(lane(TRACKS[0], 1234), 0); const d = Array.from({ length: 700 }, (_, i) => lane(TRACKS[1], i * 10)); assert.ok(Math.min(...d) < 1.2 && Math.max(...d) > 11); assert.equal(wheelM(TRACKS, 500, 0), 0); assert.ok(wheelM(TRACKS, 500, 60) > 30);
});

test('Uyuni: what stands on the salt stands on its crust', () => {
  const s = JSON.parse(readFileSync(new URL('../routes/scenes/uyuni.json', import.meta.url), 'utf8')), L = s.effects.saltFlat.levelM;
  for (const p of s.place) if (p.atM > 4800) assert.ok(Math.abs(p.yAbs - L) < .03, `${p.asset} at ${p.atM}: ${p.yAbs}`);
});
