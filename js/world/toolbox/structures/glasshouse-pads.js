// Toolbox structures: a glasshouse's frame, footprint and levelled ground, without three.js, so that the landscapes (and the
// engine's land worker) can use them. Split from glasshouse.js, which draws what stands on it. [22 Dec 2026]
import { smoothstep } from '../core/random.js';
import { ghostMask } from '../core/ghost.js';

const R_ = 6371008.8 * Math.PI / 180;

// ---------------------------------------------------------------- frames and footprints (pure)
/** A glasshouse's frame: uv (its own metres) ↔ the scene's local x/z, and its rooms and footprint. */
export function glasshouseFrame(spec, proj) {
  const lat0 = spec.origin.lat, lon0 = spec.origin.lon, yaw = (spec.yawDeg || 0) * Math.PI / 180;
  const ux = Math.cos(yaw), uy = Math.sin(yaw), vx = uy, vy = -ux;   // v: to the right of u (east-north metres)
  const ll = (u, v) => { const e = u * ux + v * vx, n = u * uy + v * vy; return [lat0 + n / R_, lon0 + e / (R_ * Math.cos(lat0 * Math.PI / 180))]; };
  const o = proj.toLocal(...ll(0, 0)), pu = proj.toLocal(...ll(100, 0)), pv = proj.toLocal(...ll(0, 100));
  const ax = (pu.x - o.x) / 100, az = (pu.z - o.z) / 100, bx = (pv.x - o.x) / 100, bz = (pv.z - o.z) / 100;
  const det = ax * bz - az * bx;
  const toXZ = (u, v) => ({ x: o.x + u * ax + v * bx, z: o.z + u * az + v * bz });
  const toUV = (x, z) => { const dx = x - o.x, dz = z - o.z; return { u: (dx * bz - dz * bx) / det, v: (ax * dz - az * dx) / det }; };
  const rooms = (spec.rooms || []).map((r, k) => ({ ...r, k, u0: r.rect[0], u1: r.rect[1], v0: r.rect[2], v1: r.rect[3] }));
  const foot = spec.footprint || [];
  let bb = [Infinity, -Infinity, Infinity, -Infinity];
  for (const [u, v] of foot) { const p = toXZ(u, v); bb = [Math.min(bb[0], p.x), Math.max(bb[1], p.x), Math.min(bb[2], p.z), Math.max(bb[3], p.z)]; }
  return { spec, toXZ, toUV, ll, rooms, foot, bb, yaw: Math.atan2(-az, ax) };
}

export const inRing = (ring, u, v) => {
  let inside = false;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const [ai, bi] = ring[i], [aj, bj] = ring[j];
    if ((bi > v) !== (bj > v) && u < ((aj - ai) * (v - bi)) / (bj - bi) + ai) inside = !inside;
  }
  return inside;
};
export const segDist = (u, v, a, b) => {
  const dx = b[0] - a[0], dy = b[1] - a[1], l2 = dx * dx + dy * dy || 1;
  const t = Math.max(0, Math.min(1, ((u - a[0]) * dx + (v - a[1]) * dy) / l2));
  return Math.hypot(a[0] + dx * t - u, a[1] + dy * t - v);
};
export const ringDist = (ring, u, v) => { let m = Infinity; for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) { const a = ring[j], b = ring[i], dx = b[0] - a[0], dy = b[1] - a[1], t = Math.max(0, Math.min(1, ((u - a[0]) * dx + (v - a[1]) * dy) / (dx * dx + dy * dy || 1))), x = a[0] + dx * t - u, y = a[1] + dy * t - v, q = x * x + y * y; if (q < m) m = q; } return Math.sqrt(m); };
export const inRect = (r, u, v, pad = 0) => u > r.u0 - pad && u < r.u1 + pad && v > r.v0 - pad && v < r.v1 + pad;

/** The route's real (not ghost) samples near a frame, in uv, with heights and metres. */
export function routeInFrame(F, route, index, margin = 60) {
  const ghost = ghostMask(route), end = route.turnIdx || route.dist.length - 1, out = [];
  for (let i = 0; i <= end; i++) {
    if (ghost?.[i]) continue;
    const x = index.xs[i], z = index.zs[i];
    if (x < F.bb[0] - margin || x > F.bb[1] + margin || z < F.bb[2] - margin || z > F.bb[3] + margin) continue;
    const { u, v } = F.toUV(x, z);
    out.push({ i, u, v, y: route.ele[i], s: route.dist[i] });
  }
  return out;
}
/** Runs of consecutive samples (polylines) from routeInFrame. */
export const runsOf = (pts) => { const runs = []; let cur = []; for (const p of pts) { if (cur.length && p.i !== cur[cur.length - 1].i + 1) { runs.push(cur); cur = []; } cur.push(p); } if (cur.length) runs.push(cur); return runs; };
/** Nearest-sample lookup on a 10 m grid (uv). */
export function sampleGrid(pts) {
  const g = new Map(), key = (a, b) => (a + 32768) * 65536 + b + 32768;
  for (const p of pts) { const k = key(Math.floor(p.u / 10), Math.floor(p.v / 10)); if (!g.has(k)) g.set(k, []); g.get(k).push(p); }
  return (u, v, reach = 2) => {
    let best = null, bd = Infinity;
    const cu = Math.floor(u / 10), cv = Math.floor(v / 10);
    for (let a = -reach; a <= reach; a++) { const x0 = (cu + a) * 10, du = Math.max(0, x0 - u, u - x0 - 10); if (du * du > bd) continue;
      for (let b = -reach; b <= reach; b++) { const y0 = (cv + b) * 10, dv = Math.max(0, y0 - v, v - y0 - 10); if (du * du + dv * dv > bd) continue;   // (a cell wholly farther than the best so far)
        const c = g.get(key(cu + a, cv + b)); if (c) for (const p of c) { const d = (p.u - u) ** 2 + (p.v - v) ** 2; if (d < bd) { bd = d; best = p; } } } }
    return best;
  };
}
/** Distance from (u, v) to the route's polyline (segments of the runs), on a 10 m grid. */
export function routeDistField(runs) {
  const g = new Map(), key = (a, b) => `${a},${b}`;
  for (const run of runs) for (let k = 1; k < run.length; k++) {
    const a = run[k - 1], b = run[k];
    for (let cu = Math.floor(Math.min(a.u, b.u) / 10) - 1; cu <= Math.floor(Math.max(a.u, b.u) / 10) + 1; cu++)
      for (let cv = Math.floor(Math.min(a.v, b.v) / 10) - 1; cv <= Math.floor(Math.max(a.v, b.v) / 10) + 1; cv++) {
        const kk = key(cu, cv); if (!g.has(kk)) g.set(kk, []); g.get(kk).push([a, b]);
      }
  }
  return (u, v) => {
    let d = Infinity, at = null;
    for (const [a, b] of g.get(key(Math.floor(u / 10), Math.floor(v / 10))) || []) {
      const dd = segDist(u, v, [a.u, a.v], [b.u, b.v]); if (dd < d) { d = dd; at = a; }
    }
    return { d, at };
  };
}

/**
 * Ground under the scene's glasshouses, for the city landscape: `at(x, z)` → { y, w } (the floor height there and
 * how much it rules: 1 inside the footprint, easing to 0 `padM` outside) or null; `sheltered(x, z)`: under glass.
 * The floor follows the path inside (each spot takes the height of the nearest path sample inside the footprint,
 * less `floorDropM`), so the ground is level where the path is and dips with it.
 */
export function makeGlasshousePads(scene, proj, route, index) {
  const specs = scene?.glasshouses || [];
  if (!specs.length) return null;
  const pads = specs.map((spec) => {
    const F = glasshouseFrame(spec, proj), pts = routeInFrame(F, route, index, 20).filter((p) => inRing(F.foot, p.u, p.v));
    const nearest = sampleGrid(pts), padM = spec.padM ?? 14, drop = spec.floorDropM ?? .45;
    const fallback = pts.length ? pts.reduce((a, p) => a + p.y, 0) / pts.length : 0;
    return { F, nearest, padM, drop, fallback, bb: [F.bb[0] - padM, F.bb[1] + padM, F.bb[2] - padM, F.bb[3] + padM] };
  });
  const at = (x, z) => {
    for (const P of pads) {
      if (!(x >= P.bb[0] && x <= P.bb[1] && z >= P.bb[2] && z <= P.bb[3])) continue;   // (NaN too)
      const { u, v } = P.F.toUV(x, z), inside = inRing(P.F.foot, u, v);
      const d = inside ? 0 : ringDist(P.F.foot, u, v);
      if (d >= P.padM) continue;
      // outside: the floor height at the nearest point of the footprint's edge (where the plinth stands)
      let qu = u, qv = v;
      if (!inside) [qu, qv] = closestOnRing(P.F.foot, u, v);
      const n = P.nearest(qu, qv, 6);
      return { y: (n ? n.y : P.fallback) - P.drop, w: 1 - smoothstep(0, P.padM, d) };
    }
    return null;
  };
  const sheltered = (x, z, pad = 0) => pads.some((P) => {
    if (!(x >= P.bb[0] && x <= P.bb[1] && z >= P.bb[2] && z <= P.bb[3])) return false;
    const { u, v } = P.F.toUV(x, z);
    return inRing(P.F.foot, u, v) || (pad > 0 && ringDist(P.F.foot, u, v) < pad);
  });
  return { at, sheltered, frames: pads.map((p) => p.F) };
}
function closestOnRing(ring, u, v) {
  let best = ring[0], bd = Infinity;
  for (let i = 0; i < ring.length; i++) {
    const a = ring[i], b = ring[(i + 1) % ring.length], dx = b[0] - a[0], dy = b[1] - a[1], l2 = dx * dx + dy * dy || 1;
    const t = Math.max(0, Math.min(1, ((u - a[0]) * dx + (v - a[1]) * dy) / l2)), p = [a[0] + dx * t, a[1] + dy * t];
    const d = Math.hypot(p[0] - u, p[1] - v); if (d < bd) { bd = d; best = p; }
  }
  return best;
}
