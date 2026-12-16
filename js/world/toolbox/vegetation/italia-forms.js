// Toolbox vegetation: the two Italian trees the grown-tree recipe can't make. [italy, 15 Dec 2026]
//   cipresso   the Italian cypress (Cupressus sempervirens 'Stricta'): a dense, dark, flame-shaped column, 12–18 m tall
//              and about 2 m across — the rows and pairs on Tuscany's ridges, the churchyards and drives of Como and Liguria
//   pinodom    the umbrella pine (Pinus pinea): a bare, rust-plated trunk, a few limbs spreading like an umbrella's ribs,
//              a wide flat-bottomed crown of dense clumps
// Three levels of detail each (lod 0 near, 1 mid, 2 far), metres, Y up; surface kinds are the tree material's (0 foliage, 1 bark).
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';
import { Builder, M, cyl, cone, blob } from '../core/model-builder.js';

const LEAF = 0, BARK = 1;

export function cipresso(v, lod) {
  const rand = randomSequence(9601 + v * 31), b = new Builder(), H = [14, 17, 11][v % 3], R = [1.1, 1.2, 1.25][v % 3];
  const greens = ['#24402b', '#2b4a30', '#1f3826', '#315136'];
  b.as(BARK).add(cyl(.12, .2, H * .12, lod ? 4 : 6), M(), '#6b5848').as(LEAF);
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
  const limb = (p, q, r0, r1, seg) => {
    const d = q.clone().sub(p), L = d.length();
    b.add(cyl(r1, r0, L, seg), new THREE.Matrix4().compose(p, new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()), new THREE.Vector3(1, 1, 1)), '#7d5a44');
  };
  b.as(BARK); limb(new THREE.Vector3(), top, .42, .28, lod ? 5 : 8);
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
  b.as(BARK).add(cyl(.16, .34, H * .3, lod ? 5 : 7), M(), '#7d7466').as(LEAF);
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
  b.as(BARK).add(cyl(.42, .5, h, lod ? 5 : 8), M(), '#6f6656').add(blob(lod ? 0 : 1), M(0, h, 0, .72, .5, .72), '#645b4c', .12, rand).as(LEAF);
  const n = lod === 2 ? 3 : lod ? 9 : 22;
  for (let k = 0; k < n; k++) { const a = k * 2.399, d = lod === 2 ? .5 : .35 + rand() * 1.0; b.add(blob(lod ? 0 : 1), M(Math.cos(a) * d, h + .9 + rand() * 1.7 - d * .3, Math.sin(a) * d, lod === 2 ? 1.3 : .55, lod === 2 ? 1.6 : .95, lod === 2 ? 1.3 : .55, rand() * 6), greens[k % 4], .16, rand); }
  return b.build();
}

/** The species table the grown-tree kit takes (upstate-trees.js { italia: true }); `want(name)`: only the ones asked for. */
export function makeItaliaForms(want = () => true) {
  const out = {}, three = (f, v) => [0, 1, 2].map((lod) => f(v, lod));
  if (want('cipresso')) out.cipresso = { h: 14, r: 1.2, variants: [0, 1].map((v) => three(cipresso, v)), turn: [0, 0] };
  if (want('pinodom')) out.pinodom = { h: 17, r: 6, variants: [0, 1].map((v) => three(pinodom, v)), turn: [0, 0] };
  if (want('peuplier')) out.peuplier = { h: 22, r: 1.8, variants: [0, 1].map((v) => three(peuplier, v)), turn: [0, 0] };
  if (want('saule')) out.saule = { h: 5, r: 1.6, variants: [0, 1].map((v) => three(saule, v)), turn: [0, 0] };
  return out;
}
