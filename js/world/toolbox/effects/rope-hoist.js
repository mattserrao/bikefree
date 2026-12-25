// A load drawn up a cliff on a rope: a net of cord with sacks and a man in it, as goods and people once went up to a house on a rock; it climbs as the rider comes near, so the way up is always seen. [meteora treatment, 25 Dec 2026]
//
//   scene "hoists": [{ "lat", "lon" (where the rope hangs), "footM", "topM" (metres above the sea: where the load starts and where it is taken in; the rope goes 3 m higher), "riseM": [a, b] (metres of the ride: it leaves the ground at a and is up at b),
//     "sizeK": 1 (how many times life size), "rope", "cord" (colours) }]
//   const H = new RopeHoists(parent, list, { toLocal, low })      H.tick(dt, s) · H.dispose()
// One draw for each load with its rope. It sways a little and turns slowly; between two riders' passes it waits at the foot.
import * as THREE from '../../../../vendor/three.js';

const smooth = (t) => { const k = Math.max(0, Math.min(1, t)); return k * k * (3 - 2 * k); };
/** How high the load hangs for a rider at s metres        pure */
export const loadAt = (q, s) => q.footM + (q.topM - q.footM) * smooth((s - q.riseM[0]) / ((q.riseM[1] - q.riseM[0]) || 1));

/** The net and what is in it, its hook at the origin        pure: { position, normal, color, index } */
export function netGeometry({ cord = '#d9c290', low = false } = {}) {
  const P = [], N = [], C = [], I = [], col = (h) => new THREE.Color(h), prof = [[.05, 0], [.16, -.5], [.55, -1.15], [1.0, -1.9], [1.12, -2.6], [.86, -3.2], [.32, -3.55], [.02, -3.6]];
  const tube = (a, b, r, c) => { const d = new THREE.Vector3().subVectors(b, a).normalize(), u = new THREE.Vector3(0, 1, 0).cross(d); if (u.lengthSq() < 1e-4) u.set(1, 0, 0); u.normalize(); const w = new THREE.Vector3().crossVectors(d, u), o = P.length / 3; for (const e of [a, b]) for (let i = 0; i < 4; i++) { const t = i * Math.PI / 2, n = u.clone().multiplyScalar(Math.cos(t)).addScaledVector(w, Math.sin(t)); P.push(e.x + n.x * r, e.y + n.y * r, e.z + n.z * r); N.push(n.x, n.y, n.z); C.push(c.r, c.g, c.b); } for (let i = 0; i < 4; i++) { const j = (i + 1) % 4; I.push(o + i, o + 4 + i, o + j, o + j, o + 4 + i, o + 4 + j); } };
  const at = (j, a) => new THREE.Vector3(Math.cos(a) * prof[j][0], prof[j][1], Math.sin(a) * prof[j][0]), S = low ? 8 : 14, c = col(cord);
  for (let j = 0; j < prof.length - 1; j++) for (let i = 0; i < S; i++) for (const q of j < 2 ? [0] : [-1, 1]) tube(at(j, (i + (j % 2) * .5) / S * Math.PI * 2), at(j + 1, (i + (j % 2) * .5 + q * .5) / S * Math.PI * 2), .022, c);
  const ball = (x, y, z, r, sy, hex) => { const g = new THREE.SphereGeometry(r, low ? 6 : 10, low ? 5 : 8), o = P.length / 3, k = col(hex); for (let i = 0; i < g.attributes.position.count; i++) { P.push(x + g.attributes.position.getX(i), y + g.attributes.position.getY(i) * sy, z + g.attributes.position.getZ(i)); N.push(g.attributes.normal.getX(i), g.attributes.normal.getY(i), g.attributes.normal.getZ(i)); C.push(k.r, k.g, k.b); } for (const i of g.index.array) I.push(o + i); g.dispose(); };
  ball(-.42, -2.75, .2, .46, .9, '#c9b48a'); ball(.38, -2.85, .34, .44, .85, '#b89c6c'); ball(.05, -2.9, -.45, .46, .8, '#d4c39c'); ball(.12, -2.05, -.1, .34, 1.5, '#262321'); ball(.12, -1.38, -.12, .15, 1.1, '#c49a78'); ball(.12, -1.22, -.12, .16, .8, '#1d1b1a'); ball(-.35, -2.0, -.3, .24, 1, '#b5442e');
  return { position: P, normal: N, color: C, index: I };
}

export class RopeHoists {
  constructor(parent, list, { toLocal, low = false }) {
    this.group = new THREE.Group(); this.group.name = 'Rope hoists'; this.group.userData.bake = false; parent.add(this.group); this.t = 0; this.mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .9, metalness: 0 });
    this.list = list.map((q) => {
      const o = toLocal(q.lat, q.lon), k = q.sizeK || 1, n = netGeometry({ cord: q.cord, low }), g = new THREE.BufferGeometry(); for (const [a, v] of [['position', n.position], ['normal', n.normal], ['color', n.color]]) g.setAttribute(a, new THREE.Float32BufferAttribute(v, 3)); g.setIndex(n.index); g.scale(k, k, k);
      const net = new THREE.Mesh(g, this.mat), rg = new THREE.CylinderGeometry(.035 * k, .035 * k, 1, 5); rg.translate(0, .5, 0); const c = new THREE.Color(q.rope || '#c9b48a'), m = rg.attributes.position.count; rg.setAttribute('color', new THREE.Float32BufferAttribute(Array.from({ length: m * 3 }, (_, i) => [c.r, c.g, c.b][i % 3]), 3)); const rope = new THREE.Mesh(rg, this.mat);
      net.name = 'Hoist load'; rope.name = 'Hoist rope'; net.castShadow = true; for (const e of [net, rope]) { e.userData.bake = false; e.frustumCulled = false; e.position.set(o.x, q.footM, o.z); this.group.add(e); } return { q, net, rope, k, y: null };
    }); this.tick(0, 0);
  }
  tick(dt, s = 0) {
    this.t += Math.min(.1, dt || 0); for (const h of this.list) { const want = loadAt(h.q, s); h.y = h.y == null || Math.abs(want - h.y) > 25 ? want : h.y + (want - h.y) * Math.min(1, dt * 2.5); const top = h.q.topM + 3, a = Math.sin(this.t * .7) * .012; h.net.position.y = h.y; h.net.rotation.set(a * 2, this.t * .22, a); h.rope.position.y = h.y; h.rope.scale.y = Math.max(.1, top - h.y); this.group.visible = Math.abs(s - h.q.riseM[1]) < 2600; }
  }
  dispose() { for (const h of this.list) { h.net.geometry.dispose(); h.rope.geometry.dispose(); } this.mat.dispose(); this.group.removeFromParent(); }
}
