// A benchmark line traced along OpenStreetMap's ways through a few points (as tools/trace_osm.py does, with a mode for cycle paths). Node only.
import { hv } from '../../js/compiler/geo.js';
const ROADS = 'motorway|trunk|primary|secondary|tertiary|unclassified|residential|living_street|road|motorway_link|trunk_link|primary_link|secondary_link|tertiary_link';
const COST = { road: { residential: 1.25, living_street: 1.4, unclassified: 1.1, motorway: 3, motorway_link: 3, trunk: 1.3 },
  any: { residential: 1.2, track: 1.2, service: 2.2, path: 3, cycleway: 1.5, motorway: 4, motorway_link: 4 },
  cycle: { cycleway: .3, path: .8, track: 1.2, residential: 1.6, service: 2.5, footway: 3, primary: 2.5, secondary: 2.2, tertiary: 1.8, trunk: 6, motorway: 20, motorway_link: 20 } };
export async function trace(io, via, mode = 'road') {
  const pad = .025, s = Math.min(...via.map((p) => p[0])) - pad, n = Math.max(...via.map((p) => p[0])) + pad, w = Math.min(...via.map((p) => p[1])) - pad * 1.5, e = Math.max(...via.map((p) => p[1])) + pad * 1.5;
  const q = `[out:json][timeout:150];way["highway"~"^(${ROADS}${mode === 'road' ? '' : '|track|service|path|cycleway' + (mode === 'cycle' ? '|footway' : '')})$"](${s.toFixed(4)},${w.toFixed(4)},${n.toFixed(4)},${e.toFixed(4)});out tags geom;`;
  const G = new Map(), P = new Map(), key = (p) => p.lat.toFixed(7) + ',' + p.lon.toFixed(7), cost = COST[mode];
  for (const x of (await io.overpass(q)).elements) {
    const g = x.geometry || [], c = cost[x.tags.highway] || 1;
    for (let i = 0; i + 1 < g.length; i++) {
      const a = key(g[i]), b = key(g[i + 1]), d = hv([g[i].lat, g[i].lon], [g[i + 1].lat, g[i + 1].lon]) * c;
      P.set(a, [g[i].lat, g[i].lon]); P.set(b, [g[i + 1].lat, g[i + 1].lon]);
      if (!G.has(a)) G.set(a, []); if (!G.has(b)) G.set(b, []); G.get(a).push([b, d]); G.get(b).push([a, d]);
    }
  }
  const nearest = (p) => { let best = null, bd = Infinity; for (const [k, q2] of P) { const d = hv(p, q2); if (d < bd) { bd = d; best = k; } } return best; };
  const out = [];
  for (let v = 0; v + 1 < via.length; v++) {
    const from = nearest(via[v]), to = nearest(via[v + 1]), D = new Map([[from, 0]]), F = new Map(), H = [[0, from]];
    const push = (x) => { H.push(x); let i = H.length - 1; while (i) { const p = (i - 1) >> 1; if (H[p][0] <= H[i][0]) break; [H[p], H[i]] = [H[i], H[p]]; i = p; } };
    const pop = () => { const t = H[0], l = H.pop(); if (H.length) { H[0] = l; let i = 0; for (;;) { let m = i; const a = 2 * i + 1, b = a + 1; if (a < H.length && H[a][0] < H[m][0]) m = a; if (b < H.length && H[b][0] < H[m][0]) m = b; if (m === i) break; [H[m], H[i]] = [H[i], H[m]]; i = m; } } return t; };
    let found = false;
    while (H.length) { const [d, u] = pop(); if (u === to) { found = true; break; } if (d > D.get(u)) continue; for (const [x, c] of G.get(u)) if (d + c < (D.get(x) ?? Infinity)) { D.set(x, d + c); F.set(x, u); push([d + c, x]); } }
    if (!found) throw new Error(`no way between ${via[v]} and ${via[v + 1]}`);
    const leg = [to]; while (leg[leg.length - 1] !== from) leg.push(F.get(leg[leg.length - 1]));
    leg.reverse(); for (const k of leg.slice(out.length ? 1 : 0)) out.push(P.get(k));
  }
  return out;
}
