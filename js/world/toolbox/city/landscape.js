// City ground for the stylized renderer: real terrain (a height grid sampled from the same
// terrain tiles), the rivers and land use from OpenStreetMap, and the GPX road pressed into it.
// Pure functions — no three.js — so the QC sweep and tests can use it in Node.
// Data: "bikefree-city-1", built by tools/build_city.py. With a real height grid as well (the scene's
// `terrainGridFile`, tools/build_terrain_grid.py in rivers mode) the ground is 10 m elevation along the route
// and 40 m out to ~9 km, and the rivers beyond the city's own box come from that grid's river mask.
import { makeGlasshousePads } from '../structures/glasshouse.js';
import { ghostMask } from '../core/ghost.js';
import { makeRouteIndex } from '../core/geo.js';
import { smoothstep } from '../core/random.js';
import { ROAD_WIDTH } from '../core/road-frame.js';
import { decodeTerrain } from '../landscape/real-terrain.js';
import { planJunctionsJob, junctionGround, junctionTopsJob } from './junctions.js';   // [junctions]
import { joinCrossingsJob, densifyAlongsideJob, clearOverpassesJob, alignAlongRouteJob, trimAtRouteJob, followMovedNodesJob, keepUnderRoadJob, resolveOverlapsJob, hideCrossingsAtRouteJob, landFreeDeckEndsJob, streetSlots, dropCutStubsJob } from './road-meets.js';   // [junctions] ([F30] as jobs)
import { alignStreetProfilesJob, syncPinnedNodesJob } from '../core/road-align.js';   // [road-align]
import { drain, due } from '../core/jobs.js';   // [F30] the city's streets are built as a job (in frame slices on the ride)
import { makeStreetGrade } from './street-grade.js';   // [street-kit]
import { riverfrontGroundJob } from './riverfront.js';   // [s1-riverfront]

// [6.5] pond: hill water at its own level (the city data's "ponds", build_city.py): not the rivers' water
export const LAND = { paved: 0, grass: 1, woods: 2, water: 3, building: 4, sand: 5, plaza: 6, outside: 7, yards: 8, pond: 9 };
const LAND_COLORS = ['#8d8a84', '#77985a', '#4d6a3a', '#6c6a5e', '#7d786f', '#b5a684', '#b4ada0', '#6d8252', '#7c8c5f', '#6f7a58'];
// [osn-v2b] scene `fields`: mid-October crops (sRGB): wheat or barley stubble, ploughed earth, maize stubble (straw on
// earth), winter wheat just up (brown with a green haze), pasture, rough autumn grass (meadow), an orchard's grass, the Weltacker's beds and wood chips
const FIELD_COLORS = { stubble: '#b09660', ploughed: '#6a4e36', maize: '#8c7650', sown: '#6c6a40', pasture: '#62843f', meadow: '#7c8244', orchard: '#6c8446', weltacker: '#76683f' };
/** [osn-v2e] each crop's code in the fields' raster (surfaces.js BF_FIELDS draws them; rough: fields.meadows' open grass). */
export const FIELD_CODES = { ploughed: 1, stubble: 2, maize: 3, sown: 4, pasture: 5, meadow: 6, orchard: 7, weltacker: 8, rough: 9 };
const FIELD_RGB = Object.fromEntries(Object.entries(FIELD_COLORS).map(([k, c]) => [k, [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16))]));
const FIELD_HEX = (rgb, f) => '#' + rgb.map((v) => Math.max(0, Math.min(255, Math.round(v * f))).toString(16).padStart(2, '0')).join('');
/** [6.5] (F131) How a pond's bank is built, by kind: `rim` the bank's top over the water, `wall` a stone edge (a
 *  reservoir's or a basin's coping) rather than a sloping earth bank. */
export const POND_KINDS = {
  reservoir: { rim: .55, wall: true }, fountain: { rim: .45, wall: true }, pool: { rim: .45, wall: true }, pond: { rim: .3, wall: false },
};
/** The ground a pond holds (metres out from its edge): raised to its bank, easing back to the hillside. */
const POND_BANK_M = 9;

/** [osn-v2e] A field's rows' bearing (0–π, quantised as the raster keeps it): the long side of the smallest box round its
 *  ring (rotating calipers over its edges) — a plough or a drill runs the long way. */
function rowBearing(r) {
  let best = null;
  for (let i = 0; i < r.length; i++) {
    const p = r[i], q = r[(i + 1) % r.length], len = Math.hypot(q.x - p.x, q.z - p.z); if (len < .5) continue;
    const ux = (q.x - p.x) / len, uz = (q.z - p.z) / len;
    let a0 = Infinity, a1 = -Infinity, b0 = Infinity, b1 = -Infinity;
    for (const t of r) { const a = t.x * ux + t.z * uz, b = -t.x * uz + t.z * ux; a0 = Math.min(a0, a); a1 = Math.max(a1, a); b0 = Math.min(b0, b); b1 = Math.max(b1, b); }
    const ar = (a1 - a0) * (b1 - b0), long = a1 - a0 >= b1 - b0 ? Math.atan2(uz, ux) : Math.atan2(ux, -uz);
    if (!best || ar < best.ar) best = { ar, ang: long };
  }
  const ang = (((best?.ang || 0) % Math.PI) + Math.PI) % Math.PI;
  return (Math.round(ang / Math.PI * 255) & 255) / 255 * Math.PI;
}

const decode = (text, Type) => {
  const bytes = Uint8Array.from(atob(text), (c) => c.charCodeAt(0));
  return new Type(bytes.buffer, bytes.byteOffset, bytes.byteLength / Type.BYTES_PER_ELEMENT);
};

/** Decode once per data object (shared by the landscape, the renderer and the QC sweep). */
export function decodeCity(data, proj) {
  if (data._decoded?.proj === proj) return data._decoded;
  const g = data.grid;
  const nw = proj.toLocal(g.north, g.west), se = proj.toLocal(g.south, g.east);
  const heights = decode(g.h, Uint16Array);
  const land = new Uint8Array(data.land.nx * data.land.ny);
  for (let i = 0, k = 0; i < data.land.rle.length; i += 2) { land.fill(data.land.rle[i], k, k + data.land.rle[i + 1]); k += data.land.rle[i + 1]; }
  const [lat0, lon0] = data.origin, unit = data.unit;
  const local = (qlat, qlon) => proj.toLocal(lat0 + qlat * unit, lon0 + qlon * unit);
  // [6.5] (F131) hill water: each pond's ring in local metres, its level, kind and box
  const ponds = (data.ponds || []).map((p, k) => {
    const ring = p.ring.map(([a, o]) => local(a, o));
    let area = 0; for (let i = 0; i < ring.length; i++) { const a = ring[i], b = ring[(i + 1) % ring.length]; area += a.x * b.z - b.x * a.z; }
    if (area < 0) ring.reverse();   // counter-clockwise in (x, z): the outward normal of edge a→b is (dz, -dx)
    const xs = ring.map((q) => q.x), zs = ring.map((q) => q.z);
    return { k, name: p.name || '', kind: POND_KINDS[p.kind] ? p.kind : 'pond', level: p.level, ring, area: Math.abs(area) / 2,
      x0: Math.min(...xs), x1: Math.max(...xs), z0: Math.min(...zs), z1: Math.max(...zs) };
  });
  const decoded = {
    proj, heights, land, ponds, x0: nw.x, z0: nw.z, x1: se.x, z1: se.z, nx: g.nx, ny: g.ny, lx: data.land.nx, ly: data.land.ny,
    base: g.base, scale: g.scale, local,
    /** Polylines/polygons stored as [qlat, qlon] pairs → local {x, z}. */
    points(xy, from, to) { const out = []; for (let i = from; i < to; i++) out.push(local(xy[i * 2], xy[i * 2 + 1])); return out; },
  };
  Object.defineProperty(data, '_decoded', { value: decoded, enumerable: false, configurable: true });
  return decoded;
}

/**
 * [6.5] (F131) A street or path running along a pond (a service road on a reservoir's edge) keeps its carriageway
 * and sidewalks 35 cm over the water, ramping back to its own profile at 8 %; streets sharing a lifted node follow
 * (two passes). The route's road is never moved (its bank rules round it).
 */
function* liftOverPondsJob(streets, landscape) {
  if (!landscape.ponds?.length) return;
  const key = (p) => Math.round(p.x * 100) * 4194304 + Math.round(p.z * 100), need = new Map();
  for (let pass = 0; pass < 2; pass++) {
    for (const st of streets) {
      if (st.bridge || !st.pts.length) continue;
      const P = st.pts, n = P.length, req = new Float64Array(n).fill(-Infinity);
      let any = false;
      for (let i = 0; i < n; i++) {
        const pd = landscape.pondAt(P[i].x, P[i].z, st.width / 2 + 2.6), k = need.get(key(P[i]));
        if (pd && !P[i].pin) { req[i] = pd.p.level + .35; any = true; }
        if (k != null && k > P[i].y + .005) { req[i] = Math.max(req[i], k); any = true; }
      }
      if (!any) continue;
      const s = [0]; for (let i = 1; i < n; i++) s.push(s[i - 1] + Math.hypot(P[i].x - P[i - 1].x, P[i].z - P[i - 1].z));
      for (let i = 1; i < n; i++) req[i] = Math.max(req[i], req[i - 1] - .08 * (s[i] - s[i - 1]));
      for (let i = n - 2; i >= 0; i--) req[i] = Math.max(req[i], req[i + 1] - .08 * (s[i + 1] - s[i]));
      for (let i = 0; i < n; i++) if (req[i] > P[i].y && !P[i].pin) { P[i].y = req[i]; need.set(key(P[i]), Math.max(need.get(key(P[i])) ?? -Infinity, req[i])); }
      if (due()) yield;
    }
  }
}

export function makeCityLandscape(config, proj, index, route) { return drain(makeCityLandscapeJob(config, proj, index, route)); }
/** makeCityLandscape as a job ([F30]): the same build, pausing (between rows, streets…) when its slice is used up. */
export function* makeCityLandscapeJob(config, proj, index, route) {
  const data = config.city;
  if (!data || data.format !== 'bikefree-city-1') throw new Error('City scenery data is missing');
  const D = decodeCity(data, proj);
  const level = data.waterLevelM;
  const end = route.turnIdx || route.dist.length - 1;
  const samples = Array.from({ length: Math.ceil(end / 3) }, (_, i) => i * 3).filter((i) => !ghostMask(route)?.[i]);
  const broad = makeRouteIndex({ dist: samples, lat: samples.map((i) => route.lat[i]), lon: samples.map((i) => route.lon[i]),
    ele: samples.map((i) => route.ele[i]) }, proj, 128);

  const outbound = (i) => (i > end ? Math.max(0, 2 * end - i) : i);   // the return leg retraces the outbound road
  // road height at (x, z) projected onto the route segment next to sample i (not a 10 m staircase)
  const roadEle = (i, x, z) => {
    const j = i < end && (i === 0 || (x - index.xs[i]) * (index.xs[i + 1] - index.xs[i]) + (z - index.zs[i]) * (index.zs[i + 1] - index.zs[i]) > 0) ? i + 1 : i - 1;
    const dx = index.xs[j] - index.xs[i], dz = index.zs[j] - index.zs[i], l2 = dx * dx + dz * dz || 1;
    const t = Math.max(0, Math.min(1, ((x - index.xs[i]) * dx + (z - index.zs[i]) * dz) / l2));
    return route.ele[i] + (route.ele[j] - route.ele[i]) * t;
  };
  // outbound route samples on a 20 m grid, for "every stretch of road near here"
  // [osn-v5 perf] numeric cell keys (no template strings), no per-call arrays: routeDist is the hottest function of the
  // Osnabrück load and ride (heightAt, the street kit, the dressing all call it per vertex): it was 37 of 140 s of a
  // headless ride's CPU, mostly allocating (a key string per cell, an array per call, [i - 1, i] per sample).
  const near = new Map();
  const ghost = ghostMask(route);   // (a network tour's repeated stretches are never the route's road here: js/world/toolbox/core/ghost.js)
  const cellKey = (cx, cz) => (cx + 32768) * 65536 + (cz + 32768);
  for (let i = 0; i <= end; i++) { if (ghost?.[i] || (ghost?.[i + 1] && i < end)) continue; const k = cellKey(Math.floor(index.xs[i] / 20), Math.floor(index.zs[i] / 20)); let l = near.get(k); if (!l) near.set(k, l = []); l.push(i); }
  const nearbyRoute = (x, z) => {
    const out = [], cx = Math.floor(x / 20), cz = Math.floor(z / 20);
    for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) { const l = near.get(cellKey(cx + a, cz + b)); if (l) for (let n = 0; n < l.length; n++) out.push(l[n]); }
    return out;
  };
  /** True distance to the route's road (its segments, not its 10 m sample points) within ~30 m: {d, i, y} or null. */
  let rdX = NaN, rdZ = NaN, rdOut = null;   // (the last query: a vertex loop asks the same spot a few times running)
  const routeDist = (x, z) => {
    if (x === rdX && z === rdZ) return rdOut;
    const cx = Math.floor(x / 20), cz = Math.floor(z / 20), xs = index.xs, zs = index.zs, ele = route.ele;
    let bd = Infinity, bj = -1, by = 0;
    for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) {
      const l = near.get(cellKey(cx + a, cz + b)); if (!l) continue;
      for (let n = 0; n < l.length; n++) {
        const i = l[n];
        for (let j = i - 1; j <= i; j++) {
          if (j < 0 || j >= end) continue;
          const ax = xs[j], az = zs[j], dx = xs[j + 1] - ax, dz = zs[j + 1] - az, l2 = dx * dx + dz * dz || 1;
          const t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / l2));
          const ex = ax + dx * t - x, ez = az + dz * t - z, d = Math.sqrt(ex * ex + ez * ez);
          if (d < bd) { bd = d; bj = j; by = ele[j] + (ele[j + 1] - ele[j]) * t; }
        }
      }
    }
    rdX = x; rdZ = z; rdOut = bj < 0 ? null : { d: bd, i: bj, y: by };
    return rdOut;
  };
  const gridH = (u, v) => {
    u = Math.max(0, Math.min(D.nx - 1.001, u)); v = Math.max(0, Math.min(D.ny - 1.001, v));
    const i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j, H = D.heights, n = D.nx;
    const h = (H[j * n + i] * (1 - a) + H[j * n + i + 1] * a) * (1 - b) + (H[(j + 1) * n + i] * (1 - a) + H[(j + 1) * n + i + 1] * a) * b;
    return D.base + h * D.scale;
  };
  const T = config.terrainGrid ? decodeTerrain(config.terrainGrid, proj) : null;
  const terrainAt = T ? T.at : (x, z) => gridH((x - D.x0) / (D.x1 - D.x0) * (D.nx - 1), (z - D.z0) / (D.z1 - D.z0) * (D.ny - 1));
  // the outer river mask (20 m) beyond the city's land grid
  const OW = T && config.terrainGrid.water ? (() => {
    const W = config.terrainGrid.water, m = new Uint8Array(W.nx * W.ny);
    for (let i = 0, k = 0; i < W.rle.length; i += 2) { m.fill(W.rle[i], k, k + W.rle[i + 1]); k += W.rle[i + 1]; }
    return { ...W, m, x0: T.x0, z0: T.z0, sx: (W.nx - 1) / (T.x1 - T.x0), sz: (W.ny - 1) / (T.z1 - T.z0) };
  })() : null;
  const outerWater = (x, z) => {
    if (!OW) return 0;
    const u = (x - OW.x0) * OW.sx, v = (z - OW.z0) * OW.sz;
    if (u < 0 || v < 0 || u >= OW.nx - 1 || v >= OW.ny - 1) return 0;
    const i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j, M = OW.m, n = OW.nx;
    return (M[j * n + i] * (1 - a) + M[j * n + i + 1] * a) * (1 - b) + (M[(j + 1) * n + i] * (1 - a) + M[(j + 1) * n + i + 1] * a) * b;
  };
  // The map draws bridge decks over the rivers as paved land, so the rivers were cut into pieces at every bridge
  // (and the ground under each bridge sat at the water's level). Close the water across those gaps: dilate it by
  // three cells (~36 m) and erode it back, so deck-wide breaks fill and real shorelines stay where they were.
  {
    const nx = D.lx, ny = D.ly, Lg = D.land, R = 3, wet = new Uint8Array(nx * ny), grow = new Uint8Array(nx * ny);
    for (let k = 0; k < wet.length; k++) wet[k] = Lg[k] === LAND.water ? 1 : 0;
    const sweep = function* (src, dst, want) {   // separable square max (want 1) / min (want 0) filter
      const tmp = new Uint8Array(src.length);
      for (let j = 0; j < ny; j++) for (let i = 0, last = nx - 1; i < nx; i++) {
        if (i === last && due()) yield;
        let v = 1 - want; for (let u = Math.max(0, i - R); u <= Math.min(nx - 1, i + R); u++) if (src[j * nx + u] === want) { v = want; break; }
        tmp[j * nx + i] = v;
      }
      for (let j = 0; j < ny; j++) for (let i = 0, last = nx - 1; i < nx; i++) {
        if (i === last && due()) yield;
        let v = 1 - want; for (let w = Math.max(0, j - R); w <= Math.min(ny - 1, j + R); w++) if (tmp[w * nx + i] === want) { v = want; break; }
        dst[j * nx + i] = v;
      }
    };
    yield* sweep(wet, grow, 1);
    const closed = new Uint8Array(nx * ny); yield* sweep(grow, closed, 0);
    for (let k = 0; k < closed.length; k++) if (closed[k] && !wet[k] && Lg[k] !== LAND.building) Lg[k] = LAND.water;
  }
  const landCell = (x, z) => {
    const u = Math.round((x - D.x0) / (D.x1 - D.x0) * (D.lx - 1)), v = Math.round((z - D.z0) / (D.z1 - D.z0) * (D.ly - 1));
    if (u < 0 || v < 0 || u >= D.lx || v >= D.ly) return outerWater(x, z) > .5 ? LAND.water : LAND.outside;
    return D.land[v * D.lx + u];
  };
  // Water fraction, bilinear over the land grid: soft banks instead of 12 m steps.
  const waterAt = (x, z) => {
    const u = (x - D.x0) / (D.x1 - D.x0) * (D.lx - 1), v = (z - D.z0) / (D.z1 - D.z0) * (D.ly - 1);
    if (u < 0 || v < 0 || u >= D.lx - 1 || v >= D.ly - 1) return outerWater(x, z);
    const i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j, L = D.land, n = D.lx, w = (k) => (L[k] === LAND.water ? 1 : 0);
    return (w(j * n + i) * (1 - a) + w(j * n + i + 1) * a) * (1 - b) + (w((j + 1) * n + i) * (1 - a) + w((j + 1) * n + i + 1) * a) * b;
  };

  // [6.5] (F131) Hill water: the pond at (x, z) or within `band` of its edge — {p, d}: d the distance to its edge,
  // positive inside (the ponds on a 32 m grid of their boxes and banks)
  const pondGrid = new Map();
  for (const p of D.ponds) {
    for (let gx = Math.floor((p.x0 - POND_BANK_M) / 32); gx <= Math.floor((p.x1 + POND_BANK_M) / 32); gx++)
      for (let gz = Math.floor((p.z0 - POND_BANK_M) / 32); gz <= Math.floor((p.z1 + POND_BANK_M) / 32); gz++) {
        const key = `${gx},${gz}`; if (!pondGrid.has(key)) pondGrid.set(key, []); pondGrid.get(key).push(p);
      }
  }
  const pondAt = (x, z, band = 0) => {
    if (!pondGrid.size) return null;
    let best = null;
    for (const p of pondGrid.get(`${Math.floor(x / 32)},${Math.floor(z / 32)}`) || []) {
      if (x < p.x0 - band || x > p.x1 + band || z < p.z0 - band || z > p.z1 + band) continue;
      const R = p.ring; let inside = false, d2 = Infinity;
      for (let i = 0, j = R.length - 1; i < R.length; j = i++) {
        const a = R[j], b = R[i];
        if ((b.z > z) !== (a.z > z) && x < (a.x - b.x) * (z - b.z) / (a.z - b.z) + b.x) inside = !inside;
        const dx = b.x - a.x, dz = b.z - a.z, l2 = dx * dx + dz * dz || 1;
        const t = Math.max(0, Math.min(1, ((x - a.x) * dx + (z - a.z) * dz) / l2));
        d2 = Math.min(d2, (a.x + dx * t - x) ** 2 + (a.z + dz * t - z) ** 2);
      }
      const d = inside ? Math.sqrt(d2) : -Math.sqrt(d2);
      if (d >= -band && (!best || d > best.d)) best = { p, d };
    }
    return best;
  };
  /** The ground at a pond: under the water a basin (0.8 m under it at the edge, down to 2.8 m), round it a bank
   *  just over the water (its rim) for 1.6 m, then easing down 1:2 to the hillside where that lies lower. */
  const pondGround = (h, hit) => {
    const lv = hit.p.level, d = hit.d;
    if (d > 0) return Math.min(h, lv - .8 - Math.min(2, d * .25));
    return Math.max(h, lv + .35 - Math.max(0, -d - 1.6) * .5);
  };

  // Route bridges (from OSM) as distance ranges along the outbound road.
  // [osn-h] scene `groundBridges` [{fromM, toM, why}]: the map's bridges on the route that overlap these stretches are
  // drawn as ground (no deck, no ground lowered 2.5 m under it): a walkway hung on a river's wall (the Hase-Ufer-Weg)
  // or a path on a structure at the ground's level. The route's profile is the city data's either way
  const groundBridges = config.groundBridges || [];
  const routeBridges = (data.routeBridges || []).filter((b) => !groundBridges.some((g) => b.fromM < g.toM && b.toM > g.fromM))
    .map((b) => ({ ...b, toM: Math.min(b.toM, route.turnS || route.total) }));
  const onRouteBridge = (s, margin = 0) => routeBridges.find((b) => s > b.fromM - margin && s < b.toM + margin);
  routeBridges.push(...(yield* underpasses()));
  routeBridges.sort((a, b) => a.fromM - b.fromM);

  /**
   * Streets that pass under the route where it runs on an embankment (no bridge in the map data): the street's
   * ground on both sides of the route lies more than 4 m below the road, or a ramp's deck runs 2.5 m or more
   * below it. Each gets a short girder span, so the
   * ground opens under the route and the street runs through instead of vanishing into the bank.
   */
  function* underpasses() {
    const S = data.streets;
    if (!S) return [];
    const u8 = (t) => Uint8Array.from(atob(t), (c) => c.charCodeAt(0)).buffer;
    const starts = new Uint32Array(u8(S.starts)), xy = new Int16Array(u8(S.xy)), deck = new Uint16Array(u8(S.deck));
    const found = [];
    for (let k = 0; k < S.count; k++) {
      if (due()) yield;
      const onDeck = !!(S.meta[k * 3 + 1] & 1);   // a ramp or viaduct: its own deck heights
      const w = STREET_W[S.meta[k * 3]], pts = [];
      for (let i = starts[k]; i < starts[k + 1]; i++) {
        const p = D.local(xy[i * 2], xy[i * 2 + 1]);
        p.y = onDeck && deck[i] ? (S.deckBase ?? 150) + deck[i] / 10 : null;   // [osn-e] the city data's deck base (build_city.py deckBaseM)
        if (pts.length) {
          const q = pts[pts.length - 1], n = Math.ceil(Math.hypot(p.x - q.x, p.z - q.z) / 3);
          for (let m = 1; m < n; m++) pts.push({ x: q.x + (p.x - q.x) * m / n, z: q.z + (p.z - q.z) * m / n, y: p.y != null && q.y != null ? q.y + (p.y - q.y) * m / n : null });
        }
        pts.push(p);
      }
      if (onDeck && pts.some((p) => p.y == null)) continue;
      let along = 0;
      pts.forEach((p, j) => { if (j) along += Math.hypot(p.x - pts[j - 1].x, p.z - pts[j - 1].z); p.a = along; });
      for (let j = 0; j < pts.length; j++) {
        const r = index.nearest(pts[j].x, pts[j].z, w / 2 + ROAD_WIDTH / 2 + 1);
        if (!r || r.i > end) continue;
        const s = route.dist[r.i], ele = route.ele[r.i];
        if (s < 30 || s > route.dist[end] - 30 || routeBridges.some((b) => s > b.fromM - 10 && s < b.toM + 10) || found.some((f) => Math.abs(f.s - s) < 25)) continue;
        // the street 12–30 m either side of the crossing
        const side = (sign) => {
          let low = Infinity;
          for (const q of pts) { const d = (q.a - pts[j].a) * sign; if (d > 12 && d < 30) low = Math.min(low, terrainAt(q.x, q.z)); }
          return low;
        };
        // a deck at least 2.5 m under the road passes beneath it; a street on the ground needs the ground on
        // both sides well below the road (otherwise it climbs to meet the route at an ordinary junction)
        // (an embankment shows in the bare-earth ground under the road; where it doesn't, the road's own height
        // is off from the ground — no underpass)
        const bank = terrainAt(index.xs[r.i], index.zs[r.i]) > ele - 2;
        if (onDeck ? ele - pts[j].y > 2.5 : bank && ele - side(1) > 4 && ele - side(-1) > 4) found.push({ s, w });
        j += 8;
      }
    }
    return found.map(({ s, w }) => ({ name: 'Underpass', fromM: Math.max(0, s - w / 2 - 4), toM: s + w / 2 + 4, style: 'girder', underpass: true }));
  }
  const routeKinds = data.routeKinds || [];
  const routeKindAt = (s) => (routeKinds.find((k) => s >= k.fromM && s < k.toM) || { kind: 'road' }).kind;

  // Walled shores: where an urban bank (streets, plazas, buildings, lawns) stands well above the water, the shore
  // is a river wall (drawn by the city), so the ground steps down at the waterline instead of sloping in.
  let walled = null;
  const URBAN = new Set([LAND.paved, LAND.grass, LAND.building, LAND.plaza]);
  const shoreWalls = () => {
    if (walled) return walled;
    const nx = D.lx, ny = D.ly, L = D.land, dx = (D.x1 - D.x0) / (nx - 1), dz = (D.z1 - D.z0) / (ny - 1);
    walled = new Uint8Array(nx * ny);
    for (let j = 1; j < ny - 1; j++) for (let i = 1; i < nx - 1; i++) {
      const k = j * nx + i;
      if (L[k] === LAND.water || !URBAN.has(L[k])) continue;
      let shore = false;
      for (let v = -1; v <= 1 && !shore; v++) for (let u = -1; u <= 1; u++) if (L[k + v * nx + u] === LAND.water) { shore = true; break; }
      if (!shore) continue;
      // the bank ~2 cells inland must stand 1.5 m over the water
      let top = -Infinity;
      for (let v = -2; v <= 2; v++) for (let u = -2; u <= 2; u++) { const q = (j + v) * nx + i + u; if (q >= 0 && q < L.length && L[q] !== LAND.water) top = Math.max(top, terrainAt(D.x0 + (i + u) * dx, D.z0 + (j + v) * dz)); }
      if (top > level + 1.5) walled[k] = 1;
    }
    return walled;
  };
  const wallAt = (x, z) => {
    const W = shoreWalls(), u = Math.round((x - D.x0) / (D.x1 - D.x0) * (D.lx - 1)), v = Math.round((z - D.z0) / (D.z1 - D.z0) * (D.ly - 1));
    if (u < 1 || v < 1 || u >= D.lx - 1 || v >= D.ly - 1) return false;
    for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) if (W[(v + b) * D.lx + u + a]) return true;
    return false;
  };
  const baseHeight = (x, z) => {
    let h = terrainAt(x, z);
    const wet = waterAt(x, z);
    if (wet > 0) {
      const walledHere = wallAt(x, z);
      // behind a wall the bank keeps its height right to the waterline (and at least 1 m over the water)
      if (walledHere && wet < .5) h = Math.max(h, level + 1);
      h += (Math.min(h, level - 4.5) - h) * (walledHere ? smoothstep(.42, .58, wet) : smoothstep(.05, .7, wet));
    }
    // never level with the water (the rivers are hydro-flattened in the elevation, so the banks run out flat
    // at exactly the water level): kept 35 cm above or 60 cm below, so the shoreline is a steep crossing rather
    // than ground lying a few centimetres from the water across a whole cell (that flickers)
    if (h > level - .6 && h < level + .35) h = h >= level - .1 ? level + .35 : level - .6;
    { const pd = pondAt(x, z, POND_BANK_M); if (pd) h = pondGround(h, pd); }   // [6.5] hill water
    return h;
  };
  // The ground follows the city's streets: under a street and its sidewalks it sits just below the ribbon
  // (streets are drawn level from side to side), easing back to the terrain over the next ~10 m. Without this,
  // on a hillside the uphill half of a street disappears under the grass.
  let streetIndex = null, buildingStreets = false;
  // [F399] the grid compact: a number per cell (not a "gx,gz" string) and a number per street segment (street k,
  // point i: k·2^20 + i, not a [k, i] pair) — it was ~60 MB of small arrays on a Pittsburgh area
  const cellOf = (gx, gz) => (gx + 32768) * 65536 + (gz + 32768);
  const SEG = 1 << 20;   // (a street up to a million points; numbers past 2^31 just make the cell a double array)
  // the streets and their 24 m segment grid, built on first use (or by the job, [F30], where the old code first used them)
  function* streetIndexJob() {
    if (streetIndex || buildingStreets) return;
    buildingStreets = true;
    const streets = yield* cityStreetsJob(L, index, route);
    const grid = new Map();
    for (let k = 0; k < streets.length; k++) {
      const st = streets[k];
      if (due()) yield;
      for (let i = 1; i < st.pts.length; i++) {
        const a = st.pts[i - 1], b = st.pts[i], r = st.width / 2 + 14;
        for (let gx = Math.floor((Math.min(a.x, b.x) - r) / 24); gx <= Math.floor((Math.max(a.x, b.x) + r) / 24); gx++)
          for (let gz = Math.floor((Math.min(a.z, b.z) - r) / 24); gz <= Math.floor((Math.max(a.z, b.z) + r) / 24); gz++) {
            const key = cellOf(gx, gz); let l = grid.get(key); if (!l) grid.set(key, (l = [])); l.push(k * SEG + i);
          }
      }
    }
    grid.streets = streets;
    streetIndex = grid;
    buildingStreets = false;
  }
  const streetAt = (x, z, extra = 0, skip = -1) => {
    if (!streetIndex) {
      if (buildingStreets) return null;
      drain(streetIndexJob());
    }
    let best = null;
    for (const v of streetIndex.get(cellOf(Math.floor(x / 24), Math.floor(z / 24))) || []) {
      const k = Math.floor(v / SEG), i = v - k * SEG;
      if (k === skip) continue;
      const st = streetIndex.streets[k], a = st.pts[i - 1], b = st.pts[i];
      const dx = b.x - a.x, dz = b.z - a.z, l2 = dx * dx + dz * dz || 1;
      const t = Math.max(0, Math.min(1, ((x - a.x) * dx + (z - a.z) * dz) / l2));
      const d = Math.hypot(a.x + dx * t - x, a.z + dz * t - z), edge = d - st.width / 2;
      if (edge < extra && (!best || edge < best.edge)) best = { st, k, d, edge, y: a.y + (b.y - a.y) * t };
    }
    return best;
  };
  /** [w2-align] Points along the ground streets (centre, carriageway edges, sidewalk edges every `step` m) inside a
   *  box: the drawn ground mesh must not rise above the ground there (js/world/toolbox/landscape/ground-drape.js). Not within
   *  `clearOfRouteM` of the route's road, whose bank and verge the course QC holds to the 6 m mesh as sampled. */
  const pathsInBank = !!config.groundMesh?.pathsInBank;   // [osn-g] (heightAt)
  const groundClearPoints = (x0, z0, x1, z1, step = 2, clearOfRouteM = 9) => {
    if (!streetIndex) streetAt(x0, z0);
    if (!streetIndex) return [];
    const out = [], seen = new Set();
    for (let gx = Math.floor(x0 / 24); gx <= Math.floor(x1 / 24); gx++) for (let gz = Math.floor(z0 / 24); gz <= Math.floor(z1 / 24); gz++) {
      for (const v of streetIndex.get(cellOf(gx, gz)) || []) {
        const k = Math.floor(v / SEG), i = v - k * SEG;
        if (seen.has(v)) continue; seen.add(v);
        const st = streetIndex.streets[k]; if (st.bridge) continue;
        const a = st.pts[i - 1], b = st.pts[i], dx = b.x - a.x, dz = b.z - a.z, len = Math.hypot(dx, dz);
        if (len < .01) continue;
        const nx = -dz / len, nz = dx / len, hw = st.width / 2, n = Math.max(1, Math.ceil(len / step));
        for (let j = 0; j <= n; j++) {
          const cx = a.x + dx * j / n, cz = a.z + dz * j / n;
          for (const o of [-hw - 2.5, -hw, 0, hw, hw + 2.5]) {
            const x = cx + nx * o, z = cz + nz * o;
            if (!(x >= x0 && x <= x1 && z >= z0 && z <= z1)) continue;
            const r = routeDist(x, z); if (r && r.d < clearOfRouteM && !onRouteBridge(route.dist[r.i], -10)) continue;   // the route's own bank and verge rule there
            out.push({ x, z });
          }
        }
      }
    }
    return out;
  };
  /** Every street whose carriageway comes within `extra` of (x, z): [{k, edge}] (one per street). */
  const streetsNear = (x, z, extra = 0) => {   // [osn-v5 perf] an array and a scan (a cell holds a few streets) instead of a Map and a spread per call: 3.7 s of a headless ride
    if (!streetIndex) streetAt(x, z);
    const out = [], cell = streetIndex?.get(cellOf(Math.floor(x / 24), Math.floor(z / 24)));
    if (!cell) return out;
    for (let n = 0; n < cell.length; n++) {
      const v = cell[n], k = Math.floor(v / SEG), i = v - k * SEG;
      const st = streetIndex.streets[k], a = st.pts[i - 1], b = st.pts[i];
      const dx = b.x - a.x, dz = b.z - a.z, l2 = dx * dx + dz * dz || 1;
      const t = Math.max(0, Math.min(1, ((x - a.x) * dx + (z - a.z) * dz) / l2));
      const ex = a.x + dx * t - x, ez = a.z + dz * t - z, edge = Math.sqrt(ex * ex + ez * ez) - st.width / 2;
      if (edge >= extra) continue;
      let hit = null; for (let m = 0; m < out.length; m++) if (out[m].k === k) { hit = out[m]; break; }
      if (!hit) out.push({ k, edge, y: a.y + (b.y - a.y) * t });
      else if (edge < hit.edge) { hit.edge = edge; hit.y = a.y + (b.y - a.y) * t; }
    }
    return out;
  };
  const pads = makeGlasshousePads(config, proj, route, index);   // [glasshouse] (js/world/toolbox/structures/glasshouse.js)
  const grade = makeStreetGrade(config, { data, decoded: D, route, index, outbound, routeKindAt, onRouteBridge, routeDist });   // [street-kit] main-street cross-section
  // [osn-v5] scene "levelPads": [{ lat, lon, ring: [[east, north] m …], y?: m, padM?: m }] — the ground levelled under a hero's
  // outline (to y, else the mean of the ground under its corners) and eased back over padM, so a rigid kit piece stands on
  // level ground instead of sinking into the high side of a slope (the Schoeller gate stood 3.6 m into its hill). Not near the route's road.
  let padBase = false;
  const levelPads = (config.levelPads || []).map((spec) => {
    const o = proj.toLocal(spec.lat, spec.lon), ring = spec.ring.map(([e, n]) => ({ x: o.x + e, z: o.z - n }));
    let bx0 = Infinity, bx1 = -Infinity, bz0 = Infinity, bz1 = -Infinity;
    for (const q of ring) { bx0 = Math.min(bx0, q.x); bx1 = Math.max(bx1, q.x); bz0 = Math.min(bz0, q.z); bz1 = Math.max(bz1, q.z); }
    const padM = spec.padM ?? 8;
    return { ring, padM, y: spec.y ?? null, bb: [bx0 - padM, bx1 + padM, bz0 - padM, bz1 + padM] };
  });
  const padAt = (x, z) => {
    for (const P of levelPads) {
      if (!(x >= P.bb[0] && x <= P.bb[1] && z >= P.bb[2] && z <= P.bb[3])) continue;
      let inside = false, d = Infinity;
      for (let i = 0, j = P.ring.length - 1; i < P.ring.length; j = i++) {
        const a = P.ring[i], b = P.ring[j];
        if ((a.z > z) !== (b.z > z) && x < ((b.x - a.x) * (z - a.z)) / (b.z - a.z) + a.x) inside = !inside;
        const dx = b.x - a.x, dz = b.z - a.z, l2 = dx * dx + dz * dz || 1, t = Math.max(0, Math.min(1, ((x - a.x) * dx + (z - a.z) * dz) / l2));
        d = Math.min(d, Math.hypot(a.x + dx * t - x, a.z + dz * t - z));
      }
      if (inside) d = 0;
      if (d >= P.padM) continue;
      if (P.y == null) { padBase = true; try { P.y = P.ring.reduce((a, q) => a + heightAt(q.x, q.z), 0) / P.ring.length; } finally { padBase = false; } }
      const r = routeDist(x, z), w = (1 - smoothstep(0, P.padM, d)) * (r ? smoothstep(5, 9, r.d) : 1);
      return { y: P.y, w };
    }
    return null;
  };
  const heightAt = (x, z) => {
    let h = routeHeightAt(x, z);
    { const pad = pads?.at(x, z); if (pad) h += (pad.y - h) * pad.w; }   // [glasshouse] level under the glass, eased back outside
    if (levelPads.length && !padBase) { const pad = padAt(x, z); if (pad) h += (pad.y - h) * pad.w; }   // [osn-v5] level pads (scene levelPads)
    if (buildingStreets) return h;
    // Flat for 6.5 m past the carriageway (sidewalks reach 2.5 m; one more ground-mesh cell so the 6 m mesh
    // can't drag a hillside over it), easing back to the terrain by 18 m. Where streets overlap at different
    // heights (a ramp beside a street), follow the lowest, so none is buried.
    const flat = 6.5, around = streetsNear(x, z, 18).filter((o) => !streetIndex.streets[o.k].bridge);
    if (around.length) {
      let target = Infinity, edge = Infinity, ride = Infinity;
      for (const o of around) {
        edge = Math.min(edge, o.edge);
        if (o.edge < flat) target = Math.min(target, o.y - .1);
        if (o.edge < 2.5 && streetIndex.streets[o.k].rides) ride = Math.min(ride, o.y - .1);   // [road-align] rides
      }
      if (target === Infinity) target = around.reduce((a, b) => (a.edge < b.edge ? a : b)).y - .1;
      // the route's own road wins: no street grading under it, easing in beyond its shoulders — except under the
      // street the route rides on, which lies just under the road and is wider than it ([road-align] rides)
      const r = routeDist(x, z), byRoute = r ? smoothstep(ROAD_WIDTH / 2 + 2, 13, r.d) : 1;
      h += (target - h) * (1 - smoothstep(flat, 18, edge)) * byRoute;
      if (ride < Infinity) h += (ride - h) * (1 - byRoute);
      if (r && r.d < 9) h = Math.min(h, r.y - .5 + Math.max(0, r.d - 5) * .2);   // never over the route's own road
    }
    // [junctions] round a junction: just under its surface and corner sidewalks (but still never over the route's road)
    if (L._junctions) {
      const r = routeDist(x, z);
      const w = r ? smoothstep(ROAD_WIDTH / 2 + 1, ROAD_WIDTH / 2 + 7, r.d) : 1;   // (under the road and its shoulder: the road's bank)
      if (w > 0) h += (junctionGround(L._junctions, x, z, h) - h) * w;
      if (r && r.d < 9) h = Math.min(h, r.y - .5 + Math.max(0, r.d - 5) * .2);
    }
    if (grade) h = grade(x, z, h, routeDist(x, z));   // [street-kit] (after [junctions]: it fades out near other streets, so junctions keep their grading) sidewalk-level ground beside a kit zone's curbs
    // nor over a low ramp or viaduct deck (they're left out of the grading above, but one running close to the
    // ground beside the route would otherwise be buried by the bank the route's road raises)
    const own = routeDist(x, z);
    // [network] a trail on a ledge (the Jail Trail under the parkway): the ground's 6 m mesh must not reach over
    // the shoulders from the embankment beside it, so out to 14 m it stays under a gentle bank — where no
    // street lies (a street keeps its own grading)
    if (own && own.d < 14 && own.d >= 9 && routeKindAt(route.dist[outbound(own.i)]) === 'trail' && !streetsNear(x, z, 2).some((o) => o.y < own.y + 1)) {
      h = Math.min(h, own.y - .5 + (own.d - 5) * .12);
    }
    if (!own || own.d > 9) {   // (near the route's own road its bank wins: the ground mesh can't step that fast)
      for (const o of streetsNear(x, z, 1.5)) if (streetIndex.streets[o.k].bridge && h > o.y - .35) h = Math.min(h, o.y - .35);
    }
    // [6.1] and never over a street's own carriageway, sidewalk or path (away from the route's road, whose
    // bank wins there): the route's bank, a hillside or a junction's grading used to rise over a lower street beside
    // the route, and the grass covered its edge
    if (!own || own.d > 9) {   // (as decks: within 9 m the route's bank wins — the 6 m mesh couldn't follow a step there)
      for (const o of around) if (o.edge < (SIDEWALK_CLS(streetIndex.streets[o.k].cls) ? 2.6 : .4) && h > o.y - .12) h = o.y - .12;   // (around: no decks)
    }
    // [osn-g] scene groundMesh.pathsInBank: …and within it too, past the road's shoulder, for a path or sidewalk at about
    // the road's level or below: the route's bank slopes down to it instead of covering its edge (the lake paths beside
    // the Rubbenbruchsee loop, 0.5-1.4 m under the route's line). (The drape still leaves the bank's vertices alone: freed,
    // it dug them a metre under the bank 6 m from the road — course QC mesh-coarse)
    else if (pathsInBank && own.d > ROAD_WIDTH / 2 + 1.5) {
      for (const o of around) if (o.edge < (SIDEWALK_CLS(streetIndex.streets[o.k].cls) ? 2.6 : .4) && o.y > own.y - 3 && h > o.y - .12) h = o.y - .12;
    }
    // nor, after all that grading, near the water's level (the route's riverside trail around the Point presses
    // the ground to exactly the water's level)
    if (h > level - .6 && h < level + .35) h = h >= level - .1 ? level + .35 : level - .6;
    // [6.5] nor over a pond's water inside it (a street's grading reaching over its edge)
    // (and its basin kept under the water: a path's grading beside a small basin reached right across it)
    // and its bank's top over the water where no street or path runs along it (their grading may bring it down)
    { const pb = pondBanks.length ? pondBankAt(x, z) : null, pd = pondAt(x, z, pb ? POND_BANK_M : 1.6);   // ([osn-e] the bank reaches round the pond's ends too)
      const keep = (h) => !pd || pd.d < -1.6 ? h : pd.d > 0 ? Math.min(h, pd.p.level - .8 - Math.min(2, pd.d * .25)) : (!own || own.d > 9) && around.every((o) => o.edge > 3) ? Math.max(h, pd.p.level + .35) : h;
      // [osn-e] a sloped bank down from the route (scene pondBanks), and round the pond's ends up from its edge at the same
      // slope; eased back to the pond's own basin and bank away from the route (pb.w)
      if (pd && pb) { const k = keep(h), b = pd.d > 0 ? Math.max(Math.min(h, pb.y), pd.p.level - .8 - Math.min(2, pd.d * .25)) : Math.max(Math.min(h, Math.max(pb.y, pd.p.level + .35 - pd.d * pb.slope)), pd.p.level + .35); h = k + (b - k) * pb.w; }
      else h = keep(h); }
    return h;
  };
  // [road-align] how far the ground eases towards the route's road (a route that follows its own ground needs less)
  const bankM = config.roadAlign?.bankM ?? 60;
  // [osn-e] scene `pondBanks` [{fromM, toM, clearM, slope, why}]: along these stretches of the route (off its bridges) a pond
  // beside it has a sloped bank, not a basin cut at its mapped edge: level with the road's bank out to clearM from the
  // centre line, then down at `slope` (rise/run) to the water and into the basin. A river far below its banks (the Hase
  // by the Hase-Ufer-Weg, 4.4 m down, its water edge 4–5 m from the path's centre) was a cliff under the road's shoulder
  // that no ground mesh can draw. Off unless the scene lists stretches; returns {y: the bank's height, slope, w: its
  // weight, 1 out to reachM − 4 from the centre line (default 14), 0 at reachM}, or null
  const pondBanks = config.pondBanks || [];
  const pondBankAt = (x, z) => {
    if (!pondBanks.length) return null;
    const r = routeDist(x, z);
    if (!r) return null;
    const s = route.dist[r.i], b = pondBanks.find((q) => s >= q.fromM && s <= q.toM);
    if (!b || onRouteBridge(s)) return null;
    const reach = b.reachM ?? 14, w = 1 - smoothstep(reach - 4, reach, r.d);   // (out to reachM from the centre line: the route's side of the pond)
    return w > 0 ? { y: r.y - .5 - Math.max(0, r.d - (b.clearM ?? 4.6)) * (b.slope ?? 1.5), slope: b.slope ?? 1.5, w } : null;
  };
  const routeHeightAt = (x, z) => {
    let h = baseHeight(x, z);
    const road = index.nearest(x, z, 60);
    if (road) {
      const i = outbound(road.i), s = route.dist[i];
      const bridge = onRouteBridge(s, 6);
      if (!bridge) h += (roadEle(i, x, z) - .5 - h) * (1 - smoothstep(13, bankM, road.d));   // [road-align] bankM
      else {
        if (road.d < 14) h = Math.min(h, route.ele[i] - 2.5);   // keep the ground under a deck
        // a stretch of the route that passes under this deck (the North Shore Trail under the Clemente ramp)
        let under = null;
        for (const j of nearbyRoute(x, z)) {
          if (onRouteBridge(route.dist[j], 6)) continue;
          const dj = Math.hypot(index.xs[j] - x, index.zs[j] - z);
          if (dj < 20 && (!under || dj < under.d)) under = { j, d: dj };
        }
        if (under) h += (roadEle(under.j, x, z) - .5 - h) * (1 - smoothstep(13, 20, under.d));
      }
      // [6.5] a pond beside the route keeps its basin and bank through the route's bank (but never over its road)
      const pd = pondAt(x, z, POND_BANK_M);
      // [osn-e] (scene pondBanks: there the bank is shaped in heightAt; eased back to this beyond its reach)
      if (pd) { const h0 = h, pb = pondBankAt(x, z); h = pondGround(h, pd); if (!bridge && road.d < 9) h = Math.min(h, roadEle(i, x, z) - .5 + Math.max(0, road.d - 5) * .2); if (pb) h += (h0 - h) * pb.w; }
    }
    return h;
  };
  const bridgeAt = (x, z, margin = 0) => {
    const road = index.nearest(x, z, 30);
    if (!road || road.d > 26) return null;
    return onRouteBridge(route.dist[outbound(road.i)], margin) || null;
  };
  const waterLevelAt = (x, z) => { if (waterAt(x, z) > .5) return level; const pd = pondAt(x, z); return pd ? pd.p.level : -Infinity; };

  // A first landmark for the scenic camera: the first styled bridge on the route.
  const landmarks = [];
  const firstBridge = routeBridges.find((b) => b.style && b.style !== 'girder');
  if (firstBridge) {
    const s = (firstBridge.fromM + firstBridge.toM) / 2, i = Math.min(end - 6, Math.round(s / 10));
    const dx = index.xs[i + 5] - index.xs[i - 5], dz = index.zs[i + 5] - index.zs[i - 5], len = Math.hypot(dx, dz) || 1;
    landmarks.push({ name: firstBridge.name, x: index.xs[i], y: route.ele[i], z: index.zs[i], s, fx: dx / len, fz: dz / len, slope: 0, asset: null });
  }

  // Distance to the rivers (negative over the water) on the 24 m height grid, plus the ground height there:
  // what the weather's fog bank needs to lie on the rivers and reach up the valleys (the "river fog").
  let riverField = null;
  const rivers = () => riverField || drain(riversJob());
  function* riversJob() {   // ([F30] as a job: the start of an area built on the ride asks for it)
    if (riverField) return riverField;
    const B = T ? { x0: T.x0, z0: T.z0, x1: T.x1, z1: T.z1, step: 40 } : { x0: D.x0, z0: D.z0, x1: D.x1, z1: D.z1, step: (D.x1 - D.x0) / (D.nx - 1) };
    const nx = Math.round((B.x1 - B.x0) / B.step) + 1, nz = Math.round((B.z1 - B.z0) / B.step) + 1;
    const dx = (B.x1 - B.x0) / (nx - 1), dz = (B.z1 - B.z0) / (nz - 1), cell = (dx + dz) / 2, X0 = B.x0, Z0 = B.z0;
    const wet = new Uint8Array(nx * nz), far = 1e9;
    for (let j = 0; j < nz; j++) { for (let i = 0; i < nx; i++) wet[j * nx + i] = waterAt(X0 + i * dx, Z0 + j * dz) > .5 ? 1 : 0; if (due()) yield; }
    // two-pass chamfer distance, once to the water (for land) and once to the land (for water)
    const chamfer = (src) => {
      const d = new Float32Array(nx * nz);
      for (let k = 0; k < d.length; k++) d[k] = src[k] ? 0 : far;
      const a = cell, b = cell * Math.SQRT2;
      for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) {
        const k = j * nx + i; let v = d[k];
        if (i > 0) v = Math.min(v, d[k - 1] + a);
        if (j > 0) { v = Math.min(v, d[k - nx] + a); if (i > 0) v = Math.min(v, d[k - nx - 1] + b); if (i < nx - 1) v = Math.min(v, d[k - nx + 1] + b); }
        d[k] = v;
      }
      for (let j = nz - 1; j >= 0; j--) for (let i = nx - 1; i >= 0; i--) {
        const k = j * nx + i; let v = d[k];
        if (i < nx - 1) v = Math.min(v, d[k + 1] + a);
        if (j < nz - 1) { v = Math.min(v, d[k + nx] + a); if (i < nx - 1) v = Math.min(v, d[k + nx + 1] + b); if (i > 0) v = Math.min(v, d[k + nx - 1] + b); }
        d[k] = v;
      }
      return d;
    };
    const toWater = chamfer(wet); yield;
    const toLand = chamfer(wet.map((w) => 1 - w)); yield;
    const field = new Float32Array(nx * nz), ground = new Float32Array(nx * nz);
    for (let k = 0; k < field.length; k++) {
      field[k] = wet[k] ? -toLand[k] : toWater[k];
      ground[k] = baseHeight(X0 + (k % nx) * dx, Z0 + Math.floor(k / nx) * dz);
      if (k % nx === nx - 1 && due()) yield;
    }
    return (riverField = { nx, nz, x0: X0, z0: Z0, dx, dz, field, ground });
  }
  const riverDistance = (x, z) => {
    const R = rivers(), u = (x - R.x0) / R.dx, v = (z - R.z0) / R.dz;
    if (u < 0 || v < 0 || u > R.nx - 1 || v > R.nz - 1) return 1e4;
    const i = Math.min(R.nx - 2, Math.floor(u)), j = Math.min(R.nz - 2, Math.floor(v)), a = u - i, b = v - j, F = R.field, n = R.nx;
    return (F[j * n + i] * (1 - a) + F[j * n + i + 1] * a) * (1 - b) + (F[(j + 1) * n + i] * (1 - a) + F[(j + 1) * n + i + 1] * a) * b;
  };

  // [s4-section] yard trees in hillside neighbourhoods: scene `vegetation.yardTrees` = {kitDensity, boxes: [[s, w, n, e]…]}
  // (lat/lon; no boxes: every yard): the share of yard spots that take the shared kit's trees (in its grove patches);
  // the city keeps them clear of its buildings and adds its own light trees on a grid (city.js `_trees`).
  const YT = config.vegetation?.yardTrees, ytBoxes = (YT?.boxes || []).map(([s, w, n, e]) => {
    const a = proj.toLocal(s, w), b = proj.toLocal(n, e);
    return [Math.min(a.x, b.x), Math.max(a.x, b.x), Math.min(a.z, b.z), Math.max(a.z, b.z)];
  });
  const yardTree = (x, z) => !!YT && (!ytBoxes.length || ytBoxes.some((b) => x > b[0] && x < b[1] && z > b[2] && z < b[3]))
    && ((h) => h - Math.floor(h))(Math.sin(x * 4.1414 + z * 91.7171) * 24634.6345) < (YT.kitDensity ?? .5);
  // a scene may ask for finer ground (groundMesh.fineCells) along stretches of the route (groundMesh.fineRanges:
  // [{fromM, toM}]) where a road cut into a steep hillside carves a bank the 6 m mesh can't follow (a park road
  // spiralling round a hill): the 96 m ground patches within 30 m of the road there (stylized-terrain.js)
  const fineRanges = config.groundMesh?.fineCells ? config.groundMesh.fineRanges || [] : [];
  const fineCells = fineRanges.length ? (() => {
    const set = new Set();
    for (let i = 0; i < route.dist.length; i++) {
      const s = route.dist[i];
      if (!fineRanges.some((r) => s >= r.fromM && s <= r.toM)) continue;
      for (const dx of [-30, 30]) for (const dz of [-30, 30]) set.add(`${Math.floor((index.xs[i] + dx) / 96)},${Math.floor((index.zs[i] + dz) / 96)}`);
    }
    return set;
  })() : null;
  // [osn-v2b] scene `fields`: { list: [{ osm, crop, ring: [[lat, lon]…] }], why } — the map's farmland and meadows drawn
  // as fields in their autumn crop instead of the lawn colour of the land grid's "grass": the ground's colour inside each
  // ring (FIELD_COLORS) and no kit trees or shrubs in them (the fields' hedges and tree rows are the hero's, osnabrueck/
  // west.js, which reads fieldAt). No `fields`: nothing changes
  const fieldList = (config.fields?.list || []).map((f, k) => {
    const ring = f.ring.map(([la, lo]) => proj.toLocal(la, lo));
    let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
    for (const q of ring) { x0 = Math.min(x0, q.x); x1 = Math.max(x1, q.x); z0 = Math.min(z0, q.z); z1 = Math.max(z1, q.z); }
    return { ...f, k, ring, rowAngle: rowBearing(ring), bb: [x0, x1, z0, z1], tone: .93 + .14 * (((h) => h - Math.floor(h))(Math.sin((f.osm || k) * 1.731) * 43758.5)) };
  });
  const fieldAt = fieldList.length ? (x, z) => {
    for (const f of fieldList) {
      if (x < f.bb[0] || x > f.bb[1] || z < f.bb[2] || z > f.bb[3]) continue;
      let inside = false; const r = f.ring;
      for (let i = 0, j = r.length - 1; i < r.length; j = i++) if ((r[i].z > z) !== (r[j].z > z) && x < (r[j].x - r[i].x) * (z - r[i].z) / (r[j].z - r[i].z) + r[i].x) inside = !inside;
      if (inside) return f;
    }
    return null;
  } : null;
  // fields.meadows [{fromM, toM, reachM}]: the rest of the lawn ("grass" land) by the ride over those outbound metres
  // drawn as the open country's rough autumn grass (FIELD_COLORS.meadow), not a park's mown green
  const meadowRuns = config.fields?.meadows || [];
  const meadowReach = meadowRuns.length ? Math.max(...meadowRuns.map((m) => m.reachM || 300)) : 0;
  const meadowAt = meadowRuns.length ? (x, z) => {
    if (landCell(x, z) !== LAND.grass) return false;
    const r = broad.nearest(x, z, meadowReach);
    if (!r) return false;
    const s = route.dist[samples[r.i]];
    return meadowRuns.some((m) => s >= m.fromM && s <= m.toM && r.d <= (m.reachM || 300));
  } : () => false;
  // [osn-v2e] the fields as a raster for the ground's shader (surfaces.js BF_FIELDS): 1 m cells over the fields' box,
  // R the crop's code (FIELD_CODES; 0: not a field), G the rows' bearing (the long side of the field's smallest box:
  // a plough or a drill runs the long way; 0–255 → 0–π), B the distance in from the field's edge (0.1 m), A a hash of the way
  const fieldRaster = fieldAt ? () => {
    const C = 1, pad = 40;
    let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
    for (const f of fieldList) { x0 = Math.min(x0, f.bb[0]); x1 = Math.max(x1, f.bb[1]); z0 = Math.min(z0, f.bb[2]); z1 = Math.max(z1, f.bb[3]); }
    x0 = Math.floor(x0 - pad); z0 = Math.floor(z0 - pad);
    const w = Math.ceil((x1 + pad - x0) / C), h = Math.ceil((z1 + pad - z0) / C), px = new Uint8Array(w * h * 4);
    const fill = (f, code, hs) => {
      const r = f.ring;
      const g = Math.round(f.rowAngle / Math.PI * 255) & 255;
      const j0 = Math.max(0, Math.floor((f.bb[2] - z0) / C)), j1 = Math.min(h - 1, Math.ceil((f.bb[3] - z0) / C));
      for (let j = j0; j <= j1; j++) {
        const z = z0 + (j + .5) * C, xs = [];
        for (let i = 0, k = r.length - 1; i < r.length; k = i++) if ((r[i].z > z) !== (r[k].z > z)) xs.push(r[i].x + (r[k].x - r[i].x) * (z - r[i].z) / (r[k].z - r[i].z));
        xs.sort((a, b) => a - b);
        for (let n = 0; n + 1 < xs.length; n += 2) {
          for (let i = Math.max(0, Math.ceil((xs[n] - x0) / C - .5)); i < w && x0 + (i + .5) * C < xs[n + 1]; i++) {
            const o = (j * w + i) * 4; px[o] = code; px[o + 1] = g; px[o + 2] = 255; px[o + 3] = hs;
          }
        }
      }
    };
    fieldList.forEach((f) => fill(f, FIELD_CODES[f.crop] || 0, Math.floor((((h) => h - Math.floor(h))(Math.sin((f.osm || f.k) * 7.13) * 43758.5)) * 255)));
    // the distance in from each edge (to 25.5 m), on the cells of the field it borders
    for (const f of fieldList) {
      const r = f.ring;
      for (let i = 0, k = r.length - 1; i < r.length; k = i++) {
        const a = r[k], b = r[i], ex = b.x - a.x, ez = b.z - a.z, l2 = ex * ex + ez * ez || 1;
        const ia = Math.max(0, Math.floor((Math.min(a.x, b.x) - 26 - x0) / C)), ib = Math.min(w - 1, Math.ceil((Math.max(a.x, b.x) + 26 - x0) / C));
        const ja = Math.max(0, Math.floor((Math.min(a.z, b.z) - 26 - z0) / C)), jb = Math.min(h - 1, Math.ceil((Math.max(a.z, b.z) + 26 - z0) / C));
        for (let j = ja; j <= jb; j++) for (let ii = ia; ii <= ib; ii++) {
          const o = (j * w + ii) * 4; if (!px[o]) continue;
          const x = x0 + (ii + .5) * C, z = z0 + (j + .5) * C, t = Math.max(0, Math.min(1, ((x - a.x) * ex + (z - a.z) * ez) / l2));
          const d = Math.min(255, Math.round(Math.hypot(a.x + ex * t - x, a.z + ez * t - z) * 10));
          if (d < px[o + 2]) px[o + 2] = d;
        }
      }
    }
    // the rest of the open grass by the ride (fields.meadows): meadow, on a 6 m grid (no edge, no rows)
    // (the lawn, the yards' and the hills' cover, and the paved cells of the path's own line: no hard-edged patch of
    //  another ground at the path's verge)
    const openAt = (x, z) => {
      const c = landCell(x, z);
      if (c === LAND.water || c === LAND.pond || c === LAND.building || c === LAND.woods) return false;
      const r = broad.nearest(x, z, meadowReach);
      if (!r || ((c === LAND.paved || c === LAND.plaza || c === LAND.sand) && r.d > 14)) return false;
      const s = route.dist[samples[r.i]];
      return meadowRuns.some((m) => s >= m.fromM && s <= m.toM && r.d <= (m.reachM || 300));
    };
    if (meadowRuns.length) for (let j = 0; j < h; j += 6) for (let i = 0; i < w; i += 6) {
      if (!openAt(x0 + (i + 3) * C, z0 + (j + 3) * C)) continue;
      for (let jj = j; jj < Math.min(h, j + 6); jj++) for (let ii = i; ii < Math.min(w, i + 6); ii++) {
        const o = (jj * w + ii) * 4; if (px[o]) continue;
        px[o] = FIELD_CODES.rough; px[o + 2] = 0;
      }
    }
    return { data: px, w, h, x0, z0, cell: C };
  } : null;
  const fieldColor = fieldAt ? (x, z) => {
    const f = fieldAt(x, z) || (meadowAt(x, z) ? { crop: 'meadow', k: 99, tone: 1 } : null), base = f && FIELD_RGB[f.crop];
    if (!base) return null;
    const n = .94 + .12 * (((h) => h - Math.floor(h))(Math.sin(x * .0731 + z * .1173) * 24634.6) * .5 + .5 * Math.sin(x * .021 + z * .017 + f.k));
    return FIELD_HEX(base, f.tone * n);
  } : null;
  const L = {
    kind: 'city', city: true, data, decoded: D, level, wallAt, shoreWalls, outer: OW && { x0: T.x0, z0: T.z0, x1: T.x1, z1: T.z1, water: outerWater, mask: OW }, hasOcean: false, coastSide: 1,
    coast: [{ x: -1e5, z: 0 }, { x: -1e5, z: 1 }], coastX: () => -1e5, inlandAt: () => 1e4,
    lakes: [], waterIslands: [], creeks: [], creekAt: () => null, landmarks,
    sheltered: pads ? pads.sheltered : () => false,   // [glasshouse] under glass (no rain, no street lamps)
    heightAt, baseHeight, terrainAt, bridgeAt, waterLevelAt, landAt: landCell, waterAt, routeKindAt, routeBridges, broad,
    isWater: (x, z, height) => (waterAt(x, z) > .35 && height < level + .6) || (((pd) => !!pd && height < pd.p.level + .6)(pondAt(x, z))),
    ponds: D.ponds, pondAt,   // [6.5] (F131) hill water at its own level
    colorAt: fieldColor ? (x, z) => fieldColor(x, z) || LAND_COLORS[landCell(x, z)] || null : (x, z) => LAND_COLORS[landCell(x, z)] || null,
    ...(fieldAt ? { fieldAt, fields: fieldList, fieldRaster } : {}),   // [osn-v2b] scene fields; [osn-v2e] fieldRaster: the ground shader's
    /** Trees and shrubs from the shared kit grow only in parks, woods and the hills beyond. */
    canPlant: (x, z) => { if (fieldAt && fieldAt(x, z)) return false; const c = landCell(x, z); return c === LAND.woods || c === LAND.outside || (c === LAND.grass && ((x * 13 + z * 7) & 3) === 0) || (c === LAND.yards && yardTree(x, z)); },   // [s4-section] yards
    ...(fineCells ? { fineGroundAt: (x, z) => fineCells.has(`${Math.floor(x / 96)},${Math.floor(z / 96)}`) } : {}),
    routeDist, streetAt, streetsNear, groundClearPoints,   // [w2-align] groundClearPoints, groundDrapeFixed/Last
    // the route's bank and verge (not under its bridges and viaducts, 10 m in from their ends: the ground there is the streets' below)
    groundDrapeFixed: (x, z) => { const r = routeDist(x, z); return !!r && r.d < 20 && !onRouteBridge(route.dist[r.i], -10); },
    groundDrapeLast: (x, z) => streetsNear(x, z, 2.5).some((o) => !streetIndex.streets[o.k].bridge),   // on a street
    junctions: config.junctions || null,   // [junctions] scene key: real intersection geometry (js/world/toolbox/city/junctions.js)
    /** For the weather: fog lies on the rivers (at the water level) and reaches inland up the valleys. */
    fogBase: level, fogField: rivers, fogFieldJob: riversJob, fogInlandAt: riverDistance,   // ([F30] fogFieldJob: the same field, as a job)
    /**
     * The space the rider and the chase camera move through: over the route's road (and a little past its
     * edges), from just above the road surface to 4.1 m up. Nothing else may be drawn there.
     */
    inRouteTube: Object.assign((x, y, z) => {
      const r = routeDist(x, z);
      return !!r && r.d < ROAD_WIDTH / 2 + .6 && y > r.y + .18 && y < r.y + 4.1;
    }, {
      /** Could anything within `reach` of (x, z) be in the tube? (fast pre-check for big meshes) */
      near: (x, z, reach) => { const i = index.nearest(x, z, reach + ROAD_WIDTH / 2 + 12); return !!i; },
    }),
    /** On a street's carriageway or its sidewalks (paths: their width), for keeping scenery off them. */
    onStreet: (x, z, margin = 0) => { const st = streetAt(x, z, 2.6 + margin); return !!st && (st.st.cls !== 8 || st.edge < margin); },
  };
  // [s1-riverfront] promenade walls along the route (scene "riverfront"): the ground past them under the water
  // ([F30] the streets first, as a job: planning the promenades is what used to build them, on its first step)
  if (config.riverfront) { yield* streetIndexJob(); yield* riverfrontGroundJob(L, { route, index, config: config.riverfront, streets: () => (streetAt(0, 0), streetIndex.streets) }); }
  return L;
}

export const STREET_W = [15, 7.5, 13, 11, 9.5, 7.5, 9, 5, 3.4];   // street width by class (tools/build_city.py)
export const STREET_LIFT = .24;                                     // highest a street ribbon sits above its line
const SIDEWALK_CLS = (cls) => cls >= 2 && cls <= 6;   // [6.1] streets drawn with sidewalks (city.js), 2.5 m past the carriageway

/**
 * The city's streets as drawn: [{cls, bridge, oneway, layer, width, pts: [{x, y, z}]}]. Bridge decks keep their
 * built heights; everything else follows the ground. Where another street runs over or alongside the route
 * (the rest of a bridge's roadway, a ramp, the street the route rides on), it is kept just below the route's
 * own road, so it can never cover the road or the rider. Shared by the renderer and the course QC sweep.
 */
export function cityStreets(landscape, index, route) { return drain(cityStreetsJob(landscape, index, route)); }
/** cityStreets as a job ([F30]: js/world/toolbox/core/jobs.js): the same passes, pausing between streets when its slice is used up. */
export function* cityStreetsJob(landscape, index, route) {
  if (landscape._streets) return landscape._streets;
  const S = landscape.data.streets, D = landscape.decoded;
  const u8 = (t) => Uint8Array.from(atob(t), (c) => c.charCodeAt(0)).buffer;
  const starts = new Uint32Array(u8(S.starts)), xy = new Int16Array(u8(S.xy)), deck = new Uint16Array(u8(S.deck));
  const end = route.turnIdx || route.dist.length - 1;
  const streets = [], align = route.scene?.roadAlign;
  // a street point over or beside the route's road, near its height, is kept just below the road (pinned there)
  // [road-align] `along`: the street runs along the route there and the route's centre line lies inside its
  // carriageway — it is the street the route rides on (the other half of a mapped dual carriageway, or a way
  // mapped a few metres off), so it is pinned even when the ground left it lower: drawn 0.3–2 m below the road
  // and offset sideways, its outer half showed beside the road and z-fought the route's bank (McArdle, 12.1 km)
  const lower = (p, width, along = false) => {
    const r = index.nearest(p.x, p.z, width / 2 + ROAD_WIDTH / 2 + 2);
    if (!r || r.d > width / 2 + ROAD_WIDTH / 2 + 1.5) return false;
    const i = r.i > end ? Math.max(0, 2 * end - r.i) : r.i;
    // [road-align] the road's height interpolated along the route (the nearest 10 m sample's left steps of up to
    // 0.8 m in streets pinned along the route)
    const rd = align && landscape.routeDist?.(p.x, p.z), e = rd && Math.abs(rd.y - route.ele[i]) < 3 ? rd.y : route.ele[i];
    const low = along && r.d < width / 2 ? e - 2.5 : e - .18;
    if (p.y > e - 4 && p.y < e + 4 && p.y > low) { p.y = e - .12 - STREET_LIFT + .1; p.pin = true; if (along && r.d < width / 2) p.along = true; return true; }   // [road-align] pin
    return false;
  };
  // [road-align] is this street running along the route at point j (within ~20°)?
  const alongRoute = (pts, j) => {
    if (!align?.streets) return false;
    const a = pts[Math.max(0, j - 1)], b = pts[Math.min(pts.length - 1, j + 1)], r = index.nearest(pts[j].x, pts[j].z, 12);
    if (!r) return false;
    const i = Math.min(index.xs.length - 2, r.i), dx = index.xs[i + 1] - index.xs[i], dz = index.zs[i + 1] - index.zs[i];
    const sx = b.x - a.x, sz = b.z - a.z, l = Math.hypot(dx, dz) * Math.hypot(sx, sz);
    return l > 0 && Math.abs(dx * sx + dz * sz) / l > .94;
  };
  for (let k = 0; k < S.count; k++) {
    if (due()) yield;
    const cls = S.meta[k * 3], flags = S.meta[k * 3 + 1], layer = S.meta[k * 3 + 2] - 8;
    const bridge = !!(flags & 1), oneway = ((flags >> 1) & 3) - 1, width = STREET_W[cls], brick = !!(flags & 8);   // [finish] bit 3: brick or sett (OSM surface)
    const raw = [];
    for (let i = starts[k]; i < starts[k + 1]; i++) {
      const p = D.local(xy[i * 2], xy[i * 2 + 1]);
      p.y = bridge && deck[i] ? (S.deckBase ?? 150) + deck[i] / 10 : null;   // [osn-e] the city data's deck base (build_city.py deckBaseM)
      raw.push(p);
    }
    const pts = [raw[0]], step = bridge ? 6 : 7, nodeIdx = [0];
    let under = false;
    for (let j = 1; j < raw.length; j++) {
      const a = raw[j - 1], b = raw[j], n = Math.max(1, Math.ceil(Math.hypot(b.x - a.x, b.z - a.z) / step));
      for (let m = 1; m <= n; m++) { const f = m / n; pts.push({ x: a.x + (b.x - a.x) * f, z: a.z + (b.z - a.z) * f, y: a.y != null && b.y != null ? a.y + (b.y - a.y) * f : null }); }
      nodeIdx.push(pts.length - 1);   // [junctions]
    }
    for (let j = 0; j < pts.length; j++) {   // ([F30] a loop, not forEach: a long street may pause half way)
      const p = pts[j];
      if (p.y == null) p.y = landscape.heightAt(p.x, p.z);
      if (lower(p, width, !bridge && alongRoute(pts, j))) under = true;   // [road-align] along
      if ((j & 63) === 63 && due()) yield;
    }
    streets.push({ cls, bridge, oneway, layer, pts, width, ...(brick ? { brick } : {}), underRoute: under, rides: width > ROAD_WIDTH + 1 && pts.some((p) => p.along),   // [road-align] rides (wider than the road: sticks out)
      nodes: raw, nodeIdx });   // [junctions] OSM nodes → pts index
  }
  // [road-align] smooth, grade-limited street profiles with one height per junction (js/world/toolbox/core/road-align.js)
  if (align?.streets) {
    const nearRoute = (x, z) => { const r = index.nearest(x, z, 24); return r ? 1 - smoothstep(12, 22, r.d) : 0; };
    yield* alignStreetProfilesJob(streets, { ...align, ground: landscape.baseHeight, nearRoute, floor: landscape.level + .6 });
    for (const st of streets) { st.pts.forEach((p, j) => { if (lower(p, st.width, !st.bridge && alongRoute(st.pts, j))) st.underRoute = true; }); if (due()) yield; }
    yield* syncPinnedNodesJob(streets);
  }
  yield* liftOverPondsJob(streets, landscape);   // [6.5] no street, path or sidewalk at or under a pond's water
  landscape._streets = streets;
  // [junctions] real intersection geometry: street heights inside junctions, trims, the junction surfaces
  if (landscape.junctions) {
    yield* joinCrossingsJob(streets);   // [junctions] streets crossing at one level with no shared node: give them one
    yield* densifyAlongsideJob(streets);   // [junctions] (finer points where carriageways run side by side, for the trims below)
    yield* clearOverpassesJob(streets, { route, index, roadWidth: ROAD_WIDTH });   // [junctions] decks over the road clear the rider
    yield* landFreeDeckEndsJob(streets, { route, index, landscape });   // [w2-meets] a deck end that meets nothing lands on the ground
    yield* alignAlongRouteJob(streets, { route, index, landscape, roadWidth: ROAD_WIDTH });   // [junctions] streets alongside the road: flush with it
    yield* trimAtRouteJob(streets, { route, index, landscape, roadWidth: ROAD_WIDTH });   // [junctions] …or beside it at another level: kept off its shoulder
    yield* resolveOverlapsJob(streets, landscape);   // [junctions] [w2-meets] carriageways side by side or merging: drawn as their union (gores)
    // [osn-e] scene `junctions: {followLevelM, followPinStops}`: how far (m) a street end follows a moved street it joins
    // (default 1.2, road-meets.js), and the ease stopping at points pinned under the route's road
    const J = landscape.junctions, follow = { ...(J?.followLevelM ? { level: J.followLevelM } : {}), ...(J?.followPinStops ? { pinStops: true } : {}) };
    yield* followMovedNodesJob(streets, follow);   // [w2-meets] streets joining lifted decks and flush streets follow them before junctions are planned
    landscape._junctions = yield* planJunctionsJob(streets, { route, index, end, routeDist: landscape.routeDist, roadWidth: ROAD_WIDTH,
      onRouteBridge: (s, m) => landscape.routeBridges.some((b) => s > b.fromM - m && s < b.toM + m), liftOf: (k) => .1 + streetSlots(landscape, streets)[k] * .02 }, landscape.junctions);
    yield* keepUnderRoadJob(streets, { route, index, landscape, roadWidth: ROAD_WIDTH });   // [junctions] nothing over the road
    yield* followMovedNodesJob(streets, follow);   // [junctions] paths, side streets and decks meet the moved ones at their height
    yield* resolveOverlapsJob(streets, landscape, { final: true });   // [w2-meets] again: heights moved since (decks and their links)
    yield* keepUnderRoadJob(streets, { route, index, landscape, roadWidth: ROAD_WIDTH });   // [junctions] (and still nothing over the road)
    yield* hideCrossingsAtRouteJob(streets, { route, index, landscape, roadWidth: ROAD_WIDTH });   // [w2-meets] crossings at another level: under the road's bank
    yield* dropCutStubsJob(streets);   // [finish] stubs cut away at one end aren't drawn
    yield* junctionTopsJob(landscape._junctions, streets, landscape.routeDist, ROAD_WIDTH);   // [junctions] mouths at the streets' final heights
  }
  return streets;
}
