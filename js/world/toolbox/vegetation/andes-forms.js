// Toolbox vegetation: the Andean forms the grown-tree recipe can't make (KM 18, Cali's west hills; user, 12 Dec 2026:
// "a high level of polish and accuracy to the route … trees etc. everything to make this a marque route").
// [km18, 12 Dec] Five plants of the Valle del Cauca's slopes, each in three levels of detail like the grown trees
// (lod 0 near, 1 mid, 2 far), low-poly and vertex-coloured, metres, Y up:
//   palm       a tall smooth grey trunk and a shuttlecock of arching pinnate fronds (royal and wine palms on the
//              barrio streets and the fincas' drives)
//   guadua     a clump of giant bamboo culms arching out, feathery sprays up top (Guadua angustifolia in every gully)
//   treefern   a slim dark trunk and a flat rosette of long fronds (Cyathea: the cloud forest from ~1,700 m)
//   guadua     a clump of giant bamboo culms, arching out, feathery tops (Guadua angustifolia along every gully)
//   platano    plantain: a soft trunk of leaf sheaths and a few huge ragged paddle leaves (every finca's yard)
//   yarumo     Cecropia: a pale, ringed trunk forking into a candelabra, umbrellas of big palmate leaves, silver below
// Surface kinds are the tree material's (decorateTreeMaterial): 0 foliage, 1 bark.
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';
import { Builder, M, cyl, blob } from '../core/model-builder.js';

const LEAF = 0, BARK = 1;

/**
 * A frond: a ribbon of `seg` sections along an arc out from the origin (+X), drooping `droop` (0…1) at the tip, `w`
 * wide at the middle, folded into a shallow V along its rib, both faces. Indexed: smooth shading.
 */
function frond(len, w, droop, seg, fold = .25, taper = 1) {
  // (the back face on its own copy of the vertices: one shared set would average its normals to nothing)
  const pos = [], idx = [], per = (seg + 1) * 3;
  for (const back of [0, 1]) for (let i = 0; i <= seg; i++) {
    const t = i / seg, x = len * t, y = len * (.35 * t - droop * t * t) - back * .004;
    const half = w * Math.sin(Math.PI * Math.min(1, t * (1 + (1 - taper)) + .04)) * .5;
    pos.push(x, y, 0, x, y - half * fold, half, x, y - half * fold, -half);
  }
  for (let i = 0; i < seg; i++) {
    const a = i * 3, b = a + 3, A = a + per, B = b + per;
    idx.push(a, b + 1, b, a, a + 1, b + 1, a, b, b + 2, a, b + 2, a + 2);   // the upper face
    idx.push(A, B, B + 1, A, B + 1, A + 1, A, A + 2, B + 2, A, B + 2, B);   // the lower
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(idx); g.computeVertexNormals();
  return g;
}

/** A flat-ish leaf disc: `n` lobes round a centre, cupped down at the rim (Cecropia, plantain). Indexed. */
function lobedDisc(r, n, cup, lobe = .35) {
  const pos = [], idx = [], ring = n * 2, per = ring + 1;
  for (const back of [0, 1]) {
    pos.push(0, -back * .004, 0);
    for (let k = 0; k < ring; k++) {
      const a = k / ring * Math.PI * 2, rr = r * (k % 2 ? 1 - lobe : 1);
      pos.push(Math.cos(a) * rr, -cup * (rr / r) - back * .004, Math.sin(a) * rr);
    }
  }
  for (let k = 0; k < ring; k++) { const a = 1 + k, b = 1 + (k + 1) % ring; idx.push(0, b, a, per, per + a, per + b); }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(idx); g.computeVertexNormals();
  return g;
}

/** Royal / wine palm. v 0: royal (tall, smooth grey, a green crownshaft); v 1: shorter, a fuller crown. */
export function palm(v, lod) {
  const rand = randomSequence(9101 + v * 17), b = new Builder();
  const H = v ? 11 : 17, bulge = v ? 0 : .08;
  b.as(BARK).add(cyl(.2, .28 + bulge, H * .5, lod ? 6 : 9), M(), '#9a9890');
  b.add(cyl(.18, .2, H * .4, lod ? 6 : 9), M(0, H * .5, 0), '#a7a59c');
  if (!v) b.add(cyl(.17, .19, H * .09, lod ? 6 : 8), M(0, H * .9, 0), '#5f7f3a');   // the crownshaft
  b.as(LEAF);
  const top = H * (v ? .92 : .99), n = lod === 2 ? 6 : lod ? 9 : 14, seg = lod === 2 ? 2 : lod ? 4 : 7;
  const greens = ['#4f7a32', '#5a8637', '#46702d', '#6b8f3e'];
  for (let k = 0; k < n; k++) {
    const a = k * 2.399 + rand() * .3, up = k < n * .25 ? -.6 : k > n * .8 ? .35 : -.1 + rand() * .2;
    const len = (v ? 3.6 : 4.2) * (.85 + rand() * .3);
    b.add(frond(len, lod === 2 ? 1.6 : 1.3, .55 + rand() * .2 + (up > 0 ? .25 : 0), seg, .3), M(0, top, 0, 1, 1, 1, a, 0, up), greens[k % greens.length]);
  }
  // a few dead fronds hanging under the crown (near only)
  if (!lod) for (let k = 0; k < 2; k++) b.add(frond(3, .8, 1.1, 4, .2), M(0, top - .3, 0, 1, 1, 1, rand() * 6.28, 0, -1.1), '#8f7a4a');
  return b.build();
}

/** Tree fern: a slim fibrous trunk and a rosette of long, fine fronds, the young ones still curled at the centre. */
export function treefern(v, lod) {
  const rand = randomSequence(9201 + v * 13), b = new Builder();
  const H = v ? 4.5 : 7;
  b.as(BARK).add(cyl(.17, .24, H, lod ? 5 : 7), M(0, 0, 0, 1, 1, 1, 0, (rand() - .5) * .08, (rand() - .5) * .08), '#3d3329');
  if (!lod) b.add(cyl(.26, .2, H * .18, 7), M(0, H * .8, 0), '#5a4a36');   // the old frond bases under the crown
  b.as(LEAF);
  const n = lod === 2 ? 7 : lod ? 10 : 16, seg = lod === 2 ? 2 : lod ? 4 : 6;
  for (let k = 0; k < n; k++) {
    const a = k * 2.399 + rand() * .4, up = .35 + rand() * .4;
    b.add(frond(3.6 + rand() * 1, 1.25, .62 + rand() * .2, seg, .15, .6), M(0, H, 0, 1, 1, 1, a, 0, up), ['#4e7a34', '#57843a', '#466e2f'][k % 3]);
  }
  if (!lod) for (let k = 0; k < 3; k++) b.add(blob(0), M(Math.cos(k * 2.1) * .2, H + .35, Math.sin(k * 2.1) * .2, .14, .2, .14), '#7b8a45');   // fiddleheads
  return b.build();
}

/** Guadua: a clump of giant bamboo, culms arching out from the base, nodes banded, feathery foliage up the top half. */
export function guadua(v, lod) {
  const rand = randomSequence(9301 + v * 19), b = new Builder();
  const n = lod === 2 ? 5 : lod ? 8 : 12, H = v ? 15 : 19;
  for (let k = 0; k < n; k++) {
    const a = k * 2.399 + rand() * .5, lean = .06 + (k / n) * .32 + rand() * .06, h = H * (.7 + rand() * .35);
    const segs = lod ? 3 : 5;
    let p = new THREE.Vector3(Math.cos(a) * .6 * rand(), 0, Math.sin(a) * .6 * rand()), d = new THREE.Vector3(Math.cos(a) * Math.sin(lean), Math.cos(lean), Math.sin(a) * Math.sin(lean));
    for (let s = 0; s < segs; s++) {
      const L = h / segs, r = .11 * (1 - s / segs * .55);
      const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d);
      b.as(BARK).add(cyl(r * .92, r, L, lod ? 4 : 6), new THREE.Matrix4().compose(p.clone(), q, new THREE.Vector3(1, 1, 1)), s % 2 ? '#7d8a3c' : '#6f7d35');
      p = p.clone().addScaledVector(d, L);
      d.lerp(new THREE.Vector3(Math.cos(a), 0, Math.sin(a)), .14 + s * .05).normalize();   // arching over
      if (s >= segs / 2 - .5) {
        // feathery sprays: narrow drooping fronds off the upper culm, out to its sides
        b.as(LEAF);
        const sprays = lod === 2 ? 1 : lod ? 2 : 4;
        for (let t = 0; t < sprays; t++) {
          const sa = a + (t % 2 ? 1 : -1) * (.9 + rand() * .7);
          b.add(frond(1.8 + rand() * .8, lod === 2 ? 1.1 : .7, .9 + rand() * .3, lod ? 2 : 4, .1, .5), M(p.x, p.y - t * .5, p.z, 1, 1, 1, -sa, 0, -.1 - rand() * .3), ['#7f9a3e', '#8aa446', '#73903a'][(k + t) % 3]);
        }
      }
    }
  }
  return b.build();
}

/** Plantain: a stout pseudostem of sheaths and five to eight paddle leaves, a few split and drooping. */
export function platano(v, lod) {
  const rand = randomSequence(9401 + v * 23), b = new Builder();
  const H = v ? 2.2 : 2.8;
  b.as(BARK).add(cyl(.14, .2, H, lod ? 5 : 7), M(), '#7f8a4c');
  b.as(LEAF);
  const n = lod === 2 ? 4 : lod ? 6 : 8, seg = lod ? 3 : 5;
  for (let k = 0; k < n; k++) {
    const a = k * 2.399 + rand() * .3, up = .75 - rand() * .4 - (k < 2 ? .6 : 0);
    const col = k < 2 && !lod ? '#9a9450' : ['#5f8f3a', '#6a9a40', '#558534'][k % 3];   // the old leaves yellowing
    b.add(frond(2.6 + rand() * .6, .95, .32 + rand() * .2, seg, .08, .3), M(0, H - .1, 0, 1, 1, 1, a, 0, up), col);
  }
  if (!lod && v === 0) b.add(blob(0), M(.25, H - .9, 0, .16, .34, .16), '#6d3a4a');   // the purple flower bud
  return b.build();
}

/** Yarumo (Cecropia): a pale, ringed trunk, a few steep limbs (a candelabra), each ending in an umbrella of lobed leaves. */
export function yarumo(v, lod) {
  const rand = randomSequence(9501 + v * 29), b = new Builder();
  const H = v ? 12 : 16;
  b.as(BARK).add(cyl(.14, .22, H * .62, lod ? 5 : 7), M(), '#b9b6aa');
  const limbs = lod === 2 ? 3 : v ? 4 : 5;
  for (let k = 0; k < limbs; k++) {
    const a = k * 2.399 + rand() * .4, tilt = .35 + rand() * .3, len = H * (.3 + rand() * .12);
    const base = new THREE.Vector3(0, H * (.56 + rand() * .06), 0);
    const d = new THREE.Vector3(Math.cos(a) * Math.sin(tilt), Math.cos(tilt), Math.sin(a) * Math.sin(tilt));
    const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d);
    b.as(BARK).add(cyl(.06, .1, len, lod ? 4 : 5), new THREE.Matrix4().compose(base, q, new THREE.Vector3(1, 1, 1)), '#b3b0a4');
    const tip = base.clone().addScaledVector(d, len);
    b.as(LEAF);
    const leaves = lod === 2 ? 1 : lod ? 2 : 4;
    for (let l = 0; l < leaves; l++) {
      const silver = l % 2 === 1;   // the silver undersides, turned up by the wind
      b.add(lobedDisc(1.1 + rand() * .3, 8, .35), M(tip.x + (rand() - .5) * .6, tip.y + .1 + l * .12, tip.z + (rand() - .5) * .6, 1, 1, 1, rand() * 6.28, (rand() - .5) * .4, (rand() - .5) * .4), silver ? '#b7c2ad' : ['#5d7a44', '#6a8649'][l % 2]);
    }
  }
  return b.build();
}

/** The kit's entries: { name: { h, r, variants: [[lod0, lod1, lod2], …] } }, for the tree engine. */
export function makeAndesForms(want = () => true) {
  const out = {};
  const add = (name, h, r, make, n = 2) => { if (want(name)) out[name] = { h, r, variants: Array.from({ length: n }, (_, v) => [0, 1, 2].map((lod) => make(v, lod))), turn: Array(n).fill(0) }; };
  add('palm', 17, 4.5, palm);
  add('treefern', 7, 3, treefern);
  add('platano', 4.5, 2.8, platano);
  add('guadua', 19, 6, guadua);
  add('yarumo', 16, 5, yarumo);
  return out;
}
