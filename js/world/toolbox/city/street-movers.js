// What goes by itself beside a route: a train on its line, towboats on a river, the cars of an incline, sledges down a hill. [pittsburgh, 21 Dec 2026] (owner: "Movement: running incline cars, towboats, a train and kids sledding")
//
//   "street": { "movers": [{ "kind": "line",  "cars": ["loco", "hopper", …], "gapM": 15, "atM" / "fromM"–"toM" + "side" + "lat" | "path": [[lat, lon], …], "y"?, "speed", "offsetM"?, "meetM"? (the metre at which it sets out to meet you) }     wraps round: gone at its end, back at its start
//                             any of them: "meet": { "atM", "fromM", "pathM"?, "stand"? (it waits in full view at its start until then) } [pittsburgh, third polish]: timed by the rider's own pace. From fromM on it hurries or dawdles a little so that, as he comes to atM, its front is pathM along its line (a shuttle: half way, where its two cars pass)
//                           { "kind": "shuttle", "asset", "path": [[lat, lon], …], "upM"?, "speed", "waitS", "phase"?, "trackM"? (m to its right) }                                                           to and fro, waiting at each end
//                           { "kind": "sled", "asset", "atM", "side", "from", "to" (m out from the road's middle), "speed", "count" }] }                                             down, gone, and down again
//                           { "kind": "spin", "asset", "at": [lat, lon], "y" (its hub, m above the sea), "yaw", "rpm" } [paris treatment, 23 Dec 2026]                                              a mill's sails: they turn about their own middle, in the plane they face; "axis": "y": a merry-go-round
//   const M = new StreetMovers(parent, StreetKit, kitData, specs, { frameAt, heightAt, toLocal, low, sky })      M.tick(dt, camera) · M.light(fn) · M.dispose()
// The street kit's own models, in a batch apart (what moves sends its places again every frame). Nothing here is ever on the ridden road.
const D = 180 / Math.PI;
/** a line of points as one that knows its length: at(s) → { x, z, y, fx, fz }        pure */
export function track(pts) {
  const S = [0]; for (let i = 1; i < pts.length; i++) S.push(S[i - 1] + Math.hypot(pts[i].x - pts[i - 1].x, pts[i].z - pts[i - 1].z));
  return { length: S.at(-1), at(s) { let i = 1; const q = Math.max(0, Math.min(S.at(-1), s)); while (i < S.length - 1 && S[i] < q) i++; const a = pts[i - 1], b = pts[i], L = S[i] - S[i - 1] || 1, t = (q - S[i - 1]) / L; return { x: a.x + (b.x - a.x) * t, z: a.z + (b.z - a.z) * t, y: a.y + (b.y - a.y) * t, fx: (b.x - a.x) / L, fz: (b.z - a.z) / L }; } };
}
/** where a thing is at time t: how far along, and whether it is there at all; dir −1: on its way back        pure */
export function placeAt(m, t, L) {
  if (m.kind === 'shuttle') { const T = L / m.speed, W = m.waitS ?? 12, P = 2 * (T + W), u = (((t + (m.phase || 0) * P) % P) + P) % P, ease = (k) => k * k * (3 - 2 * k); return u < T ? { s: ease(u / T) * L, dir: 1, on: true } : u < T + W ? { s: L, dir: 1, on: true } : u < 2 * T + W ? { s: (1 - ease((u - T - W) / T)) * L, dir: -1, on: true } : { s: 0, dir: -1, on: true }; }
  if (m.kind === 'sled') { const T = L / m.speed, P = T + (m.waitS ?? 6), u = (((t + (m.phase || 0) * P) % P) + P) % P; return { s: Math.min(L, L * (u / T) ** 1.5), dir: 1, on: u < T + 1.5 }; }
  const P = L + (m.restM ?? 200), s = ((t * m.speed + (m.offsetM || 0)) % P + P) % P; return { s, dir: 1, on: s > 2 && s < L - 2 };
}
/** how fast a thing's own clock should run to be in its place when the rider is in his: err s late (+) or early, tau s to go        pure */
export const paceOf = (err, tau) => (tau > .5 ? Math.max(.45, Math.min(1.9, 1 + err / Math.max(4, tau * .8))) : 1);
export class StreetMovers {
  constructor(parent, StreetKit, kit, specs, { frameAt, heightAt, toLocal, low = false, sky = {}, fade = false, roadAt = null }) {
    this.t = 0; this.items = []; this.roadAt = roadAt; this.met = new Map();
    const side = (m, lat) => { const f = frameAt(m), x = f.x - f.fz * lat, z = f.z + f.fx * lat; return { x, z, y: f.y }; };
    for (const m of specs) {
      if (m.kind === 'spin') { const p = toLocal(m.at[0], m.at[1]); this.items.push({ asset: m.asset, x: p.x, y: m.y, z: p.z, rot: m.yaw || 0, scale: m.scale || 1, moves: true, foot: false, m }); continue; }
      const sg = m.side === 'left' ? -1 : 1; let pts = [];
      if (m.path) pts = m.path.map(([la, lo]) => { const p = toLocal(la, lo); return { x: p.x, z: p.z, y: m.y ?? heightAt(p.x, p.z) + (m.upM || 0) }; });
      else if (m.kind === 'sled') { for (let l = m.from; l >= m.to; l -= 2) { const p = side(m.atM, sg * l); pts.push({ ...p, y: heightAt(p.x, p.z) + .04 }); } if (pts[0].y - pts.at(-1).y < (m.dropM ?? 2)) continue; }
      else for (let s = m.fromM; s <= m.toM; s += 12) { const p = side(s, sg * m.lat); pts.push({ ...p, y: m.y ?? p.y + (m.upM || 0) }); }
      if (m.trackM && pts.length > 1) { const a = pts[0], b = pts.at(-1), L = Math.hypot(b.x - a.x, b.z - a.z) || 1, nx = -(b.z - a.z) / L * m.trackM, nz = (b.x - a.x) / L * m.trackM; pts = pts.map((p) => ({ ...p, x: p.x + nx, z: p.z + nz })); }      // (an incline's two cars, each on its own rails)
      if (m.reverse) pts.reverse(); if (pts.length < 2) continue; const T = track(pts), n = m.kind === 'sled' ? (low ? 1 : m.count || 2) : 1, cars = m.cars || [m.asset];
      for (let k = 0; k < n; k++) cars.forEach((asset, i) => this.items.push({ asset, x: pts[0].x, y: pts[0].y, z: pts[0].z, rot: 0, paint: m.paints?.[(i + k) % m.paints.length], scale: m.scale || 1, moves: true, T, m: { ...m, phase: (m.phase || 0) + k / n, offsetM: (m.offsetM || 0) - i * (m.gapM || 0) + (m.gapM ? cars.length * m.gapM : 0) } }));
    }
    this.kit = new StreetKit(parent, kit, this.items, { low, sky, name: 'Movers', fade }); this.items = this.kit.items || []; this.spins = this.items.filter((q) => q.m.kind === 'spin'); if (this.spins.length) this.items = this.items.filter((q) => q.m.kind !== 'spin'); this.group = this.kit.group;
  }
  tick(dt, camera) {
    this.t += dt; const c = camera.position || camera, s = this.met.size || this._asks !== false ? this.roadAt?.(c.x, c.z)?.s : null;
    // (meetM: it sets out as you come past that metre, so that you meet it; and waits for you again after)
    if (this._asks == null) this._asks = this.items.some((q) => q.m.meetM != null || q.m.meet); if (this._asks && s != null) for (const q of this.items) { const m = q.m.meetM; if (m == null) continue; const on = this.met.get(m); if (on == null ? s > m && s < m + 300 : s < m - 200 || s > m + 1500) this.met.set(m, on == null ? this.t : null); }
    this._pace(dt, s ?? null);
    for (const q of this.items) { const w = q.m.meet ? this._timed(q) : q.m.meetM != null ? this._meet(q) : placeAt(q.m, this.t, q.T.length), p = q.T.at(w.s); q.hidden = !w.on; if (q.hidden || Math.hypot(p.x - c.x, p.z - c.z) > q.reach + 80) { q.x = p.x; q.z = p.z; continue; } const d = q.m.turns === false ? 1 : w.dir; this.kit.move(q, p.x, p.y, p.z, Math.atan2(-p.fx * d, -p.fz * d) * D + (q.m.rot || 0)); }
    for (const q of this.spins) if (Math.hypot(q.x - c.x, q.z - c.z) < q.reach) { this.kit.move(q, q.x, q.y, q.z, q.rot); this._put ||= this.kit._m.clone(); this._turn ||= this.kit._m.clone(); this._put.copy(this.kit._m).multiply(this._turn[q.m.axis === 'y' ? 'makeRotationY' : 'makeRotationZ'](this.t * (q.m.rpm || 4) * Math.PI / 30)); this.kit.mesh.setMatrixAt(q.i, this._put); if (q.twin != null) this.kit.mesh.setMatrixAt(q.twin, this._put); }
    this.kit.tick(dt, camera);
  }
  _meet(q) { const t0 = this.met.get(q.m.meetM); if (t0 == null) return { s: 0, dir: 1, on: false }; const s = (this.t - t0) * q.m.speed + (q.m.offsetM || 0) - (q.m.trainM || 0); return { s: Math.max(0, s), dir: 1, on: s > 0 && s < q.T.length }; }
  /** (meet) The rider's pace, and each such thing's clock. */
  _pace(dt, s) {
    const M = this.clocks ||= [...new Set(this.items.filter((q) => q.m.meet).map((q) => q.m.meet))].map((m) => { const q = this.items.find((o) => o.m.meet === m); return { m, k: q.m, L: q.T.length, t: 0, on: q.m.kind === 'shuttle' }; }); if (!M.length || s == null || !(dt > 0)) return;
    const d = s - (this._s0 ?? s); this._s0 = s; if (Math.abs(d) < 20) this._v = (this._v ?? 7) + (Math.max(0, d / dt) - (this._v ?? 7)) * Math.min(1, dt * .8); const v = Math.max(2.5, this._v ?? 7);
    for (const c of M) {
      const { m, k, L } = c, tau = (m.atM - s) / v, near = s > m.fromM && s < m.atM; if (k.kind === 'shuttle') { const P = 2 * (L / k.speed + (k.waitS ?? 12)); let e = 0; if (near) { e = L / k.speed / 2 - (c.t + tau); e = ((e % (P / 2)) + P / 2) % (P / 2); if (e > P / 4) e -= P / 2; } c.t += dt * (near ? paceOf(e, tau) : 1); continue; }
      if (near && (!c.on || tau > 15 && Math.abs(m.pathM / k.speed - c.t - tau) > 20)) { c.on = true; c.t = m.pathM / k.speed - tau; } else if (c.on && (s < m.fromM - 60 || s > m.atM + 1500)) c.on = false; if (c.on) c.t += dt * (near ? paceOf(m.pathM / k.speed - c.t - tau, tau) : 1);
    }
  }
  _timed(q) { const c = this.clocks?.find((o) => o.m === q.m.meet); if (!c?.on && !q.m.meet.stand) return { s: 0, dir: 1, on: false }; if (q.m.kind === 'shuttle') return placeAt(q.m, c.t, q.T.length); const s = (c ? c.on ? Math.max(c.t, q.m.meet.stand ? 0 : -1e9) : 0 : 0) * q.m.speed + (q.m.offsetM || 0) - (q.m.trainM || 0); return { s: Math.max(0, s), dir: 1, on: s > 0 && s < q.T.length }; }
  dispose() { this.kit.dispose(); }
}
