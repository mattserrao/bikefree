// A bike path or rail trail as a road type: what stands on it where it meets a road (two bollards and the path's own sign), kilometre stones, and a bench now and then. [gpx upload, 2 Jan 2027]
// The path's own surface is the ridden road's (scene road.zones: no lines, no edge lines; road.narrow for its width); this part adds what tells a rider he is on a path and not on a road.
//
//   scene "bikePath": { "spans": [{ "fromM", "toM", "widthM": 3 }], "gatesAt": [metres where a road crosses it], "everyM": a stone this often (1000), "benchM": a bench this often (0: none),
//     "post": colour of the bollards ("#c8372d"), "band": their band ("#f2efe6"), "sign": "#2a5fa8" }
//   const P = new BikePath(parent, cfg, { frameAt, heightAt, low })      P.group · P.dispose()        bikePathPlan(cfg) → [{ kind: 'bollard' | 'sign' | 'stone' | 'bench', s, lat }] (pure)
// Off unless a scene asks. One draw.
import * as THREE from '../../../../vendor/three.js';
import { meshBits, beside } from '../core/mesh-bits.js';

/** What stands where: bollards either side of the path's middle 6 m before and after each crossing, a sign at each span's ends, stones and benches between. */
export function bikePathPlan(cfg) {
  const out = [], spans = cfg.spans || [], inSpan = (s) => spans.find((p) => s >= p.fromM && s <= p.toM);
  for (const g of cfg.gatesAt || []) { const p = inSpan(g); if (!p) continue; const w = p.widthM ?? 3; for (const ds of [-7, 7]) { const s = g + ds; if (s <= p.fromM + 2 || s >= p.toM - 2) continue; out.push({ kind: 'bollard', s, lat: 0, gap: w }); } }
  for (const p of spans) {
    const w = p.widthM ?? 3; out.push({ kind: 'sign', s: p.fromM + 8, lat: w / 2 + 1.5 }, { kind: 'sign', s: p.toM - 8, lat: -(w / 2 + 1.5), back: true });
    for (let s = Math.ceil((p.fromM + 200) / (cfg.everyM || 1000)) * (cfg.everyM || 1000); s < p.toM - 100; s += cfg.everyM || 1000) out.push({ kind: 'stone', s, lat: w / 2 + 1.3 });
    if (cfg.benchM) for (let s = p.fromM + cfg.benchM * .6; s < p.toM - 60; s += cfg.benchM) out.push({ kind: 'bench', s, lat: -(w / 2 + 2.3) });
  }
  return out;
}
export class BikePath {
  constructor(parent, cfg, { frameAt, low = false }) {
    const B = meshBits(), post = cfg.post || '#c8372d', band = cfg.band || '#f2efe6', blue = cfg.sign || '#2a5fa8';
    for (const q of bikePathPlan(cfg)) {
      const f = frameAt(q.s), at = (l, h = 0) => beside(f, l, h), box = (l, h0, w, d, h, col, top) => { const c = at(l, h0); B.box({ x: c[0], y: c[1], z: c[2], ux: f.fx, uz: f.fz, w, d, h }, col, top); };
      if (q.kind === 'bollard') for (const l of [-q.gap / 2 - .1, q.gap / 2 + .1]) { box(l, 0, .16, .16, .62, post); box(l, .62, .17, .17, .14, band); box(l, .76, .16, .16, .2, post, '#8a2620'); }   // (at the path's edges: the middle stays free)
      else if (q.kind === 'sign') { box(q.lat, 0, .07, .07, 2.3, '#8d9296'); const c = at(q.lat, 1.75), r = .3, k = q.back ? -1 : 1, N = low ? 8 : 12, ring = Array.from({ length: N }, (_, i) => { const t = i / N * 2 * Math.PI; return [c[0] - f.fz * Math.cos(t) * r - f.fx * .05 * k, c[1] + Math.sin(t) * r + .3, c[2] + f.fx * Math.cos(t) * r - f.fz * .05 * k]; }); const m = [c[0] - f.fx * .05 * k, c[1] + .3, c[2] - f.fz * .05 * k]; ring.forEach((p, i) => B.tri(m, p, ring[(i + 1) % ring.length], blue)); }
      else if (q.kind === 'stone') { box(q.lat, 0, .22, .3, .55, '#d9d5c8', '#c8372d'); }
      else if (q.kind === 'bench' && !low) { for (const a of [-.7, .7]) { const c = at(q.lat, 0); B.box({ x: c[0] + f.fx * a, y: c[1], z: c[2] + f.fz * a, ux: f.fx, uz: f.fz, w: .08, d: .42, h: .44 }, '#4a4d50'); } box(q.lat, .44, 1.7, .44, .05, '#8a6a44'); box(q.lat - Math.sign(q.lat) * .2, .5, 1.7, .05, .42, '#8a6a44'); }
    }
    this.group = new THREE.Group(); this.group.name = 'Bike path'; this.mesh = B.mesh('Bike path bollards and signs'); this.group.add(this.mesh); parent.add(this.group);
  }
  dispose() { this.mesh.geometry.dispose(); this.mesh.material.dispose(); this.group.removeFromParent(); }
}
