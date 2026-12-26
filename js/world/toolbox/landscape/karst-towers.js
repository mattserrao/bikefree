// Limestone towers that stand straight up out of a plain or a lake: seven shapes of tower (loaf, pillar, leaning fang, twin, stepped, long ridge, haystack), worn in at the waterline, wooded on their backs and ledges. [ninhbinh treatment, 25 Dec 2026]
//
//   scene "karstTowers": { "list": [[lat, lon, height m, width m, turn °, wood 0–1, shape 0–6 (left out: by its place), 7 a needle, true: it stands on the ground there, not on footY], …], "footY": the ground or water they stand on, m over the sea (left out: the ground at each), "rock", "rock2": its two greys, "leaf", "leaf2": its woods, "reachM": 9000,
//     "massif": { "fromM", "toM", "halfM", "highM", "seed" } a mountain the road goes through, its two mouths by the ride's metres (what lies inside: landscape/river-cave.js "hole") }
//   const K = new KarstTowers(parent, cfg, { heightAt, toLocal, frameAt, low, gain })      K.group · K.tick(dt, camera) · K.dispose()
// Cost: a tower is drawn whole within 420 m, plainer beyond; trees stand as leafy crowns near by, as lumps further off, as a few great lumps on the horizon. The engine's skin for it: js/engine/karst-skin.js.
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';
import { metreNoise as N } from './ice-tongues.js';

const TAU = Math.PI * 2, ss = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); }, mix = (a, b, t) => a + (b - a) * t;
/** each shape: how wide it is at heights 0–1, how long for its width, how far it leans, how deep its folds are, how much a saddle parts its top */
const SHAPES = [
  { prof: [[0, 1.02], [.06, 1], [.45, .93], [.68, .80], [.84, .58], [.95, .30], [1, 0]], long: 1.12, lean: .03, fold: 1, twin: 0 },
  { prof: [[0, 1.10], [.05, 1], [.30, .84], [.62, .76], [.84, .60], [.95, .34], [1, 0]], long: 1.0, lean: .05, fold: 1.15, twin: 0 },
  { prof: [[0, 1.12], [.06, 1], [.30, .80], [.58, .62], [.80, .42], [.94, .20], [1, 0]], long: 1.18, lean: .16, fold: 1.2, twin: 0 },
  { prof: [[0, 1.05], [.05, 1], [.42, .90], [.66, .78], [.86, .55], [.96, .28], [1, 0]], long: 1.55, lean: .02, fold: 1, twin: .34 },
  { prof: [[0, 1.08], [.05, 1], [.34, .95], [.40, .80], [.66, .72], [.71, .54], [.90, .40], [.97, .20], [1, 0]], long: 1.1, lean: .04, fold: .9, twin: 0 },
  { prof: [[0, 1.05], [.05, 1], [.50, .90], [.72, .74], [.88, .50], [.96, .26], [1, 0]], long: 1.95, lean: .02, fold: 1.1, twin: .16 },
  { prof: [[0, 1.16], [.05, 1.04], [.26, .90], [.50, .72], [.72, .50], [.90, .26], [1, 0]], long: 1.05, lean: .02, fold: .8, twin: 0 },
  { prof: [[0, 1.30], [.08, 1.10], [.24, .92], [.32, .74], [.55, .60], [.62, .43], [.82, .27], [.94, .13], [1, 0]], long: 2.7, lean: .10, fold: 2.6, twin: .42, small: true },      // (7: a needle, asked for by name only)
];
const profAt = (P, t) => { let i = 0; while (i < P.length - 2 && t > P[i + 1][0]) i++; const [a, b] = P[i], [c, d] = P[i + 1], k = ss(a, c, t); return mix(b, d, k * .55 + .45 * Math.max(0, Math.min(1, (t - a) / (c - a)))); };

/** One tower, a metre high and wide: { pos, nor, col (rock or leaf), ix, tops: [[x, y, z, how flat], …] where trees may stand }        pure but for three's vectors */
export function towerShape(kind, seed, seg, rings, C) {
  const Q = SHAPES[kind], r = randomSequence(seed), lobes = Array.from({ length: 6 }, (_, i) => [i + 2, r() * TAU, (.13 / (i * .55 + 1)) * (.5 + .8 * r())]), clefts = Array.from({ length: 7 }, () => [r() * TAU, (.05 + .10 * r()) * Q.fold, .10 + .12 * r(), r()]), la = r() * TAU, ph = r() * 40, H = [], P = [];
  const at = (a, t) => {
    let k = 1; for (const [n, p, w] of lobes) k += w * Math.sin(a * n + p + t * (n - 2) * .45); for (const [p, w, wide, up] of clefts) { const d = ((a - p + TAU * 1.5) % TAU) - Math.PI; k -= w * Math.exp(-(d * d) / (wide * wide * .5)) * (.35 + .65 * ss(0, .5, t + up * .4)); }
    const cx = Math.cos(a), cz = Math.sin(a), foot = 1 - .10 * Math.exp(-(((t - .018) / .012) ** 2)), led = .028 * N(a * 6 + ph, t * 22, 1, seed) + .020 * N(a * 15 + ph, t * 50, 1, seed + 3), flute = .020 * N(a * 34 + ph, t * 5, 1, seed + 5); const d = .5 * k * (profAt(Q.prof, t) * foot + (led + flute) * ss(1, .9, t)), lean = Q.lean * t * t;
    let y = t; if (Q.twin) y -= Q.twin * Math.exp(-((cx * d * 2 / .30) ** 2)) * ss(.45, 1, t) * t; return [cx * d * Math.sqrt(Q.long) + Math.cos(la) * lean, y, cz * d / Math.sqrt(Q.long) + Math.sin(la) * lean];
  };
  for (let i = 0; i <= rings; i++) { const t = (i / rings) ** .94; for (let j = 0; j <= seg; j++) P.push(...at(j / seg * TAU, t)); }
  const ix = []; for (let i = 0; i < rings; i++) for (let j = 0; j < seg; j++) { const a = i * (seg + 1) + j, b = a + 1, c = a + seg + 1, d = c + 1; ix.push(a, c, b, b, c, d); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(ix); g.computeVertexNormals(); const nr = g.attributes.normal; for (let i = 0; i <= rings; i++) { const a = i * (seg + 1), b = a + seg, n = new THREE.Vector3(nr.getX(a) + nr.getX(b), nr.getY(a) + nr.getY(b), nr.getZ(a) + nr.getZ(b)).normalize(); nr.setXYZ(a, n.x, n.y, n.z); nr.setXYZ(b, n.x, n.y, n.z); }
  const col = [], tops = []; for (let i = 0; i <= rings; i++) for (let j = 0; j <= seg; j++) {
    const k = i * (seg + 1) + j, x = P[k * 3], y = P[k * 3 + 1], z = P[k * 3 + 2], ny = nr.getY(k), n1 = N(j / seg * 26, y * 9, 1, seed + 7), n2 = N(j / seg * 9, y * 3, 1, seed + 8), up = Q.small ? .5 * ss(.12, .02, y) : ss(.20, .52, ny + .22 * n1 + (y > .45 ? .34 * ss(.45, .85, y) : 0)); const tone = .5 + .5 * n2, ao = mix(.72, 1, ss(0, .10, y));
    const c = [0, 1, 2].map((q) => mix(mix(C.rock[q], C.rock2[q], tone) * (1 + .16 * n1), mix(C.leaf[q], C.leaf2[q], .5 + .5 * n1), up) * ao); col.push(...c); if (j < seg && up > .42 && y > .05) tops.push([x, y, z, up]);
  }
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); return { g, tops };
}

/** A tree's crown seen from outside: a lump of leaves, pale above and dark below; near by with loose sprays of leaves standing out of it. */
export function crownShape(detail, sprays, seed, C) {
  const r = randomSequence(seed), g0 = new THREE.IcosahedronGeometry(.5, detail), p = g0.attributes.position, pos = [], nor = [], col = [], v = new THREE.Vector3(), put = (x, y, z, n, k) => { pos.push(x, y, z); nor.push(n.x, n.y, n.z); col.push(...[0, 1, 2].map((q) => mix(C.leaf[q], C.leaf2[q], k) * (.42 + .72 * k))); };
  const lump = (q) => 1 + .30 * N(q.x * 5 + 9, q.y * 5 + q.z * 3, 1, seed) + .16 * N(q.x * 11, q.z * 11 + q.y * 7, 1, seed + 1), full = (q) => { const k = lump(q); return [q.x * k, (q.y + .30) * k * .86, q.z * k]; };
  for (let i = 0; i < p.count; i++) { v.set(p.getX(i), p.getY(i), p.getZ(i)); const [x, y, z] = full(v), n = v.clone().normalize(); n.y = n.y * .8 + .25; n.normalize(); put(x, y, z, n, Math.max(0, Math.min(1, .45 + n.y * .55 + .22 * N(v.x * 9, v.z * 9 + v.y * 5, 1, seed + 2)))); }
  for (let i = 0; i < sprays; i++) { const n = new THREE.Vector3(r() - .5, r() * .9 - .22, r() - .5).normalize(); v.copy(n).multiplyScalar(.5); const [x, y, z] = full(v), s = new THREE.Vector3(r() - .5, r() - .5, r() - .5).cross(n).normalize(), L = .10 + .11 * r(), w = .05 + .05 * r(), k = Math.max(0, Math.min(1, .55 + n.y * .5 + (r() - .5) * .4)), o = new THREE.Vector3(x, y, z), tip = o.clone().addScaledVector(n, L), a = o.clone().addScaledVector(s, w).addScaledVector(n, L * .35), b = o.clone().addScaledVector(s, -w).addScaledVector(n, L * .35); for (const q of [o, a, tip, o, tip, b]) put(q.x, q.y, q.z, n, k); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); return g;
}

export class KarstTowers {
  constructor(parent, cfg, { heightAt, toLocal, frameAt, low = false, gain = 1, hole = null }) {
    const lin = (h, k = 1) => new THREE.Color(h).toArray().map((v) => v * k * gain), C = { rock: lin(cfg.rock || '#6f6d65'), rock2: lin(cfg.rock2 || '#928f84'), leaf: lin(cfg.leaf || '#22381a'), leaf2: lin(cfg.leaf2 || '#4c6a2c') }; this.low = low; this.group = new THREE.Group(); this.group.name = 'Karst'; parent.add(this.group); this.C = C;
    this.mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .95 }); this.leafMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .8, side: THREE.DoubleSide }); this.reach = cfg.reachM || 9000;
    const fine = low ? [30, 22] : [64, 48], R = randomSequence(4711); this.shapes = SHAPES.map((_, k) => ({ near: towerShape(k, 100 + k * 17, ...(_.small ? [36, 24] : fine), C), far: towerShape(k, 100 + k * 17, ..._.small ? [11, 7] : [low ? 16 : 24, low ? 12 : 18], C), list: [] }));
    const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), S = new THREE.Vector3(), O = new THREE.Vector3(), v = new THREE.Vector3(); this.towers = [];
    for (const [la, lo, h, w, turn, wood = 1, kind, land] of cfg.list || []) {
      const p = toLocal(la, lo), q = randomSequence(Math.round(p.x * 7 + p.z * 13)), k = kind ?? Math.floor(q() * 7) % 7, y = land || cfg.footY == null ? heightAt(p.x, p.z) : cfg.footY, dip = 3 + h * .02 + (land ? w * .5 : 0), t = { x: p.x, z: p.z, r: w * .8, h, k }; E.set(0, turn != null ? turn * Math.PI / 180 : q() * TAU, 0); Q.setFromEuler(E); M.compose(O.set(p.x, y - dip, p.z), Q, S.set(w, h + dip, w)); t.m = M.toArray(); this.shapes[k].list.push(t);
      // its trees: near ones many and small, far ones few and great, the same woods
      const T = this.shapes[k].near.tops, area = w * h, n = Math.round(Math.min(low ? 120 : 620, area * .058) * wood); const spot = (count, size) => { const out = []; for (let i = 0; i < count; i++) { const [x, yy, z, up] = T[Math.floor(q() * T.length)]; if (q() > .35 + .65 * up) continue; v.set(x + (q() - .5) * .05, yy, z + (q() - .5) * .05).applyMatrix4(M); const s = size * (.65 + .7 * q()) * (yy > .7 ? 1.12 : .82); if (v.y < y + 2.5) continue; E.set((q() - .5) * .3, q() * TAU, (q() - .5) * .3); const m = new THREE.Matrix4().compose(v.clone().setY(v.y - s * .30), new THREE.Quaternion().setFromEuler(E), new THREE.Vector3(s, s * (.85 + .4 * q()), s)); out.push(...m.elements); } return new Float32Array(out); };
      const base = h < 40 ? 1.1 + h * .09 : Math.max(3.4, Math.min(6.4, h * .046)); t.wood = [spot(n, base), spot(Math.round(n * .62), base * 1.25), spot(Math.round(n * .26), base * 2.0)]; this.towers.push(t);
    }
    if (cfg.massif && frameAt?.(0)) this._massif(cfg.massif, frameAt, hole);
    this.crowns = [crownShape(1, low ? 0 : 46, 7, C), crownShape(1, 0, 8, C), crownShape(0, 0, 9, C)]; this.meshes = []; const inst = (g, mat, n, name, shadow) => { const m = new THREE.InstancedMesh(g, mat, Math.max(1, n)); m.name = name; m.count = 0; m.frustumCulled = false; m.castShadow = shadow; m.receiveShadow = true; m.userData.bake = false; m.userData.engS = 1; this.group.add(m); return m; };
    this.shapes.forEach((s, i) => { s.nearM = inst(s.near.g, this.mat, s.list.length, `Karst tower ${i}`, true); s.farM = inst(s.far.g, this.mat, s.list.length, `Karst tower ${i} far`, false); });
    const most = (k, r) => { const a = this.towers.map((t) => t.wood[k].length / 16).sort((p, q) => q - p); return Math.round(a.slice(0, r).reduce((p, q) => p + q, 0)); }; this.woods = [inst(this.crowns[0], this.leafMat, most(0, 9), 'Karst trees near', true), inst(this.crowns[1], this.leafMat, most(1, 46), 'Karst trees', false), inst(this.crowns[2], this.leafMat, most(2, 400), 'Karst trees far', false)]; this.at = null;
  }
  /** The mountain over the river cave: a long loaf of rock laid along the road, open where the road goes in and comes out (hole(s, r, h) → true inside the opening). */
  _massif(q, frameAt, hole) {
    const A = q.fromM, B = q.toM, half = q.halfM ?? 150, high = q.highM ?? 135, seed = q.seed ?? 5, low = this.low, nu = low ? 120 : 300, nv = low ? 18 : 46, mid = (A + B) / 2, L = (B - A) / 2, C = this.C, pos = [], nor = [], raw = [];
    const P = [[0, 1.0], [.05, .985], [.38, .93], [.62, .82], [.80, .62], [.92, .36], [1, 0]], put = (s, r, h) => { const f = frameAt(Math.max(0, s)); return [f.x - f.fz * r, f.y + h, f.z + f.fx * r]; };
    for (let j = 0; j <= nv; j++) { const t = (j / nv) ** .95; for (let i = 0; i <= nu; i++) {
      const a = i / nu * TAU, c = Math.cos(a), s = Math.sin(a), k = (Math.abs(c) ** 5 + Math.abs(s) ** 3.2) ** (-1 / 4.2), w = profAt(P, t), end = ss(.86, .97, Math.abs(c)), side = 1 - end, wob = (.10 * N(a * 5, t * 1.5, 1, seed) + .06 * N(a * 13, t * 3, 1, seed + 1) + .030 * N(a * 34, t * 9, 1, seed + 2) + .018 * N(a * 80, t * 3, 1, seed + 6)) * mix(1, .10, end * ss(.35, .1, t)), led = .014 * N(a * 7, t * 26, 1, seed + 3);
      const sx = mid + c * k * (L * (1 - (1 - w) * .30) + (wob + led) * 70) , rr = -6.5 + s * k * half * (w + wob + led) - 0, top = high * (.72 + .28 * N(c * 2.4 + 5, s * 1.1, 1, seed + 4) + .16 * N(c * 6 + 5, s * 2, 1, seed + 5)), h = -3 + (top + 3) * t; raw.push([sx, rr, h]); pos.push(...put(sx, rr, h)); } }
    const ix = []; for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = j * (nu + 1) + i, b = a + 1, c = a + nu + 1, d = c + 1; for (const T of [[a, c, b], [b, c, d]]) { if (hole && T.every((k) => hole(...raw[k]))) continue; ix.push(...T); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(ix); g.computeVertexNormals(); const nr = g.attributes.normal; { const c = new THREE.Vector3(), o = put(mid, -6.5, 10), k = Math.floor(nv * .4) * (nu + 1) + Math.floor(nu / 4); c.set(pos[k * 3] - o[0], 0, pos[k * 3 + 2] - o[2]); if (c.x * nr.getX(k) + c.z * nr.getZ(k) < 0) { for (let i = 0; i < ix.length; i += 3) { const t = ix[i + 1]; ix[i + 1] = ix[i + 2]; ix[i + 2] = t; } g.setIndex(ix); g.computeVertexNormals(); } }
    const n2 = g.attributes.normal, col = [], T = []; for (let k = 0; k < raw.length; k++) { const [s, r, h] = raw[k], ny = n2.getY(k), a = N(s, h, 23, seed + 7), b = N(s + r, h, 61, seed + 8), up = ss(.24, .56, ny + .24 * a), c = [0, 1, 2].map((q2) => mix(mix(C.rock[q2], C.rock2[q2], .5 + .5 * b) * (1 + .16 * a), mix(C.leaf[q2], C.leaf2[q2], .5 + .5 * a), up) * mix(.75, 1, ss(-1, 8, h))); col.push(...c); if (up > .4 && h > 9) T.push(k); }
    g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.computeBoundingSphere(); const m = this.massif = new THREE.Mesh(g, this.mat); m.name = 'Karst tower massif'; m.castShadow = m.receiveShadow = true; m.userData.bake = false; m.userData.engS = 1; this.group.add(m);
    // its woods, in pieces along the road, so that only the near ones are drawn leaf by leaf
    const cut = low ? 3 : 7, R = randomSequence(seed), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), O = new THREE.Vector3(), S = new THREE.Vector3(), parts = Array.from({ length: cut }, () => [[], [], []]); for (const [lod, n, size] of [[0, low ? 300 : 1500, 7.2], [1, low ? 260 : 900, 9.4], [2, 260, 16]]) for (let i = 0; i < n; i++) { const k = T[Math.floor(R() * T.length)], s = size * (.6 + .8 * R()); E.set((R() - .5) * .3, R() * TAU, (R() - .5) * .3); M.compose(O.set(pos[k * 3] + (R() - .5) * 6, pos[k * 3 + 1] - s * .3, pos[k * 3 + 2] + (R() - .5) * 6), Q.setFromEuler(E), S.set(s, s * (.85 + .4 * R()), s)); parts[Math.max(0, Math.min(cut - 1, Math.floor((raw[k][0] - A) / (B - A) * cut)))][lod].push(...M.elements); }
    parts.forEach((p, i) => { const o = put(A + (B - A) * (i + .5) / cut, 0, 40); this.towers.push({ x: o[0], z: o[2], r: 150, h: high, wood: p.map((a) => new Float32Array(a)) }); });
  }
  tick(dt, camera) {
    const c = camera?.position; if (!c) return; const e = camera.matrixWorld.elements, l = Math.hypot(e[8], e[10]) || 1, dx = -e[8] / l, dz = -e[10] / l, A = this.at; if (A && (c.x - A[0]) ** 2 + (c.z - A[1]) ** 2 < 400 && dx * A[2] + dz * A[3] > .982) return; this.at = [c.x, c.z, dx, dz];
    const seen = (t, r) => { const x = t.x - c.x, z = t.z - c.z, d = Math.hypot(x, z); return d < r + 130 || (d < this.reach && (x * dx + z * dz) > d * .42 - t.r); }, dist = (t) => Math.hypot(t.x - c.x, t.z - c.z) - t.r * .6;
    for (const s of this.shapes) { let a = 0, b = 0; for (const t of s.list) { if (!seen(t, 60)) continue; if (dist(t) < Math.min(this.low ? 240 : 420, 60 + t.h * 6)) s.nearM.instanceMatrix.array.set(t.m, 16 * a++); else s.farM.instanceMatrix.array.set(t.m, 16 * b++); } for (const [m, n] of [[s.nearM, a], [s.farM, b]]) { m.count = n; m.visible = n > 0; m.instanceMatrix.needsUpdate = true; } }
    const n = [0, 0, 0], near = this.towers.filter((t) => seen(t, 20)).map((t) => [dist(t), t]).sort((p, q) => p[0] - q[0]); for (const [d, t] of near) { const k = d < (this.low ? 0 : 170) ? 0 : d < (this.low ? 420 : 900) ? 1 : 2; for (let j = k; j < 3; j++) { const m = this.woods[j], q = j === 2 && d > 1700 ? t.wood[j].subarray(0, (t.wood[j].length >> 5) * 16 || t.wood[j].length) : t.wood[j]; if (n[j] * 16 + q.length > m.instanceMatrix.array.length) continue; m.instanceMatrix.array.set(q, n[j] * 16); n[j] += q.length / 16; break; } } this.woods.forEach((m, j) => { m.count = n[j]; m.visible = n[j] > 0; m.instanceMatrix.needsUpdate = true; });
  }
  dispose() { for (const s of this.shapes) { s.near.g.dispose(); s.far.g.dispose(); } for (const g of this.crowns) g.dispose(); this.massif?.geometry.dispose(); this.mat.dispose(); this.leafMat.dispose(); this.group.removeFromParent(); }
}
