// What a rider has on the boards and nowhere else: a chain that runs straight from ring to cog, and the long shell of an aero helmet with its visor. Hung on his own bones (rider.js
// setTrackBike), which leave out what a track bike has not: gears, brakes, bottles. [velodrome broadcast, 28 Dec 2026]
import * as THREE from '../../vendor/three.js';

const BB = [.27, 0], HUB = [.335, -.41], X = -.0475, RING = .1085, COG = .034;
/** The chain round ring and cog (y, z in the bike's own frame) and the cog. */
function chain() {
  const P = [], N = [], I = [], d = [HUB[0] - BB[0], HUB[1] - BB[1]], L = Math.hypot(...d), u = [d[0] / L, d[1] / L], n = [-u[1], u[0]], s = (RING - COG) / L, c = Math.sqrt(1 - s * s), path = [];
  // the two tangents: at an angle to the line between the axles, for the ring is the larger
  const dir = (e) => [n[0] * e * c + u[0] * s, n[1] * e * c + u[1] * s], ang = (v) => Math.atan2(v[1], v[0]); const a0 = ang(dir(1)), a1 = ang(dir(-1)); let span = a1 - a0; const mid = Math.atan2(-u[1], -u[0]); const inside = (a) => { const q = ((a - a0) % (Math.PI * 2) + Math.PI * 2) % (Math.PI * 2), w = ((a1 - a0) % (Math.PI * 2) + Math.PI * 2) % (Math.PI * 2); return q < w; }; span = ((a1 - a0) % (Math.PI * 2) + Math.PI * 2) % (Math.PI * 2); if (!inside(mid)) span -= Math.PI * 2;
  for (let i = 0; i <= 30; i++) { const a = a0 + span * i / 30; path.push([BB[0] + Math.cos(a) * RING, BB[1] + Math.sin(a) * RING]); } const back = span > 0 ? Math.PI * 2 - span : -(Math.PI * 2 + span); for (let i = 0; i <= 14; i++) { const a = a1 + back * i / 14; path.push([HUB[0] + Math.cos(a) * COG, HUB[1] + Math.sin(a) * COG]); }
  const M = path.length, w = .0028, h = .0042; for (let i = 0; i < M; i++) { const p = path[i], q = path[(i + 1) % M], r = path[(i + M - 1) % M], t = [q[0] - r[0], q[1] - r[1]], l = Math.hypot(...t), o = [-t[1] / l, t[0] / l]; for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { P.push(X + a * w, p[0] + o[0] * b * h, p[1] + o[1] * b * h); const k = Math.SQRT1_2; N.push(a * k, o[0] * b * k, o[1] * b * k); } }
  for (let i = 0; i < M; i++) for (let k = 0; k < 4; k++) { const a = i * 4 + k, b = i * 4 + (k + 1) % 4, e = ((i + 1) % M) * 4 + k, f = ((i + 1) % M) * 4 + (k + 1) % 4; I.push(a, e, b, b, e, f, a, b, e, b, f, e); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setIndex(I); return g;
}
/** The helmet's shell in the rider's rest pose (y up, z ahead): round in front, drawn out to a tail over the shoulders; at: the stripe's share (colour attribute). */
export function shell() {
  const P = [], C = [], I = [], U = 40, V = 22, top = [0, 1.462, .425];
  for (let j = 0; j <= V; j++) for (let i = 0; i <= U; i++) {
    // i: from the brow over the crown to the tail; j: from ear to ear
    const a = (i / U) * Math.PI, b = (j / V - .5) * Math.PI * 1.10, front = Math.cos(a), t = Math.max(0, -front), long = front > 0 ? .158 : .158 + .205 * t ** 1.5, pinch = 1 - .60 * t ** 2.2, wide = .116 * pinch, high = (front > 0 ? .108 : .108 - .058 * t ** 1.6);
    const sa = Math.sin(a), y = Math.cos(b) * sa * high + (front < 0 ? .012 * t : 0) - .012 * front, x = Math.sin(b) * sa ** .82 * wide, low = Math.cos(b) < 0 ? 1 : 0;
    P.push(top[0] + x, top[1] + y - (front < 0 ? .042 * t ** 2 : 0) - low * .010, top[2] + front * long * (.985)); C.push(Math.abs(x) < .021 * pinch + .004 ? 1 : 0, 0, 0);
  }
  for (let j = 0; j < V; j++) for (let i = 0; i < U; i++) { const a = j * (U + 1) + i, b = a + U + 1; I.push(a, a + 1, b, b, a + 1, b + 1); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I); g.computeVertexNormals(); return g;
}
export class TrackKit {
  constructor({ bike, head, headPivot: h }) {
    const steel = new THREE.MeshStandardMaterial({ color: '#8f939b', roughness: .32, metalness: .9, side: THREE.DoubleSide }), paint = this.paintMat = new THREE.MeshPhysicalMaterial({ color: '#ffffff', roughness: .28, clearcoat: 1, clearcoatRoughness: .06, side: THREE.DoubleSide }); this.stripe = { value: new THREE.Color('#ff7a1a') };
    paint.onBeforeCompile = (s) => { s.uniforms.uStripe = this.stripe; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 aStripe; varying float vStripe;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvStripe = aStripe.x;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 uStripe; varying float vStripe;').replace('#include <color_fragment>', '#include <color_fragment>\n{ float w = fwidth(vStripe) + 1e-3; diffuseColor.rgb = mix(diffuseColor.rgb, uStripe, smoothstep(.5 - w, .5 + w, vStripe)); }'); }; paint.customProgramCacheKey = () => 'aero-helmet';
    const S = shell(); S.setAttribute('aStripe', S.attributes.color); S.deleteAttribute('color'); S.translate(-h[0], -h[1], -h[2]);
    const cog = new THREE.CylinderGeometry(COG - .002, COG - .002, .003, 20).rotateZ(Math.PI / 2).translate(X, HUB[0], HUB[1]);
    this.all = [[chain(), steel, bike], [cog, steel, bike], [S, paint, head]].map(([g, m, b]) => { const o = new THREE.Mesh(g, m); o.name = 'rider-track kit'; o.castShadow = o.receiveShadow = true; b.add(o); return o; });
  }
  paint(kit) { this.paintMat.color.set(kit?.helmet || '#f4f4f1'); this.stripe.value.set(kit?.helmet ? '#f4f4f1' : kit?.jersey?.a || '#ff7a1a'); }
  dispose() { for (const o of this.all) { o.removeFromParent(); o.geometry.dispose(); o.material.dispose(); } }
}
