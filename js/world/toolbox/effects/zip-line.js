// People who fly past on a zip line: two steel ropes hung from a tower down over a mountain road to a landing, and on them, one behind the other, people lying in their harness with arms spread and a bright streamer behind. [jebeljais treatment, 26 Dec 2026]
//
//   scene "zipLine": [{ "path": [[lat, lon, metres above the sea], …] the ropes' middle line from the launch down, "apartM": how far apart the two ropes hang, 5; "count": people in the air at once, 12; "mps": how fast they fly, 24; "scale": how many times life size, 1.8;
//     "fromM", "toM": metres of the ride between which it is drawn (left out: always); "suits": [colours], "rope": its colour, "ropeM": how thick it is drawn, .06 }]
//   const Z = new ZipLines(parent, list, { toLocal, low })      Z.tick(dt, s: the rider's metre) · Z.dispose()
// One draw for the ropes, one for everybody on them. Silent.
import * as THREE from '../../../../vendor/three.js';

/** A line's points with the metres along it        pure: [{ x, y, z, d }] */
export function measure(path, toLocal) { let d = 0, p = null; return path.map(([la, lo, y]) => { const o = toLocal(la, lo), q = { x: o.x, y, z: o.z }; if (p) d += Math.hypot(q.x - p.x, q.y - p.y, q.z - p.z); p = q; return { ...q, d }; }); }
/** Where one is after d metres, and which way the line runs there        pure: { x, y, z, fx, fy, fz } */
export function along(P, d) {
  const L = P[P.length - 1].d, w = Math.max(0, Math.min(L, d)); let i = Math.min(P.length - 2, Math.floor(w / L * (P.length - 1))); while (i > 0 && P[i].d > w) i--; while (i < P.length - 2 && P[i + 1].d < w) i++;
  const a = P[i], b = P[i + 1], n = b.d - a.d || 1, t = (w - a.d) / n; return { x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t, z: a.z + (b.z - a.z) * t, fx: (b.x - a.x) / n, fy: (b.y - a.y) / n, fz: (b.z - a.z) / n };
}

/** Somebody flying head first (towards −z), hung 1.2 m under the rope, whose height is y 0: white where the suit's own colour goes        pure: { position, normal, color, index } */
export function flierGeometry() {
  const P = [], N = [], C = [], I = [];
  const tube = (a, b, r0, r1, c, S = 7) => { const A = new THREE.Vector3(...a), d = new THREE.Vector3(...b).sub(A), n = d.clone().normalize(), u = Math.abs(n.y) > .9 ? new THREE.Vector3(1, 0, 0) : new THREE.Vector3(0, 1, 0); u.cross(n).normalize(); const w = new THREE.Vector3().crossVectors(n, u), o = P.length / 3; for (const [k, r] of [[0, r0], [1, r1]]) for (let i = 0; i < S; i++) { const t = i / S * Math.PI * 2, e = u.clone().multiplyScalar(Math.cos(t)).addScaledVector(w, Math.sin(t)); P.push(A.x + d.x * k + e.x * r, A.y + d.y * k + e.y * r, A.z + d.z * k + e.z * r); N.push(e.x, e.y, e.z); C.push(...c); } for (let i = 0; i < S; i++) { const j = (i + 1) % S; I.push(o + i, o + j, o + S + i, o + j, o + S + j, o + S + i); } };
  const ball = (x, y, z, r, c) => { const g = new THREE.SphereGeometry(r, 9, 7), o = P.length / 3; for (let i = 0; i < g.attributes.position.count; i++) { P.push(x + g.attributes.position.getX(i), y + g.attributes.position.getY(i), z + g.attributes.position.getZ(i)); N.push(g.attributes.normal.getX(i), g.attributes.normal.getY(i), g.attributes.normal.getZ(i)); C.push(...c); } for (const i of g.index.array) I.push(o + i); g.dispose(); };
  const W = [1, 1, 1], D = [.08, .085, .1], H = [.85, .85, .8], y = -1.25;
  tube([0, y, -.42], [0, y - .02, .28], .21, .17, W); ball(0, y, -.42, .21, W); for (const s of [-1, 1]) { tube([s * .09, y - .02, .24], [s * .15, y + .04, 1.15], .105, .06, D); tube([s * .15, y + .04, 1.15], [s * .16, y - .06, 1.38], .06, .05, D); tube([s * .19, y + .02, -.38], [s * .62, y + .10, -.52], .075, .06, W); tube([s * .62, y + .10, -.52], [s * 1.0, y + .20, -.40], .055, .045, W); tube([s * .13, y + .16, -.25], [0, -.1, .05], .014, .014, D, 4); tube([s * .11, y + .1, .7], [0, -.1, .1], .014, .014, D, 4); }
  ball(0, y + .06, -.74, .165, H); tube([0, 0, -.22], [0, 0, .26], .085, .085, D);
  // the streamer: two waving bands from the ankles
  for (const s of [-1, 1]) { const o = P.length / 3, n = 7; for (let i = 0; i <= n; i++) { const t = i / n, z = 1.35 + 2.6 * t, w = .10 * (1 - t * .5), h = y + .05 + .16 * Math.sin(t * 7 + s) * t, x = s * (.15 + .12 * t); for (const q of [-1, 1]) { P.push(x + q * w, h + q * .05, z); N.push(0, 1, 0); C.push(...W); } } for (let i = 0; i < n; i++) { const a = o + i * 2; I.push(a, a + 2, a + 1, a + 1, a + 2, a + 3, a, a + 1, a + 2, a + 1, a + 3, a + 2); } }
  return { position: P, normal: N, color: C, index: I };
}

export class ZipLines {
  constructor(parent, list, { toLocal, low = false }) {
    this.group = new THREE.Group(); this.group.name = 'Zip line'; this.group.userData.bake = false; parent.add(this.group); this.t = 0; this.mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .7, metalness: 0 });
    const q3 = new THREE.Quaternion(), M = new THREE.Matrix4(), up = new THREE.Vector3(0, 1, 0), eye = new THREE.Vector3(), to = new THREE.Vector3(), one = new THREE.Vector3(); this.tmp = { q3, M, up, eye, to, one };
    this.list = (list || []).map((q) => {
      const P = measure(q.path, toLocal), L = P[P.length - 1].d, half = (q.apartM ?? 5) / 2, f = flierGeometry(), g = new THREE.BufferGeometry(); for (const [a, v] of [['position', f.position], ['normal', f.normal], ['color', f.color]]) g.setAttribute(a, new THREE.Float32BufferAttribute(v, 3)); g.setIndex(f.index);
      const count = low ? Math.ceil((q.count ?? 12) / 2) : q.count ?? 12, people = new THREE.InstancedMesh(g, this.mat, count), suits = (q.suits || ['#e2402c', '#f2b32a', '#2f7fc4', '#f2efe6', '#e8702a']).map((c) => new THREE.Color(c)); people.name = 'Zip line fliers'; people.frustumCulled = false; people.castShadow = false; people.userData.bake = false;
      for (let i = 0; i < count; i++) people.setColorAt(i, suits[i % suits.length]);
      // the ropes: a four-sided thread each, drawn a little thicker than they are, so that they are seen at all
      const V = [], NN = [], CC = [], II = [], r = q.ropeM ?? .06, c = new THREE.Color(q.rope || '#c9cdd0'); for (const s of [-1, 1]) { const o = V.length / 3; P.forEach((p, i) => { const a = P[Math.max(0, i - 1)], b = P[Math.min(P.length - 1, i + 1)], n = Math.hypot(b.x - a.x, b.z - a.z) || 1, rx = -(b.z - a.z) / n, rz = (b.x - a.x) / n; for (const [u, v] of [[1, 0], [0, 1], [-1, 0], [0, -1]]) { V.push(p.x + rx * (s * half + u * r), p.y + v * r, p.z + rz * (s * half + u * r)); NN.push(rx * u, v, rz * u); CC.push(c.r, c.g, c.b); } if (i) for (let k = 0; k < 4; k++) { const e = o + (i - 1) * 4, j = (k + 1) % 4; II.push(e + k, e + j, e + 4 + k, e + j, e + 4 + j, e + 4 + k); } }); }
      const rg = new THREE.BufferGeometry(); for (const [a, v] of [['position', V], ['normal', NN], ['color', CC]]) rg.setAttribute(a, new THREE.Float32BufferAttribute(v, 3)); rg.setIndex(II); const rope = new THREE.Mesh(rg, this.mat); rope.name = 'Zip line ropes'; rope.userData.bake = false; rope.castShadow = false; this.group.add(rope, people); return { q, P, L, half, people, rope, count };
    }); this.tick(0, null);
  }
  tick(dt, s = null) {
    this.t += Math.min(.1, dt || 0); const { q3, M, up, eye, to, one } = this.tmp;
    for (const z of this.list) {
      const on = s == null || (s >= (z.q.fromM ?? -1e9) && s <= (z.q.toM ?? 1e9)); z.people.visible = z.rope.visible = on; if (!on) continue; const k = z.q.scale ?? 1.8;
      for (let i = 0; i < z.count; i++) { const d = ((i + .3 * (i % 3 === 1)) / z.count * z.L + this.t * (z.q.mps ?? 24)) % z.L, a = along(z.P, d), n = Math.hypot(a.fx, a.fz) || 1, side = (i % 2 ? 1 : -1) * z.half, sway = Math.sin(this.t * .9 + i * 2.1) * .10; eye.set(a.x - a.fz / n * side, a.y, a.z + a.fx / n * side); to.set(a.fx, a.fy, a.fz).add(eye); M.lookAt(eye, to, up); q3.setFromRotationMatrix(M); M.compose(eye, q3, one.setScalar(k)); M.multiply(new THREE.Matrix4().makeRotationZ(sway)); z.people.setMatrixAt(i, M); }
      z.people.instanceMatrix.needsUpdate = true;
    }
  }
  dispose() { for (const z of this.list) { z.people.geometry.dispose(); z.people.dispose(); z.rope.geometry.dispose(); } this.mat.dispose(); this.group.removeFromParent(); }
}
