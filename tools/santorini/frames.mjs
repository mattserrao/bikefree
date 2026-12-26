// The road as the ride lays it, every 2 m on the way out: x, z, the way to the right and the height, one line each (line.py keeps it as latitudes and longitudes).
import { readFileSync, readdirSync, existsSync } from 'node:fs';
import { buildCatalogRoute } from '../../js/routes.js';
import { makeProjection, makeRouteIndex } from '../../js/world/geo.js';
import { roadFrame } from '../../js/world/toolbox/roadside/details.js';
const at = (p) => new URL(`../../routes/${p}`, import.meta.url), dir = readdirSync(at('')).find((d) => existsSync(at(`${d}/santorini.gpx`)));
const route = buildCatalogRoute(readFileSync(at(`${dir}/santorini.gpx`), 'utf8'), { id: 'santorini', name: 'Santorini' }); route.scene = JSON.parse(readFileSync(at('scenes/santorini.json'), 'utf8'));
const mid = (a) => { let n = 1e9, x = -1e9; for (const v of a) { n = Math.min(n, v); x = Math.max(x, v); } return (n + x) / 2; };
const index = makeRouteIndex(route, makeProjection(mid(route.lat), mid(route.lon))), out = [];
for (let s = 0; s <= (route.turnS || route.total); s += 2) { const { position: p, right: r } = roadFrame(route, index, s); out.push([p.x, p.z, r.x, r.z, p.y].map((v) => v.toFixed(3)).join(' ')); }
process.stdout.write(out.join('\n'));
