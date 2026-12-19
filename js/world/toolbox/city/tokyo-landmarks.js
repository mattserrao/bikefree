// What stands along Tokyo's streets and over its corners, built into the city's own meshes (city-blocks.js: no draw call of its own). [tokyo marquee, 19 Dec 2026]
//   "cityBlocks": { "landmarks": [{ kind: 'clocktower', lat, lon, y, rot }, { kind: 'signals' }, { kind: 'lamps', everyM, zones }, { kind: 'parked', zones }, { kind: 'subway', atM, side }] }
import * as THREE from '../../../../vendor/three.js';
import { staticVehicle } from '../life/figures/vehicles.js';
import { staticCar } from '../life/figures/cars.js';
import { randomSequence } from '../core/random.js';
import { posedFigure, randomLook, CLIP } from '../life/figures/people.js';

const C = (h) => new THREE.Color(h), B0 = [0, 0, 1, 1], G0 = [0, 0, 0, 0];
/** a frame on the ground: (along, right, up) → world */
const at = (x, y, z, fx, fz) => (a, r, u) => [x + fx * a - fz * r, y + u, z + fz * a + fx * r];
const boxIn = (S, T, a0, a1, r0, r1, u0, u1, col) => { const kk = T(0, 0, 1)[1] - T(0, 0, 0)[1]; u0 *= kk; u1 *= kk; const p = [T(a0, r0, 0), T(a1, r0, 0), T(a1, r1, 0), T(a0, r1, 0)].map((q) => [q[0], q[2]]), y = T(0, 0, 0)[1]; let A = 0; for (let i = 0; i < 4; i++) { const [x, z] = p[i], [u, w] = p[(i + 1) % 4]; A += x * w - u * z; } if (A < 0) p.reverse(); S.prism(p, y + u0, y + u1, col, true, true); };
const pole = (S, x, y, z, r0, r1, h, n, col) => { for (let i = 0; i < n; i++) { const a = i / n * 6.2832, b = (i + 1) / n * 6.2832, q = [[Math.cos(a), Math.sin(a)], [Math.cos(b), Math.sin(b)]], P = (k, r, u) => [x + q[k][0] * r, y + u, z + q[k][1] * r], nn = [(q[0][0] + q[1][0]) / 2, 0, (q[0][1] + q[1][1]) / 2], V = [P(0, r0, 0), P(0, r1, h), P(1, r1, h), P(1, r0, 0)]; for (const k of [0, 1, 2, 0, 2, 3]) S.v(...V[k], nn, col, col, [0, 0, 1, 1], B0, G0); } };
const solid = (S, g, M, tone = 1) => { const P = g.attributes.position, N = g.attributes.normal, K = g.attributes.color, I = g.index ? g.index.array : [...Array(P.count).keys()], v = new THREE.Vector3(), n = new THREE.Vector3(), nm = new THREE.Matrix3().getNormalMatrix(M), c = new THREE.Color(); for (const i of I) { v.fromBufferAttribute(P, i).applyMatrix4(M); n.fromBufferAttribute(N, i).applyMatrix3(nm).normalize(); c.setRGB(K.getX(i) * tone, K.getY(i) * tone, K.getZ(i) * tone); S.v(v.x, v.y, v.z, [n.x, n.y, n.z], c, c, [0, 0, 1, 1], B0, G0); } };

export function build(chunk, { UV }, { toLocal, heightAt, low, list, avenue = null, frameAt = null, crowdAt = () => null }) {
  const chip = (i) => UV.chip(i), RED = 0, WHITE = 1, AMBER = 2, GREEN = 3, BLUE = 6, dark = C('#4a5054'), grey = C('#8d9498');
  const face = (N, T, a, r, u, w, h, uv, dir) => { const p = [T(a, r - w / 2 * dir, u - h / 2), T(a, r + w / 2 * dir, u - h / 2), T(a, r + w / 2 * dir, u + h / 2), T(a, r - w / 2 * dir, u + h / 2)]; N.quad(p[1], p[0], p[3], p[2], uv); };
  for (const q of list) {
    if (q.kind === 'clocktower') {   // a stone stage over the corner, four clock faces, a stepped cap and a finial
      const p = toLocal(q.lat, q.lon), y = heightAt(p.x, p.z) + (q.y || 31), a = (q.rot || 0) * Math.PI / 180, k0 = q.scale || 1, T = ((t) => (u, v, w) => t(u * k0, v * k0, w * k0))(at(p.x, y, p.z, Math.cos(a), Math.sin(a))), { skin: S, signs: N } = chunk(p.x, p.z), st = C('#d8cbb2'), st2 = C('#b9ab92'), cu = C('#5f7f78');
      boxIn(S, T, -4.4, 4.4, -4.4, 4.4, -.5, 1.6, st2); boxIn(S, T, -3.7, 3.7, -3.7, 3.7, 1.6, 3.2, st); boxIn(S, T, -3, 3, -3, 3, 3.2, 8.4, st); for (const [x, z] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) boxIn(S, T, x * 3 - .4, x * 3 + .4, z * 3 - .4, z * 3 + .4, 3.2, 8.8, st2);
      boxIn(S, T, -3.5, 3.5, -3.5, 3.5, 8.4, 9, st2); boxIn(S, T, -2.5, 2.5, -2.5, 2.5, 9, 10, st); boxIn(S, T, -1.8, 1.8, -1.8, 1.8, 10, 11.2, cu); boxIn(S, T, -1, 1, -1, 1, 11.2, 12.4, cu); pole(S, p.x, y + 12.4 * k0, p.z, .16, .05, 3, 6, cu);
      for (let k = 0; k < 4; k++) { const b = a + k * Math.PI / 2, U = at(p.x, y, p.z, Math.cos(b), Math.sin(b)); face(N, U, 3.06 * k0, 0, 5.8 * k0, 4.3 * k0, 4.3 * k0, UV.clock(), 1); }
    }
    if (q.kind === 'signals' && avenue) for (const c of avenue.sites) {   // at each crossing: a mast on each side, its arm over the lanes, three lamps in a row, the street's blue plate
      const f = frameAt(c.s); for (const sd of [1, -1]) {
        const h = (sd > 0 ? c.right : c.left) + .9, T = at(f.x, f.y + .25, f.z, f.fx, f.fz), { skin: S, signs: N } = chunk(f.x, f.z), a = sd * 2.9, r = sd * h, [px, py, pz] = T(a, r, 0); pole(S, px, py, pz, .13, .09, 6.6, 6, grey);
        const arm = h - Math.max(1.6, h - 4.6); boxIn(S, T, a - .05, a + .05, Math.min(r, r - sd * arm), Math.max(r, r - sd * arm), 6.15, 6.28, grey); const m = r - sd * (arm - .9); boxIn(S, T, a - .16, a + .16, m - .72, m + .72, 5.95, 6.42, dark);
        for (const dir of [1, -1]) for (let k = 0; k < 3; k++) { const col = k === 0 ? GREEN : 4; face(N, T, a - dir * .17, m + (k - 1) * .44 * dir * -1 * -1, 6.18, .34, .34, chip(dir > 0 ? (k === 0 ? GREEN : 4) : col), -dir); }
        if (!low) { const pl = r - sd * Math.min(2.2, arm * .4); boxIn(S, T, a - .03, a + .03, pl - .8, pl + .8, 5.2, 5.75, C('#1d4f9c')); boxIn(S, T, a + sd * .12 - .12, a + sd * .12 + .12, r - .16, r + .16, 2.3, 2.95, dark); face(N, T, a + sd * .12 - .13, r, 2.46, .2, .22, chip(GREEN), -1); }
      }
    }
    if (q.kind === 'lamps' && avenue) for (const z of q.zones) for (let s = z.fromM + 6; s < z.toM - 4; s += z.everyM || 28) { if (avenue.sites.some((c) => Math.abs(c.s - s) < 7)) continue; const f = frameAt(s), p = avenue.profile(s);
      for (const sd of z.side ? [z.side === 'left' ? -1 : 1] : [1, -1]) { const h = (sd > 0 ? p.right : p.left) + .7, T = at(f.x, f.y + .25, f.z, f.fx, f.fz), { skin: S, signs: N } = chunk(f.x, f.z), r = sd * h, [x, y, zz] = T(0, r, 0), tall = z.style !== 'twin', col = C(z.color || '#3b4246');
        pole(S, x, y, zz, .16, .12, .9, 6, col); pole(S, x, y + .9, zz, .08, .06, tall ? 6.6 : 4.2, 6, col);
        if (tall) { boxIn(S, T, -.06, .06, Math.min(r, r - sd * 1.7), Math.max(r, r - sd * 1.7), 7.35, 7.46, col); boxIn(S, T, -.16, .16, r - sd * 1.35 - .45, r - sd * 1.35 + .45, 7.26, 7.36, col); const a = T(-.13, r - sd * 1.35 - .4, 7.25), b = T(.13, r - sd * 1.35 - .4, 7.25), c = T(.13, r - sd * 1.35 + .4, 7.25), d = T(-.13, r - sd * 1.35 + .4, 7.25); N.quad(a, b, c, d, chip(WHITE)); N.quad(d, c, b, a, chip(WHITE)); }
        else for (const k of [-1, 1]) { boxIn(S, T, Math.min(0, k * .5), Math.max(0, k * .5), r - .03, r + .03, 4.75, 4.82, col); const [lx, , lz] = T(k * .5, r, 0); N.board(lx, y + 5.12, lz, f.fx, f.fz, .34, .5, .34, chip(WHITE)); N.board(lx, y + 5.12, lz, -f.fz, f.fx, .34, .5, .34, chip(WHITE)); }
        if (z.banner && !low) N.board(...T(sd * .0 + .42, r, 3.5), f.fx * 0 - f.fz, f.fx, .5, 1.5, .03, chip(7)); } }
    if (q.kind === 'parked' && avenue) { const R = randomSequence(q.seed || 5), geo = new Map(), get = (k, c) => { const id = `${k}|${c}`; return geo.get(id) || geo.set(id, ['bus', 'taxi', 'van'].includes(k) && k !== 'van' ? staticVehicle(k, c) : staticCar(k, c, 'lo')).get(id); };
      const CARS = [['taxi', '#34477e'], ['taxi', '#34477e'], ['taxi', '#4a4f58'], ['taxi', '#e0a52a'], ['sedan', '#4b4e55'], ['sedan', '#e9ecee'], ['hatch', '#c5c9cc'], ['van', '#f1f2f2'], ['van', '#f1f2f2'], ['suv', '#5a5f66'], ['hatch', '#9db4c8']];
      for (const z of q.zones) for (const sd of z.side ? [z.side === 'left' ? -1 : 1] : [1, -1]) for (let s = z.fromM + R() * 14; s < z.toM - 8; s += z.kind === 'rank' ? 5.6 : 9 + R() ** 2 * (z.gapM || 46)) {
        if (avenue.sites.some((c) => Math.abs(c.s - s) < 11) || avenue.stubs.some((c) => Math.abs(c.j.atM - s) < 36) || crowdAt(s)) continue; const p = avenue.profile(s), h = sd > 0 ? p.right : p.left; if (h < 6.4) continue; const f = frameAt(s), bus = z.kind !== 'rank' && R() < .07, [k, c] = z.kind === 'rank' ? CARS[Math.floor(R() * 4)] : bus ? ['bus', '#c9d2c6'] : CARS[Math.floor(R() * CARS.length)], r = sd * (h - (bus ? 1.75 : 1.35)), x = f.x - f.fz * r, zz = f.z + f.fx * r, yaw = Math.atan2(f.fx * sd, f.fz * sd) + (R() - .5) * .03; if (bus) s += 8;
        const M = new THREE.Matrix4().makeRotationY(yaw).setPosition(x, f.y + .09, zz), { skin: S, signs: N } = chunk(x, zz); solid(S, get(k, c), M, 1.25); if (k === 'taxi') N.board(x, f.y + 1.72, zz, f.fx, f.fz, .42, .16, .16, chip(low ? AMBER : [AMBER, GREEN, WHITE][Math.floor(R() * 3)])); } geo.forEach((g) => g.dispose()); }
    if (q.kind === 'boaters' && !low) { const R = randomSequence(31); for (const b of q.boats) for (const [x, z, d] of [[-9, -1, 20], [-3, 4, 100], [2, -3, -15], [8, 2, 60], [13, -4, 160]]) for (const [a, u] of [[-.1, .0], [-1.4, 0]]) {   // (the five boats of jp_boto, their thwarts)
      const g = posedFigure(randomLook(R, q.look || {}), CLIP.sit, { frame: Math.floor(R() * 6) }), M = new THREE.Matrix4().makeRotationY(b.rot * Math.PI / 180).setPosition(b.x, b.y, b.z).multiply(new THREE.Matrix4().makeRotationY(d * Math.PI / 180).setPosition(x, .02, z)).multiply(new THREE.Matrix4().makeRotationY(a < -1 ? Math.PI : 0).setPosition(0, u, -a)); solid(chunk(b.x, b.z).skin, g, M); g.dispose(); } }
    if (q.kind === 'subway' && avenue) { const f = frameAt(q.atM), p = avenue.profile(q.atM), sd = q.side === 'left' ? -1 : 1, h = (sd > 0 ? p.right : p.left) + 1.1, T = at(f.x, f.y + .25, f.z, f.fx, f.fz), { skin: S, signs: N } = chunk(f.x, f.z), r0 = Math.min(sd * h, sd * (h + 1.9)), r1 = r0 + 1.9, st = C('#c9c4b8'); boxIn(S, T, -4, 4, r0, r0 + .16, 0, 1.1, st); boxIn(S, T, -4, 4, r1 - .16, r1, 0, 1.1, st); boxIn(S, T, 3.84, 4, r0, r1, 0, 1.1, st); for (const a of [-3.8, 0, 3.8]) for (const r of [r0 + .08, r1 - .08]) boxIn(S, T, a - .05, a + .05, r - .05, r + .05, 1.1, 2.7, grey); boxIn(S, T, -4.4, 4.2, r0 - .2, r1 + .2, 2.7, 2.86, C('#6d7478')); boxIn(S, T, -4.46, -4.36, r0, r1, 2.35, 2.75, C('#f2f2ee')); const m = (r0 + r1) / 2; face(N, T, -4.48, m, 2.55, .34, .34, chip(BLUE), -1); boxIn(S, T, -3.7, 3.7, r0 + .2, r1 - .2, .0, .05, C('#22262a')); }
  }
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
