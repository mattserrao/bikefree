// Bare rock in level beds, broken by joints into blocks: the shape shared by the cuts beside a road (roadside/rock-cut.js) and the walls round a waterfall (landscape/step-falls.js). [trollstigen treatment, 24 Dec 2026]
// Pure: no scene, no renderer but three's geometry. Every face is flat, so the light breaks on the edges of the beds.
import * as THREE from '../../../../vendor/three.js';

const fr = (v) => v - Math.floor(v);
/** a number 0–1 for two whole numbers, always the same        pure */
export const chance = (i, j, q = 0) => fr(Math.imul(Math.imul(i | 0, 374761393) + Math.imul(j | 0, 668265263) + Math.imul(q | 0, 1442695041) ^ 0x5bd1e995, 1274126177) / 4294967296 + .5);
/** smooth noise −1…1 along one line        pure */
export const wave = (x, q = 0) => { const i = Math.floor(x), t = x - i, k = t * t * (3 - 2 * t), a = chance(i, 7, q), b = chance(i + 1, 7, q); return (a + (b - a) * k) * 2 - 1; };
/** the beds' edges between two heights: [[y just under the edge, bed], [y just over it, bed + 1], …] from the foot up; dip: how far the beds stand higher here        pure */
export function bedRows(y0, y1, bedM, dip = 0, gap = .07) {
  const out = [[y0, Math.floor((y0 - dip) / bedM)]]; for (let k = Math.floor((y0 - dip) / bedM) + 1; k * bedM + dip < y1 - gap * 2; k++) { const e = k * bedM + dip + (chance(k, 3) - .5) * bedM * .5; if (e - gap <= out.at(-1)[0] || e + gap >= y1) continue; out.push([e - gap, k - 1], [e + gap, k]); }
  out.push([y1, out.at(-1)[1]]); return out;
}
/** how far a block stands out of the wall (m): bed: which bed; u: metres along the wall        pure */
export function blockOut(bed, u, { jointM = 4.2, deepM = 1.1, seed = 0 } = {}) {
  const w = jointM * (.7 + .8 * chance(bed, 1, seed)), q = u / w + chance(bed, 2, seed), i = Math.floor(q), f = q - i, j = Math.min(f, 1 - f) * w, notch = Math.max(0, 1 - j / .5);
  return deepM * ((chance(bed, i, seed) - .5) * 1.1 + (chance(bed, 5, seed) - .5) * .9) - notch * .35 * deepM;
}
/** a block's own shade, .72–1.2 of the rock's        pure */
export const blockTone = (bed, u, { jointM = 4.2, seed = 0 } = {}) => { const w = jointM * (.7 + .8 * chance(bed, 1, seed)), i = Math.floor(u / w + chance(bed, 2, seed)); return .80 + .26 * chance(bed, 9, seed) + .16 * chance(bed, i, seed + 3); };

/** Flat faces, gathered: quad(a, b, c, d, colour) with corners [x, y, z] against the clock as seen from outside. */
export class Faces {
  constructor() { this.p = []; this.c = []; }
  tri(a, b, c, col) { this.p.push(...a, ...b, ...c); for (let i = 0; i < 3; i++) this.c.push(col.r, col.g, col.b); }
  quad(a, b, c, d, col) { const l = (p, q) => (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 + (p[2] - q[2]) ** 2; if (l(a, c) <= l(b, d)) { this.tri(a, b, c, col); this.tri(a, c, d, col); } else { this.tri(a, b, d, col); this.tri(b, c, d, col); } }
  mesh(name, mat) { if (!this.p.length) return null; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(this.c, 3)); g.computeVertexNormals(); g.computeBoundingSphere(); const m = new THREE.Mesh(g, mat); m.name = name; m.castShadow = m.receiveShadow = true; m.userData.bake = false; return m; }
}
