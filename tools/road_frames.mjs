// The road of any route as the ride draws it (bends smoothed, metres as ridden): what a script needs to stand things and shape ground beside it without drifting. [glockner treatment, 24 Dec 2026]
//   node tools/road_frames.mjs <id> [step, m = 5] > tools/<id>/road.json      → { id, stepM, total, rows: [[lat, lon, height, right x (east), right z (south)], …] }
import { readFileSync, readdirSync, existsSync } from 'node:fs';
import { buildCatalogRoute } from '../js/routes.js';
import { makeProjection, makeRouteIndex } from '../js/world/geo.js';
import { roadFrame } from '../js/world/toolbox/roadside/details.js';
const [id, step = '5'] = process.argv.slice(2), at = (p) => new URL(`../routes/${p}`, import.meta.url), dir = readdirSync(at('')).find((d) => existsSync(at(`${d}/${id}.gpx`)));
const route = buildCatalogRoute(readFileSync(at(`${dir}/${id}.gpx`), 'utf8'), { id, name: id }); route.scene = JSON.parse(readFileSync(at(`scenes/${id}.json`), 'utf8'));
const mid = (a) => { let n = 1e9, x = -1e9; for (const v of a) { n = Math.min(n, v); x = Math.max(x, v); } return (n + x) / 2; };
const proj = makeProjection(mid(route.lat), mid(route.lon)), index = makeRouteIndex(route, proj), rows = [], end = route.turnS || route.total;
for (let s = 0; s <= end; s += +step) { const { position: p, right: r } = roadFrame(route, index, s), g = proj.toLatLon ? proj.toLatLon(p.x, p.z) : null; const la = g ? g.lat ?? g[0] : null, lo = g ? g.lon ?? g[1] : null; let i = route.dist.findIndex((d) => d > s); if (i < 1) i = route.dist.length - 1; const k = (s - route.dist[i - 1]) / Math.max(1e-6, route.dist[i] - route.dist[i - 1]); rows.push([+la.toFixed(7), +lo.toFixed(7), +(route.ele[i - 1] + (route.ele[i] - route.ele[i - 1]) * k).toFixed(2), +r.x.toFixed(4), +r.z.toFixed(4)]); }
process.stdout.write(JSON.stringify({ id, stepM: +step, total: +end.toFixed(2), rows }));
