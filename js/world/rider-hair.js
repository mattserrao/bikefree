// A rider's hair below his helmet: short, to the shoulders, a ponytail, a braid (js/kit/body.js). [rider body, 30 Dec 2026] Short hair sits on the head; long hair hangs from the nape, lies along
// his back as he bends, swings with the pedals and lifts a little in the wind. Smooth locks, some hundred triangles, one draw, shared by every rider who has the same.
//
//   const H = new RiderHair({ mesh, head, headPivot, shadow })      H.wear(style, css) · H.tick({ rotH, nb, chest, yaw, crank, up, speed, t, gone }) · H.dispose()
import * as THREE from '../../vendor/three.js';

const NAPE = [0, 1.392, .292];
/** Locks lofted along a line: rings [y, z, half width, half depth, x?]; n: how many strands show round it. */
class Lock { constructor() { this.p = []; this.c = []; this.i = []; }
  loft(rings, { seg = 18, strands = 9, tone = 1, wave = .06 } = {}) {
    const o = this.p.length / 3, R = rings.length; rings.forEach(([y, z, a, b, x = 0], k) => { const A = rings[Math.max(0, k - 1)], B = rings[Math.min(R - 1, k + 1)], dy = B[0] - A[0], dz = B[1] - A[1], L = Math.hypot(dy, dz) || 1, ny = dz / L, nz = -dy / L; for (let s = 0; s <= seg; s++) { const t = s / seg * 6.28318, w = 1 + wave * Math.cos(t * strands); this.p.push(x + Math.cos(t) * a * w, y + ny * Math.sin(t) * b * w, z + nz * Math.sin(t) * b * w); const q = tone * (.86 + .20 * Math.cos(t * strands) + .06 * Math.sin(t * strands * 2.3 + k)); this.c.push(q, q, q); } });
    for (let k = 0; k < R - 1; k++) for (let s = 0; s < seg; s++) { const q = o + k * (seg + 1) + s; this.i.push(q, q + 1, q + seg + 1, q + 1, q + seg + 2, q + seg + 1); } return this; }
  /** A tie round it: near black whatever the hair. */
  band(rings) { const n = this.c.length; this.loft(rings, { seg: 14, strands: 0, wave: 0 }); for (let i = n; i < this.c.length; i++) this.c[i] = .06; return this; }
  geo() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p.map((v, i) => v - NAPE[i % 3]), 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(this.c, 3)); g.setIndex(this.i); g.computeVertexNormals(); return g; } }
const STYLE = {
  // under the helmet's edge: the nape, and a little before each ear
  short() { const L = new Lock().loft([[1.412, .262, .055, .010], [1.398, .268, .074, .026], [1.378, .286, .079, .030], [1.358, .302, .070, .024], [1.342, .312, .052, .012], [1.338, .314, .020, .003]], { strands: 11, seg: 26 }); for (const s of [-1, 1]) L.loft([[1.402, .392, .012, .022, .098 * s], [1.380, .396, .013, .022, .099 * s], [1.358, .402, .009, .014, .096 * s], [1.346, .405, .002, .004, .094 * s]], { strands: 5, seg: 12 }); return L; },
  shoulder() { const L = new Lock().loft([[1.418, .285, .070, .012], [1.412, .250, .092, .030], [1.402, .205, .104, .034], [1.374, .150, .112, .032], [1.336, .095, .112, .026], [1.302, .052, .098, .016], [1.288, .034, .060, .005]], { strands: 13, seg: 34, wave: .05 });
    for (const s of [-1, 1]) L.loft([[1.408, .372, .014, .030, .097 * s], [1.375, .362, .021, .036, .101 * s], [1.335, .348, .023, .036, .104 * s], [1.292, .336, .019, .029, .104 * s], [1.262, .330, .008, .012, .101 * s], [1.256, .329, .001, .002, .100 * s]], { strands: 6, seg: 16 }); return L; },
  ponytail() { return new Lock().loft([[1.405, .275, .030, .020], [1.410, .245, .024, .021], [1.412, .222, .017, .016]], { strands: 7, seg: 16 }).loft([[1.412, .222, .017, .016], [1.414, .195, .027, .025], [1.402, .155, .036, .031], [1.376, .105, .038, .031], [1.340, .052, .034, .026], [1.302, .004, .025, .018], [1.270, -.034, .012, .008], [1.258, -.048, .001, .001]], { strands: 8, seg: 22, wave: .09 }).band([[1.412, .230, .0185, .0175], [1.413, .224, .0205, .0195], [1.413, .215, .0205, .0195], [1.413, .209, .0185, .0175]]); },
  braid() { const L = new Lock().loft([[1.402, .280, .036, .020], [1.408, .250, .028, .022], [1.408, .228, .020, .018]], { strands: 7, seg: 16 }), N = 9, at = (k) => { const u = k / N; return [1.408 - .055 * u - .118 * u * u, .232 - .315 * u]; };
    for (let k = 0; k < N; k++) for (const s of [-1, 1]) { const [y, z] = at(k + (s > 0 ? .5 : 0)), [y1, z1] = at(k + 1.15 + (s > 0 ? .5 : 0)), q = (1 - .045 * k), x = .0105 * s * q; L.loft([[y + .003, z, .004, .004, x * 1.7], [y * .72 + y1 * .28, z * .72 + z1 * .28, .0165 * q, .0165 * q, x * 1.15], [y * .4 + y1 * .6, z * .4 + z1 * .6, .0165 * q, .0160 * q, x * .3], [y1, z1, .004, .004, -x * .6]], { strands: 4, seg: 10, wave: .05 }); }
    const [a, b] = at(N + .6); return L.band([[a + .004, b + .010, .0105, .0105], [a + .002, b + .004, .0125, .0125], [a - .003, b - .006, .0125, .0125]]).loft([[a - .003, b - .006, .009, .009], [a - .012, b - .024, .014, .013], [a - .030, b - .050, .009, .008], [a - .040, b - .062, .001, .001]], { strands: 5, seg: 12 }); },
  // a plait each side, from behind the ears forward over the shoulders
  plaits() { const L = new Lock(); for (const q of [-1, 1]) for (let k = 0; k < 8; k++) for (const s of [-1, 1]) { const at = (j) => { const u = j / 8; return [1.368 - .165 * u - .030 * u * u, .376 - .020 * u + .030 * u * u, q * (.066 + .050 * u - .018 * u * u)]; }, [y, z, x] = at(k + (s > 0 ? .5 : 0)), [y1, z1, x1] = at(k + 1.15 + (s > 0 ? .5 : 0)), w = 1 - .05 * k, o = .0085 * s * w; L.loft([[y + .003, z, .004, .004, x + o * 1.6], [y * .7 + y1 * .3, z * .7 + z1 * .3, .0140 * w, .0140 * w, x + o], [y * .4 + y1 * .6, z * .4 + z1 * .6, .0140 * w, .0136 * w, x1 + o * .2], [y1, z1, .004, .004, x1 - o * .6]], { strands: 4, seg: 9, wave: .05 }); if (k === 7 && s > 0) { const [a, b, c] = at(8.6); L.band([[a + .004, b, .0095, .0095, c], [a - .004, b, .0110, .0110, c], [a - .010, b, .0095, .0095, c]]).loft([[a - .008, b, .008, .008, c], [a - .028, b, .0125, .0115, c], [a - .050, b + .002, .008, .007, c], [a - .062, b + .003, .001, .001, c]], { strands: 5, seg: 11 }); } } return L; },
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
    const o = this.o; if (!o || !this.style) return; o.visible = gone < .5; this.at.copy(this.off); if (this.shift) { this.at.x += this.shift[0]; this.at.y += this.shift[1]; this.at.z += this.shift[2]; } this.at.applyMatrix4(rotH).add(nb);
    if (this.style === 'short') { o.matrix.copy(rotH).setPosition(this.at); o.matrixWorldNeedsUpdate = true; return; }
    const long = this.style === 'shoulder' ? .5 : 1, wind = Math.min(1, speed / 12); this.sway = (.20 * up + .035) * Math.sin(crank) * long + .03 * wind * Math.sin(t * 7.3) * long;
    o.matrix.makeRotationFromEuler(this.e.set(Math.max(-1.25, Math.min(.35, chest * .96)) + (.02 * wind + .025 * wind * Math.sin(t * 11.1) - .10 * up + .03 * up * Math.sin(crank * 2)) * long, yaw * .45 + this.sway, 0, 'YXZ')).setPosition(this.at); o.matrixWorldNeedsUpdate = true;
  }
  dispose() { this.o?.removeFromParent(); this.material.dispose(); }
}
