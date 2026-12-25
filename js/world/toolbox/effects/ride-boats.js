// Ships and sails on far water that are further on their way at every bend: where each one lies is told by the ride's own metre, not by the clock, so a view higher up finds the ship further out. [kotor treatment, 24 Dec 2026]
//
//   scene "rideBoats": { "list": [{ "asset": a kit's model (bow at −z, y 0 the water), "path": [[metre, lat, lon], …] (at least two, metres rising), "scale": 1, "turnDeg": 0 (90 for a model whose bow is at +x), "off": [along, right] m from the path (a boat of an escort), "wakeM": how long its wake is, 0; "wakeWideM": 30, "phase": 0–1, "rollDeg": 2, "lamps": [[x, y, z], …] in the model's own metres: its lights by night }], "y": the water's height, 0, "foam": [[metre, how bright 0–1], …] as the day comes up, "lit": [[metre, how much its lamps burn 0–1], …] }
//   const B = new RideBoats(parent, cfg, { kits, toLocal, metre })      B.tick(dt, camera) · B.dispose()
//   boatOn(path, s)      { x, z, dx, dz, go }: its place and way at metre s, go: how much of its speed it has        pure
// One draw a kind of boat, one for all the wakes. While the rider stands still a boat only rides the water. Off unless a scene asks.
import * as THREE from '../../../../vendor/three.js';

const cr = (a, b, c, d, t) => .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t);
/** a place on a smooth line through [m, x, z] points at metre s        pure */
export function boatOn(P, s) {
  const n = P.length; let i = 0; while (i < n - 2 && s >= P[i + 1][0]) i++; const a = P[i], b = P[i + 1], k = Math.max(0, Math.min(1, (s - a[0]) / Math.max(1, b[0] - a[0]))), p = P[Math.max(0, i - 1)], q = P[Math.min(n - 1, i + 2)], at = (t, c) => cr(p[c], a[c], b[c], q[c], t);
  const e = .02, t0 = Math.max(0, k - e), t1 = Math.min(1, k + e); let dx = at(t1, 1) - at(t0, 1), dz = at(t1, 2) - at(t0, 2); const L = Math.hypot(dx, dz) || 1; return { x: at(k, 1), z: at(k, 2), dx: dx / L, dz: dz / L, go: s > P[0][0] && s < P[n - 1][0] ? Math.min(1, (s - P[0][0]) / 250, (P[n - 1][0] - s) / 250) : 0 };
}

/** the foam a ship leaves: two arms that spread, a churned strip between them; white, its strength in the colour's fourth number (z 0 the stern, 1 the end) */
function foam() {
  const P = [], C = [], N = [], I = [], n = 16, cols = [[-1, 0], [-.86, 1], [-.62, .25], [-.2, .30], [0, .8], [.2, .30], [.62, .25], [.86, 1], [1, 0]];
  for (let i = 0; i <= n; i++) { const t = i / n, w = .16 + .84 * t ** .8; for (const [u, a] of cols) { const mid = Math.abs(u) < .3; P.push(u * w * .5, 0, t); N.push(0, 1, 0); C.push(1, 1, 1, a * (mid ? 1.6 * (1 - t) ** 1.1 : 1.0 * (1 - t) ** 1.2) * Math.min(1, t * 9 + .25)); } if (i) for (let k = 0; k + 1 < cols.length; k++) { const a = (i - 1) * cols.length + k, b = i * cols.length + k; I.push(a, b, a + 1, a + 1, b, b + 1); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 4)); g.setIndex(I); return g;
}

/** between [metre, value] pairs        pure */
export const along = (F, v) => { let k = F[0][1]; for (let i = 1; i < F.length; i++) if (v > F[i - 1][0]) k = F[i - 1][1] + (F[i][1] - F[i - 1][1]) * Math.min(1, (v - F[i - 1][0]) / (F[i][0] - F[i - 1][0])); return k; };

export class RideBoats {
  constructor(parent, cfg, { kits, toLocal, metre }) {
    this.cfg = cfg; this.metre = metre; this.y = cfg.y || 0; this.s = null; this.t = 0; this.group = new THREE.Group(); this.group.name = 'Boats on their way'; parent.add(this.group); this.mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .55, side: THREE.DoubleSide }); this.kinds = new Map(); this.wakes = [];
    for (const q of cfg.list || []) {
      if (!this.kinds.has(q.asset)) { const g = kits.get?.(`${q.asset}-lod1`) || kits.get?.(q.asset), geo = g?.isBufferGeometry ? g : g?.geometry; if (!geo) continue; this.kinds.set(q.asset, { geo, list: [] }); }
      const b = { q, P: q.path.map(([m, la, lo]) => { const p = toLocal(la, lo); return [m, p.x, p.z]; }) }; this.kinds.get(q.asset).list.push(b); if (q.wakeM) this.wakes.push(b);
    }
    for (const [name, k] of this.kinds) { k.mesh = new THREE.InstancedMesh(k.geo, this.mat, k.list.length); k.mesh.name = `Boat ${name}`; k.mesh.frustumCulled = false; k.mesh.castShadow = false; k.mesh.receiveShadow = false; k.mesh.userData.bake = false; this.group.add(k.mesh); }
    if (this.wakes.length) { this.foamMat = new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, fog: false, polygonOffset: true, polygonOffsetFactor: -6, polygonOffsetUnits: -60 }); this.foamGeo = foam(); this.foam = new THREE.InstancedMesh(this.foamGeo, this.foamMat, this.wakes.length); this.foam.name = 'Wakes'; this.foam.frustumCulled = false; this.foam.renderOrder = 6; this.foam.userData.bake = false; this.group.add(this.foam); }
    this.lit = [...this.kinds.values()].flatMap((k) => k.list).filter((b) => b.q.lamps); if (this.lit.length) { this.lampMat = new THREE.PointsMaterial({ color: '#ffd49a', size: cfg.lampM || 9, sizeAttenuation: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false }); for (const b of this.lit) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(b.q.lamps.flat(), 3)); b.lampsAt = new THREE.Points(g, this.lampMat); b.lampsAt.name = 'Lamps aboard'; b.lampsAt.frustumCulled = false; b.lampsAt.renderOrder = 6; b.lampsAt.userData.bake = false; b.lampsAt.matrixAutoUpdate = false; this.group.add(b.lampsAt); } }
    this.m = new THREE.Matrix4(); this.o = new THREE.Object3D(); this.o.rotation.order = 'YXZ'; this._set(0);
  }
  _set(s) {
    const o = this.o, t = this.t; for (const k of this.kinds.values()) { k.list.forEach((b, i) => {
      const q = b.q, p = boatOn(b.P, s), [al, ri] = q.off || [0, 0], w = (t / 6 + (q.phase || 0)) * 6.283, r = (q.rollDeg ?? 2) * Math.PI / 180; b.x = p.x + p.dx * al - p.dz * ri; b.z = p.z + p.dz * al + p.dx * ri; b.yaw = Math.atan2(-p.dx, -p.dz); b.go = p.go;
      o.position.set(b.x, this.y + .12 * Math.sin(w), b.z); o.rotation.set(r * .4 * Math.cos(w * .8), b.yaw + (q.turnDeg || 0) * Math.PI / 180, r * Math.sin(w * .61)); o.scale.setScalar(q.scale || 1); o.updateMatrix(); k.mesh.setMatrixAt(i, o.matrix); if (b.lampsAt) { b.lampsAt.matrix.copy(o.matrix); b.lampsAt.matrixWorldNeedsUpdate = true; } }); k.mesh.instanceMatrix.needsUpdate = true; }
    this.wakes.forEach((b, i) => { const L = b.q.wakeM * Math.max(.02, b.go); o.position.set(b.x, this.y + 2.2, b.z); o.rotation.set(0, b.yaw, 0); o.scale.set((b.q.wakeWideM ?? 30) * (.3 + .7 * b.go), 1, L); o.updateMatrix(); this.foam.setMatrixAt(i, o.matrix); }); if (this.foam) this.foam.instanceMatrix.needsUpdate = true;
  }
  tick(dt, camera) {
    this.t += Math.min(.1, dt || 0); const c = camera?.position || camera, s = c ? this.metre?.(c) : null; if (s != null) { const d = this.s == null ? 1e9 : s - this.s; this.s = Math.abs(d) > 150 ? s : this.s + d * Math.min(1, (dt || .016) * 1.5); } this._set(this.s || 0);
    const v = this.s || 0; if (this.cfg.foam && this.foamMat) this.foamMat.color.setScalar(along(this.cfg.foam, v)); if (this.lampMat) { const k = along(this.cfg.lit || [[0, 0]], v); this.lampMat.opacity = k; for (const b of this.lit) b.lampsAt.visible = k > .01; }
  }
  dispose() { for (const b of this.lit) b.lampsAt.geometry.dispose(); this.lampMat?.dispose(); for (const k of this.kinds.values()) k.mesh.dispose(); this.foam?.dispose(); this.foamGeo?.dispose(); this.foamMat?.dispose(); this.mat.dispose(); this.group.removeFromParent(); }
}
