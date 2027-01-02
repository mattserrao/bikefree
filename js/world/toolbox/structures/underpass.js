// A road or a railway that passes over the ridden road: a plain deck on two abutments, its parapets, and the embankment that carries it away on both sides. [gpx upload, 2 Jan 2027]
// For every place where the map has another way on a bridge above ours.
//
//   scene "underpasses": [{ "atM", "angleDeg": how far the upper way is turned from square across the road (0), "kind": "road" | "rail", "widthM": the deck's width (11 road, 6 rail),
//     "clearM": headroom above the road (4.9), "openM": the opening's width (the road and a verge: 11), "rampM": how far each embankment runs before it meets the ground (70), "color": concrete, "earth": the banks }]
//   const U = new Underpasses(parent, list, { frameAt, heightAt, low })      U.group · U.dispose()        underpassBox(q) → { openM, clearM } (pure: what the checks read)
// Off unless a scene asks. One draw.
import * as THREE from '../../../../vendor/three.js';
import { meshBits } from '../core/mesh-bits.js';

export const underpassBox = (q) => ({ openM: q.openM ?? 11, clearM: q.clearM ?? 4.9, widthM: q.widthM ?? (q.kind === 'rail' ? 6 : 11) });
export class Underpasses {
  constructor(parent, list, { frameAt, heightAt, low = false }) {
    const B = meshBits();
    for (const q of list) {
      const f = frameAt(q.atM), { openM, clearM, widthM } = underpassBox(q), t = (q.angleDeg || 0) * Math.PI / 180, cs = Math.cos(t), sn = Math.sin(t);
      // a: the way the upper road runs (across ours, turned); b: across the upper road
      const ax = -f.fz * cs - f.fx * sn, az = f.fx * cs - f.fz * sn, bx = -az, bz = ax, con = q.color || '#a9a59b', earth = q.earth || '#6d7a48', top = q.kind === 'rail' ? '#7d766b' : '#55575b', y0 = f.y, deck = y0 + clearM, TH = q.kind === 'rail' ? 1.1 : .9;
      const P = (u, v, y) => [f.x + ax * u + bx * v, y, f.z + az * u + bz * v], half = openM / 2, W = widthM / 2, AB = 1.2;
      // the deck and its parapets
      B.box({ x: f.x, y: deck, z: f.z, ux: ax, uz: az, w: openM + 2 * AB, d: widthM, h: TH }, con, top);
      for (const s of [-1, 1]) { const c = P(0, s * (W - .18), deck + TH); B.box({ x: c[0], y: c[1], z: c[2], ux: ax, uz: az, w: openM + 2 * AB + 8, d: .3, h: q.kind === 'rail' ? .5 : 1.0 }, q.kind === 'rail' ? '#6f7478' : con); }
      // the abutments: a wall either side of the road, with wings
      for (const s of [-1, 1]) { const c = P(s * (half + AB / 2), 0, y0 - 1.2); B.box({ x: c[0], y: c[1], z: c[2], ux: ax, uz: az, w: AB, d: widthM + .6, h: clearM + 1.2 }, con); }
      // the embankments: the upper way's own level easing down to the ground over rampM, with sloping sides
      const ramp = q.rampM ?? 70, N = low ? 4 : 7;
      for (const s of [-1, 1]) for (let i = 0; i < N; i++) {
        const u0 = s * (half + AB + ramp * i / N), u1 = s * (half + AB + ramp * (i + 1) / N), h = (k) => { const e = P(s * (half + AB + ramp * k), 0, 0), g = heightAt(e[0], e[2]); return Math.max(g + .05, deck + TH - (deck + TH - g) * (k * k * (3 - 2 * k))); };
        const ya = h(i / N), yb = h((i + 1) / N), foot = (u, v) => { const e = P(u, v, 0); e[1] = heightAt(e[0], e[2]) - .5; return e; };
        const a = P(u0, -W, ya), b = P(u1, -W, yb), c = P(u1, W, yb), d = P(u0, W, ya);
        if (s > 0) B.quad(a, b, c, d, top); else B.quad(b, a, d, c, top);
        const out0 = W + 1.5 * Math.max(.5, ya - heightAt(a[0], a[2])), out1 = W + 1.5 * Math.max(.5, yb - heightAt(b[0], b[2]));
        B.quad(a, b, foot(u1, -out1), foot(u0, -out0), earth); B.quad(d, c, foot(u1, out1), foot(u0, out0), earth);
        if (i === 0) { B.quad(P(u0, -W, ya), foot(u0, -out0), foot(u0, -W - .2), P(u0, -W, y0 - 1), earth); B.quad(P(u0, W, ya), foot(u0, out0), foot(u0, W + .2), P(u0, W, y0 - 1), earth); }
        if (q.kind === 'rail' && !low) for (const r of [-.72, .72]) { const p0 = P(u0, r, ya + .16), p1 = P(u1, r, yb + .16); B.quad([p0[0] - bx * .04, p0[1], p0[2] - bz * .04], [p1[0] - bx * .04, p1[1], p1[2] - bz * .04], [p1[0] + bx * .04, p1[1], p1[2] + bz * .04], [p0[0] + bx * .04, p0[1], p0[2] + bz * .04], '#4b4f54'); }
      }
      if (q.kind === 'rail' && !low) for (const r of [-.72, .72]) { const c = P(0, r, deck + TH + .08); B.box({ x: c[0], y: c[1], z: c[2], ux: ax, uz: az, w: openM + 2 * AB, d: .08, h: .12 }, '#4b4f54'); }
    }
    this.group = new THREE.Group(); this.group.name = 'Underpasses'; this.mesh = B.mesh('Underpass decks and banks'); this.group.add(this.mesh); parent.add(this.group);
  }
  dispose() { this.mesh.geometry.dispose(); this.mesh.material.dispose(); this.group.removeFromParent(); }
}
