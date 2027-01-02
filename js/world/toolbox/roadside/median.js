// A road with a median: the strip between two carriageways (kerbed grass, paving or a steel barrier) and the other carriageway beyond it, beside the ridden road. [gpx upload, 2 Jan 2027]
// For any main road the map holds as two one-way carriageways: the rider keeps to his own, the traffic's other half lies across the strip.
//
//   scene "median": [{ "fromM", "toM", "side": "left" | "right" (where the other carriageway lies: left where one drives on the right), "edgeM": half the ridden road's width (3.6),
//     "widthM": the strip's width (2.6), "farM": the other carriageway's width (7), "kind": "grass" | "paved" | "barrier", "taperM": how far each end narrows to nothing (24),
//     "road": asphalt, "line": paint, "kerb", "grass" (colours) }]
//   const M = new Median(parent, list, { frameAt, heightAt, low })      M.group · M.laid (what the engine keeps its land under) · M.dispose()        medianPlan(q, frameAt) → its cross-sections (pure)
// Off unless a scene asks. One draw.
import * as THREE from '../../../../vendor/three.js';
import { meshBits, beside } from '../core/mesh-bits.js';

/** The strip's cross-sections every stepM: [{ s, f (the road's frame), k: 0…1 how wide it has grown, a0, a1, a2: metres from the road's middle to the strip's near edge, its far edge, the far carriageway's edge (signed: + right) }] */
export function medianPlan(q, frameAt, stepM = 5) {
  const sd = q.side === 'right' ? 1 : -1, e = q.edgeM ?? 3.6, w = q.widthM ?? 2.6, far = q.farM ?? 7, taper = Math.min(q.taperM ?? 24, (q.toM - q.fromM) / 2), out = [];
  for (let s = q.fromM; s <= q.toM + 1e-6; s += stepM) { const k = Math.min(1, (s - q.fromM) / (taper || 1), (q.toM - s) / (taper || 1)), kk = Math.max(0, k) ** .7; out.push({ s, f: frameAt(s), k: kk, a0: sd * e, a1: sd * (e + w * kk), a2: sd * (e + w * kk + far * Math.min(1, kk * 1.5)) }); }
  return out;
}
export class Median {
  constructor(parent, list, { frameAt, heightAt, low = false }) {
    const B = meshBits(), S = meshBits();
    for (const q of list) {
      const rows = medianPlan(q, frameAt, low ? 8 : 5), sd = q.side === 'right' ? 1 : -1, road = q.road || '#55575b', line = q.line || '#dedbd0', kerb = q.kerb || '#b3b0a8', top = q.kind === 'paved' ? '#9b988f' : q.grass || '#6c8744', KH = .14;
      const order = (a, b, c, d, col, on = S) => (sd > 0 ? on.quad(a, b, c, d, col) : on.quad(b, a, d, c, col));
      for (let i = 0; i + 1 < rows.length; i++) {
        const A = rows[i], Z = rows[i + 1], p = (r, l, h) => beside(r.f, l, h);
        if (A.k + Z.k <= 0) continue;
        // the strip: a kerb up, its top, a kerb down
        order(p(A, A.a0, -.02), p(Z, Z.a0, -.02), p(Z, Z.a0, KH), p(A, A.a0, KH), kerb, B);
        order(p(A, A.a0, KH), p(Z, Z.a0, KH), p(Z, Z.a0 + sd * .16, KH), p(A, A.a0 + sd * .16, KH), kerb, B);
        order(p(A, A.a0 + sd * .16, KH), p(Z, Z.a0 + sd * .16, KH), p(Z, Z.a1 - sd * .16 * Z.k, KH + .04), p(A, A.a1 - sd * .16 * A.k, KH + .04), top);
        order(p(A, A.a1 - sd * .16 * A.k, KH), p(Z, Z.a1 - sd * .16 * Z.k, KH), p(Z, Z.a1, KH), p(A, A.a1, KH), kerb, B);
        order(p(A, A.a1, KH), p(Z, Z.a1, KH), p(Z, Z.a1, -.02), p(A, A.a1, -.02), kerb, B);
        // the other carriageway, level with the ridden one, and its outer edge down to the ground
        order(p(A, A.a1, -.02), p(Z, Z.a1, -.02), p(Z, Z.a2, -.04), p(A, A.a2, -.04), road);
        const ga = p(A, A.a2 + sd * 1.6, 0), gz = p(Z, Z.a2 + sd * 1.6, 0); ga[1] = Math.min(ga[1] - .3, heightAt(ga[0], ga[2]) - .4); gz[1] = Math.min(gz[1] - .3, heightAt(gz[0], gz[2]) - .4);
        order(p(A, A.a2, -.04), p(Z, Z.a2, -.04), gz, ga, '#6f6a5a');
        if (A.k >= 1 && Z.k >= 1) {
          const mid = (r) => (r.a1 + r.a2) / 2;
          if ((i % 4) < 2 && !low) order(p(A, mid(A) - .07, 0), p(Z, mid(Z) - .07, 0), p(Z, mid(Z) + .07, 0), p(A, mid(A) + .07, 0), line, B);      // a broken middle line
          order(p(A, A.a2 - sd * .42, 0), p(Z, Z.a2 - sd * .42, 0), p(Z, Z.a2 - sd * .3, 0), p(A, A.a2 - sd * .3, 0), line, B);                       // its outer edge line
          if (q.kind === 'barrier' && i % 2 === 0) { const m = (A.a0 + A.a1) / 2, c = p(A, m, KH); B.box({ x: c[0], y: c[1], z: c[2], ux: A.f.fx, uz: A.f.fz, w: .12, d: .12, h: .72 }, '#8d9296'); const c2 = p(Z, (Z.a0 + Z.a1) / 2, KH + .5); B.quad(c.map((v, j) => v + (j === 1 ? .5 : 0)), c2, [c2[0], c2[1] + .3, c2[2]], [c[0], c[1] + .8, c[2]], '#9aa0a4'); }
        }
      }
    }
    this.group = new THREE.Group(); this.group.name = 'Median';
    this.ground = S.mesh('Median lanes and strip'); this.ground.castShadow = false; this.kerbs = B.mesh('Median kerbs and lines'); this.kerbs.castShadow = false;
    this.group.add(this.ground, this.kerbs); this.laid = [this.ground]; parent.add(this.group);
  }
  dispose() { for (const m of [this.ground, this.kerbs]) { m.geometry.dispose(); m.material.dispose(); } this.group.removeFromParent(); }
}
