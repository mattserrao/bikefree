// Toolbox vegetation: the Japanese trees the grown-tree recipe can't make. [japan, 16 Dec 2026]
//   sugi      the Japanese cedar: a tall straight red-brown trunk, bare below, and a narrow dark cone of clumps
//   matsu     pine: a leaning, bending trunk and flat cloud-like pads of needles (0 red pine, tall; 1 and 2 black pine, low and wide)
//   madake    a clump of timber bamboo: straight green culms, close together, feathery and nodding at the top
//   shidare   the weeping cherry: an umbrella of limbs and long hanging strands in pink flower
// Three levels of detail each (lod 0 near, 1 mid, 2 far), metres, Y up; surface kinds are the tree material's (0 foliage, 1 bark).
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';
import { Builder, M, cyl, cone, blob } from '../core/model-builder.js';
import { limbPiece, trunkGeometry, barkKind } from './trunks.js';   // [trunks v2, 20 Dec]

const LEAF = 0, BARK = 1, UP = new THREE.Vector3(0, 1, 0), V = (x, y, z) => new THREE.Vector3(x, y, z);
function limb(b, p, q, r0, r1, seg, color, st = null) {
  if (st) { const pc = limbPiece(p, q, r0, r1, seg, st); b.add(pc.geometry, pc.matrix, color); return; }   // [trunks v2] (st: a grounded stem's style and lod)
  const d = q.clone().sub(p), L = d.length();
  b.add(cyl(r1, r0, L, seg), new THREE.Matrix4().compose(p, new THREE.Quaternion().setFromUnitVectors(UP, d.normalize()), V(1, 1, 1)), color);
}

export function sugi(v, lod) {
  const rand = randomSequence(8101 + v * 31), b = new Builder(), H = [24, 29, 19][v % 3], R = [2.5, 2.8, 2.3][v % 3], low = .26 + rand() * .08, G = ['#2f4d33', '#385a3a', '#294530', '#43653f'];
  b.as(barkKind('cedar')).add(trunkGeometry(.1, .42, H * .9, lod === 2 ? 4 : lod ? 5 : 8, 'cedar', { lod }), M(), '#7a4f3a').as(LEAF);
  const env = (t) => R * Math.pow(1 - t, .72) * Math.min(1, .55 + t * 3);
  const rows = lod === 2 ? 4 : lod ? 7 : 12, per = lod === 2 ? 1 : lod ? 3 : 5;
  for (let k = 0; k < rows; k++) {
    const t = (k + .4) / rows, r = env(t), y = H * (low + t * (1 - low) * .96);
    if (per === 1) { b.add(blob(0), M(0, y, 0, r, H / rows * .62, r, k), G[k % 4]); continue; }
    for (let j = 0; j < per; j++) { const a = j / per * 6.283 + k * 1.1 + rand() * .5, d = r * .46; b.add(blob(lod ? 0 : 1), M(Math.cos(a) * d, y + rand() * .6, Math.sin(a) * d, r * .58, H / rows * (.62 + rand() * .2), r * .58, rand() * 6), G[(k + j) % 4], .15, rand); }
  }
  b.add(cone(R * .22, H * .1, 5), M(0, H * .92, 0), G[1]);
  return b.build();
}

export function matsu(v, lod) {
  const rand = randomSequence(8201 + v * 37), b = new Builder(), H = [13, 7.5, 9.5][v % 3], R = [3.6, 4.2, 4.6][v % 3], bark = v ? '#51463c' : '#a8664a', G = ['#3f6038', '#4a6d40', '#365330', '#587a48'];
  const a0 = rand() * 6.28, P = [0, .3, .55, .8, .97].map((t, i) => V(Math.cos(a0) * H * .13 * Math.sin(t * 3.4) + (i ? (rand() - .5) * .5 : 0), H * t, Math.sin(a0) * H * .1 * Math.sin(t * 4.1 + .4)));
  b.as(barkKind('pine')); const seg = lod === 2 ? 4 : lod ? 5 : 7, r = v ? .34 : .3;
  for (let i = 0; i < 4; i++) limb(b, P[i], P[i + 1], r * (1 - i * .2), r * (1 - (i + 1) * .2), seg, bark, i ? null : { style: 'pine', lod, grounded: true });
  const pads = lod === 2 ? 5 : lod ? 10 : 19;   // ([tokyo marquee] more, smaller, ragged clouds of needles: eleven smooth discs read as plates)
  for (let k = 0; k < pads; k++) {
    const t = .42 + .58 * (k + .5) / pads, i = Math.min(3, Math.floor(t * 4)), q = P[i].clone().lerp(P[i + 1], t * 4 - i), a = k * 2.399 + a0, d = R * (1.08 - t * .8), e = V(q.x + Math.cos(a) * d, H * t + .4, q.z + Math.sin(a) * d), s = R * (.5 - t * .16) * (lod === 2 ? .95 : lod ? .8 : .66);
    if (lod < 2) { b.as(BARK); limb(b, V(q.x, H * t - .5, q.z), e, .1, .04, 4, bark); } b.as(LEAF);
    for (let j = 0; j < (lod === 2 ? 1 : lod ? 2 : 5); j++) { const c = j * 1.35 + a; b.add(blob(lod ? 0 : 1), M(e.x + (j ? Math.cos(c) * s * .55 : 0), e.y + .1 + rand() * .15, e.z + (j ? Math.sin(c) * s * .55 : 0), s * (j ? .62 : .95), s * (.3 + rand() * .14), s * (j ? .62 : .95), rand() * 6), G[(k + j) % 4], .32, rand); }
  }
  b.add(blob(lod ? 0 : 1), M(P[4].x, H, P[4].z, R * .36, R * .2, R * .36), G[1], .12, rand);
  return b.build();
}

export function madake(v, lod) {
  const rand = randomSequence(8301 + v * 41), b = new Builder(), n = lod === 2 ? 5 : lod ? 8 : 13, C = ['#6f8f45', '#7d9c50', '#5f8040', '#93a85a'], G = ['#7fa24c', '#8fb058', '#6c9142', '#a2bd68'];
  for (let k = 0; k < n; k++) {
    const a = k * 2.399 + rand(), d = Math.sqrt((k + .5) / n) * 1.9, H = 12.5 + rand() * 4, lean = .03 + rand() * .05, x = Math.cos(a) * d, z = Math.sin(a) * d, la = a + (rand() - .5) * 1.6, top = V(x + Math.cos(la) * H * lean * 1.4, H * .82, z + Math.sin(la) * H * lean * 1.4), tip = V(top.x + Math.cos(la) * 1.5, H, top.z + Math.sin(la) * 1.5);
    b.as(BARK); limb(b, V(x, -.1, z), top, .062, .05, lod ? 3 : 5, C[k % 4]); if (lod < 2) limb(b, top, tip, .04, .012, 3, C[(k + 1) % 4]);
    if (!lod) for (let j = 1; j < 7; j++) { const q = V(x, 0, z).lerp(top, j / 7.5); b.add(cyl(.075, .075, .05, 5), M(q.x, q.y, q.z), '#b9c48a'); }
    b.as(LEAF); const m = lod === 2 ? 2 : lod ? 3 : 7;
    for (let j = 0; j < m; j++) { const t = .5 + .5 * (j + .4) / m, q = V(x, 0, z).lerp(tip, t), c = rand() * 6.28, s = lod === 2 ? 1.25 : lod ? .95 : .62; b.add(blob(0), M(q.x + Math.cos(c) * .5, q.y - .15, q.z + Math.sin(c) * .5, s, s * .62, s * .8, c), G[(k + j) % 4], .16, rand); }
  }
  return b.build();
}

/** Flower lets the light through: its colours lifted past paper white. */
const lift = (g, k) => { const c = g.attributes.color; for (let i = 0; i < c.count; i++) if (c.getX(i) > .45) c.setXYZ(i, c.getX(i) * k, c.getY(i) * k, c.getZ(i) * k); return g; };
export function shidare(v, lod) {
  const rand = randomSequence(8401 + v * 43), b = new Builder(), H = v ? 10 : 7.5, R = v ? 5 : 3.8, K = ['#f2b9c9', '#f7ccd8', '#eba6ba', '#fadfe6'];
  b.as(barkKind('lenticel')); limb(b, V(0, 0, 0), V(.2, H * .55, -.1), .36, .22, lod ? 5 : 8, '#4f443e', { style: 'gnarled', lod });
  const n = lod === 2 ? 5 : lod ? 9 : 16;
  for (let k = 0; k < n; k++) {
    const a = k * 2.399 + rand() * .3, d = R * (.35 + .65 * Math.sqrt((k + .5) / n)), y = H * (1 - .22 * (d / R) ** 2), e = V(Math.cos(a) * d, y, Math.sin(a) * d);
    if (lod < 2) { b.as(BARK); limb(b, V(.2, H * .52, -.1), e, .09, .03, 4, '#4f443e'); } b.as(LEAF);
    const len = y * (.5 + rand() * .28), s = lod === 2 ? 1.7 : lod ? 1 : .62;
    b.add(blob(lod ? 0 : 1), M(e.x, e.y, e.z, s * 1.15, s * .7, s * 1.15), K[k % 4], .1, rand);
    for (let j = 0, m = lod === 2 ? 1 : lod ? 2 : 4; j < m; j++) { const c = a + (j - 1) * .55, l = len * (.75 + rand() * .3);
      // ([route polish 4] near the rider a strand is a string of small clusters, narrower as it falls: one long cone was a spike)
      if (!lod) { for (let q = 0; q < 5; q++) b.add(blob(0), M(e.x + Math.cos(c) * s * (.75 + q * .08) + (rand() - .5) * .12, e.y + .1 - l * (q + .5) / 5, e.z + Math.sin(c) * s * (.75 + q * .08) + (rand() - .5) * .12, .2 - q * .025, .3, .2 - q * .025), K[(k + j + q) % 4], .1, rand); continue; }
      b.add(cone(s * .42, l, 4), new THREE.Matrix4().compose(V(e.x + Math.cos(c) * s * .75, e.y + .1, e.z + Math.sin(c) * s * .75), new THREE.Quaternion().setFromAxisAngle(V(1, 0, 0), Math.PI), V(1, 1, 1)), K[(k + j) % 4], .1, rand); }
  }
  return lift(b.build(), 1.35);
}

/** The species table the grown-tree kit takes (upstate-trees.js { japan: true }); `want(name)`: only the ones asked for. */
export function makeJapanForms(want = () => true) {
  const out = {}, three = (f, v) => [0, 1, 2].map((lod) => f(v, lod));
  const add = (name, f, h, r, vs) => { if (want(name)) out[name] = { h, r, variants: vs.map((v) => three(f, v)), turn: vs.map(() => 0) }; };
  add('sugi', sugi, 24, 2.5, [0, 1]); add('akamatsu', matsu, 13, 4, [0]); add('kuromatsu', matsu, 8.5, 4.6, [1, 2]); add('madake', madake, 14, 2.6, [0, 1]);   // (the weeping cherry is a grown tree since 19 Dec: upstate-trees.js)
  return out;
}
