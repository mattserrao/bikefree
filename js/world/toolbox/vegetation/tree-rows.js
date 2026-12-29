// [france, 15 Dec 2026] Planted rows beside a route's road (scene "treeRows": [{ fromM, toM, everyM, lateralM, sides, species,
// scale, gap, rows, rowM, latToM }]): the planes of a Paris boulevard, a northern road's poplars, limes round a square. The trees are the
// pack's own names (suite.trees grows them) and go to the tree engine as one tile per 192 m, the same as the forest's.
// planTreeRows() → { key: [{ x, y, z, sp, v, s, sy, rot }] }.
import { roadFrame } from '../roadside/details.js';
import { randomSequence } from '../core/random.js';
import { roadNear } from '../core/geo.js';

const inside = (pts, x, z) => {
  let c = false;
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) { const [a, b] = pts[i], [d, e] = pts[j]; if (b > z !== e > z && x < (d - a) * (z - b) / (e - b) + a) c = !c; }
  return c;
};

// [visual review, 21 Dec 2026] a row with "ring": [[lat, lon], …] is a plot, not a row: trees on a grid of spacingM (jittered) inside the
// mapped lawn, clear of every road and house (owner: "on the real lawns" — the Kōkyo Gaien's black pines). Needs opts.toLocal.
export function planTreeRows(rows, route, index, heightAt, buildings = [], { tileM = 192, clearM = 4.6, toLocal = null, avenue = null } = {}) {
  // in a road, or in the side lanes of an avenue (another leg of the ride: Paris rides the Champs-Élysées up and down)
  const lanes = avenue?.stretches || [], inRoad = (x, z) => { const h = roadNear(index, x, z, Math.max(clearM, lanes.length ? 11 : 0)); if (!h) return false; const m = route.dist[h.i], q = lanes.find((w) => m >= w.fromM && m <= w.toM); return h.d < Math.max(clearM, q ? (h.side > 0 ? q.right : q.left) + .7 : 0); };
  const tiles = {}, taken = new Set(), end = (route.turnS || route.total) - 1;
  const grid = new Map(), cell = (i, j) => (i + 32768) * 65536 + j + 32768;
  for (const b of buildings) if (b.pts) for (let i = Math.floor((b.x - b.r) / 60); i <= Math.floor((b.x + b.r) / 60); i++) for (let j = Math.floor((b.z - b.r) / 60); j <= Math.floor((b.z + b.r) / 60); j++) { const k = cell(i, j); (grid.get(k) || grid.set(k, []).get(k)).push(b); }
  const built = (x, z) => { const L = grid.get(cell(Math.floor(x / 60), Math.floor(z / 60))); if (L) for (const b of L) if ((b.x - x) ** 2 + (b.z - z) ** 2 <= b.r * b.r * 1.02 + 1 && inside(b.pts, x, z)) return true; return false; };
  const open = new Map(), kept = (w, x, z) => { if (!w.clear || !toLocal) return false; if (!open.has(w.clear)) open.set(w.clear, w.clear.map((r) => r.map(([la, lo]) => { const q = toLocal(la, lo); return [q.x, q.z]; }))); return open.get(w.clear).some((r) => inside(r, x, z)); };      // ("clear": [[[lat, lon], …], …]: ground kept free of trees)
  rows.forEach((w, n) => {
    if (w.at) {      // [sleepy hollow, 28 Dec 2026] "at": [[lat, lon, which of the species, scale], …]: every tree by its own place, chosen by the route's own script (still never in a road or a house)
      if (!toLocal) return; const R = randomSequence(8100 + n * 17), sp = w.species || ['platane0'];
      for (const [la, lo, k = 0, s = 1] of w.at) { const { x, z } = toLocal(la, lo), a = R(), b = R(); if (inRoad(x, z) || built(x, z)) continue; (tiles[`row:${Math.floor(x / tileM)},${Math.floor(z / tileM)}`] ||= []).push({ x, y: heightAt(x, z) - .05, z, sp: sp[k % sp.length], v: 0, s, sy: s * (.94 + b * .12), rot: a * 6.283 }); }
      return;
    }
    if (w.ring) {
      if (!toLocal) return; const R = randomSequence(8100 + n * 17), sp = w.species || ['platane0'], pts = w.ring.map(([la, lo]) => { const q = toLocal(la, lo); return [q.x, q.z]; }), S = w.spacingM || 9, edge = w.edgeM ?? 1.5;
      const xs = pts.map((q) => q[0]), zs = pts.map((q) => q[1]), x0 = Math.min(...xs), x1 = Math.max(...xs), z0 = Math.min(...zs), z1 = Math.max(...zs);
      const toEdge = (x, z) => { let d = 1e18; for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) { const [ax, az] = pts[j], [bx, bz] = pts[i], ex = bx - ax, ez = bz - az, l = ex * ex + ez * ez || 1, u = Math.max(0, Math.min(1, ((x - ax) * ex + (z - az) * ez) / l)); const qx = x - ax - ex * u, qz = z - az - ez * u, q = qx * qx + qz * qz; if (q < d) d = q; } return Math.sqrt(d); };
      for (let x = x0 + S / 2; x < x1; x += S) for (let z = z0 + S / 2; z < z1; z += S) {
        const a = R(), b = R(), c = R(), px = x + (a - .5) * S * .7, pz = z + (b - .5) * S * .7; if (c < (w.gap || 0)) continue;
        if (!inside(pts, px, pz) || toEdge(px, pz) < edge || roadNear(index, px, pz, clearM + 1) || built(px, pz) || kept(w, px, pz)) continue;
        const spot = `${Math.round(px / 5)},${Math.round(pz / 5)}`; if (taken.has(spot)) continue; taken.add(spot);
        const s = (w.scale || 1) * (.85 + a * .3);
        (tiles[`row:${Math.floor(px / tileM)},${Math.floor(pz / tileM)}`] ||= []).push({ x: px, y: heightAt(px, pz) - .05, z: pz, sp: sp[Math.floor(c * 7.3 * sp.length) % sp.length], v: 0, s, sy: s * (w.squat ?? 1) * (.95 + b * .1), rot: c * 6.283 });
      }
      return;
    }
    const R = randomSequence(8100 + n * 17), sp = w.species || ['platane0'], every = w.everyM || 12, sides = w.sides === 'left' ? [-1] : w.sides === 'right' ? [1] : [-1, 1];
    for (let m = w.fromM; m <= Math.min(end, w.toM); m += every) for (const sg of sides) for (let r = 0; r < (w.rows || 1); r++) {
      const a = R(), b = R(), c = R(); if (a < (w.gap || 0)) continue;
      // [colombia 2, 17 Dec] latToM: not a row but a scatter — each tree somewhere between lateralM and latToM, more of them near (Cocora's wax palms over the pastures)
      const off = w.latToM ? (w.latToM - (w.lateralM || 8)) * R() ** 1.5 : 0, along = w.latToM ? (R() - .5) * every : 0;
      const { position: p } = roadFrame(route, index, Math.max(1, Math.min(end, m + along)), sg * ((w.lateralM || 8) + off + r * (w.rowM || 7)));
      if (inRoad(p.x, p.z) || built(p.x, p.z) || kept(w, p.x, p.z)) continue;   // (never in another leg's road, nor in a house)
      const spot = `${Math.round(p.x / 5)},${Math.round(p.z / 5)}`; if (taken.has(spot)) continue; taken.add(spot);   // (an avenue ridden both ways plants its row once)
      const s = (w.scale || 1) * (.88 + b * .24);
      (tiles[`row:${Math.floor(p.x / tileM)},${Math.floor(p.z / tileM)}`] ||= []).push({ x: p.x, y: heightAt(p.x, p.z) - .05, z: p.z, sp: sp[Math.floor(c * sp.length) % sp.length], v: 0, s, sy: s * (.95 + a * .1), rot: c * 6.283 });
    }
  });
  return tiles;
}
