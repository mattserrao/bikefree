// [culling, 4 Dec 2026] (user: "Review the non-screen-culled areas and propose action" → "Proceed" — Project doc
// claude/culling-review-2026-12-04.md): the pools and route-long meshes that were drawn whole, off screen too.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as THREE from '../vendor/three.js';
import { chunkAlong } from '../js/world/toolbox/core/chunk-mesh.js';
import { inView } from '../js/world/toolbox/core/in-view.js';

const read = (p) => readFileSync(new URL(`../${p}`, import.meta.url), 'utf8');

/** A straight ribbon along +x, `len` metres of 4 m quads. */
function ribbon(len) {
  const n = len / 4 + 1, pos = new Float32Array(n * 2 * 3), idx = [];
  for (let i = 0; i < n; i++) { pos.set([i * 4, 0, -3, i * 4, 0, 3], i * 6); if (i < n - 1) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setIndex(idx);
  return new THREE.Mesh(g, new THREE.MeshBasicMaterial());
}

test('chunkAlong: a route-long mesh becomes culled pieces, each with its own bounds, sharing material and buffers', () => {
  const m = chunkAlong(ribbon(10000), 3000);
  const pieces = [m, ...m.children];
  assert.ok(pieces.length >= 4, `pieces: ${pieces.length}`);
  assert.equal(pieces.reduce((a, p) => a + p.geometry.index.count, 0), (10000 / 4) * 6);   // no triangle lost
  for (const p of pieces) {
    assert.equal(p.frustumCulled, true);
    assert.equal(p.material, m.material);
    assert.equal(p.geometry.attributes.position, m.geometry.attributes.position);
    assert.ok(p.geometry.boundingSphere.radius < 1600, `radius ${p.geometry.boundingSphere.radius}`);   // its own, not the route's
  }
  const swap = new THREE.MeshBasicMaterial(); m.material = swap;
  assert.ok(m.children.every((c) => c.material === swap));
});

test('inView: off unless a frame set it; then behind the camera is left out, beside it kept', () => {
  inView.frame(null);
  assert.equal(inView.sees(0, 0, 1000), true);
  const cam = new THREE.PerspectiveCamera(60, 16 / 9, .1, 5000); cam.position.set(0, 2, 0); cam.lookAt(0, 2, -10);
  inView.frame(cam);
  assert.equal(inView.sees(0, 1, -50), true);    // ahead
  assert.equal(inView.sees(0, 1, 60), false);    // behind
  assert.equal(inView.sees(0, 1, 3), true);      // right beside: kept
  inView.frame(null);
});

test('the pools test the view as they pack: people, cars, parked cars, old-growth near trunks; Spill culls', () => {
  assert.match(read('js/world/toolbox/life/figures/people.js'), /if \(!inView\.sees\(x, y \+ \.9, z/);
  assert.match(read('js/world/toolbox/city/life.js'), /if \(!inView\.sees\(a\.x/);
  assert.match(read('js/world/toolbox/life/traffic.js'), /PARK_DRAW_M \* PARK_DRAW_M \|\| !inView\.sees/);
  assert.match(read('js/world/toolbox/vegetation/old-growth.js'), /inView\.sees\(t\.x, t\.y \+ 4/);
  assert.doesNotMatch(read('js/world/graph/tile-builder.js'), /m\.name = 'Spill'[^\n]*frustumCulled = false/);
  for (const f of ['graph-world', 'world', 'endless-world']) assert.match(read(`js/world/${f}.js`), /inView\.frame\(this\.camera\)/);
});
