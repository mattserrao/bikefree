// Map data for the route compiler: one OpenStreetMap (Overpass) question for the corridor of a line, and its answer sorted into buildings, areas, lines, points and roads.
// Data © OpenStreetMap contributors, ODbL.
import { lineIndex, hv, hash, MLAT, mlonAt } from './geo.js';

/**
 * The question: everything the compiler reads near the line, asked box by box along it (2.5 km of road a box: a server answers boxes several times faster than
 * "within so many metres of this line"; measured once on Ventoux, 14 s against 42 s). What lies in a box but far from the road is dropped when it is read.
 * buildingsM, landM: how far out houses and land are fetched.
 */
export function corridorQuery(line, { buildingsM = 270, landM = 1200, roadsM = 60, peaksM = 9000, chunk = 250 } = {}) {
  const mid = line[line.length >> 1], boxes = (padM) => { const out = []; for (let i = 0; i < line.length - 1; i += chunk) { let s = 90, n = -90, w = 180, e = -180; for (let k = i; k <= Math.min(line.length - 1, i + chunk); k++) { const p = line[k]; if (p[0] < s) s = p[0]; if (p[0] > n) n = p[0]; if (p[1] < w) w = p[1]; if (p[1] > e) e = p[1]; } const py = padM / MLAT, px = padM / mlonAt(mid[0]); out.push(`(${(s - py).toFixed(4)},${(w - px).toFixed(4)},${(n + py).toFixed(4)},${(e + px).toFixed(4)})`); } return out; };
  const each = (what, padM) => boxes(padM).map((b) => what + b + ';').join('');
  return `[out:json][timeout:120][maxsize:400000000];(
${each('way["building"]', buildingsM)}
${each('way["highway"]', roadsM)}
${each('way["landuse"]', landM)}${each('way["natural"]', landM)}${each('way["leisure"~"^(park|golf_course|pitch|nature_reserve|garden)$"]', landM)}${each('way["amenity"="parking"]', 300)}
${each('way["waterway"]', landM)}${each('way["railway"~"^(rail|light_rail|narrow_gauge|tram)$"]', 300)}${each('way["power"~"^(line|minor_line)$"]', 300)}${each('way["aerialway"]', 3000)}${each('way["man_made"~"^(dam|embankment|dyke)$"]', landM)}
${each('node["place"~"^(city|town|village|hamlet|suburb|neighbourhood)$"]', 1500)}${each('node["natural"~"^(peak|volcano)$"]', peaksM)}${each('node["mountain_pass"="yes"]', 300)}${each('node["railway"="level_crossing"]', 40)}
);out tags geom;
(${each('relation["landuse"]', landM)}${each('relation["natural"]', landM)});out body geom;
is_in(${mid[0].toFixed(5)},${mid[1].toFixed(5)});area._["admin_level"~"^(2|3|4)$"];out tags;`;
}
/** One name for a line's map answer, whatever words asked for it (the cache's key). */
export const corridorKey = (line) => `corridor:${line.length}:${hash(line.filter((_, i) => i % 10 === 0).map((p) => p[0].toFixed(5) + ',' + p[1].toFixed(5)).join(';'))}`;

/** The closed rings that ways joined end to end make (a multipolygon's outer or inner members). */
function rings(parts) {
  const left = parts.map((g) => (g || []).filter(Boolean)).filter((g) => g.length > 1).map((g) => g.map((p) => [p.lat, p.lon])), out = [], same = (a, b) => a[0] === b[0] && a[1] === b[1];
  while (left.length) {
    let r = left.pop();
    for (let guard = 0; !same(r[0], r[r.length - 1]) && guard < 5000; guard++) {
      const k = left.findIndex((p) => same(p[0], r[r.length - 1]) || same(p[p.length - 1], r[r.length - 1]));
      if (k < 0) break;
      const p = left.splice(k, 1)[0]; r = r.concat((same(p[0], r[r.length - 1]) ? p : p.slice().reverse()).slice(1));
    }
    if (r.length > 3) { if (!same(r[0], r[r.length - 1])) r.push(r[0]); out.push(r); }   // (a ring cut off by the box is closed across the cut)
  }
  return out;
}

const LINEAR = /^(coastline|cliff|tree_row|ridge|arete|valley|strait|gorge|earth_bank)$/;
/** The answer sorted: { buildings, areas, lines, roads, points, admin: { country: 'FR', state: 'FR-PAC', names } } */
export function parseOsm(answer) {
  const F = { buildings: [], areas: [], lines: [], roads: [], points: [], admin: { country: null, state: null, names: [] } };
  for (const e of answer.elements || []) {
    const t = e.tags || {};
    if (e.type === 'area') { const lv = t.admin_level; if (lv === '2' && t['ISO3166-1']) F.admin.country = t['ISO3166-1']; if (t['ISO3166-2'] && (lv === '4' || (lv === '3' && !F.admin.state))) F.admin.state = t['ISO3166-2']; if (t.name) F.admin.names.push([+lv, t['name:en'] || t.name]); continue; }
    if (e.type === 'node') { F.points.push({ lat: e.lat, lon: e.lon, tags: t }); continue; }
    if (e.type === 'relation') {
      if (t.type && t.type !== 'multipolygon') continue;
      const inner = rings((e.members || []).filter((m) => m.role === 'inner').map((m) => m.geometry));
      for (const ring of rings((e.members || []).filter((m) => m.role !== 'inner').map((m) => m.geometry))) F.areas.push({ ring, tags: t, ...(inner.length ? { inner } : {}) });
      continue;
    }
    const g = (e.geometry || []).filter(Boolean); if (g.length < 2) continue;
    const pts = g.map((p) => [p.lat, p.lon]), closed = pts.length > 3 && pts[0][0] === pts[pts.length - 1][0] && pts[0][1] === pts[pts.length - 1][1];
    if (t.building && closed) F.buildings.push({ ring: pts, tags: t });
    else if (t.highway) F.roads.push({ pts, tags: t });
    else if ((t.landuse || t.leisure || t.amenity === 'parking' || (t.natural && !LINEAR.test(t.natural))) && !t.barrier && pts.length > 2) F.areas.push({ ring: closed ? pts : [...pts, pts[0]], tags: t });   // (a shape cut off by the box is closed across the cut)
    else F.lines.push({ pts, tags: t });
  }
  F.admin.names.sort((a, b) => a[0] - b[0]);
  return F;
}

/**
 * What the map says about the road under each 10 m sample of the line: the nearest mapped way that runs the same way.
 * → per sample { highway, surface, bridge, tunnel, name, lanes, width, maxspeed, oneway, lit } or null where no way lies within reachM.
 */
export function matchRoad(line, roads, reachM = 28) {
  const kx = mlonAt(line[0][0]), ky = MLAT, cell = 60, grid = new Map(), key = (x, y) => x * 73856093 ^ y * 19349663;
  const segs = [];
  for (const r of roads) for (let i = 0; i + 1 < r.pts.length; i++) {
    const ax = r.pts[i][1] * kx, ay = r.pts[i][0] * ky, bx = r.pts[i + 1][1] * kx, by = r.pts[i + 1][0] * ky, k = segs.length; segs.push([ax, ay, bx, by, r.tags]);
    const n = Math.max(1, Math.ceil(Math.hypot(bx - ax, by - ay) / cell));
    for (let s = 0; s <= n; s++) { const q = key(Math.floor((ax + (bx - ax) * s / n) / cell), Math.floor((ay + (by - ay) * s / n) / cell)); let g = grid.get(q); if (!g) grid.set(q, g = []); if (g[g.length - 1] !== k) g.push(k); }
  }
  return line.map((p, i) => {
    const x = p[1] * kx, y = p[0] * ky, a = line[Math.max(0, i - 1)], b = line[Math.min(line.length - 1, i + 1)], hx = (b[1] - a[1]) * kx, hy = (b[0] - a[0]) * ky, hl = Math.hypot(hx, hy) || 1;
    let best = null, score = Infinity;
    for (let dx = -1; dx <= 1; dx++) for (let dy = -1; dy <= 1; dy++) for (const k of grid.get(key(Math.floor(x / cell) + dx, Math.floor(y / cell) + dy)) || []) {
      const [ax, ay, bx, by, t] = segs[k], ux = bx - ax, uy = by - ay, l2 = ux * ux + uy * uy || 1, f = Math.max(0, Math.min(1, ((x - ax) * ux + (y - ay) * uy) / l2)), d = Math.hypot(x - ax - ux * f, y - ay - uy * f);
      if (d > reachM) continue;
      const along = Math.abs(ux * hx + uy * hy) / (Math.sqrt(l2) * hl), s = d + (1 - along) * 40 + (/^(footway|path|steps|service|track)$/.test(t.highway) ? 6 : 0);   // (a way that crosses ours is not ours)
      if (s < score) { score = s; best = t; }
    }
    return best;
  });
}

/** Lines that cross the ride: [{ s: metres along, tags, deg }] for waterways, railways and roads met at an angle (bridges, underpasses, level crossings). */
export function crossings(line, lines) {
  const kx = mlonAt(line[0][0]), ky = MLAT, idx = lineIndex(line), out = [];
  for (const l of lines) for (let i = 0; i + 1 < l.pts.length; i++) {
    const a = l.pts[i], b = l.pts[i + 1], n = Math.max(1, Math.ceil(hv(a, b) / 15));
    for (let s = 0; s < n; s++) {
      const la = a[0] + (b[0] - a[0]) * s / n, lo = a[1] + (b[1] - a[1]) * s / n, hit = idx.near(la, lo, 1); if (!hit || hit.d > 9) continue;
      const p = line[Math.max(0, hit.i - 1)], q = line[Math.min(line.length - 1, hit.i + 1)], hx = (q[1] - p[1]) * kx, hy = (q[0] - p[0]) * ky, ux = (b[1] - a[1]) * kx, uy = (b[0] - a[0]) * ky;
      if (Math.abs(hx * ux + hy * uy) / ((Math.hypot(hx, hy) || 1) * (Math.hypot(ux, uy) || 1)) > .8) continue;   // (runs beside us: not a crossing)
      const hl = Math.hypot(hx, hy) || 1, ul = Math.hypot(ux, uy) || 1, fwd = (ux * hx + uy * hy) / (ul * hl), right = (ux * hy - uy * hx) / (ul * hl), k = right < 0 ? -1 : 1;   // deg: how far the crossing way is turned from square across ours (toolbox parts' angleDeg)
      if (!out.some((c) => c.tags === l.tags && Math.abs(c.s - hit.s) < 60)) out.push({ s: hit.s, tags: l.tags, deg: Math.round(Math.atan2(-fwd * k, right * k) * 180 / Math.PI) });
      break;
    }
  }
  return out.sort((a, b) => a.s - b.s);
}

/**
 * Side-road mouths: where another mapped road leaves the ridden line. → [{ s, side: 'left'|'right', deg (from square to our road; + leans the way we ride), tags }]
 * A way that runs along ours (the road itself, its other carriageway) is not one; two mouths on one side are at least 30 m apart.
 */
export function mouths(line, roads, { nearM = 7, awayM = 18 } = {}) {
  const kx = mlonAt(line[0][0]), ky = MLAT, idx = lineIndex(line), out = [];
  for (const r of roads) {
    const hw = r.tags.highway || ''; if (!/^(primary|secondary|tertiary|unclassified|residential|living_street|service|track|road)(_link)?$/.test(hw) || /driveway|parking_aisle|alley/.test(r.tags.service || '') || (r.tags.tunnel && r.tags.tunnel !== 'no') || (r.tags.bridge && r.tags.bridge !== 'no')) continue;
    const P = r.pts, hits = P.map((p) => idx.near(p[0], p[1], 1));
    for (let i = 0; i < P.length; i++) {
      const h = hits[i]; if (!h || h.d > nearM) continue;
      for (const dir of [-1, 1]) {                       // walk away along the way until awayM from our line; if it gets there, it is a side road on that side
        let j = i + dir, far = null; while (j >= 0 && j < P.length) { const g = hits[j]; if (!g || g.d >= awayM) { far = P[j]; break; } if (hv(P[i], P[j]) > 120) break; j += dir; }
        if (!far) continue;
        const a = line[Math.max(0, h.i - 1)], b = line[Math.min(line.length - 1, h.i + 1)], hx = (b[1] - a[1]) * kx, hy = (b[0] - a[0]) * ky, hl = Math.hypot(hx, hy) || 1;
        const ux = (far[1] - P[i][1]) * kx, uy = (far[0] - P[i][0]) * ky, ul = Math.hypot(ux, uy) || 1, fwd = (ux * hx + uy * hy) / (ul * hl), right = (ux * hy - uy * hx) / (ul * hl);
        if (Math.abs(fwd) > .82) continue;               // (leaves at under 35 degrees: it runs beside us)
        const side = right > 0 ? 'right' : 'left', s = h.s ?? h.i * 10;
        if (!out.some((m) => m.side === side && Math.abs(m.s - s) < 30)) out.push({ s, side, deg: Math.round(Math.atan2(fwd, Math.abs(right)) * 180 / Math.PI), tags: r.tags });
      }
    }
  }
  return out.sort((a, b) => a.s - b.s);
}
