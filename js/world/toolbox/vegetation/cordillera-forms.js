// Toolbox vegetation: the trees of Colombia's canyon, high valleys, páramo and Caribbean shore that the grown-tree recipe can't make. [colombia 2, 17 Dec 2026]
//   palmacera   the Quindío wax palm (Ceroxylon quindiuense): up to 45 m of thin, pale, dark-ringed trunk, a small round head of grey-green fronds
//   frailejon   Espeletia of the páramo: a thick column wrapped in its own dead leaves, a rosette of silver-velvet leaves, yellow flower stalks
//   cardon      the canyon's candelabra cactus (Stenocereus): ribbed grey-green columns from a short trunk
//   trupillo    a dry-forest acacia: several crooked stems, a thin flat feathery crown
//   cocotero    a coconut palm leaning to the sea, with its nuts
//   almendro    the tropical almond of the seafront: tiers of flat, round, glossy foliage, a few leaves gone red
// Three levels of detail each (lod 0 near, 1 mid, 2 far), metres, Y up; surface kinds are the tree material's (0 foliage, 1 bark).
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';
import { Builder, M, cyl, cone, blob } from '../core/model-builder.js';
import { limbPiece, trunkGeometry, barkKind } from './trunks.js';   // [trunks v2, 20 Dec]

const LEAF = 0, BARK = 1, UP = new THREE.Vector3(0, 1, 0), V = (x, y, z) => new THREE.Vector3(x, y, z);
function limb(b, p, q, r0, r1, seg, color, st = null) { if (st) { const pc = limbPiece(p, q, r0, r1, seg, st); b.add(pc.geometry, pc.matrix, color); return; } const d = q.clone().sub(p); b.add(cyl(r1, r0, d.length(), seg), new THREE.Matrix4().compose(p, new THREE.Quaternion().setFromUnitVectors(UP, d.clone().normalize()), V(1, 1, 1)), color); }

/** A palm's head: n fronds from `at`, each two or three flat blades that rise, then droop. */
function head(b, at, n, L, G, lod, rand, { top = 1.2, fall = 1.7, bend = .5, wide = 1 } = {}) {
  for (let k = 0; k < n; k++) {
    const a = k * 2.399, up = top - fall * (k / n), len = L * (.88 + rand() * .24), m = lod === 2 ? 1 : lod ? 2 : 3; let p = at.clone(), e = up;
    for (let j = 0; j < m; j++) {
      const l = len / m, q = V(p.x + Math.cos(a) * Math.cos(e) * l, p.y + Math.sin(e) * l, p.z + Math.sin(a) * Math.cos(e) * l), d = q.clone().sub(p), w = [.36, .5, .32][j] * wide * (lod === 2 ? 1.6 : 1);
      b.add(cone(w, d.length() * (j === m - 1 ? 1.25 : 1.12), 3), new THREE.Matrix4().compose(p.clone().lerp(q, .5), new THREE.Quaternion().setFromUnitVectors(UP, d.clone().normalize()), V(1, 1, .26)), G[k % G.length], .1, rand); p = q; e -= bend;
    }
  }
}

export function palmacera(v, lod) {
  const rand = randomSequence(19101 + v * 31), b = new Builder(), H = [41, 31, 21][v % 3], seg = lod === 2 ? 4 : lod ? 6 : 10, lean = V([.9, -1.3, .5][v % 3], H, [.4, .7, -.6][v % 3]);
  const P = (t) => V(lean.x * t * t, H * t, lean.z * t * t), m = lod === 2 ? 2 : lod ? 4 : 8, r = (t) => .27 - .09 * t;
  b.as(barkKind('ringed')); for (let k = 0; k < m; k++) { const s = k / m, t = (k + 1) / m; limb(b, P(s).add(V(0, k ? -.02 : -.6, 0)), P(t), r(s), r(t), seg, k % 2 ? '#d3cfc2' : '#c9c5b7', k ? null : { style: 'palm', lod }); }
  if (!lod) for (let k = 0; k < 26; k++) { const t = (k + .7) / 27, p = P(t); b.add(cyl(r(t) + .012, r(t) + .014, .09, 10), M(p.x, p.y, p.z), '#6d675c'); }   // (the dark scars the old fronds leave)
  b.as(LEAF); head(b, P(1), lod === 2 ? 10 : lod ? 17 : 34, 4.1, ['#5c7a52', '#6a8860', '#4f6d47', '#7b966e'], lod, rand, { top: 1.3, fall: 1.95, bend: .34, wide: 1.15 });
  if (lod < 2) { const c = P(1); for (let k = 0; k < (lod ? 1 : 3); k++) { const a = k * 2.1 + .5; b.add(blob(0), M(c.x + Math.cos(a) * .75, H - 1.5, c.z + Math.sin(a) * .75, .3, .95, .3), ['#d87a2c', '#b8c078', '#d87a2c'][k], .1, rand); } }   // (the fruit's long bunches)
  return b.build();
}

export function frailejon(v, lod) {
  const rand = randomSequence(19131 + v * 29), b = new Builder(), H = [2.3, 1.25, 3.3][v % 3], seg = lod === 2 ? 5 : lod ? 6 : 9;
  b.as(BARK).add(cyl(.2, .17, H, seg), M(0, -.15, 0), '#6b5a44');
  if (!lod) for (let k = 0; k < 24; k++) { const a = k * 2.399, y = H * (.2 + .78 * ((k * 7) % 24) / 24); b.add(cone(.09, .5, 3), M(Math.cos(a) * .2, y, Math.sin(a) * .2, 1, 1, .4, -a, 0, 2.75), ['#7c6a50', '#8d7a5c', '#6a5842'][k % 3], .1, rand); }   // (its skirt of dead leaves)
  b.as(LEAF); const n = lod === 2 ? 9 : lod ? 18 : 40, at = H - .12, G = ['#a9b58e', '#b9c39f', '#98a67e', '#c6ceae'];
  for (let k = 0; k < n; k++) { const a = k * 2.399, up = 1.35 - 1.55 * (k / n), L = (.62 + .18 * (k / n)) * (lod === 2 ? 1.1 : 1); b.add(cone((lod === 2 ? .17 : .085), L * 1.5, 3), M(Math.cos(a) * Math.cos(up) * L * .1, at + Math.sin(up) * .06, Math.sin(a) * Math.cos(up) * L * .1, 1, 1, .42, -a, 0, up - Math.PI / 2), G[k % 4], .08, rand); }
  if (lod < 2) for (let k = 0; k < (lod ? 2 : 4); k++) { const a = k * 1.7 + v, x = Math.cos(a) * .3, z = Math.sin(a) * .3; b.add(cyl(.016, .02, .75, 3), M(x * .6, at + .1, z * .6, 1, 1, 1, -a, 0, -.25), '#9aa57c'); b.add(blob(0), M(x * 1.25, at + .86, z * 1.25, .13, .09, .13), '#e8b928', .1, rand); }
  return b.build();
}

/** A ribbed column from p to q, with a rounded tip. */
function rib(b, p, q, r, lod, c) { limb(b, p, q, r, r * .92, lod === 2 ? 5 : lod ? 7 : 10, c); b.add(blob(lod ? 0 : 1), M(q.x, q.y, q.z, r * .95, r * 1.2, r * .95), c); if (!lod) for (let k = 0; k < 6; k++) { const a = k / 6 * 6.283; limb(b, V(p.x + Math.cos(a) * r, p.y, p.z + Math.sin(a) * r), V(q.x + Math.cos(a) * r * .9, q.y, q.z + Math.sin(a) * r * .9), .035, .03, 3, '#a3ad86'); } }
export function cardon(v, lod) {
  const rand = randomSequence(19161 + v * 37), b = new Builder(), H = [5.4, 3.6][v % 2], G = ['#5f7a52', '#6b865c', '#567049']; b.as(BARK); limb(b, V(0, -.3, 0), V(0, .9, 0), .24, .2, lod ? 5 : 8, '#7a7258');
  const n = lod === 2 ? 4 : [9, 6][v % 2]; b.as(LEAF);
  for (let k = 0; k < n; k++) { const a = k * 2.399 + v, d = k ? .35 + rand() * .75 : 0, h = H * (k ? .55 + rand() * .42 : 1), e = V(Math.cos(a) * d, .95 + rand() * .3, Math.sin(a) * d); if (k) limb(b, V(0, .7, 0), e, .14, .13, lod ? 4 : 6, G[2]); rib(b, e, V(e.x * 1.12, h, e.z * 1.12), .135, lod, G[k % 3]); if (!lod && k % 3 === 0) b.add(blob(0), M(e.x * 1.12, h + .16, e.z * 1.12, .09, .12, .09), '#f2e9d8'); }
  return b.build();
}

export function trupillo(v, lod) {
  const rand = randomSequence(19191 + v * 41), b = new Builder(), H = [5.2, 4][v % 2], R = H * .62, G = ['#7f8f52', '#8f9d5e', '#718246', '#9aa568'], heads = [], seg = lod === 2 ? 3 : lod ? 4 : 6; b.as(barkKind('ridged'));
  for (let k = 0, n = lod === 2 ? 2 : 3; k < n; k++) { const a = k * 2.2 + v, f = V(Math.cos(a) * H * .13, H * .36, Math.sin(a) * H * .13); limb(b, V(Math.cos(a) * .1, -.2, Math.sin(a) * .1), f, .13, .1, seg, '#5d5042', { style: 'gnarled', lod, grounded: true }); for (let j = 0; j < (lod === 2 ? 1 : 2); j++) { const c = a + (j - .5) * 1.1, e = V(Math.cos(c) * R * .55, H * (.76 + rand() * .1), Math.sin(c) * R * .55); limb(b, f, e, .09, .035, lod ? 3 : 5, '#6b5d4c'); heads.push(e); } }
  b.as(LEAF); for (const [k, e] of heads.entries()) { const m = lod === 2 ? 1 : lod ? 4 : 11; for (let j = 0; j < m; j++) { const a = j * 2.399 + k, d = m === 1 ? 0 : R * .46 * Math.sqrt((j + .5) / m), q = m === 1 ? R * .6 : lod ? R * .3 : R * (.15 + rand() * .1); b.add(blob(0), M(e.x + Math.cos(a) * d, e.y + rand() * .35, e.z + Math.sin(a) * d, q, q * .4, q, rand() * 6), G[(k + j) % 4], .14, rand); } }
  return b.build();
}

export function cocotero(v, lod) {
  const rand = randomSequence(19221 + v * 31), b = new Builder(), H = [12, 8.6][v % 2], dx = [2.6, -1.7][v % 2], seg = lod === 2 ? 4 : lod ? 5 : 8, P = (t) => V(dx * Math.pow(t, 1.7), H * t, .4 * t), m = lod === 2 ? 2 : lod ? 4 : 7;
  b.as(barkKind('ringed')); for (let k = 0; k < m; k++) limb(b, P(k / m).add(V(0, k ? -.03 : -.4, 0)), P((k + 1) / m), .2 - .07 * k / m + (k ? 0 : .06), .2 - .07 * (k + 1) / m, seg, k % 2 ? '#a3937a' : '#948469', k ? null : { style: 'palm', lod, grounded: true });
  b.as(LEAF); const c = P(1); head(b, c, lod === 2 ? 9 : lod ? 14 : 26, 4.3, ['#6f8f3e', '#7f9e48', '#5f7f35', '#8fae54'], lod, rand, { top: 1.05, fall: 1.6, bend: .55, wide: 1.1 });
  if (lod < 2) for (let k = 0; k < (lod ? 3 : 7); k++) { const a = k * .95; b.add(blob(0), M(c.x + Math.cos(a) * .34, c.y - .3 - (k % 2) * .16, c.z + Math.sin(a) * .34, .16, .19, .16), k % 3 ? '#8fa24a' : '#c8943c'); }
  return b.build();
}

export function almendro(v, lod) {
  const rand = randomSequence(19251 + v * 37), b = new Builder(), H = [8.4, 6.6][v % 2], G = ['#3f6f3a', '#4b7d42', '#356232', '#5a8a48'], seg = lod === 2 ? 4 : lod ? 5 : 7; b.as(barkKind('lenticel')); limb(b, V(0, -.2, 0), V(.1, H * .94, 0), .24, .07, seg, '#7a6a58', { style: 'plain', lod });
  const T = lod === 2 ? 2 : 3;
  for (let t = 0; t < T; t++) { const y = H * (.42 + .25 * t * (3 / T) * .95), R = H * (.46 - .11 * t), n = lod === 2 ? 3 : lod ? 5 : 12; for (let k = 0; k < (lod === 2 ? 0 : 5); k++) { const a = k / 5 * 6.283 + t; b.as(BARK); limb(b, V(0, y - .4, 0), V(Math.cos(a) * R * .7, y, Math.sin(a) * R * .7), .08, .03, lod ? 3 : 4, '#7a6a58'); } b.as(LEAF); for (let k = 0; k < n; k++) { const a = k * 2.399 + t, d = R * .72 * Math.sqrt((k + .5) / n), q = lod === 2 ? R * .62 : lod ? R * .44 : R * (.26 + rand() * .08); b.add(blob(0), M(Math.cos(a) * d, y + .1 + rand() * .2, Math.sin(a) * d, q, q * .3, q, rand() * 6), !lod && k % 9 === 4 ? '#b8502c' : G[(k + t) % 4], .12, rand); } }
  return b.build();
}

/** The species table the grown-tree kit takes (upstate-trees.js { cordillera: true }); `want(name)`: only the ones asked for. */
export function makeCordilleraForms(want = () => true) {
  const out = {}, add = (name, f, h, r, n = 2) => { if (want(name)) out[name] = { h, r, variants: Array.from({ length: n }, (_, v) => [0, 1, 2].map((lod) => f(v, lod))), turn: [0, 0] }; };
  add('palmacera', palmacera, 41, 3.8, 3); add('frailejon', frailejon, 2.6, .8, 3); add('cardon', cardon, 5, 1.2); add('trupillo', trupillo, 5, 3); add('cocotero', cocotero, 12, 4); add('almendro', almendro, 8, 3.6);
  return out;
}
