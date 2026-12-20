// Toolbox vegetation: southern Patagonia's trees the grown-tree recipe can't make. [patagonia, 18 Dec 2026]
//   bandera   the flag tree: a lone beech the west wind has combed, its trunk leaning and its whole crown streaming to one side
//   nire      the ñirre: a low, crooked, many-stemmed southern beech with small flat clouds of leaf
// Three levels of detail each (lod 0 near, 1 mid, 2 far), metres, Y up; surface kinds are the tree material's (0 foliage, 1 bark).
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';
import { Builder, M, blob } from '../core/model-builder.js';
import { limb, puffs } from './southern-forms.js';
import { barkKind } from './trunks.js';   // [trunks v2, 20 Dec]

const LEAF = 0, BARK = 1, V = (x, y, z) => new THREE.Vector3(x, y, z);

export function bandera(v, lod) {
  const rand = randomSequence(19401 + v * 37), b = new Builder(), H = [7.5, 5.8][v % 2], G = ['#4f6a38', '#5d7a42', '#43592f', '#6b864c'], K = ['#8a8072', '#756b5e'], heads = [], seg = lod === 2 ? 4 : lod ? 5 : 7;
  const a = V(0, -.2, 0), c = V(H * .12, H * .34, 0), d = V(H * .34, H * .66, .1);
  b.as(barkKind('ridged')); limb(b, a, c, .34, .25, seg, K[0], { style: 'gnarled', lod, grounded: true }); limb(b, c, d, .25, .13, seg, K[1]);
  const n = lod === 2 ? 3 : lod ? 5 : 8;
  for (let k = 0; k < n; k++) { const t = k / (n - 1), p = V(c.x + (d.x - c.x) * t, c.y + (d.y - c.y) * t, 0), e = V(p.x + H * (.42 + rand() * .34), p.y + H * (.06 + t * .16), (rand() - .5) * H * .26); if (lod < 2) limb(b, p, e, .1, .03, lod ? 3 : 4, K[k % 2]); heads.push(V(p.x + (e.x - p.x) * .5, p.y + (e.y - p.y) * .6, e.z * .5), e); }
  b.as(LEAF);
  for (const [k, e] of heads.entries()) { const s = H * (.13 + rand() * .05), m = lod === 2 ? 1 : lod ? 2 : 4; for (let j = 0; j < m; j++) b.add(blob(0), M(e.x + (j - m / 2) * s * .7, e.y + (rand() - .4) * s * .5, e.z + (rand() - .5) * s, s * 1.5, s * .42, s * .9, rand()), G[(k + j) % 4], .12, rand); }
  return b.build();
}

export function nire(v, lod) {
  const rand = randomSequence(19431 + v * 41), b = new Builder(), H = [5.2, 4][v % 2], G = ['#6c8446', '#7c9452', '#5d743b', '#8c9e5c'], K = ['#6a5f54', '#7c7064', '#5c5248'], heads = [], n = lod === 2 ? 2 : lod ? 3 : 4;
  b.as(barkKind('ridged'));
  for (let k = 0; k < n; k++) { const a = k / n * 6.283 + rand() * .8, p = V(Math.cos(a) * .12, -.15, Math.sin(a) * .12), q = V(p.x + Math.cos(a) * H * .2, H * .32, p.z + Math.sin(a) * H * .2), r = V(q.x + Math.cos(a + 1.1) * H * .16, H * .62, q.z + Math.sin(a + 1.1) * H * .16), e = V(r.x + Math.cos(a - .4) * H * .16, H * .84, r.z + Math.sin(a - .4) * H * .16); limb(b, p, q, .15, .11, lod ? 4 : 6, K[k % 3], { style: 'gnarled', lod, grounded: true }); limb(b, q, r, .11, .07, lod ? 3 : 5, K[(k + 1) % 3]); if (lod < 2) limb(b, r, e, .07, .03, 3, K[k % 3]); heads.push(r, e); }
  b.as(LEAF); puffs(b, heads, H * .2, lod, G, rand, .48); return b.build();
}

/** The species table the grown-tree kit takes (upstate-trees.js { austral: true }); `want(name)`: only the ones asked for. */
export function makeAustralForms(want = () => true) {
  const out = {}, three = (f, v) => [0, 1, 2].map((lod) => f(v, lod));
  const add = (name, f, h, r) => { if (want(name)) out[name] = { h, r, variants: [0, 1].map((v) => three(f, v)), turn: [0, 0] }; };
  add('bandera', bandera, 7, 5); add('nire', nire, 4.8, 2.4); return out;
}
