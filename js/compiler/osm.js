// Map data for the route compiler: one OpenStreetMap (Overpass) question for the corridor of a line, and its answer sorted into buildings, areas, lines, points and roads.
// Data © OpenStreetMap contributors, ODbL.
import { simplify, lineIndex, hv, MLAT, mlonAt } from './geo.js';

const list = (line) => line.map((p) => `${p[0].toFixed(5)},${p[1].toFixed(5)}`).join(',');

/** The question: everything the compiler reads within reach of the line. buildingsM, landM: how far out houses and land are fetched. */
export function corridorQuery(line, { buildingsM = 400, landM = 1200, roadsM = 45, peaksM = 9000 } = {}) {
  const L = list(simplify(line, 35)), mid = line[line.length >> 1], la = line.map((p) => p[0]), lo = line.map((p) => p[1]), pad = (landM + 300) / MLAT, padx = (landM + 300) / mlonAt(mid[0]);
  const box = `${(Math.min(...la) - pad).toFixed(4)},${(Math.min(...lo) - padx).toFixed(4)},${(Math.max(...la) + pad).toFixed(4)},${(Math.max(...lo) + padx).toFixed(4)}`;
  return `[out:json][timeout:120][maxsize:400000000];(
way["building"](around:${buildingsM},${L});
way["highway"](around:${roadsM},${L});
way["landuse"](around:${landM},${L});way["natural"](around:${landM},${L});way["leisure"~"^(park|golf_course|pitch|nature_reserve|garden)$"](around:${landM},${L});way["amenity"="parking"](around:${landM},${L});
way["waterway"](around:${landM},${L});way["railway"~"^(rail|light_rail|narrow_gauge|tram)$"](around:300,${L});way["power"~"^(line|minor_line)$"](around:300,${L});way["aerialway"](around:3000,${L});
way["man_made"~"^(dam|embankment|dyke)$"](around:${landM},${L});way["barrier"~"^(hedge|wall)$"](around:120,${L});
node["place"~"^(city|town|village|hamlet|suburb|neighbourhood)$"](around:1500,${L});node["natural"~"^(peak|volcano)$"](around:${peaksM},${L});node["mountain_pass"="yes"](around:300,${L});
node["railway"="level_crossing"](around:30,${L});node["amenity"~"^(fuel|place_of_worship|cafe|restaurant|pub|school)$"](around:300,${L});node["shop"~"^(supermarket|convenience|bakery)$"](around:300,${L});
);out tags geom(${box});
(relation["landuse"](around:${landM},${L});relation["natural"](around:${landM},${L}););out body geom(${box});
is_in(${mid[0].toFixed(5)},${mid[1].toFixed(5)});area._["admin_level"~"^(2|3|4)$"];out tags;`;
}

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

/** Lines that cross the ride: [{ s: metres along, tags }] for waterways, railways and roads met at an angle (bridges, underpasses, level crossings). */
export function crossings(line, lines) {
  const kx = mlonAt(line[0][0]), ky = MLAT, idx = lineIndex(line), out = [];
  for (const l of lines) for (let i = 0; i + 1 < l.pts.length; i++) {
    const a = l.pts[i], b = l.pts[i + 1], n = Math.max(1, Math.ceil(hv(a, b) / 15));
    for (let s = 0; s < n; s++) {
      const la = a[0] + (b[0] - a[0]) * s / n, lo = a[1] + (b[1] - a[1]) * s / n, hit = idx.near(la, lo, 1); if (!hit || hit.d > 9) continue;
      const p = line[Math.max(0, hit.i - 1)], q = line[Math.min(line.length - 1, hit.i + 1)], hx = (q[1] - p[1]) * kx, hy = (q[0] - p[0]) * ky, ux = (b[1] - a[1]) * kx, uy = (b[0] - a[0]) * ky;
      if (Math.abs(hx * ux + hy * uy) / ((Math.hypot(hx, hy) || 1) * (Math.hypot(ux, uy) || 1)) > .8) continue;   // (runs beside us: not a crossing)
      if (!out.some((c) => c.tags === l.tags && Math.abs(c.s - hit.s) < 60)) out.push({ s: hit.s, tags: l.tags });
      break;
    }
  }
  return out.sort((a, b) => a.s - b.s);
}
