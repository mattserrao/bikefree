// Wetland beside the road: still dark pools among beds of reeds, for marsh and fen the map names ("natural": "wetland"). [gpx upload, 2 Jan 2027]
//
//   scene "wetland": { "spans": [{ "fromM", "toM", "side": "left" | "right" | "both", "offM": [from, to] metres from the road (9, 90) }], "pools": share of the ground under water (.3),
//     "reeds": clumps to 100 m² (3), "seed": 1, "water": "#2f3b34", "reed": "#7d8a45", "straw": "#b9a56a" }
//   const W = new Wetland(parent, cfg, { frameAt, heightAt, low })      W.group · W.laid (the pools: the engine keeps its land under them) · W.dispose()        wetlandPlan(cfg) → { pools, clumps } (pure)
// Off unless a scene asks. Two draws (water, reeds). The ground's own class should be meadow there, so no wood is planted in it.
import * as THREE from '../../../../vendor/three.js';
import { meshBits, beside } from '../core/mesh-bits.js';

const rnd = (seed) => { let a = seed >>> 0; return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };
/** Where pools and reed clumps lie: { pools: [{ s, lat, r }], clumps: [{ s, lat, h }] } (s along the road, lat metres to its right) */
export function wetlandPlan(cfg) {
  const R = rnd((cfg.seed || 1) * 7919), pools = [], clumps = [], dens = cfg.reeds ?? 3, share = cfg.pools ?? .3;
  for (const sp of cfg.spans || []) for (const sd of sp.side === 'both' || !sp.side ? [-1, 1] : [sp.side === 'left' ? -1 : 1]) {
    const [o0, o1] = sp.offM || [9, 90], len = sp.toM - sp.fromM, area = len * (o1 - o0);
    for (let i = 0, n = Math.round(area * share / 260); i < n; i++) { const r = 5 + R() * 11; pools.push({ s: sp.fromM + R() * len, lat: sd * (o0 + r + R() * Math.max(1, o1 - o0 - 2 * r)), r }); }
    for (let i = 0, n = Math.round(area / 100 * dens); i < n; i++) { const c = { s: sp.fromM + R() * len, lat: sd * (o0 + R() * (o1 - o0)), h: 1.3 + R() * 1.1, t: R() * 6.28 }; if (!pools.some((p) => Math.abs(p.s - c.s) < p.r * .8 && Math.abs(p.lat - c.lat) < p.r * .8)) clumps.push(c); }
  }
  return { pools, clumps };
}
export class Wetland {
  constructor(parent, cfg, { frameAt, heightAt, low = false }) {
    const Wt = meshBits(), Rd = meshBits(), plan = wetlandPlan(cfg), water = cfg.water || '#2f3b34', reed = cfg.reed || '#7d8a45', straw = cfg.straw || '#b9a56a';
    for (const p of plan.pools) {
      const c = beside(frameAt(p.s), p.lat), y = heightAt(c[0], c[2]) + .07, N = low ? 7 : 11, ring = Array.from({ length: N }, (_, i) => { const t = i / N * 6.283, r = p.r * (.72 + .28 * Math.sin(t * 3 + p.s) * Math.cos(t * 2 + p.lat)); return [c[0] + Math.cos(t) * r, y, c[2] + Math.sin(t) * r * .8]; });
      ring.forEach((q, i) => Wt.tri([c[0], y, c[2]], ring[(i + 1) % N], q, water));
    }
    plan.clumps.forEach((k, j) => {
      if (low && j % 2) return;
      const c = beside(frameAt(k.s), k.lat), y = heightAt(c[0], c[2]) - .05;
      for (let b = 0; b < (low ? 3 : 5); b++) { const t = k.t + b * 1.26, dx = Math.cos(t), dz = Math.sin(t), lean = .18 + .1 * b, w = .07, h = k.h * (.8 + .08 * b), x = c[0] + dx * .18, z = c[2] + dz * .18;
        Rd.quad([x - dz * w, y, z + dx * w], [x + dz * w, y, z - dx * w], [x + dz * w * .5 + dx * lean * .5, y + h * .55, z - dx * w * .5 + dz * lean * .5], [x - dz * w * .5 + dx * lean * .5, y + h * .55, z + dx * w * .5 + dz * lean * .5], reed);
        Rd.tri([x - dz * w * .5 + dx * lean * .5, y + h * .55, z + dx * w * .5 + dz * lean * .5], [x + dz * w * .5 + dx * lean * .5, y + h * .55, z - dx * w * .5 + dz * lean * .5], [x + dx * lean, y + h, z + dz * lean], b % 2 ? straw : reed); }
    });
    this.group = new THREE.Group(); this.group.name = 'Wetland'; this.water = Wt.mesh('Wetland pools', { roughness: .18, metalness: .1 }); this.water.castShadow = false; this.reeds = Rd.mesh('Wetland reeds'); this.reeds.castShadow = false;
    this.group.add(this.water, this.reeds); this.laid = [this.water]; parent.add(this.group);
  }
  dispose() { for (const m of [this.water, this.reeds]) { m.geometry.dispose(); m.material.dispose(); } this.group.removeFromParent(); }
}
