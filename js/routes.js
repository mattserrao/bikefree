// Shared route loading for the app, previews and build tools.
import { loadTerrainGrid } from './terrain-grid.js';
import { parseGpx, buildRoute, wrapDist } from './gpx.js';
import { attachTerrainBuffer } from './world/terrain-data.js';
import { normalizeScene } from './world/toolbox/scene-schema.js';
import { findStops, startPosition } from './route-plan.js';
import { cutRoute } from './route-cuts.js';

// Never sample across the overlapping legs at a U-turn or start/finish.
export function headingSpan(route, distance, look = 6) {
  const x = wrapDist(route, distance);
  if (route.turnS && !route.retrace) {   // ([osnabrueck] a lollipop lap turns on its loops: a closed lap, no leg ends)
    const start = x <= route.turnS ? 0 : route.turnS;
    const end = x <= route.turnS ? route.turnS : route.total;
    return [Math.max(start, x - look), Math.min(end, x + look)];
  }
  return route.closed ? [x - look, x + look] : [Math.max(0, x - look), Math.min(route.total, x + look)];
}

/**
 * Every route rides there and back (v0.11.3): at either end the rider U-turns and heads the other way,
 * endlessly. A route that isn't already an out-and-back is mirrored into one (A → B → A; on a loop A is the
 * start/finish, so laps alternate direction). Samples stay exactly 10 m apart, as the rest of the app
 * assumes, so the far end is the last whole 10 m sample (at most 10 m short of the original end).
 */
export function mirrorRoute(r) {
  if (r.outAndBack) return r;
  const last = r.dist.length - 1;
  const K = Math.abs(r.dist[last] - last * 10) < 1e-6 ? last : last - 1;   // last sample on the 10 m grid
  if (K < 2) return r;
  const N = 2 * K + 1;
  const dist = new Float64Array(N), lat = new Float64Array(N), lon = new Float64Array(N), ele = new Float64Array(N), grade = new Float64Array(N);
  for (let i = 0; i < N; i++) {
    const src = i <= K ? i : 2 * K - i;
    dist[i] = i * 10; lat[i] = r.lat[src]; lon[i] = r.lon[src]; ele[i] = r.ele[src];
    grade[i] = i <= K ? r.grade[src] : -r.grade[src];
  }
  let ascent = 0, descent = 0, legAscent = 0;
  for (let i = 1; i < N; i++) { const d = ele[i] - ele[i - 1]; if (d > 0) ascent += d; else descent -= d; if (i === K) legAscent = ascent; }
  return { ...r, dist, lat, lon, ele, grade, total: dist[N - 1], ascent, descent, closed: true,
    outAndBack: true, turnIdx: K, turnS: K * 10, mirrored: true, oneWay: { total: K * 10, ascent: legAscent, closedLoop: !!r.closed } };
}

/** Where a ride starts along a there-and-back route: Forward from the start, or Reverse from the far end,
 *  then offsetM metres along in that direction (the route selector) — or, older, a fraction of the leg. */
export function routeStartM(route, { reverse = false, offsetM = null, fraction = 0 } = {}) {
  const leg = route.turnS || route.total;
  if (offsetM != null) return startPosition(route, { reverse, offsetM });
  return ((reverse ? leg : 0) + Math.max(0, Math.min(1, fraction)) * leg) % route.total;
}

export function buildCatalogRoute(text, item = {}) {
  // a highlights route (catalog "cuts"): the pieces of a longer lap, ridden in that lap's own world
  if (item.cuts) return cutRoute(buildCatalogRoute(text, { ...item, cuts: null, id: item.cuts.of, routeId: item.cuts.of, stops: null }), item);
  const parsed = parseGpx(text);
  const route = buildRoute({ ...parsed, name: item.name?.replace(' (built-in)', '') || parsed.name, eleSmoothM: item.eleSmoothM, onePass: item.onePass });
  route.id = item.routeId || item.id || null;
  route.park = item.park || null;
  route.sceneUrl = item.scene || null;
  route.stageRoute = !!item.oneWay;   // a one-way catalog route (a Tour stage): the outbound leg is the stage
  if (item.outAndBack) {
    route.outAndBack = true;
    route.turnIdx = Math.floor((route.dist.length - 1) / 2);
    route.turnS = route.dist[route.turnIdx];
  }
  // named places along the way out (start points in the route selector): the catalog's, or the GPX's <wpt>s
  route.stops = Array.isArray(item.stops) ? item.stops : findStops(route, item.routing?.pois || parsed.waypoints);
  // [hetchhetchy] a lap loop (catalog "lapLoop"): ridden round and round the same way — every lap a full loop, the
  // ride wrapping at its start/finish (route.closed); not mirrored into there and back, which alternated direction
  if (item.lapLoop && route.closed) {
    route.lapLoop = true;
    if (item.raceLaps > 1) route.raceLaps = item.raceLaps;   // [spain] Madrid: a race is four laps
    // [osnabrueck] a lollipop lap (catalog "retrace": {turnM, loopM}): a loop, a stick out to a second loop, and the
    // stick ridden back — the lap's last stretch retraces the stick. Its scenery is built up to turnM (route.turnIdx,
    // as a there-and-back route's outbound leg is) and the way back maps onto the stick: out = mirrorM − s, mirrorM =
    // 2·turnS − loopM (a plain there-and-back's mirrorM is its total). No U-turns: the loops turn the rider round.
    const rt = item.retrace;
    if (rt && Number.isFinite(rt.turnM) && Number.isFinite(rt.loopM)) {
      const k = Math.max(1, Math.min(route.dist.length - 2, Math.round(rt.turnM / 10)));
      route.turnIdx = k; route.turnS = route.dist[k];
      route.retrace = { loopM: rt.loopM };
      // (the mirror refined on the line itself, to the 10 m sample: the catalog's metres were measured by the build)
      const at = (s) => Math.max(0, Math.min(route.dist.length - 1, Math.round(s / 10)));
      const miss = (m) => { let e = 0; for (let s = route.turnS + 60; s < route.total - 60; s += 211) { const a = at(s), b = at(m - s); e += Math.hypot(route.lat[a] - route.lat[b], (route.lon[a] - route.lon[b]) * .62); } return e; };
      let best = 2 * route.turnS - rt.loopM;
      for (let m = best - 300, e0 = Infinity; m <= best + 300; m += 10) { const e = miss(m); if (e < e0) { e0 = e; route.mirrorM = m; } }
    }
    return route;
  }
  return item.mirror === false ? route : mirrorRoute(route);
}

export function loadRouteScene(route, fetcher = fetch) {
  if (!route.sceneUrl || route.scene) return Promise.resolve(route);
  if (route.pieces) return loadRouteScene(route.base, fetcher).then(() => { route.scene = route.base.scene; return route; });
  // (one load however often it's asked for: the route screen fetches it ahead, then the ride asks — js/app/route-ahead.js; a failed one is tried again)
  const P = route.sceneLoad ||= loadScene(route, fetcher).finally(() => { delete route.sceneLoad; });
  return P;
}
async function loadScene(route, fetch0) {
  // [gpx upload] a route built in this browser (js/compiler/): its world comes from the store, not from the server
  if (route.sceneUrl.startsWith('compiled:')) { route.scene = await (await import('./compiler/store.js')).loadCompiledScene(route.sceneUrl.slice(9)); return route; }
  const early = new Map(), fetcher = (u) => { const p = early.get(u.href); early.delete(u.href); return p || fetch0(u); };
  const response = await fetcher(new URL(`../${route.sceneUrl}`, import.meta.url));
  if (!response.ok) throw new Error(`Scenery could not load (${response.status})`);
  const scene = await response.json();
  if (scene.format !== 'bikefree-scene-1') throw new Error('Unsupported scenery format');
  normalizeScene(scene);   // old field names → the toolbox's (js/world/toolbox/scene-schema.js)
  // every file the scene names, asked for at once (they used to wait for one another)
  for (const f of [scene.terrainData?.file, scene.cityData, scene.terrainGridFile, scene.placesFile, scene.routeWoods?.areasFile, scene.extrasFile]) if (f) { const u = new URL(`../${f}`, import.meta.url), p = fetch0(u); p.catch?.(() => {}); early.set(u.href, p); }
  if (scene.terrainData?.file) {
    // Baked real terrain and lakes; without it the scene falls back to its authored landforms
    try {
      const data = await fetcher(new URL(`../${scene.terrainData.file}`, import.meta.url));
      if (!data.ok) throw new Error(`terrain ${data.status}`);
      attachTerrainBuffer(scene, await data.arrayBuffer());
    } catch (err) { console.warn('Scenery terrain data could not load', err); }
  }
  if (scene.cityData) {
    // a city route's buildings, streets, rivers and height grid (tools/build_city.py)
    const city = await fetcher(new URL(`../${scene.cityData}`, import.meta.url));
    if (!city.ok) throw new Error(`City scenery could not load (${city.status})`);
    scene.city = await city.json();
    if (scene.city.format !== 'bikefree-city-1') throw new Error('Unsupported city scenery format');
  }
  if (scene.terrainGridFile) {
    // a real height grid around the route (tools/build_terrain_grid.py)
    const grid = await fetcher(new URL(`../${scene.terrainGridFile}`, import.meta.url));
    if (!grid.ok) throw new Error(`Terrain could not load (${grid.status})`);
    // the binary container (js/terrain-grid.js), or the older JSON with base64 rows
    scene.terrainGrid = scene.terrainGridFile.endsWith('.json') ? await grid.json() : await loadTerrainGrid(await grid.arrayBuffer());
    if (scene.terrainGrid.format !== 'bikefree-terrain-grid-1') throw new Error('Unsupported terrain format');
  }
  if (scene.placesFile) {
    // real places along the route from OpenStreetMap (tools/build_places.py): land cover, buildings, lifts, power
    try {
      const data = await fetcher(new URL(`../${scene.placesFile}`, import.meta.url));
      if (!data.ok) throw new Error(`places ${data.status}`);
      const trimM = scene.places?.trimM;   // [italy] a setting for the footprints, kept past the data
      scene.places = await loadTerrainGrid(await data.arrayBuffer());
      if (trimM) scene.places.trimM = trimM;
      if (scene.places.format !== 'bikefree-places-1') throw new Error('Unsupported places format');
    } catch (err) { console.warn('Places could not load', err); scene.places = null; }
  }
  if (scene.routeWoods?.areasFile) {
    // [osn-v2a] the land use along a route's park and forest paths (tools/osnabrueck/lake_woods.py): the route woods' map
    try {
      const data = await fetcher(new URL(`../${scene.routeWoods.areasFile}`, import.meta.url));
      if (!data.ok) throw new Error(`woods ${data.status}`);
      const w = await data.json();
      if (w.format !== 'bikefree-woods-1') throw new Error('Unsupported woods format');
      scene.routeWoods = { ...scene.routeWoods, areas: w.areas };
    } catch (err) { console.warn('Route woods could not load', err); }
  }
  if (scene.extrasFile) {
    // [osn pass 4] OSM features for the detail heroes (tools/osnabrueck/extras_osm.py)
    try {
      const data = await fetcher(new URL(`../${scene.extrasFile}`, import.meta.url));
      if (!data.ok) throw new Error(`extras ${data.status}`);
      scene.extras = await data.json();
    } catch (err) { console.warn('Scene extras could not load', err); scene.extras = null; }
  }
  route.scene = scene;
  return route;
}
