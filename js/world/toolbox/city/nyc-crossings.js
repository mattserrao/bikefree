// Where Central Park's paths cross its drives (NYC detail pass, user 5 Dec 2026): the places that get a zebra crossing
// and pedestrian signals (js/world/toolbox/effects/park-road-detail.js). A path's end that comes up to a drive's line
// is a crossing: its place on the drive's centre line, the drive's direction there and its half-width. Pure numbers.
export function findCrossings(edges, wOf, { reach = 2.6, dedupe = 16 } = {}) {
  const drives = edges.filter((e) => e.kind === 'drive' && e.n >= 2);
  const out = [];
  for (const p of edges) {
    if (p.kind !== 'path' && p.kind !== 'bridle') continue;
    for (const i of [0, p.n]) {
      const x = p.x[i], z = p.z[i];
      let best = null;
      for (const e of drives) {
        const half = wOf(e) / 2;
        for (let k = 0; k < e.n; k++) {
          const ax = e.x[k], az = e.z[k], dx = e.x[k + 1] - ax, dz = e.z[k + 1] - az, l2 = dx * dx + dz * dz || 1;
          const t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / l2)), px = ax + dx * t, pz = az + dz * t, d = Math.hypot(x - px, z - pz);
          if (d < half + reach && (!best || d < best.d)) {   // ([nyc-alive] any segment: a path meets the drive at a junction, which is where the graph splits the drive — the old k > 0 && k < n − 1 found none)
          const l = Math.sqrt(l2); best = { d, x: px, z: pz, y: e.ele[k] + (e.ele[k + 1] - e.ele[k]) * t, dx: dx / l, dz: dz / l, half, e, s: (k + t) * 10 }; }
        }
      }
      if (!best || out.some((c) => Math.hypot(c.x - best.x, c.z - best.z) < dedupe)) continue;
      out.push(best);
    }
  }
  return out;
}
