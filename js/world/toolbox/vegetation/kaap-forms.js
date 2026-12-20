// Toolbox vegetation: the Cape's trees the grown-tree recipe can't make. [south africa, 17 Dec 2026]
//   bloekom      a blue gum: tall, peeling white-grey limbs, loose grey-green clouds of leaf high up (every Cape farm's windbreak)
//   soetdoring   the sweet thorn of the Karoo: dark forked trunks under a low, wide, feathery crown dotted with yellow pompoms
//   silwerboom   the silver tree of Table Mountain: upright, its leaves silver satin
//   melkhout     a milkwood: a dark, dense, wind-shorn dome on twisted stems, down by the sea
// Three levels of detail each (lod 0 near, 1 mid, 2 far), metres, Y up; surface kinds are the tree material's (0 foliage, 1 bark).
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';
import { Builder, M, cyl, blob } from '../core/model-builder.js';
import { limbPiece, trunkGeometry, barkKind } from './trunks.js';   // [trunks v2, 20 Dec]

const LEAF = 0, BARK = 1, UP = new THREE.Vector3(0, 1, 0), V = (x, y, z) => new THREE.Vector3(x, y, z);
function limb(b, p, q, r0, r1, seg, color, st = null) {
  if (st) { const pc = limbPiece(p, q, r0, r1, seg, st); b.add(pc.geometry, pc.matrix, color); return; }   // [trunks v2] (st: a grounded stem's style and lod)
  const d = q.clone().sub(p); b.add(cyl(r1, r0, d.length(), seg), new THREE.Matrix4().compose(p, new THREE.Quaternion().setFromUnitVectors(UP, d.clone().normalize()), V(1, 1, 1)), color);
}

export function bloekom(v, lod) {
  const rand = randomSequence(8901 + v * 31), b = new Builder(), H = [24, 18][v % 2], G = ['#7c9078', '#899c82', '#6c8069', '#97a88a'], K = ['#d6cfc0', '#b9ae9c'], top = V((rand() - .5) * 1.6, H * .52, (rand() - .5) * 1.6);
  b.as(barkKind('mottled')); limb(b, V(0, -.2, 0), top, .5, .3, lod === 2 ? 4 : lod ? 5 : 8, K[0], { style: 'gum', lod, bow: .02 });
  const n = lod === 2 ? 3 : lod ? 5 : 8, heads = [];
  for (let k = 0; k < n; k++) {
    const a = k * 2.399 + rand() * .5, t = k / n, p = V(0, 0, 0).lerp(top, .62 + t * .38), r = H * (.11 + .09 * rand()) * (1 - t * .35), e = V(p.x + Math.cos(a) * r, H * (.62 + t * .32), p.z + Math.sin(a) * r);
    if (lod < 2) limb(b, p, e, .17, .07, lod ? 3 : 5, K[k % 2]); heads.push(e);
  }
  b.as(LEAF);
  for (const [k, e] of heads.entries()) {
    const m = lod === 2 ? 1 : lod ? 3 : 9, s = H * .105;
    for (let j = 0; j < m; j++) { const a = j * 2.399, d = m === 1 ? 0 : s * .85 * Math.sqrt((j + .5) / m), q = m === 1 ? s * 1.35 : lod ? s * .7 : s * (.36 + rand() * .16); b.add(blob(0), M(e.x + Math.cos(a) * d, e.y + (rand() - .35) * s * .9, e.z + Math.sin(a) * d, q, q * .62, q, rand() * 6), G[(k + j) % 4], .16, rand); }
  }
  return b.build();
}

export function soetdoring(v, lod) {
  const rand = randomSequence(8931 + v * 37), b = new Builder(), H = [5.6, 4.4][v % 2], R = [3.8, 3.1][v % 2], G = ['#7d8c46', '#8b994f', '#6c7b3c', '#98a45a'], n = lod === 2 ? 0 : lod ? 3 : 5;
  b.as(barkKind('ridged')); limb(b, V(0, -.1, 0), V(.1, H * .34, 0), .2, .15, lod ? 4 : 6, '#4a3e34', { style: 'gnarled', lod });
  for (let k = 0; k < n; k++) { const a = k / n * 6.283 + rand(); limb(b, V(.1, H * .32, 0), V(Math.cos(a) * R * .6, H * .72, Math.sin(a) * R * .6), .1, .04, lod ? 3 : 4, '#54473b'); }
  b.as(LEAF); const m = lod === 2 ? 4 : lod ? 10 : 30;
  for (let k = 0; k < m; k++) {
    const a = k * 2.399, t = Math.sqrt((k + .5) / m), d = t * R * .88, s = R * (lod === 2 ? .52 : lod ? .34 : .2 + rand() * .08), y = H * (.9 - t * t * .22) + (rand() - .5) * .4;
    b.add(blob(0), M(Math.cos(a) * d, y, Math.sin(a) * d, s, s * .44, s, rand() * 6), G[k % 4], .18, rand);
    if (!lod && k % 2) b.add(blob(0), M(Math.cos(a + .2) * d, y + s * .38, Math.sin(a + .2) * d, .12, .1, .12), '#f0c22e', .1, rand);
  }
  return b.build();
}

export function silwerboom(v, lod) {
  const rand = randomSequence(8961 + v * 41), b = new Builder(), H = [7.5, 5.8][v % 2], R = [1.9, 1.6][v % 2], G = ['#b4c2b2', '#c6d0c2', '#9fb0a0', '#d6ddd0'];
  b.as(barkKind('lenticel')).add(trunkGeometry(.06, .19, H * .8, lod === 2 ? 4 : lod ? 5 : 7, 'plain', { lod }), M(), '#8a8378').as(LEAF);
  const rows = lod === 2 ? 3 : lod ? 5 : 9, per = lod === 2 ? 1 : lod ? 3 : 6;
  for (let k = 0; k < rows; k++) {
    const t = (k + .5) / rows, r = R * Math.pow(Math.sin(Math.PI * Math.min(.98, .24 + t * .74)), .8), y = H * (.26 + t * .72);
    for (let j = 0; j < per; j++) { const a = j / per * 6.283 + k * 1.2 + rand() * .4, d = per === 1 ? 0 : r * .6, s = per === 1 ? r : r * (lod ? .5 : .34); b.add(blob(0), M(Math.cos(a) * d, y, Math.sin(a) * d, s, H / rows * .62, s, rand() * 6, 0, (rand() - .5) * .3), G[(k + j) % 4], .12, rand); }
  }
  return b.build();
}

export function melkhout(v, lod) {
  const rand = randomSequence(8991 + v * 43), b = new Builder(), H = [5, 3.8][v % 2], R = [4.2, 3.4][v % 2], G = ['#3f5a34', '#4b683c', '#34502d', '#58754a'];
  b.as(barkKind('ridged')); for (let k = 0, n = lod === 2 ? 1 : 3; k < n; k++) { const a = k * 2.1; limb(b, V(Math.cos(a) * .3, -.1, Math.sin(a) * .3), V(Math.cos(a) * R * .4, H * .55, Math.sin(a) * R * .4), .2, .1, lod ? 3 : 5, '#6a6258', { style: 'gnarled', lod, grounded: true }); }
  b.as(LEAF); const m = lod === 2 ? 4 : lod ? 11 : 30;
  for (let k = 0; k < m; k++) {   // (shorn by the south-easter: the dome leans, low on the side the wind comes from)
    const a = k * 2.399, t = Math.sqrt((k + .5) / m), d = t * R * .85, x = Math.cos(a) * d, s = R * (lod === 2 ? .56 : lod ? .38 : .25);
    b.add(blob(lod ? 0 : 1), M(x, H * (.74 - t * t * .36) + x * .16, Math.sin(a) * d, s, s * .6, s, rand() * 6), G[k % 4], .14, rand);
  }
  return b.build();
}

/** The species table the grown-tree kit takes (upstate-trees.js { kaap: true }); `want(name)`: only the ones asked for. */
export function makeKaapForms(want = () => true) {
  const out = {}, three = (f, v) => [0, 1, 2].map((lod) => f(v, lod));
  const add = (name, f, h, r) => { if (want(name)) out[name] = { h, r, variants: [0, 1].map((v) => three(f, v)), turn: [0, 0] }; };
  add('bloekom', bloekom, 22, 5); add('soetdoring', soetdoring, 5.6, 3.8); add('silwerboom', silwerboom, 7.5, 1.9); add('melkhout', melkhout, 5, 4.2);
  return out;
}
