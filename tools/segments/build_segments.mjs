#!/usr/bin/env node
// Timed segments (KOMs, sprints) and achievements for any map (11 Dec 2026, map review: "the Long Valley system on every
// map"). Long Valley keeps its own generators (tools/longvalley/segments.py, achievements.py: its climbs come from its
// layout); every other map is built here from tools/segments/maps.mjs:
//   graph maps (routes/cities/<map>.json)   the climbs found on the named roads from the graph's own heights, the sprints
//                                           the flattest, straightest window of a road; achievements from the map's
//                                           hero data (routes/cities/<map>-heroes.json, pgh-bridges.json…)
//   scene routes (routes/parks/<id>.gpx)    the climbs refined on the route the app builds (js/routes.js: its 10 m samples
//                                           and smoothed heights); achievements from the scene (routes/scenes/<id>.json)
// Each climb and sprint is checked against the heights (lib.mjs verdict): one that doesn't hold is dropped and reported.
//
// Writes routes/cities/<map>-segments.json ("bikefree-segments-1": js/segments.js), <map>-achievements.json
// ("bikefree-achievements-1": js/achievements.js) and the list of maps that have either, routes/cities/segment-maps.json
// ("bikefree-segment-maps-1": js/app/segments-ui.js reads it — the panel lists what is there, nothing hard-coded).
// (Scene routes' files live in routes/cities/ too: one place for the app to fetch them from, cached like the maps' data.)
//
//   node tools/segments/build_segments.mjs [map…] [--check] [--find] [--known-only]      (npm run segments)
//     no map: every map in maps.mjs     --check: exit 1 when an output is out of date     --find: list a graph map's
//     climbs (every named road, hardest first) to curate from     --known-only: skip a map maps.mjs doesn't have (a step
//     of tools/build_map.mjs: every graph map's rebuild makes its segments again)
import { readFileSync, writeFileSync, existsSync, readdirSync } from 'node:fs';
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import * as S from './lib.mjs';
import { MAPS, ownNames } from './maps.mjs';
import { buildCatalogRoute } from '../../js/routes.js';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const read = (p) => JSON.parse(readFileSync(resolve(ROOT, p), 'utf8'));
const readOr = (p, d) => (existsSync(resolve(ROOT, p)) ? read(p) : d);
const toRad = Math.PI / 180;

// ---------- Graph maps ----------

function graphContext(id) {
  const json = read(`routes/cities/${id}.json`);
  const G = S.decodeGraph(json);
  // a 50 m grid over every sample, for the distance lookups
  const grid = new Map(), cell = 0.00045;
  for (const e of G.edges) e.pts.forEach((p, i) => { const k = `${Math.floor(p[0] / cell)},${Math.floor(p[1] / cell)}`; if (!grid.has(k)) grid.set(k, []); grid.get(k).push(e, i); });
  /** The nearest sample within maxM: { d, e, i } (or null). */
  const nearest = (lat, lon, maxM = 400, filter = null) => {
    const k = Math.ceil(maxM / 50) + 1, gx = Math.floor(lat / cell), gy = Math.floor(lon / cell);
    let best = null;
    for (let a = -k; a <= k; a++) for (let b = -Math.ceil(k / Math.cos(lat * toRad)); b <= Math.ceil(k / Math.cos(lat * toRad)); b++) {
      const arr = grid.get(`${gx + a},${gy + b}`); if (!arr) continue;
      for (let q = 0; q < arr.length; q += 2) {
        const e = arr[q], i = arr[q + 1];
        if (filter && !filter(e, i)) continue;
        const d = S.haversine([lat, lon], e.pts[i]);
        if (d <= maxM && (!best || d < best.d)) best = { d, e, i };
      }
    }
    return best;
  };
  const heroes = readOr(`routes/cities/${id}-heroes.json`, {});
  for (const k of ['heroes', 'landmarks', 'inclines', 'overlooks', 'stadiums', 'villages']) heroes[k] ||= [];
  const ctx = {
    kind: 'graph', json, G, heroes, sets: {}, segments: [], slug: S.slug, nearest,
    centroid: (ring) => [ring.reduce((a, p) => a + p[0], 0) / ring.length, ring.reduce((a, p) => a + p[1], 0) / ring.length],
    /** A landmark off the road: counted within its distance from the nearest way + pad (none further than maxRoad off). */
    landmark(pid, name, at, { pad = 80, maxRoad = 400 } = {}) {
      const n = nearest(at[0], at[1], maxRoad);
      return n ? S.point(pid, name, at[0], at[1], n.d + pad) : null;
    },
    /** Points on the road nearest each of `at`. */
    roadPoints(list, name, r = 50) {
      return list.map((at, k) => { const n = nearest(at[0], at[1], 300); return n && S.point(`${S.slug(name)}-${k + 1}`, list.length > 1 ? `${name} ${k + 1}` : name, n.e.pts[n.i][0], n.e.pts[n.i][1], r); }).filter(Boolean);
    },
    /** The higher end of a short line (an incline's track): its nearest road point there. */
    topOf(name, path) {
      const ends = [path[0], path[path.length - 1]].map((p) => ({ p, n: nearest(p[0], p[1], 250) })).filter((x) => x.n);
      if (!ends.length) return null;
      const top = ends.reduce((a, b) => (b.n.e.pts[b.n.i][2] > a.n.e.pts[a.n.i][2] ? b : a));
      return S.point(S.slug(name), `${name} (top)`, top.p[0], top.p[1], top.n.d + 60);
    },
    /** The bridges of routes/cities/<map>-bridges.json a rider can ride over: a ridden deck sample within 30 m of the span's middle. */
    bridgePoints() {
      const doc = readOr(`routes/cities/${id}-bridges.json`, { bridges: [] });
      const deck = (e, i) => e.bridges.some(([a, b]) => i >= a && i <= b);
      const out = [];
      for (const b of doc.bridges || []) {
        const P = b.path || []; if (P.length < 2) continue;
        // (the span's middle by length)
        let L = 0; const cum = [0]; for (let k = 1; k < P.length; k++) cum.push(L += S.haversine(P[k - 1], P[k]));
        let k = 1; while (k < P.length - 1 && cum[k] < L / 2) k++;
        const f = (L / 2 - cum[k - 1]) / Math.max(1e-6, cum[k] - cum[k - 1]);
        const mid = [P[k - 1][0] + (P[k][0] - P[k - 1][0]) * f, P[k - 1][1] + (P[k][1] - P[k - 1][1]) * f];
        const n = nearest(mid[0], mid[1], 30, deck);
        const names = String(b.name).split(';'), name = names.length > 1 ? `${names[1]} (${names[0]})` : names[0];
        const twin = n && out.find((p) => S.haversine([p.lat, p.lon], n.e.pts[n.i]) < 25);
        if (twin) console.log(`    (bridge ${name}: the same deck as ${twin.name} — one point)`);
        else if (n) out.push(S.point(`bridge-${S.slug(names[names.length - 1])}`, name, n.e.pts[n.i][0], n.e.pts[n.i][1], 40));
        else console.log(`    (bridge ${name}: no rideable deck — left out)`);
      }
      return out;
    },
    /** A point every `step` m along a road (its longest chain), from the start: [point…]. */
    milePoints(roads, name, step) {
      const P = S.chainProfile(S.chainFor(G, { roads }));
      if (!P.length) return [];
      const out = [], L = P[P.length - 1].s;
      for (let s = 0, k = 0; s <= L + 1; s += step, k++) {
        let i = 0; while (i < P.length - 1 && P[i].s < Math.min(s, L)) i++;
        out.push(S.point(`${S.slug(name)}-${k}`, `${name} ${k}`, P[i].lat, P[i].lon, 45));
      }
      if (L - (out.length - 1) * step > step * 0.4) out.push(S.point(`${S.slug(name)}-end`, `${name} (end)`, P[P.length - 1].lat, P[P.length - 1].lon, 45));
      return out;
    },
    /** The map's area labels (towns, lakes) as visit points. */
    areaLabels({ maxRank = 2, match = null, pad = 150, maxRoad = 600 } = {}) {
      return (json.mapLabels || []).filter((l) => l.kind === 'area' && (match ? match.test(l.text) : l.rank <= maxRank && !/Lake|Creek|Canyon|Forest|Park|Dunes/.test(l.text)))
        .map((l) => ctx.landmark(`area-${S.slug(l.text)}`, l.text, [l.lat, l.lon], { pad, maxRoad })).filter(Boolean);
    },
  };
  return ctx;
}

function graphSegments(id, cfg, ctx, log) {
  const { G } = ctx, out = [];
  const pickClimb = (spec) => {
    const P = S.chainProfile(S.chainFor(G, spec));
    if (P.length < 3) return { why: 'no such road' };
    const cands = [];
    for (const Q of [P, S.reverseProfile(P)]) {
      const b = S.bestClimb(Q); if (b) cands.push({ Q, ...b });
      for (const c of S.findClimbs(Q, { minGain: 10, dipM: 15, minAvg: 1 })) cands.push({ Q, ...c });
    }
    if (!cands.length) return { why: 'never climbs' };
    const foot = spec.foot;
    const best = foot ? cands.reduce((a, c) => { const da = S.haversine([a.Q[a.i].lat, a.Q[a.i].lon], foot), dc = S.haversine([c.Q[c.i].lat, c.Q[c.i].lon], foot); return dc < da - 50 || (Math.abs(dc - da) <= 50 && c.rise > a.rise) ? c : a; })
      : cands.reduce((a, c) => (c.rise > a.rise ? c : a));
    return { P: best.Q.slice(best.i, best.j + 1) };
  };
  for (const spec of cfg.climbs || []) {
    const r = pickClimb(spec);
    const sg = r.P && S.makeSegment(id, { kind: 'climb', name: spec.name, sub: spec.sub }, r.P);
    const why = r.why || S.verdict(sg, spec);
    if (why) { log(`  - drop climb  ${spec.name}: ${why}`); continue; }
    out.push(sg);
  }
  for (const spec of cfg.sprints || []) {
    const P = S.chainProfile(S.chainFor(G, spec));
    const w = P.length > 2 && S.flatWindow(P, spec.lengthM);
    const sg = w && S.makeSegment(id, { kind: 'sprint', name: spec.name, sub: spec.sub || 'Sprint' }, P.slice(w.i, w.j + 1));
    const why = !P.length ? 'no such road' : !w ? `no ${spec.lengthM} m stretch` : S.verdict(sg, spec);
    if (why) { log(`  - drop sprint ${spec.name}: ${why}`); continue; }
    out.push(sg);
  }
  return out;
}

function findGraphClimbs(id) {
  const G = S.decodeGraph(read(`routes/cities/${id}.json`)), res = [];
  for (const n of [...new Set(G.edges.map((e) => e.name))].filter((x) => x && !['Street', 'Trail', 'Unnamed road', 'Alley', 'Bridle Path', 'Plaza'].includes(x))) {   // (not the unnamed ways' fallback names)
    const P = S.chainProfile(S.chainFor(G, { roads: [`^${n.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}$`] }));
    if (P.length < 5) continue;
    for (const Q of [P, S.reverseProfile(P)]) for (const c of S.findClimbs(Q, { minGain: 30, dipM: 15 })) {
      const st = S.stats(Q.slice(c.i, c.j + 1));
      res.push({ n, ...st, rise: Math.round(c.rise), score: c.rise * st.avgGradePct, foot: [Q[c.i].lat.toFixed(5), Q[c.i].lon.toFixed(5)] });
    }
  }
  res.sort((a, b) => b.score - a.score);
  for (const r of res.slice(0, 40)) console.log(`  ${r.n.padEnd(32)} ${(r.lengthM / 1000).toFixed(2)} km  +${r.rise} m  ${r.avgGradePct} %  max ${r.maxGradePct} %  foot ${r.foot.join(', ')}`);
}

// ---------- Scene routes ----------

function sceneContext(id) {
  const item = read('routes/parks/index.json').find((p) => p.id === id);
  if (!item) throw new Error(`${id}: not in routes/parks/index.json`);
  const route = buildCatalogRoute(readFileSync(resolve(ROOT, item.file), 'utf8'), item);
  const file = item.scene || readOr('routes/catalog.json', []).find((r) => r.id === id)?.scene, scene = file ? read(file) : {};   // (a retired route's index row names no scene: the catalog still does)
  const outM = route.turnS || route.total;
  const at = (m) => { const i = Math.max(0, Math.min(route.dist.length - 1, Math.round(m / S.STEP))); return [route.lat[i], route.lon[i]]; };
  const stops = item.stops || route.stops || [];
  /** The outbound metre nearest (lat, lon), and how far off. */
  const nearestM = (lat, lon) => { let best = { m: 0, d: Infinity }; for (let i = 0; i * S.STEP <= outM; i++) { const d = S.haversine([lat, lon], [route.lat[i], route.lon[i]]); if (d < best.d) best = { m: i * S.STEP, d }; } return best; };
  return {
    kind: 'scene', item, route, scene, outM, sets: {}, segments: [], slug: S.slug, nearestM,
    stop: (name) => stops.find((s) => s.name === name) || null,
    atPoint: (pid, name, m, r = 50) => { const p = at(m); return S.point(pid, name, p[0], p[1], r); },
    landmark(pid, name, p, { pad = 60, maxRoad = 300 } = {}) { const n = nearestM(p[0], p[1]); return n.d <= maxRoad ? S.point(pid, name, p[0], p[1], n.d + pad) : null; },
  };
}

function sceneSegments(id, cfg, ctx, log) {
  const { route, outM } = ctx, out = [];
  for (const spec of cfg.climbs || []) {
    const { a, b } = S.refineClimb(route, spec.fromM, Math.min(spec.toM, outM - S.STEP), spec.slackM ?? 400);
    const P = S.routeProfile(route, a, b);
    const sg = P.length > 2 && S.makeSegment(id, { kind: 'climb', name: spec.name, sub: spec.sub }, P, { route: { fromM: a, toM: b }, ...(spec.arch === false ? { arch: false } : {}) });
    const why = !sg ? 'empty' : S.verdict(sg, spec);
    if (why) { log(`  - drop climb  ${spec.name}: ${why}`); continue; }
    out.push(sg);
  }
  for (const spec of cfg.sprints || []) {
    const endM = spec.back ? route.total : outM;   // ([peru-bolivia] back: a stretch of the way home)
    let { a = 0, b = endM } = spec;
    if (spec.near) { const n = ctx.nearestM(spec.near[0], spec.near[1]); a = n.m - spec.spanM; b = n.m + spec.spanM; }
    const P = S.routeProfile(route, 0, endM);
    const w = S.flatWindow(P, spec.lengthM, { a: Math.max(0, a), b: Math.min(endM, b), turnW: 10 });
    const sg = w && S.makeSegment(id, { kind: 'sprint', name: spec.name, sub: spec.sub || 'Sprint' }, P.slice(w.i, w.j + 1), { route: { fromM: P[w.i].at, toM: P[w.j].at }, ...(spec.arch === false ? { arch: false } : {}) });
    const why = !w ? `no ${spec.lengthM} m stretch` : S.verdict(sg, spec);
    if (why) { log(`  - drop sprint ${spec.name}: ${why}`); continue; }
    out.push(sg);
  }
  return out;
}

// ---------- Both ----------

const offMenu = (id) => readOr('routes/catalog.json', []).some((r) => r.id === id && r.retired);

export function buildMap(id, log = console.log) {
  const cfg = MAPS[id];
  if (!cfg) throw new Error(`no map ${id} in tools/segments/maps.mjs`);
  const ctx = cfg.kind === 'scene' ? sceneContext(id) : graphContext(id);
  const segments = cfg.kind === 'scene' ? sceneSegments(id, cfg, ctx, log) : graphSegments(id, cfg, ctx, log);
  ctx.segments = segments;
  const achievements = ownNames(cfg.achievements?.(ctx) || []).map((a) => ({ ...a, id: `${id}-${a.id}` }));
  // (only the sets an achievement asks for)
  const used = new Set(achievements.flatMap((a) => (a.criteria.type === 'visit' ? a.criteria.sets : [])));
  const sets = Object.fromEntries(Object.entries(ctx.sets).filter(([k, v]) => used.has(k) && v?.length));
  const segDoc = { format: 'bikefree-segments-1', map: id, kind: cfg.kind, name: cfg.name, banner: cfg.banner, note: 'Generated by tools/segments/build_segments.mjs. Do not edit.', segments };
  const achDoc = { format: 'bikefree-achievements-1', map: id, note: 'Generated by tools/segments/build_segments.mjs. Do not edit.', sets, achievements, ...(cfg.retired ? { retired: readOr(`tools/segments/${cfg.retired}`, {}).achievements } : {}) };
  // [retired routes, 26 Dec 2026] a route off the menu (routes/catalog.json "retired") offers nothing more: what it gave is shown to who earned it
  if (offMenu(id)) { achDoc.retired = [...achievements.map(({ criteria, ...a }) => a), ...(achDoc.retired || [])]; achDoc.achievements = []; achDoc.sets = {}; }
  return { segDoc, achDoc };
}

/** The maps with a segments or achievements file (routes/cities/<id>-segments.json, -achievements.json), for the app. */
export function segmentMapsIndex() {
  const files = readdirSync(resolve(ROOT, 'routes/cities'));
  const ids = [...new Set(files.map((f) => f.match(/^([a-z0-9]+)-(segments|achievements)\.json$/)?.[1]).filter(Boolean))];
  const cities = readOr('routes/cities/graph-cities.json', []);
  const parks = readOr('routes/parks/index.json', []);
  const graphOrder = cities.map((c) => c.id);
  const maps = ids.map((id) => {
    const seg = readOr(`routes/cities/${id}-segments.json`, null), ach = readOr(`routes/cities/${id}-achievements.json`, null);
    const city = cities.find((c) => c.id === id), park = parks.find((p) => p.id === id);
    const kind = seg?.kind || (city ? 'graph' : 'scene');
    return { id, name: city?.name || MAPS[id]?.name || seg?.name || park?.name || id, kind,
      segments: seg?.segments?.length || 0, achievements: ach?.achievements?.length || 0, ...(offMenu(id) ? { retired: true } : {}) };
  });
  // (graph maps in the menu's order, then the scene routes in the catalog's)
  const rank = (m) => (m.kind === 'graph' ? (graphOrder.indexOf(m.id) + 1 || 50) : 100 + (parks.findIndex((p) => p.id === m.id) + 1 || 50));
  maps.sort((a, b) => rank(a) - rank(b) || a.id.localeCompare(b.id));
  return { format: 'bikefree-segment-maps-1', note: 'Generated by tools/segments/build_segments.mjs from the segments and achievements files present. Do not edit.', maps };
}

const text = (doc, indent) => JSON.stringify(doc, null, indent) + '\n';
const indexText = (doc) => JSON.stringify(doc, (k, v) => (k === 'maps' ? v.map((m) => `@@${JSON.stringify(m)}@@`) : v), 1).replace(/"@@(.*?)@@"/g, (m, s) => JSON.parse(`"${s}"`)) + '\n';
const segText = (doc) => JSON.stringify(doc, (k, v) => (k === 'path' || k === 'edges' ? `@@${JSON.stringify(v)}@@` : v), 1).replace(/"@@(.*?)@@"/g, (m, s) => JSON.parse(`"${s}"`)) + '\n';

function main() {
  const args = process.argv.slice(2), check = args.includes('--check'), find = args.includes('--find');
  let ids = args.filter((a) => !a.startsWith('--'));
  if (args.includes('--known-only')) {   // (tools/build_map.mjs: a map without a config here has its own generators)
    for (const id of ids.filter((x) => !MAPS[x])) console.log(`${id}: no segments config in tools/segments/maps.mjs — skipped`);
    ids = ids.filter((x) => MAPS[x]);
    if (!ids.length) return;
  }
  if (find) { for (const id of ids) { console.log(`${id}: climbs on the named roads`); findGraphClimbs(id); } return; }
  let stale = 0;
  const put = (path, body) => {
    const full = resolve(ROOT, path), same = existsSync(full) && readFileSync(full, 'utf8') === body;
    if (check) { if (!same) { stale++; console.log(`  ${path} is out of date: run node tools/segments/build_segments.mjs`); } }
    else if (!same) writeFileSync(full, body);
  };
  for (const id of ids.length ? ids : Object.keys(MAPS)) {
    const lines = [];
    const { segDoc, achDoc } = buildMap(id, (l) => lines.push(l));
    console.log(`${id}: ${segDoc.segments.length} segments, ${achDoc.achievements.length} achievements, ${Object.values(achDoc.sets).reduce((a, v) => a + v.length, 0)} points`);
    for (const s of segDoc.segments) console.log(`  ${s.kind.padEnd(6)} ${s.name.padEnd(28)} ${(s.lengthM / 1000).toFixed(2)} km  ${s.avgGradePct.toFixed(1).padStart(5)} %  max ${s.maxGradePct} %  +${s.gainM} m`);
    for (const l of lines) console.log(l);
    put(`routes/cities/${id}-segments.json`, segText(segDoc));
    put(`routes/cities/${id}-achievements.json`, text(achDoc, 1));
  }
  put('routes/cities/segment-maps.json', indexText(segmentMapsIndex()));
  if (check) { console.log(stale ? `${stale} file(s) out of date` : 'segments and achievements up to date'); process.exit(stale ? 1 : 0); }
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) main();
