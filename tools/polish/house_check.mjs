// Which houses stand beside each route: borrowed from another region, one model again and again, or none that fits. No browser, about a minute for all. [building sets, 20 Dec 2026]
//   npm run check:houses [-- ushuaia athens …] [--json] [--sets]      --sets: as if each route had its own region's houses ("homes": { set, map: true }), beside today's
// It plans the front row as the game does (map buildings within 27 m of the road). Stretches an old street ("oldTown") or the outlines ("cityBlocks") cover are left out, and "homes" is counted.
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
const R = new URL('../../', import.meta.url).href; process.chdir(fileURLToPath(R));
const { loadSceneSync } = await import(R + 'tools/qc_course.mjs'), { buildCatalogRoute } = await import(R + 'js/routes.js'), { makeProjection, makeRouteIndex } = await import(R + 'js/world/geo.js');
const { planFootprints } = await import(R + 'js/world/toolbox/structures/footprints.js'), { planFrontRow, frontSets, frontWithout } = await import(R + 'js/world/toolbox/roadside/front-row.js'), { FRONT_MODELS } = await import(R + 'js/world/toolbox/city/front-models.js');
const { countryKey } = await import(R + 'js/world/toolbox/region.js'), { planHomes, homeSet, HOME_SETS } = await import(R + 'js/world/toolbox/city/homes.js');
/** where a set's houses belong: countries, or single routes */
export const NATIVE = { fr: ['france'], it: ['italy'], es: ['spain'], gr: ['greece'], no: ['norway'], al: ['switzerland', 'austria', 'trecime', 'stelvio', 'alpedhuez'], jp: ['japan'], au: ['australia'], nz: ['newzealand'], za: ['southafrica'], ma: ['morocco'], an: ['peru', 'bolivia'], co: ['colombia'], nord: ['roubaix'], paris: ['paris'], madrid: ['madrid'], cyc: ['santorini'], sydney: ['sydney'], tokyo: ['tokyo'], athens: ['athens'] };
export const LIMITS = { borrowed: .1, same: .4, none: .3, least: 20 };
const mid = (a) => (a.reduce((m, v) => Math.min(m, v), 1e9) + a.reduce((m, v) => Math.max(m, v), -1e9)) / 2;
export const nativeSet = (id, country) => { const S = Object.entries(HOME_SETS); return (S.find(([, s]) => s.native?.some((n) => id === n || id.startsWith(n + '-'))) || S.find(([, s]) => s.native?.includes(country)))?.[0] || null; };
export function houseCheck(item, { sets = false } = {}) {
  const id = item.id, scene = loadSceneSync(`routes/scenes/${item.scene?.replace?.(/^.*\/|\.json$/g, '') || id}.json`), country = countryKey(scene); if (!country || !scene.placesFile) return null;
  const route = buildCatalogRoute(readFileSync(item.file, 'utf8'), item); route.scene = scene; const proj = makeProjection(mid([...route.lat]), mid([...route.lon])), index = makeRouteIndex(route, proj), key = scene.placesFile.split('/').pop();
  const old = scene.oldTown?.stretches || [], list = scene.cityBlocks ? [] : planFootprints(scene, proj, index).buildings.filter((b) => b.pts.some(([x, z]) => index.nearest(x, z, 27)) && !old.some((z) => b.s >= z.fromM && b.s <= z.toM));
  const why = {}, count = {}; let borrowed = 0, placed = 0, place; const own = sets && !scene.homes && nativeSet(id, country); if (own) scene.homes = { set: own, map: true };
  const native = (set) => !!set && HOME_SETS[set]?.native?.some((n) => n === country || id === n || id.startsWith(n + '-')), fr = (L) => { const sets = frontSets(country, key, scene), p = planFrontRow(L, index, { sets, without: frontWithout(key), config: scene, why: (b, w) => { why[w] = (why[w] || 0) + 1; } }); return { place: p.place.map((q) => [q.asset, NATIVE[FRONT_MODELS[q.asset].set]?.some((n) => n === country || id.startsWith(n))]), keep: p.keep }; };
  if (scene.homes?.map) {
    const frameAt = (s) => { let i = 1; while (i < index.xs.length - 1 && route.dist[i] < s) i++; const l = Math.hypot(index.xs[i] - index.xs[i - 1], index.zs[i] - index.zs[i - 1]) || 1; return { x: index.xs[i], y: 0, z: index.zs[i], fx: (index.xs[i] - index.xs[i - 1]) / l, fz: (index.zs[i] - index.zs[i - 1]) / l }; };
    const p = planHomes({ ...scene.homes, yards: false, place: [], villages: [], fields: [] }, { frameAt, index, dist: route.dist, buildings: list, config: scene }), ok = native(scene.homes.set), rest = fr(p.keep);   // (what the set fits nothing to goes on to the front row, as in the game)
    place = [...p.houses.map((h) => [h.asset, ok]), ...rest.place]; placed = list.length - rest.keep.length;
  } else { const p = fr(list); place = p.place; placed = list.length - p.keep.length; }
  for (const [a, ok] of place) { count[a] = (count[a] || 0) + 1; if (!ok) borrowed++; }
  const top = Object.entries(count).sort((a, b) => b[1] - a[1])[0], n = place.length || 1, none = list.length - placed, r = { id, country, set: scene.homes?.set || null, near: list.length, placed, kinds: Object.keys(count).length, borrowed: borrowed / n, same: (top?.[1] || 0) / n, top: top?.[0] || '', none: list.length ? none / list.length : 0, why, notes: [] };
  if (scene.cityBlocks) r.notes.push('drawn from outlines: not counted'); else if (r.near >= LIMITS.least) { if (r.borrowed > LIMITS.borrowed) r.notes.push(`${Math.round(r.borrowed * 100)} % from another region`); if (r.same > LIMITS.same) r.notes.push(`${Math.round(r.same * 100)} % are ${r.top}`); if (r.none > LIMITS.none) r.notes.push(`${none} of ${r.near} have no model`); }
  r.weight = scene.cityBlocks || r.near < LIMITS.least ? 0 : placed * (r.borrowed > LIMITS.borrowed ? r.borrowed : 0) + none * (r.none > LIMITS.none ? 1 : 0) + placed * Math.max(0, r.same - LIMITS.same); return r;
}
if (process.argv[1] && import.meta.url.endsWith(process.argv[1].split('/').pop())) {
  const args = process.argv.slice(2), ids = args.filter((a) => !a.startsWith('--')), out = [];
  for (const item of JSON.parse(readFileSync('routes/parks/index.json'))) { if (ids.length && !ids.includes(item.id)) continue; try { const r = houseCheck(item, { sets: args.includes('--sets') }); if (r) out.push(r); } catch (e) { if (e.code !== 'ENOENT') throw e; } }
  out.sort((a, b) => b.weight - a.weight); if (args.includes('--json')) console.log(JSON.stringify(out, null, 1));
  else { console.log('route           near  models  kinds  set            what is wrong (worst first)'); for (const r of out) console.log(`${r.id.padEnd(15)} ${String(r.near).padStart(4)}  ${String(r.placed).padStart(6)}  ${String(r.kinds).padStart(5)}  ${(r.set || '(front row)').padEnd(14)} ${r.notes.join(' · ') || '-'}`); }
  process.exit(0);
}
