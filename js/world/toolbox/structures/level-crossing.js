// A level crossing: a railway across the ridden road, its rails and sleepers running off on both sides, planks between the rails, a cross on a post at each approach and the raised gates. [gpx upload, 2 Jan 2027]
// For every place where the map has a railway crossing our road on the level.
//
//   scene "levelCrossings": [{ "atM", "angleDeg": how far the line is turned from square across the road (0), "tracks": 1, "reachM": how far the line is drawn each side (70),
//     "gates": true, "ballast": colour, "edgeM": half the road's width (3.4) }]
//   const L = new LevelCrossings(parent, list, { frameAt, heightAt, low })      L.group · L.laid (the ballast: the engine keeps its land under it) · L.dispose()
// Nothing of it stands higher than 3 cm within the road's width. Off unless a scene asks. One draw.
import * as THREE from '../../../../vendor/three.js';
import { meshBits, beside } from '../core/mesh-bits.js';

export class LevelCrossings {
  constructor(parent, list, { frameAt, heightAt, low = false }) {
    const B = meshBits(), G = meshBits();
    for (const q of list) {
      const f = frameAt(q.atM), t = (q.angleDeg || 0) * Math.PI / 180, cs = Math.cos(t), sn = Math.sin(t), ax = -f.fz * cs - f.fx * sn, az = f.fx * cs - f.fz * sn, bx = -az, bz = ax;
      const n = q.tracks || 1, reach = q.reachM ?? 70, edge = q.edgeM ?? 3.4, bal = q.ballast || '#7b756b', half = 1.7 + (n - 1) * 2, step = 5;
      // the line's own height: the road's at the crossing, easing to the ground's by 25 m out
      const yAt = (u) => { const k = Math.min(1, Math.max(0, (Math.abs(u) - edge) / 25)), g = heightAt(f.x + ax * u, f.z + az * u); return f.y * (1 - k) + (g + .25) * k; };
      const P = (u, v, h = 0) => [f.x + ax * u + bx * v, yAt(u) + h, f.z + az * u + bz * v];
      for (let u = -reach; u < reach; u += step) {
        const on = Math.abs(u + step / 2) < edge + 1;      // (on the road: planks flush with it, no ballast shoulder)
        G.quad(P(u, -half, on ? .0 : .08), P(u + step, -half, on ? 0 : .08), P(u + step, half, on ? 0 : .08), P(u, half, on ? 0 : .08), on ? '#4a4038' : bal);
        if (!on) for (const s of [-1, 1]) { const a = P(u, s * half, .08), b = P(u + step, s * half, .08), c = P(u + step, s * (half + .9), 0), d = P(u, s * (half + .9), 0); c[1] = heightAt(c[0], c[2]) - .2; d[1] = heightAt(d[0], d[2]) - .2; G.quad(a, b, c, d, bal); }
        for (let k = 0; k < n; k++) { const v0 = (k - (n - 1) / 2) * 4;
          for (const r of [-.72, .72]) B.quad(P(u, v0 + r - .035, on ? .025 : .24), P(u + step, v0 + r - .035, on ? .025 : .24), P(u + step, v0 + r + .035, on ? .025 : .24), P(u, v0 + r + .035, on ? .025 : .24), '#6a6e72');
          if (!on && !low) for (let w = u + .4; w < u + step; w += 1.3) { const c = P(w, v0, .08); B.box({ x: c[0], y: c[1], z: c[2], ux: bx, uz: bz, w: 2.5, d: .24, h: .1 }, '#5a4a3a'); } }
      }
      // at each approach, on the rider's right and on the far side's right: a post with its cross, and the gate's arm raised
      for (const k of [-1, 1]) {
        const g = frameAt(q.atM - k * (half + 4.5)), c = beside(g, k * (edge + 1.1), 0);
        B.box({ x: c[0], y: c[1] - .3, z: c[2], ux: g.fx, uz: g.fz, w: .1, d: .1, h: 3.1 }, '#d8d8d2');
        for (const a of [-.6, .6]) { const ux = -g.fz * Math.cos(a), uy = Math.sin(a), uz = g.fx * Math.cos(a), o = [c[0] - g.fx * .07 * k, c[1] + 2.45, c[2] - g.fz * .07 * k], e = (s, w) => [o[0] + ux * s, o[1] + uy * s + w, o[2] + uz * s]; B.quad(e(-.65, -.07), e(.65, -.07), e(.65, .07), e(-.65, .07), '#f2f0e8'); B.quad(e(.45, -.07), e(.65, -.07), e(.65, .07), e(.45, .07), '#c8372d'); B.quad(e(-.65, -.07), e(-.45, -.07), e(-.45, .07), e(-.65, .07), '#c8372d'); }
        if (q.gates !== false) { const b = beside(g, k * (edge + .6), 0); B.box({ x: b[0], y: b[1] - .2, z: b[2], ux: g.fx, uz: g.fz, w: .34, d: .34, h: 1.2 }, '#d8d8d2'); for (let i = 0; i < 6; i++) B.box({ x: b[0] - g.fz * k * -.12 * i, y: b[1] + 1.0 + i * .82, z: b[2] + g.fx * k * -.12 * i, ux: g.fx, uz: g.fz, w: .09, d: .09, h: .84 }, i % 2 ? '#f2f0e8' : '#c8372d'); }
      }
    }
    this.group = new THREE.Group(); this.group.name = 'Level crossings'; this.bed = G.mesh('Level crossing ballast'); this.bed.castShadow = false; this.mesh = B.mesh('Level crossing rails and posts', { roughness: .7 });
    this.group.add(this.bed, this.mesh); this.laid = [this.bed]; parent.add(this.group);
  }
  dispose() { for (const m of [this.bed, this.mesh]) { m.geometry.dispose(); m.material.dispose(); } this.group.removeFromParent(); }
}
