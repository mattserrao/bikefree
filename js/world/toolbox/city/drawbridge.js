// A bridge that opens as the rider comes by: two leaves lift, a tall ship goes through, they come down again behind it. [london treatment, 23 Dec 2026]
//
//   scene "drawbridge": { "leaf": a street kit's asset (its hinge at the origin, reaching along +x), "at": [lat, lon] the middle, "y": the hinges' height, "yaw": the bridge's own +x, "spanM": middle to hinge, "scale": 1, "maxDeg": 74, "secs": 13,
//                          "fromM", "toM": the rider's stretch while it stands open, "ship"?: { "asset", "path": [[lat, lon], …], "y", "mps", "scale", "gateM": how far along its path it waits until the way is clear } }
//   const D = new Drawbridge(parent, StreetKit, kitData, cfg, { toLocal, whereAt, low, sky, fade })      D.tick(dt, camera) · D.kit.material (for liveKit) · D.dispose()
// The street kit's own models in a batch apart. It goes by time once the rider is in the stretch, so it moves on when he stops; a route without the field has none of it.
import * as THREE from '../../../../vendor/three.js';

const RAD = Math.PI / 180, ease = (k) => k * k * (3 - 2 * k);
/** how far open (0–1) and how far the ship is (m) after dt more seconds: s inside [fromM, toM] opens it, and it shuts only behind the ship        pure */
export function step(st, cfg, s, dt, length = 0) {
  const inside = s >= cfg.fromM && s < cfg.toM, ship = cfg.ship, gate = ship?.gateM ?? 0, past = !ship || st.ship <= 0 || st.ship >= Math.min(length, ship.clearM ?? length), want = inside || !past ? 1 : 0;
  const open = Math.max(0, Math.min(1, st.open + Math.sign(want - st.open) * Math.min(Math.abs(want - st.open), dt / (cfg.secs || 13)))); let at = st.ship;
  if (ship) { const go = (ship.mps || 5) * dt; if (at < gate) at = inside || at > 0 ? Math.min(open > .7 ? Infinity : gate, at + go) : 0; else at = Math.min(length, at + go); if (at >= length && !inside && open === 0) at = 0; }
  return { open, ship: at };
}
export class Drawbridge {
  constructor(parent, StreetKit, kit, cfg, { toLocal, whereAt, low = false, sky = {}, fade = false }) {
    this.cfg = cfg; this.whereAt = whereAt; this.st = { open: 0, ship: 0 }; this.n = 0; const c = toLocal(cfg.at[0], cfg.at[1]), a = (cfg.yaw || 0) * RAD, k = cfg.scale || 1, u = [Math.cos(a), -Math.sin(a)], w = (cfg.spanM || 30) * k;
    this.leaves = [-1, 1].map((q) => ({ asset: cfg.leaf, x: c.x + u[0] * w * q, y: cfg.y, z: c.z + u[1] * w * q, rot: (cfg.yaw || 0) + (q > 0 ? 180 : 0), scale: k, moves: true, foot: false }));
    if (cfg.ship) { this.path = cfg.ship.path.map(([la, lo]) => { const p = toLocal(la, lo); return [p.x, p.z]; }); this.S = [0]; for (let i = 1; i < this.path.length; i++) this.S.push(this.S[i - 1] + Math.hypot(this.path[i][0] - this.path[i - 1][0], this.path[i][1] - this.path[i - 1][1])); this.ship = { asset: cfg.ship.asset, x: this.path[0][0], y: cfg.ship.y, z: this.path[0][1], rot: 0, scale: cfg.ship.scale || 1, moves: true, foot: false }; }
    this.length = this.S?.at(-1) || 0; this.kit = new StreetKit(parent, kit, [...this.leaves, ...(this.ship ? [this.ship] : [])], { low, sky, name: 'Drawbridge', fade }); this.group = this.kit.group; this._lift = new THREE.Matrix4(); this._put = new THREE.Matrix4();
  }
  tick(dt, camera) {
    const c = camera.position || camera; if (!this.kit.mesh) return; if (!(this.n++ % 10)) { const s = this.whereAt(c); if (s != null) { if (this.s == null || Math.abs(s - this.s) > 150) { const t = s >= this.cfg.fromM && s < this.cfg.toM ? (s - this.cfg.fromM) / 8 : 0; this.st = { open: 0, ship: 0 }; for (let i = 0; i < t; i++) this.st = step(this.st, this.cfg, s, 1, this.length); } this.s = s; } }      // (set down in the middle of it: as far on as a ride would be)
    if (this.s == null) return; this.st = step(this.st, this.cfg, this.s, Math.min(dt, .2), this.length); const lift = ease(this.st.open) * (this.cfg.maxDeg ?? 74) * RAD, set = (q, m) => { this.kit.mesh.setMatrixAt(q.i, m); if (q.twin != null) this.kit.mesh.setMatrixAt(q.twin, m); };
    for (const q of this.leaves) { this.kit.move(q, q.x, q.y, q.z, q.rot); set(q, this._put.copy(this.kit._m).multiply(this._lift.makeRotationZ(lift))); }
    if (this.ship) { const at = this.st.ship; let i = 1; while (i < this.S.length - 1 && this.S[i] < at) i++; const [ax, az] = this.path[i - 1], [bx, bz] = this.path[i], L = this.S[i] - this.S[i - 1] || 1, k = (at - this.S[i - 1]) / L; this.ship.hidden = at <= 0; this.kit.move(this.ship, ax + (bx - ax) * k, this.ship.y, az + (bz - az) * k, Math.atan2(-(bx - ax), -(bz - az)) / RAD); }
    this.kit.tick(dt, camera);
  }
  dispose() { this.kit.dispose(); }
}
