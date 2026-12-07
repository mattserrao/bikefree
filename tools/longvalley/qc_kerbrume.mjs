#!/usr/bin/env node
// Kerbrume's clearance check (user, 5 Dec 2026: "one of your screenshots shows a house in the street"): every solid thing
// the town puts beside its ways measured against the ways as the map draws them (routes/cities/longvalley.json: the
// graph after its smoothing, each way at its own width) — the borrowed pieces' footprints (their kit bbox, turned as
// js/world/toolbox/landmarks/longvalley/town.js turns them), the gates' towers and piers, the ramparts, the lamps, stalls,
// boards, the gantry's and the flamme rouge's legs, the barriers and every plain house footprint in the town (the OSM
// the build read: tools/.cache/osm-longvalley). A thing fails when any of it comes within `clear` of a way's edge.
//
//   node tools/longvalley/qc_kerbrume.mjs            (exit 1 on a failure)
import { readFileSync, readdirSync, statSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { decodeGraph } from '../../js/graph.js';

const ROOT = fileURLToPath(new URL('../../', import.meta.url));
const G = JSON.parse(readFileSync(ROOT + 'routes/cities/longvalley.json', 'utf8'));
const city = JSON.parse(readFileSync(ROOT + 'routes/cities/longvalley-city.json', 'utf8'));
const heroes = JSON.parse(readFileSync(ROOT + 'routes/cities/longvalley-heroes.json', 'utf8'));
const kit = JSON.parse(readFileSync(ROOT + 'models/longvalley/kerbrume.json', 'utf8')).assets;
const D = decodeGraph(G);
const LAT0 = 44.30, LON0 = -3.50, KY = 110540, KX = 111320 * Math.cos(LAT0 * Math.PI / 180);
const xy = ([la, lo]) => [(lo - LON0) * KX, (la - LAT0) * KY];

// the ways' segments (ground only: a deck spans what is under it), bucketed by 25 m cells
const segs = [], grid = new Map(), C = 25;
for (const e of D.edges) {
  const hw = (city.edges?.[e.id]?.w || G.widths[e.kind] || 7) / 2;
  const br = new Set(); for (const [a, b] of e.bridges || []) for (let i = a; i <= b; i++) br.add(i);
  for (let i = 0; i + 1 < e.lat.length; i++) {
    if (br.has(i) && br.has(i + 1)) continue;
    const a = xy([e.lat[i], e.lon[i]]), b = xy([e.lat[i + 1], e.lon[i + 1]]), k = segs.length;
    segs.push({ a, b, hw, name: e.name, walk: city.edges?.[e.id]?.walk || 0 });
    for (let gx = Math.floor((Math.min(a[0], b[0]) - 15) / C); gx <= Math.floor((Math.max(a[0], b[0]) + 15) / C); gx++)
      for (let gy = Math.floor((Math.min(a[1], b[1]) - 15) / C); gy <= Math.floor((Math.max(a[1], b[1]) + 15) / C); gy++) {
        const key = `${gx},${gy}`; if (!grid.has(key)) grid.set(key, []); grid.get(key).push(k);
      }
  }
}
/** How far p is outside the nearest way's edge (negative: on the way), and that way's name. */
function clearOf(p) {
  let best = { d: 99, name: '' };
  for (let gx = -1; gx <= 1; gx++) for (let gy = -1; gy <= 1; gy++) for (const k of grid.get(`${Math.floor(p[0] / C) + gx},${Math.floor(p[1] / C) + gy}`) || []) {
    const { a, b, hw, name, walk } = segs[k], dx = b[0] - a[0], dy = b[1] - a[1], l2 = dx * dx + dy * dy || 1;
    const t = Math.max(0, Math.min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / l2));
    const d = Math.hypot(p[0] - a[0] - dx * t, p[1] - a[1] - dy * t) - hw;
    if (d < best.d) best = { d, name, walk };
  }
  return best;
}
const fails = [], feet = [];   // (the big pieces' footprints: no plain house inside one)
let checked = 0;
/** A shape (points sampled over it) must stay `clear` m off every way. */
function check(what, pts, clear) {
  checked++;
  let worst = { d: 99 };
  for (const p of pts) { const c = clearOf(p); if (c.d < worst.d) worst = c; }
  if (worst.d < clear) fails.push(`${what}: ${worst.d.toFixed(1)} m from the edge of ${worst.name} (wants ${clear} m)`);
  return worst;
}
/** A rectangle's samples: centre c, half sizes, turned so its local x runs along u. */
const rect = (c, u, hx, hz, x0 = -hx, x1 = hx, z0 = -hz, z1 = hz) => {
  const v = [-u[1], u[0]], out = [];
  for (let i = 0; i <= 6; i++) for (let j = 0; j <= 6; j++) {
    const a = x0 + (x1 - x0) * i / 6, b = z0 + (z1 - z0) * j / 6;
    out.push([c[0] + u[0] * a + v[0] * b, c[1] + u[1] * a + v[1] * b]);
  }
  return out;
};
const inQuad = (q, p) => { let c = false; for (let i = 0, j = q.length - 1; i < q.length; j = i++) if ((q[i][1] > p[1]) !== (q[j][1] > p[1]) && p[0] < q[i][0] + (p[1] - q[i][1]) * (q[j][0] - q[i][0]) / (q[j][1] - q[i][1])) c = !c; return c; };
const disc = (c, r) => [c, ...Array.from({ length: 12 }, (_, k) => [c[0] + r * Math.cos(k * Math.PI / 6), c[1] + r * Math.sin(k * Math.PI / 6)])];

const K = heroes.landmarks.find((l) => l.model === 'lv_kerbrume');
// the borrowed pieces: the kit's +x along pc.x, or its +z (front) toward pc.z (town.js placePiece)
// (map frame: x east, y north; the kit's z axis is the scene's, z south — so a kit's +z is map −y before turning)
for (const pc of K.pieces) {
  const b = kit[pc.k]?.bbox; if (!b) { fails.push(`${pc.k}: not in the kit`); continue; }
  // (town.js: yaw from pc.x = d ⇒ the kit's +x runs along d; from pc.z = f ⇒ its +z faces f and its +x runs along
  //  (−f.n, f.e); either way, in map axes (east, north), its +z is (u.n, −u.e))
  const u = pc.x ? pc.x : pc.z ? [-pc.z[1], pc.z[0]] : [1, 0];
  const c = xy(pc.p), zmap = [u[1], -u[0]];
  const pts = [];
  for (let i = 0; i <= 6; i++) for (let j = 0; j <= 6; j++) {
    const a = b[0] + (b[3] - b[0]) * i / 6, bz = b[2] + (b[5] - b[2]) * j / 6;
    pts.push([c[0] + u[0] * a + zmap[0] * bz, c[1] + u[1] * a + zmap[1] * bz]);
  }
  const small = Math.max(b[3] - b[0], b[5] - b[2]) < 6;
  if (!small) feet.push({ what: pc.k, quad: [[b[0], b[2]], [b[3], b[2]], [b[3], b[5]], [b[0], b[5]]].map(([a, bz]) => [c[0] + u[0] * a + zmap[0] * bz, c[1] + u[1] * a + zmap[1] * bz]) });
  check(`piece ${pc.k}`, pts, small ? 0.4 : 1.0);
}
// the gates: towers and piers beside the way (the lintel spans it on purpose)
for (const g of K.gates) {
  const c = xy(g.p), w = g.wall;
  for (const sd of [-1, 1]) {
    check(`${g.name} tower`, disc([c[0] + w[0] * sd * (g.hw + 8), c[1] + w[1] * sd * (g.hw + 8)], 4.5), 0.3);
    check(`${g.name} pier`, disc([c[0] + w[0] * sd * (g.hw + 2.8), c[1] + w[1] * sd * (g.hw + 2.8)], 1.1), 0.0);
  }
}
for (const [a0, b0] of K.walls) { const a = xy(a0), b = xy(b0), n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 2); check('rampart', Array.from({ length: n + 1 }, (_, k) => [a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n]), 0.6); }
for (const lp of K.lamps) check('lamp', disc(xy(lp.p), .3), 0.3);
for (const st of K.stalls || []) check('stall', disc(xy(st.p), 1.8), 0.5);
for (const bd of K.boards) check(`board ${bd.m} m`, disc(xy(bd.p), .9), 0.2);
for (const br of K.barriers) for (const run of br.runs) check(`barrier (${br.side})`, run.map(xy), 0.2);
{ const f = K.finish, c = xy(f.p), n = [-f.dir[1], f.dir[0]]; for (const sd of [-1, 1]) check('gantry leg', disc([c[0] + n[0] * sd * (f.hw + 1.6), c[1] + n[1] * sd * (f.hw + 1.6)], .4), 0.1); }
{ const f = K.flamme, c = xy(f.p), n = [-f.dir[1], f.dir[0]]; for (const sd of [-1, 1]) check('flamme rouge leg', disc([c[0] + n[0] * sd * (f.hw + 1.4), c[1] + n[1] * sd * (f.hw + 1.4)], .3), 0.1); }
// the town's plain houses (the OSM the build read): footprints inside the town's box
const dir = ROOT + 'tools/.cache/osm-longvalley/', f0 = !existsSync(dir) ? null : readdirSync(dir).filter((f) => f.endsWith('.osm')).sort((a, b) => statSync(dir + b).size - statSync(dir + a).size)[0];   // (every tile of the box carries the same content; the empty ones are the sea's)
// (no build cache — CI, a fresh clone: the placements are checked, the plain houses skipped)
const osm = f0 ? readFileSync(dir + f0, 'utf8') : '', nodes = new Map();
for (const m of osm.matchAll(/<node id="(-?\d+)" lat="([-\d.]+)" lon="([-\d.]+)"/g)) nodes.set(m[1], [+m[2], +m[3]]);
let houses = 0;
for (const m of osm.matchAll(/<way id="[^"]+"[^>]*>([\s\S]*?)<\/way>/g)) {
  if (!/k="building"/.test(m[1])) continue;
  const ring = [...m[1].matchAll(/<nd ref="(-?\d+)"/g)].map((r) => xy(nodes.get(r[1])));
  const cx = ring.reduce((s, p) => s + p[0], 0) / ring.length, cy = ring.reduce((s, p) => s + p[1], 0) / ring.length;
  if (cx < 700 || cx > 3000 || cy < 1900 || cy > 3200) continue;
  const pts = [];
  for (let i = 0; i + 1 < ring.length; i++) for (let t = 0; t <= 1; t += .25) pts.push([ring[i][0] + (ring[i + 1][0] - ring[i][0]) * t, ring[i][1] + (ring[i + 1][1] - ring[i][1]) * t]);
  houses++;
  // ([7 Dec] the terraces' fronts on the sidewalks' back edges: a house not over its street's sidewalk, ±0.3 m)
  let onWalk = null;
  for (const p of pts) { const c = clearOf(p); if (c.walk && c.d < c.walk - 0.3 && (!onWalk || c.d - c.walk < onWalk.d - onWalk.walk)) onWalk = c; }
  check(`house at (${cx.toFixed(0)}, ${cy.toFixed(0)})`, pts, 0.8);
  if (onWalk) fails.push(`house at (${cx.toFixed(0)}, ${cy.toFixed(0)}): over ${onWalk.name}'s sidewalk (${onWalk.d.toFixed(1)} m from the kerb, the sidewalk ${onWalk.walk} m)`);
  const hit = feet.find((f) => pts.some((p) => inQuad(f.quad, p)) || f.quad.some((p) => inQuad(ring, p)));
  if (hit) fails.push(`house at (${cx.toFixed(0)}, ${cy.toFixed(0)}) inside ${hit.what}`);
  for (const [a0, b0] of K.walls) { const a = xy(a0), b = xy(b0); for (const p of pts) { const dx = b[0] - a[0], dy = b[1] - a[1], t = Math.max(0, Math.min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy))); if (Math.hypot(p[0] - a[0] - dx * t, p[1] - a[1] - dy * t) < 1.5) { fails.push(`house at (${cx.toFixed(0)}, ${cy.toFixed(0)}) on the rampart`); break; } } }
}
console.log(`Kerbrume clearance: ${checked} things (${f0 ? `${houses} plain houses` : 'no build cache: plain houses not checked'}), ${fails.length} too close to a way`);
for (const f of fails) console.log(`  ✖ ${f}`);
process.exit(fails.length ? 1 : 0);
