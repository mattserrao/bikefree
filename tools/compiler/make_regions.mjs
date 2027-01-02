#!/usr/bin/env node
// The region table's rows as base scenes for the route compiler: what each row's donor route teaches about its place (plants, ground colours, houses, road lines, board
// words), without anything that belongs to that one road (metres, coordinates, sights, models placed by hand, its own hour).
//   node tools/compiler/make_regions.mjs      tools/compiler/regions.json + routes/scenes/<donor>.json + js/engine/routes.js → js/compiler/regions/table.json, <row>.json
// A row's trees are the donor's packs' own (phones draw those); the engine's finer kinds are kept only as the donor maps them onto pack names. Run again when a donor changes.
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import { ENGINE_ROUTES } from '../../js/engine/routes.js';
import { PACK_META } from '../../js/world/toolbox/packs/meta.js';
import { HOME_SETS, homeModels } from '../../js/world/toolbox/city/homes.js';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..'), OUT = ROOT + '/js/compiler/regions/';
const table = JSON.parse(fs.readFileSync(ROOT + '/tools/compiler/regions.json'));
const KEEP = ['assets', 'extraAssets', 'packs', 'atmosphere', 'biome', 'bridgeColors', 'buildingKit', 'buildings', 'palette', 'placeLodM', 'post', 'rocks', 'scrub', 'snowLineM', 'treelineM', 'style', 'suite', 'trees', 'vegetation', 'vista', 'water', 'frontRow', 'life', 'region'];
const OF_ONE_ROAD = /^(fromM|toM|atM|lat|lon|path|ll|at|points|poly)$/, NOTES = /^(note|why|treesNote|name)$/;
/** a copy without anything tied to one road: list entries and objects that carry metres or coordinates, and notes */
function general(v) {
  if (Array.isArray(v)) return v.filter((x) => !(x && typeof x === 'object' && !Array.isArray(x) && Object.keys(x).some((k) => OF_ONE_ROAD.test(k)))).map(general);
  if (v && typeof v === 'object') { const o = {}; for (const [k, x] of Object.entries(v)) { if (NOTES.test(k) || (x && typeof x === 'object' && !Array.isArray(x) && Object.keys(x).some((q) => OF_ONE_ROAD.test(q)))) continue; o[k] = general(x); } return o; }
  return v;
}
const ENGINE_KEEP = ['green', 'rockKind', 'trees', 'cardsM', 'softVerge', 'treeTopM', 'lake', 'sea'], GROUND_KEEP = ['turf', 'dry', 'wood', 'soil', 'rock', 'rock2', 'scree', 'wall', 'gravel', 'sand', 'stain', 'steep0', 'steep1', 'gully', 'ledge', 'town', 'high', 'screeM', 'scrubC', 'wallRock'], UNDER_KEEP = ['grass', 'tall', 'shrub', 'sage', 'fern', 'flower', 'stones', 'shrubC', 'sageC', 'flowerC', 'more'];
const pick = (o, keys) => Object.fromEntries(keys.filter((k) => o?.[k] !== undefined).map((k) => [k, o[k]]));
const treesOf = (packs) => new Set(packs.flatMap((p) => { const m = PACK_META[p] || Object.values(PACK_META).find((q) => (q.aliases || []).includes(p)); return m ? (m.models?.trees || []) : []; }));
fs.mkdirSync(OUT, { recursive: true }); const problems = [];
for (const row of table.rows) {
  const S = JSON.parse(fs.readFileSync(`${ROOT}/routes/scenes/${row.donor}.json`)), E = ENGINE_ROUTES[row.donor] || {}, scene = general(pick(S, KEEP));
  scene.homes = row.homes === false ? undefined : { set: row.set || S.homes?.set || row.id, map: true, ...(row.homesMore || {}) };
  if (scene.vegetation?.zones) for (const k of ['stands', 'clearings']) delete scene.vegetation.zones[k];
  scene.life = pick(scene.life || {}, ['kit', 'ravens', 'eagles', 'gulls']);
  // the row's old street (js/world/toolbox/city/old-town.js), where its donor has one and the row is a region's own or an old neighbour's: a family or floor row
  // (builtFor) would put the donor country's street in another country
  const OT = S.oldTown, st0 = OT?.stretches?.[0], street = OT?.kit && st0 && !row.builtFor && !row.floor ? { ...pick(OT, ['kit', 'trims', 'wear', 'walls']), stretch: pick(st0, ['roadM', 'walkM', 'slabs', 'houses', 'kerb']) } : null;
  const z0 = (S.road?.zones || [])[0] || {}, board = (S.boards || []).find((b) => b.style)?.style ?? null, R = S.raceDay || {};
  // what the dressing needs to know of the row's set and trees without loading either: the middle of a village (a church or hall first, then a shop), and two trees for an avenue
  const HS = HOME_SETS[scene.homes?.set], centre = HS ? homeModels(HS.key, 'centre').sort((p, q) => q.h - p.h).map((m) => m.name) : [], packTrees = treesOf(scene.packs || []);
  const townTrees = Object.entries(scene.vegetation?.zones?.town || scene.vegetation?.zones?.broadleaf || {}).sort((p, q) => q[1] - p[1]).map(([n]) => n).filter((n) => packTrees.has(n + '0')).slice(0, 2).flatMap((n) => [n + '0', ...(packTrees.has(n + '1') ? [n + '1'] : [])]);
  const base = { scene, ...(street ? { street } : {}),
    road: { ...pick(S.road || {}, ['markings', 'surface', 'soil', 'tint', 'lines']), zone: pick(z0, ['surface', 'tone', 'warm', 'pavedM', 'centre', 'patches', 'edges']) },
    centre: centre.slice(0, 3), avenue: townTrees, board, race: pick(R, ['labels', 'paintWords', 'fanShirts', 'flags', 'hats', 'trousers']), units: S.verge?.markers?.units || 'km', town: row.town || null,
    engine: { ...pick(E, ENGINE_KEEP), ...(E.ground ? { ground: pick(E.ground, GROUND_KEEP) } : {}), ...(E.under ? { under: pick(E.under, UNDER_KEEP) } : {}), ...(E.look?.veg ? { look: { veg: E.look.veg } } : {}), ...(E.road ? { road: pick(E.road, ['fine', 'mossy', 'grassy', 'tone', 'tight']) } : {}) } };
  // a check that sees the row: every tree the row plants is one its packs hold (so phones, which draw the packs' own trees, lose none), and every engine kind hangs on such a name
  const have = treesOf(scene.packs || []), zones = scene.vegetation?.zones || {}, named = new Set();
  const mix = (o) => { for (const k of Object.keys(o || {})) named.add(k); };
  for (const b of zones.bands || []) { mix(b.mix); mix(b.wet); } for (const k of ['town', 'broadleaf', 'conifer', 'alpine']) mix(zones[k]);
  const lost = [...named].filter((n) => !have.has(n) && !have.has(n + '0'));
  if (lost.length) problems.push(`${row.id}: trees not in its packs (${(scene.packs || []).join(', ')}): ${lost.slice(0, 8).join(', ')}`);
  fs.writeFileSync(`${OUT}${row.id}.json`, JSON.stringify(base));
}
fs.writeFileSync(OUT + 'table.json', JSON.stringify({ note: 'GENERATED by tools/compiler/make_regions.mjs from tools/compiler/regions.json', rows: table.rows.map(({ donor, ...r }) => r), families: table.families, floor: table.floor }));
console.log(`${table.rows.length} rows → js/compiler/regions/ (${(fs.readdirSync(OUT).reduce((s, f) => s + fs.statSync(OUT + f).size, 0) / 1024).toFixed(0)} KB)`);
if (problems.length) { console.log(problems.join('\n')); process.exitCode = 1; }
