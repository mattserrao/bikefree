// A mesh laid along a whole route (the road, the trail, the shoulder) split into pieces of ~3 km, each with its own
// bounds, so three.js's culling leaves out the ones off screen (culling review 4 Dec 2026: Alpe d'Huez's road and
// trail, ~104k triangles, were drawn whole whatever the view).
//
// The mesh keeps its identity (callers hold it, swap its material's maps, hide it): it becomes the first piece, and the
// others are its children, sharing its material and vertex buffers (only the index is each piece's own). The triangles
// are taken in index order — a route mesh's quads run along the route — and a piece closes when its box grows past
// `span` metres across.
import * as THREE from '../../../../vendor/three.js';

// (three's computeBoundingSphere/Box read every vertex of the position attribute, not just the indexed ones: with the
//  buffers shared, every piece would get the whole route's bounds — so each piece's own, from its indices)
function boundsOf(g, P, ix) {
  const box = new THREE.Box3(), v = new THREE.Vector3();
  for (let k = 0; k < ix.length; k++) box.expandByPoint(v.fromBufferAttribute(P, ix[k]));
  const sph = new THREE.Sphere(); box.getCenter(sph.center);
  let r2 = 0; for (let k = 0; k < ix.length; k++) r2 = Math.max(r2, sph.center.distanceToSquared(v.fromBufferAttribute(P, ix[k])));
  sph.radius = Math.sqrt(r2);
  g.boundingBox = box; g.boundingSphere = sph;
}

export function chunkAlong(mesh, span = 3000) {
  const g = mesh.geometry, idx = g.index, P = g.attributes.position;
  if (!idx || !P || idx.count < 6 * 64 || globalThis.BF_NO_CHUNK) return mesh;
  const src = idx.array, pieces = [];
  let start = 0, minX = Infinity, maxX = -Infinity, minZ = Infinity, maxZ = -Infinity;
  for (let t = 0; t < idx.count; t += 3) {
    let tx0 = Infinity, tx1 = -Infinity, tz0 = Infinity, tz1 = -Infinity;
    for (let k = 0; k < 3; k++) { const v = src[t + k], x = P.getX(v), z = P.getZ(v); tx0 = Math.min(tx0, x); tx1 = Math.max(tx1, x); tz0 = Math.min(tz0, z); tz1 = Math.max(tz1, z); }
    const nx0 = Math.min(minX, tx0), nx1 = Math.max(maxX, tx1), nz0 = Math.min(minZ, tz0), nz1 = Math.max(maxZ, tz1);
    if (t > start && Math.hypot(nx1 - nx0, nz1 - nz0) > span) { pieces.push([start, t]); start = t; minX = tx0; maxX = tx1; minZ = tz0; maxZ = tz1; }
    else { minX = nx0; maxX = nx1; minZ = nz0; maxZ = nz1; }
  }
  pieces.push([start, idx.count]);
  if (pieces.length < 2) { mesh.frustumCulled = true; g.computeBoundingSphere(); return mesh; }
  const Arr = src.constructor, own = [];
  const piece = ([a, b]) => {
    const pg = new THREE.BufferGeometry();
    for (const [k, attr] of Object.entries(g.attributes)) pg.setAttribute(k, attr);
    const ix = new Arr(src.subarray(a, b));
    pg.setIndex(new THREE.BufferAttribute(ix, 1)); boundsOf(pg, P, ix);
    return pg;
  };
  pieces.slice(1).forEach((r, k) => {
    const pg = piece(r); own.push(pg);
    const m = new THREE.Mesh(pg, mesh.material);
    Object.assign(m, { name: `${mesh.name || 'Route mesh'} · ${k + 2}`, renderOrder: mesh.renderOrder, castShadow: mesh.castShadow, receiveShadow: mesh.receiveShadow, frustumCulled: true });
    m.layers.mask = mesh.layers.mask;
    mesh.add(m);
  });
  // the first piece: the mesh itself
  const ix0 = new Arr(src.subarray(pieces[0][0], pieces[0][1]));
  g.setIndex(new THREE.BufferAttribute(ix0, 1)); boundsOf(g, P, ix0);
  mesh.frustumCulled = true;
  mesh.userData.chunks = pieces.length;
  // (a mesh's material swapped later — a caller's own — goes to its pieces too)
  let mat = mesh.material;
  Object.defineProperty(mesh, 'material', { configurable: true, get: () => mat, set: (v) => { mat = v; for (const c of mesh.children) if (c.isMesh && c.geometry && own.includes(c.geometry)) c.material = v; } });
  g.addEventListener('dispose', () => own.forEach((pg) => pg.dispose()));
  return mesh;
}
