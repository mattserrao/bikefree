// The herds beside the road, each beast one smooth body: the blobs and rods it is made of (toolbox/life/figures/animals.js)
// melted together, legs swelling into haunch and shoulder, coats a natural colour. Near ones only; far off the plain ones do.
import * as THREE from '../../vendor/three.js';
import { animalParts } from '../world/toolbox/life/figures/animals.js';

const CELL = [.036, .075], FAR = [38, 110], WOOL = /sheep|herdwick|herdlamb|loaghtan|alpaca|cria/i, SHAG = { grizzly: .013, grizzlyCub: .008, brownBear: .013, brownBearCub: .008, wolf: .007, caribouBull: .005, caribouCow: .004, moose: .006, mooseCalf: .004, kyloe: .014, kyloeDun: .014, kyloeBlack: .014, kyloeBull: .015, kyloeCalf: .009 }, SLIM = /elk[BC]|red(Stag|Hind|Calf)$|deer|sika|chamois|springbok|vicuna|goat/i;
/** A coat for this light: strong browns calmer and deeper, greys and whites nearly as they are. */
function coat([r, g, b]) { const hi = Math.max(r, g, b), sat = hi ? (hi - Math.min(r, g, b)) / hi : 0, l = r * .3 + g * .59 + b * .11, k = .52 * Math.min(1, sat * 1.25), d = 1 - .42 * Math.min(1, sat * 1.2) - (hi > .7 ? .18 : 0); return [r, g, b].map((v) => (v + (l * [1.12, 1, .84]['rgb'.indexOf(v === r ? 'r' : v === g ? 'g' : 'b')] - v) * k) * d); }
function field(kind, h) {
  const all = animalParts(kind); if (/^kangaroo/.test(kind)) for (const s of [1, -1]) all.push({ a: [s * .17, .34, -.02], b: [s * .16, .06, -.06], r: .045, color: all[0].color, part: 0, wheel: [0, 0, 0] }); const thin = all.filter((q) => q.a && q.r < h * .66), parts = all.filter((q) => !thin.includes(q)).map((q) => {
    const leg = q.part % 10 > 2.5 && q.part % 10 < 6.5; let o;
    if (q.a) { let { a, b } = q; if (b[1] > a[1]) [a, b] = [b, a]; const L = Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]), big = leg && L > .22; o = { a, d: b.map((v, i) => v - a[i]), ll: L * L || 1e-6, r0: q.r * (big && Math.abs(a[1] - q.wheel[0]) < .15 ? 2 : 1.12), r1: q.r * (leg ? .84 : .9), k: leg && big ? .075 : Math.min(.05, q.r * .8) }; const c = a.map((v, i) => (v + b[i]) / 2); o.c = c; o.R = L / 2 + o.r0; }
    else { const m = Math.min(...q.r); o = { c: q.c, e: q.r, cs: Math.cos(q.pitch), sn: Math.sin(q.pitch), m, k: Math.min(.085, m * .55), R: Math.max(...q.r) }; }
    return { ...o, part: q.part, wheel: q.wheel, col: q.part >= 40 ? q.color : coat(q.color) }   /* (fur keeps its own) */;
  }), wool = WOOL.test(kind);
  const one = (q, x, y, z) => {
    if (q.e) { const u = x - q.c[0], y0 = y - q.c[1], z0 = z - q.c[2], v = y0 * q.cs + z0 * q.sn, w = -y0 * q.sn + z0 * q.cs, [a, b, c] = q.e, k0 = Math.hypot(u / a, v / b, w / c), k1 = Math.hypot(u / (a * a), v / (b * b), w / (c * c)); return k1 < 1e-6 ? -q.m : k0 * (k0 - 1) / k1; }
    const u = x - q.a[0], v = y - q.a[1], w = z - q.a[2], t = Math.max(0, Math.min(1, (u * q.d[0] + v * q.d[1] + w * q.d[2]) / q.ll)), s = t ** .55; return Math.hypot(u - q.d[0] * t, v - q.d[1] * t, w - q.d[2] * t) - (q.r0 + (q.r1 - q.r0) * s);
  };
  const slim = SLIM.test(kind), by = slim ? parts.reduce((m, q) => (q.e && q.e[2] > m.e[2] ? q : m), parts.find((q) => q.e)) : null, tuck = (y, z) => { const u = (y - by.c[1] + by.e[1] * .9) / (by.e[1] * .8), t = Math.max(0, Math.min(1, (by.c[2] + by.e[2] * .25 - z) / by.e[2])); return y - by.e[1] * .42 * Math.exp(-u * u) * t * t * (3 - 2 * t); };   // (a runner's belly rises to its haunches)
  const at = (x, y, z) => { if (slim) y = tuck(y, z); let d = 1e3; for (const q of parts) { const far = Math.hypot(x - q.c[0], y - q.c[1], z - q.c[2]) - q.R; if (far > d + .1 && far > .12) continue; const e = one(q, x, y, z), k = q.k, h = Math.max(0, k - Math.abs(d - e)) / k; d = Math.min(d, e) - h * h * k * .25; } const shag = SHAG[kind]; if (shag) d -= shag * (Math.sin(x * 39 + z * 13) * Math.sin(y * 31 - z * 19) + .6 * Math.sin(z * 53 + y * 17) * Math.sin(x * 61 - y * 23)) * Math.min(1, Math.max(0, (y - .15) * 4)); return wool ? d - .011 * (Math.sin(x * 47 + y * 21) * Math.sin(y * 43 - z * 17) * Math.sin(z * 45 + x * 13) + .3) * Math.min(1, Math.max(0, (y - .3) * 6)) : d; };
  const who = (x, y, z) => { if (slim) y = tuck(y, z); let best = null, m = 1e3, W = 0; const c = [0, 0, 0]; for (const q of parts) { const e = one(q, x, y, z); if (e < m) { m = e; best = q; } } for (const q of parts) { const w = Math.exp(-(one(q, x, y, z) - m) / .014); W += w; for (let i = 0; i < 3; i++) c[i] += w * q.col[i]; } return [best, c.map((v) => v / W)]; };
  const lo = [1e3, 1e3, 1e3], hi = [-1e3, -1e3, -1e3]; for (const q of parts) for (let i = 0; i < 3; i++) { const e = q.e ? (i ? Math.max(q.e[1], q.e[2]) : q.e[0]) : Math.abs(q.d[i]) / 2 + q.r0; lo[i] = Math.min(lo[i], q.c[i] - e); hi[i] = Math.max(hi[i], q.c[i] + e); } return { at, who, lo, hi, thin };
}
/** One skin over the field (surface nets): corners settled on the surface, normals from the field. A generator: it stops often, so that a ride never waits for it. */
export function* grow(kind, h0) {
  const zs = animalParts(kind).flatMap((q) => (q.a ? [q.a[2], q.b[2]] : [q.c[2] - q.r[2], q.c[2] + q.r[2]])), h = h0 * Math.max(1, Math.min(1.7, (Math.max(...zs) - Math.min(...zs)) / 1.75)), F = field(kind, h), n = F.lo.map((v, i) => Math.ceil((F.hi[i] - v) / h) + 4), o = F.lo.map((v) => v - 1.5 * h), [X, Y, Z] = n, D = new Float32Array(X * Y * Z), id = new Int32Array(X * Y * Z).fill(-1), P = [], N = [], C = [], A = [], I = [], ix = (i, j, k) => (k * Y + j) * X + i;
  // (blocks of cells far from the skin only need to know which side they are on)
  const Q = 5, reach = Q * h * 1.05 + .03; for (let c = 0; c < Z; c += Q) { for (let b = 0; b < Y; b += Q) for (let a = 0; a < X; a += Q) { const m = F.at(o[0] + (a + Q / 2 - .5) * h, o[1] + (b + Q / 2 - .5) * h, o[2] + (c + Q / 2 - .5) * h), full = Math.abs(m) < reach; for (let k = c; k < Math.min(Z, c + Q); k++) for (let j = b; j < Math.min(Y, b + Q); j++) for (let i = a; i < Math.min(X, a + Q); i++) D[ix(i, j, k)] = full ? F.at(o[0] + i * h, o[1] + j * h, o[2] + k * h) : m; } yield; }
  const grad = (x, y, z) => { const e = h * .3, g = [F.at(x + e, y, z) - F.at(x - e, y, z), F.at(x, y + e, z) - F.at(x, y - e, z), F.at(x, y, z + e) - F.at(x, y, z - e)], l = Math.hypot(...g) || 1; return g.map((v) => v / l); };
  for (let k = 0; k < Z - 1; k++) { yield; for (let j = 0; j < Y - 1; j++) for (let i = 0; i < X - 1; i++) {
    let m = 0, x = 0, y = 0, z = 0; const v = (a, b, c) => D[ix(i + a, j + b, k + c)]; const edge = (a, b, c, d, e, f) => { const p = v(a, b, c), q = v(d, e, f); if (p < 0 === q < 0) return; const t = p / (p - q); x += a + (d - a) * t; y += b + (e - b) * t; z += c + (f - c) * t; m++; };
    for (const [a, b] of [[0, 0], [1, 0], [0, 1], [1, 1]]) { edge(0, a, b, 1, a, b); edge(a, 0, b, a, 1, b); edge(a, b, 0, a, b, 1); } if (!m) continue;
    let p = [o[0] + (i + x / m) * h, o[1] + (j + y / m) * h, o[2] + (k + z / m) * h], g; for (let t = 0; t < 2; t++) { g = grad(...p); const d = Math.max(-h * .5, Math.min(h * .5, F.at(...p))); p = p.map((q, c) => q - g[c] * d); } g = grad(...p);
    const [q, c] = F.who(...p), [py, pz, amp] = q.wheel, near = q.part % 10 === 1 ? Math.min(1, Math.hypot(p[1] - py, p[2] - pz) / .26) : 1; id[ix(i, j, k)] = P.length / 3; P.push(p[0], Math.max(0, p[1]), p[2]); N.push(...g); const top = 1 - .22 * Math.max(0, g[1]) * (Math.max(...c) < .5 ? 1 : 0) - .15 * Math.max(0, -g[1]); C.push(...c.map((v) => v * top)); A.push(q.part, py, pz, amp * near);
  } }
  const quad = (a, b, c, d, flip) => { if (a < 0 || b < 0 || c < 0 || d < 0) return; if (flip) I.push(a, c, b, a, d, c); else I.push(a, b, c, a, c, d); };
  for (let k = 1; k < Z - 1; k++) for (let j = 1; j < Y - 1; j++) for (let i = 1; i < X - 1; i++) { const s = D[ix(i, j, k)] < 0; if (s !== D[ix(i + 1, j, k)] < 0) quad(id[ix(i, j - 1, k - 1)], id[ix(i, j, k - 1)], id[ix(i, j, k)], id[ix(i, j - 1, k)], !s); if (s !== D[ix(i, j + 1, k)] < 0) quad(id[ix(i - 1, j, k - 1)], id[ix(i - 1, j, k)], id[ix(i, j, k)], id[ix(i, j, k - 1)], !s); if (s !== D[ix(i, j, k + 1)] < 0) quad(id[ix(i - 1, j - 1, k)], id[ix(i, j - 1, k)], id[ix(i, j, k)], id[ix(i - 1, j, k)], !s); }
  for (const q of F.thin) { const a = new THREE.Vector3(...q.a), b = new THREE.Vector3(...q.b), d = b.clone().sub(a).normalize(), u = new THREE.Vector3(Math.abs(d.x) < .8 ? 1 : 0, 0, Math.abs(d.x) < .8 ? 0 : 1).cross(d).normalize(), v = d.clone().cross(u), n0 = P.length / 3, c = q.part >= 40 ? q.color : coat(q.color); const up = q.part % 10 > 2.5 && q.part % 10 < 6.5 && a.distanceTo(b) > .22 ? 1.7 : 1; for (const [e, r] of [[a, q.r * up], [b, q.r * (up > 1 ? .9 : .7)]]) for (let j = 0; j < 5; j++) { const w = u.clone().multiplyScalar(Math.cos(j * 1.2566)).addScaledVector(v, Math.sin(j * 1.2566)); P.push(e.x + w.x * r, e.y + w.y * r, e.z + w.z * r); N.push(w.x, w.y, w.z); C.push(...c); A.push(q.part, ...q.wheel); } for (let j = 0; j < 5; j++) { const k = (j + 1) % 5; I.push(n0 + j, n0 + k, n0 + 5 + j, n0 + k, n0 + 5 + k, n0 + 5 + j); } }
  const g = new THREE.BufferGeometry(); for (const [name, a, w] of [['position', P, 3], ['normal', N, 3], ['color', C, 3], ['aAnim', A, 4]]) g.setAttribute(name, new THREE.Float32BufferAttribute(a, w)); g.setIndex(I); g.computeBoundingSphere(); g.computeBoundingBox(); g.userData.smooth = 1; return g;
}

export function beast(kind, h) { const g = grow(kind, h); let r = g.next(); while (!r.done) r = g.next(); return r.value; }

/** The animals of a world: swapped for the smooth ones as they come near, each shape grown over many frames. */
export class Beasts {
  constructor(world) { this.world = world; this.shapes = new Map(); this.list = []; this.t = 0; }
  _find() { const seen = this.seen ||= new WeakSet(); this.world.scene.traverse((o) => { const k = o.isInstancedMesh && o.geometry?.userData.kind; if (!k || seen.has(o)) return; seen.add(o); o.boundingSphere || o.computeBoundingSphere(); this.list.push({ o, k, far: o.geometry, l: 2 }); }); }
  update(p) {
    if (this.t++ % 40 === 0) this._find(); const quick = this.world._preload;
    if (this.job) { const t0 = performance.now(); let r; do r = this.job.g.next(); while (!r.done && (quick || performance.now() - t0 < 2)); if (r.done) { this.shapes.set(this.job.key, r.value); this.job = null; } }
    if (this.t % 6 !== 1 && !quick) return;
    for (const q of this.list) {
      const s = q.o.boundingSphere, c = s.center, d = Math.hypot(c.x - p.x, c.z - p.z) - Math.max(0, s.radius - 12); let l = d < FAR[0] ? (q.o.userData.flock ? 1 : 0) : d < FAR[1] ? 1 : 2;      // (flock: a great many together, plainer: life/herd-crossing.js, herd-spots.js)
      for (const k of [0, 1]) if (d < FAR[k] * 2.2 && !this.job && !this.shapes.has(q.k + k)) this.job = { key: q.k + k, g: grow(q.k, CELL[k]) };   // (ahead of time)
      while (l < 2 && !this.shapes.has(q.k + l)) l++; if (l === q.l) continue; q.o.geometry = l < 2 ? this.shapes.get(q.k + l) : q.far; q.o.boundingSphere = s; q.l = l;
    }
  }
  dispose() { for (const q of this.list) q.o.geometry = q.far; for (const g of this.shapes.values()) g.dispose(); this.shapes.clear(); }
}
