// Cover and places for the route compiler: the map's land cover as a 20 m grid, building footprints near the road, power lines and dams: what tools/build_places.py bakes ("bikefree-places-1"), made in memory.
import { lineIndex, MLAT, mlonAt } from './geo.js';
import { fillPolygon, distanceTo, cellNoise } from './raster.js';

export const KINDS = ['house', 'farm', 'barn', 'shed', 'church', 'chapel', 'apartments', 'hotel', 'commercial', 'public', 'garage', 'industrial', 'chalet', 'ruin'];
export const ROOFS = ['gabled', 'hipped', 'flat', 'pyramidal', 'skillion'];
export const LC_NAMES = ['unknown', 'broadleaf', 'conifer', 'mixed', 'meadow', 'farmland', 'scrub', 'rock', 'scree', 'glacier', 'built', 'water', 'orchard', 'pasture'];
const LEAF = { broadleaved: 1, needleleaved: 2, mixed: 3 }, ORDER = [3, 1, 2, 13, 5, 4, 12, 6, 8, 7, 9, 10, 11];
const has = (v, ...of) => of.includes(v);

export function kindOf(t) {
  const b = t.building || 'yes';
  if (has(b, 'church', 'cathedral', 'mosque', 'temple') || (t.amenity === 'place_of_worship' && b !== 'chapel')) return 'church';
  if (b === 'chapel') return 'chapel';
  if (has(b, 'apartments', 'residential', 'dormitory')) return 'apartments';
  if (b === 'hotel' || has(t.tourism, 'hotel', 'chalet', 'apartment', 'hostel')) return 'hotel';
  if (has(b, 'farm', 'farm_auxiliary')) return 'farm';
  if (has(b, 'barn', 'stable', 'cowshed', 'sty')) return 'barn';
  if (has(b, 'shed', 'hut', 'cabin', 'roof', 'carport', 'kiosk', 'service', 'transformer_tower')) return 'shed';
  if (has(b, 'garage', 'garages')) return 'garage';
  if (has(b, 'commercial', 'retail', 'supermarket', 'office')) return 'commercial';
  if (has(b, 'public', 'school', 'civic', 'government', 'townhall', 'train_station', 'hospital', 'sports_hall', 'gymnasium')) return 'public';
  if (has(b, 'industrial', 'warehouse', 'factory')) return 'industrial';
  if (b === 'ruins') return 'ruin';
  return 'house';
}

/** The map's own word for a piece of land → the bake's class (0: the map says nothing the toolbox knows). */
export function coverClass(t) {
  const lu = t.landuse, nat = t.natural, lei = t.leisure;
  if (lu === 'forest' || nat === 'wood') return LEAF[t.leaf_type] || 3;
  if (nat === 'glacier') return 9;
  if (has(nat, 'scree', 'shingle')) return 8;
  if (has(nat, 'bare_rock', 'cliff', 'rock')) return 7;
  if (has(nat, 'scrub', 'heath')) return 6;
  if (nat === 'water' || t.water) return 11;
  if (has(lu, 'residential', 'commercial', 'industrial', 'retail', 'construction', 'garages', 'railway') || t.amenity === 'parking') return 10;
  if (has(lu, 'orchard', 'vineyard')) return 12;
  if (has(lu, 'meadow', 'grass', 'village_green', 'recreation_ground') || nat === 'grassland' || has(lei, 'park', 'golf_course', 'pitch')) return 4;
  if (lu === 'farmland') return 5;
  if (lu === 'pasture' || nat === 'fell') return 13;
  return 0;
}
/** Land the map names but the bake's classes have no word for: the toolbox's gaps (stage 1 counts them). */
export function otherCover(t) {
  if (t.natural === 'wetland') return t.wetland === 'marsh' || !t.wetland ? 'wetland' : has(t.wetland, 'swamp', 'mangrove') ? 'swamp' : 'wetland';
  if (has(t.natural, 'sand', 'beach', 'dune')) return 'sand';
  if (t.natural === 'desert') return 'desert';
  if (has(t.landuse, 'quarry', 'landfill')) return 'quarry';
  if (t.landuse === 'cemetery') return 'cemetery';
  if (has(t.landuse, 'allotments', 'plant_nursery', 'greenhouse_horticulture', 'farmyard')) return t.landuse === 'farmyard' ? 'farmyard' : 'gardens';
  if (t.landuse === 'salt_pond') return 'saltpond';
  return null;
}

function simplifyRing(ring, tol) {   // Douglas–Peucker on a closed ring of [x, z] metres; returns it open
  const pts = ring[0][0] === ring[ring.length - 1][0] && ring[0][1] === ring[ring.length - 1][1] ? ring.slice(0, -1) : ring.slice();
  if (pts.length <= 4) return pts;
  const dp = (c) => {
    if (c.length < 3) return c;
    const [ax, az] = c[0], [bx, bz] = c[c.length - 1], L = Math.hypot(bx - ax, bz - az) || 1e-9; let best = -1, bi = 0;
    for (let i = 1; i < c.length - 1; i++) { const d = Math.abs((bx - ax) * (c[i][1] - az) - (bz - az) * (c[i][0] - ax)) / L; if (d > best) { best = d; bi = i; } }
    return best < tol ? [c[0], c[c.length - 1]] : dp(c.slice(0, bi + 1)).slice(0, -1).concat(dp(c.slice(bi)));
  };
  let far = 0, fd = -1; pts.forEach((p, i) => { const d = (p[0] - pts[0][0]) ** 2 + (p[1] - pts[0][1]) ** 2; if (d > fd) { fd = d; far = i; } });
  const out = dp(pts.slice(0, far + 1)).slice(0, -1).concat(dp(pts.slice(far).concat([pts[0]])).slice(0, -1));
  return out.length >= 3 ? out : pts;
}

/**
 * makePlaces(line [[lat, lon] every 10 m], F (parseOsm), cfg) → the places object the engine reads as scene.places.
 * cfg: corridorM (1200), buildingsM (250), powerM (300), liftsM (3000), cellM (20)
 */
export function makePlaces(line, F, { corridorM = 1200, buildingsM = 250, powerM = 300, liftsM = 3000, cellM = 20, clearM = 0 } = {}) {
  const lat0 = line.reduce((s, p) => s + p[0], 0) / line.length, mlat = 110540, mlon = mlonAt(lat0), la = line.map((p) => p[0]), lo = line.map((p) => p[1]);
  const north = Math.max(...la) + corridorM / mlat, south = Math.min(...la) - corridorM / mlat, west = Math.min(...lo) - corridorM / mlon, east = Math.max(...lo) + corridorM / mlon;
  const nx = Math.floor((east - west) * mlon / cellM) + 1, ny = Math.floor((north - south) * mlat / cellM) + 1, lc = new Uint8Array(nx * ny), other = new Uint8Array(nx * ny), OTHER = [null];
  const px = (p) => [(p[1] - west) * mlon / cellM, (north - p[0]) * mlat / cellM], by = new Map();
  for (const a of F.areas) {
    const c = coverClass(a.tags); if (c) { if (!by.has(c)) by.set(c, []); by.get(c).push(a); }
    const o = c === 10 ? ({ residential: 'residential', commercial: 'commercial', retail: 'commercial', industrial: 'industrial', railway: 'industrial' })[a.tags.landuse] || (a.tags.amenity === 'parking' ? 'parking' : null) : c ? null : otherCover(a.tags); if (o) { let k = OTHER.indexOf(o); if (k < 0) k = OTHER.push(o) - 1; fillPolygon(other, nx, ny, a.ring.map(px), k, (a.inner || []).map((r) => r.map(px))); }
  }
  for (const c of ORDER) for (const a of by.get(c) || []) fillPolygon(lc, nx, ny, a.ring.map(px), c, (a.inner || []).map((r) => r.map(px)));
  for (const b of F.buildings) fillPolygon(lc, nx, ny, b.ring.map(px), 10);
  { const wet = OTHER.indexOf('wetland'), swamp = OTHER.indexOf('swamp'), sand = OTHER.indexOf('sand'), desert = OTHER.indexOf('desert'); for (let k = 0; k < lc.length; k++) if (!lc[k] && other[k]) lc[k] = other[k] === wet ? 4 : other[k] === swamp ? 1 : other[k] === sand || other[k] === desert ? 7 : 0; }   // (land the bake has no class for: marsh is open ground, swamp is wood, sand and desert are bare)
  const road = new Uint8Array(nx * ny); for (const p of line) { const [x, y] = px(p); if (x >= 0 && y >= 0 && x < nx && y < ny) road[Math.floor(y) * nx + Math.floor(x)] = 1; }
  const off = distanceTo(road, nx, ny), reach = corridorM / cellM;   // cells from the road: the corridor's own shape, and how far off a cell lies
  for (let k = 0; k < lc.length; k++) if (off[k] > reach) { lc[k] = 0; other[k] = 0; }

  const idx = lineIndex(line), buildings = [];
  // metres from a point to the road near sample i (its two segments); with `dir`, also the way from the road's nearest point to it, in metres east (dx) and north (dy)
  const toRoad = (la, lo, i, dir = false) => { let best = null; for (const j of [i - 1, i]) { if (j < 0 || j + 1 >= line.length) continue; const ax = (line[j][1] - lo) * mlon, ay = (line[j][0] - la) * mlat, bx = (line[j + 1][1] - lo) * mlon, by = (line[j + 1][0] - la) * mlat, ux = bx - ax, uy = by - ay, t = Math.max(0, Math.min(1, -(ax * ux + ay * uy) / (ux * ux + uy * uy || 1))), qx = ax + ux * t, qy = ay + uy * t, d = Math.hypot(qx, qy); if (!best || d < best.d) best = { d, dx: -qx, dy: -qy }; } return dir ? best || { d: 0, dx: 0, dy: 0 } : best ? best.d : Infinity; };
  let moved = 0;
  for (const b of F.buildings) {
    const ring = b.ring, n = Math.max(1, ring.length - 1); let bla = 0, blo = 0; for (let i = 0; i < n; i++) { bla += ring[i][0]; blo += ring[i][1]; } bla /= n; blo /= n;
    const hit = idx.near(bla, blo, 3); if (!hit || hit.d > buildingsM) continue;
    const xy = ring.map((p) => [(p[1] - blo) * mlon, (bla - p[0]) * mlat]); let area = 0; for (let i = 0; i + 1 < xy.length; i++) area += xy[i][0] * xy[i + 1][1] - xy[i + 1][0] * xy[i][1]; area = Math.abs(area) / 2;
    if (area < 6) continue;
    const poly = simplifyRing(xy, area < 400 ? .6 : 1.2), t = b.tags, kind = kindOf(t);
    let lv = parseFloat(t['building:levels']); lv = Number.isFinite(lv) ? Math.max(1, Math.min(20, Math.trunc(lv))) : 0;
    let h = parseFloat(String(t.height || '').replace('m', '')); h = Number.isFinite(h) ? Math.round(h * 10) / 10 : 0;
    // A house the map draws at the very edge of a lane stands in our verge: the road here is drawn wider than a village street is. It is moved straight back from
    // the road until its nearest wall is clearM from the middle (at most 6 m; the plan keeps its shape). Its neighbours behind may then touch it: unseen from the road.
    if (clearM > 0 && hit.d < 60) {
      let m = Infinity; for (let i = 0; i < n; i++) { const d = toRoad(ring[i][0], ring[i][1], hit.i); if (d < m) m = d; }
      const c = toRoad(bla, blo, hit.i, true);
      if (m < clearM && c.d > 1.5) { const k = Math.min(6, clearM - m) / c.d; bla += c.dy * k / mlat; blo += c.dx * k / mlon; moved++; }
    }
    const e = [+bla.toFixed(6), +blo.toFixed(6), poly.flatMap((p) => [Math.round(p[0] * 10), Math.round(p[1] * 10)]), lv, KINDS.indexOf(kind), ROOFS.indexOf(t['roof:shape']), h, Math.round(hit.s), Math.round(hit.d)];
    if (t.name && has(kind, 'church', 'chapel', 'hotel', 'public')) e.push(t.name);
    buildings.push(e);
  }
  buildings.sort((a, b) => a[7] - b[7]);
  const r6 = (p) => [+p[0].toFixed(6), +p[1].toFixed(6)], nearest = (pts, reachCells, step) => { let m = Infinity; for (let i = 0; i < pts.length; i += step) { const h = idx.near(pts[i][0], pts[i][1], reachCells); if (h && h.d < m) m = h.d; } return m; };
  const lifts = [], power = [], dams = [];
  for (const l of F.lines) {
    const t = l.tags, p = l.pts;
    if (t.aerialway && !has(t.aerialway, 'station', 'pylon', 'zip_line', 'goods') && nearest(p, 16, Math.max(1, p.length / 6 | 0)) < liftsM) lifts.push({ kind: t.aerialway, name: t.name || '', pts: p.map(r6) });
    if (has(t.power, 'line', 'minor_line') && nearest(p, 3, Math.max(1, p.length / 8 | 0)) < powerM) power.push({ kind: t.power, pts: p.map(r6) });
    if ((t.waterway === 'dam' || t.man_made === 'dam') && p.length >= 2 && nearest(p, 16, 1) < 1500) dams.push({ name: t.name || '', pts: p.map(r6) });
  }
  return { format: 'bikefree-places-1', attribution: 'Data © OpenStreetMap contributors (ODbL)', kinds: KINDS, roofs: ROOFS, landcoverClasses: LC_NAMES,
    landcover: { north, south, west, east, cellM, nx, ny, mlat, mlon, h: lc }, buildings, lifts, power, dams,
    extra: { other, otherNames: OTHER, offCells: off, corridorCells: reach } };   // (for the survey and the dressing; not part of the stored format)
}

/**
 * Cells the map leaves empty get a class by rule (the owner's choice: no WorldCover): steep ground is rock, ground above the tree line meadow then rock,
 * else what the nearest mapped land within reachM is (never built or water), else the biome's own. Returns the share of corridor cells that were empty.
 */
export function fillEmpty(P, { heightAt, biome = 'temperate', treelineM = 9000, seed = 1, reachM = 400, sea = false, seaAt = null }) {
  const L = P.landcover, { nx, ny, cellM } = L, lc = L.h, off = P.extra.offCells, reach = L.nx && (L.east - L.west) ? 1e9 : 0, natural = new Uint8Array(nx * ny);
  let empty = 0, inside = 0;
  for (let k = 0; k < lc.length; k++) natural[k] = lc[k] && lc[k] !== 10 && lc[k] !== 11 ? 1 : 0;
  // nearest mapped natural cell: two sweeps carrying the class (cheap, close enough)
  const from = new Uint8Array(lc), dist = new Float32Array(nx * ny).fill(1e9);
  for (let k = 0; k < lc.length; k++) if (natural[k]) dist[k] = 0; else from[k] = 0;
  const relax = (k, n, c) => { if (dist[n] + c < dist[k]) { dist[k] = dist[n] + c; from[k] = from[n]; } };
  for (let y = 0; y < ny; y++) for (let x = 0; x < nx; x++) { const k = y * nx + x; if (x) relax(k, k - 1, 1); if (y) { relax(k, k - nx, 1); if (x) relax(k, k - nx - 1, 1.41); if (x < nx - 1) relax(k, k - nx + 1, 1.41); } }
  for (let y = ny - 1; y >= 0; y--) for (let x = nx - 1; x >= 0; x--) { const k = y * nx + x; if (x < nx - 1) relax(k, k + 1, 1); if (y < ny - 1) { relax(k, k + nx, 1); if (x < nx - 1) relax(k, k + nx + 1, 1.41); if (x) relax(k, k + nx - 1, 1.41); } }
  const OWN = { temperate: [5, 4, 3], mediterranean: [6, 12, 5], alpine: [4, 13, 2], boreal: [2, 3, 4], desert: [7, 6, 6], tropical: [1, 5, 1], steppe: [4, 13, 5], tundra: [13, 6, 7] }[biome] || [4, 5, 3];
  const corridor = P.extra.corridorCells ?? Infinity;
  for (let y = 0; y < ny; y++) for (let x = 0; x < nx; x++) {
    const k = y * nx + x; if (off[k] > corridor) continue;
    inside++; if (lc[k]) continue; empty++;
    const la = L.north - (y + .5) * cellM / L.mlat, lo = L.west + (x + .5) * cellM / L.mlon, h = heightAt(la, lo), d = 1.5 * cellM;
    const sx = (heightAt(la, lo + d / L.mlon) - heightAt(la, lo - d / L.mlon)) / (2 * d), sy = (heightAt(la + d / L.mlat, lo) - heightAt(la - d / L.mlat, lo)) / (2 * d), slope = Math.hypot(sx, sy);
    // (a coast: where the map has a coastline, empty cells the ground builder found to be sea (from the coastline; or, without it, at or under the sea's level) are sea, not meadow with trees on the sea bed)
    if (sea && (seaAt ? seaAt(la, lo) : h <= 0)) { lc[k] = 11; P.extra.seaCells = (P.extra.seaCells || 0) + 1; continue; }
    if (slope > .85) lc[k] = 7;
    else if (h > treelineM + 250) lc[k] = slope > .5 ? 8 : 7;
    else if (h > treelineM) lc[k] = 4;
    else if (dist[k] * cellM < reachM) lc[k] = from[k];
    else { const n = (cellNoise(x >> 3, y >> 3, seed) + cellNoise(x >> 5, y >> 5, seed + 7)) / 2; lc[k] = slope > .45 && biome !== 'desert' ? OWN[2] : n > .25 ? OWN[1] : n < -.45 ? OWN[2] : OWN[0]; }
  }
  void reach;
  return inside ? empty / inside : 0;
}
