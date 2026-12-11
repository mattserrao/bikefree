// The soundscape's sources for the maps and scenes other than Long Valley (11 Dec 2026, the maps port: the reviews' sound
// items, /tmp/mapreview) — what each one sounds like comes from its data: a graph map's profile.soundscape, a route scene's
// `sound` block, plus what the map or scene already has (barns and land cover on a graph map; herds, waterfalls, town
// boards, the race-day crowd, sea stacks in a scene). The mixer loop and the synthesis: core/soundscape.js.
//
//   profile.soundscape / scene.sound = {
//     rules: { cowbells, arrivalBells, desertCalls, wind, birds }     (core/soundscape.js Soundscape)
//     base:  { woods, open, desert, town }                            the land everywhere (a scene has no land cover)
//     sources: [ { kind, at: [lat, lon] | line: [[lat, lon], …] (step m) | atM (side ±1, lateralM) | fromM, toM (step),
//                  r, gain, f, count } ]
//   }
//   buildGraphSources(grid, { cfg, local, json, edges })        → its source count (cfg.roads: traffic along the edges of those kinds)
//   buildSceneSources(grid, { cfg, scene, local, frameAt, total, coast }) → its source count
//   graphSampler(host)  → (x, z, area, herd): the graph map's land round the rider and its barns' herds
import { resample, fall } from '../core/soundscape.js';

const TAU = Math.PI * 2;
const BARN = new Set([13, 21, 22]), FARMHOUSE = 20;
const WOODS = new Set([2, 30, 31]), PASTURE = new Set([11, 28, 29]), FIELD = new Set([1, 10, 12, 20, 24, 32]), TOWN = new Set([0, 4, 6, 8]);
// the land sampled round the rider: the spot, 8 at 50 m, 8 at 110 m
const RING = [[0, 0], ...[50, 110].flatMap((r) => [0, 1, 2, 3, 4, 5, 6, 7].map((k) => [Math.cos(k * TAU / 8 + r) * r, Math.sin(k * TAU / 8 + r) * r]))];
const hashN = (n) => { const s = Math.sin(n * 12.9898 + 78.233) * 43758.5453; return s - Math.floor(s); };

/** The kinds' default reach (m) and gain. */
export const KIND_R = { bell: 1600, ding: 260, traffic: 220, crowd: 160, pa: 260, falls: 420, sluice: 160, lap: 70, surf: 320, fountain: 45, cafe: 90,
  gulls: 450, sealions: 420, whales: 1400, ducks: 120, horn: 1500, train: 700, busker: 70, birds: 200, ravens: 500, coyotes: 1200,
  cows: 300, cowbells: 320, cattle: 350, sheep: 280, goats: 260, farm: 350, cicadas: 200, vines: 150, woods: 400, open: 400, desert: 800, town: 250, windy: 500 };

/** One data source into the grid: at a point, along a line, or (a scene) at a route metre or along a stretch of it. */
export function addSource(grid, s, { local, frameAt = null, total = Infinity }) {
  const r = s.r ?? KIND_R[s.kind] ?? 200, gain = s.gain ?? 1, extra = {};
  if (s.f != null) extra.f = s.f;
  if (s.count != null) extra.count = s.count;
  let n = 0;
  const put = (q) => { if (grid.add(s.kind, q.x, q.z, r, gain, extra)) n++; };
  const routeAt = (m) => {
    const p = frameAt(Math.max(0, Math.min(total - 1, m))), side = s.side ?? 1, lat = s.lateralM ?? 0;
    return { x: p.x - p.fz * side * lat, z: p.z + p.fx * side * lat };
  };
  if (s.at) put(local(s.at[0], s.at[1]));
  else if (s.line?.length) for (const q of resample(s.line.map(([a, o]) => local(a, o)), s.step ?? Math.max(20, r * .4))) put(q);
  else if (frameAt && s.fromM != null) { const step = s.step ?? Math.max(20, r * .4); for (let m = s.fromM; m <= (s.toM ?? s.fromM); m += step) put(routeAt(m)); }
  else if (frameAt && s.atM != null) put(routeAt(s.atM));
  return n;
}

/** A graph map's sources: its profile.soundscape's, the churches among its landmarks (a bell each). */
export function buildGraphSources(grid, { cfg = {}, local, json = {}, edges = [] }) {
  let n = 0;
  for (const s of cfg.sources || []) n += addSource(grid, s, { local });
  // a city's traffic along its arterials (cfg.roads: { kinds, step, r, gain }), in the map's own frame
  if (cfg.roads) {
    const kinds = new Set(cfg.roads.kinds || ['primary', 'secondary']), step = cfg.roads.step ?? 120, r = cfg.roads.r ?? KIND_R.traffic, gain = cfg.roads.gain ?? .8;
    for (const e of edges) {
      if (!kinds.has(e.kind)) continue;
      const P = []; for (let i = 0; i < e.x.length; i++) P.push({ x: e.x[i], z: e.z[i] });
      for (const q of resample(P, step)) if (grid.add('traffic', q.x, q.z, r, gain)) n++;
    }
  }
  // the inclines' cars: a bell at each station now and then (PGH's Monongahela and Duquesne)
  if (cfg.inclines !== false) for (const inc of json.inclines || []) for (const p of [inc.path[0], inc.path[inc.path.length - 1]]) { const q = local(p[0], p[1]); if (grid.add('ding', q.x, q.z, KIND_R.ding, .8, { f: 1180 })) n++; }
  if (cfg.churches !== false) {
    const bells = [];
    for (const l of json.landmarks || []) {
      if (!l.center || !/church|chapel|cathedral|basilica|abbey|meeting ?house/i.test(`${l.label || ''} ${l.model || ''}`)) continue;
      const q = local(l.center[0], l.center[1]); if (bells.some((b) => Math.hypot(b.x - q.x, b.z - q.z) < 300)) continue;
      bells.push(q); if (grid.add('bell', q.x, q.z, KIND_R.bell, .85, { f: 262 + 110 * hashN(bells.length) })) n++;
    }
  }
  return n;
}

/** A route scene's sources: its `sound` block's and what its blocks already say is there. */
export function buildSceneSources(grid, { cfg = {}, scene = {}, local, frameAt, total, coast = null }) {
  let n = 0;
  // a coast road: the surf along the shore off its ocean side (coast(m): the shore's point there, or null), gulls
  if (coast && cfg.auto !== false) for (let m = 0, k = 0; m < total; m += 200, k++) {
    const q = coast(m); if (!q) continue;
    if (grid.add('surf', q.x, q.z, 360, 1)) n++;
    if (k % 6 === 0 && grid.add('gulls', q.x, q.z, 600, .7)) n++;
  }
  const at = { local, frameAt, total };
  const add = (s) => { n += addSource(grid, s, at); };
  const auto = cfg.auto !== false;
  if (auto && frameAt) {
    const L = scene.life || {};
    for (const h of L.cows || []) add({ kind: 'cowbells', atM: h.atM, side: h.side ?? 1, lateralM: h.lateralM || 0, r: (h.radiusM || 300) + 200, gain: Math.min(1, .45 + (h.count || 6) / 16) });
    for (const h of L.sheep || []) add({ kind: 'sheep', atM: h.atM, side: h.side ?? 1, lateralM: h.lateralM || 0, r: (h.radiusM || 300) + 150, gain: Math.min(1, .4 + (h.count || 8) / 30) });
    for (const h of L.goats || []) add({ kind: 'goats', atM: h.atM, side: h.side ?? 1, lateralM: h.lateralM || 0, r: (h.radiusM || 300) + 100, gain: .6 });
    for (const c of L.cattle || []) if (c.lat != null) add({ kind: 'cattle', at: [c.lat, c.lon], r: (c.radiusM || 400) + 250, gain: Math.min(1, .4 + (c.count || 10) / 40) });
    for (const m of L.moments || []) if (m.kind === 'cow') add({ kind: 'cowbells', atM: m.atM, r: 200, gain: .7 });
    // waterfalls: their roar (on the road, or by their lat/lon)
    for (const f of scene.mountainRoad?.waterfalls || []) {
      const big = Math.min(1, .45 + (f.heightM || f.downM || 30) / 200);
      if (f.lat != null) add({ kind: 'falls', at: [f.lat, f.lon], r: 300 + (f.downM || f.heightM || 60), gain: big });
      else if (f.fromM != null) add({ kind: 'falls', atM: (f.fromM + (f.toM ?? f.fromM)) / 2, r: f.overRoad ? 260 : 200, gain: f.overRoad ? 1 : big });
    }
    for (const s of scene.streams || []) add({ kind: 'sluice', fromM: s.fromM, toM: s.toM, step: 120, r: 160, gain: .7 });
    // the towns on their boards: a church bell, a little town murmur
    const towns = new Map();
    for (const b of scene.boards || []) if (b.kind === 'town' && b.title && !towns.has(b.title)) towns.set(b.title, b.atM);
    for (const b of scene.boards || []) if (b.kind === 'townEnd' && towns.has(b.title)) towns.set(b.title, (towns.get(b.title) + b.atM) / 2);
    let k = 0;
    for (const [title, m] of towns) { k++; add({ kind: 'bell', atM: m, r: 1300, gain: .8, f: 262 + 160 * hashN(k * 7.3) }); add({ kind: 'town', atM: m, r: 260, gain: .6 }); }
    // race day and event day: the crowd where it stands (louder where it's thick), the loudspeaker at a start or finish
    for (const c of [...(scene.raceDay?.crowd || []), ...(scene.eventDay?.crowd || [])]) {
      if (!(c.perM > .1)) continue;
      const g = Math.min(1, c.perM * 1.4 * (c.rows || 1) / 2);
      add({ kind: 'crowd', fromM: c.fromM, toM: c.toM, step: 60, r: 140 + 40 * (c.rows || 1), gain: g });
      if (c.perM >= 1 || c.cheer >= .8) add({ kind: 'pa', atM: (c.fromM + c.toM) / 2, r: 320, gain: .9 });
    }
    if (scene.raceDay?.finishM != null) add({ kind: 'pa', atM: scene.raceDay.finishM, r: 600, gain: 1 });
    // the coast: surf and gulls under the sea stacks, the lighthouses
    // (the stacks stand off the ocean side: the road frame's right, roadside/details.js)
    for (const s of scene.seaStacks || []) { const o = (s.offshoreM || 60) + 120; add({ kind: 'surf', atM: s.atM, side: 1, lateralM: o, r: 450, gain: 1 }); add({ kind: 'gulls', atM: s.atM, side: 1, lateralM: o, r: 550, gain: .8 }); add({ kind: 'sealions', atM: s.atM, side: 1, lateralM: o, r: 380, gain: .6 }); }
    // the cols: the wind louder over the top
    for (const b of scene.boards || []) if (b.kind === 'col') add({ kind: 'windy', atM: b.atM, r: 900, gain: .9 });
    for (const l of scene.life?.lighthouses || []) add({ kind: 'gulls', at: [l.lat, l.lon], r: 600, gain: .7 });
  }
  for (const s of cfg.sources || []) add(s);
  return n;
}

/** The graph map's land round (x, z) — woods, pasture, fields, town (fractions), the desert — and the barns near by: their
 *  herds (graph-city.js _animals keeps cattle mostly near the barns, a flock or goats on some farms; horses — silent). */
export function graphSampler(host) {
  return (x, z, area, herd) => {
    const w = host.world || null, C = w?.city;
    area.woods = area.pasture = area.field = area.town = 0;
    if (C?.land && C.landAt) {
      for (const [ox, oz] of RING) { const c = C.landAt(x + ox, z + oz); if (WOODS.has(c)) area.woods++; else if (PASTURE.has(c)) area.pasture++; else if (FIELD.has(c)) area.field++; else if (TOWN.has(c)) area.town++; }
      area.woods /= RING.length; area.pasture /= RING.length; area.field /= RING.length; area.town /= RING.length;
    }
    area.desert = w?.desertAt?.(x, z, 0, false) ? 1 : 0;
    for (const k in herd) herd[k].l = 0;
    const chunks = host.buildingChunks; if (!chunks) return;
    const ti = Math.floor(x / 400), tj = Math.floor(z / 400), graze = .25 + .75 * Math.min(1, area.pasture * 1.6);
    for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) for (const o of chunks.get(`${ti + a},${tj + b}`) || []) {
      if (o.hidden || !(BARN.has(o.kind) || o.kind === FARMHOUSE)) continue;
      const d = Math.hypot(o.cx - x, o.cz - z);
      const f = fall(d, 350); if (f > herd.farm.l) Object.assign(herd.farm, { l: f, x: o.cx, z: o.cz });
      if (!BARN.has(o.kind)) continue;
      const h = o.kind === 22 ? 0 : hashN(Math.round(o.cx * 3.1 + o.cz * 1.7)), kind = h < .55 ? 'cows' : h < .7 ? 'sheep' : h < .8 ? 'goats' : null;
      if (!kind) continue;
      const l = fall(d, 500) * graze; if (l > herd[kind].l) Object.assign(herd[kind], { l, x: o.cx, z: o.cz });
    }
  };
}

/** A sampler for a scene: its `base` land everywhere (no land cover to read). */
export const baseSampler = (base = {}) => (x, z, area) => { area.woods = base.woods || 0; area.pasture = base.pasture || 0; area.field = base.open || base.field || 0; area.town = base.town || 0; area.desert = base.desert || 0; };
