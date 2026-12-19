// What stands along Tokyo's streets and over its corners, built into the city's own meshes (city-blocks.js: no draw call of its own). [tokyo marquee, 19 Dec 2026]
//   "cityBlocks": { "landmarks": [{ kind: 'clocktower', lat, lon, y, rot }, { kind: 'signals' }, { kind: 'lamps', everyM, zones }, { kind: 'parked', zones }, { kind: 'subway', atM, side }] }
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';
const h1 = (a, b = 0) => { const s = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return s - Math.floor(s); };
import { posedFigure, randomLook, CLIP } from '../life/figures/people.js';

const C = (h) => new THREE.Color(h), B0 = [0, 0, 1, 1], G0 = [0, 0, 0, 0];
/** a frame on the ground: (along, right, up) → world */
const at = (x, y, z, fx, fz) => (a, r, u) => [x + fx * a - fz * r, y + u, z + fz * a + fx * r];
const boxIn = (S, T, a0, a1, r0, r1, u0, u1, col) => { const kk = T(0, 0, 1)[1] - T(0, 0, 0)[1]; u0 *= kk; u1 *= kk; const p = [T(a0, r0, 0), T(a1, r0, 0), T(a1, r1, 0), T(a0, r1, 0)].map((q) => [q[0], q[2]]), y = T(0, 0, 0)[1]; let A = 0; for (let i = 0; i < 4; i++) { const [x, z] = p[i], [u, w] = p[(i + 1) % 4]; A += x * w - u * z; } if (A < 0) p.reverse(); S.prism(p, y + u0, y + u1, col, true, true); };
const pole = (S, x, y, z, r0, r1, h, n, col) => { for (let i = 0; i < n; i++) { const a = i / n * 6.2832, b = (i + 1) / n * 6.2832, q = [[Math.cos(a), Math.sin(a)], [Math.cos(b), Math.sin(b)]], P = (k, r, u) => [x + q[k][0] * r, y + u, z + q[k][1] * r], nn = [(q[0][0] + q[1][0]) / 2, 0, (q[0][1] + q[1][1]) / 2], V = [P(0, r0, 0), P(0, r1, h), P(1, r1, h), P(1, r0, 0)]; for (const k of [0, 1, 2, 0, 2, 3]) S.v(...V[k], nn, col, col, [0, 0, 1, 1], B0, G0); } };
const solid = (S, g, M, tone = 1) => { const P = g.attributes.position, N = g.attributes.normal, K = g.attributes.color, I = g.index ? g.index.array : [...Array(P.count).keys()], v = new THREE.Vector3(), n = new THREE.Vector3(), nm = new THREE.Matrix3().getNormalMatrix(M), c = new THREE.Color(); for (const i of I) { v.fromBufferAttribute(P, i).applyMatrix4(M); n.fromBufferAttribute(N, i).applyMatrix3(nm).normalize(); c.setRGB(K.getX(i) * tone, K.getY(i) * tone, K.getZ(i) * tone); S.v(v.x, v.y, v.z, [n.x, n.y, n.z], c, c, [0, 0, 1, 1], B0, G0); } };

export function build(chunk, { UV }, { toLocal, heightAt, low, list, avenue = null, frameAt = null, crowdAt = () => null, light = null }) {
  const chip = (i) => UV.chip(i), RED = 0, WHITE = 1, AMBER = 2, GREEN = 3, BLUE = 6, dark = C('#4a5054'), grey = C('#8d9498');
  const face = (N, T, a, r, u, w, h, uv, dir) => { const p = [T(a, r - w / 2 * dir, u - h / 2), T(a, r + w / 2 * dir, u - h / 2), T(a, r + w / 2 * dir, u + h / 2), T(a, r - w / 2 * dir, u + h / 2)]; N.quad(p[1], p[0], p[3], p[2], uv); };
  for (const q of list) {
    if (q.kind === 'clocktower') {   // a stone stage over the corner, four clock faces, a stepped cap and a finial
      const p = toLocal(q.lat, q.lon), y = heightAt(p.x, p.z) + (q.y || 31), a = (q.rot || 0) * Math.PI / 180, k0 = q.scale || 1, T = ((t) => (u, v, w) => t(u * k0, v * k0, w * k0))(at(p.x, y, p.z, Math.cos(a), Math.sin(a))), { skin: S, signs: N } = chunk(p.x, p.z), st = C('#d8cbb2'), st2 = C('#b9ab92'), cu = C('#5f7f78');
      boxIn(S, T, -4.4, 4.4, -4.4, 4.4, -.5, 1.6, st2); boxIn(S, T, -3.7, 3.7, -3.7, 3.7, 1.6, 3.2, st); boxIn(S, T, -3, 3, -3, 3, 3.2, 8.4, st); for (const [x, z] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) boxIn(S, T, x * 3 - .4, x * 3 + .4, z * 3 - .4, z * 3 + .4, 3.2, 8.8, st2);
      boxIn(S, T, -3.5, 3.5, -3.5, 3.5, 8.4, 9, st2); boxIn(S, T, -2.5, 2.5, -2.5, 2.5, 9, 10, st); boxIn(S, T, -1.8, 1.8, -1.8, 1.8, 10, 11.2, cu); boxIn(S, T, -1, 1, -1, 1, 11.2, 12.4, cu); pole(S, p.x, y + 12.4 * k0, p.z, .16, .05, 3, 6, cu);
      for (let k = 0; k < 4; k++) { const b = a + k * Math.PI / 2, U = at(p.x, y, p.z, Math.cos(b), Math.sin(b)); face(N, U, 3.06 * k0, 0, 5.8 * k0, 4.3 * k0, 4.3 * k0, UV.clock(), 1); }
    }
    if (q.kind === 'station') station(chunk, q, { toLocal, heightAt, low, light, UV });
    if (q.kind === 'arches' && q.spots) for (const w of q.spots) {   // the bars and shops under the railway: the rendered rooms behind each arch
      const { skin: S, signs: N } = chunk(w.x, w.z), c = C('#6b4a3a'), t = C('#2b2320'); for (const sd of [1, -1]) for (let k = 0; k < 3; k++) {
        const a = -8 + k * 8, T = at(w.x, w.y, w.z, w.fx, w.fz), r = sd * 4.75, A = T(a + sd * 3, r, 0), B = T(a - sd * 3, r, 0), shop = [3, 3, 5, 7, 3, 4][Math.floor(h1(w.x + k * 3.1, w.z + sd) * 6)]; S.wall(A[0], A[2], B[0], B[2], w.y, w.y + 4.9, w.y, c, t, [2, h1(w.x, k + sd), 4.9, 6], [4.9, 1, 1, 1 + shop]);
        const L = T(a, sd * 5.2, 4.15); N.board(L[0], L[1], L[2], -w.fz * sd, w.fx * sd, 3.4, .85, .1, UV.wide(shop + 13 * Math.floor(h1(w.z, k * 7 + sd) * 8)), false); if (light) { const [x, , z] = T(a, sd * 7.5, 0); light.spot(x, z, 8, '#ffa860', 1.1); } } }
    // [central park] people on the seats of a grandstand (cp_stand: six rows of 16 m, its front +z): the game's own figures, sitting, some with their arms up
    if (q.kind === 'stands' && !low) { const R = randomSequence(59); for (const b of q.spots) for (let r = 0; r < 6; r++) for (let i = 0; i < 24; i++) { if (R() > .2) continue;
      const g = posedFigure(randomLook(R, q.look || {}), CLIP.sit, { frame: Math.floor(R() * 6) }), M = new THREE.Matrix4().makeRotationY(b.rot * Math.PI / 180).setPosition(b.x, heightAt(b.x, b.z), b.z).multiply(new THREE.Matrix4().makeRotationY((R() - .5) * .5).setPosition(-7.6 + i * .66, .5 + r * .42, -(r * .85 + .1))); solid(chunk(b.x, b.z).skin, g, M); g.dispose(); } }
    if (q.kind === 'boaters' && !low) { const R = randomSequence(31); for (const b of q.boats) for (const [x, z, d] of [[-9, -1, 20], [-3, 4, 100], [2, -3, -15], [8, 2, 60], [13, -4, 160]]) for (const [a, u] of [[-.1, .0], [-1.4, 0]]) {   // (the five boats of jp_boto, their thwarts)
      const g = posedFigure(randomLook(R, q.look || {}), CLIP.sit, { frame: Math.floor(R() * 6) }), M = new THREE.Matrix4().makeRotationY(b.rot * Math.PI / 180).setPosition(b.x, b.y, b.z).multiply(new THREE.Matrix4().makeRotationY(d * Math.PI / 180).setPosition(x, .02, z)).multiply(new THREE.Matrix4().makeRotationY(a < -1 ? Math.PI : 0).setPosition(0, u, -a)); solid(chunk(b.x, b.z).skin, g, M); g.dispose(); } }
  }
}

/** The red-brick station of 1914: three storeys of brick and white stone under slate, two domed halls, the gabled middle. Its walls are the city's own facades (kind 7: the windows hold rendered rooms),
 *  its cornices, dormers, turrets and domes solid. { lat, lon, rot (the way it faces, three's degrees), L (length), y } — +r is the front */
function station(chunk, q, { toLocal, heightAt, light, UV }) {
  const p = toLocal(q.lat, q.lon), y0 = q.y ?? heightAt(p.x, p.z), a0 = (q.rot || 0) * Math.PI / 180, fx = Math.cos(a0), fz = Math.sin(a0), T = at(p.x, y0, p.z, fx, fz), B = C('#94442f'), W = C('#e9dfcd'), SL = C('#454c55'), SD = C('#353b43'), CU = C('#6b8a7c'), k = (q.L || 300) / 300;
  const blk = (x0, x1, r0, r1, H, sh = 1) => {   // a wing: walls, stone lines, a mansard with dormers
    x0 *= k; x1 *= k; const c = (x0 + x1) / 2, M = T(c, (r0 + r1) / 2, 0), { skin: S, signs: N } = chunk(M[0], M[2]), fh = H / Math.round(H / 4.7), P = [[x0, r0], [x1, r0], [x1, r1], [x0, r1]].map(([a, r]) => T(a, r, 0)); let Q = P.map((v) => [v[0], v[2]]), s = 0; for (let i = 0; i < 4; i++) { const [x, z] = Q[i], [u, w] = Q[(i + 1) % 4]; s += x * w - u * z; } if (s < 0) Q.reverse();
    const box = (a0, a1, r0, r1, u0, u1, col) => boxIn(S, T, a0, a1, r0, r1, u0, u1, col);
    for (let i = 0; i < 4; i++) { const [x, z] = Q[i], [u, w] = Q[(i + 1) % 4], L = Math.hypot(u - x, w - z), n = Math.max(1, Math.round(L / 3.9)); S.wall(x, z, u, w, y0 - 2, y0 + H, y0, B, W, [7, h1(x0, r1 + i), fh, L / n], [0, .78, .95, 0]); light?.wall(x, z, u, w, (w - z) / L, -(u - x) / L, 13, '#ffcf98', .5); }
    for (const [u0, u1, o] of [[0, 1.1, .16], [H - .9, H, .5], [H, H + .22, .75], [fh - .12, fh + .3, .2], [fh * 2 - .12, fh * 2 + .25, .16]]) box(x0 - o, x1 + o, r0 - o, r1 + o, u0, u1, W);
    const hh = 4.6, inn = 2.2, e = (a, r, u) => T(a, r, u), E = [[x0, r0], [x1, r0], [x1, r1], [x0, r1]], I = [[x0 + inn, r0 + inn], [x1 - inn, r0 + inn], [x1 - inn, r1 - inn], [x0 + inn, r1 - inn]];
    for (let i = 0; i < 4; i++) { const j = (i + 1) % 4, A = T(...E[i], 0), D = T(...E[j], 0), F = T(...I[j], 0), G = T(...I[i], 0); S.slope([A[0], A[2]], [D[0], D[2]], [F[0], F[2]], [G[0], G[2]], y0 + H + .2, y0 + H + hh, SL); } S.flat(I.map(([a, r]) => { const v = T(a, r, 0); return [v[0], v[2]]; }), y0 + H + hh, SD);
    const n = Math.max(1, Math.round((x1 - x0) / 7.8)); for (const [r, sd] of [[r1, 1], [r0, -1]]) for (let i = 0; i < n; i++) { const a = x0 + (i + .5) * (x1 - x0) / n, q = r - sd * 1.2; box(a - .9, a + .9, ...[q - sd * .9, q + sd * .75].sort((u, v) => u - v), H + .9, H + 3.1, W); box(a - 1.1, a + 1.1, ...[q - sd * 1.1, q + sd * .95].sort((u, v) => u - v), H + 3.1, H + 3.35, SD); const L = T(a, q + sd * .78, H + 2); N.board(L[0], L[1], L[2], -fz * sd, fx * sd, 1.05, 1.5, .04, UV.chip(9), false); }
    return { S, N, box };
  };
  for (const [a, b, r0, r1, H] of [[-150, -120, -9, 10, 14.2], [-82, -20, -9, 9, 13.4], [20, 82, -9, 9, 13.4], [120, 150, -9, 10, 14.2]]) blk(a, b, r0, r1, H);
  const mid = blk(-20, 20, -10, 13.5, 15.4), ring = (S, x, r, u0, u1, R0, R1, n, col) => { for (let i = 0; i < n; i++) { const t0 = i / n * 6.2832, t1 = (i + 1) / n * 6.2832, A = T(x + Math.cos(t0) * R0, r + Math.sin(t0) * R0, u0), D = T(x + Math.cos(t1) * R0, r + Math.sin(t1) * R0, u0), F = T(x + Math.cos(t1) * R1, r + Math.sin(t1) * R1, u0), G = T(x + Math.cos(t0) * R1, r + Math.sin(t0) * R1, u0); if (Math.abs(R0 - R1) < .01) { const s = (A[0] - T(x, r, 0)[0]) * (D[2] - A[2]) - (A[2] - T(x, r, 0)[2]) * (D[0] - A[0]) > 0, [X, Z, U, V] = s ? [A[0], A[2], D[0], D[2]] : [D[0], D[2], A[0], A[2]]; S.wall(X, Z, U, V, y0 + u0, y0 + u1, y0 + u0, col, W, [0, .5, 4, 2], [0, 0, 0, 0]); } else S.slope([A[0], A[2]], [D[0], D[2]], [F[0], F[2]], R1 > .06 ? [G[0], G[2]] : null, y0 + u0, y0 + u1, col); } };
  // the middle: a steep gable over the royal door, two turrets, a porch
  for (const s of [-1, 1]) { const x = s * 17 * k; ring(mid.S, x, 12.6, 0, 19.5, 2.5, 2.5, 8, B); ring(mid.S, x, 12.6, 19.5, 20.2, 2.8, 2.8, 8, W); ring(mid.S, x, 12.6, 20.2, 25.6, 2.95, .05, 8, SL); ring(mid.S, x, 12.6, 5, 5.5, 2.62, 2.62, 8, W); ring(mid.S, x, 12.6, 14.6, 15.4, 2.66, 2.66, 8, W); }
  mid.box(-8, 8, 13.2, 14.1, 0, 19, B); mid.box(-8.3, 8.3, 13.1, 14.3, 18.6, 19.2, W); { const A = T(-8.4, 14.2, 0), D = T(8.4, 14.2, 0), F = T(0, 13.6, 0); mid.S.slope([A[0], A[2]], [D[0], D[2]], [F[0], F[2]], null, y0 + 19.1, y0 + 24.5, W); } for (const x of [-5, 0, 5]) { const L = T(x, 14.14, 12.4); mid.N.board(L[0], L[1], L[2], -fz, fx, 2.6, 5.4, .05, UV.chip(9), false); }
  mid.box(-6.5, 6.5, 14.1, 18.2, 4.7, 5.5, W); for (const x of [-6, -2.1, 2.1, 6]) mid.box(x - .4, x + .4, 17.2, 18, 0, 4.7, W); { const L = T(0, 14.2, 2.2); mid.N.board(L[0], L[1], L[2], -fz, fx, 10, 3.9, .04, UV.chip(9), false); light?.spot(T(0, 20, 0)[0], T(0, 20, 0)[2], 16, '#ffd9a4', 1.3); }
  // the two halls: an octagon of brick, a drum of windows, the slate dome in steps, a lantern
  for (const s of [-1, 1]) { const X = s * 101, h = blk(X - 19, X + 19, -11, 14, 15.4), x = X * k; ring(h.S, x, 1.5, 15, 21.5, 12.2, 12.2, 8, B); ring(h.S, x, 1.5, 21.5, 22.6, 12.8, 12.8, 8, W); let u = 22.6; for (const [r0, r1, d] of [[12.6, 11.6, 3.2], [11.6, 9.6, 3.1], [9.6, 6.6, 2.7], [6.6, 2.4, 2.1]]) { ring(h.S, x, 1.5, u, u + d, r0, r1, 8, SL); u += d; } ring(h.S, x, 1.5, u, u + 2.4, 2.1, 2.1, 8, W); ring(h.S, x, 1.5, u + 2.4, u + 5.6, 2.5, .05, 8, CU);
    for (let i = 0; i < 8; i++) { const t = (i + .5) / 8 * 6.2832, R = 12.2 * Math.cos(Math.PI / 8) + .08, L = T(x + Math.cos(t) * R, 1.5 + Math.sin(t) * R, 18.3), nx = fx * Math.cos(t) - fz * Math.sin(t), nz = fz * Math.cos(t) + fx * Math.sin(t); h.N.board(L[0], L[1], L[2], nx, nz, 4.2, 3.4, .05, UV.chip(9), false); }
    for (const z of [-1, 1]) for (const r of [13.2]) { const c = (X + z * 18) * k; ring(h.S, c, r, 0, 18.5, 1.8, 1.8, 8, B); ring(h.S, c, r, 18.5, 19, 2.1, 2.1, 8, W); ring(h.S, c, r, 19, 23, 2.2, .05, 8, SL); }
    const L = T(x, 14.1, 3.2); h.N.board(L[0], L[1], L[2], -fz, fx, 12, 4.4, .04, UV.chip(9), false); for (const c of [-6.4, -2.1, 2.1, 6.4]) h.box(x + c - .35, x + c + .35, 13.9, 15, 0, 6, W); h.box(x - 7.4, x + 7.4, 13.9, 15.6, 5.8, 6.6, W); const D = T(x, 20, 0); light?.spot(D[0], D[2], 17, '#ffd9a4', 1.4); }
}

/** Trains on the viaduct, to and fro: they run in, stand at the far end, run back. "cityBlocks.trains": [{ asset, a: [lat, lon], b: [lat, lon], yAbs, v, offS }] */
export class Trains {
  constructor(parent, kits, list, toLocal) {
    this.group = new THREE.Group(); this.group.name = 'Trains'; parent.add(this.group); this.t = 0; this.mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .5 }); this.glow = new THREE.MeshBasicMaterial({ vertexColors: true });
    this.list = list.filter((q) => kits.get(q.asset)).map((q) => { const A = toLocal(...q.a), B = toLocal(...q.b), g = new THREE.Group(), m = new THREE.Mesh(kits.get(q.asset), this.mat); m.castShadow = true; g.add(m); const k = kits.get(`${q.asset}-glow`); if (k) g.add(new THREE.Mesh(k, this.glow)); g.traverse((o) => { o.userData.dynamic = true; o.userData.bake = false; }); g.rotation.y = Math.atan2(-(B.z - A.z), B.x - A.x); this.group.add(g); return { ...q, A, B, g, L: Math.hypot(B.x - A.x, B.z - A.z) }; });
    this.tick(0);
  }
  tick(dt) { this.t += dt; for (const q of this.list) { const run = q.L / (q.v || 12) * 1.4, wait = 14, T = 2 * (run + wait), w = (this.t + (q.offS || 0)) % T, e = (x) => x * x * (3 - 2 * x), u = w < run ? e(w / run) : w < run + wait ? 1 : w < 2 * run + wait ? 1 - e((w - run - wait) / run) : 0; q.g.position.set(q.A.x + (q.B.x - q.A.x) * u, q.yAbs, q.A.z + (q.B.z - q.A.z) * u); } }
  dispose() { this.group.removeFromParent(); this.mat.dispose(); this.glow.dispose(); }
}
