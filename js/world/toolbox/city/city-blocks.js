// City blocks: a modern city's buildings drawn from the map's own outlines, one material for all of them. [tokyo marquee, 19 Dec 2026]
// (owner: "The city feels poor. Building variety, accuracy etc isn't good … Cities and buildings are clearly lagging")
//
//   "cityBlocks": { "dusk": 0–1, "zones": [{ fromM, toM, side?, "kind": "ginza" | "marunouchi" | "government" | "quarter" | "hibiya", minM, maxM }],
//                   "infill": [{ fromM, toM, side }], "special": [{ lat, lon, kind, h, wall }], "names": […], "sky": { top, horizon } }
//
// Where the old way put a handful of models along the road, every footprint here becomes its own building: its real outline and, where the map has it, its
// real height (else the street's: zones' minM–maxM, by the size of its plot). The look comes from the fragment shader: curtain wall, punched stone, ribbon
// windows, stone fins, a luxury shop's patterned skin, balconied flats; behind each lit pane a room with depth (interior mapping), on each dark one the sky.
// So no wall is ever blank, no two are the same, and a chunk of city is one draw call. Relief near the road (fins, ledges, balconies, cornices) is geometry.
//   const plan = planCity(buildings, index, cfg, toLocal)      pure: [{ pts, H, podium, type, … }]
//   const city = new CityBlocks(parent, plan, { heightAt, cfg, low })        city.dispose()
import * as THREE from '../../../../vendor/three.js';
import { anchor } from '../core/shader-patch.js';
import { releaseAfterUpload } from '../core/release.js';

export const FACADE = { plain: 0, curtain: 1, punched: 2, ribbon: 3, fins: 4, skin: 5, flats: 6 };
const h01 = (a, b = 0) => { const s = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return s - Math.floor(s); };
const pick = (list, r) => list[Math.min(list.length - 1, Math.floor(r * list.length))];
const area2 = (p) => { let a = 0; for (let i = 0; i < p.length; i++) { const [x, z] = p[i], [u, w] = p[(i + 1) % p.length]; a += x * w - u * z; } return a; };
const inside = (x, z, pts) => { let c = false; for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) { const [a, b] = pts[i], [d, e] = pts[j]; if ((b > z) !== (e > z) && x < (d - a) * (z - b) / (e - b) + a) c = !c; } return c; };

// what each quarter is built of: facade kinds (weighted), walls, trims, storey and bay, how much is lit
const STONE = ['#cfc7b6', '#bdb5a5', '#d9d3c5', '#a79f92', '#b7a68f', '#c9b79d'], COOL = ['#a9b0b4', '#8f989e', '#c4c8c9', '#7b858c', '#6b747b'], TILE = ['#8a6a58', '#a98d78', '#7c5548', '#d8cdbb', '#e4ded2', '#94887c', '#5f5b58'];
export const KINDS = {
  ginza: { mix: [[1, .24], [5, .26], [3, .16], [2, .18], [4, .16]], walls: [...STONE, ...COOL, '#2f3336', '#ece8e0', '#e9e4da'], minM: 30, maxM: 56, fh: 3.9, shop: 1, lit: .6, warm: .75, blades: .8 },
  pencil: { mix: [[2, .34], [3, .3], [1, .2], [6, .16]], walls: [...TILE, ...COOL, '#e8e4da'], minM: 20, maxM: 36, fh: 3.4, shop: .9, lit: .5, warm: .7, blades: .95 },
  marunouchi: { mix: [[4, .5], [1, .3], [2, .2]], walls: STONE, minM: 60, maxM: 150, fh: 4.1, shop: .75, lit: .62, warm: .4, blades: 0, podium: 31 },
  hibiya: { mix: [[4, .3], [1, .3], [2, .3], [3, .1]], walls: [...STONE, ...COOL], minM: 34, maxM: 90, fh: 3.9, shop: .6, lit: .55, warm: .6, blades: .1 },
  government: { mix: [[2, .55], [4, .3], [3, .15]], walls: ['#c9bfae', '#b8b0a3', '#a3998b', '#d4cdbf'], minM: 24, maxM: 50, fh: 4, shop: 0, lit: .45, warm: .45, blades: 0 },
  quarter: { mix: [[6, .5], [2, .25], [3, .25]], walls: TILE, minM: 15, maxM: 38, fh: 3.1, shop: .3, lit: .42, warm: .85, blades: .15 },
  small: { mix: [[2, 1]], walls: [...TILE, ...STONE], minM: 4, maxM: 9, fh: 3.1, shop: 0, lit: .3, warm: .9, blades: 0 },
};
const TRIM = ['#2b2f33', '#4a4f53', '#83888a', '#c9c6be', '#5b4a3c', '#1f2a33'];

const typeOf = (mix, r) => { let t = 0; for (const [k, w] of mix) if ((t += w) >= r) return k; return mix[0][0]; };
/** Walls moved in by d m (a tower over its podium): every corner along its bisector; null when the plan is too small or folds. */
export function inset(pts, d) {
  const n = pts.length, out = [], s = area2(pts) > 0 ? 1 : -1;
  for (let i = 0; i < n; i++) {
    const a = pts[(i + n - 1) % n], b = pts[i], c = pts[(i + 1) % n], l1 = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, l2 = Math.hypot(c[0] - b[0], c[1] - b[1]) || 1;
    const n1 = [-(b[1] - a[1]) / l1 * s, (b[0] - a[0]) / l1 * s], n2 = [-(c[1] - b[1]) / l2 * s, (c[0] - b[0]) / l2 * s], k = 1 + n1[0] * n2[0] + n1[1] * n2[1]; if (k < .25) return null;
    out.push([b[0] + (n1[0] + n2[0]) / k * d, b[1] + (n1[1] + n2[1]) / k * d]);
  }
  const A = area2(out) * s; return A > 160 && A > Math.abs(area2(pts)) * .3 && out.every(([x, z]) => inside(x, z, pts)) ? out : null;
}
/** The smallest rectangle round a plan. */
function box(pts) {
  let best = null;
  for (let i = 0; i < pts.length; i++) {
    const [a, b] = pts[i], [c, d] = pts[(i + 1) % pts.length], L = Math.hypot(c - a, d - b); if (L < 1) continue;
    const ux = (c - a) / L, uz = (d - b) / L; let u0 = 1e9, u1 = -1e9, v0 = 1e9, v1 = -1e9; for (const [x, z] of pts) { const u = x * ux + z * uz, v = -x * uz + z * ux; u0 = Math.min(u0, u); u1 = Math.max(u1, u); v0 = Math.min(v0, v); v1 = Math.max(v1, v); }
    const A = (u1 - u0) * (v1 - v0); if (!best || A < best.A) { const cu = (u0 + u1) / 2, cv = (v0 + v1) / 2; best = { A, x: cu * ux - cv * uz, z: cu * uz + cv * ux, ux, uz, w: u1 - u0, d: v1 - v0 }; }
  }
  return best;
}
const rect = (x, z, ux, uz, w, d) => [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => [x + ux * a * w / 2 - uz * b * d / 2, z + uz * a * w / 2 + ux * b * d / 2]);
/** Corners nearly in line and slivers taken out, so a wall is one wall. */
function tidy(pts) {
  let p = pts.map((q) => [q[0], q[1]]); for (let cut = true; cut && p.length > 3;) { cut = false; for (let i = 0; i < p.length && p.length > 3; i++) { const a = p[(i + p.length - 1) % p.length], b = p[i], c = p[(i + 1) % p.length], L = Math.hypot(c[0] - a[0], c[1] - a[1]) || 1, off = Math.abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])) / L; if (off < .22 || Math.hypot(b[0] - a[0], b[1] - a[1]) < .3) { p.splice(i, 1); cut = true; } } }
  return area2(p) > 0 ? p : p.reverse();
}

/** The road's side and distance at a point: lat + right of the way. */
function beside(index, x, z, r = 400) {
  const n = index.nearest(x, z, r); if (!n) return null; const N = index.xs.length, a = Math.max(0, n.i - 1), b = Math.min(N - 1, n.i + 1), tx = index.xs[b] - index.xs[a], tz = index.zs[b] - index.zs[a], L = Math.hypot(tx, tz) || 1;
  return { d: n.d, i: n.i, lat: ((x - index.xs[n.i]) * -tz + (z - index.zs[n.i]) * tx) / L, tx: tx / L, tz: tz / L };
}

export function planCity(buildings, index, cfg = {}, toLocal = null, dist = null) {
  const out = [], zones = cfg.zones || [], at = (i) => dist ? dist[i] : i * 10;
  const zoneAt = (s, lat) => zones.find((z) => s >= z.fromM && s < z.toM && (!z.side || (z.side === 'left') === (lat < 0))) || { kind: 'pencil' };
  const specials = (cfg.special || []).map((q) => ({ ...q, ...(toLocal && q.lat != null ? toLocal(q.lat, q.lon) : {}) }));
  for (const b of buildings) {
    const pts = tidy(b.pts), A = area2(pts) / 2; if (A < 14) continue;
    let near = 1e9; for (let i = 0; i < pts.length; i++) { const [x, z] = pts[i], [u, w] = pts[(i + 1) % pts.length]; for (const q of [0, .5]) { const n = index.nearest(x + (u - x) * q, z + (w - z) * q, 260); if (n) near = Math.min(near, n.d); } }
    const r = beside(index, b.x, b.z) || { lat: 0, i: 0 }, s = at(r.i), zn = zoneAt(s, r.lat), sd = h01(b.x * .37, b.z * .73), sp = specials.find((q) => inside(q.x, q.z, pts) || Math.hypot(q.x - b.x, q.z - b.z) < (q.r || 4));
    let kind = zn.kind; if (kind === 'ginza' && near > 30) kind = 'pencil'; if (A < 45 && !sp) { if (near < 34 && ['ginza', 'pencil', 'hibiya', 'marunouchi'].includes(kind)) continue; kind = 'small'; }   // (the map's sheds on a city pavement are subway stairs and kiosks)
    const K = KINDS[sp?.style || kind], said = b.height > 3 ? b.height : b.levels > 0 ? b.levels * K.fh + 1.5 : 0, size = Math.min(1, Math.sqrt(A) / (kind === 'marunouchi' ? 60 : 26));
    const lo = zn.minM && kind !== 'small' && kind === zn.kind ? zn.minM : K.minM, hi = zn.maxM && kind !== 'small' && kind === zn.kind ? zn.maxM : K.maxM;
    let H = sp?.h || (said && !(b.levels >= 20 && !(b.height > 3) && kind === 'marunouchi') ? said : lo + (hi - lo) * Math.min(1, .55 * size + .55 * sd * (.4 + .6 * size))); if (b.kind === 'shed' || b.kind === 'garage') H = Math.min(H, said || 5);
    out.push({ pts, A, x: b.x, z: b.z, s, lat: r.lat, near, H, kind, K, sd, special: sp || null, type: sp?.type ?? (H < 7 ? 2 : typeOf(K.mix, h01(b.z * .51, b.x * .17))), name: b.name || '' });
  }
  // plots the map leaves empty along a street that has none empty
  for (const f of cfg.infill || []) {
    const sgn = f.side === 'left' ? -1 : 1, front = f.lat || 15; let s = f.fromM, k = 0;
    while (s < f.toM - 7) {
      const w = Math.min(f.toM - s, (f.widths || [9, 14, 11, 18, 8])[k++ % (f.widths?.length || 5)]), d = 15 + 8 * h01(s, 3), i = dist ? Math.max(1, dist.findIndex((q) => q >= s + w / 2)) : Math.round((s + w / 2) / 10), a = Math.max(0, i - 1), b = Math.min(index.xs.length - 1, i), g = dist ? (s + w / 2 - dist[a]) / Math.max(.1, dist[b] - dist[a]) : 0;
      const tx0 = index.xs[b] - index.xs[a], tz0 = index.zs[b] - index.zs[a], L = Math.hypot(tx0, tz0) || 1, tx = tx0 / L, tz = tz0 / L, cx = index.xs[a] + tx0 * g - tz * sgn * (front + d / 2), cz = index.zs[a] + tz0 * g + tx * sgn * (front + d / 2), pts = tidy(rect(cx, cz, tx, tz, w - .15, d));
      const probes = [[cx, cz], ...pts, ...pts.map((p) => [(p[0] + cx) / 2, (p[1] + cz) / 2])], hit = out.some((o) => Math.hypot(o.x - cx, o.z - cz) < 90 && probes.some(([x, z]) => inside(x, z, o.pts))), n = index.nearest(cx, cz, 60);
      if (!hit && n && n.d > front + 2) { const kind = f.kind || 'pencil', K = KINDS[kind], sd = h01(cx, cz); out.push({ pts, A: w * d, x: cx, z: cz, s, lat: sgn * (front + d / 2), near: front, H: K.minM + (K.maxM - K.minM) * (.2 + .8 * sd), kind, K, sd, special: null, type: typeOf(K.mix, h01(cz, cx)), name: '' }); }
      s += w;
    }
  }
  // which walls are party walls (a neighbour stands against them), and which look on the ridden road
  const G = 40, grid = new Map(), key = (x, z) => `${Math.floor(x / G)},${Math.floor(z / G)}`; for (const b of out) { const x0 = Math.min(...b.pts.map((p) => p[0])), x1 = Math.max(...b.pts.map((p) => p[0])), z0 = Math.min(...b.pts.map((p) => p[1])), z1 = Math.max(...b.pts.map((p) => p[1])); for (let i = Math.floor(x0 / G); i <= Math.floor(x1 / G); i++) for (let j = Math.floor(z0 / G); j <= Math.floor(z1 / G); j++) { const k = `${i},${j}`; (grid.get(k) || grid.set(k, []).get(k)).push(b); } }
  for (const b of out) b.walls = b.pts.map(([x, z], i) => {
    const [u, w] = b.pts[(i + 1) % b.pts.length], L = Math.hypot(u - x, w - z), nx = (w - z) / L, nz = -(u - x) / L, mx = (x + u) / 2, mz = (z + w) / 2; let cover = 0, top = 0;
    for (const q of [.15, .5, .85]) { const px = x + (u - x) * q + nx * 1.1, pz = z + (w - z) * q + nz * 1.1, n = (grid.get(key(px, pz)) || []).find((o) => o !== b && inside(px, pz, o.pts)); if (n) { cover++; top = Math.max(top, n.H); } }
    const r = beside(index, mx, mz, 90), front = !!r && r.d < 46 && (nx * (index.xs[r.i] - mx) + nz * (index.zs[r.i] - mz)) / (r.d || 1) > .55;
    return { x, z, u, w, L, nx, nz, party: cover >= 2, top, front };
  });
  return out;
}

// ---------------------------------------------------------------------------------------------------------------- geometry
class Skin {
  constructor() { this.p = []; this.n = []; this.c = []; this.t = []; this.f = []; this.b = []; this.g = []; this.i = []; }
  v(x, y, z, n, c, t, f, b, g, seq = true) { if (seq) this.i.push(this.p.length / 3); this.p.push(x, y, z); this.n.push(n[0], n[1], n[2]); this.c.push(c.r, c.g, c.b); this.t.push(t.r, t.g, t.b); this.f.push(f[0], f[1], f[2], f[3]); this.b.push(b[0], b[1], b[2], b[3]); this.g.push(g[0], g[1], g[2], g[3]); }
  /** a wall from a to b (outside on the right hand of a→b in plan), y0–y1; v counted from base */
  wall(ax, az, bx, bz, y0, y1, base, c, t, B, G, u0 = 0, total = 0, Htot = 0) {
    const L = Math.hypot(bx - ax, bz - az); if (L < .05 || y1 - y0 < .05) return; const n = [(bz - az) / L, 0, -(bx - ax) / L], W = total || L, H = Htot || y1 - base, F = (u, y) => [u0 + u, y - base, W, H];
    const q = [[ax, y0, az, 0], [ax, y1, az, 0], [bx, y1, bz, L], [bx, y0, bz, L]]; const o = this.p.length / 3; for (const [x, y, z, u] of q) this.v(x, y, z, n, c, t, F(u, y), B, G, false); this.i.push(o, o + 1, o + 2, o, o + 2, o + 3);
  }
  flat(pts, y, c, up = true) {
    const tri = THREE.ShapeUtils.triangulateShape(pts.map(([x, z]) => new THREE.Vector2(x, z)), []), n = [0, up ? 1 : -1, 0], O = [0, 0, 0, 0];
    for (const [i, j, k] of tri) { const [a, b, d] = [pts[i], pts[j], pts[k]], cw = (b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0]) > 0; for (const q of (cw === up ? [a, d, b] : [a, b, d])) this.v(q[0], y, q[1], n, c, c, [q[0], q[1], 1, 1], [-1, 0, 1, 1], O); }
  }
  /** a plain box on plan corners */
  prism(pts, y0, y1, c, top = true, under = false) { for (let i = 0; i < pts.length; i++) { const a = pts[i], b = pts[(i + 1) % pts.length]; this.wall(a[0], a[1], b[0], b[1], y0, y1, y0, c, c, [0, 0, 1, 1], [0, 0, 0, 0]); } top && this.flat(pts, y1, c); under && this.flat(pts, y0, c, false); }
  /** a box standing out from a wall: from u0 to u1 along it, out m deep */
  out(w, u0, u1, y0, y1, d, c, ends = true) {
    const ux = (w.u - w.x) / w.L, uz = (w.w - w.z) / w.L, P = (u, o) => [w.x + ux * u + w.nx * o, w.z + uz * u + w.nz * o], a = P(u0, d), b = P(u1, d), a0 = P(u0, 0), b0 = P(u1, 0), B = [0, 0, 1, 1], G = [0, 0, 0, 0];
    this.wall(a[0], a[1], b[0], b[1], y0, y1, y0, c, c, B, G); if (ends) { this.wall(a0[0], a0[1], a[0], a[1], y0, y1, y0, c, c, B, G); this.wall(b[0], b[1], b0[0], b0[1], y0, y1, y0, c, c, B, G); }
    this.flat([a0, b0, b, a], y1, c); this.flat([a0, b0, b, a], y0, c, false);
  }
  build() { const g = new THREE.BufferGeometry(), A = (k, a, n) => g.setAttribute(k, new THREE.BufferAttribute(new Float32Array(a), n)); A('position', this.p, 3); A('aB', this.b, 4);
    // (packed: 52 bytes a corner, four corners a wall — a phone holds the whole city in about 25 MB)
    const N = this.p.length / 3, B8 = (k, src, n, f) => { const a = new Uint8Array(N * 4); for (let i = 0; i < N; i++) for (let j = 0; j < n; j++) a[i * 4 + j] = Math.max(0, Math.min(255, Math.round(f(src[i * n + j], j) * 255))); g.setAttribute(k, new THREE.BufferAttribute(a, 4, true)); }, sq = (v) => Math.sqrt(Math.max(0, v) / 1.6);
    B8('color', this.c, 3, sq); B8('aTrim', this.t, 3, sq); B8('aG', this.g, 4, (v, j) => j === 0 ? v / 12 : j === 3 ? v / 15 : v); const n8 = new Int8Array(N * 4); for (let i = 0; i < N; i++) for (let j = 0; j < 3; j++) n8[i * 4 + j] = Math.round(this.n[i * 3 + j] * 127); g.setAttribute('normal', new THREE.BufferAttribute(n8, 4, true));
    const uv = new Float32Array(N * 2); for (let i = 0; i < N; i++) { uv[i * 2] = this.f[i * 4]; uv[i * 2 + 1] = this.f[i * 4 + 1]; } g.setAttribute('aF', new THREE.BufferAttribute(uv, 2)); g.setIndex(N > 65535 ? new THREE.BufferAttribute(new Uint32Array(this.i), 1) : new THREE.BufferAttribute(new Uint16Array(this.i), 1)); g.computeBoundingSphere(); return releaseAfterUpload(g); }
}

const GLSL = `
  float cb1(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
  float cbBand(float x, float a, float b, float w) { return clamp((x - a) / w + .5, 0., 1.) - clamp((x - b) / w + .5, 0., 1.); }
  vec3 cbFascia(float i) { return i < .5 ? vec3(.012, .013, .016) : i < 1.5 ? vec3(.85, .82, .74) : i < 2.5 ? vec3(.27, .012, .018) : i < 3.5 ? vec3(.014, .036, .08) : i < 4.5 ? vec3(.017, .05, .042) : i < 5.5 ? vec3(.07, .042, .023) : i < 6.5 ? vec3(.7, .61, .48) : vec3(.024, .024, .03); }
  vec3 cbSky(vec3 r) { vec3 c = mix(uCbHorizon, uCbTop, smoothstep(0., .65, r.y)); float roof = .1 + .16 * cb1(floor(vec2(atan(r.x, r.z) * 14.)) + 3.); return mix(c * .22, c, smoothstep(roof - .02, roof + .02, r.y)); }
  // a shop keeps to a few colours of its own: wood and cream, a house colour, black, gilt
  vec3 cbGoods(float i) { float k = floor(fract(i) * 6.); return k < 1. ? vec3(.62, .5, .36) : k < 2. ? vec3(.78, .74, .66) : k < 3. ? vec3(.1, .1, .12) : k < 4. ? vec3(.5, .16, .15) : k < 5. ? vec3(.2, .28, .38) : vec3(.66, .52, .22); }
  vec3 cbShelf(vec2 p, vec3 wall, float seed) {                                  // shelves to 2.2 m, their goods in groups, light under each board; over them a panel
    if (p.y > 2.35) return wall * 1.15; float bay = floor(p.x / 1.35), open = step(.22, cb1(vec2(bay, seed * 61.))), row = floor(p.y / .48), fy = fract(p.y / .48), side = step(.06, fract(p.x / 1.35)); vec2 cell = vec2(floor(p.x / .19), row); float r = cb1(cell + seed * 17.), hh = .35 + .5 * cb1(cell + 5.), item = step(fy, hh) * step(.12, r) * step(.14, fract(p.x / .19));
    vec3 c = wall * (.75 + .5 * fy); c = mix(c, cbGoods(seed * 5. + floor(cb1(vec2(bay, row) + seed) * 2.4) / 6.) * (.65 + .5 * r), item * .85); c = mix(c, wall * 1.7, step(.9, fy)); return mix(wall * .9, c, open * side); }
  // a room behind the pane: p where the ray comes in (m, from the pane's lower left), d its way (z into the house), size of the room
  vec3 cbRoom(vec3 p, vec3 d, vec3 S, float seed, float warm, float shop) {
    vec3 k = (step(0., d) * S - p) / (d + sign(d) * 1e-4 + 1e-5); k.z = (S.z - p.z) / max(d.z, .03);
    float t = min(k.x, min(k.y, k.z)); vec3 h = p + d * t; vec3 lamp = mix(vec3(.86, .95, 1.), vec3(1., .78, .5), warm);
    vec3 wall = mix(vec3(.78, .76, .72), vec3(.8, .62, .44), step(.6, fract(seed * 7.1)) * .8), c; float deep = h.z / S.z;
    if (t == k.y) { if (d.y > 0.) { vec2 g = abs(fract(h.xz / vec2(1.5, 1.2)) - .5); c = wall * .5 + lamp * 1.9 * step(g.x, .34) * step(g.y, .13); } else c = wall * .2 * (.7 + .5 * step(.5, fract(h.x * .8 + h.z * .8))); }
    else if (t == k.z) { c = wall * (.62 - .2 * h.y / S.y); c = shop > .5 ? cbShelf(vec2(h.x, h.y), c, seed) : c * mix(1., .5 + .7 * cb1(vec2(floor(h.x * 1.6), floor(h.y * 2.) + seed * 91.)), step(h.y, S.y * .5)); }
    else { c = wall * .44; c = shop > .5 ? cbShelf(vec2(h.z + 3., h.y), c, seed + .37) : c * mix(1., .6 + .5 * cb1(vec2(floor(h.z * 1.2) + seed * 31., floor(h.y * 1.4))), step(h.y, S.y * .55)); }
    // someone or something standing there: a dark or bright shape between the pane and the back
    float z1 = S.z * (.3 + .3 * fract(seed * 3.3)), tt = (z1 - p.z) / max(d.z, .03); if (tt < t) { vec3 q = p + d * tt; float n = floor(q.x / .85), r = cb1(vec2(n, seed * 57.)), x = abs(fract(q.x / .85) - .5) * .85, hh = shop > .5 ? 1.25 + .5 * r : .9 + .8 * r; if (r > .45 && q.y < hh && x < (q.y > hh - .28 ? .11 : .23)) c = shop > .5 ? mix(vec3(.16, .15, .16), cbGoods(r * 3.1 + seed), .6) * .8 : vec3(.11, .12, .15); }
    return max(c, 0.) * lamp * mix(1.3, .7, deep); }`;

export function cityMaterial(cfg = {}, low = false) {
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .86, metalness: 0 }), sky = cfg.sky || {};
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, { uCbDusk: { value: cfg.dusk ?? 0 }, uCbTop: { value: new THREE.Color(sky.top || '#3f6fb0') }, uCbHorizon: { value: new THREE.Color(sky.horizon || '#c9d6e4') } });
    s.vertexShader = s.vertexShader.replace(anchor('#include <common>'), '#include <common>\nattribute vec4 aTrim; attribute vec2 aF; attribute vec4 aB; attribute vec4 aG; varying vec3 vCt; varying vec2 vF; flat varying vec4 vB; flat varying vec4 vG; varying vec3 vCw; varying vec3 vCn;')
      .replace(anchor('#include <begin_vertex>'), '#include <begin_vertex>\nvCt = aTrim.rgb * aTrim.rgb * 1.6; vF = aF; vB = aB; vG = aG * vec4(12., 1., 1., 15.); vCw = (modelMatrix * vec4(position, 1.)).xyz; vCn = normal;');
    s.fragmentShader = s.fragmentShader.replace(anchor('#include <common>'), `#include <common>\nuniform float uCbDusk; uniform vec3 uCbTop; uniform vec3 uCbHorizon; varying vec3 vCt; varying vec2 vF; flat varying vec4 vB; flat varying vec4 vG; varying vec3 vCw; varying vec3 vCn;\n${GLSL}`)
      .replace(anchor('#include <color_fragment>'), `#include <color_fragment>
      vec3 cbGlow = vec3(0.); float cbGlass = 0.;
      { float ty = vB.x, sd = vB.y, fh = vB.z, bw = vB.w, gh = vG.x, lit = vG.y, warm = vG.z, shop = floor(vG.w + .5), u = vF.x, v = vF.y, pu = max(fwidth(u), .002), pv = max(fwidth(v), .002);
        diffuseColor.rgb *= diffuseColor.rgb * 1.6; vec3 wallC = diffuseColor.rgb, N = normalize(vCn), D = normalize(vCw - cameraPosition), T = vec3(-N.z, 0., N.x); float dist = length(vCw - cameraPosition);
        if (ty < -.5) { diffuseColor.rgb *= .8 + .3 * cb1(floor(vF * .6)); }                                   // a roof: its sheets
        else if (ty > .5) {
          bool ground = v < gh; float y = ground ? v : v - gh, F = ground ? gh : fh, fl = ground ? -1. : floor(y / fh), fv = ground ? v : y - fl * fh, col = floor(u / bw), fu = u - col * bw, id = cb1(vec2(col * 1.7 + sd * 311., fl * 3.1 + sd * 97.)), idf = cb1(vec2(fl, sd * 173.));
          float g = 0., far = smoothstep(.16, .5, max(pu / bw, pv / fh) * 1.15), on; vec3 W = wallC;
          W *= .93 + .12 * cb1(vec2(floor(u / .9), floor(v / .45)) + sd * 20.) * (1. - smoothstep(.1, .5, pu));              // stones or tiles, each its own shade
          W *= 1. - .25 * smoothstep(1.2, 0., v); W *= 1. - .12 * cb1(vec2(floor(u * 1.5), sd * 9.)) * smoothstep(0., 14., v) * smoothstep(.6, .1, pu);   // the foot's grime, rain streaks
          float cx = 0., x0 = 0., x1 = bw, y0 = 0., y1 = F;
          if (ground) {
            if (shop > .5) { vec3 fcol = cbFascia(shop - 1.); float pier = .22; x0 = pier; x1 = bw - pier; y0 = .28; y1 = gh - 1.15; g = cbBand(fu, x0, x1, pu) * cbBand(fv, y0, y1, pv);
              float m1 = cbBand(fv, gh - 2.1, gh - 2.02, pv) + cbBand(fu, bw * .5 - .03, bw * .5 + .03, pu); g *= 1. - clamp(m1, 0., 1.);
              float fs = cbBand(fv, gh - 1.0, gh - .28, pv); W = mix(W, fcol, fs); W = mix(W, vec3(.09), cbBand(fv, 0., .28, pv)); cbGlow += vec3(1., .86, .62) * cbBand(fv, gh - 1.12, gh - 1.02, pv) * .9 * uCbDusk; on = 1.; }
            else { g = cbBand(fu, bw * .2, bw * .8, pu) * cbBand(fv, .9, gh - .8, pv); x0 = bw * .2; x1 = bw * .8; y0 = .9; y1 = gh - .8; on = step(id, lit * .7); }
          } else if (ty < 1.5) {                                                                               // curtain wall
            float mu = .07, sp = .85; g = cbBand(fu, mu, bw - mu, pu); float sb = cbBand(fv, 0., sp, pv); W = mix(vCt, mix(uCbHorizon, uCbTop, .5) * .22 + wallC * .18, sb * g); g *= 1. - sb; y0 = sp; x0 = mu; x1 = bw - mu;
            g *= 1. - cbBand(fu, bw * .5 - .025, bw * .5 + .025, pu) * step(.5, fract(sd * 5.)); on = step(mix(idf, id, .45), lit);
          } else if (ty < 2.5) { float a = mix(.16, .25, fract(sd * 3.7)); x0 = bw * a; x1 = bw * (1. - a); y0 = fh * mix(.22, .32, fract(sd * 9.1)); y1 = fh * .84; g = cbBand(fu, x0, x1, pu) * cbBand(fv, y0, y1, pv);
            float fr = cbBand(fu, x0 - .12, x1 + .12, pu) * cbBand(fv, y0 - .16, y1 + .1, pv) - g; W = mix(W, vCt, clamp(fr, 0., 1.) * .75); W *= 1. - .3 * cbBand(fv, y1 - .35, y1, pv) * g; g *= 1. - cbBand(fu, bw * .5 - .03, bw * .5 + .03, pu); on = step(mix(idf, id, .75), lit * .9);
          } else if (ty < 3.5) { y0 = fh * .3; y1 = fh * .84; g = cbBand(fv, y0, y1, pv); float mu = cbBand(fu, -.05, .05, pu) + cbBand(fu, bw - .05, bw + .05, pu) + cbBand(fu, bw * .5 - .03, bw * .5 + .03, pu); W = mix(W, vCt, clamp(mu, 0., 1.) * g); g *= 1. - clamp(mu, 0., 1.); W *= 1. - .22 * cbBand(fv, y1, y1 + .25, pv); on = step(mix(idf, id, .5), lit);
          } else if (ty < 4.5) { float pw = bw * .17; x0 = pw; x1 = bw - pw; y0 = fh * .22; y1 = fh * .95; float bay = cbBand(fu, x0, x1, pu); g = bay * cbBand(fv, y0, y1, pv); W = mix(W, vCt * .75 + wallC * .1, bay); W *= 1. - .3 * cbBand(fu, x0, x0 + .16, pu); g *= 1. - cbBand(fu, bw * .5 - .03, bw * .5 + .03, pu); on = step(mix(idf, id, .5), lit);
          } else if (ty < 5.5) {                                                                               // a flagship shop's skin: light through a pattern
            float k = floor(fract(sd * 17.3) * 5.), pat, e; vec2 q = vec2(u, v);
            if (k < 1.) { vec2 w2 = fract(vec2(q.x + q.y * .5, q.x - q.y * .5) / 1.5); e = max(pu, pv) / 1.5; pat = max(cbBand(w2.x, -.1, .1, e) + cbBand(w2.x, .9, 1.1, e), cbBand(w2.y, -.1, .1, e) + cbBand(w2.y, .9, 1.1, e)); }                     // diamonds
            else if (k < 2.) { e = pu / .6; float f = fract(q.x / .6 + .1 * sin(q.y * .4 + sd * 20.)); pat = cbBand(f, 0., .55, e); }                                                         // louvres
            else if (k < 3.) { vec2 c2 = floor(q / vec2(1.2, 2.4)); pat = mix(step(.42, cb1(c2 + sd * 50.)), .6, clamp(pu / .8, 0., 1.)); }                                                   // panels on and off
            else if (k < 4.) { vec2 c2 = q / .7; c2.x += .5 * mod(floor(c2.y), 2.); float r = length(fract(c2) - .5); pat = 1. - mix(smoothstep(.1 + .28 * cb1(floor(c2 / 4.)), .06 + .28 * cb1(floor(c2 / 4.)), r), .3, clamp(pu * 2.5, 0., 1.)); }  // pierced metal
            else { pat = clamp(cbBand(fv, 0., 1.1, pv) + cbBand(fu, 0., .14, pu), 0., 1.); }                                                                                              // glass boxes
            pat = clamp(pat, 0., 1.); vec3 lc = mix(vec3(1., .84, .6), mix(vec3(.75, .88, 1.), vec3(1., .72, .74), step(.5, fract(sd * 31.))), step(.62, fract(sd * 23.))); W = mix(vec3(.12, .13, .15), W, pat); cbGlow += lc * (1. - pat) * uCbDusk * (.34 + .2 * sin(v * .12 + sd * 9.) + .16 * cb1(vec2(fl, sd * 7.))) * (1. - .5 * cbBand(fv, 0., .5, pv)); g = 0.; on = 1.; far = 1.;
          } else { float bal = cbBand(fv, 0., 1.05, pv), rec = cbBand(fu, .12, bw - .12, pu); vec3 rail = mix(W, vCt, step(.5, fract(sd * 7.))); y0 = 1.05; y1 = fh - .3; x0 = .12; x1 = bw - .12; g = rec * cbBand(fv, y0, y1, pv); W = mix(W, rail, bal * rec); W *= 1. - .35 * cbBand(fv, fh - .32, fh, pv); g *= 1. - .8 * cbBand(fu, bw * .62, bw, pu); on = step(id, lit); }
          if (g > .002) {
            vec3 r = reflect(D, N); float fres = .06 + .94 * pow(1. - abs(dot(D, N)), 5.); vec3 refl = cbSky(normalize(r + vec3(0., (id - .5) * .02, 0.))); vec3 dark = vec3(.035, .045, .06) + refl * mix(.35, .95, fres);
            float wm = ground ? .85 : clamp(warm + (id - .5) * .5, 0., 1.); vec3 lamp = mix(vec3(.86, .95, 1.), vec3(1., .78, .5), wm), room = lamp * .42;
            ${low ? '' : `if (dist < 170.) { vec3 dl = vec3(dot(D, T), D.y, max(dot(D, -N), .04)), S = vec3(x1 - x0, ground ? y1 + .4 : fh, ground ? 5.5 : 4.2); float rw = ground ? 7.5 : bw * (ty > 5.5 ? 1. : 2.), ri = floor(u / rw), rid = cb1(vec2(ri * 2.3 + sd * 131., fl * 5.7 + sd * 41.)); S.x = rw; vec3 r3 = cbRoom(vec3(clamp(u - ri * rw, .01, rw - .01), clamp(fv, .01, S.y - .01), 0.), dl, S, rid, wm, ground ? 1. : 0.); float blind = ground ? 0. : step(.66, fract(id * 13.7)) * step(y1 - (y1 - y0) * fract(id * 29.) * .9, fv); r3 = mix(r3, lamp * .5, blind); room = mix(r3, room, smoothstep(90., 170., dist)); }`}
            vec3 gc = mix(dark, room * uCbDusk * (ground ? 1.2 : .78 * (.55 + .6 * cb1(vec2(fl * 3.3, col * .7 + sd * 77.)))) + dark * (ground ? .12 : .28), on); if (!ground) gc = mix(gc, mix(dark, lamp * .4 * uCbDusk, lit * .8), far);
            diffuseColor.rgb = mix(W, vec3(.02), g); cbGlow = mix(cbGlow, gc, g); cbGlass = g;
          } else diffuseColor.rgb = W;
        } }`)
      .replace(anchor('#include <roughnessmap_fragment>'), '#include <roughnessmap_fragment>\nroughnessFactor = mix(roughnessFactor, .35, cbGlass);')
      .replace(anchor('#include <emissivemap_fragment>'), '#include <emissivemap_fragment>\ntotalEmissiveRadiance += cbGlow;');
  };
  m.customProgramCacheKey = () => `bf-city-blocks-1${low ? '-low' : ''}`; return m;
}

// ---------------------------------------------------------------------------------------------------------------- signs
const NAMES = ['銀星堂', '花村', '月光堂', '橘屋', '東雲', '松風', '桜井', '茶寮', '鮨 匠', '呉服 菊', '画廊', '珈琲', '眼鏡', '時計', '酒場', '天ぷら', '書店', '薬', '文具', '和菓子', '洋菓子', '蕎麦', '焼鳥', '居酒屋', '宝飾', '写真', '歯科', '喫茶', '鉄板焼', '寿司', '楽器', '美容室'];
const WIDE = ['KAZE GINZA', 'SORA', '橘屋百貨店', 'MINATO', 'HIKARI', '東雲カメラ', 'NAMI BEER', 'TSUKI', '花村', 'AOI', 'KOMOREBI', '銀星堂', 'YUKI COSME', '月光堂', 'RIN', '桜井時計店'];
const LOOK = [['#f5f2ea', '#1c1d20'], ['#1b1d22', '#f7f3e8'], ['#b3202a', '#fff6ea'], ['#f5f2ea', '#a81f28'], ['#17365f', '#f6f3ea'], ['#f0c64a', '#1c1d20'], ['#1f4a3c', '#f4efe0'], ['#f5f2ea', '#17365f']];
/** one sheet: 32 upright signs (two rows of sixteen), 16 wide ones, a clock face, plain colours */
function signSheet(low) {
  const k = low ? .5 : 1, c = document.createElement('canvas'); c.width = c.height = 2048 * k; const x = c.getContext('2d'); x.scale(k, k); x.textAlign = 'center'; x.textBaseline = 'middle'; const F = '"Hiragino Kaku Gothic ProN","Hiragino Sans","Noto Sans CJK JP","Noto Sans JP","Yu Gothic",sans-serif', S = '"Hiragino Mincho ProN","Noto Serif CJK JP","Yu Mincho",serif';
  for (let i = 0; i < 32; i++) {
    const X = (i % 16) * 128, Y = Math.floor(i / 16) * 640, [bg, fg] = LOOK[(i * 5 + 1) % 8]; x.fillStyle = bg; x.fillRect(X, Y, 128, 640); x.fillStyle = fg; const t = [...NAMES[i].replace(' ', '')], n = t.length, sz = Math.min(96, 470 / n);
    x.font = `700 ${sz}px ${i % 3 ? F : S}`; t.forEach((ch, j) => x.fillText(ch, X + 64, Y + 320 + (j - (n - 1) / 2) * Math.min(150, 560 / n))); x.globalAlpha = .8; x.fillRect(X + 14, Y + 14, 100, 5); x.fillRect(X + 14, Y + 621, 100, 5); x.globalAlpha = 1; x.font = `600 22px ${F}`; x.fillText(`${2 + i % 8}F`, X + 64, Y + 48);
  }
  for (let i = 0; i < 16; i++) { const X = (i % 4) * 512, Y = 1280 + Math.floor(i / 4) * 128, [bg, fg] = LOOK[(i * 3) % 8]; x.fillStyle = bg; x.fillRect(X, Y, 512, 128); x.fillStyle = fg; let sz = 84; do x.font = `700 ${sz}px ${i % 4 === 1 ? S : F}`; while (x.measureText(WIDE[i]).width > 470 && (sz -= 4)); x.fillText(WIDE[i], X + 256, Y + 66); }
  // the clock (256 px at 0,1792) and colour chips: red, white, amber, green
  x.fillStyle = '#fff4d8'; x.beginPath(); x.arc(128, 1920, 122, 0, 7); x.fill(); x.strokeStyle = x.fillStyle = '#2a2420'; x.lineWidth = 8; x.stroke(); for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6; x.lineWidth = i % 3 ? 6 : 13; x.beginPath(); x.moveTo(128 + Math.sin(a) * 84, 1920 - Math.cos(a) * 84); x.lineTo(128 + Math.sin(a) * 106, 1920 - Math.cos(a) * 106); x.stroke(); }
  for (const [a, l, w] of [[5.55, 60, 12], [2.1, 88, 8]]) { x.lineWidth = w; x.beginPath(); x.moveTo(128, 1920); x.lineTo(128 + Math.sin(a) * l, 1920 - Math.cos(a) * l); x.stroke(); }
  ['#ff2a1a', '#fff6e6', '#ffb04a', '#39d98a', '#26282c', '#ff8a5a', '#8ac8ff', '#f3c6d4'].forEach((q, i) => { x.fillStyle = q; x.fillRect(512 + i * 64, 1792, 64, 64); });
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
export const CHIP = { red: 0, white: 1, amber: 2, green: 3, dark: 4, coral: 5, blue: 6, pink: 7 };
const UV = { upright: (i) => [(i % 16) / 16, 1 - (Math.floor(i / 16) + 1) * 640 / 2048, 1 / 16, 640 / 2048], wide: (i) => [(i % 4) / 4, 1 - (1280 + (Math.floor(i / 4) + 1) * 128) / 2048, 1 / 4, 128 / 2048], clock: () => [0, 0, .125, .125], chip: (i) => [(528 + i * 64) / 2048, 1 - 1840 / 2048, 32 / 2048, 32 / 2048] };
class Signs {
  constructor() { this.p = []; this.uv = []; this.n = []; }
  quad(a, b, c, d, [u, v, w, h]) { const P = [a, b, c, d], T = [[u, v], [u + w, v], [u + w, v + h], [u, v + h]], e1 = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], e2 = [d[0] - a[0], d[1] - a[1], d[2] - a[2]], n = new THREE.Vector3(e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]).normalize(); for (const i of [0, 1, 2, 0, 2, 3]) { this.p.push(...P[i]); this.uv.push(...T[i]); this.n.push(n.x, n.y, n.z); } }
  /** a board standing in the air: centre, the way its face looks, width, height, depth; both faces written */
  board(x, y, z, nx, nz, w, h, d, uv, both = true) {
    const rx = nz, rz = -nx, C = (s, o, up) => [x + rx * s * w / 2 + nx * o * d / 2, y + up * h / 2, z + rz * s * w / 2 + nz * o * d / 2];
    this.quad(C(-1, 1, -1), C(1, 1, -1), C(1, 1, 1), C(-1, 1, 1), uv); if (both) this.quad(C(1, -1, -1), C(-1, -1, -1), C(-1, -1, 1), C(1, -1, 1), uv);
    const e = UV.chip(CHIP.dark); this.quad(C(1, 1, -1), C(1, -1, -1), C(1, -1, 1), C(1, 1, 1), e); this.quad(C(-1, -1, -1), C(-1, 1, -1), C(-1, 1, 1), C(-1, -1, 1), e); this.quad(C(-1, 1, 1), C(1, 1, 1), C(1, -1, 1), C(-1, -1, 1), e); this.quad(C(-1, -1, -1), C(1, -1, -1), C(1, 1, -1), C(-1, 1, -1), e);
  }
  build() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(this.uv, 2)); g.computeBoundingSphere(); return g; }
}
export { Signs, UV as SIGN_UV, Skin };

// ---------------------------------------------------------------------------------------------------------------- the city
export class CityBlocks {
  constructor(parent, plan, { heightAt = () => 0, cfg = {}, low = false, far = null, extra = null } = {}) {
    this.group = new THREE.Group(); this.group.name = 'City blocks'; parent.add(this.group); this.material = cityMaterial(cfg, low); this.sheet = signSheet(low); this.low = low;
    this.signMaterial = new THREE.MeshBasicMaterial({ map: this.sheet, color: new THREE.Color().setScalar(.35 + .65 * (cfg.dusk ?? 0)) });
    const chunks = new Map(), C = cfg.chunkM || 280, chunk = (x, z) => { const k = `${Math.floor(x / C)},${Math.floor(z / C)}`; return chunks.get(k) || chunks.set(k, { skin: new Skin(), signs: new Signs() }).get(k); };
    for (const b of plan) { if (low && b.near > 150 && b.H < 40) continue; let y = Infinity; for (const [x, z] of b.pts) { const h = heightAt(x, z); if (Number.isFinite(h)) y = Math.min(y, h); } if (!Number.isFinite(y)) y = 2; b.y = y; const q = chunk(b.x, b.z); building(q.skin, q.signs, b, y, low); }
    extra?.(chunk, { Skin, Signs, UV });
    for (const [k, q] of chunks) {
      if (q.skin.p.length) { const m = new THREE.Mesh(q.skin.build(), this.material); m.name = `City blocks ${k}`; m.castShadow = m.receiveShadow = true; this.group.add(m); }
      if (q.signs.p.length) { const m = new THREE.Mesh(q.signs.build(), this.signMaterial); m.name = `City signs ${k}`; this.group.add(m); }
    }
    if (far?.length) { const S = new Map(), B = 900; for (const f of far) { const k = `${Math.floor(f.x / B)},${Math.floor(f.z / B)}`, s = S.get(k) || S.set(k, new Skin()).get(k); farBlock(s, f); } for (const [k, s] of S) { const m = new THREE.Mesh(s.build(), this.material); m.name = `City beyond ${k}`; m.receiveShadow = false; m.userData.bake = false; this.group.add(m); } }
    this.count = plan.length;
  }
  dispose() { this.group.traverse((o) => o.isMesh && o.geometry.dispose()); this.group.parent?.remove(this.group); this.material.dispose(); this.signMaterial.dispose(); this.sheet.dispose(); }
}

/** A block beyond the mapped streets: four walls and a roof, sometimes a second, narrower stage. */
function farBlock(S, { x, z, w, d, H, rot = 0, y, sd }) {
  const c = new THREE.Color(pick([...STONE, ...COOL, ...TILE], sd)).multiplyScalar(.9), t = new THREE.Color(pick(TRIM, h01(sd, 2))), ty = pick([1, 2, 2, 3, 4, 6], h01(sd, 5)), ux = Math.cos(rot), uz = Math.sin(rot), P = tidy(rect(x, z, ux, uz, w, d)), fh = 3.8, two = H > 48 && h01(sd, 7) < .5, h1 = two ? H * .62 : H;
  const put = (p, y0, y1) => { p.forEach((a, i) => { const b = p[(i + 1) % p.length], L = Math.hypot(b[0] - a[0], b[1] - a[1]); S.wall(a[0], a[1], b[0], b[1], y0, y1, y, c, t, [ty, sd, fh, L / Math.max(1, Math.round(L / 3.4))], [0, .42, .6, 0]); }); S.flat(p, y1, c); };
  put(P, y - 3, y + h1); if (two) put(tidy(rect(x, z, ux, uz, w * .66, d * .66)), y + h1, y + H);
}

function building(S, N, b, y, low) {
  const { K, sd, H } = b, sp = b.special, c = new THREE.Color(sp?.wall || pick(K.walls, h01(b.x * .7, b.z))).multiplyScalar(.95), t = new THREE.Color(sp?.trim || pick(TRIM, h01(b.z, b.x * .3))), roof = new THREE.Color(pick(['#7d7f80', '#8f8f8b', '#6f7375', '#a09c94'], sd)), near = b.near < 60 && !low;
  const bayM = { 1: 3, 2: 3.2, 3: 3.4, 4: 3, 5: 4.2, 6: 5.4 }[b.type] || 3, fh0 = K.fh, shopAt = sp?.shop ?? (h01(b.x, 4.4) < K.shop ? 1 : 0), gh = b.kind === 'small' ? 0 : Math.min(H * .5, sp?.gh || (shopAt ? 4.4 + 1.4 * h01(sd, 6) * (b.A > 500 ? 1.6 : 1) : 4.2)), podium = sp?.podium ?? (K.podium && H > 52 ? K.podium : 0), tower = podium ? inset(b.pts, sp?.setback || 3 + 5 * h01(sd, 8)) : null, top0 = tower ? podium : H;
  const floors = Math.max(1, Math.round((top0 - gh - .6) / fh0)), fh = (top0 - gh - .6) / floors, lit = K.lit * (.75 + .5 * h01(sd, 9)), warm = K.warm, base = y;
  for (const w of b.walls) {
    const n = Math.max(1, Math.round(w.L / bayM)), bw = w.L / n, blank = w.party, ty = blank ? (w.top >= top0 - 2 ? 0 : 2) : b.type, shop = shopAt && !blank && (w.front || b.near < 90 && w.L > 4) ? 1 : 0;
    S.wall(w.x, w.z, w.u, w.w, y - 3, y + top0, y, c, t, [ty, sd, fh, blank ? Math.max(bw, 4) : bw], [blank ? 0 : gh, blank ? lit * .5 : lit, warm, shop ? 1 + Math.floor(h01(b.x, b.z * .9) * 8) : 0]);
    if (!near || blank || b.kind === 'small') continue;
    const vis = w.front || b.near < 34, P = c.clone().multiplyScalar(1.04);
    if (vis && b.type === 4) for (let i = 0; i <= n; i++) { const u = Math.min(w.L - .12, Math.max(.12, i * bw)); S.out(w, u - .17, u + .17, y + gh, y + top0 + .2, .42, P); }
    else if (vis && (b.type === 3 || b.type === 2 && sd > .5)) for (let f = 0; f <= floors; f += b.type === 3 ? 1 : Math.max(1, Math.round(floors / 4))) S.out(w, 0, w.L, y + gh + f * fh - .12, y + gh + f * fh + .1, .28, P, false);
    else if (vis && b.type === 6) for (let f = 0; f < floors; f++) { S.out(w, .15, w.L - .15, y + gh + f * fh - .12, y + gh + f * fh + 1.02, 1.15, f % 1 ? c : P); }
    if (vis && shop && w.L > 4) { S.out(w, .1, w.L - .1, y + gh - .34, y + gh - .16, w.front ? 1.1 : .6, t); if (w.front && h01(w.x, w.z) < .75) { const L = Math.min(5.2, w.L * .7), i = Math.floor(h01(w.z, w.x) * 16), o = .06, X = (w.x + w.u) / 2 + w.nx * o, Z = (w.z + w.w) / 2 + w.nz * o; N.board(X, y + gh - .62 - .02, Z, w.nx, w.nz, L, L * .19 > .7 ? .7 : L * .19, .05, UV.wide(i), false); } }
  }
  const cap = (pts, yy) => { S.flat(pts, yy, roof); if (!low && b.near < 120) { const inn = inset(pts, .35); if (inn) for (let i = 0; i < pts.length; i++) { const a = pts[i], e = pts[(i + 1) % pts.length], p = inn[i], q = inn[(i + 1) % pts.length]; S.wall(a[0], a[1], e[0], e[1], yy, yy + 1, yy, c, c, [0, sd, 1, 1], [0, 0, 0, 0]); S.wall(q[0], q[1], p[0], p[1], yy, yy + 1, yy, c, c, [0, sd, 1, 1], [0, 0, 0, 0]); S.flat([a, e, q, p], yy + 1, c); } } };
  cap(b.pts, y + top0); let topPts = b.pts, yTop = y + top0;
  if (tower) {
    if (near) for (const w of b.walls) if (!w.party) S.out(w, 0, w.L, y + podium - .7, y + podium + .25, .7, c);   // the old 31 m line, kept as a cornice
    const ty = sp?.towerType ?? (b.type === 4 && h01(sd, 11) < .55 ? 1 : b.type), fl = Math.max(1, Math.round((H - podium) / fh0)), f2 = (H - podium) / fl, c2 = c.clone().lerp(new THREE.Color('#8fa0aa'), .35);
    tower.forEach((a, i) => { const e = tower[(i + 1) % tower.length], L = Math.hypot(e[0] - a[0], e[1] - a[1]), n = Math.max(1, Math.round(L / 3)); S.wall(a[0], a[1], e[0], e[1], y + podium, y + H, y + podium, c2, t, [ty, fract1(sd + .37), f2, L / n], [0, lit, warm * .8, 0]); }); cap(tower, y + H); topPts = tower; yTop = y + H;
  }
  // on the roof: plant behind louvres, a lift tower, a tank; lights over the tall ones
  const o = box(topPts); if (o && b.kind !== 'small' && H > 11 && (b.near < 170 || H > 60)) {
    const grey = new THREE.Color('#8b8f91'), pl = (ox, oz, w, d, h, col = grey) => { const x = o.x + o.ux * ox - o.uz * oz, z = o.z + o.uz * ox + o.ux * oz, p = tidy(rect(x, z, o.ux, o.uz, w, d)); if (p.every(([a, e]) => inside(a, e, topPts))) S.prism(p, yTop, yTop + h, col); };
    pl(o.w * (sd - .5) * .25, 0, o.w * .42, o.d * .5, 2.6 + 2.4 * h01(sd, 12)); pl(o.w * .3, o.d * .22, Math.min(5, o.w * .22), Math.min(4, o.d * .25), 4.2, c); if (!low && b.near < 90) pl(-o.w * .32, -o.d * .25, 2.2, 2.2, 3, new THREE.Color('#d8d8d2'));
    if (H > 58) for (const [x, z] of topPts.filter((_, i) => i % 2 === 0)) N.board(x, yTop + 1.4, z, 1, 0, .7, .7, .7, UV.chip(CHIP.red));
  }
  // signs: a stack of upright ones at the wall's end, a name over the roof
  if (b.near < (low ? 26 : 46) && K.blades && !(sp && !sp.signs)) for (const w of b.walls) {
    if (!w.front || w.party || w.L < 4.5 || h01(w.x * .9, w.z) > K.blades) continue;
    const lux = b.type === 5 || b.A > 420, end = h01(w.z, 3) < .5 ? .5 : w.L - .5, ux = (w.u - w.x) / w.L, uz = (w.w - w.z) / w.L; let yy = y + gh + .6; const n = lux ? 1 : 2 + Math.floor(h01(w.x, 8) * 3);
    for (let k = 0; k < n; k++) { const h = lux ? Math.min(9, H * .24) : 2.6 + 2.2 * h01(w.x, k), ww = lux ? 1.15 : .95; if (yy + h > y + top0 - 2) break; N.board(w.x + ux * end + w.nx * (ww / 2 + .35), yy + h / 2, w.z + uz * end + w.nz * (ww / 2 + .35), ux, uz, ww, h, .28, UV.upright(Math.floor(h01(w.x * .33 + k * 5.1, w.z) * 32))); yy += h + .35; }
    if (w.L > 9 && h01(w.x, w.z * .7) < .3) { const L = Math.min(14, w.L * .8), i = Math.floor(h01(w.z, 12) * 16); N.board((w.x + w.u) / 2, y + top0 + 1.2 + L / 8, (w.z + w.w) / 2, w.nx, w.nz, L, L / 4, .4, UV.wide(i), false); }
  }
}
const fract1 = (x) => x - Math.floor(x);

/** The far field from a far-city file: its cells as blocks of the same make. */
export function farBlocks(data, cfg, toLocal, heightAt, { step = 1 } = {}) {
  const [lo, hi] = cfg.storeys || [5, 17]; return (data?.blocks || []).filter((_, i) => i % step === 0).slice(0, cfg.maxBlocks ?? 6000).map(([la, ln, size, st], i) => { const p = toLocal(la, ln), sd = h01(p.x * .13, p.z * .19), y = heightAt(p.x, p.z), tall = h01(p.z, p.x) ** 6; return { x: p.x + (sd - .5) * 26, z: p.z + (h01(sd, 3) - .5) * 26, w: size * (.5 + .32 * h01(sd, 1)), d: size * (.4 + .4 * h01(sd, 4)), H: Math.max(12, (st || lo) * 3.4 * (.6 + .7 * sd) + tall * 130), rot: Math.round(h01(p.x, 9) * 3) * .52, y: Number.isFinite(y) && y > (cfg.floorM ?? 0) ? y : cfg.floorM ?? 0, sd }; });
}
