// A route's ground, road, map houses and placed models as numbers, for place_check.py. [route polish, 18 Dec 2026]
//   node tools/polish/world.mjs <route> <out.json>       (heights go beside it as <out>.bin, a 10 m grid)
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
const R = new URL('../../', import.meta.url).href;
const { loadSceneSync } = await import(R + 'tools/qc_course.mjs'), { buildCatalogRoute } = await import(R + 'js/routes.js');
const { makeProjection, makeRouteIndex } = await import(R + 'js/world/geo.js'), { landscapeBuilder } = await import(R + 'js/world/toolbox/landscape/index.js');
const { planFootprints } = await import(R + 'js/world/toolbox/structures/footprints.js'), { placeAlongRoute } = await import(R + 'js/world/toolbox/roadside/route-place.js');
process.chdir(fileURLToPath(R));
const [, , id, out] = process.argv, item = JSON.parse(readFileSync('routes/parks/index.json')).find((r) => r.id === id);
if (!item) { console.error(`no route ${id}`); process.exit(2); }
const scene = loadSceneSync(`routes/scenes/${item.scene?.replace?.(/^.*\/|\.json$/g, '') || id}.json`), route = buildCatalogRoute(readFileSync(item.file, 'utf8'), item); route.scene = scene;
const mid = (a) => (a.reduce((m, v) => Math.min(m, v), 1e9) + a.reduce((m, v) => Math.max(m, v), -1e9)) / 2;
const proj = makeProjection(mid([...route.lat]), mid([...route.lon])), index = makeRouteIndex(route, proj), L = landscapeBuilder(scene)(scene, proj, index, route);
const end = route.turnS || route.total, pts = [...index.xs].map((x, i) => [+x.toFixed(1), +index.zs[i].toFixed(1), +route.ele[i].toFixed(1)]).filter((_, i) => route.dist[i] <= end + 1);
const c = 10, xs = pts.map((p) => p[0]), zs = pts.map((p) => p[1]), lo = (a) => a.reduce((m, v) => Math.min(m, v)), hi = (a) => a.reduce((m, v) => Math.max(m, v));
const x0 = lo(xs) - 450, z0 = lo(zs) - 450, nx = Math.ceil((hi(xs) + 450 - x0) / c), nz = Math.ceil((hi(zs) + 450 - z0) / c), H = new Float32Array(nx * nz).fill(NaN);
for (const p of pts) { const i0 = Math.round((p[0] - x0) / c), j0 = Math.round((p[1] - z0) / c); for (let j = j0 - 42; j <= j0 + 42; j++) for (let i = i0 - 42; i <= i0 + 42; i++) { const k = j * nx + i; if (i >= 0 && j >= 0 && i < nx && j < nz && Number.isNaN(H[k])) H[k] = L.heightAt(x0 + i * c, z0 + j * c); } }
writeFileSync(out.replace(/\.json$/, '') + '.bin', Buffer.from(H.buffer));
const F = scene.buildings || scene.placesFile ? planFootprints(scene, proj, index) : null, B = (F?.buildings || []).map((b) => ({ x: b.x, z: b.z, r: b.r, h: b.h ?? b.height, pts: b.pts }));
const PL = placeAlongRoute(scene.place || [], route, index, (a, b) => proj.toLocal(a, b), scene.andenes?.widthM ?? 1.8).map((q) => ({ ...q, ground: L.heightAt(q.x, q.z) }));
writeFileSync(out, JSON.stringify({ id, x0, z0, nx, nz, c, pts, dist: [...route.dist].slice(0, pts.length), B, PL, assets: [...new Set([scene.assets, ...(scene.extraAssets || []), ...(scene.kits || [])].flat().filter((f) => typeof f === 'string' && f.endsWith('.json')))] }));
console.log(`${id}: ${(end / 1000).toFixed(1)} km, ${B.length} map houses, ${PL.length} placed models`);
