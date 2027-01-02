// The route compiler: a cleaned road line in, a ready-to-ride world out (scene, ground, places, far land), built in the rider's own browser from OpenStreetMap and the
// height tiles. One module with no route id and no repo paths; a worker runs it in the app (js/compiler/worker.js) and Node runs it for the benchmark (tools/compiler/).
//   compile({ name, points | recipe, choices }, { io, unzip, regions, onStep }) → { recipe, gpx, scene, grid, places, far, report }
import { makeDem } from './dem.js';
import { corridorQuery, corridorKey, parseOsm, matchRoad } from './osm.js';
import { cleanLine, roadHeights, packLine, unpackLine, roadRevision, toGpx, ROAD_V } from './road.js';
import { makeGround, makeFar } from './ground.js';
import { makePlaces, fillEmpty } from './places.js';
import { survey } from './survey.js';
import { chooseRegion, biomeOf, treelineAt } from './region.js';
import { makeScene, WORLD_V } from './scene.js';
import { checkWorld } from './checks.js';
import { hash } from './geo.js';

export { ROAD_V, WORLD_V };
const now = () => (globalThis.performance?.now?.() ?? Date.now());

/** The built-in region files, fetched beside this module (Node passes its own reader). */
export const webRegions = { table: () => fetch(new URL('./regions/table.json', import.meta.url)).then((r) => r.json()), row: (id) => fetch(new URL(`./regions/${id}.json`, import.meta.url)).then((r) => r.json()), parts: () => fetch(new URL('./regions/parts.json', import.meta.url)).then((r) => (r.ok ? r.json() : {})).catch(() => ({})) };

/**
 * input: { name, points: [{ lat, lon }] (a fresh upload) | line (clean already) | recipe (a saved or shared one), choices: { trimStartM, trimEndM, dress } }
 * env: { io (makeIo), unzip?, regions (webRegions), onStep(text, fraction) }
 * A fail of the road or the checks throws an Error with a plain reason (err.keepPlain = true): the rider keeps today's plain world.
 */
export async function compile(input, env) {
  const { io, unzip, regions = webRegions, onStep = () => {} } = env, T = {}, t0 = now(); let mark = t0;
  const lap = (k) => { const t = now(); T[k] = Math.round(t - mark); mark = t; };
  const fail = (msg) => { const e = new Error(msg); e.keepPlain = true; return e; };
  // ---- road: the line itself (its heights come once the ground is known)
  onStep('Cleaning the line', .02);
  let line, fixedEle = null, choices = { ...(input.recipe?.choices || {}), ...(input.choices || {}) };
  const name = (input.name || input.recipe?.name || 'My route').slice(0, 80);
  if (input.recipe) { const u = unpackLine(input.recipe.line); line = u.line; fixedEle = Float32Array.from(u.ele); } else if (input.line) line = input.line;   // (a line that is clean already: every 10 m, six decimals)
  else { try { line = cleanLine(input.points, choices); } catch (e) { throw fail(e.message); } }
  const seed = input.recipe?.seed ?? (parseInt(hash(line[0].join() + line[line.length - 1].join() + line.length), 16) % 100000);
  lap('road');
  // ---- map data and heights, asked for together
  onStep('Fetching the map and the heights', .06);
  const dem = makeDem(io, unzip), b0 = io.stats.bytes;
  const answerBytes = { n: 0 }, answer = await io.overpass(corridorQuery(line), corridorKey(line), (b) => { answerBytes.n = b.length; }).catch((e) => { throw fail(e.message); });
  const F = parseOsm(answer); T.mapBytes = answerBytes.n; lap('map');
  onStep('Fetching the heights', .3);
  const onBridge = Uint8Array.from(matchRoad(line, F.roads), (t) => (t && ((t.bridge && t.bridge !== 'no') || (t.tunnel && t.tunnel !== 'no')) ? 1 : 0));
  const G = await makeGround(line, dem, F, { onStep: (t) => onStep(t, .35), onBridge, ...(input.ground || {}) }).catch((e) => { throw fail(e.message); });
  lap('ground');
  onStep('Far land', .6);
  const far = await makeFar(line, dem); lap('far');
  // ---- cover and places
  onStep('Land cover and buildings', .68);
  const P = makePlaces(line, F, { clearM: 7.5 });   // (no house of the map nearer than 7.5 m to the middle of the road: 3.5 m of road, its verge, and a step back)
  const tags0 = null; void tags0;
  const table = await regions.table(), parts = await (regions.parts?.() ?? {});
  const mid = line[line.length >> 1], meanEle = G.roadEle.reduce((s, v) => s + v, 0) / G.roadEle.length;
  const pick = chooseRegion(table, { ...F.admin, eleM: meanEle, lat: mid[0], lon: mid[1] }), biome = pick.biome || biomeOf({ ...F.admin, lat: mid[0], eleM: meanEle });
  const S = survey(line, F, P, { eleAt: (i) => G.roadEle[i], table, parts });
  // A coast: the ground builder has drawn the sea from the map's coastline (G.seaHa), and the road itself keeps above the water. The engine's sea is one level plane
  // over the whole world, so a road across land that lies at the sea's own level (the Camargue, a polder) gets none: it would stand in it. The few metres of road
  // the height tiles put lower (a quay) are lifted to 1.2 m.
  const coast = G.seaHa > 0 && G.roadEle.filter((v) => v < 1).length < G.roadEle.length * .05;
  const emptyShare = fillEmpty(P, { heightAt: G.heightAt, biome, treelineM: treelineAt(mid[0]), seed, sea: coast, seaAt: G.seaAt }), seaCells = coast ? Math.max(P.extra.seaCells || 0, Math.round(G.seaHa * 25)) : 0;
  if (seaCells > 150 && !fixedEle) for (let i = 0; i < G.roadEle.length; i++) if (G.roadEle[i] < 1.2) G.roadEle[i] = 1.2;
  lap('places');
  // ---- the road's heights, now that bridges and tunnels are known
  const ele = fixedEle || roadHeights(G.roadEle, S.tags), packed = input.recipe?.line || packLine(line, ele);
  // ---- region and scene
  onStep('Choosing houses, trees and road', .8);
  if (!pick.row) throw fail(`No houses or trees are made yet for ${F.admin.names?.find((x) => x[0] === 2)?.[1] || 'this country'}.`);
  const base = await regions.row(pick.row.id);
  const scene = makeScene(base, { name, line, ele, survey: S, F, P, ground: G, pick, seed, dress: choices.dress !== false, parts, seaCells });
  lap('scene');
  // ---- checks
  onStep('Checking', .94);
  const extra = P.extra; delete P.extra;
  const check = checkWorld({ line, ele, scene, places: P, grid: G.grid, heightAt: G.heightAt, lakeAt: G.lakeAt, onBridge }); lap('checks');
  const recipe = { v: 1, roadV: ROAD_V, worldV: WORLD_V, name, line: packed, seed, choices, revision: roadRevision(packed) };
  scene.compiled.revision = recipe.revision;   // (the road's number: the 'route revision' a race or a drop-in room goes by)
  // memory, reckoned (a worker cannot ask the browser): decoded tiles at 262 KB each, the map's answer as objects (about six times its text), the world itself
  const MB = 1 / 1048576, memory = { tilesMB: +(dem.count() * 262144 * MB).toFixed(1), mapMB: +(T.mapBytes * 6 * MB).toFixed(1), worldMB: +((G.grid.coarse.h.length + G.grid.fine.h.length) * 3 * MB + P.landcover.h.length * 4 * MB).toFixed(1) }; memory.peakMB = +(memory.tilesMB + memory.mapMB + memory.worldMB + 25).toFixed(0);
  const report = { memory, ms: { ...T, total: Math.round(now() - t0) }, download: { bytes: io.stats.bytes - b0, requests: io.stats.requests, mapBytes: T.mapBytes }, km: (line.length - 1) / 100, region: pick.row.id, level: pick.level, family: pick.family, biome, emptyShare: +emptyShare.toFixed(3),
    ground: G.stats, buildings: P.buildings.length, survey: S.totals, perKm: S.km, check, admin: F.admin };
  void extra;
  if (!check.ok) { const e = fail(check.fails[0]); e.report = report; throw e; }
  onStep('Done', 1);
  return { recipe, gpx: toGpx(name, line, ele), line, ele, scene, grid: G.grid, places: P, far, report };
}
