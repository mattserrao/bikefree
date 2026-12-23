#!/usr/bin/env node
// Pittsburgh's landmarks, bridges and stadiums as things a route scene can place. [pittsburgh, 21 Dec 2026]
// (owner: "upgrade the visuals while potentially maintaining existing assets")
// The free-ride map drew them with code at run time: js/world/toolbox/city/heroes.js, landmarks/pgh-landmarks.js, js/world/graph-bridges.js. This runs that code once, offline,
// and keeps each as triangles about its own centre. Walls keep the number of their windows' style, so in the route they are drawn by the city's one facade shader, with rooms behind lit glass.
//   node tools/bake_pittsburgh_landmarks.mjs oakland → models/pittsburgh/landmarks-oakland.bin.gz, the bridges round the Oakland lap's decks [22 Dec 2026]
//   node tools/bake_pittsburgh_landmarks.mjs      → models/pittsburgh/landmarks.bin.gz      read by js/world/toolbox/city/baked-landmarks.js
// Reads tools/sources/pittsburgh-heroes.json, tools/sources/pittsburgh-bridges.json, routes/parks/pghchristmas.gpx, tools/sources/pittsburgh-ground.json (a 15 m grid of the ground)
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { gzipSync } from 'node:zlib';
import * as THREE from '../vendor/three.js';
import { buildHeroes } from '../js/world/toolbox/city/heroes.js';
import { buildPghLandmarks } from '../js/world/toolbox/landmarks/pgh-landmarks.js';
import { buildGraphBridges } from '../js/world/graph-bridges.js';
import { orient, frameOf } from '../js/world/toolbox/city/hero-geom.js';

const LAP = process.argv[2] === 'oakland' ? { gpx: 'pghoakland', road: 'pittsburgh_oakland_road', out: 'landmarks-oakland', names: ['Roberto Clemente Bridge', 'Andy Warhol Bridge', 'Forbes Avenue Bridge', 'Schenley Bridge', 'Hot Metal Bridge', 'Smithfield Street Bridge'] }
  : { gpx: 'pghchristmas', road: 'pittsburgh_road', out: 'landmarks', names: ['Roberto Clemente Bridge', 'West End Bridge', 'P J McArdle Roadway', 'Birmingham Bridge', 'Bloomfield Bridge'] };
const read = (p) => JSON.parse(readFileSync(p)), H = read('tools/sources/pittsburgh-heroes.json'), B = read('tools/sources/pittsburgh-bridges.json'), Gd = read('tools/sources/pittsburgh-ground.json');
const Z = new Int16Array(Uint8Array.from(Buffer.from(Gd.z, 'base64')).buffer), KZ = 111320, KX = KZ * Math.cos(40.44 * Math.PI / 180), proj = { toLocal: (la, lo) => ({ x: (lo + 80) * KX, z: -(la - 40.44) * KZ }) };
const back = (x, z) => [+(40.44 - z / KZ).toFixed(6), +(-80 + x / KX).toFixed(6)];
const ground = (x, z) => { const [la, lo] = [40.44 - z / KZ, -80 + x / KX], v = Math.max(0, Math.min(Gd.ny - 1.01, (la - Gd.la0) / (Gd.la1 - Gd.la0) * (Gd.ny - 1))), u = Math.max(0, Math.min(Gd.nx - 1.01, (lo - Gd.lo0) / (Gd.lo1 - Gd.lo0) * (Gd.nx - 1))), i = Math.floor(u), j = Math.floor(v), f = u - i, g = v - j, q = (a, b) => Z[b * Gd.nx + a] / 10; return (q(i, j) * (1 - f) + q(i + 1, j) * f) * (1 - g) + (q(i, j + 1) * (1 - f) + q(i + 1, j + 1) * f) * g; };
const POOL = 216.6;

function host(flat) {      // the city scene the builders expect, with only what they ask of it. flat: the ground there is level at 0
  const G = flat ? () => 0 : ground, h = { group: new THREE.Group(), own: (x) => x, disposables: new Set(), night: { value: 0 }, uniforms: { uTime: { value: 0 } }, qualityKey: 'balanced', buildingMaterial: null, solidMaterial: null, streets: [], glows: [], D: { proj, local: (a, o) => proj.toLocal(a, o) }, index: { nearest: () => null, xs: [], zs: [] }, profile: {},
    route: { scene: { heroes: [], stadiumShapes: {} }, dist: [0], turnIdx: 0 }, addGlows(list) { for (const g of list) this.glows.push(g); return null; } };
  h.landscape = { decoded: { proj }, level: POOL - .35, landmarks: [], routeBridges: [], data: {}, lifeSpots: [], pools: [], edges: [], heightAt: G, baseHeight: G, terrainAt: G, waterAt: () => 0, poolAt: () => POOL, wayNear: () => false, routeDist: () => 1e9, streetsNear: () => [], onStreet: () => false, inRouteTube: Object.assign(() => false, { near: () => false }), sheltered: () => false, wayDist: () => 40, pathY: () => null, deckNear: () => null };
  h.buildings = H.buildings.map((b, k) => { const ring = b.ring.map(([a, o]) => proj.toLocal(a, o)), xs = ring.map((p) => p.x), zs = ring.map((p) => p.z); return { k, ring, h: b.h, mh: b.mh, kind: b.kind, name: b.name, bb: [Math.min(...xs), Math.max(...xs), Math.min(...zs), Math.max(...zs)] }; });
  h.buildingGrid = new Map(); return h;
}

const srgb = (v) => v <= .0031308 ? v * 12.92 : 1.055 * v ** (1 / 2.4) - .055, STYLE = { 0: 8, 1: 8, 2: 8, 3: 2, 4: 4, 5: 2, 8: 2, 9: 1, 10: 1, 11: 4 }, out = {};
// kinds of face: w a wall with windows (its style, its colour), s plain, g lit
function pack(id, meshes, glows, { yAbs = false, claims = [], least = 0, coarse = false } = {}) {
  let lo = [1e9, 1e9], hi = [-1e9, -1e9]; const T = [];
  for (const m of meshes) {
    m.updateMatrixWorld(true); const g0 = m.geometry, g = g0.index ? g0.toNonIndexed() : g0, P = g.attributes.position, N = g.attributes.normal, C = g.attributes.color, BL = g.attributes.aBld, GL = g.attributes.aGlow, v = new THREE.Vector3(), n = new THREE.Vector3(), nm = new THREE.Matrix3().getNormalMatrix(m.matrixWorld);
    const base = m.material?.color || new THREE.Color(1, 1, 1);
    for (let i = 0; i < P.count; i += 3) {
      const t = { p: [], n: [], c: null, k: 0, sd: 0 }; for (let j = 0; j < 3; j++) { v.fromBufferAttribute(P, i + j).applyMatrix4(m.matrixWorld); n.fromBufferAttribute(N, i + j).applyMatrix3(nm).normalize(); t.p.push([v.x, v.y, v.z]); t.n.push([n.x, n.y, n.z]); lo = [Math.min(lo[0], v.x), Math.min(lo[1], v.z)]; hi = [Math.max(hi[0], v.x), Math.max(hi[1], v.z)]; }
      if (least) { const [a, b, c] = t.p, d = (q, r) => Math.hypot(q[0] - r[0], q[1] - r[1], q[2] - r[2]), e = [d(a, b), d(b, c), d(c, a)].sort((x, y) => x - y); if (e[0] < least) continue; }      // (a bridge seen from afar: its thin lacing left out)
      if (/liberty-bridge/.test(id)) { const x = (t.p[0][0] + t.p[1][0] + t.p[2][0]) / 3, z = (t.p[0][2] + t.p[1][2] + t.p[2][2]) / 3; if (pts.some((q) => Math.hypot(q.x - x, q.z - z) < 75)) continue; }      // (its landing on the hill, seen from below as a slab in the air)
      t.c = C ? [C.getX(i), C.getY(i), C.getZ(i)] : [base.r, base.g, base.b];
      if (BL && Math.abs(t.n[0][1]) < .3 && BL.getW(i) < .5) { t.k = id === 'ppg-place' ? 4 : STYLE[Math.round(BL.getX(i)) % 16] ?? 2; t.sd = (BL.getY(i) / 100) % 1; }
      if (!GL && !t.k && /frick|koppers|gulf|mellon-national|eqt|pnc-plaza|benedum|heinz-h|produce|station-square|duquesne-club|warhol|mattress/.test(id) && Math.abs(t.n[0][1]) < .1) { const [a, b, d] = t.p.map((q) => new THREE.Vector3(...q)); if (b.sub(a).cross(d.sub(a)).length() / 2 > 70) { t.k = 8; t.sd = .41; } }      // (a great blank face at the street: windows)
      if (/pnc-park|stadium/.test(id) && !GL && Math.abs(t.n[0][1]) < .3 && Math.max(...t.c) < .03) { t.k = 1; t.sd = .37; t.c = [.09, .1, .12]; }      // (black openings: glass with rooms behind)
      if (GL) { t.k = -3; const q = [GL.getX(i), GL.getY(i), GL.getZ(i)], b = Math.max(...q, .01); t.c = q.map((x) => x / b); }
      T.push(t);
    }
  }
  if (!T.length) return null; const c = [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2], n = T.length * 3, far = Math.max(hi[0] - lo[0], hi[1] - lo[1]) / 2, sc = far > 320 || coarse ? 20 : 100, p = new Int16Array(n * 3), nn = new Int8Array(n * 3), col = new Uint8Array(n * 3), F = [];
  const walls = new Map();   // windows run along a wall from its own corner: walls that lie in one plane are one wall
  T.forEach((t, i) => { if (t.k > 0) { const [a, , b] = t.n[0], key = `${Math.round(a * 40)},${Math.round(b * 40)},${Math.round((t.p[0][0] * a + t.p[0][2] * b) * 2)},${t.k}`, w = walls.get(key) || walls.set(key, { u0: 1e9, u1: -1e9, y0: 1e9, y1: -1e9, a, b, k: t.k, sd: t.sd, id: walls.size }).get(key); for (const q of t.p) { const u = q[0] * -b + q[2] * a; w.u0 = Math.min(w.u0, u); w.u1 = Math.max(w.u1, u); w.y0 = Math.min(w.y0, q[1]); w.y1 = Math.max(w.y1, q[1]); } t.w = w.id; } });
  const wall = [...walls.values()], face = new Int16Array(T.length);
  T.forEach((t, i) => { face[i] = t.k > 0 ? t.w + 1 : t.k < 0 ? -1 : 0; for (let j = 0; j < 3; j++) { const q = i * 3 + j; p[q * 3] = Math.round((t.p[j][0] - c[0]) * sc); p[q * 3 + 1] = Math.round((t.p[j][1] - (yAbs ? 200 : 0)) * sc); p[q * 3 + 2] = Math.round((t.p[j][2] - c[1]) * sc); for (let e = 0; e < 3; e++) { nn[q * 3 + e] = Math.round(t.n[j][e] * 127); col[q * 3 + e] = Math.round(255 * Math.min(1, srgb(Math.max(0, t.c[e])))); } } });
  const [lat, lon] = back(...c), R = (x) => +x.toFixed(2);
  out[id] = { lat, lon, ...(yAbs ? { yAbs: 200 } : {}), s: sc, tris: T.length, bin: { p, n: nn, c: col, f: face }, walls: wall.map((w) => [w.k, R(w.sd), R(-w.b), R(w.a), R(w.u0 - (c[0] * -w.b + c[1] * w.a)), R(w.u1 - w.u0), R(w.y0 - (yAbs ? 200 : 0)), R(w.y1 - w.y0)]),
    lights: glows.map((g) => [R(g.x - c[0]), R(g.y - (yAbs ? 200 : 0)), R(g.z - c[1]), Math.min(9, g.size || 3), g.color || '#fff1d0']), claims, half: [R((hi[0] - lo[0]) / 2), R((hi[1] - lo[1]) / 2)] };
  console.log(id.padEnd(34), String(T.length).padStart(6), 'triangles', wall.length, 'walls', glows.length, 'lights', `${Math.round(hi[0] - lo[0])} × ${Math.round(hi[1] - lo[1])} m`); return out[id];
}
const slug = (s) => s.toLowerCase().replace(/&/g, 'and').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, ''), meshesOf = (g) => { const a = []; g.traverse((o) => o.isMesh && a.push(o)); return a; };
const ringLL = (r) => r.map((p) => back(p.x, p.z)), lonely = /Homestead|Waterfront|Carrie|Sandcastle|Zoo|Highland|Union Project|East Liberty/;

const HEROES = H.heroes.filter((h) => !lonely.test(h.name) && !['fort'].includes(h.model)), CH = { josaphat: { look: 'ihm', style: { wall: '#c7a873', towerM: 40, crown: 'onion', crownM: 12 } } };
for (const l of H.landmarks) if (CH[l.model]) { const F = frameOf(orient(l.ring.map(([a, o]) => proj.toLocal(a, o)))); HEROES.push({ model: 'church', name: l.label, ...CH[l.model], lat: l.center[0], lon: l.center[1], lengthM: F.hl * 2, widthM: F.hw * 2, axisDeg: Math.atan2(F.u.x, -F.u.z) * 180 / Math.PI }); }
for (const h of HEROES) { const c = host(true); c.route.scene.heroes = [{ ...h, obelisk: null }];      // (the great tree stands in the obelisk's place)
  try { buildHeroes(c); } catch (e) { console.log('!!', h.name, e.message); continue; } pack(slug(h.name), meshesOf(c.group), c.glows, { claims: c.buildings.filter((b) => b.hero).map((b) => ringLL(b.ring)) }); }
for (const l of H.landmarks) { if (lonely.test(l.label) || CH[l.model] || l.model === 'reservoir' || l.model === 'unionproject') continue; const c = host(true); try { buildPghLandmarks(c, { landmarks: [l] }); } catch (e) { console.log('!!', l.label, e.message); continue; } pack(slug(l.label), meshesOf(c.group), c.glows, { claims: l.ring ? [l.ring] : [] }); }
const PLACES = read('tools/sources/pittsburgh-places.json');      // (outlines the map data had lost, the inclines' whole tracks: OpenStreetMap)
for (const s0 of H.stadiums) { const s = { ...s0, ...(PLACES.stadiums[s0.name] || {}) }; const c = host(true); buildPghLandmarks(c, { stadiums: [s] }); pack(slug(s.name), meshesOf(c.group), c.glows, { claims: [s.ring] }); }
for (const q of PLACES.inclines) { const c = host(false); buildPghLandmarks(c, { inclines: [q] }).tick(11); pack(slug(q.name), meshesOf(c.group), c.glows, { yAbs: true }); }
{ const c = host(false); buildPghLandmarks(c, { overlooks: H.overlooks }); pack('grandview-overlooks', meshesOf(c.group), c.glows, { yAbs: true }); }

// the bridges: those the lap rides are built round its own deck, the others whole on the map's line
const pts = [...readFileSync(`routes/parks/${LAP.gpx}.gpx`, 'utf8').matchAll(/lat="([\d.-]+)" lon="([\d.-]+)"><ele>([\d.-]+)/g)].map((m) => ({ ...proj.toLocal(+m[1], +m[2]), y: +m[3] }));
const RIDDEN = JSON.parse(execFileSync('python3', ['-c', `import sys,json; sys.path.insert(0,"tools"); import ${LAP.road} as r; print(json.dumps(r.lap()[3]))`])).sort((a, b) => a[0] - b[0]), NAMES = LAP.names;
const edge = (id, name, a, b, decks) => { const q = pts.slice(a, b + 1), Fa = (f) => Float64Array.from(q, f); return { id, name, kind: 'primary', n: q.length - 1, x: Fa((p) => p.x), z: Fa((p) => p.z), ele: Fa((p) => p.y), bridges: decks }; };
const cuts = [0, ...RIDDEN.flatMap(([a, b]) => [Math.floor(a / 10), Math.ceil(b / 10)]), pts.length - 1], edges = []; for (let i = 0; i + 1 < cuts.length; i++) edges.push(edge(`e${i}`, i % 2 ? NAMES[(i - 1) / 2] : 'road', cuts[i], cuts[i + 1], i % 2 ? [[0, cuts[i + 1] - cuts[i]]] : []));
const near = (p) => Math.min(...pts.filter((_, i) => i % 6 === 0).map((q) => Math.hypot(q.x - p.x, q.z - p.z)));
for (const b of B.bridges) {
  if (!b.path?.length || Math.min(...b.path.map(([a, o]) => near(proj.toLocal(a, o)))) > 1500 || /Glenwood|Homestead|Highland|Fleming|Brilliant|Davis/.test(b.name)) continue;
  const world = { proj, G: { edges, byId: new Map(edges.map((e) => [e.id, e])) }, _groundH: ground, poolAt: () => POOL, waterY: POOL, wOf: () => 13, widths: {}, mats: {}, json: {}, qualityKey: 'balanced', profile: {}, disposables: new Set(), own: (x) => x };
  try { const r = buildGraphBridges(world, { ...B, bridges: [b] }); r.tick(new THREE.Vector3(), 1e9); pack(`bridge-${slug(b.name.split(';')[0])}`, meshesOf(r.group).filter((m) => !/approaches/.test(m.name)), r.glows || [], { yAbs: true, least: NAMES.includes(b.name) ? .12 : Math.min(...b.path.map(([a, o]) => near(proj.toLocal(a, o)))) > 350 ? .8 : .4, coarse: !NAMES.includes(b.name) }); } catch (e) { console.log('!!', b.name, e.message.slice(0, 160)); }
}
// one file: how long the words are, the words (JSON), then every thing's faces — places (int16 × 9 a face), whose wall (int16), normals and colours (one a face where all three corners agree)
mkdirSync('models/pittsburgh', { recursive: true }); const parts = []; let at = 0; const put = (a) => { const b = Buffer.from(a.buffer, a.byteOffset, a.byteLength), pad = (2 - b.length % 2) % 2, o = at; parts.push(b, Buffer.alloc(pad)); at += b.length + pad; return o; };
// places as they squeeze best: a face's first corner from the last face's, its others from the first, number by number, low bytes and high bytes apart
const squeeze = (p) => { const n = p.length / 9, r = new Uint8Array(p.length * 2); for (let e = 0; e < 9; e++) for (let i = 0; i < n; i++) { const v = p[i * 9 + e], d = (e < 3 ? v - (i ? p[(i - 1) * 9 + e] : 0) : v - p[i * 9 + e % 3]) & 65535, z = ((d << 1) ^ (d & 32768 ? 65535 : 0)) & 65535; r[e * n + i] = z & 255; r[p.length + e * n + i] = z >> 8; } return r; };
const one = (a) => { const n = a.length / 9; for (let i = 0; i < n; i++) for (let e = 0; e < 3; e++) if (Math.abs(a[i * 9 + e] - a[i * 9 + 3 + e]) > 2 || Math.abs(a[i * 9 + e] - a[i * 9 + 6 + e]) > 2) return null; const r = new a.constructor(n * 3); for (let i = 0; i < n; i++) for (let e = 0; e < 3; e++) r[i * 3 + e] = a[i * 9 + e]; return r; };
for (const a of Object.values(out)) { const { p, n, c, f } = a.bin, n1 = one(n), c1 = one(c); delete a.bin; Object.assign(a, { at: { p: put(squeeze(p)), f: put(f), n: put(n1 || n), c: put(c1 || c) }, ...(n1 ? { n1: 1 } : {}), ...(c1 ? { c1: 1 } : {}) }); }
const head = Buffer.from(JSON.stringify({ format: 'bikefree-baked-2', note: 'Pittsburgh’s landmarks, bridges and stadiums: tools/bake_pittsburgh_landmarks.mjs', assets: out })), pad = Buffer.alloc((4 - (head.length % 4)) % 4, 32), size = Buffer.alloc(4); size.writeUInt32LE(head.length + pad.length);
const raw = Buffer.concat([size, head, pad, ...parts]), gz = gzipSync(raw, { level: 9 }); writeFileSync(`models/pittsburgh/${LAP.out}.bin.gz`, gz); console.log(Object.keys(out).length, 'things', Object.values(out).reduce((t, a) => t + a.tris, 0), 'faces,', (raw.length / 1e6).toFixed(1), 'MB,', (gz.length / 1e6).toFixed(2), 'MB on the wire');
