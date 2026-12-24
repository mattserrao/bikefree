// [siena treatment, 24 Dec 2026] A route's road as the ride draws it, every .25 m: x, z and the way to the right, one line each: lay walls end to end on it, not on a line worked out elsewhere (they part in bends).   node tools/road_frames.mjs <id>
import { readFileSync, readdirSync, existsSync } from 'node:fs';
import { buildCatalogRoute } from '../js/routes.js';
import { makeProjection, makeRouteIndex } from '../js/world/geo.js';
import { roadFrame } from '../js/world/toolbox/roadside/details.js';
const id = process.argv[2], at = (p) => new URL(`../routes/${p}`, import.meta.url), dir = readdirSync(at('')).find((d) => existsSync(at(`${d}/${id}.gpx`)));
const route = buildCatalogRoute(readFileSync(at(`${dir}/${id}.gpx`), 'utf8'), { id, name: id }); route.scene = JSON.parse(readFileSync(at(`scenes/${id}.json`), 'utf8'));
const mid = (a) => { let n = 1e9, x = -1e9; for (const v of a) { n = Math.min(n, v); x = Math.max(x, v); } return (n + x) / 2; };
const index = makeRouteIndex(route, makeProjection(mid(route.lat), mid(route.lon))), out = [];
for (let s = 0; s <= route.total; s += .25) { const { position: p, right: r } = roadFrame(route, index, s); out.push([p.x, p.z, r.x, r.z].map((v) => v.toFixed(3)).join(' ')); }
process.stdout.write(out.join('\n'));
