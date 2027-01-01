// What a rider would miss, found without a photo. [region toolbox, 18 Dec 2026]
//   node tools/polish/ride_check.mjs chalten [paine …] [--json out.json] [--brief] [--full]
//
// The faults that came back in nearly every round of the 16 polished routes, measured from the scene alone (a few seconds a route):
//   sights   the place's great sights (scene "sights"): how large, how clear and how long they stand in the rider's view, the land, houses and planted trees in between counted
//   air      how much of a thing 3 km off is left by fog, air and haze
//   light    a sky or sun so strongly orange, pink or violet that road, grass and walls take its colour
//   close    share of the ride with something of size beside the road (5-40 m out, at least a sixth of the picture's height), and the longest stretch without
//   chapters the longest stretch where nothing changes: the same things, the same openness, the same ground
//   paving   paved ground that runs far out from the road with nothing standing on it
//   loose    houses that stand alone in the grass along a town street: no wall, hedge, fence, paving or car between them and the road
// --full [toolbox review, 1 Jan 2027]: also, on every route and with no marker of its own: a street kit's and a road kit's things (by metre, by "xz" and by "ll"), old streets' houses (oldTown), the houses, farms and yards of "homes" where the game sets
//   them, terraceWalls, sculptedRock; and as something that changes, never as something of size: herds (herdSpots, herdRun, herdCrossing, stampede, cattleDrove) and groups of roadsidePeople. Without it these count only on the routes whose marker
//   stands in the lines below, so that older routes keep their numbers: a new route needs no marker. Not counted even so: street.every / fences / zones / cars (they depend on the avenue), cityBlocks infill, hillHomes (far lights).
// Every line is a fault with its metre. Judge it: a desert may be empty. Limits are set so that the polished routes pass and their old versions fail (see README).
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { unpackLevel } from '../../js/world/toolbox/landscape/sculpted-rock.js';
const R = new URL('../../', import.meta.url).href;
const { loadSceneSync } = await import(R + 'tools/qc_course.mjs'), { buildCatalogRoute } = await import(R + 'js/routes.js');
const { makeProjection, makeRouteIndex } = await import(R + 'js/world/geo.js'), { landscapeBuilder } = await import(R + 'js/world/toolbox/landscape/index.js');
const { planFootprints } = await import(R + 'js/world/toolbox/structures/footprints.js'), { placeAlongRoute } = await import(R + 'js/world/toolbox/roadside/route-place.js');
const { readTile } = await import(R + 'js/world/toolbox/landscape/dune-field.js'), { gunzipSync } = await import('node:zlib');
process.chdir(fileURLToPath(R));

export const LIMITS = { sightDeg: 7, sightClear: .5, sightShare: .06, sightPlaces: 3, air3km: .7, close: .35, closeGapM: 2000, chapterM: 3700, pavingM: 100, looseShare: .4, sunSat: .45, horizonSat: .4 };
const CAM = 2.6, HALF = 36, DEG = 180 / Math.PI;                     // (the camera's height over the road, half its view to the side)
const FILL = /fence|hedge|wall|rail|guard|lamp|post|pole|bollard|sign|crowd|gras|tuft|flower|lupin|stone$|rocka?$|paint|km\d|taiapa|_mur|valla|cerca|pirca|siepe|gjerde/i;

const kitCache = new Map();
/** A kit's models: height and footprint in metres. */
function kitParts(file) {
  if (kitCache.has(file)) return kitCache.get(file);
  const out = new Map();
  if (existsSync(file)) {
    const d = JSON.parse(readFileSync(file)), sc = d.positionScale || 1;
    for (const [n, a] of Object.entries(d.assets || {})) {
      if (Array.isArray(a) && a[0]?.q) {      // [hellsgate treatment] (a street kit packs its points as steps, x then y then z)
        const L = a[0], b = Buffer.from(L.q, 'base64'), q = new Int16Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)), M = [0, 1, 2].map((k) => { let v = 0, lo = 1e9, hi = -1e9; for (let i = 0; i < L.n; i++) { v += q[k * L.n + i]; lo = Math.min(lo, v); hi = Math.max(hi, v); } return [lo / L.s, hi / L.s]; });
        out.set(n, { h: M[1][1], w: Math.max(M[0][1] - M[0][0], M[2][1] - M[2][0]) }); continue;
      }
      if (typeof a?.position !== 'string' || /-(lod\d?|glow)$/.test(n)) continue;
      const b = Buffer.from(a.position, 'base64'), p = d.positionScale ? new Int16Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)) : new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length));
      let x0 = 1e9, x1 = -1e9, y1 = -1e9, z0 = 1e9, z1 = -1e9;
      for (let i = 0; i < p.length; i += 3) { x0 = Math.min(x0, p[i]); x1 = Math.max(x1, p[i]); y1 = Math.max(y1, p[i + 1]); z0 = Math.min(z0, p[i + 2]); z1 = Math.max(z1, p[i + 2]); }
      out.set(n, { h: y1 / sc, w: Math.max(x1 - x0, z1 - z0) / sc });
    }
  }
  kitCache.set(file, out); return out;
}
/** (--full) The same for every street kit, also those that keep their points whole ("p"). */
const sizeCache = new Map();
function kitSizes(file) {
  if (!sizeCache.has(file)) { const out = new Map(kitParts(file)); if (existsSync(file)) for (const [n, a] of Object.entries(JSON.parse(readFileSync(file)).assets || {})) { const L = Array.isArray(a) ? a[0] : null; if (!L?.p || out.has(n)) continue; const b = Buffer.from(L.p, 'base64'), lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (let i = 0; i < L.n * 4; i++) { const k = i % 4; if (k > 2) continue; const v = b.readInt16LE(i * 2) / L.s; lo[k] = Math.min(lo[k], v); hi[k] = Math.max(hi[k], v); } out.set(n, { h: hi[1], w: Math.max(hi[0] - lo[0], hi[2] - lo[2]) }); } sizeCache.set(file, out); }
  return sizeCache.get(file);
}
let town = null;
/** (--full) the game's own plans of old streets and of homes: once, before rideCheck(id, { full: true }) */
export async function loadFull() { town ||= { ...(await import(R + 'js/world/toolbox/city/old-town.js')), ...(await import(R + 'js/world/toolbox/city/homes.js')), M: (await import(R + 'js/world/toolbox/city/home-models.js')).HOME_MODELS }; }
const hsl = (h) => { const [r, g, b] = [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255), mx = Math.max(r, g, b), mn = Math.min(r, g, b); const hue = mx === mn ? 0 : mx === r ? ((g - b) / (mx - mn) * 60 + 360) % 360 : mx === g ? 120 + (b - r) / (mx - mn) * 60 : 240 + (r - g) / (mx - mn) * 60; return { hue, sat: mx ? (mx - mn) / mx : 0, val: mx }; };

/** (--full) What the lines with a marker leave out, set down where the game puts it. T grows; the map's houses give way to those that stand in their place. */
function everything({ scene, route, index, proj, L, S, P, T, F }) {
  const line = (m) => { let a = 0, b = P.length - 1; while (b - a > 1) { const c = (a + b) >> 1; if (P[c][3] <= m) a = c; else b = c; } const p = P[a], q = P[b], f = Math.max(0, Math.min(1, (m - p[3]) / ((q[3] - p[3]) || 1))), l = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1; return { x: p[0] + (q[0] - p[0]) * f, y: p[2] + (q[2] - p[2]) * f, z: p[1] + (q[1] - p[1]) * f, fx: (q[0] - p[0]) / l, fz: (q[1] - p[1]) / l }; };
  const beside = (m, side, lat) => { const f = line(m), l = side === 'left' ? -lat : lat; return { x: f.x - f.fz * l, z: f.z + f.fx * l, road: f.y }; }, last = P[P.length - 1][3];
  // street kits and road kits. (over: it hangs over the road: of size, yet no sight hides behind it)
  for (const C of [scene.street, scene.roadKit]) if (C?.items) {
    const K = new Map(); for (const f of [C.kit || 'models/nippon/tokyo-street.json', ...(C.kits || [])]) for (const [n, v] of kitSizes(f)) K.set(n, v);
    for (const q of C.items) { const k = K.get(q.asset), c = q.ll ? proj.toLocal(...q.ll) : q.xz ? { x: q.xz[0], z: q.xz[1] } : q.atM != null && q.atM <= last && (q.lat != null || C === scene.roadKit) ? beside(q.atM, q.side, q.lat ?? 8) : null; if (!k || !c || q.beyondM) continue; const z = q.scale || 1;
      T.push({ x: c.x, z: c.z, h: k.h * z, w: k.w * z, n: q.asset, y: q.y ?? L.heightAt(c.x, c.z) + (q.up || 0), r: k.w * z / 2, fill: FILL.test(q.asset), over: !!index.nearest(c.x, c.z, 2.5) }); }
  }
  // old streets, then the homes, each in place of the map's houses there, as js/world/stylized-terrain.js does it
  const placed = placeAlongRoute(scene.place || [], route, index, (a, b) => proj.toLocal(a, b), scene.andenes?.widthM ?? 1.8), frameAt = (s) => L.frameAt?.(s) ?? line(s), had = F?.buildings || []; let left = had;
  if (scene.oldTown) {
    const O = scene.oldTown, K = new Map(); for (const f of [O.kit || 'models/town/town-it.json'].flat()) for (const [name, a] of Object.entries(JSON.parse(readFileSync(f)).assets)) K.set(name, { name, w: a.w, h: a.h, rare: a.rare, things: a.things });
    const plan = town.planOldTown({ ...O, things: false, weeds: false, strings: [] }, { frameAt, index, dist: route.dist, K: { get: (n) => K.get(n), houses: [...K.values()].filter((a) => a.w > 0) }, solid: [...placed.filter((q) => q.clearM >= 9 && !q.overRoad).map((q) => ({ x: q.x, z: q.z, r: Math.min(14, q.clearM * .6) })), ...(O.open || []).map(([la, lo, r]) => ({ ...proj.toLocal(la, lo), r }))] });
    left = left.filter((b) => !plan.clear(b)); for (const h of plan.houses) T.push({ x: h.x - h.nx * 4, z: h.z - h.nz * 4, h: K.get(h.asset).h * h.sy, w: h.L, n: 'house', y: h.y, r: 4, house: true });
  }
  if (scene.homes) {
    const plan = town.planHomes(scene.homes, { frameAt, index, dist: route.dist, heightAt: (x, z) => L.heightAt(x, z), buildings: left, config: scene, solid: placed.filter((q) => q.clearM >= 3).map((q) => ({ x: q.x, z: q.z, r: q.clearM * .7 })) }); left = plan.keep;
    for (const h of plan.houses) { const a = town.M[h.asset]; T.push({ x: h.x - h.fx * h.d / 2, z: h.z - h.fz * h.d / 2, h: a.h * h.sy, w: h.w, n: 'house', y: h.y, r: Math.hypot(h.w, h.d) * .4, house: true }); }
    for (const q of plan.things) { const a = town.M[q.asset]; if (!/huella/.test(q.asset)) T.push({ x: q.x, z: q.z, h: a.h, w: a.w, n: q.asset, y: q.y, r: Math.min(a.w, a.d) / 2, fill: true }); }
  }
  if (left !== had) { const stay = new Set(left.map((b) => `${b.x},${b.z}`)), gone = new Set(had.filter((b) => !stay.has(`${b.x},${b.z}`)).map((b) => `${b.x},${b.z}`)); for (let i = T.length - 1; i >= 0; i--) if (T[i].map && gone.has(`${T[i].x},${T[i].z}`)) T.splice(i, 1); }
  // animals and people: something that changes, too low to be something of size
  const live = (m, side, lat, n, h) => { if (!(m >= 0 && m <= last)) return; const c = beside(m, side, lat); T.push({ x: c.x, z: c.z, h, w: 0, n, y: L.heightAt(c.x, c.z), r: 1 }); }, kind = (q) => `herd ${[q.kind].flat()[0]}`, mean = (v) => ([v].flat().reduce((a, b) => a + b, 0) / [v].flat().length), run = (q, n) => { for (let m = q.fromM; m <= q.toM; m += 50) live(m, q.side, mean(q.lat ?? 8), n, 1); };
  for (const q of scene.herdSpots || []) live(q.atM, q.side, mean(q.lat), kind(q), 1); for (const q of scene.herdCrossing || []) live(q.atM, q.from, mean(q.fromLat ?? 12), kind(q), 1);
  for (const q of [...(scene.herdRun || []), ...(scene.stampede || []), ...(scene.cattleDrove || [])]) run(q, kind(q)); for (const q of scene.roadsidePeople || []) if ((q.count ?? 1) >= 5) live(q.atM, q.side, mean(q.lat ?? 6), 'people', 1);
}

export function rideCheck(id, { full = false } = {}) {
  if (full && !town) throw new Error('rideCheck: await loadFull() first');
  const item = JSON.parse(readFileSync('routes/parks/index.json')).find((r) => r.id === id); if (!item) throw new Error(`no route ${id}`);
  const scene = loadSceneSync(`routes/scenes/${item.scene?.replace?.(/^.*\/|\.json$/g, '') || id}.json`), route = buildCatalogRoute(readFileSync(item.file, 'utf8'), item); route.scene = scene;
  const mid = (a) => (a.reduce((m, v) => Math.min(m, v), 1e9) + a.reduce((m, v) => Math.max(m, v), -1e9)) / 2;
  const proj = makeProjection(mid([...route.lat]), mid([...route.lon])), index = makeRouteIndex(route, proj), L = landscapeBuilder(scene)(scene, proj, index, route), end = route.turnS || route.total;
  const parts = new Map(); for (const f of [scene.assets, ...(scene.extraAssets || []), ...(scene.kits || [])].flat()) if (typeof f === 'string') for (const [n, v] of kitParts(f)) parts.set(n, v);
  const P = []; for (let i = 0; i < index.xs.length && route.dist[i] <= end + 1; i++) P.push([index.xs[i], index.zs[i], route.ele[i], route.dist[i]]);
  const S = []; let j = 1;
  for (let m = 0; m < end - 20; m += 50) { while (j < P.length - 1 && P[j][3] < m) j++; const a = P[j - 1], b = P[j], f = (m - a[3]) / ((b[3] - a[3]) || 1), q = P[Math.min(P.length - 1, j + 2)], l = Math.hypot(q[0] - a[0], q[1] - a[1]) || 1; S.push({ m, x: a[0] + (b[0] - a[0]) * f, z: a[1] + (b[1] - a[1]) * f, y: a[2] + (b[2] - a[2]) * f, fx: (q[0] - a[0]) / l, fz: (q[1] - a[1]) / l }); }
  // everything that stands: placed models and map houses, in cells of 200 m
  const used = {}; for (const q of scene.place || []) used[q.asset] = (used[q.asset] || 0) + 1;
  const T = [];
  for (const q of placeAlongRoute(scene.place || [], route, index, (a, b) => proj.toLocal(a, b), scene.andenes?.widthM ?? 1.8)) { const k = parts.get(q.asset) || { h: 3, w: 3 }, s = q.scale || 1; T.push({ x: q.x, z: q.z, h: k.h * s, w: k.w * s, n: q.asset, y: q.yAbs ?? L.heightAt(q.x, q.z), r: k.w * s / 2, fill: used[q.asset] > 60 || FILL.test(q.asset) }); }
  const F = scene.buildings || scene.placesFile ? planFootprints(scene, proj, index) : null;
  for (const b of F?.buildings || []) T.push({ x: b.x, z: b.z, h: b.h ?? b.height ?? 6, w: b.r * 1.6, n: 'house', y: L.heightAt(b.x, b.z), r: b.r * .8, house: true, map: true });
  for (const q of scene.rockCuts || []) for (const s of S) if (s.m >= q.fromM && s.m < q.toM) { const k = q.side === 'left' ? 1 : -1, h = L.heightAt(s.x - s.fz * -k * 15, s.z + s.fx * -k * 15) - s.y; if (h > 2.5) T.push({ x: s.x - s.fz * -k * 9, z: s.z + s.fx * -k * 9, h: Math.min(h, q.maxM ?? 9), w: 30, n: 'rockcut', y: s.y, r: 1 }); }      // [trollstigen treatment] (walls of rock the road is cut into)
  if (scene.ledgeRock) { const q = scene.ledgeRock; for (const s of S) if (q.spans.some(([a, b]) => s.m >= a && s.m <= b)) for (const k of [-1, 1]) { const x = s.x - s.fz * k * 12, z = s.z + s.fx * k * 12, h = L.heightAt(x, z) - s.y, max = Math.max(q.maxM ?? 13, ...(q.tall || []).filter(([a, b]) => s.m >= a && s.m <= b).map((t) => t[2])); if (h > 3) T.push({ x: s.x - s.fz * k * 6, z: s.z + s.fx * k * 6, h: Math.min(h, max), w: 30, n: max > 16 ? 'ledge wall high' : 'ledge wall', y: s.y, r: 1 }); } for (const f of scene.ledgeFalls || []) { const s = S.find((s) => s.m >= f.atM); if (s) T.push({ x: s.x, z: s.z, h: f.highM ?? 12, w: f.wideM ?? 5, n: 'fall', y: s.y, r: 1 }); } }      // [deathroad treatment] (the rock a ledge is hewn into, the water on it)
  // [hellsgate treatment] cliffs and towers of columnar rock (columnRock), and what a street kit puts beside the road by the metre (roadKit)
  for (const w of scene.columnRock?.walls || []) for (const [la, lo, h] of w.line) if (h > 3) { const q = proj.toLocal(la, lo); T.push({ x: q.x, z: q.z, h, w: 12, n: 'rockwall', y: L.heightAt(q.x, q.z), r: 6 }); }
  for (const t of scene.columnRock?.towers || []) { const q = proj.toLocal(...t.at); T.push({ x: q.x, z: q.z, h: t.highM, w: t.wideM, n: 'rocktower', y: L.heightAt(q.x, q.z), r: t.wideM * .35 }); }
  for (const v of scene.groundSteam?.vents || []) if (v.lat < 60) { const s = S[Math.min(S.length - 1, Math.round(v.atM / 50))], l = v.side === 'left' ? -v.lat : v.lat; T.push({ x: s.x - s.fz * l, z: s.z + s.fx * l, h: v.highM * .7, w: v.wideM, n: 'steam', y: s.y, r: 1 }); }
  if (scene.grandTrees) { const G = scene.grandTrees, put = (m, r, h, w, n) => { const s = S[Math.min(S.length - 1, Math.max(0, Math.round(m / 50)))]; T.push({ x: s.x + s.fx * (m - s.m) - s.fz * r, z: s.z + s.fz * (m - s.m) + s.fx * r, h, w, n, y: s.y, r: w / 2 }); }; for (const [m, r, kind, k = 1] of G.trees || []) put(m, r, 45 * k, 2.5 * k, kind); for (const b of G.boles || []) put(b.atM, b.right || 0, 60, (b.r || 4) * 2, 'bole ' + (b.kind || '')); }      // [giants treatment] (trees set one by one along the road: grand-trees.js)
  // [timanfaya treatment] a wall of frozen lava, a tuff cliff, the inside of a lava tube, vines in their pits
  for (const z of scene.lavaSea?.zones || []) if (z.wallM[1] > 1.8) for (const s of S) if (s.m >= z.fromM && s.m < z.toM) for (const k of z.side === 'left' ? [-1] : z.side === 'right' ? [1] : [-1, 1]) T.push({ x: s.x - s.fz * k * 8, z: s.z + s.fx * k * 8, h: (z.wallM[0] + z.wallM[1]) / 2 + 1, w: 30, n: 'lava wall', y: s.y, r: 1 });
  for (const q of [...(scene.shoreRock?.walls || []), ...(scene.lavaTube ? [{ ...scene.lavaTube, maxM: 8 }] : [])]) for (const s of S) if (s.m >= q.fromM && s.m < q.toM) T.push({ x: s.x - s.fz * 9, z: s.z + s.fx * 9, h: q.maxM ?? 30, w: 30, n: q.lake ? 'lava tube' : 'tuff wall', y: s.y, r: 1 });
  for (const q of scene.hornitos || []) { const s = S[Math.min(S.length - 1, Math.round(q.atM / 50))], k = q.side === 'left' ? -1 : 1; T.push({ x: s.x - s.fz * k * q.lat, z: s.z + s.fx * k * q.lat, h: q.highM, w: q.wideM, n: 'hornito', y: s.y, r: q.wideM / 2 }); }
  for (const q of scene.winePits?.fields || []) for (const s of S) if (s.m >= q.fromM && s.m < q.toM) { const k = q.side === 'left' ? -1 : 1; T.push({ x: s.x - s.fz * k * 11, z: s.z + s.fx * k * 11, h: 1, w: 5, n: 'wine pit', y: s.y, r: 1, fill: true }); }
  // [crownrange treatment] cuttings and tors out of a packed file (sculptedRock), cut into pieces of 30 m, on a road with a muster (cattleDrove abreast)
  const mob = scene.cattleDrove?.some((q) => q.abreast) || !!(scene.seaPods && scene.sculptedRock);      /* (or on a sea road with orcas: atlantic, second round) */ if ((mob || full) && scene.sculptedRock) { const raw = gunzipSync(readFileSync(scene.sculptedRock.file)), n = raw.readUInt32LE(0), J = JSON.parse(raw.subarray(4, 4 + n)), body = new Uint8Array(raw.subarray(4 + n)); for (const r of J.rocks) { const o = proj.toLocal(...r.at), { pos } = unpackLevel(r.levels.findLast((q) => q.v), body, J.scale), C = new Map(); for (let i = 0; i < pos.length; i += 3) { const x = o.x + pos[i], y = r.y + pos[i + 1], z = o.z + pos[i + 2], g = L.heightAt(x, z), k = `${Math.floor(x / 30)},${Math.floor(z / 30)}`, c = C.get(k) || { x: 0, z: 0, n: 0, up: 0, top: -1e9 }; c.x += x; c.z += z; c.n++; c.up = Math.max(c.up, y - g); c.top = Math.max(c.top, y); C.set(k, c); } for (const c of C.values()) if (c.up > 2.5) T.push({ x: c.x / c.n, z: c.z / c.n, h: c.up, w: 24, n: /tor/.test(r.name) ? 'tor' : 'schist', y: scene.seaPods ? c.top - c.up /* over the edge of a cliff the ground is not where its middle is */ : L.heightAt(c.x / c.n, c.z / c.n), r: 1 }); } }
  if (!full && (scene.zipLine /* jebeljais */ || scene.columnRock || scene.grandTrees || scene.lavaSea || scene.terraceDance || scene.sculptedRock?.overLand || scene.iceBreaks || scene.runGroups || scene.phantomShip || scene.fanRun || mob || scene.duneField || scene.mailCoach) && scene.roadKit?.kit) { const K = kitParts(scene.roadKit.kit); for (const q of scene.roadKit.items || []) { const k = K.get(q.asset), s = S[Math.min(S.length - 1, Math.round(q.atM / 50))]; if (!k || !s || !(q.lat > 2)) continue; const l = q.side === 'left' ? -q.lat : q.lat, x = s.x + s.fx * (q.atM - s.m) - s.fz * l, z = s.z + s.fz * (q.atM - s.m) + s.fx * l; T.push({ x, z, h: k.h * (q.scale || 1), w: k.w * (q.scale || 1), n: q.asset, y: L.heightAt(x, z), r: k.w / 2, fill: FILL.test(q.asset) }); } }
  // [tremola treatment] the walls under the legs of a stack of bends, for whoever rides past on another leg (terraceWalls)
  if (scene.mailCoach || full) for (const w of scene.terraceWalls || []) for (const s of S) if (s.m >= w.fromM && s.m <= w.toM && !w.gaps?.some(([a, b]) => s.m > a && s.m < b)) { const k = w.side === 'left' ? -1 : 1, x = s.x - s.fz * k * 6.4, z = s.z + s.fx * k * 6.4, y = L.heightAt(x, z), h = s.y - y; if (h > 3) T.push({ x, z, h: Math.min(h, w.maxM ?? 9), w: 30, n: 'terrace wall', y, r: 1, leg: s.m }); }
  // [roubaix treatment] a kit's things set down on the map (roadKit.items with "ll"): houses, barns, stands
  if (!full && !scene.zipLine && !scene.columnRock && !scene.grandTrees && !scene.terraceDance && !scene.iceBreaks && !scene.runGroups && !scene.phantomShip && scene.roadKit?.items?.some((q) => q.ll)) { const K = new Map(); for (const f of [scene.roadKit.kit, ...(scene.roadKit.kits || [])]) if (typeof f === 'string') for (const [n, v] of kitParts(f)) K.set(n, v); for (const q of scene.roadKit.items) { const k = q.ll && K.get(q.asset); if (!k) continue; const p = proj.toLocal(...q.ll), z = q.scale || 1; T.push({ x: p.x, z: p.z, h: k.h * z, w: k.w * z, n: q.asset, y: q.y ?? L.heightAt(p.x, p.z), r: k.w * z / 2, fill: FILL.test(q.asset) }); } }
  if (full) everything({ scene, route, index, proj, L, S, P, T, F });
  if (scene.fanRun) for (const c of scene.cliffFaces || []) { const p = proj.toLocal(...c.from), q = proj.toLocal(...c.to), n = Math.max(1, Math.round(Math.hypot(q.x - p.x, q.z - p.z) / 40)); for (let i = 0; i <= n; i++) T.push({ x: p.x + (q.x - p.x) * i / n, z: p.z + (q.z - p.z) * i / n, h: c.high - c.low, w: 40, n: 'cliff', y: c.low, r: 4 }); }      // [alpedhuez treatment] (the pale walls of a gorge, right beside the road)
  for (const b of scene.bridges || []) { const s = S.find((s) => s.m >= b.fromM); if (s) T.push({ x: s.x + s.fz * 5, z: s.z - s.fx * 5, h: 4, w: 10, n: 'bridge', y: s.y, r: 1 }); }
  // (planted rows count as one tree every 24 m; the map's woods are not known here: a forest road reads emptier than it is)
  for (const r of scene.treeRows || []) for (const sd of r.sides === 'left' ? [-1] : r.sides === 'right' ? [1] : [-1, 1]) for (let m = r.fromM; m < r.toM; m += Math.max(24, r.everyM || 10)) { const s = S[Math.min(S.length - 1, Math.round(m / 50))]; if (s && r.lateralM) T.push({ x: s.x + s.fx * (m - s.m) - s.fz * r.lateralM * sd, z: s.z + s.fz * (m - s.m) + s.fx * r.lateralM * sd, h: 6.5 * (r.scale || 1), w: 4, n: 'tree', y: s.y, r: 1.5 }); }
  const cell = new Map(), key = (x, z) => `${Math.floor(x / 200)},${Math.floor(z / 200)}`; for (const t of T) { const k = key(t.x, t.z); cell.get(k)?.push(t) ?? cell.set(k, [t]); }
  const about = (s) => { const o = []; for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) o.push(...(cell.get(key(s.x + a * 200, s.z + b * 200)) || [])); return o; };
  const out = [], bad = (check, m, text) => out.push({ check, m: Math.round(m), text }), N = {};

  // air and light
  const at = scene.atmosphere || {}, hz = scene.vista?.haze || {}, near = at.fogNearM ?? 2300, far = at.fogFarRealM && !scene.farLand ? at.fogFarRealM : at.fogFarM ?? 16500;
  const clear = (d) => (1 - Math.min(1, Math.max(0, (d - near) / (far - near)))) * Math.exp(-(at.airDensity ?? 1e-4) * (at.air ?? 1) * d) * (1 - (hz.strength ?? 0) * (1 - Math.exp(-d / (hz.rangeM ?? 7000))));
  N.air3km = clear(3000); if (N.air3km < LIMITS.air3km) bad('air', 0, `only ${Math.round(N.air3km * 100)} % of a thing 3 km off is left by fog, air and haze (airDensity, vista.haze.strength, fogNearM)`);
  const tn = scene.lighting?.tune || {}, warm = (h) => h < 48 || h > 265;
  for (const [k, lim] of [['sun', LIMITS.sunSat], ['horizon', LIMITS.horizonSat], ['hemiSky', .28]]) if (/^#\w{6}$/.test(tn[k] || '')) { const c = hsl(tn[k]); N[k] = c.sat; if (warm(c.hue) && c.sat > lim) bad('light', 0, `lighting.tune.${k} ${tn[k]} is strongly coloured: it tints road, grass and walls`); }

  // a home-made banner of three stripes that is some country's flag
  const name3 = (h) => { const c = hsl(h); return c.val < .22 ? 'k' : c.sat < .18 ? (c.val > .7 ? 'w' : 'k') : (c.hue < 18 || c.hue > 340) ? (c.sat > .55 ? 'r' : 'p') : c.hue < 48 ? (c.sat > .5 && c.hue < 34 ? 'o' : 'y') : c.hue < 70 ? 'y' : c.hue < 170 ? 'g' : 'b'; };
  const NATIONS = { 'h rwg': 'Hungary', 'h rwb': 'the Netherlands', 'h wbr': 'Russia', 'h kry': 'Germany', 'h wgr': 'Bulgaria', 'h ygr': 'Lithuania', 'h rwr': 'Austria', 'h ryr': 'Spain', 'h yry': 'Spain', 'h oro': 'Spain', 'h bkw': 'Estonia', 'h gwr': 'a flag of green, white and red', 'h gwb': 'Sierra Leone', 'v gwr': 'Italy', 'v bwr': 'France', 'v gwo': 'Ireland', 'v kyr': 'Belgium', 'v byr': 'Romania', 'v rwr': 'Peru' };
  for (const f of new Set((scene.raceDay?.flags || []).filter((x) => Array.isArray(x) && x.length === 4).map((x) => JSON.stringify(x)))) { const q = JSON.parse(f), of = NATIONS[`${q[0]} ${q.slice(1).map(name3).join('')}`]; if (of && !String(scene.region).includes(of)) bad('flags', 0, `the fans' banner ${q.slice(1).join(' ')} reads as the flag of ${of}`); }

  const near2 = (x, z) => { const o = []; for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) o.push(...(cell.get(key(x + a * 200, z + b * 200)) || [])); return o; };
  // the great sights
  N.sights = [];
  for (const g of scene.sights || []) {
    const [gx, gz] = (({ x, z }) => [x, z])(proj.toLocal(g.lat, g.lon)), foot = g.footM ?? (g.topM != null ? -1e5 : L.heightAt(gx, gz)), own = g.asset ? (scene.place || []).filter((q) => q.asset === g.asset).map((q) => { const t = T.find((t) => t.n === q.asset); return t && t.y + t.h; }).filter((v) => v != null) : [], top = own.length ? Math.max(...own) : g.topM ?? foot + (g.heightM || 10), seen = [];
    let best = { deg: 0 };
    for (const s of S) {
      const dx = gx - s.x, dz = gz - s.z, d = Math.hypot(dx, dz), side = Math.acos(Math.max(-1, Math.min(1, (dx * s.fx + dz * s.fz) / d))) * DEG; if (side > HALF) continue;
      const eye = s.y + CAM; let lo = -9; for (let t = .02; t < .97; t += d > 4000 ? .02 : .04) { const q = t * d; if (q < 25) continue; if (d - q < (g.wideM || 20) * .5) break; lo = Math.max(lo, (L.heightAt(s.x + dx * t, s.z + dz * t) - eye) / q); }
      // (houses, placed models and planted rows between: what stands across the line to the sight, within 700 m)
      for (let q = 0; q < Math.min(700, d - (g.wideM || 20) * .5); q += 150) for (const t of near2(s.x + dx / d * q, s.z + dz / d * q)) {
        const u = (t.x - s.x) * dx / d + (t.z - s.z) * dz / d, v = Math.abs((t.x - s.x) * dz / d - (t.z - s.z) * dx / d); if (u < 8 || u > d - (g.wideM || 20) * .6 || v > Math.max(2, t.r) || t.fill || t.over) continue; lo = Math.max(lo, (t.y + t.h - eye) / u);
      }
      const a = Math.atan((top - eye) / d), b = Math.max(-.12, Math.atan(Math.max(lo, (foot - eye) / d))), deg = (a - b) * DEG, wide = 2 * Math.atan((g.wideM || 20) / 2 / d) * DEG;
      if (deg <= 0) continue; const size = Math.max(deg, Math.min(wide, deg * 4) * .45), c = clear(d);
      if (c >= LIMITS.sightClear && size > best.deg) best = { deg: size, m: s.m, d }; if (c >= LIMITS.sightClear && size >= (g.minDeg || LIMITS.sightDeg) * .6) seen.push(s.m);
    }
    const places = seen.filter((m, i) => !i || m - seen[i - 1] > 400).length, share = seen.length / S.length; N.sights.push({ name: g.name, best: +best.deg.toFixed(1), m: best.m, share: +share.toFixed(3), places });
    if (best.deg < (g.minDeg || LIMITS.sightDeg)) bad('sights', best.m || 0, `${g.name}: at most ${best.deg.toFixed(1)}° of the picture (wanted ${g.minDeg || LIMITS.sightDeg}°)${best.deg ? '' : ': never in view ahead, hidden or in haze'}`);
    else if (share < (g.share || LIMITS.sightShare) && places < LIMITS.sightPlaces) bad('sights', best.m, `${g.name}: in view for only ${(share * 100).toFixed(1)} % of the ride, in ${places} place(s)`);
  }

  // [merzouga treatment] dunes that are a field of their own over the land (landscape/dune-field.js)
  const DU = scene.duneField && (() => { const D = gunzipSync(readFileSync(scene.duneField.file)), n = D.readUInt32LE(0), J = JSON.parse(D.subarray(4, 4 + n)), body = new Uint8Array(D.subarray(4 + n)), O = proj.toLocal(...J.at), Q = J.tiles.map((t) => ({ x: O.x + t[0], z: O.z + t[1], c: t[2], s: J.n * t[2], ...readTile(J, t, body) })); return (x, z) => { const q = Q.find((q) => x >= q.x && z >= q.z && x < q.x + q.s && z < q.z + q.s); if (!q) return -1e9; const k = (Math.floor((z - q.z) / q.c) + 1) * q.w + Math.floor((x - q.x) / q.c) + 1; return q.hole[k] ? -1e9 : q.h[k]; }; })();
  // things of size beside the road, and chapters
  let gap = 0, worst = [0, 0], n = 0; const sig = [];
  for (const s of S) {
    const A = about(s); let hit = false; const kinds = new Set();
    for (const t of A) { const dx = t.x - s.x, dz = t.z - s.z, f = dx * s.fx + dz * s.fz, l = Math.abs(dx * s.fz - dz * s.fx) - t.r * .6, d = Math.hypot(dx, dz); if (f < -10 || d > 110 || Math.abs(t.leg - s.m) < 120) continue; if (l < 42 && !t.fill && Math.max(t.h, t.w * .35) / Math.max(12, d) > .16) hit = true; if (d < 70 && !t.fill) kinds.add(t.house ? 'house' : t.n.replace(/\d|[a-d]$/g, '')); }
    { const w = scene.mountainRoad?.snowWalls, i = w ? Math.round((s.m - w.fromM) / w.stepM) : -1, h = i < 0 ? 0 : Math.max(w.left[i] || 0, w.right[i] || 0) / 10; if (h > 2) hit = true; if (h > .4) kinds.add(h > 5 ? 'snow to the sky' : h > 2 ? 'snow overhead' : 'snowbank'); }      // (roadside/snow-walls.js: two metres of it five metres off is more than a sixth of the picture)
    if (DU) for (const o of [-105, -80, -60, -40, -28, 28, 40, 60, 80, 105]) { const h = DU(s.x + s.fz * o, s.z - s.fx * o) - s.y; if (h > 3) kinds.add('dune'); if (h > 15) kinds.add('great dune'); if (h / Math.hypot(o, 12) > .16 && Math.abs(o) <= 60) hit = true; }
    if (scene.sandWall && s.m > scene.sandWall.fromM - 300 && s.m < scene.sandWall.toM) { hit = true; kinds.add('wall of sand'); }
    const e = (o) => Math.max(L.heightAt(s.x + s.fz * o, s.z - s.fx * o), DU ? DU(s.x + s.fz * o, s.z - s.fx * o) : -1e9) - s.y, side = (v) => (v > 5 ? 'up' : v < -5 ? 'down' : 'flat'), win = (scene.viewLanes || []).some((w) => s.m >= w.fromM && s.m <= w.toM) ? 'open' : '';
    const band = (scene.vegetation?.zones?.bands || []).findIndex((b) => s.y <= (b.maxM ?? 1e9)), chap = (scene.vegetation?.chapters || []).findIndex((c) => s.m >= c.fromM && s.m < c.toM) + ((scene.ledgeRock?.chapters || []).filter((c) => s.m >= c[0]).length) / 100;
    sig.push([...kinds].sort().join('+') + `|${side(e(25))}|${side(e(-25))}|${win}|${band}|${chap}`);
    if (process.env.GAPS) (globalThis.GAPS_ ||= []).push([s.m, hit, [...kinds].join('+')]); if (hit) { n++; gap = 0; } else { gap += 50; if (gap > worst[0]) worst = [gap, s.m - gap + 50]; }
  }
  N.close = n / S.length; N.closeGapM = worst[0];
  if (N.close < LIMITS.close) bad('close', worst[1], `something of size beside the road on only ${Math.round(N.close * 100)} % of the ride`); if (worst[0] > LIMITS.closeGapM) bad('close', worst[1], `${(worst[0] / 1000).toFixed(1)} km with nothing of size within 40 m`);
  let best = [0, 0], a = 0; const diff = (u, v) => { const p = u.split('|'), q = v.split('|'); return p.reduce((c, w, i) => c + (w !== q[i] ? (i ? 1 : 2) : 0), 0); };
  for (let i = 1; i <= sig.length; i++) { let d = 0; for (let k = Math.max(a, i - 6); k < Math.min(i + 6, sig.length); k++) d += i < sig.length && diff(sig[a], sig[k]) >= 2 ? 1 : 0; if (i === sig.length || d >= 7) { if (i - a > best[0]) best = [i - a, a]; a = i; } }
  N.chapterM = best[0] * 50; if (N.chapterM > LIMITS.chapterM) bad('chapters', S[best[1]].m, `${(N.chapterM / 1000).toFixed(1)} km where nothing changes`);

  // paving with nothing on it, and houses alone in the grass
  const pave = (m) => (scene.paving || []).reduce((r, p) => (p.toM - p.fromM < 3000 && m >= p.fromM && m < p.toM ? Math.max(r, p.reachM || 0) : r), 0), rows = [...(scene.treeRows || []), ...(scene.frontRow?.zones || [])], inRow = (m) => rows.some((r) => m >= (r.fromM ?? 0) && m < (r.toM ?? 1e9) && (r.lateralM ?? 0) < 22);
  const andenes = (m) => (scene.andenes?.zones || (scene.andenes ? [[scene.andenes.fromM ?? 0, scene.andenes.toM ?? 1e9]] : [])).some(([u, v]) => m >= u && m < v); let run = 0, void_ = [];
  let street = 0, loose = 0, at0 = null;
  for (const s of S) {
    const A = about(s).map((t) => ({ t, f: (t.x - s.x) * s.fx + (t.z - s.z) * s.fz, l: (t.x - s.x) * s.fz - (t.z - s.z) * s.fx })).filter((q) => Math.abs(q.f) < 26), reach = pave(s.m);
    for (const sd of [1, -1]) {
      const near = A.filter((q) => q.l * sd > 0).map((q) => ({ ...q, e: Math.abs(q.l) - q.t.r })), front = near.filter((q) => q.t.house || q.t.h > 4).reduce((v, q) => Math.min(v, q.e), 99);
      if (reach > 12 && front > 15 && !near.some((q) => q.e > 3.5 && q.e < 15) && !inRow(s.m)) void_.push(s.m);
      if (near.some((q) => q.t.house && q.e < 24) && near.filter((q) => q.t.house && q.e < 60).length >= 1) { street++; if (front > 7 && reach < 5 && !andenes(s.m) && !near.some((q) => q.e > 2.8 && q.e < front - .5) && !inRow(s.m)) { loose++; at0 ??= s.m; } }
    }
  }
  N.pavingM = void_.length * 25; if (N.pavingM > LIMITS.pavingM) bad('paving', void_[0], `about ${N.pavingM} m of wide paving with nothing on it (at ${[...new Set(void_)].slice(0, 6).join(', ')})`);
  N.loose = street ? loose / street : 0; if (street > 12 && N.loose > LIMITS.looseShare) bad('loose', at0, `${Math.round(N.loose * 100)} % of the houses by the road stand alone in the grass: walls, hedges, yards`);
  return { id, km: +(end / 1000).toFixed(1), faults: out, numbers: N };
}

if (process.argv[1] && fileURLToPath(import.meta.url) === (await import('node:path')).resolve(process.env.PWD || '.', process.argv[1]) || /ride_check\.mjs$/.test(process.argv[1] || '')) {
  const a = process.argv.slice(2), k = a.indexOf('--json'), file = k >= 0 ? a.splice(k, 2)[1] : null, brief = a.includes('--brief'), full = a.includes('--full'); if (full) await loadFull(); const ids = a.filter((x) => !x.startsWith('--')), all = [];
  for (const id of ids) {
    const r = rideCheck(id, { full }); all.push(r); const f = (v) => (typeof v === 'number' ? +v.toFixed(2) : v);
    console.log(`${id}${full ? ' (full)' : ''}: ${r.km} km, ${r.faults.length} fault(s) · ` + Object.entries(r.numbers).filter(([n]) => n !== 'sights').map(([n, v]) => `${n} ${f(v)}`).join(' · '));
    if (!brief) { for (const s of r.numbers.sights) console.log(`   sight ${s.name}: ${s.best}° at ${s.m ?? '-'} m, ${Math.round(s.share * 100)} % of the ride, ${s.places} place(s)`); for (const q of r.faults) console.log(`   ${q.check.padEnd(8)} ${String(q.m).padStart(6)}  ${q.text}`); }
  }
  if (file) writeFileSync(file, JSON.stringify(all));
}
if (globalThis.GAPS_) { let r = [], a = null; for (const [m, h, k] of GAPS_) { if (a && a[2] === h) a[1] = m; else r.push(a = [m, m, h]); } console.log(r.map((q) => `${q[0]}-${q[1]}${q[2] ? '#' : '.'}`).join(' ')); }
