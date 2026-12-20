// Toolbox vegetation: the two Italian trees the grown-tree recipe can't make. [italy, 15 Dec 2026]
//   cipresso   the Italian cypress (Cupressus sempervirens 'Stricta'): a dense, dark, flame-shaped column, 12–18 m tall
//              and about 2 m across — the rows and pairs on Tuscany's ridges, the churchyards and drives of Como and Liguria
//   pinodom    the umbrella pine (Pinus pinea): a bare, rust-plated trunk, a few limbs spreading like an umbrella's ribs,
//              a wide flat-bottomed crown of dense clumps
// Three levels of detail each (lod 0 near, 1 mid, 2 far), metres, Y up; surface kinds are the tree material's (0 foliage, 1 bark).
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';
import { Builder, M, cyl, cone, blob } from '../core/model-builder.js';
import { cardArrays, cardGeometry, pushCard } from './leaf-cards.js';
import { limbPiece, trunkGeometry, barkKind } from './trunks.js';   // [trunks v2, 20 Dec]

const LEAF = 0, BARK = 1;

export function cipresso(v, lod) {
  const rand = randomSequence(9601 + v * 31), b = new Builder(), H = [14, 17, 11][v % 3], R = [1.1, 1.2, 1.25][v % 3];
  const greens = ['#24402b', '#2b4a30', '#1f3826', '#315136'];
  b.as(barkKind('ridged')).add(trunkGeometry(.12, .2, H * .12, lod ? 4 : 6, 'pine', { lod, bow: 0 }), M(), '#6b5848').as(LEAF);
  // the flame: widest a third of the way up, drawn out to a soft point; the silhouette in lapped vertical tufts
  const env = (t) => R * Math.pow(Math.sin(Math.PI * Math.min(1, .12 + t * .86)), .62) * (1 - t * .34);
  if (lod === 2) {
    for (let k = 0; k < 4; k++) { const t = (k + .5) / 4; b.add(blob(0), M(0, H * (.06 + t * .88), 0, env(t) * 1.04, H * .18, env(t) * 1.04, k), greens[k % 4]); }
    return b.build();
  }
  const rows = lod ? 7 : 13, per = lod ? 4 : 6;
  b.add(cone(R * .72, H * .9, lod ? 5 : 7), M(0, H * .07, 0), greens[2]);   // the dark heart, so no light shows through
  for (let k = 0; k < rows; k++) {
    const t = (k + .3) / rows, r = env(t), y = H * (.05 + t * .88);
    for (let j = 0; j < per; j++) {
      const a = j / per * 6.283 + k * .9 + rand() * .4, d = r * (.5 + rand() * .12);
      b.add(blob(lod ? 0 : 1), M(Math.cos(a) * d, y, Math.sin(a) * d, r * .52, H / rows * (1.05 + rand() * .35), r * .52, rand() * 6), greens[(k + j) % 4], .14, rand);
    }
  }
  b.add(cone(R * .22, H * .12, 5), M(0, H * .9, 0), greens[1]);
  return b.build();
}

export function pinodom(v, lod) {
  const rand = randomSequence(9701 + v * 37), b = new Builder(), H = v ? 18 : 15, R = v ? 6.2 : 5.4;
  const greens = ['#3f5d33', '#496a39', '#37522e', '#53733f'];
  const bend = (rand() - .5) * .9, top = new THREE.Vector3(bend, H * .68, (rand() - .5) * .8);
  const limb = (p, q, r0, r1, seg, st = null) => {
    if (st) { const pc = limbPiece(p, q, r0, r1, seg, st); b.add(pc.geometry, pc.matrix, '#7d5a44'); return; }   // [trunks v2]
    const d = q.clone().sub(p), L = d.length();
    b.add(cyl(r1, r0, L, seg), new THREE.Matrix4().compose(p, new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()), new THREE.Vector3(1, 1, 1)), '#7d5a44');
  };
  b.as(barkKind('pine')); limb(new THREE.Vector3(), top, .42, .28, lod ? 5 : 8, { style: 'pine', lod, grounded: true });
  const n = lod === 2 ? 4 : lod ? 8 : 15, ribs = lod === 2 ? 0 : lod ? 4 : 7;
  for (let k = 0; k < ribs; k++) { const a = k / ribs * 6.283 + rand() * .4; limb(top, new THREE.Vector3(top.x + Math.cos(a) * R * .62, H * .84, top.z + Math.sin(a) * R * .62), .17, .06, 4); }
  b.as(LEAF);
  for (let k = 0; k < n; k++) {
    const t = (k + .5) / n, a = k * 2.399, d = Math.sqrt(t) * R * .78, s = R * (lod === 2 ? .62 : lod ? .44 : .34) * (.9 + rand() * .25);
    // flat underneath, a low dome on top
    b.add(blob(lod ? 0 : 1), M(top.x + Math.cos(a) * d, H * (.97 - t * .09), top.z + Math.sin(a) * d, s, s * .42, s, rand() * 6), greens[k % 4], .14, rand);
  }
  return b.build();
}

// [france, 15 Dec 2026] two more columns and crowns the recipe can't make:
//   peuplier   the Lombardy poplar: a tall, narrow, light-green flame, branches from the ground (the North's windbreaks)
//   saule      a pollard willow: a short thick trunk with a knotted head and a ball of upright young shoots
export function peuplier(v, lod) {
  const rand = randomSequence(9801 + v * 31), b = new Builder(), H = v ? 24 : 20, R = v ? 1.9 : 1.7, greens = ['#6f9a48', '#7ca654', '#638c40', '#86ae5c'];
  b.as(barkKind('ridged')).add(trunkGeometry(.16, .34, H * .3, lod ? 5 : 7, 'oak', { lod, bow: 0 }), M(), '#7d7466').as(LEAF);
  const env = (t) => R * Math.pow(Math.sin(Math.PI * Math.min(1, .1 + t * .86)), .55) * (1 - t * .3);
  if (lod === 2) { for (let k = 0; k < 4; k++) { const t = (k + .5) / 4; b.add(blob(0), M(0, H * (.07 + t * .9), 0, env(t) * 1.05, H * .17, env(t) * 1.05, k), greens[k % 4]); } return b.build(); }
  b.add(cone(R * .62, H * .88, lod ? 5 : 7), M(0, H * .07, 0), greens[2]);
  const rows = lod ? 7 : 13, per = lod ? 4 : 6;
  for (let k = 0; k < rows; k++) {
    const t = (k + .3) / rows, r = env(t), y = H * (.07 + t * .87);
    for (let j = 0; j < per; j++) { const a = j / per * 6.283 + k * .9 + rand() * .5, d = r * (.46 + rand() * .22); b.add(blob(lod ? 0 : 1), M(Math.cos(a) * d, y, Math.sin(a) * d, r * .5, H / rows * (1.1 + rand() * .5), r * .5, rand() * 6), greens[(k + j) % 4], .16, rand); }
  }
  b.add(cone(R * .2, H * .1, 5), M(0, H * .92, 0), greens[1]);
  return b.build();
}

export function saule(v, lod) {
  const rand = randomSequence(9901 + v * 37), b = new Builder(), h = v ? 2.6 : 2.2, greens = ['#8aa566', '#97b072', '#7d985a', '#a3ba80'];
  b.as(barkKind('ridged')).add(trunkGeometry(.42, .5, h, lod ? 5 : 8, 'gnarled', { lod, bow: .03 }), M(), '#6f6656').add(blob(lod ? 0 : 1), M(0, h, 0, .72, .5, .72), '#645b4c', .12, rand).as(LEAF);
  const n = lod === 2 ? 3 : lod ? 9 : 22;
  for (let k = 0; k < n; k++) { const a = k * 2.399, d = lod === 2 ? .5 : .35 + rand() * 1.0; b.add(blob(lod ? 0 : 1), M(Math.cos(a) * d, h + .9 + rand() * 1.7 - d * .3, Math.sin(a) * d, lod === 2 ? 1.3 : .55, lod === 2 ? 1.6 : .95, lod === 2 ? 1.3 : .55, rand() * 6), greens[k % 4], .16, rand); }
  return b.build();
}

// [tree pilot, 20 Dec 2026] the same poplar in leaves, and a pine that is one (the packs' black pine stood as a spruce on a pole)
const SHADE = new THREE.Color();
/** Leaf clumps as cards: spots [{ p, s, up (0 foot – 1 top), out (0 heart – 1 rim) }] round a crown centred at c, radii R × Ry. */
function clumps(spots, c, R, Ry, greens, rand, flat = 1) {
  const C = cardArrays(), n = new THREE.Vector3();
  for (const q of spots) { n.set((q.p.x - c.x) / R, (q.p.y - c.y) / Ry + .3, (q.p.z - c.z) / R).normalize(); SHADE.set(greens[Math.floor(rand() * greens.length)]).multiplyScalar((.6 + .42 * q.out) * (.78 + .3 * q.up)); pushCard(C, q.p, q.s, q.s * flat, flat < 1 ? (rand() - .5) * .5 : rand() * 6.283, flat < 1, n, Math.floor(rand() * 2) * .5, Math.floor(rand() * 2) * .5, SHADE); }
  return cardGeometry(C);
}
export function peuplierLeaf(v, lod) {
  if (lod === 2) return peuplier(v, 2);
  const rand = randomSequence(9821 + v * 31), b = new Builder(), H = [22, 25, 17, 20][v % 4], R = [1.8, 2, 1.35, 2.3][v % 4], greens = ['#6f9a48', '#7ca654', '#638c40', '#86ae5c'], spots = [];
  b.as(barkKind('ridged')).add(trunkGeometry(.05, .32, H * .9, lod ? 5 : 8, 'oak', { lod, bow: .006 }), M(), '#7d7466');
  const env = (t) => R * Math.pow(Math.sin(Math.PI * Math.min(1, .1 + t * .87)), .6) * (1 - t * .25), rows = lod ? 12 : 30, per = lod ? 3 : 5;
  for (let k = 0; k < rows; k++) { const t = (k + .4) / rows, y = H * (.1 + t * .89), r = env(t) * (.85 + rand() * .35); for (let j = 0; j < per; j++) { const a = j / per * 6.283 + k * 1.3 + rand() * .6, d = r * (.35 + .6 * rand()); spots.push({ p: new THREE.Vector3(Math.cos(a) * d, y + rand() * .5, Math.sin(a) * d), s: (lod ? 1.15 : .72) * (.75 + .5 * rand()) * (.65 + .4 * r / R), up: t, out: d / R }); } }
  return { wood: b.build(), leaves: clumps(spots, new THREE.Vector3(0, H * .52, 0), R, H * .5, greens, rand), trunk: null };
}
/** Black and maritime pine: a plated trunk, bare to past the middle, stubs of old limbs, then a few rising limbs that carry flat plates of needles, open between them. v: grown · leaning · young (leaf nearly to the ground) · broad and flat. */
export function pino(v, lod) {
  const rand = randomSequence(9951 + v * 41), b = new Builder(), k = v % 4, H = [19, 17, 9, 15][k], R = [4.2, 4.8, 2.3, 5.4][k], from = [.52, .5, .16, .56][k], lean = [.03, .13, .02, .06][k], az = rand() * 6.283, greens = ['#3c5634', '#46623a', '#34492e', '#526e42'], spots = [];
  const at = (t) => new THREE.Vector3(Math.cos(az) * lean * H * t * t, H * t, Math.sin(az) * lean * H * t * t), limb = (p, q, r0, r1, seg, col, st = null) => { if (st) { const pc = limbPiece(p, q, r0, r1, seg, st); b.add(pc.geometry, pc.matrix, col); return; } const d = q.clone().sub(p), L = d.length(); b.add(cyl(r1, r0, L, seg), new THREE.Matrix4().compose(p, new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()), new THREE.Vector3(1, 1, 1)), col); };
  b.as(barkKind('pine')); const rT = H * .019, N = lod ? 4 : 7; for (let i = 0; i < N; i++) limb(at(i / N * .96), at((i + 1) / N * .96), rT * (1 - i / N * .78), rT * (1 - (i + 1) / N * .78), lod === 2 ? 4 : lod ? 6 : 9, i / N > .5 ? '#9a6446' : '#6b5344', i ? null : { style: 'pine', lod, grounded: true });
  if (!lod && k !== 2) for (let i = 0; i < 7; i++) { const t = .2 + rand() * (from - .2), a = rand() * 6.283, p = at(t); limb(p, new THREE.Vector3(p.x + Math.cos(a) * (.5 + rand()), p.y + .1, p.z + Math.sin(a) * (.5 + rand())), .05, .015, 3, '#7d7064'); }
  const n = lod === 2 ? 5 : k === 2 ? 14 : 11;
  for (let i = 0; i < n; i++) {
    const t = from + (1 - from) * (i + .3) / n, u = (t - from) / (1 - from), a = i * 2.39996 + rand() * .7, p = at(t * .97), reach = R * Math.pow(Math.sin(Math.PI * Math.min(1, .25 + u * .72)), .7) * (.65 + .5 * rand()), q = new THREE.Vector3(p.x + Math.cos(a) * reach, p.y + reach * (.28 + .2 * rand()), p.z + Math.sin(a) * reach);
    if (lod < 2) limb(p, q, rT * .34 * (1 - u * .5), .03, lod ? 3 : 5, '#8a5c42');
    const m = lod === 2 ? 1 : lod ? 3 : 6; for (let j = 0; j < m; j++) { const f = m === 1 ? .8 : .42 + .62 * j / (m - 1), w = reach * .24 * rand(), b2 = rand() * 6.283; spots.push({ p: new THREE.Vector3(p.x + (q.x - p.x) * f + Math.cos(b2) * w, p.y + (q.y - p.y) * f + .25 + rand() * .3, p.z + (q.z - p.z) * f + Math.sin(b2) * w), s: (lod === 2 ? 2.3 : lod ? 1.55 : 1.12) * (R / 4.6) ** .5 * (.8 + .4 * rand()), up: u, out: f }); }
  }
  const top = at(.98); for (let j = 0; j < (lod ? 2 : 5); j++) spots.push({ p: new THREE.Vector3(top.x + (rand() - .5) * 1.4, top.y - rand() * 1.2, top.z + (rand() - .5) * 1.4), s: lod ? 1.5 : 1, up: 1, out: .8 });
  if (lod === 2) { b.as(LEAF); for (const s of spots) b.add(blob(0), M(s.p.x, s.p.y, s.p.z, s.s, s.s * .5, s.s, rand() * 6), greens[Math.floor(rand() * 4)]); return b.build(); }
  return { wood: b.build(), leaves: clumps(spots, at(.5 + from / 2), R, H * (1 - from) * .55, greens, rand, .62), trunk: null };
}

/** The species table the grown-tree kit takes (upstate-trees.js { italia: true }); `want(name)`: only the ones asked for. */
export function makeItaliaForms(want = () => true, fine = false) {
  const out = {}, three = (f, v) => [0, 1, 2].map((lod) => f(v, lod));
  if (want('cipresso')) out.cipresso = { h: 14, r: 1.2, variants: [0, 1].map((v) => three(cipresso, v)), turn: [0, 0] };
  if (want('pinodom')) out.pinodom = { h: 17, r: 6, variants: [0, 1].map((v) => three(pinodom, v)), turn: [0, 0] };
  if (want('peuplier')) out.peuplier = { h: 22, r: 1.8, variants: (fine ? [0, 1, 2, 3] : [0, 1]).map((v) => three(fine ? peuplierLeaf : peuplier, v)), turn: fine ? [0, 0, 0, 0] : [0, 0] };
  if (want('pino')) out.pino = { h: 18, r: 4.4, variants: [0, 1, 2, 3].map((v) => three(pino, v)), turn: [0, 0, 0, 0] };
  if (want('saule')) out.saule = { h: 5, r: 1.6, variants: [0, 1].map((v) => three(saule, v)), turn: [0, 0] };
  return out;
}
