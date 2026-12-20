// Toolbox vegetation: the New Zealand trees the grown-tree recipe can't make. [new zealand, 16 Dec 2026]
//   tikouka   the cabbage tree: a grey corky trunk forking once or twice, a round burst of sword leaves on every end
//   rimu      a tall podocarp: a straight trunk and a narrow olive crown of hanging strands
//   poplar    the Lombardy poplars planted round Arrowtown: a flame-shaped column, gold in April
// Three levels of detail each (lod 0 near, 1 mid, 2 far), metres, Y up; surface kinds are the tree material's (0 foliage, 1 bark).
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';
import { Builder, M, cyl, cone, blob } from '../core/model-builder.js';
import { limbPiece, trunkGeometry, barkKind } from './trunks.js';   // [trunks v2, 20 Dec]

const LEAF = 0, BARK = 1, UP = new THREE.Vector3(0, 1, 0), V = (x, y, z) => new THREE.Vector3(x, y, z);
const along = (p, d, s = 1) => new THREE.Matrix4().compose(p, new THREE.Quaternion().setFromUnitVectors(UP, d.clone().normalize()), V(s, 1, s));
function limb(b, p, q, r0, r1, seg, color, st = null) { if (st) { const pc = limbPiece(p, q, r0, r1, seg, st); b.add(pc.geometry, pc.matrix, color); return; } const d = q.clone().sub(p); b.add(cyl(r1, r0, d.length(), seg), along(p, d), color); }

export function tikouka(v, lod) {
  const rand = randomSequence(8601 + v * 31), b = new Builder(), H = [6.2, 4.6, 7.4][v % 3], C = ['#7f9a4c', '#8fa85a', '#6c8740', '#a3b268'], K = '#8b8170', heads = [];
  b.as(barkKind('ridged')); const n = [3, 1, 5][v % 3], fork = V((rand() - .5) * .3, H * (n === 1 ? .82 : .5), (rand() - .5) * .3);
  limb(b, V(0, -.1, 0), fork, .2, .15, lod ? 5 : 7, K, { style: 'gnarled', lod });
  if (n === 1) heads.push(fork);
  else for (let k = 0; k < n; k++) { const a = k / n * 6.283 + rand() * .5, r = .75 + rand() * .5, e = V(fork.x + Math.cos(a) * r, H * (.78 + rand() * .16), fork.z + Math.sin(a) * r); limb(b, fork, e, .12, .09, lod ? 4 : 5, K); heads.push(e); }
  b.as(LEAF);
  for (const h of heads) {
    const s = n === 1 ? 1.15 : .95; if (lod === 2) { b.add(blob(0), M(h.x, h.y + .15, h.z, s * .95, s * .8, s * .95), C[0], .14, rand); continue; }
    const m = lod ? 16 : 34; b.add(blob(0), M(h.x, h.y + .1, h.z, s * .34, s * .32, s * .34), C[2]);
    for (let k = 0; k < m; k++) { const y = 1 - 1.55 * (k + .5) / m, q = Math.sqrt(Math.max(0, 1 - y * y)), a = k * 2.399; b.add(cone(lod ? .085 : .055, s * (.95 + rand() * .25), 3), along(h, V(Math.cos(a) * q, y, Math.sin(a) * q)), C[k % 4], .1, rand); }
    if (!lod) for (let k = 0; k < 7; k++) { const a = k * .9; b.add(cone(.06, .9, 3), along(h, V(Math.cos(a) * .35, -1, Math.sin(a) * .35)), '#a08d66', .1, rand); }   // (the skirt of dead leaves)
  }
  return b.build();
}

export function rimu(v, lod) {
  const rand = randomSequence(8701 + v * 37), b = new Builder(), H = [25, 19][v % 2], R = [3.6, 3][v % 2], G = ['#52652f', '#5f7237', '#465828', '#6d7c40'];
  b.as(barkKind('mottled')).add(trunkGeometry(.14, .5, H * .88, lod === 2 ? 4 : lod ? 5 : 8, 'cedar', { lod }), M(), '#5d4a3c').as(LEAF);
  const rows = lod === 2 ? 4 : lod ? 6 : 10, per = lod === 2 ? 1 : lod ? 3 : 5;
  for (let k = 0; k < rows; k++) {
    const t = (k + .5) / rows, r = R * Math.pow(Math.sin(Math.PI * Math.min(.98, .22 + t * .78)), .8), y = H * (.38 + t * .6);
    if (per === 1) { b.add(blob(0), M(0, y, 0, r, H * .11, r, k), G[k % 4]); continue; }
    for (let j = 0; j < per; j++) {
      const a = j / per * 6.283 + k * 1.1 + rand() * .5, d = r * .55, x = Math.cos(a) * d, z = Math.sin(a) * d; b.add(blob(lod ? 0 : 1), M(x, y, z, r * .52, H * .045, r * .52, rand() * 6), G[(k + j) % 4], .14, rand);
      if (!lod) for (let i = 0; i < 2; i++) { const c = a + i * .6 - .3; b.add(cone(.34, 2.3 + rand(), 4), along(V(Math.cos(c) * r * .86, y + .2, Math.sin(c) * r * .86), V(Math.cos(c) * .12, -1, Math.sin(c) * .12)), G[(k + i + 1) % 4], .12, rand); }
    }
  }
  return b.build();
}

export function poplar(v, lod) {
  const rand = randomSequence(8801 + v * 41), b = new Builder(), H = [21, 16][v % 2], R = [1.75, 1.5][v % 2], G = [['#e6b32e', '#f0c548', '#d99f24', '#c9a83a'], ['#d9ae34', '#b9a63e', '#e8c050', '#a8a046']][v % 2];
  b.as(barkKind('ridged')).add(trunkGeometry(.08, .32, H * .85, lod === 2 ? 4 : lod ? 5 : 7, 'oak', { lod, bow: .006 }), M(), '#7d7464').as(LEAF);
  const rows = lod === 2 ? 4 : lod ? 8 : 19, per = lod === 2 ? 1 : lod ? 3 : 7;
  for (let k = 0; k < rows; k++) {   // (upright sprays, small and many: the column's edge is ragged, lit and shaded leaf by leaf)
    const t = (k + .5) / rows, r = R * Math.pow(Math.sin(Math.PI * Math.min(.97, .16 + t * .82)), .7), y = H * (.1 + t * .86), h = H / rows;
    for (let j = 0; j < per; j++) {
      const a = j / per * 6.283 + k * 1.3 + rand() * .5, d = per === 1 ? 0 : r * (.45 + rand() * .3), s = per === 1 ? r : r * (lod ? .55 : .3 + rand() * .16);
      b.add(blob(0), M(Math.cos(a) * d, y + (rand() - .5) * h, Math.sin(a) * d, s, h * (per === 1 ? .78 : lod ? .95 : 1.1 + rand() * .7), s, rand() * 6, (rand() - .5) * .25, (rand() - .5) * .25), G[Math.floor(rand() * 4)], .2, rand);
    }
  }
  return b.build();
}

/** The species table the grown-tree kit takes (upstate-trees.js { aotearoa: true }); `want(name)`: only the ones asked for. */
export function makeAotearoaForms(want = () => true) {
  const out = {}, three = (f, v) => [0, 1, 2].map((lod) => f(v, lod));
  const add = (name, f, h, r, vs) => { if (want(name)) out[name] = { h, r, variants: vs.map((v) => three(f, v)), turn: vs.map(() => 0) }; };
  add('tikouka', tikouka, 6.5, 1.9, [0, 1, 2]); add('rimu', rimu, 24, 3.6, [0, 1]); add('goldpoplar', poplar, 20, 1.8, [0, 1]);
  return out;
}
