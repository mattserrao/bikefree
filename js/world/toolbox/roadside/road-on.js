// The road goes on past a one-way stage's end. [route polish 4, 17 Dec 2026 — the owner, Crown Range: "The road just stops": 27 routes had 4 m of it]
// The way is found on the ground (no map data needed): from the last heading on, the line that climbs least and keeps clear of water, of the route's own
// road and of steep side slopes; drawn with the route's own road and shoulder materials, so its colour, wear and middle line run on.
//   planRoadOn(L, route, index)  → [{ x, z, y, … }] every 4 m, or null           buildRoadOn(plan, { road, shoulder, endS }) → Group
import * as THREE from '../../../../vendor/three.js';
import { roadFrame } from './details.js';

const HALF = 3.5, STEP = 4;
/** Routes whose real road ends there: a summit car park, a harbour, a salt flat, a stadium. */
const ENDS = /^(masca|angliru|aoraki|capepoint|dalsnibba|machupicchu|milford|uyuni|lofoten|fuji|trecime|olympus|santorini|athens|roubaix|glockner|atlantic)\b/;
export const roadReallyEnds = (id) => ENDS.test(String(id));

export function planRoadOn(L, route, index, lengthM = 300) {
  const endS = route.turnS; if (!endS) return null;
  const a = roadFrame(route, index, endS - .5).position, b = roadFrame(route, index, endS - 14).position;
  let h = Math.atan2(a.z - b.z, a.x - b.x), x = a.x, z = a.z, turn = 0; const own = new Set();
  for (let i = 0; i < route.dist.length; i++) if (Math.abs(route.dist[i] - endS) < 70) own.add(i);
  const H = (u, v) => L.heightAt(u, v), P = [{ x, z, h }];
  const cost = (x0, z0, h0, dh) => {   // looked ahead 48 m along an arc that bends dh a step
    let c = Math.abs(dh) * 60 + Math.abs(dh - turn) * 90, u = x0, v = z0, q = h0, y0 = H(u, v);
    for (let k = 1; k <= 12; k++) {
      q += dh * (k < 7 ? 1 : 0); u += Math.cos(q) * STEP; v += Math.sin(q) * STEP; const y = H(u, v);
      if (L.isWater?.(u, v, y)) return 1e9;
      const n = index.nearest(u, v, 16); if (n && !own.has(n.i)) c += 400;
      const side = Math.abs(H(u - Math.sin(q) * 6, v + Math.cos(q) * 6) - H(u + Math.sin(q) * 6, v - Math.cos(q) * 6)) / 12;
      c += Math.max(0, Math.abs(y - y0) / STEP - .04) * 110 + Math.max(0, side - .12) * 26; y0 = y;
    }
    return c;
  };
  for (let d = 0; d < lengthM; d += STEP) {
    let best = null; for (const dh of [-.09, -.06, -.03, 0, .03, .06, .09]) { const c = cost(x, z, h, dh); if (!best || c < best.c) best = { c, dh }; }
    if (best.c >= 400) break;
    turn = best.dh; h += best.dh; x += Math.cos(h) * STEP; z += Math.sin(h) * STEP; P.push({ x, z, h });
  }
  if (P.length < 12) return null;
  for (let t = 0; t < 10; t++) for (let i = 2; i + 1 < P.length; i++) { P[i].x = (P[i - 1].x + 2 * P[i].x + P[i + 1].x) / 4; P[i].z = (P[i - 1].z + 2 * P[i].z + P[i + 1].z) / 4; }
  P.forEach((p, i) => { const q = P[Math.min(P.length - 1, i + 1)], o = P[Math.max(0, i - 1)], l = Math.hypot(q.x - o.x, q.z - o.z) || 1; p.rx = -(q.z - o.z) / l; p.rz = (q.x - o.x) / l; });
  // its height: the ground's, smoothed along it, at most 9 % from one step to the next, from the route's own last height and slope
  const raw = P.map((p) => H(p.x, p.z)); let y = raw.slice(); y[0] = a.y;
  for (let t = 0; t < 60; t++) y = y.map((v, i) => (i ? (y[i - 1] + 2 * v + y[Math.min(y.length - 1, i + 1)]) / 4 : a.y));
  for (let i = 1; i < y.length; i++) y[i] = Math.max(y[i - 1] - .09 * STEP, Math.min(y[i - 1] + .09 * STEP, y[i]));
  for (let t = 0; t < 12; t++) y = y.map((v, i) => (i ? (y[i - 1] + 2 * v + y[Math.min(y.length - 1, i + 1)]) / 4 : a.y));
  const plan = P.map((p, i) => ({ ...p, y: y[i] }));
  // the land is cut and filled to it: level under the road and its verge, then eased back to its own height
  const G = 40, grid = new Map(); plan.forEach((p) => { for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) { const k = `${Math.floor(p.x / G) + i},${Math.floor(p.z / G) + j}`; (grid.get(k) || grid.set(k, []).get(k)).push(p); } });
  const own0 = L.heightAt.bind(L);
  L.heightAt = (x, z, ...r) => {
    const h0 = own0(x, z, ...r), near_ = grid.get(`${Math.floor(x / G)},${Math.floor(z / G)}`); if (!near_) return h0;
    let d = 1e9, q = null; for (const p of near_) { const e = Math.hypot(p.x - x, p.z - z); if (e < d) { d = e; q = p; } }
    if (!q || q === plan[0] && (x - q.x) * Math.cos(q.h) + (z - q.z) * Math.sin(q.h) < 0) return h0;
    const dy = q.y - .14 - h0, w = 4 + Math.abs(dy) * 1.8, t = Math.max(0, Math.min(1, (d - HALF - 2.6) / w)); return h0 + dy * (1 - t * t * (3 - 2 * t));
  };
  return plan;
}

/** The road and its shoulder. The marks and wear are the route's last stretch read backwards (v runs down from endS). */
export function buildRoadOn(plan, { road, shoulder, endS }) {
  const g = new THREE.Group(); g.name = 'Road on past the end'; const n = plan.length;
  const ribbon = (half, lift, repeat, mat, color, order) => {
    const pos = [], uv = [], col = [], idx = [];
    plan.forEach((p, i) => { for (const s of [-1, 1]) { pos.push(p.x + p.rx * half * s, p.y + lift, p.z + p.rz * half * s); uv.push(s < 0 ? 0 : 1, (endS - i * STEP) / repeat); col.push(1, 1, 1, 1); } if (i + 1 < n) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } });
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); geo.setIndex(idx);
    if (color) geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 4));
    geo.computeVertexNormals(); const m = new THREE.Mesh(geo, mat); m.renderOrder = order; m.receiveShadow = true; g.add(m); return m;
  };
  ribbon(HALF, .12, 24, road, false, 2); if (shoulder) ribbon(HALF + 1.6, .05, 3, shoulder, true, 1);
  return g;
}
