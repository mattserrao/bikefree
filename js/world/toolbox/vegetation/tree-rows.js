// [france, 15 Dec 2026] Planted rows beside a route's road (scene "treeRows": [{ fromM, toM, everyM, lateralM, sides, species,
// scale, gap, rows, rowM, latToM }]): the planes of a Paris boulevard, a northern road's poplars, limes round a square. The trees are the
// pack's own names (suite.trees grows them) and go to the tree engine as one tile per 192 m, the same as the forest's.
// planTreeRows() → { key: [{ x, y, z, sp, v, s, sy, rot }] }.
import { roadFrame } from '../roadside/details.js';
import { randomSequence } from '../core/random.js';

const inside = (pts, x, z) => {
  let c = false;
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) { const [a, b] = pts[i], [d, e] = pts[j]; if (b > z !== e > z && x < (d - a) * (z - b) / (e - b) + a) c = !c; }
  return c;
};

export function planTreeRows(rows, route, index, heightAt, buildings = [], { tileM = 192, clearM = 4.6 } = {}) {
  const tiles = {}, taken = new Set(), end = (route.turnS || route.total) - 1;
  const grid = new Map();
  for (const b of buildings) if (b.pts) for (let i = Math.floor((b.x - b.r) / 60); i <= Math.floor((b.x + b.r) / 60); i++) for (let j = Math.floor((b.z - b.r) / 60); j <= Math.floor((b.z + b.r) / 60); j++) { const k = `${i},${j}`; (grid.get(k) || grid.set(k, []).get(k)).push(b); }
  const built = (x, z) => (grid.get(`${Math.floor(x / 60)},${Math.floor(z / 60)}`) || []).some((b) => inside(b.pts, x, z));
  rows.forEach((w, n) => {
    const R = randomSequence(8100 + n * 17), sp = w.species || ['platane0'], every = w.everyM || 12, sides = w.sides === 'left' ? [-1] : w.sides === 'right' ? [1] : [-1, 1];
    for (let m = w.fromM; m <= Math.min(end, w.toM); m += every) for (const sg of sides) for (let r = 0; r < (w.rows || 1); r++) {
      const a = R(), b = R(), c = R(); if (a < (w.gap || 0)) continue;
      // [colombia 2, 17 Dec] latToM: not a row but a scatter — each tree somewhere between lateralM and latToM, more of them near (Cocora's wax palms over the pastures)
      const off = w.latToM ? (w.latToM - (w.lateralM || 8)) * R() ** 1.5 : 0, along = w.latToM ? (R() - .5) * every : 0;
      const { position: p } = roadFrame(route, index, Math.max(1, Math.min(end, m + along)), sg * ((w.lateralM || 8) + off + r * (w.rowM || 7)));
      if (index.nearest(p.x, p.z, clearM) || built(p.x, p.z)) continue;   // (never in another leg's road, nor in a house)
      const spot = `${Math.round(p.x / 5)},${Math.round(p.z / 5)}`; if (taken.has(spot)) continue; taken.add(spot);   // (an avenue ridden both ways plants its row once)
      const s = (w.scale || 1) * (.88 + b * .24);
      (tiles[`row:${Math.floor(p.x / tileM)},${Math.floor(p.z / tileM)}`] ||= []).push({ x: p.x, y: heightAt(p.x, p.z) - .05, z: p.z, sp: sp[Math.floor(c * sp.length) % sp.length], v: 0, s, sy: s * (.95 + a * .1), rot: c * 6.283 });
    }
  });
  return tiles;
}
