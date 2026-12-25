// Geese on the water that go up together as the rider comes, gather into a V and cross the road ahead of him. [central park treatment, 24 Dec 2026]
//
//   scene "skein": [{ "atM", "side", "lat": m from the road's middle, "waterM": the water's height above the sea, "count": 34, "spreadM": 30, "riseM": how near he may come, 95, "size": how much larger than life, 1.8, "highM": how much higher than about 12 m the V flies, 0, "gapM": from bird to bird in the V, 3.1 }]
//   const S = new Skein(parent, list, { frameAt, index, dist, low })      S.tick(dt, camera) · S.dispose()
// place(b, t, L) says where a bird is. Two draws, only while the flock is within 900 m; two birds in three on Light. Silent.
import * as THREE from '../../../../vendor/three.js';

const ease = (k) => { const t = Math.max(0, Math.min(1, k)); return t * t * t * (t * (t * 6 - 15) + 10); };
/** where a bird is t seconds after the flock went up, in metres along the road from where it sat, out from its own water, and up; flap 0–1        pure */
export function place(b, t, D = null) {
  const u = t - b.wait; if (u <= 0) return { a: b.a + Math.sin(t * .11 + b.k * 9) * .5, l: b.l, y: 0, flap: 0 };
  const run = Math.min(u, 1.6), go = ease(u / 11), v = D == null ? 3.1 * run + Math.max(0, u - 1.6) * 8.6 : Math.max(0, D - b.wait * 6);      // (they run on the water first, then fly at 31 km/h, or D: as far as the rider has come since, so they keep their place ahead of him, and slowly in over the road)
  return { a: b.a * (1 - go) + b.va * go + v, l: b.l * (1 - go) + b.vl * go - go * 20 - Math.max(0, u - 9) * 1.9, y: ease((u - 1.1) / 8) * (10.5 + b.k * 1.4) + Math.max(0, u - 9) * .55 + Math.sin(u * 1.1 + b.k * 8) * .35 * go, flap: 1 };
}
/** the flock's own V: the first bird leads, the rest fall back to both sides by turns        pure */
export function wedge(i, gap = 3.1) { const n = Math.ceil(i / 2), s = i % 2 ? 1 : -1; return { va: 26 - n * gap, vl: s * n * gap * .62 * (s > 0 ? 1 : .8) }; }

export class Skein {
  constructor(parent, list, { frameAt, index = null, dist = null, low = false }) {
    this.index = index; this.dist = dist; this.frameAt = frameAt; this.group = new THREE.Group(); this.group.name = 'Skein of geese'; parent.add(this.group); this.n = 0; this.s = NaN; let q = 11; const rnd = () => ((q = (q * 16807) % 2147483647) - 1) / 2147483646;
    this.flocks = list.map((c) => { const N = Math.max(5, Math.round((c.count || 34) * (low ? .66 : 1))); return { c, D: 0, f: frameAt(c.atM), sg: c.side === 'right' ? 1 : -1, t: -1, idle: 0, birds: Array.from({ length: N }, (_, i) => { const r = Math.sqrt(rnd()) * (c.spreadM || 30), w = rnd() * 6.283; return { a: Math.cos(w) * r, l: Math.sin(w) * r * .55, k: rnd(), wait: i * .055 + rnd() * .5, yaw: (rnd() - .5) * 1.6, beat: rnd() * 6, ...wedge(i, c.gapM) }; }) }; });
    const P = [], C = [], col = (h) => new THREE.Color(h), tri = (a, b, d, k) => { P.push(...a, ...b, ...d); for (let i = 0; i < 3; i++) C.push(k.r, k.g, k.b); }, mk = () => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P.splice(0), 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C.splice(0), 3)); g.computeVertexNormals(); return g; };
    // a grey goose, head +z: [z, radius, height, colour above, colour below]
    const back = col('#8a7a66'), belly = col('#b5a78f'), neck = col('#2b2a2a'), cheek = col('#f3efe6'), tail = col('#2f2a26'), rump = col('#d9d0be'), R = [[-.60, .015, .07, tail], [-.44, .085, .06, rump], [-.34, .125, .05, back], [0, .19, .02, back], [.28, .14, .05, back], [.40, .065, .10, neck], [.70, .05, .15, neck], [.80, .068, .17, cheek], [.90, .035, .15, neck], [.99, .01, .14, neck]], n = 7, at = ([z, r, y], j) => [Math.cos(j / n * 6.283) * r, y + Math.sin(j / n * 6.283) * r, z];
    for (let i = 0; i + 1 < R.length; i++) for (let j = 0; j < n; j++) { const under = Math.sin((j + .5) / n * 6.283) < -.2, k = under && i > 1 && i < 5 ? belly : R[i][3], a = at(R[i], j), b = at(R[i], j + 1), d = at(R[i + 1], j), e = at(R[i + 1], j + 1); tri(a, d, b, k); tri(b, d, e, k); }
    const bodyG = mk(), w1 = col('#75675a'), w2 = col('#3a332d'), w3 = col('#a39482'); tri([.10, .08, .24], [.10, .08, -.22], [.48, .10, -.18], w3); tri([.10, .08, .24], [.48, .10, -.18], [.50, .11, .20], w1); tri([.50, .11, .20], [.48, .10, -.18], [.98, .06, -.20], w2); tri([.50, .11, .20], [.98, .06, -.20], [.86, .08, .06], w1); const wingG = mk();
    this.mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .85, side: THREE.DoubleSide }); const most = Math.max(...this.flocks.map((f) => f.birds.length), 1); this.body = new THREE.InstancedMesh(bodyG, this.mat, most); this.wings = new THREE.InstancedMesh(wingG, this.mat, most * 2);
    for (const [m, name] of [[this.body, 'Geese birds'], [this.wings, 'Geese birds, their wings']]) { m.name = name; m.frustumCulled = false; m.count = 0; m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); this.group.add(m); } this.group.visible = false;
  }
  tick(dt, camera) {
    const c = camera?.position || camera; if (!c) return; dt = Math.min(.1, dt || 0); if (!(this.n++ % 5)) { const h = this.index?.nearest(c.x, c.z, 60); if (h) this.s = this.dist[h.i]; }
    if (dt > 0) { const e = this._e ||= new THREE.Vector3(c.x, c.y, c.z), v = Math.min(15, Math.hypot(c.x - e.x, c.z - e.z) / dt); this.v = (this.v ?? 9) + (v - (this.v ?? 9)) * Math.min(1, dt * 1.5); e.set(c.x, c.y, c.z); }
    const F = this.flocks.find((f) => Math.abs(f.c.atM - this.s) < 900); this.group.visible = !!F; if (!F) return; const to = F.c.atM - this.s;
    if (F.t < 0 && to < (F.c.riseM || 95) && to > -60) F.t = 0; else if (F.t >= 0) { F.t += dt; F.D += dt * Math.max(5, this.v ?? 9); if (to > 400) { F.t = -1; F.D = 0; } } if (F.t > 60) { this.group.visible = false; return; } F.idle += dt; this._put(F, dt);
  }
  _put(F, dt) {
    const { f, sg, c } = F, S = c.size || 1.8, M = this._m ||= new THREE.Matrix4(), W = this._w ||= new THREE.Matrix4(), R = this._r ||= new THREE.Matrix4(), p = this._p ||= new THREE.Vector3(), q = this._q ||= new THREE.Vector3(), up = THREE.Object3D.DEFAULT_UP, z = this._z ||= new THREE.Vector3(S, S, S), T = this.dist?.at(-1) || 1e9, set = (o, v) => { const e = o.flap ? this.frameAt((c.atM + o.a + T) % T) || f : f, l = sg * ((c.lat || 60) + o.l), a = o.flap ? 0 : o.a; v.set(e.x + e.fx * a - e.fz * l, (c.waterM || 0) + o.y * (1 + (c.highM || 0) / 12) - .02, e.z + e.fz * a + e.fx * l); return v; };      // (in the air they follow the road's own way, so a bend does not leave them behind it)
    F.birds.forEach((b, i) => {
      const t = F.t < 0 ? -1 : F.t, o = place(b, t < 0 ? -1 : t, F.D); set(o, p); if (o.flap) { set(place(b, t + .15, F.D + 1.4), q); M.lookAt(q, p, up); } else M.makeRotationY(Math.atan2(f.fx, f.fz) + b.yaw); M.scale(z); M.setPosition(p); this.body.setMatrixAt(i, M); b.beat += dt * (o.flap ? 14 : 0);
      const beat = o.flap ? Math.sin(b.beat) * .62 + .12 : 1.32; for (const s of [0, 1]) { W.copy(M); if (s) W.multiply(R.makeScale(-1, 1, 1)); W.multiply(R.makeRotationZ(beat * (o.flap ? 1 : -.16))); if (o.flap) W.multiply(R.makeRotationX(-.20)); if (!o.flap) W.multiply(R.makeScale(.34, .6, 1)); this.wings.setMatrixAt(i * 2 + s, W); }
    });
    this.body.count = F.birds.length; this.wings.count = F.birds.length * 2; this.body.instanceMatrix.needsUpdate = this.wings.instanceMatrix.needsUpdate = true;
  }
  dispose() { for (const m of [this.body, this.wings]) { m.geometry.dispose(); m.dispose(); } this.mat.dispose(); this.group.removeFromParent(); }
}
