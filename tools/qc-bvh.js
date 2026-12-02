// Fast raycasts for the in-page QC checks (tools/qc-map.js, tools/qc-endless.js): every mesh gets a BVH
// (three-mesh-bvh, the same as tools/qc-clipping.js) and one raycaster casts against a coarse grid of their
// bounds, so a check can fire thousands of rays over a whole map. The preview pages map "three-mesh-bvh" in
// their import maps; without it (or outside a page) the caster falls back to plain three.js raycasts.
//
//   const cast = await bvhCaster(T, meshes, { cell: 64 });
//   cast.down(x, y0, z, far)   → the first hit straight down from (x, y0, z): { point, object, distance } | null
//   cast.any(x, y0, z, far)    → true if anything is hit (first hit only)
//   cast.boxHits(min, max)     → the meshes whose triangles cut a world-space box (the clipping checks)
//   cast.stats                 → { meshes, built, rays, ms }
let BVH = null;
async function lib() {
  if (BVH !== null) return BVH;
  try { BVH = await import('three-mesh-bvh'); } catch { BVH = false; }
  return BVH;
}

export async function bvhCaster(T, meshes, { cell = 64 } = {}) {
  const B = await lib(), t0 = performance.now(), grid = new Map(), stats = { meshes: meshes.length, built: 0, rays: 0, ms: 0, bvh: !!B };
  const box = new T.Box3();
  for (const o of meshes) {
    const g = o.geometry;
    if (!g?.attributes?.position) continue;
    if (B && !g.boundsTree && !o.isInstancedMesh && !o.isSkinnedMesh) {
      try { g.boundsTree = new B.MeshBVH(g, { maxLeafSize: 12 }); stats.built++; } catch { /* a degenerate geometry: plain raycasts */ }
    }
    if (g.boundsTree && B) o.raycast = B.acceleratedRaycast;
    o.updateWorldMatrix(true, false);
    if (!g.boundingBox) g.computeBoundingBox();
    box.copy(g.boundingBox).applyMatrix4(o.matrixWorld);
    for (let x = Math.floor(box.min.x / cell); x <= Math.floor(box.max.x / cell); x++) for (let z = Math.floor(box.min.z / cell); z <= Math.floor(box.max.z / cell); z++) {
      const k = `${x},${z}`; if (!grid.has(k)) grid.set(k, []); grid.get(k).push(o);
    }
  }
  stats.ms = Math.round(performance.now() - t0);
  const rc = new T.Raycaster(), down = new T.Vector3(0, -1, 0), from = new T.Vector3();
  rc.firstHitOnly = true;
  const upv = new T.Vector3(0, 1, 0);
  const cast = (x, y0, z, far, dir = down) => {
    stats.rays++;
    rc.set(from.set(x, y0, z), dir); rc.far = far;
    let best = null;
    for (const o of grid.get(`${Math.floor(x / cell)},${Math.floor(z / cell)}`) || []) {
      let h; try { h = rc.intersectObject(o, false)[0]; } catch { continue; }
      if (h && (!best || h.distance < best.distance)) best = h;
    }
    return best;
  };
  // [2 Dec, the clipping checks on graph maps] the meshes whose triangles cut a world-space box (min, max: {x, y, z}) —
  // the BVH's own box test in each mesh's frame (an oriented box there), the mesh's bounds first
  const wb = new T.Box3(), ob = new T.Box3(), inv = new T.Matrix4();
  const tri = new T.Triangle();
  const bruteBox = (o, b) => {
    const P = o.geometry.attributes.position, I = o.geometry.index, n = I ? I.count : P.count;
    if (!P.array || (I && !I.array)) return false;   // (freed after upload: nothing to test)
    for (let k = 0; k + 2 < n; k += 3) {
      const ia = I ? I.getX(k) : k, ib = I ? I.getX(k + 1) : k + 1, ic = I ? I.getX(k + 2) : k + 2;
      tri.a.fromBufferAttribute(P, ia).applyMatrix4(o.matrixWorld); tri.b.fromBufferAttribute(P, ib).applyMatrix4(o.matrixWorld); tri.c.fromBufferAttribute(P, ic).applyMatrix4(o.matrixWorld);
      if (b.intersectsTriangle(tri)) return true;
    }
    return false;
  };
  const boxHits = (min, max, skip = null) => {
    wb.min.set(min.x, min.y, min.z); wb.max.set(max.x, max.y, max.z);
    const out = [], seen = new Set();
    for (let x = Math.floor(min.x / cell); x <= Math.floor(max.x / cell); x++) for (let z = Math.floor(min.z / cell); z <= Math.floor(max.z / cell); z++) {
      for (const o of grid.get(`${x},${z}`) || []) {
        if (seen.has(o) || skip?.(o)) continue; seen.add(o);
        ob.copy(o.geometry.boundingBox).applyMatrix4(o.matrixWorld);
        if (!ob.intersectsBox(wb)) continue;
        const bt = o.geometry.boundsTree;
        if (!bt) { if (bruteBox(o, wb)) out.push(o); continue; }   // (no tree — MeshBVH refused the geometry: every triangle, in world space)
        inv.copy(o.matrixWorld).invert();
        try { if (bt.intersectsBox(wb, inv)) out.push(o); } catch { /* a degenerate tree */ }
      }
    }
    return out;
  };
  return { down: cast, any: (x, y0, z, far) => !!cast(x, y0, z, far), up: (x, y0, z, far) => cast(x, y0, z, far, upv), boxHits, stats };
}
