// Side-road mouths: where another road joins the ridden one, its first metres: a strip of its own surface leaving at its true angle, flared where it meets
// our road, a broken give-way line across the mouth, and the strip laid on the land as it runs out. [gpx upload, 2 Jan 2027]
// For every junction the map has on the ridden road, so a road through a village is not one ribbon with no turnings.
//
//   scene "sideRoads": [{ "atM", "side": "left"|"right", "angleDeg": how far it is turned from square to our road (0; + leans forward), "widthM": 5, "reachM": 40,
//     "edgeM": half our road's width (3.4), "surface": "asphalt"|"gravel"|"earth", "line": true (the give-way line) }]
//   const R = new SideRoads(parent, list, { frameAt, heightAt })      R.group · R.laid (the engine keeps its land under the strips) · R.dispose()
// Nothing of it lies within our road's width. Off unless a scene asks. Two draws.
import * as THREE from '../../../../vendor/three.js';
import { meshBits } from '../core/mesh-bits.js';

const TONE = { asphalt: ['#4b4c4e', '#555658'], gravel: ['#9a9286', '#8c8478'], earth: ['#8a735a', '#7d6850'] };
export class SideRoads {
  constructor(parent, list, { frameAt, heightAt }) {
    const G = meshBits(), B = meshBits();
    for (const q of list) {
      const f = frameAt(q.atM), k = q.side === 'left' ? -1 : 1, t = Math.max(-55, Math.min(55, q.angleDeg || 0)) * Math.PI / 180;
      const nx = -f.fz * k, nz = f.fx * k;                                     // square out of our road, on its side
      const ax = nx * Math.cos(t) + f.fx * Math.sin(t), az = nz * Math.cos(t) + f.fz * Math.sin(t), bx = -az, bz = ax;   // along the side road; across it
      const w = (q.widthM ?? 5) / 2, reach = q.reachM ?? 40, edge = q.edgeM ?? 3.4, tone = TONE[q.surface] || TONE.asphalt, step = 4;
      const ox = f.x + nx * edge, oz = f.z + nz * edge;                        // the middle of the mouth, on our road's edge
      // its height: our road's at the mouth, the land's own by 14 m out (a finger above it, so it never fights the grass)
      const yAt = (u, v) => { const x = ox + ax * u + bx * v, z = oz + az * u + bz * v, e = Math.min(1, u / 14); return f.y * (1 - e) + (heightAt(x, z) + .06) * e; };
      const half = (u) => w + Math.max(0, 1 - u / 7) * 2.2;                     // flared for the first 7 m
      const P = (u, v, h = 0) => [ox + ax * u + bx * v, yAt(u, v) + h, oz + az * u + bz * v];
      for (let u = 0, i = 0; u < reach; u += step, i++) {
        const u1 = Math.min(reach, u + step), h0 = half(u), h1 = half(u1);
        G.quad(P(u, -h0, .02), P(u1, -h1, .02), P(u1, h1, .02), P(u, h0, .02), tone[i % 2]);
        for (const s of [-1, 1]) { const a = P(u, s * h0, .02), b = P(u1, s * h1, .02), c = P(u1, s * (h1 + .7)), d = P(u, s * (h0 + .7)); c[1] = heightAt(c[0], c[2]) - .12; d[1] = heightAt(d[0], d[2]) - .12; s > 0 ? G.quad(a, b, c, d, '#7f7a6c') : G.quad(d, c, b, a, '#7f7a6c'); }
      }
      // the give-way line: short white bars across the mouth, half a metre back from our edge
      if (q.line !== false && q.surface !== 'earth' && q.surface !== 'gravel') for (let v = -half(.6) + .3; v < half(.6) - .5; v += .95) B.quad(P(.45, v, .035), P(.85, v, .035), P(.85, v + .5, .035), P(.45, v + .5, .035), '#ecebe4');
    }
    this.group = new THREE.Group(); this.group.name = 'Side roads'; this.bed = G.mesh('Side road strips', { roughness: .95 }); this.bed.castShadow = false; this.marks = B.mesh('Side road lines', { roughness: .8 }); this.marks.castShadow = false;
    this.group.add(this.bed, this.marks); this.laid = [this.bed]; parent.add(this.group);
  }
  dispose() { for (const m of [this.bed, this.marks]) { m.geometry.dispose(); m.material.dispose(); } this.group.removeFromParent(); }
}
