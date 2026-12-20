// Toolbox vegetation: Morocco's trees the grown-tree recipe can't make. [morocco, 17 Dec 2026]
//   dattier     the date palm: a tall ringed trunk, a full round head of grey-green fronds, hanging bunches of dates
//   oranger     the bitter orange of Marrakech's streets: a clipped dark ball on a short white-limed trunk, hung with fruit
//   amandier    an almond in blossom on the terraces of the High Atlas
//   noyer       a walnut of the mountain valleys: broad, round, bright green
//   tamaris     a tamarisk at the desert's edge: many thin stems, a blur of feathery grey-green, a little pink
//   genevrier   the juniper of the high slopes: a stout twisted trunk, dense dark clumps
// Three levels of detail each (lod 0 near, 1 mid, 2 far), metres, Y up; surface kinds are the tree material's (0 foliage, 1 bark).
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';
import { Builder, M, cyl, cone, blob } from '../core/model-builder.js';
import { limbPiece, trunkGeometry, barkKind } from './trunks.js';   // [trunks v2, 20 Dec]

const LEAF = 0, BARK = 1, UP = new THREE.Vector3(0, 1, 0), V = (x, y, z) => new THREE.Vector3(x, y, z);
function limb(b, p, q, r0, r1, seg, color, st = null) { if (st) { const pc = limbPiece(p, q, r0, r1, seg, st); b.add(pc.geometry, pc.matrix, color); return; } const d = q.clone().sub(p); b.add(cyl(r1, r0, d.length(), seg), new THREE.Matrix4().compose(p, new THREE.Quaternion().setFromUnitVectors(UP, d.clone().normalize()), V(1, 1, 1)), color); }

export function dattier(v, lod) {
  const rand = randomSequence(9301 + v * 31), b = new Builder(), H = [13, 9.5][v % 2], G = ['#6c7f58', '#7b8e66', '#5d7049', '#8a9c72'], seg = lod === 2 ? 4 : lod ? 5 : 8, lean = V([.7, -.5][v % 2], H, .3);
  b.as(barkKind('ringed')); limb(b, V(0, -.3, 0), lean, .34, .24, seg, '#8a6c4c', { style: 'palm', lod, bow: 0 }); if (!lod) for (let k = 0; k < 16; k++) { const t = (k + .5) / 16; b.add(cyl(.31 - t * .07, .37 - t * .07, .22, 8), M(lean.x * t, H * t, lean.z * t), k % 2 ? '#7a5e42' : '#9a7c58'); }
  const n = lod === 2 ? 9 : lod ? 16 : 34;
  b.as(LEAF);
  for (let k = 0; k < n; k++) {   // (a frond: two or three flat blades, rising, then drooping)
    const a = k * 2.399, up = 1.15 - 1.75 * (k / n), L = (lod === 2 ? 3.6 : 3.4) * (.9 + rand() * .2), c = G[k % 4], p0 = V(lean.x, H, lean.z), m = lod === 2 ? 1 : lod ? 2 : 3; let p = p0, e = up;
    for (let j = 0; j < m; j++) { const l = L / m, q = V(p.x + Math.cos(a) * Math.cos(e) * l, p.y + Math.sin(e) * l, p.z + Math.sin(a) * Math.cos(e) * l), d = q.clone().sub(p), mid = p.clone().add(q).multiplyScalar(.5); const w = [.34, .46, .3][j] * (lod === 2 ? 1.5 : 1);
      b.add(cone(w, d.length() * (j === m - 1 ? 1.25 : 1.1), 3), new THREE.Matrix4().compose(p.clone().lerp(q, .5), new THREE.Quaternion().setFromUnitVectors(UP, d.clone().normalize()), V(1, 1, .28)), c, .1, rand); p = q; e -= .52; }
  }
  if (lod < 2) for (let k = 0; k < (lod ? 2 : 5); k++) { const a = k * 1.3 + .4; b.add(blob(0), M(lean.x + Math.cos(a) * .62, H - .95, lean.z + Math.sin(a) * .62, .26, .5, .26), '#c8852e', .1, rand); }
  return b.build();
}

function ball(b, at, r, n, s, G, rand, flat = .9) { for (let k = 0; k < n; k++) { const y = 1 - 2 * (k + .5) / n, q = Math.sqrt(1 - y * y), a = k * 2.399; b.add(blob(0), M(at.x + Math.cos(a) * q * r, at.y + y * r * flat, at.z + Math.sin(a) * q * r, s, s * flat, s, rand() * 6), G[k % G.length], .12, rand); } }
export function oranger(v, lod) {
  const rand = randomSequence(9331 + v * 37), b = new Builder(), H = [4.6, 3.9][v % 2], R = H * .3, G = ['#3f5f34', '#4a6c3c', '#36522c'], at = V(0, H - R, 0);
  b.as(BARK); limb(b, V(0, -.1, 0), V(0, H * .24, 0), .12, .11, lod ? 5 : 7, '#ece6d8', { style: 'plain', lod, bow: 0 }); limb(b, V(0, H * .24, 0), V(0, H * .5, 0), .1, .08, lod ? 4 : 6, '#6f5c48'); b.as(LEAF);
  if (lod === 2) b.add(blob(1), M(at.x, at.y, at.z, R * 1.1, R * 1.05, R * 1.1), G[0], .1, rand); else { b.add(blob(1), M(at.x, at.y, at.z, R * .86, R * .84, R * .86), G[2]); ball(b, at, R * .78, lod ? 14 : 34, R * (lod ? .46 : .34), G, rand); ball(b, at, R * 1.04, lod ? 8 : 24, .085, ['#f0861e', '#f29a2e'], rand); }
  return b.build();
}

/** Limbs from a low fork, with loose puffs at their ends. */
function grown(seed, H, spread, trunk, bark, G, size, flat, extra = null, stem = null) {   // ([trunks v2] stem: [style, bark kind])
  return (v, lod) => {
    const rand = randomSequence(seed + v * 41), b = new Builder(), h = H[v % 2], seg = lod === 2 ? 4 : lod ? 5 : 7, f = V((rand() - .5) * .3, h * .26, (rand() - .5) * .3), heads = []; b.as(stem ? barkKind(stem[1]) : BARK); limb(b, V(0, -.2, 0), f, trunk, trunk * .78, seg, bark[0], stem ? { style: stem[0], lod } : null);
    const n = lod === 2 ? 3 : 5; for (let k = 0; k < n; k++) { const a = k / n * 6.283 + rand() * .6, r = h * spread * (.7 + rand() * .4), e = V(f.x + Math.cos(a) * r, h * (.4 + rand() * .38), f.z + Math.sin(a) * r); limb(b, f, e, trunk * .5, trunk * .16, lod ? 4 : 5, bark[k % bark.length]); heads.push(e); } heads.push(V(0, h * .84, 0));
    b.as(LEAF); for (const [k, e] of heads.entries()) { const m = lod === 2 ? 1 : lod ? 4 : 10, s = h * size; for (let j = 0; j < m; j++) { const a = j * 2.399 + k, d = m === 1 ? 0 : s * .8 * Math.sqrt((j + .5) / m), q = m === 1 ? s * 1.35 : lod ? s * .66 : s * (.36 + rand() * .16); b.add(blob(0), M(e.x + Math.cos(a) * d, e.y + (rand() - .35) * s * .9, e.z + Math.sin(a) * d, q, q * flat, q, rand() * 6), G[(k + j) % G.length], .14, rand); } if (extra && !lod) extra(b, e, s, rand); }
    return b.build();
  };
}
export const amandier = grown(9361, [5.2, 4.2], .32, .16, ['#5a483c', '#6a5648'], ['#f2d4d8', '#f8e6e6', '#eebcc6', '#f6dcdc'], .15, .72, null, ['gnarled', 'ridged']);
export const noyer = grown(9391, [13, 10.5], .34, .42, ['#9a9284', '#857c6e'], ['#7f9a4e', '#8daa5a', '#6f8a44', '#9ab668'], .225, .95, null, ['oak', 'ridged']);
export const tamaris = grown(9421, [4.6, 3.6], .3, .12, ['#6a4c3a', '#7a5a46'], ['#93a082', '#a3ae92', '#848f74', '#c8a8a0'], .17, .8, null, ['gnarled', 'ridged']);
export const genevrier = grown(9451, [5.4, 4.2], .22, .34, ['#8a7462', '#a08a74'], ['#4c5f42', '#586c4c', '#405238', '#65785a'], .17, .85, null, ['gnarled', 'cedar']);

/** The species table the grown-tree kit takes (upstate-trees.js { maghreb: true }); `want(name)`: only the ones asked for. */
export function makeMaghrebForms(want = () => true) {
  const out = {}, three = (f, v) => [0, 1, 2].map((lod) => f(v, lod)), add = (name, f, h, r) => { if (want(name)) out[name] = { h, r, variants: [0, 1].map((v) => three(f, v)), turn: [0, 0] }; };
  add('dattier', dattier, 14, 3.2); add('oranger', oranger, 4.4, 1.4); add('amandier', amandier, 5, 2); add('noyer', noyer, 12, 4.6); add('tamaris', tamaris, 4.4, 1.8); add('genevrier', genevrier, 5, 1.7);
  return out;
}
