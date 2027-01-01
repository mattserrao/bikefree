// A rider's hair below his helmet: short, to the shoulders, a ponytail, a braid (js/kit/body.js). [rider body, 30 Dec 2026] Short hair sits on the head; long hair hangs from the nape, lies along
// his back as he bends, swings with the pedals and lifts a little in the wind. Smooth locks, some hundred triangles, one draw, shared by every rider who has the same.
//
//   const H = new RiderHair({ mesh, head, headPivot, shadow })      H.wear(style, css) · H.tick({ rotH, nb, chest, yaw, crank, up, speed, t, gone }) · H.dispose()
import * as THREE from '../../vendor/three.js';

// [riders and fans, 1 Jan 2027] The styles below were drawn round the head of before (its middle at OLD_C, y up and z ahead). The head is now MakeHuman's: smaller, a little higher in the
// helmet and held back. fit() takes a point of theirs to its place on it; what hangs far from the head keeps its fall.
const OLD_C = [1.419, .427], NEW_C = [1.441, .421], FIT_K = .86, FIT_A = -.175, fit = (x, y, z) => { const r = Math.hypot(y - OLD_C[0], z - OLD_C[1]), q = Math.max(0, Math.min(1, (r - .10) / .12)), A = FIT_A * (1 - q * q * (3 - 2 * q)), c = Math.cos(A), s = Math.sin(A), Y = (y - OLD_C[0]) * FIT_K, Z = (z - OLD_C[1]) * FIT_K; return [x * FIT_K, NEW_C[0] + Y * c - Z * s, NEW_C[1] + Y * s + Z * c]; };
const NAPE = fit(0, 1.392, .292);
/** Locks lofted along a line: rings [y, z, half width, half depth, x?]; n: how many strands show round it. */
class Lock { constructor() { this.p = []; this.c = []; this.i = []; }
  loft(rings, { seg = 18, strands = 9, tone = 1, wave = .06 } = {}) {
    const o = this.p.length / 3, R = rings.length; rings.forEach(([y, z, a, b, x = 0], k) => { const A = rings[Math.max(0, k - 1)], B = rings[Math.min(R - 1, k + 1)], dy = B[0] - A[0], dz = B[1] - A[1], L = Math.hypot(dy, dz) || 1, ny = dz / L, nz = -dy / L; for (let s = 0; s <= seg; s++) { const t = s / seg * 6.28318, w = 1 + wave * Math.cos(t * strands); this.p.push(x + Math.cos(t) * a * w, y + ny * Math.sin(t) * b * w, z + nz * Math.sin(t) * b * w); const q = tone * (.86 + .20 * Math.cos(t * strands) + .06 * Math.sin(t * strands * 2.3 + k)); this.c.push(q, q, q); } });
    for (let k = 0; k < R - 1; k++) for (let s = 0; s < seg; s++) { const q = o + k * (seg + 1) + s; this.i.push(q, q + 1, q + seg + 1, q + 1, q + seg + 2, q + seg + 1); } return this; }
  /** A tie round it: near black whatever the hair. */
  band(rings) { const n = this.c.length; this.loft(rings, { seg: 14, strands: 0, wave: 0 }); for (let i = n; i < this.c.length; i++) this.c[i] = .06; return this; }
  geo() { const g = new THREE.BufferGeometry(); const q = new Float32Array(this.p.length); for (let i = 0; i < q.length; i += 3) { const f = fit(this.p[i], this.p[i + 1], this.p[i + 2]); q[i] = f[0] - NAPE[0]; q[i + 1] = f[1] - NAPE[1]; q[i + 2] = f[2] - NAPE[2]; } g.setAttribute('position', new THREE.BufferAttribute(q, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(this.c, 3)); g.setIndex(this.i); g.computeVertexNormals(); return g; } }
const STYLE = {
  // under the helmet's edge: the nape, and a little before each ear
  short() { const L = new Lock().loft([[1.412, .262, .055, .010], [1.398, .268, .074, .026], [1.378, .286, .079, .030], [1.358, .302, .070, .024], [1.342, .312, .052, .012], [1.338, .314, .020, .003]], { strands: 11, seg: 26 }); for (const s of [-1, 1]) L.loft([[1.402, .392, .012, .022, .098 * s], [1.380, .396, .013, .022, .099 * s], [1.358, .402, .009, .014, .096 * s], [1.346, .405, .002, .004, .094 * s]], { strands: 5, seg: 12 }); return L; },
  shoulder() { const L = new Lock().loft([[1.418, .285, .070, .012], [1.412, .250, .092, .030], [1.402, .205, .104, .034], [1.374, .150, .112, .032], [1.336, .095, .112, .026], [1.302, .052, .098, .016], [1.288, .034, .060, .005]], { strands: 13, seg: 34, wave: .05 });
    for (const s of [-1, 1]) L.loft([[1.408, .372, .014, .030, .097 * s], [1.375, .362, .021, .036, .101 * s], [1.335, .348, .023, .036, .104 * s], [1.292, .336, .019, .029, .104 * s], [1.262, .330, .008, .012, .101 * s], [1.256, .329, .001, .002, .100 * s]], { strands: 6, seg: 16 }); return L; },
  ponytail() { return new Lock().loft([[1.405, .275, .030, .020], [1.410, .245, .024, .021], [1.412, .222, .017, .016]], { strands: 7, seg: 16 }).loft([[1.412, .222, .017, .016], [1.414, .195, .027, .025], [1.402, .155, .036, .031], [1.376, .105, .038, .031], [1.340, .052, .034, .026], [1.302, .004, .025, .018], [1.270, -.034, .012, .008], [1.258, -.048, .001, .001]], { strands: 8, seg: 22, wave: .09 }).band([[1.412, .230, .0185, .0175], [1.413, .224, .0205, .0195], [1.413, .215, .0205, .0195], [1.413, .209, .0185, .0175]]); },
  braid() { const L = new Lock().loft([[1.402, .280, .036, .020], [1.408, .250, .028, .022], [1.408, .228, .020, .018]], { strands: 7, seg: 16 }), N = 9, at = (k) => { const u = k / N; return [1.408 - .055 * u - .118 * u * u, .232 - .315 * u]; };
    for (let k = 0; k < N; k++) for (const s of [-1, 1]) { const [y, z] = at(k + (s > 0 ? .5 : 0)), [y1, z1] = at(k + 1.15 + (s > 0 ? .5 : 0)), q = (1 - .045 * k), x = .0105 * s * q; L.loft([[y + .003, z, .004, .004, x * 1.7], [y * .72 + y1 * .28, z * .72 + z1 * .28, .0165 * q, .0165 * q, x * 1.15], [y * .4 + y1 * .6, z * .4 + z1 * .6, .0165 * q, .0160 * q, x * .3], [y1, z1, .004, .004, -x * .6]], { strands: 4, seg: 10, wave: .05 }); }
    const [a, b] = at(N + .6); return L.band([[a + .004, b + .010, .0105, .0105], [a + .002, b + .004, .0125, .0125], [a - .003, b - .006, .0125, .0125]]).loft([[a - .003, b - .006, .009, .009], [a - .012, b - .024, .014, .013], [a - .030, b - .050, .009, .008], [a - .040, b - .062, .001, .001]], { strands: 5, seg: 12 }); },
  // [riders and fans, 1 Jan 2027] (owner: "Beard and more hair") curls: a full round mass at the nape and before the ears; a low bun, tied; long: loose down the back to the shoulder blades
  curls() { const L = new Lock().loft([[1.420, .258, .050, .014], [1.404, .262, .084, .036], [1.380, .276, .094, .044], [1.354, .294, .088, .040], [1.334, .308, .066, .026], [1.326, .314, .022, .006]], { strands: 7, seg: 28, wave: .22 }); for (const s of [-1, 1]) L.loft([[1.410, .388, .014, .028, .099 * s], [1.384, .392, .020, .032, .103 * s], [1.356, .398, .016, .024, .101 * s], [1.342, .402, .003, .005, .097 * s]], { strands: 4, seg: 12, wave: .25 }); return L; },
  bun() { const L = new Lock().loft([[1.408, .272, .040, .014], [1.398, .268, .058, .022], [1.384, .276, .050, .018], [1.376, .282, .020, .006]], { strands: 9, seg: 20 }), c = [1.388, .236], r = .040; const rings = []; for (let k = 0; k <= 8; k++) { const a = k / 8 * Math.PI, q = Math.max(.004, Math.sin(a) * r); rings.push([c[0] + Math.cos(a) * r * .55 * .3, c[1] + .030 - Math.cos(a) * -.0 - k / 8 * .060, q, q * .95]); }
    return L.loft(rings, { strands: 10, seg: 20, wave: .07 }).band([[1.390, .262, .0215, .0205], [1.390, .256, .0235, .0225], [1.389, .250, .0215, .0205]]); },
  long() { const L = new Lock().loft([[1.420, .285, .070, .012], [1.414, .250, .094, .030], [1.404, .200, .108, .036], [1.376, .140, .118, .036], [1.336, .080, .120, .032], [1.290, .020, .116, .028], [1.240, -.040, .104, .022], [1.196, -.090, .078, .014], [1.172, -.116, .036, .004]], { strands: 15, seg: 36, wave: .06 });
    for (const s of [-1, 1]) L.loft([[1.408, .372, .014, .030, .097 * s], [1.372, .360, .022, .038, .102 * s], [1.326, .344, .025, .038, .106 * s], [1.276, .326, .022, .032, .108 * s], [1.232, .312, .014, .020, .106 * s], [1.212, .306, .001, .002, .104 * s]], { strands: 6, seg: 16 }); return L; },
};
const CACHE = {}; export const hairGeometry = (k) => (CACHE[k] ||= STYLE[k]().geo());
export const disposeHair = () => { for (const g of Object.values(CACHE)) g.dispose(); };

export class RiderHair {
  constructor({ mesh, headPivot, shadow = true }) { this.material = new THREE.MeshStandardMaterial({ roughness: .46, vertexColors: true, side: THREE.DoubleSide }); this.o = null; this.parent = mesh; this.shadow = shadow; this.off = new THREE.Vector3(...NAPE).sub(headPivot); this.at = new THREE.Vector3(); this.e = new THREE.Euler(); this.m = new THREE.Matrix4(); this.sway = 0; this.style = ''; }
  /** up: under a long aero helmet, whose tail lies where long hair would (rider.js setTrackBike): it goes up, and only the nape shows. */
  wear(style, css, up = false) {
    this.style = STYLE[style] ? (up ? 'short' : style) : ''; this.material.color.set(css || '#3a2417'); if (!this.style) { if (this.o) this.o.visible = false; return; }
    if (!this.o) { const o = this.o = new THREE.Mesh(hairGeometry(this.style), this.material); o.name = 'rider hair'; o.matrixAutoUpdate = false; o.castShadow = this.shadow; o.receiveShadow = true; o.frustumCulled = false; o.userData.engS = 1; this.parent.add(o); } this.o.geometry = hairGeometry(this.style); this.o.visible = true;
  }
  /** rotH: the head's turn, nb: where it sits on the neck; chest: how far his back is bent from the hoods' (rad, + lower); yaw: the head's turn to the side; up 0–1: out of the saddle. */
  tick({ rotH, nb, chest = 0, yaw = 0, crank = 0, up = 0, speed = 0, t = 0, gone = 0 }) {
    const o = this.o; if (!o || !this.style) return; o.visible = gone < .5; this.at.copy(this.off).applyMatrix4(rotH).add(nb);
    if (this.style === 'short' || this.style === 'curls' || this.style === 'bun') { o.matrix.copy(rotH).setPosition(this.at); o.matrixWorldNeedsUpdate = true; return; }
    const long = this.style === 'shoulder' ? .5 : this.style === 'long' ? .7 : 1, wind = Math.min(1, speed / 12); this.sway = (.20 * up + .035) * Math.sin(crank) * long + .03 * wind * Math.sin(t * 7.3) * long;
    o.matrix.makeRotationFromEuler(this.e.set(Math.max(-1.25, Math.min(.35, chest * .96)) + (.02 * wind + .025 * wind * Math.sin(t * 11.1) - .10 * up + .03 * up * Math.sin(crank * 2)) * long, yaw * .45 + this.sway, 0, 'YXZ')).setPosition(this.at); o.matrixWorldNeedsUpdate = true;
  }
  dispose() { this.o?.removeFromParent(); this.material.dispose(); }
}
