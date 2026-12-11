// Long Valley — race-day dressing for a ride's roads ([8 Dec, pass 3]: the Tour de Braise and the Tour de la Lande).
// Along the named edges: pennant flags on poles every `every` m, alternating sides, and banner gantries over the road
// at the given distances (plain coloured cloth in the event's stripes, no lettering). Into the landmarks' solid builder.
//
//   dressRoute({ S, H, offWay, V }, edges, { wOf, inDeck, every: 220, gantries: [600, 5200], cols })

import { QC_HOOK } from '../../city/hero-geom.js';

const FLAG_COLS = [['#c8102e', '#ffffff'], ['#1b2a4a', '#f2c12e'], ['#e8752a', '#1d1d1f'], ['#ffffff', '#2a6fb0']];

export function dressRoute({ S, H, offWay, V }, edges, { wOf = () => 7, inDeck = () => false, every = 220, gantries = [], cols = FLAG_COLS } = {}) {
  const at = (e, i) => {
    const m = e.x.length, a = Math.max(0, i - 1), b = Math.min(m - 1, i + 1), dx = e.x[b] - e.x[a], dz = e.z[b] - e.z[a], dl = Math.hypot(dx, dz) || 1;
    return { x: e.x[i], y: e.ele[i], z: e.z[i], dx: dx / dl, dz: dz / dl, nx: -dz / dl, nz: dx / dl };
  };
  let f = 0, acc = 0, next = every * .5, total = 0, gi = 0;
  const G = [...gantries].sort((a, b) => a - b);
  let flags = 0, arches = 0;
  for (const e of edges) {
    const m = e.x.length, hw = wOf(e) / 2;
    for (let i = 1; i < m; i++) {
      const seg = Math.hypot(e.x[i] - e.x[i - 1], e.z[i] - e.z[i - 1]); acc += seg; total += seg;
      if (inDeck(e, i)) continue;
      // a gantry: two posts, a beam, the cloth across the road
      if (gi < G.length && total >= G[gi]) {
        gi++;
        const p = at(e, i), hh = hw + 1.6, yaw = Math.atan2(p.dx, p.dz), [c0, c1] = cols[gi % cols.length];
        S.color('#d9dbdc');
        for (const sd of [-1, 1]) { const x = p.x + p.nx * sd * hh, z = p.z + p.nz * sd * hh, g0 = H(x, z) ?? p.y; S.box(x, Math.min(g0, p.y) - .3, z, .4, p.y + 6.4 - Math.min(g0, p.y) + .3, .4, yaw); }
        S.beam(V(p.x - p.nx * hh, p.y + 6.4, p.z - p.nz * hh), V(p.x + p.nx * hh, p.y + 6.4, p.z + p.nz * hh), .35, .35);
        const w = 2 * (hh - .5);
        // (the cloth hung from the beam — up into it, no gap of sky — marked hung for the map QC's floating check: QC_HOOK.mount)
        S.color(c0); S.box(p.x, p.y + 5.0, p.z, .1, 1.3, w, yaw + Math.PI / 2);
        S.color(c1); S.box(p.x, p.y + 4.75, p.z, .12, .25, w, yaw + Math.PI / 2);
        QC_HOOK.mount?.(2);
        arches++;
      }
      if (acc < next) continue;
      next += every;
      const p = at(e, i), sd = (f % 2) ? 1 : -1;
      for (const k of [-1, 1]) {
        const x = p.x + p.nx * sd * (hw + 2.2) + p.dx * k * 3, z = p.z + p.nz * sd * (hw + 2.2) + p.dz * k * 3;
        if (!offWay(x, z, 1.2)) continue;
        const g = H(x, z) ?? p.y, [c0, c1] = cols[(f + (k > 0 ? 1 : 0)) % cols.length];
        S.color('#d8d8d4'); S.cylinder(x, g - .2, z, .05, 5.4, 6, .04);
        const t = g + 5, a = V(x, t, z), b = V(x + p.dx * 1.3, t, z + p.dz * 1.3), c = V(x + p.dx * 1.3, t - .45, z + p.dz * 1.3), d = V(x, t - .45, z);
        const b2 = V(x + p.dx * 1.3, t - .9, z + p.dz * 1.3), d2 = V(x, t - .9, z);
        S.color(c0); S.triangle(a, b, c); S.triangle(a, c, d); S.triangle(b, a, c); S.triangle(c, a, d);
        S.color(c1); S.triangle(d, c, b2); S.triangle(d, b2, d2); S.triangle(c, d, b2); S.triangle(b2, d, d2);
        flags++;
      }
      f++;
    }
  }
  return { flags, arches, metres: Math.round(total) };
}

