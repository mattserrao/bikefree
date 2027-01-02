// What a line runs through, kilometre by kilometre: road type, structures, buildings and the kind of settlement, land cover, and what the toolbox has for each.
// The compiler's dressing reads it, and the benchmark reports it (tools/compiler/benchmark.mjs).
import { matchRoad, crossings } from './osm.js';
import { KINDS, LC_NAMES } from './places.js';
import { chooseRegion, biomeOf } from './region.js';

const UNPAVED = /^(gravel|fine_gravel|compacted|unpaved|pebblestone)$/, DIRT = /^(dirt|ground|earth|sand|mud|grass|soil)$/, SETT = /^(sett|cobblestone|unhewn_cobblestone|paving_stones)$/, PATH = /^(cycleway|path|footway|pedestrian|bridleway)$/;
/** One sample's road → 'paved' | 'gravel' | 'dirt' | 'sett' | 'cyclepath' | 'dual' | 'unknown' */
export function roadKind(t) {
  if (!t) return 'unknown';
  if (PATH.test(t.highway)) return 'cyclepath';
  if (UNPAVED.test(t.surface || '') || (t.highway === 'track' && !/asphalt|paved|concrete/.test(t.surface || '') && !DIRT.test(t.surface || ''))) return 'gravel';
  if (DIRT.test(t.surface || '')) return 'dirt';
  if (SETT.test(t.surface || '')) return 'sett';
  if (t.junction !== 'roundabout' && ((t.oneway === 'yes' && /^(motorway|trunk|primary|secondary)$/.test(t.highway)) || +t.lanes >= 4 || t.dual_carriageway === 'yes')) return 'dual';
  return 'paved';
}
/** What the toolbox can build of each thing a kilometre may need: 3 its own part, 1 a plain stand-in, 0 nothing. `parts` names what stage 4 added. */
export function toolboxHas(parts = {}) {
  return { road: { paved: 3, sett: 3, unknown: 3, gravel: 3, dirt: 3, cyclepath: parts.bikePath ? 3 : 0, dual: parts.median ? 3 : 0 },
    structure: { bridge: 3, tunnel: 3, underpass: parts.underpass ? 3 : 0, levelCrossing: parts.levelCrossing ? 3 : 0 },
    settlement: { none: 3, houses: 3, farmstead: 3, village: 3, town: 1, suburb: parts.suburb ? 3 : 0, edge: parts.edge ? 3 : 0, industrial: parts.edge ? 3 : 0 },
    land: { wetland: parts.wetland ? 3 : 0 } };
}
const LEVEL = ['nothing', 'floor', 'family', 'own'], mode = (c) => Object.entries(c).sort((a, b) => b[1] - a[1])[0]?.[0];

/**
 * survey(line, F, P, { eleAt(i), table, parts }) → { km: [...], totals }
 * A kilometre: { fromM, eleM, road, surface, highway, bridgeM, tunnelM, roundabouts, crossings: [kind…], buildings, kinds: { house: n … }, settlement, cover: { meadow: share … },
 *   other: { wetland: share … }, empty: share of cells the map leaves empty, region: row id, house: level of the house set, needs: [what the toolbox lacks], level }
 */
export function survey(line, F, P, { eleAt = () => 0, table, parts = {} } = {}) {
  const tags = matchRoad(line, F.roads), n = line.length, nkm = Math.max(1, Math.ceil((n - 1) / 100)), has = toolboxHas(parts), L = P.landcover, lc = L.h, other = P.extra.other, names = P.extra.otherNames, off = P.extra.offCells;
  const K = Array.from({ length: nkm }, (_, k) => ({ fromM: k * 1000, road: {}, highway: {}, surface: {}, bridgeM: 0, tunnelM: 0, roundabouts: 0, crossings: [], buildings: 0, kinds: {}, cover: {}, other: {}, cells: 0, emptyCells: 0, near: { cells: 0 }, ele: 0, samples: 0 }));
  const at = (s) => K[Math.min(nkm - 1, Math.floor(s / 1000))];
  let round = false;
  tags.forEach((t, i) => {
    const k = at(i * 10); k.samples++; k.ele += eleAt(i);
    const r = roadKind(t); k.road[r] = (k.road[r] || 0) + 1; if (t) { k.highway[t.highway] = (k.highway[t.highway] || 0) + 1; k.surface[t.surface || '(not said)'] = (k.surface[t.surface || '(not said)'] || 0) + 1; }
    if (t?.bridge && t.bridge !== 'no') k.bridgeM += 10; if (t?.tunnel && t.tunnel !== 'no') k.tunnelM += 10;
    const rb = t?.junction === 'roundabout'; if (rb && !round) k.roundabouts++; round = rb;
  });
  // what crosses the ride: water and rails under a bridge of ours, rails on the level, roads and rails passing over us
  const over = F.roads.filter((r) => r.tags.bridge && r.tags.bridge !== 'no').concat(F.lines.filter((l) => l.tags.railway && l.tags.bridge && l.tags.bridge !== 'no'));
  const lvl = F.points.filter((p) => p.tags.railway === 'level_crossing');
  const marks = [], mark = (c, kind) => { at(c.s).crossings.push(kind); marks.push({ s: Math.round(c.s), kind, deg: c.deg || 0, tags: c.tags }); };
  for (const c of crossings(line, F.lines.filter((l) => /^(river|canal|stream)$/.test(l.tags.waterway || '') || l.tags.railway))) {
    const i = Math.min(n - 1, Math.round(c.s / 10)), mine = tags[i], onBridge = !!(mine?.bridge && mine.bridge !== 'no') || !!(mine?.tunnel && mine.tunnel !== 'no');
    if (c.tags.railway) { if ((c.tags.bridge && c.tags.bridge !== 'no') || (c.tags.tunnel && c.tags.tunnel !== 'no')) continue; mark(c, onBridge ? 'railBridge' : 'levelCrossing'); }
    else if (c.tags.waterway !== 'stream' || onBridge) mark(c, 'waterBridge');
  }
  for (const c of crossings(line, over)) { const mine = tags[Math.min(n - 1, Math.round(c.s / 10))]; if (!(mine?.bridge && mine.bridge !== 'no') && !marks.some((m) => m.kind === 'underpass' && Math.abs(m.s - c.s) < 40)) mark(c, 'underpass'); }
  // roads that meet a path we ride (a bike path's gates)
  const gates = crossings(line, F.roads.filter((r) => /^(motorway|trunk|primary|secondary|tertiary|unclassified|residential)/.test(r.tags.highway) && !(r.tags.bridge && r.tags.bridge !== 'no') && !(r.tags.tunnel && r.tags.tunnel !== 'no'))).filter((c) => roadKind(tags[Math.min(n - 1, Math.round(c.s / 10))]) === 'cyclepath').map((c) => Math.round(c.s));
  for (const b of P.buildings) { const k = at(b[7]); k.buildings++; const kind = KINDS[b[4]]; k.kinds[kind] = (k.kinds[kind] || 0) + 1; }
  // land: the cells within 300 m of the road (cover) and within 150 m (what kind of built land), by the nearest kilometre
  const idxOf = new Int32Array(L.nx * L.ny).fill(-1);
  line.forEach((p, i) => { const x = Math.floor((p[1] - L.west) * L.mlon / L.cellM), y = Math.floor((L.north - p[0]) * L.mlat / L.cellM); if (x >= 0 && y >= 0 && x < L.nx && y < L.ny) idxOf[y * L.nx + x] = i; });
  const R = Math.ceil(300 / L.cellM);
  for (let i = 0; i < n; i += 2) {   // (every 20 m of road: each cell counted by whoever reaches it; shares, not areas)
    const p = line[i], cx = Math.floor((p[1] - L.west) * L.mlon / L.cellM), cy = Math.floor((L.north - p[0]) * L.mlat / L.cellM), k = at(i * 10);
    for (let dy = -R; dy <= R; dy += 2) for (let dx = -R; dx <= R; dx += 2) {
      const x = cx + dx, y = cy + dy; if (x < 0 || y < 0 || x >= L.nx || y >= L.ny) continue; const q = y * L.nx + x; if (off[q] > R) continue;
      k.cells++; const c = lc[q]; if (c) k.cover[LC_NAMES[c]] = (k.cover[LC_NAMES[c]] || 0) + 1; const o = other[q]; if (o) k.other[names[o]] = (k.other[names[o]] || 0) + 1; if (!c && !o) k.emptyCells++;
      if (off[q] <= R / 2) { k.near.cells++; if (o) k.near[names[o]] = (k.near[names[o]] || 0) + 1; }
    }
  }
  const towns = F.points.filter((p) => p.tags.place), placeNear = (i, kinds, m) => towns.some((p) => kinds.test(p.tags.place) && Math.hypot((p.lat - line[i][0]) * 111320, (p.lon - line[i][1]) * 111320 * Math.cos(p.lat * Math.PI / 180)) < m);
  const totals = { km: nkm, own: 0, family: 0, floor: 0, nothing: 0, builtKm: 0, builtOwn: 0, builtFamily: 0, builtFloor: 0, builtNothing: 0, needs: {}, empty: 0, cells: 0 };
  for (const k of K) {
    const mid = Math.min(n - 1, Math.round(k.fromM / 10) + 50), share = (o, key, c) => (o[key] || 0) / (c || 1);
    k.eleM = Math.round(k.ele / (k.samples || 1)); for (const key of Object.keys(k.cover)) k.cover[key] = +(k.cover[key] / k.cells).toFixed(3); for (const key of Object.keys(k.other)) k.other[key] = +(k.other[key] / k.cells).toFixed(3);
    k.empty = +(k.emptyCells / (k.cells || 1)).toFixed(3); totals.empty += k.emptyCells; totals.cells += k.cells;
    const ind = share(k.near, 'industrial', k.near.cells), com = share(k.near, 'commercial', k.near.cells) + share(k.near, 'parking', k.near.cells), res = share(k.near, 'residential', k.near.cells), nb = k.buildings, kd = k.kinds;
    k.settlement = ind > .25 || (nb >= 5 && (kd.industrial || 0) / nb >= .4) ? 'industrial'
      : com > .2 || (nb >= 5 && (kd.commercial || 0) / nb >= .3) ? 'edge'
      : nb >= 60 && ((kd.apartments || 0) / nb > .3 || (placeNear(mid, /^(city|town)$/, 1500) && nb >= 150)) ? 'town'
      : nb >= 25 && res > .3 ? (placeNear(mid, /^(village|hamlet)$/, 900) ? 'village' : 'suburb')
      : nb >= 12 ? 'village' : nb >= 1 ? ((kd.farm || 0) + (kd.barn || 0) > 0 || (k.cover.farmland || 0) + (k.cover.pasture || 0) > .3 ? 'farmstead' : 'houses') : 'none';
    const main = mode(k.road) || 'unknown', total = k.samples || 1; k.roadKind = (k.road.cyclepath || 0) / total > .3 ? 'cyclepath' : (k.road.dual || 0) / total > .3 ? 'dual' : main; k.highwayMain = mode(k.highway) || null; k.surfaceMain = mode(k.surface) || null;
    const pick = table ? chooseRegion(table, { ...F.admin, eleM: k.eleM, lat: line[mid][0], lon: line[mid][1] }) : { row: null, level: 'nothing' };
    k.region = pick.row?.id || null; k.biome = pick.biome || biomeOf({ ...F.admin, lat: line[mid][0], eleM: k.eleM });
    const lv = [3], needs = [];
    const need = (v, what) => { lv.push(v); if (v === 0) needs.push(what); };
    need(has.road[k.roadKind] ?? 3, k.roadKind === 'cyclepath' ? 'bike path' : k.roadKind === 'dual' ? 'road with a median' : k.roadKind);
    need(has.settlement[k.settlement] ?? 3, k.settlement === 'edge' ? 'edge of town' : k.settlement === 'industrial' ? 'industrial estate' : k.settlement);
    for (const c of new Set(k.crossings)) if (c === 'underpass' || c === 'levelCrossing') need(has.structure[c], c === 'underpass' ? 'underpass' : 'level crossing');
    if ((k.other.wetland || 0) + (k.other.swamp || 0) > .15) need(has.land.wetland, 'wetland');
    k.house = nb >= 3 ? pick.level : null; if (nb >= 3) { need(LEVEL.indexOf(pick.level), 'houses of ' + (pick.family ? table.families[pick.family].name : F.admin.country || 'this country')); totals.builtKm++; totals['built' + pick.level[0].toUpperCase() + pick.level.slice(1)]++; }
    k.level = LEVEL[Math.min(...lv)]; k.needs = needs; totals[k.level]++; for (const w of needs) totals.needs[w] = (totals.needs[w] || 0) + 1;
    delete k.ele; delete k.samples; delete k.cells; delete k.emptyCells; delete k.near;
  }
  totals.emptyShare = +(totals.empty / (totals.cells || 1)).toFixed(3); delete totals.empty; delete totals.cells;
  return { km: K, totals, tags, marks, gates };
}
