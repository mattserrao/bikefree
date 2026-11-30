// [perf wave B, #6] The tiles' ground, roads, paint and road sides drawn as one batch per material (three's BatchedMesh:
// one multi-draw call, each tile still culled on its own), not one mesh per tile per material — CNY at Camillus had 93
// of its 261 draw calls on these, ~1.7 k triangles each (one material ~400 a draw).
//
// The tile's own mesh stays the source of truth: it keeps its place in the group, its geometry, its name (the QC tools,
// the bake), but leaves the camera's layer (SOURCE_LAYER instead): the main view, the reflection and the live shadow
// draw the batch; the bake, which enables its own occluder layer on the meshes it draws, still draws the tile meshes.
// The batch is left out of the bake (userData.bake = false).
//
// Laptops and desktops only (phones: the batch keeps its arrays on the CPU for its partial uploads — memory a phone is
// short of). Off with ?nobatch=1, and under the QC tools (?qc=1: they raycast the tiles' own meshes).
//
//   const B = new TileBatcher(group, { on });   B.add(mesh) → true if batched;  B.update(mesh) (its geometry changed in
//   place);  B.remove(mesh);  B.dispose()
import * as THREE from '../../../vendor/three.js';

export const SOURCE_LAYER = 6;
const _I = new THREE.Matrix4();

export class TileBatcher {
  constructor(group, { on = true } = {}) {
    this.group = group; this.on = on;
    this.batches = new Map();   // key → { bm, key }
    this.of = new Map();        // source mesh → { b, gid, iid }
    this.stats = { batches: 0, meshes: 0 };
  }
  _key(mesh) {
    const g = mesh.geometry;
    return `${mesh.material.uuid}|${Object.keys(g.attributes).sort().join(',')}|${g.index ? 'i' : 'n'}|${mesh.castShadow ? 1 : 0}${mesh.receiveShadow ? 1 : 0}|${mesh.renderOrder}`;
  }
  /** Batch a tile mesh (false: left as it is — off, not a plain static mesh, or not at the origin). */
  add(mesh) {
    if (!this.on || !mesh?.isMesh || mesh.isInstancedMesh || mesh.isBatchedMesh || Array.isArray(mesh.material) || this.of.has(mesh)) return false;
    const g = mesh.geometry, pos = g.attributes.position;
    if (!pos?.array || (g.index && !g.index.array) || Object.values(g.attributes).some((a) => !a.array || a.isInterleavedBufferAttribute)) return false;
    mesh.updateMatrixWorld(true);
    if (!mesh.matrixWorld.equals(_I)) return false;   // (the shaders' own world position: identity only)
    const key = this._key(mesh);
    let b = this.batches.get(key);
    const nv = pos.count, ni = g.index ? g.index.count : 0;
    if (!b) {
      const bm = new THREE.BatchedMesh(32, Math.max(65536, nv * 16), g.index ? Math.max(196608, ni * 16) : 0, mesh.material);
      bm.name = `Tile batch: ${mesh.name || mesh.material.name || mesh.material.type}`;
      bm.castShadow = mesh.castShadow; bm.receiveShadow = mesh.receiveShadow; bm.renderOrder = mesh.renderOrder;
      bm.frustumCulled = false; bm.perObjectFrustumCulled = true; bm.sortObjects = !!mesh.material.transparent;
      bm.userData.bake = false; bm.userData.tileBatch = true;
      b = { bm, key, n: 0 };
      this.batches.set(key, b); this.group.add(bm); this.stats.batches++;
    }
    this._room(b, nv, ni);
    let gid;
    try { gid = b.bm.addGeometry(g); } catch (e) { console.warn('tile batch:', e.message); return false; }
    const iid = b.bm.addInstance(gid);
    this.of.set(mesh, { b, gid, iid, nv, ni });
    b.n++; this.stats.meshes++;
    mesh.layers.set(SOURCE_LAYER);
    return true;
  }
  /** Room for one more geometry of nv vertices / ni indices: compacted first, then the buffers doubled. */
  _room(b, nv, ni) {
    const bm = b.bm;
    if (bm._availableInstanceIds?.length === 0 && bm.instanceCount >= bm.maxInstanceCount) bm.setInstanceCount(Math.ceil(bm.maxInstanceCount * 2));
    const fits = () => bm._nextVertexStart + nv <= bm._maxVertexCount && (!ni || bm._nextIndexStart + ni <= bm._maxIndexCount);
    if (fits()) return;
    bm.optimize();
    if (fits()) return;
    let V = bm._maxVertexCount, I = bm._maxIndexCount;
    while (bm._nextVertexStart + nv > V) V *= 2;
    while (ni && bm._nextIndexStart + ni > I) I *= 2;
    bm.setGeometrySize(V, I);
  }
  /** A source mesh's geometry changed in place (the canal's cut): the batch's copy written again. */
  update(mesh) {
    const r = this.of.get(mesh); if (!r) return;
    const g = mesh.geometry;
    if (g.attributes.position.count > r.nv || (g.index && g.index.count > r.ni)) { this.remove(mesh); this.add(mesh); return; }
    r.b.bm.setGeometryAt(r.gid, g);
  }
  remove(mesh) {
    const r = this.of.get(mesh); if (!r) return;
    this.of.delete(mesh); this.stats.meshes--;
    r.b.bm.deleteGeometry(r.gid);   // (and its instance)
    if (--r.b.n === 0) { this.group.remove(r.b.bm); r.b.bm.dispose(); this.batches.delete(r.b.key); this.stats.batches--; }
    mesh.layers.set(0);
  }
  dispose() {
    for (const b of this.batches.values()) { this.group.remove(b.bm); b.bm.dispose(); }
    this.batches.clear(); this.of.clear();
  }
}
