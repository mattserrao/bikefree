// A small builder for toolbox parts made of flat faces and boxes in one draw: coloured corners, each face with its own corners (so edges stay crisp), indexed (so the engine can keep its land under them).
//   const B = meshBits(); B.quad([x, y, z] × 4, '#hex') · B.tri(…) · B.box({ x, y, z, ux, uz, w, d, h }, '#hex') · B.mesh(name) → THREE.Mesh
import * as THREE from '../../../../vendor/three.js';

export function meshBits() {
  const P = [], C = [], I = [], c = new THREE.Color();
  const put = (pts, col) => { c.set(col); const o = P.length / 3; for (const p of pts) { P.push(p[0], p[1], p[2]); C.push(c.r, c.g, c.b); } return o; };
  const B = {
    count: () => I.length / 3,
    tri(a, b, d, col) { const o = put([a, b, d], col); I.push(o, o + 1, o + 2); },
    quad(a, b, d, e, col) { const o = put([a, b, d, e], col); I.push(o, o + 1, o + 2, o, o + 2, o + 3); },
    /** a box standing at (x, y, z): w along (ux, uz), d across it, h high; top: another colour for its lid */
    box({ x, y, z, ux = 1, uz = 0, w, d, h }, col, top = col) {
      const vx = -uz, vz = ux, k = (a, b, up) => [x + ux * a * w / 2 + vx * b * d / 2, y + up * h, z + uz * a * w / 2 + vz * b * d / 2];
      B.quad(k(-1, -1, 1), k(1, -1, 1), k(1, 1, 1), k(-1, 1, 1), top);
      for (const [a0, b0, a1, b1] of [[-1, -1, 1, -1], [1, -1, 1, 1], [1, 1, -1, 1], [-1, 1, -1, -1]]) B.quad(k(a0, b0, 0), k(a1, b1, 0), k(a1, b1, 1), k(a0, b0, 1), col);
    },
    mesh(name, { roughness = .95, metalness = 0 } = {}) {
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I); g.computeVertexNormals();
      const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness, metalness, side: THREE.DoubleSide })); m.name = name; m.receiveShadow = true; m.castShadow = true; return m;
    } };
  return B;
}
/** The road's frame at s with a point l metres to its right and h above it: at(f, l, h) → [x, y, z] */
export const beside = (f, l, h = 0) => [f.x - f.fz * l, f.y + h, f.z + f.fx * l];
