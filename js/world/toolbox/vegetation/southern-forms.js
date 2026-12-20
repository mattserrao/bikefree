// Toolbox vegetation: Australia's trees the grown-tree recipe can't make. [australia, 17 Dec 2026]
//   alpineash   the alpine ash: a tall clean mast, rough brown below and ribboned white above, its crown high and thin
//   redgum      the river red gum: a thick smooth trunk splitting low into heavy limbs, loose grey-green clumps
//   snowgum     the snow gum: several leaning, twisted cream-and-olive stems under an umbrella of dark leaf
//   mulga       the outback's mulga: thin dark stems fanning up into a small flat silvery crown
//   norfolk     the Norfolk Island pine of every seaside town: a ruler-straight spire of even, separate tiers
//   fig         a Moreton Bay fig: a buttressed grey trunk and a vast, dark, low dome
// Three levels of detail each (lod 0 near, 1 mid, 2 far), metres, Y up; surface kinds are the tree material's (0 foliage, 1 bark).
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';
import { Builder, M, cyl, cone, blob } from '../core/model-builder.js';
import { limbPiece, trunkGeometry, barkKind, trunksV2 } from './trunks.js';   // [trunks v2, 20 Dec]

const LEAF = 0, BARK = 1, UP = new THREE.Vector3(0, 1, 0), V = (x, y, z) => new THREE.Vector3(x, y, z);
export function limb(b, p, q, r0, r1, seg, color, st = null) {
  if (st) { const pc = limbPiece(p, q, r0, r1, seg, st); b.add(pc.geometry, pc.matrix, color); return; }   // [trunks v2] (st: a grounded stem's style and lod)
  const d = q.clone().sub(p); b.add(cyl(r1, r0, d.length(), seg), new THREE.Matrix4().compose(p, new THREE.Quaternion().setFromUnitVectors(UP, d.clone().normalize()), V(1, 1, 1)), color);
}
/** Loose, separate puffs of hanging leaf round each limb's end: a gum's see-through crown. */
export function puffs(b, heads, s, lod, G, rand, flat = .6) {
  for (const [k, e] of heads.entries()) {
    const m = lod === 2 ? 1 : lod ? 3 : 9;
    for (let j = 0; j < m; j++) { const a = j * 2.399 + k, d = m === 1 ? 0 : s * .85 * Math.sqrt((j + .5) / m), q = m === 1 ? s * 1.3 : lod ? s * .68 : s * (.34 + rand() * .17); b.add(blob(0), M(e.x + Math.cos(a) * d, e.y + (rand() - .4) * s * .8, e.z + Math.sin(a) * d, q, q * flat, q, rand() * 6), G[(k + j) % G.length], .16, rand); }
  }
}

export function alpineash(v, lod) {
  const rand = randomSequence(9101 + v * 31), b = new Builder(), H = [34, 27][v % 2], G = ['#5f7a4c', '#6d8858', '#516b40', '#7b9464'], heads = [], seg = lod === 2 ? 4 : lod ? 5 : 8;
  b.as(BARK); limb(b, V(0, -.3, 0), V(0, H * .3, 0), .62, .48, seg, '#7a6350', { style: 'gum', lod }); b.as(barkKind('mottled')); limb(b, V(0, H * .3, 0), V(.3, H * .92, .2), .47, .12, seg, '#d8d0bc');
  if (!lod) for (let k = 0; k < 4; k++) { const a = k * 1.7, y = H * (.34 + k * .05); b.add(cone(.07, 2.6, 3), M(Math.cos(a) * .5, y + 1.6, Math.sin(a) * .5, 1, 1, 1, a, 0, 3.0), '#8d7560', .1, rand); }
  const n = lod === 2 ? 4 : lod ? 6 : 10;
  for (let k = 0; k < n; k++) { const t = k / n, a = k * 2.399, r = H * (.12 - t * .06), p = V(.2, H * (.58 + t * .32), .1), e = V(p.x + Math.cos(a) * r, p.y + H * .05, p.z + Math.sin(a) * r); if (lod < 2) limb(b, p, e, .12, .04, lod ? 3 : 4, '#d0c6b0'); heads.push(e); }
  b.as(LEAF); puffs(b, heads, H * .068, lod, G, rand, .7); return b.build();
}

export function redgum(v, lod) {
  const rand = randomSequence(9131 + v * 37), b = new Builder(), H = [17, 13][v % 2], G = ['#6c7c5a', '#7a8a66', '#5e6e4e', '#8a9876'], K = ['#d9ccb6', '#b7a48c'], heads = [], seg = lod === 2 ? 4 : lod ? 5 : 8, fork = V((rand() - .5) * .8, H * .24, (rand() - .5) * .8);
  b.as(barkKind('mottled')); limb(b, V(0, -.2, 0), fork, .78, .6, seg, K[1], { style: 'gum', lod });
  const n = lod === 2 ? 3 : 4;
  for (let k = 0; k < n; k++) {
    const a = k / n * 6.283 + rand() * .7, r = H * (.2 + rand() * .07), e = V(fork.x + Math.cos(a) * r, H * (.5 + rand() * .26), fork.z + Math.sin(a) * r); limb(b, fork, e, .36, .16, lod ? 4 : 6, K[k % 2]); heads.push(e);
    for (let j = 0, m = lod === 2 ? 1 : lod ? 2 : 3; j < m; j++) { const c = a + (j - 1) * .9 + rand() * .3, q = V(e.x + Math.cos(c) * H * .13, e.y + H * (.02 + j * .13 + rand() * .06), e.z + Math.sin(c) * H * .13); if (lod < 2) limb(b, e, q, .14, .05, lod ? 3 : 4, K[0]); heads.push(q); }
  }
  b.as(LEAF); puffs(b, heads, H * .125, lod, G, rand, .86); return b.build();
}

export function snowgum(v, lod) {
  const rand = randomSequence(9161 + v * 41), b = new Builder(), H = [7.5, 5.6][v % 2], G = ['#56704a', '#647e54', '#4a6240', '#738c60'], K = ['#e4dccb', '#b9ab8e', '#cfc3a8'], heads = [], n = lod === 2 ? 2 : 4;
  b.as(barkKind('mottled'));
  for (let k = 0; k < n; k++) {   // (each stem bends twice on its way up: the wind's work)
    const a = k / n * 6.283 + rand() * .6, p = V(Math.cos(a) * .15, -.1, Math.sin(a) * .15), q = V(p.x + Math.cos(a) * H * .16, H * .3, p.z + Math.sin(a) * H * .16), r = V(q.x + Math.cos(a + .9) * H * .12, H * .58, q.z + Math.sin(a + .9) * H * .12), e = V(r.x + Math.cos(a - .3) * H * .16, H * .8, r.z + Math.sin(a - .3) * H * .16);
    limb(b, p, q, .2, .15, lod ? 4 : 6, K[k % 3], { style: 'gum', lod }); limb(b, q, r, .15, .1, lod ? 4 : 6, K[(k + 1) % 3]); if (lod < 2) limb(b, r, e, .1, .05, lod ? 3 : 5, K[k % 3]); heads.push(e, V((r.x + e.x) / 2, H * .84, (r.z + e.z) / 2));
  }
  b.as(LEAF); puffs(b, heads, H * .19, lod, G, rand, .46); return b.build();
}

export function mulga(v, lod) {
  const rand = randomSequence(9191 + v * 43), b = new Builder(), H = [5, 3.8][v % 2], G = ['#8a9274', '#979f80', '#7c8466', '#a4aa8c'], heads = [], n = lod === 2 ? 2 : lod ? 4 : 6;
  b.as(BARK); for (let k = 0; k < n; k++) { const a = k * 2.399, r = H * (.2 + .16 * rand()), e = V(Math.cos(a) * r, H * (.68 + rand() * .14), Math.sin(a) * r); limb(b, V(Math.cos(a) * .08, -.1, Math.sin(a) * .08), e, .09, .03, 3 + (lod ? 0 : 1), '#4f443a', { style: 'gnarled', lod }); heads.push(e); }
  b.as(LEAF); puffs(b, heads, H * .2, lod, G, rand, .5); return b.build();
}

export function norfolk(v, lod) {
  const rand = randomSequence(9221 + v * 47), b = new Builder(), H = [26, 19][v % 2], R = H * .2, G = ['#3f5c3a', '#4a6944', '#355030', '#567650'];
  b.as(barkKind('pine')).add(trunkGeometry(.05, .42, H * .97, lod === 2 ? 4 : lod ? 5 : 8, 'conifer', { lod, bow: .004 }), M(), '#6b5a4c').as(LEAF);
  const rows = lod === 2 ? 5 : lod ? 9 : 15, arms = lod === 2 ? 0 : lod ? 5 : 7;
  for (let k = 0; k < rows; k++) {
    const t = k / rows, y = H * (.13 + t * .85), r = R * (1 - t * .88) * (.94 + rand() * .1);
    if (!arms) { b.add(cone(r, H * .075, 6), M(0, y, 0), G[k % 4]); continue; }
    for (let j = 0; j < arms; j++) { const a = j / arms * 6.283 + k * .45; b.add(cone(lod ? .34 : .26, r, 4), M(Math.cos(a) * .1, y, Math.sin(a) * .1, 1, 1, .8, a, 0, 1.32), G[(k + j) % 4], .12, rand); if (!lod) for (const s of [-.28, .28]) b.add(cone(.15, r * .5, 3), M(Math.cos(a) * r * .42, y + r * .1, Math.sin(a) * r * .42, 1, 1, .8, a + s * 2, 0, 1.3), G[(k + j + 1) % 4], .12, rand); }
  }
  return b.build();
}

export function fig(v, lod) {
  const rand = randomSequence(9251 + v * 53), b = new Builder(), H = [15, 12][v % 2], R = [11, 8.5][v % 2], G = ['#3a5430', '#456238', '#304827', '#527044'], seg = lod === 2 ? 4 : lod ? 5 : 8;
  b.as(barkKind('lenticel')); limb(b, V(0, -.2, 0), V(0, H * .3, 0), 1.15, .8, seg, '#8a8274', { style: 'fig', lod, bow: .06, rings: 3 }); if (lod < 2) for (let k = 0; k < (lod ? 5 : 8); k++) { const a = k * .785 + rand() * .3; if (trunksV2()) { rand(); } else b.add(cone(.55, 2.6, 3), M(Math.cos(a) * 1.15, -.3, Math.sin(a) * 1.15, .4, 1, 1.5, -a, 0, 0), '#7e7668', .08, rand); /* [clean pass] v2: the stem's own flare in place of the spike cones */ limb(b, V(0, H * .27, 0), V(Math.cos(a) * R * .55, H * .58, Math.sin(a) * R * .55), .4, .14, lod ? 3 : 5, '#8a8274', trunksV2() && !lod ? { collar: true, lod, rings: 2 } : null); }
  b.as(LEAF); const m = lod === 2 ? 6 : lod ? 15 : 44;
  for (let k = 0; k < m; k++) { const a = k * 2.399, t = Math.sqrt((k + .5) / m), d = t * R * .86, s = R * (lod === 2 ? .5 : lod ? .33 : .2 + rand() * .05); b.add(blob(lod ? 0 : 1), M(Math.cos(a) * d, H * (.86 - t * t * .4), Math.sin(a) * d, s, s * .62, s, rand() * 6), G[k % 4], .13, rand); }
  return b.build();
}

/** The species table the grown-tree kit takes (upstate-trees.js { southern: true }); `want(name)`: only the ones asked for. */
export function makeSouthernForms(want = () => true) {
  const out = {}, three = (f, v) => [0, 1, 2].map((lod) => f(v, lod));
  const add = (name, f, h, r) => { if (want(name)) out[name] = { h, r, variants: [0, 1].map((v) => three(f, v)), turn: [0, 0] }; };
  add('alpineash', alpineash, 32, 4.4); add('redgum', redgum, 16, 6); add('snowgum', snowgum, 7, 3.2); add('mulga', mulga, 4.8, 2.4); add('norfolk', norfolk, 24, 4.6); add('fig', fig, 14, 10);
  return out;
}
