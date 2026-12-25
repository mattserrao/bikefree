// [tichka treatment, 24 Dec 2026] The road as the ride draws it, every 5 m, in centimetres east, north and up from the middle of the route → tools/tichka/line.json (the metres of the game itself: a lap helper of one's own drifts by some tens of metres here).
import { readFileSync, readdirSync, existsSync } from 'node:fs';
import { buildCatalogRoute } from '../../js/routes.js';
import { makeProjection, makeRouteIndex } from '../../js/world/geo.js';
import { roadFrame } from '../../js/world/toolbox/roadside/details.js';
const at = (p) => new URL(`../../routes/${p}`, import.meta.url), dir = readdirSync(at('')).find((d) => existsSync(at(`${d}/tichka.gpx`)));
const route = buildCatalogRoute(readFileSync(at(`${dir}/tichka.gpx`), 'utf8'), { id: 'tichka', name: 'Tizi n’Tichka' }); route.scene = JSON.parse(readFileSync(at('scenes/tichka.json'), 'utf8'));
const mid = (a) => { let n = 1e9, x = -1e9; for (const v of a) { n = Math.min(n, v); x = Math.max(x, v); } return (n + x) / 2; };
const la = mid(route.lat), lo = mid(route.lon), index = makeRouteIndex(route, makeProjection(la, lo)), END = route.turnS || route.total, out = [];
for (let s = 0; s <= END; s += 5) { const { position: p } = roadFrame(route, index, s); let i = route.dist.findIndex((d) => d >= s); i = Math.max(1, i); const k = (s - route.dist[i - 1]) / Math.max(1e-6, route.dist[i] - route.dist[i - 1]), e = route.ele[i - 1] + (route.ele[i] - route.ele[i - 1]) * k; out.push([p.x, -p.z, e].map((v) => Math.round(v * 100))); }
process.stdout.write(JSON.stringify({ note: 'GENERATED: node tools/tichka/frames.mjs > tools/tichka/line.json', mid: [la, lo], stepM: 5, endM: END, line: out }));
