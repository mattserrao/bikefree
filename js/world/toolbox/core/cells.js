// One big model cut into pieces by where its triangles lie, so that what is out of view, or too far off to be made out, is not drawn.
// The pieces share the model's corners and its material: each is only a shorter list of triangles, and one draw.
import * as THREE from '../../../../vendor/three.js';

/** mesh: with an index, holding still; cellOf(x, z) → a key; nearM: how far off (m, from the piece's own box) it is drawn at the most. → the pieces, [mesh] when there is only one. */
export function inCells(mesh, cellOf, nearM = Infinity) {
  const g = mesh.geometry, a = g.attributes.position, idx = g.index?.array, by = new Map(); if (!idx) return [mesh];
  for (let t = 0; t < idx.length; t += 3) { const i = idx[t], j = idx[t + 1], k = idx[t + 2], key = cellOf((a.getX(i) + a.getX(j) + a.getX(k)) / 3, (a.getZ(i) + a.getZ(j) + a.getZ(k)) / 3); let l = by.get(key); if (!l) by.set(key, l = []); l.push(i, j, k); }
  const v = new THREE.Vector3(), out = [];
  for (const l of by.values()) {
    const q = new THREE.BufferGeometry(); for (const n in g.attributes) q.setAttribute(n, g.attributes[n]); q.setIndex(new THREE.BufferAttribute(new idx.constructor(l), 1));
    const b = q.boundingBox = new THREE.Box3(); for (const i of l) b.expandByPoint(v.fromBufferAttribute(a, i)); q.boundingSphere = b.getBoundingSphere(new THREE.Sphere());
    const m = new THREE.Mesh(q, mesh.material); m.name = mesh.name; m.castShadow = mesh.castShadow; m.receiveShadow = mesh.receiveShadow; m.renderOrder = mesh.renderOrder; Object.assign(m.userData, mesh.userData, { nearM }); out.push(m);
  }
  return out;
}
/** Is the eye near enough to a piece? */
export const isNear = (m, eye) => { const b = m.geometry.boundingBox, r = m.userData.nearM; return !(r < Infinity) || Math.hypot(Math.max(0, b.min.x - eye.x, eye.x - b.max.x), Math.max(0, b.min.z - eye.z, eye.z - b.max.z)) < r; };

/** Two crowds of the same people, one fine, one plain (instanced meshes made from one list): each time it is asked, the fine one holds those nearer than nearM, the plain one those from there to farM; none behind the eye. */
export class NearCrowd {
  constructor(fine, plain, nearM, farM) { this.parts = [fine, plain].map((m) => { const A = [m.instanceMatrix, ...Object.values(m.geometry.attributes).filter((a) => a.isInstancedBufferAttribute)]; for (const a of A) a.setUsage(THREE.DynamicDrawUsage); m.frustumCulled = false; return { m, A, all: A.map((a) => a.array.slice()) }; }); this.n = fine.count; this.nearM = nearM; this.farM = farM; this.sum = null; }
  hide() { for (const { m } of this.parts) m.visible = false; this.sum = null; }
  tick(camera) {
    const e = camera.matrixWorld.elements, M = this.parts[0].all[0], x0 = e[12], z0 = e[14], L = Math.hypot(e[8], e[10]) || 1, fx = -e[8] / L, fz = -e[10] / L, pick = this.pick ||= new Uint8Array(this.n); let sum = 0;
    for (let i = 0; i < this.n; i++) { const dx = M[i * 16 + 12] - x0, dz = M[i * 16 + 14] - z0, d = Math.hypot(dx, dz), k = d > this.farM || d > 6 && dx * fx + dz * fz < d * .3 ? 0 : d < this.nearM ? 1 : 2; pick[i] = k; sum = (Math.imul(sum, 31) + k) | 0; } if (sum === this.sum) return; this.sum = sum;
    this.parts.forEach(({ m, A, all }, p) => { let n = 0; for (let i = 0; i < this.n; i++) if (pick[i] === p + 1) { A.forEach((a, j) => { const w = a.itemSize; for (let q = 0; q < w; q++) a.array[n * w + q] = all[j][i * w + q]; }); n++; } m.count = n; m.visible = n > 0; for (const a of A) { a.clearUpdateRanges(); if (n) a.addUpdateRange(0, n * a.itemSize); a.needsUpdate = true; } });
  }
}
