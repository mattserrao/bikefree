// [perf pass, 8 Dec] Far versions of merged landmark cells (js/world/toolbox/core/geo-lod.js)
import { test } from 'node:test';
import assert from 'node:assert/strict';
import * as THREE from '../vendor/three.js';
import { GeoLods, LOD_ERRORS, lodDistance, PX_RAD, PX_SHARE, FAR_M } from '../js/world/toolbox/core/geo-lod.js';

// a cell: a dense hill (simplifies well) and a scatter of small posts (pruned away at a coarse error)
function cell() {
  const g = new THREE.PlaneGeometry(400, 400, 120, 120); g.rotateX(-Math.PI / 2);
  const p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, Math.sin(p.getX(i) / 60) * 8 + Math.cos(p.getZ(i) / 45) * 6);
  const parts = [g];
  for (let k = 0; k < 300; k++) { const b = new THREE.BoxGeometry(.3, 1.2, .3); b.translate((k % 20) * 15 - 150, 10, Math.floor(k / 20) * 15 - 150); parts.push(b.toNonIndexed()); }
  const merged = new THREE.BufferGeometry();
  const pos = [], idx = []; let base = 0;
  for (const q of parts) { const a = q.attributes.position; for (let i = 0; i < a.count; i++) pos.push(a.getX(i), a.getY(i), a.getZ(i)); if (q.index) for (const i of q.index.array) idx.push(i + base); else for (let i = 0; i < a.count; i++) idx.push(i + base); base += a.count; }
  merged.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); merged.setAttribute('normal', new THREE.Float32BufferAttribute(new Array(pos.length).fill(0), 3));
  merged.setIndex(new THREE.Uint32BufferAttribute(idx, 1)); merged.computeBoundingBox(); merged.computeBoundingSphere();
  return new THREE.Mesh(merged, new THREE.MeshBasicMaterial());
}
const settle = () => new Promise((r) => setTimeout(r, 300));

test('geo lods: a level shows only where its error is under ~0.6 px', () => {
  for (const e of LOD_ERRORS) assert.ok(Math.abs(lodDistance(e) * PX_RAD * PX_SHARE - e) < 1e-9);
  assert.ok(lodDistance(LOD_ERRORS[0]) > 300, 'the first level well off the road');
});

test('geo lods: levels made, fewer triangles, sharing the cell\'s vertex buffers; swapped by distance', async () => {
  const m = cell(), base = m.geometry, n0 = base.index.count / 3;
  const L = new GeoLods(); L.add(m);
  for (let i = 0; i < 40 && L.queue.length + (L._busy ? 1 : 0); i++) await settle();
  const c = L.cells[0];
  assert.ok(c.levels.length >= 2, 'at least one far level');
  for (const lg of c.levels.slice(1)) { assert.ok(lg.index.count / 3 < n0 * .8); assert.equal(lg.attributes.position, base.attributes.position); }
  const cam = new THREE.PerspectiveCamera(); cam.position.set(0, 2, 0); cam.updateMatrixWorld();
  L.update(cam); assert.equal(m.geometry, base, 'near: the full cell');
  cam.position.set(0, 2, 200 + lodDistance(c.levels.at(-1).userData.lodErr) + 10); cam.updateMatrixWorld();
  // ([10 Dec, memory pass] past FAR_M: the compact copy of that level — fewer vertices, the same triangles — and the
  //  full geometry let go on the GPU (its arrays kept); back within NEAR_M, the full cell again)
  let freed = 0; base.addEventListener('dispose', () => freed++);
  const far = Math.max(lodDistance(c.levels.at(-1).userData.lodErr), FAR_M) + 300;
  cam.position.set(0, 2, 200 + far); cam.updateMatrixWorld();
  L.update(cam);   // (no renderer: made, not uploaded)
  const cg = c.compact.at(-1);
  assert.ok(cg?.userData.compact, 'a compact copy of the coarsest level');
  assert.equal(m.geometry, cg, 'far: the compact copy');
  assert.equal(cg.index.count, c.levels.at(-1).index.count);
  assert.ok(cg.attributes.position.count < base.attributes.position.count * .8, 'only the vertices it uses');
  assert.ok(freed >= 1, 'the full cell let go on the GPU'); assert.ok(base.attributes.position.array, 'its arrays kept');
  cam.position.set(0, 2, 0); cam.updateMatrixWorld(); L.update(cam);
  assert.equal(m.geometry, base, 'near again: the full cell');
  // disposing the lods never frees the base's arrays (three frees a disposed geometry's attributes)
  L.dispose(); assert.equal(m.geometry, base); assert.ok(base.attributes.position.array);
});
