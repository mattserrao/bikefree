// Toolbox vegetation: the Norwegian trees the grown-tree recipe can't make. [norway, 17 Dec 2026]
//   furu         the Scots pine: a bare trunk turning orange in its upper half, a flat, broken blue-green crown
//   vinterbjork  a downy birch in winter: white stem, a fan of bare purple-brown twigs, a little snow in the forks
// Three levels of detail each (lod 0 near, 1 mid, 2 far), metres, Y up; surface kinds are the tree material's (0 foliage, 1 bark).
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';
import { Builder, M, cyl, cone, blob } from '../core/model-builder.js';
import { limbPiece, trunkGeometry, barkKind } from './trunks.js';   // [trunks v2, 20 Dec]

const LEAF = 0, BARK = 1, UP = new THREE.Vector3(0, 1, 0), V = (x, y, z) => new THREE.Vector3(x, y, z);
function limb(b, p, q, r0, r1, seg, color, st = null) {
  if (st) { const pc = limbPiece(p, q, r0, r1, seg, st); b.add(pc.geometry, pc.matrix, color); return; }   // [trunks v2] (st: a grounded stem's style and lod)
  const d = q.clone().sub(p);
  b.add(cyl(r1, r0, d.length(), seg), new THREE.Matrix4().compose(p, new THREE.Quaternion().setFromUnitVectors(UP, d.clone().normalize()), V(1, 1, 1)), color);
}

export function furu(v, lod) {
  const rand = randomSequence(9101 + v * 31), b = new Builder(), H = [17, 13, 20][v % 3], R = [3.2, 3.4, 3.4][v % 3], G = ['#4a6a4c', '#567a56', '#3f5c42', '#648660'], s = lod === 2 ? 4 : lod ? 5 : 8;
  const lean = (rand() - .5) * .8, m = V(lean * .5, H * .5, 0), t = V(lean, H * .95, (rand() - .5) * .6);
  b.as(barkKind('pine')); limb(b, V(0, -.1, 0), m, .32, .23, s, '#6a5446', { style: 'pine', lod }); limb(b, m, t, .23, .07, s, '#b8744a'); b.as(LEAF);
  const pads = lod === 2 ? 4 : lod ? 8 : 15;
  for (let k = 0; k < pads; k++) {
    const u = .52 + .46 * (k + .5) / pads, a = k * 2.399 + v, r = R * (1.05 - Math.abs(u - .72) * 1.7) * (.5 + rand() * .5), q = m.clone().lerp(t, (u - .5) / .45), e = V(q.x + Math.cos(a) * r, H * u + .5, q.z + Math.sin(a) * r), w = R * (.4 + rand() * .14);
    if (lod < 2) { b.as(BARK); limb(b, V(q.x, H * u - .4, q.z), e, .07, .03, 4, '#b8744a'); b.as(LEAF); }
    for (let j = 0, n = lod ? 1 : 3; j < n; j++) { const c = a + j * 2.1; b.add(blob(lod ? 0 : 1), M(e.x + (j ? Math.cos(c) * w * .6 : 0), e.y + rand() * .25, e.z + (j ? Math.sin(c) * w * .6 : 0), w * (j ? .62 : .92), w * .36, w * (j ? .62 : .92), rand() * 6), G[(k + j) % 4], .16, rand); }
  }
  return b.build();
}

export function vinterbjork(v, lod) {
  const rand = randomSequence(9201 + v * 37), b = new Builder(), H = [6.5, 4.6][v % 2], s = lod === 2 ? 3 : lod ? 4 : 6, tw = ['#5f4a4c', '#6f5658', '#4e3e42'];
  b.as(barkKind('birch')); const stems = v % 2 ? 3 : 2;
  for (let k = 0; k < stems; k++) {
    const a = k / stems * 6.283 + rand(), l = .1 + rand() * .12, top = V(Math.cos(a) * H * l, H * (.8 + rand() * .2), Math.sin(a) * H * l); limb(b, V(Math.cos(a) * .08, -.1, Math.sin(a) * .08), top, .09, .025, s, '#dcd8ce', { style: 'birch', lod });
    const n = lod === 2 ? 4 : lod ? 8 : 18;
    for (let j = 0; j < n; j++) { const u = .25 + .72 * (j + .5) / n, q = V(0, 0, 0).lerp(top, u), c = j * 2.399 + a, r = H * (.28 - .14 * u) * (.8 + rand() * .4), e = V(q.x + Math.cos(c) * r, q.y + r * (.75 + rand() * .5), q.z + Math.sin(c) * r); limb(b, q, e, .02 + (lod === 2 ? .02 : 0), .006, 3, tw[j % 3]);
      if (!lod) for (let i = 0; i < 2; i++) { const w = q.clone().lerp(e, .5 + i * .25), g = c + (i ? .9 : -.9); limb(b, w, V(w.x + Math.cos(g) * r * .4, w.y + r * .35, w.z + Math.sin(g) * r * .4), .009, .003, 3, tw[(j + 1) % 3]); } }
  }
  b.as(LEAF); b.add(blob(0), M(0, .02, 0, .5, .16, .5), '#eef3f8');
  return b.build();
}

/** The species table the grown-tree kit takes (upstate-trees.js { norge: true }); `want(name)`: only the ones asked for. */
export function makeNorgeForms(want = () => true) {
  const out = {}, three = (f, v) => [0, 1, 2].map((lod) => f(v, lod));
  const add = (name, f, h, r, vs) => { if (want(name)) out[name] = { h, r, variants: vs.map((v) => three(f, v)), turn: vs.map(() => 0) }; };
  add('furu', furu, 17, 3.3, [0, 1, 2]); add('vinterbjork', vinterbjork, 6, 1.8, [0, 1]);
  return out;
}
