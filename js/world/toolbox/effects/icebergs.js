// Icebergs: on a lagoon, drifting down a river to the sea, stranded on sand; and the one that turns over as you come by. [jokulsarlon treatment, 25 Dec 2026]
//
//   scene "icebergs": { "origin": [lat, lon], "list": [[x, y, size across in m, shape, turn in degrees, how clear 0–1, ash 0–1, "h" height of the water or null: the ground], …] metres east and north of the origin (tools/jokulsarlon/ice.py lays them out),
//     "drift": [{ "path": [[x, y, "the water's height there" (left out: level)], …], "level": the water's height, "count", "sizes": [from, to], "speed": metres a second, .7, "seed" }] a line of bergs that floats along a path over and over (they rise out of nothing at its first point and go at its last: let both lie out of sight),
//     "rolls": [{ "x", "y", "level", "sizeM": 34, "shape", "headDeg": the way it falls, "fromM": it stirs when the ride passes this metre, "toM": past this it lies still again, "clear": 1 }] }
//   shapes: 0 block, 1 tower, 2 slab with a snowy back, 3 worn dome, 4 arch, 5 pinnacles, 6 clear stone of ice
//   const B = new Icebergs(parent, spec, { toLocal, heightAt, whereAt, uTime, low, engine })      B.tick(dt, camera) · B.dispose()
// One draw a shape for all that lie in one square of `tileM` (900), near and far; one for a drift's shape, two for a roll (berg and white water).
import * as THREE from '../../../../vendor/three.js';
import { iceMaterial, glowFor } from '../materials/ice.js';
import { SwellBursts } from './swell-bursts.js';

const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), ss = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const rng = (s) => () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
const n3 = (() => { const h = (i, j, k) => { let n = (Math.imul(i, 374761393) + Math.imul(j, 668265263) + Math.imul(k, 1442695041)) | 0; n = Math.imul(n ^ (n >>> 13), 1274126177); return ((n ^ (n >>> 16)) & 0xffff) / 32767.5 - 1; }, f = (t) => t * t * (3 - 2 * t); return (x, y, z) => { const i = Math.floor(x), j = Math.floor(y), k = Math.floor(z), u = f(x - i), v = f(y - j), w = f(z - k), l = (a, b, t) => a + (b - a) * t; return l(l(l(h(i, j, k), h(i + 1, j, k), u), l(h(i, j + 1, k), h(i + 1, j + 1, k), u), v), l(l(h(i, j, k + 1), h(i + 1, j, k + 1), u), l(h(i, j + 1, k + 1), h(i + 1, j + 1, k + 1), u), v), w); }; })();
/** A shape's plain body before the axe: how far its skin lies from the middle in a direction (unit vector), 1 across. up: 0–1        pure */
export function bodyAt(shape, x, y, z, s) {
  const a = Math.atan2(z, x); switch (shape) {
    case 1: return .40 + .52 * Math.max(0, y) ** 2.6 * (1 + .3 * Math.sin(a * 2 + s)) + .06 * Math.sin(a * 3 + s * 2);
    case 2: return .5 / Math.max(Math.abs(y) / .42, Math.hypot(x / 1.18, z / .86), .3);
    case 3: return .5 * (1 + .10 * Math.sin(a * 2 + s)) * (1 - .20 * Math.abs(y));
    case 5: return .36 + .34 * Math.max(0, y) ** 1.2 * Math.max(0, Math.cos(a * 1.5 + s)) ** 1.4 + .30 * Math.max(0, y) ** 1.2 * Math.max(0, Math.cos(a * 1.5 + s + 2.4)) ** 2 + .10 * (1 - Math.abs(y));
    case 6: return .5 * (1 + .16 * Math.sin(a * 2 + s) + .10 * Math.sin(a * 3 + s * 3));
    default: return .5 / Math.max(Math.abs(y) / .86, Math.abs(x * Math.cos(s) + z * Math.sin(s)), Math.abs(z * Math.cos(s) - x * Math.sin(s)) / .8, .35);
  }
}
/** A berg's model, about 1 across, its waterline at y 0: hewn by planes, fluted by melt water, worn in at the water; aIce for materials/ice.js. glass: 0–1: its lower half smooth deep blue (a berg that will turn over). */
export function bergGeometry(shape, seed, detail = 4, glass = 0) {
  const g = new THREE.IcosahedronGeometry(1, detail), P = g.attributes.position, r = rng(seed * 7919 + 13), V = new Map(), pts = [], idx = [], cuts = Array.from({ length: shape === 6 ? 11 : shape === 3 ? 7 : 20 }, () => { const n = new THREE.Vector3(r() - .5, (r() - .30) * (shape === 1 || shape === 5 ? .6 : 1.1), r() - .5).normalize(); return [n, bodyAt(shape, n.x, n.y, n.z, seed) * (.62 + .32 * r())]; }), v = new THREE.Vector3(), sit = glass ? -.03 : shape === 2 ? .10 : shape === 6 ? .30 : .16;
  for (let i = 0; i < P.count; i++) {
    const key = `${P.getX(i).toFixed(4)},${P.getY(i).toFixed(4)},${P.getZ(i).toFixed(4)}`; if (V.has(key)) { idx.push(V.get(key)); continue; } v.fromBufferAttribute(P, i).normalize(); const d = bodyAt(shape, v.x, v.y, v.z, seed); v.multiplyScalar(d); for (const [n, c] of cuts) { const o = v.dot(n) - c; if (o > 0) v.addScaledVector(n, -o * .985); }
    const low = glass * ss(.05, -.12, v.y), l = v.length() || 1, a = Math.atan2(v.z, v.x), rough = shape === 6 ? .25 : 1 - low * .75, flute = Math.abs(Math.sin(a * (7 + seed % 5) + 2.2 * n3(v.x * 3, v.y * 1.5, v.z * 3))) * .020 * (1 - Math.abs(v.y / l)), dent = low * .075 * Math.abs(Math.sin(v.x * 17 + seed) * Math.sin(v.z * 15 + 1) * Math.sin(v.y * 16));
    v.multiplyScalar(1 + rough * (.050 * n3(v.x * 3.4 + seed, v.y * 3.4, v.z * 3.4) + .022 * n3(v.x * 9 + seed, v.y * 9, v.z * 9)) - (flute * rough + dent) / l * .8); v.y += sit; if (!glass) { const w = Math.exp(-((v.y - .012) ** 2) / .0007); v.x *= 1 - .09 * w; v.z *= 1 - .09 * w; if (v.y < -.12) v.y = -.12 + (v.y + .12) * .25; }
    V.set(key, pts.length / 3); idx.push(pts.length / 3); pts.push(v.x, v.y, v.z);
  }
  if (shape === 4) for (let i = 0; i < pts.length; i += 3) { const x = pts[i], y = pts[i + 1], z = pts[i + 2], t = ss(.34, .10, Math.hypot(x / .95, (y - .02) / 1.25)); pts[i + 2] = z * (1 - .97 * t * (y > -.1 ? 1 : .6)); }
  const G = new THREE.BufferGeometry(), I = []; for (let i = 0; i < idx.length; i += 3) if (idx[i] !== idx[i + 1] && idx[i + 1] !== idx[i + 2] && idx[i] !== idx[i + 2]) I.push(idx[i], idx[i + 1], idx[i + 2]); G.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3)); G.setIndex(I); G.computeVertexNormals();
  const ice = [], n = pts.length / 3; for (let i = 0; i < n; i++) { const y = pts[i * 3 + 1], w = ss(.16, .0, y), under = glass * ss(.03, -.03, y); ice.push(clamp((shape === 6 ? .86 : .22 + .34 * w + .22 * n3(pts[i * 3] * 4, y * 4, pts[i * 3 + 2] * 4)) * (1 - glass) + glass * (.12 + .88 * under), 0, 1), (shape === 6 ? .12 : .8) * (1 - under), clamp(.30 + .45 * w + (shape === 6 ? .35 : 0) - under * .52, 0, 1.2), (seed * .137) % 1); }
  G.setAttribute('aIce', new THREE.Float32BufferAttribute(ice, 4)); g.dispose(); return creased(G, shape === 3 ? .75 : .90);
}
/** A berg turning over, t seconds after it stirs: { turn: radians, heave: metres for a berg 1 m across, on: how wild the water is 0–1 }. It trembles, leans, goes over past half a turn and swings itself still        pure */
export function rollAt(t) {
  if (t <= 0) return { turn: 0, heave: 0, on: 0 }; const T0 = 2.2, T1 = 7.4, END = Math.PI * .94; if (t < T0) { const k = t / T0; return { turn: .10 * k * k + .018 * Math.sin(t * 7) * k, heave: .010 * Math.sin(t * 5) * k, on: .18 * k }; }
  if (t < T1) { const u = (t - T0) / (T1 - T0), k = u * u * (3 - 2 * u); return { turn: .10 + (END - .10) * k ** 1.15, heave: .10 * Math.sin(Math.PI * k), on: Math.max(.18, Math.sin(Math.PI * Math.min(1, u * 1.05))) }; }
  const q = t - T1, d = Math.exp(-q / 5.5); return { turn: END + .34 * Math.sin(q * 1.15) * d, heave: -.055 * Math.sin(q * 1.6) * d, on: d * .8 };
}

/** Every face its own flat light, but smooth across edges softer than about 28°: hewn ice, not a pebble        pure but for three's geometry */
export function creased(g, cos = .88) {
  const P = g.attributes.position.array, A = g.attributes.aIce.array, I = g.index.array, F = [], at = new Map(); for (let i = 0; i < I.length; i += 3) { const [a, b, c] = [I[i] * 3, I[i + 1] * 3, I[i + 2] * 3], u = [P[b] - P[a], P[b + 1] - P[a + 1], P[b + 2] - P[a + 2]], v = [P[c] - P[a], P[c + 1] - P[a + 1], P[c + 2] - P[a + 2]], n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], l = Math.hypot(...n) || 1e-9; F.push([n[0] / l, n[1] / l, n[2] / l, l]); for (let k = 0; k < 3; k++) (at.get(I[i + k]) || at.set(I[i + k], []).get(I[i + k])).push(i / 3); }
  const p = new Float32Array(I.length * 3), nn = new Float32Array(I.length * 3), ic = new Float32Array(I.length * 4); for (let i = 0; i < I.length; i++) { const f = F[(i / 3) | 0], n = [0, 0, 0]; for (const j of at.get(I[i])) { const q = F[j]; if (q[0] * f[0] + q[1] * f[1] + q[2] * f[2] > cos) for (let k = 0; k < 3; k++) n[k] += q[k] * q[3]; } const l = Math.hypot(...n) || 1; for (let k = 0; k < 3; k++) { p[i * 3 + k] = P[I[i] * 3 + k]; nn[i * 3 + k] = l > 1e-8 ? n[k] / l : f[k]; } for (let k = 0; k < 4; k++) ic[i * 4 + k] = A[I[i] * 4 + k]; }
  const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.BufferAttribute(p, 3)); G.setAttribute('normal', new THREE.BufferAttribute(nn, 3)); G.setAttribute('aIce', new THREE.BufferAttribute(ic, 4)); G.computeBoundingSphere(); g.dispose(); return G;
}

export class Icebergs {
  constructor(parent, spec, { toLocal, heightAt, whereAt, uTime, low = false, engine = true }) {
    this.group = new THREE.Group(); this.group.name = 'Icebergs'; parent.add(this.group); this.mat = iceMaterial({ kind: 'berg', gain: engine ? 1 : 1.25, glow: glowFor(engine), uTime }); this.low = low; this.whereAt = whereAt; this.t = 0; this.tiles = []; this.runs = []; this.rolls = []; this.geo = new Map();
    const [la, lo] = spec.origin, o = toLocal(la, lo), e = toLocal(la, lo + .01), n = toLocal(la + .01, lo), ky = 6378137 * Math.PI / 180, kx = ky * Math.cos(la * Math.PI / 180), ex = (e.x - o.x) / (.01 * kx), nz = (n.z - o.z) / (.01 * ky), at = this.at = (x, y) => [o.x + x * ex, o.z + y * nz], M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), C = new THREE.Vector3(), Sc = new THREE.Vector3();
    const groups = new Map(), T = spec.tileM ?? 900; (spec.list || []).forEach((b, i) => { const [X, Z] = at(b[0], b[1]), v = (i * 7) % 2, k = `${Math.floor(X / T)},${Math.floor(Z / T)},${b[3]},${v}`; (groups.get(k) || groups.set(k, { shape: b[3], v, items: [] }).get(k)).items.push([X, Z, b, i]); });
    for (const { shape, v, items } of groups.values()) {
      const make = (d, name) => { const m = new THREE.InstancedMesh(this._geo(shape, v, d), this.mat, items.length); m.name = name; m.receiveShadow = true; m.userData.bake = false; return m; }, near = make(low ? 2 : shape === 6 ? 2 : 4, `Ice near ${shape}${v}`), far = make(shape === 6 ? 1 : 2, `Ice far ${shape}${v}`); let x = 0, z = 0;
      items.forEach(([X, Z, b, i], k) => { const s = b[2], sand = b[7] == null, y = sand ? heightAt(X, Z) - s * (shape === 6 ? .10 : .05) : b[7], r = rng(i * 131 + 7); E.set((r() - .5) * (sand ? .5 : .14), (b[4] || 0) * Math.PI / 180, (r() - .5) * (sand ? .5 : .14)); M.compose(C.set(X, y, Z), Q.setFromEuler(E), Sc.set(s, s * (.8 + .4 * r()), s * (.75 + .4 * r()))); near.setMatrixAt(k, M); far.setMatrixAt(k, M); x += X / items.length; z += Z / items.length; });
      const R = Math.max(...items.map(([X, Z, b]) => Math.hypot(X - x, Z - z) + b[2])), big = Math.max(...items.map(([, , b]) => b[2])); for (const m of [near, far]) { m.computeBoundingSphere(); this.group.add(m); } far.userData.noShadow = true; if (big < 1.2) near.userData.noShadow = true; this.tiles.push({ near, far, x, z, R, sharp: clamp(big * 16, 60, 420), reach: clamp(big * 420, 260, 6000) });
    }
    for (const q of spec.drift || []) { const P = q.path.map(([x, y, h]) => [...at(x, y), h ?? q.level]), L = [0]; for (let i = 1; i < P.length; i++) L.push(L[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1])); const r = rng((q.seed ?? 3) * 977 + 1), kinds = q.shapes || [0, 2, 3, 5]; const by = new Map(); for (let i = 0; i < q.count; i++) { const sh = kinds[i % kinds.length]; (by.get(sh) || by.set(sh, []).get(sh)).push({ u: (i + r() * .6) / q.count, s: q.sizes[0] + (q.sizes[1] - q.sizes[0]) * r() ** 1.6, side: (r() - .5) * 2, yaw: r() * 6.28, spin: (r() - .5) * .05, f: .7 + r() * .6 }); }
      for (const [sh, items] of by) { const m = new THREE.InstancedMesh(this._geo(sh, 1, low ? 2 : 4), this.mat, items.length); m.name = `Ice adrift ${sh}`; m.receiveShadow = true; m.userData.bake = false; m.frustumCulled = false; m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); this.group.add(m); this.runs.push({ m, items, q, P, L, end: L.at(-1), mx: P.reduce((a, p) => a + p[0], 0) / P.length, mz: P.reduce((a, p) => a + p[1], 0) / P.length }); } }
    for (const q of spec.rolls || []) { const [X, Z] = at(q.x, q.y), S = q.sizeM ?? 34, a = (q.headDeg || 0) * Math.PI / 180, g = bergGeometry(q.shape ?? 0, q.seed ?? 5, low ? 3 : 5, 1), m = new THREE.Mesh(g, this.mat); m.name = 'Ice that turns over'; m.userData.bake = false; m.receiveShadow = true; m.scale.setScalar(S); const dx = Math.sin(a), dz = -Math.cos(a), W = 400, f = () => ({ x: X, z: Z, fx: 1, fz: 0, y: q.level }), up = (s) => 1 - s / W;      // (its white water on one clock of 400 s)
      const jets = [[2.6, S * .16, S * .30, 60, S * .075, .55], [4.2, S * .42, S * .46, 170, S * .11, .75], [5.4, S * .56, S * .56, 220, S * .13, .60], [6.6, S * .34, S * .66, 170, S * .12, .30], [8.6, S * .16, S * .62, 90, S * .09, .1]].map(([s, highM, wideM, puffs, sizeM, k]) => ({ atM: 0, right: 0, y: q.level, everyS: W, phase: up(s), highM, wideM, puffs, sizeM, gust: [dx * k * 2, dz * k * 2] })), water = new SwellBursts(this.group, jets, { frameAt: f, low }); this.group.add(m); this.rolls.push({ q, m, water, X, Z, S, axis: new THREE.Vector3(-dz, 0, dx).normalize(), dx, dz, t: null }); }
    this.v = { M, Q, E, C, Sc }; this.tick(0, null);
  }
  _geo(shape, v, d) { const k = `${shape},${v},${d}`; if (!this.geo.has(k)) this.geo.set(k, bergGeometry(shape, 3 + shape * 5 + v * 11, d)); return this.geo.get(k); }
  tick(dt, camera) {
    this.t += Math.min(.1, dt || 0); const t = this.t, c = camera?.position, { M, Q, E, C, Sc } = this.v;
    if (c) for (const q of this.tiles) { const d = Math.hypot(q.x - c.x, q.z - c.z) - q.R; q.near.visible = d < q.sharp; q.far.visible = !q.near.visible && d < q.reach; }
    for (const R of this.runs) { R.m.visible = !c || Math.hypot(R.mx - c.x, R.mz - c.z) < R.end + 900; if (!R.m.visible) continue; R.items.forEach((b, i) => { const d = ((b.u * R.end + t * (R.q.speed ?? .7)) % R.end + R.end) % R.end; let j = 1; while (j < R.L.length - 1 && R.L[j] < d) j++; const k = (d - R.L[j - 1]) / (R.L[j] - R.L[j - 1] || 1), A = R.P[j - 1], B = R.P[j], l = Math.hypot(B[0] - A[0], B[1] - A[1]) || 1, w = (R.q.wideM ?? 10) * b.side, end = ss(0, 25, d) * ss(R.end, R.end - 25, d);
      E.set(.04 * Math.sin(t * .5 * b.f + i), b.yaw + t * b.spin, .04 * Math.sin(t * .43 * b.f + i * 2)); M.compose(C.set(A[0] + (B[0] - A[0]) * k - (B[1] - A[1]) / l * w, A[2] + (B[2] - A[2]) * k - b.s * .5 * (1 - end) + .03 * Math.sin(t * .8 * b.f + i), A[1] + (B[1] - A[1]) * k + (B[0] - A[0]) / l * w), Q.setFromEuler(E), Sc.set(b.s, b.s, b.s * .85)); R.m.setMatrixAt(i, M); }); R.m.instanceMatrix.needsUpdate = true; }
    const s = c && this.whereAt ? this.whereAt(c) : null; if (s != null) this.s = s;
    for (const r of this.rolls) { const { q, m, water, X, Z, S } = r, on = this.s != null && this.s >= q.fromM && this.s <= q.toM; if (!on) { if (this.s != null && this.s < q.fromM) r.t = null; } else r.t = (r.t ?? 0) + Math.min(.1, dt || 0); const w = rollAt(r.t ?? 0), rest = .012 * Math.sin(t * .55); m.quaternion.setFromAxisAngle(r.axis, w.turn + rest); const far = c ? Math.hypot(X - c.x, Z - c.z) : 0; m.visible = far < 3000; m.position.set(X + r.dx * S * .10 * Math.min(1, w.turn / 3), q.level + w.heave * S + .02 * S * (1 - Math.cos(w.turn)) * .5, Z + r.dz * S * .10 * Math.min(1, w.turn / 3)); water.mesh.visible = r.t != null && r.t > .5 && r.t < 40; if (water.mesh.visible) water.t.value = r.t; }
  }
  dispose() { for (const g of this.geo.values()) g.dispose(); for (const r of this.rolls) { r.m.geometry.dispose(); r.water.dispose(); } for (const m of this.group.children) m.isInstancedMesh && m.dispose(); this.mat.dispose(); this.group.removeFromParent(); }
}
