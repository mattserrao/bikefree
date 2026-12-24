// A flock that feeds on the ground beside the road, goes up as the rider comes, wheels over him and flies off: galahs, cockatoos, gulls, pigeons by their colours. [silverton treatment, 23 Dec 2026]
//
//   scene "groundFlocks": [{ "atM", "side", "lat": m from the road's middle, "count": 36, "spreadM": 9, "riseM": how near he may come, 55, "span": wing tip to wing tip in m, .8, "body", "back", "wing": colours }]
//   const F = new GroundFlocks(parent, list, { frameAt, heightAt, index, dist, low })      F.tick(dt, camera) · F.dispose()
// Never lower than 6 m over the road. Two draws, only while a flock is within 700 m; half the birds on Light. One colouring for all of a scene's flocks (the first one's). Silent.
import * as THREE from '../../../../vendor/three.js';

const TAU = Math.PI * 2, ease = (k) => { const t = Math.max(0, Math.min(1, k)); return t * t * (3 - 2 * t); };
/** where a bird is, t seconds after it went up (t < 0: on the ground): along the road, out from the road's middle (towards the flock's own side +), up; and how hard it beats its wings        pure */
export function flight(b, t) {
  const u = t - b.wait; if (u <= 0) return { a: b.a, l: b.l, y: 0, flap: 0 };
  const up = ease(u / 3.2), turn = Math.min(u * .52, TAU * .78 + b.k * .5), r = 13 + b.k * 7 + u * .9, away = Math.max(0, u - 9) * 9;
  return { a: b.a + Math.sin(turn) * r * up + away * .8 + u * 2.2, l: b.l * (1 - up * .75) + (Math.cos(turn) - 1) * -r * .62 * up * Math.sign(b.k - .5 || 1) + away * .5, y: (8 + b.k * 7) * up + Math.max(0, u - 4) * .9 + Math.sin(u * 1.3 + b.k * 9) * .7 * up, flap: 1 };
}
export class GroundFlocks {
  constructor(parent, list, { frameAt, heightAt, index = null, dist = null, low = false }) {
    this.frameAt = frameAt; this.heightAt = heightAt; this.index = index; this.dist = dist; this.group = new THREE.Group(); this.group.name = 'Ground flocks'; parent.add(this.group); this.n = 0; this.flocks = [];
    let q = 7; const rnd = () => ((q = (q * 16807) % 2147483647) - 1) / 2147483646;
    for (const c of list) { const N = Math.max(4, Math.round((c.count || 36) * (low ? .5 : 1))), f = frameAt(c.atM), sg = c.side === 'left' ? -1 : 1, birds = Array.from({ length: N }, () => { const r = Math.sqrt(rnd()) * (c.spreadM || 9), w = rnd() * TAU; return { a: Math.cos(w) * r, l: Math.max(7, (c.lat || 14) + Math.sin(w) * r), k: rnd(), wait: rnd() * 1.6, yaw: rnd() * TAU, tick: rnd() * 9 }; }); this.flocks.push({ c, f, sg, birds, t: -1 }); }
    const c = list[0] || {}, S = c.span || .8, col = (h) => new THREE.Color(h), body = col(c.body || '#d9788c'), back = col(c.back || '#b9bcc2'), wing = col(c.wing || '#a9adb5'), tip = wing.clone().multiplyScalar(.55), P = [], C = [], tri = (a, b, d, k) => { for (const v of [a, b, d]) P.push(v[0] * S, v[1] * S, v[2] * S); for (let i = 0; i < 3; i++) C.push(k.r, k.g, k.b); };
    const ring = [[-.44, .035, .02], [-.16, .10, .0], [.08, .13, .01], [.25, .085, .07], [.36, .03, .06]], n = 6, at = ([z, r, y], j) => [Math.cos(j / n * TAU) * r, y + Math.sin(j / n * TAU) * r, -z];      // (its head −z)
    for (let i = 0; i + 1 < ring.length; i++) for (let j = 0; j < n; j++) { const k = Math.sin((j + .5) / n * TAU) > .2 ? (i === 2 ? body.clone().lerp(col('#f3dfe0'), .6) : back) : body, a = at(ring[i], j), b = at(ring[i], j + 1), d = at(ring[i + 1], j), e = at(ring[i + 1], j + 1); tri(a, b, d, k); tri(b, e, d, k); } tri([-.10, .03, .66], [.10, .03, .66], [0, .02, .30], back);
    const mk = (P, C) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.computeVertexNormals(); return g; }, bodyG = mk(P.splice(0), C.splice(0));
    tri([0, 0, -.14], [0, 0, .16], [.30, 0, -.16], wing); tri([0, 0, .16], [.28, 0, .10], [.30, 0, -.16], body); tri([.30, 0, -.16], [.28, 0, .10], [.58, 0, .02], tip); const wingG = mk(P, C);
    this.mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .9, side: THREE.DoubleSide }); const most = Math.max(...this.flocks.map((f) => f.birds.length), 1); this.body = new THREE.InstancedMesh(bodyG, this.mat, most); this.wings = new THREE.InstancedMesh(wingG, this.mat, most * 2);
    for (const [m, name] of [[this.body, 'Flock bodies'], [this.wings, 'Flock wings']]) { m.name = name; m.frustumCulled = false; m.count = 0; this.group.add(m); } this.group.visible = false; this.s = NaN;
  }
  tick(dt, camera) {
    const c = camera?.position || camera; if (!c) return; dt = Math.min(.1, dt || 0); if (!(this.n++ % 5)) { const h = this.index?.nearest(c.x, c.z, 60); if (h) this.s = this.dist[h.i]; }
    const F = this.flocks.find((f) => Math.abs(f.c.atM - this.s) < 700); this.group.visible = !!F; if (!F) return; const to = F.c.atM - this.s;
    if (F.t < 0 && to < (F.c.riseM || 55) && to > -30) F.t = 0; else if (F.t >= 0) { F.t += dt; if (to > 300) F.t = -1; } if (F.t > 26) { this.group.visible = false; return; } this._put(F, dt);
  }
  _put(F, dt) {
    const { f, sg, birds } = F, M = this._m ||= new THREE.Matrix4(), W = this._w ||= new THREE.Matrix4(), R = this._r ||= new THREE.Matrix4(), p = this._p ||= new THREE.Vector3(), q = this._q ||= new THREE.Vector3(), up = THREE.Object3D.DEFAULT_UP, set = (o, v) => { const l = o.l * sg; v.set(f.x + f.fx * o.a - f.fz * l, 0, f.z + f.fz * o.a + f.fx * l); return v; };
    birds.forEach((b, i) => {
      const o = flight(b, F.t), n = flight(b, F.t + .12); set(o, p); b.g ??= this.heightAt(p.x, p.z); const base = o.y > 0 ? Math.max(b.g, f.y - 1) : b.g; p.y = base + o.y + .10; b.tick += dt; if (o.flap) { set(n, q); q.y = base + n.y + .10; M.lookAt(p, q, up); } else M.makeRotationY(b.yaw).multiply(R.makeRotationX(-.35 * Math.max(0, Math.sin(b.tick * 2.1)) ** 4)); M.setPosition(p);
      this.body.setMatrixAt(i, M); const beat = o.flap ? Math.sin(b.tick * 21 + b.k * 6) * .85 + .15 : -1.25; for (const s of [0, 1]) { W.copy(M).multiply(R.makeRotationZ(s ? Math.PI : 0)); W.multiply(R.makeRotationZ(s ? -beat : beat)); this.wings.setMatrixAt(i * 2 + s, W); }
    });
    this.body.count = birds.length; this.wings.count = birds.length * 2; this.body.instanceMatrix.needsUpdate = this.wings.instanceMatrix.needsUpdate = true;
  }
  dispose() { for (const m of [this.body, this.wings]) { m.geometry.dispose(); m.dispose(); } this.mat.dispose(); this.group.removeFromParent(); }
}
