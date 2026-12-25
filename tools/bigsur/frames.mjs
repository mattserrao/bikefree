// The way out as the ride draws it, every 2 m: lat, lon, height (tools/bigsur/line.py keeps it). tools/road_rows.mjs doesn't know that this route turns round and rides home.
import { readFileSync } from 'node:fs';
import { buildCatalogRoute } from '../../js/routes.js';
import { makeProjection, makeRouteIndex } from '../../js/world/geo.js';
import { roadFrame } from '../../js/world/toolbox/roadside/details.js';
const at = (p) => new URL(`../../${p}`, import.meta.url), item = JSON.parse(readFileSync(at('routes/catalog.json'), 'utf8')).find((r) => r.id === 'bigsur'), route = buildCatalogRoute(readFileSync(at(item.file), 'utf8'), item);
route.scene = JSON.parse(readFileSync(at(item.scene), 'utf8')); const mid = (a) => { let n = 1e9, x = -1e9; for (const v of a) { n = Math.min(n, v); x = Math.max(x, v); } return (n + x) / 2; };
const proj = makeProjection(mid(route.lat), mid(route.lon)), index = makeRouteIndex(route, proj), rows = [];
for (let s = 0; s <= route.turnS; s += 2) { const { position: p } = roadFrame(route, index, Math.min(s, route.turnS - .05)), g = proj.toLatLon(p.x, p.z); let i = route.dist.findIndex((d) => d > s); const k = (s - route.dist[i - 1]) / (route.dist[i] - route.dist[i - 1]); rows.push([+g.lat.toFixed(7), +g.lon.toFixed(7), +(route.ele[i - 1] + (route.ele[i] - route.ele[i - 1]) * k).toFixed(2)]); }
process.stdout.write(JSON.stringify({ turnS: route.turnS, total: route.total, rows }));
