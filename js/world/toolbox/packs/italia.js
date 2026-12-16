// Regional pack "italia" (first used by the Italy slice: Cipressa e Poggio, Siena, Ghisallo; see ./meta.js). The
// Mediterranean belt: silver olives, Italian cypresses, umbrella pines, holm oak and downy oak, sweet chestnut on the hills
// above Como, date palms along the Riviera; macchia, rosemary, agave, oleander and prickly broom; dry grass, poppies,
// daisies, mimosa; pale limestone and tufa. The Dolomites' own plants are the "alps" pack's. [italy, 15 Dec 2026]
// The broadleaf trees here are light stand-ins: a scene draws them as the grown species of vegetation/upstate-trees.js
// ({ italia: true }) through its suite.trees map.
import { randomSequence } from '../core/random.js';
import { PACK_META } from './meta.js';
import { Builder, M, cyl, cone, blob, withSmooth } from '../core/model-builder.js';
import { MOUNTAIN_BUILDERS as B, SURFACE } from './northern-rockies.js';
import { palm } from '../vegetation/andes-forms.js';
import { cipresso, pinodom } from '../vegetation/italia-forms.js';

const { BARK } = SURFACE;

export function broadleaf(seed, o, lod) {
  const rand = randomSequence(seed), b = new Builder(), { H, R } = o;
  b.as(BARK).add(cyl(o.trunkR * .5, o.trunkR, H * o.fork, lod ? 4 : 6), M(), o.trunk).as(0);
  for (let k = 0, n = lod === 2 ? 2 : lod ? 3 : 5; k < n; k++) {
    const a = k * 2.4 + rand(), d = k ? R * .45 : 0;
    b.add(blob(lod ? 0 : 1), M(Math.cos(a) * d, H * (o.fork + (1 - o.fork) * .5), Math.sin(a) * d, R * .62, H * (1 - o.fork) * .42, R * .62), o.colors[k % o.colors.length], .12, rand);
  }
  return b.build();
}
const BROAD = {
  olivo: { H: 5.5, R: 3, fork: .28, trunkR: .3, trunk: '#6f6557', colors: ['#8a9778', '#96a284'] },
  leccio: { H: 11, R: 5, fork: .3, trunkR: .34, trunk: '#4c443b', colors: ['#34502f', '#3c5a35'] },
  roverella: { H: 13, R: 5.5, fork: .34, trunkR: .36, trunk: '#5e5348', colors: ['#5d7b41', '#688648'] },
  castagno: { H: 19, R: 7.5, fork: .32, trunkR: .55, trunk: '#5c5147', colors: ['#54783a', '#5f8440'] },
  mimosa: { H: 6, R: 3, fork: .3, trunkR: .14, trunk: '#6f6a5f', colors: ['#f0cf3a', '#8a9a5a'] },
};

export function spikes(seed, n, h, w, cols, spread = .9) {
  // a rosette of stiff blades (agave; dwarfed, the dry grasses)
  const rand = randomSequence(seed), b = new Builder();
  for (let k = 0; k < n; k++) { const a = k * 2.4 + rand() * .3, t = .15 + (k / n) * spread; b.add(cone(w, h * (.75 + rand() * .4), 3), M(0, .03, 0, 1, 1, .5, a, 0, t), cols[k % cols.length], .08, rand); }
  return b.build();
}
export function mound(seed, n, r, h, cols, bloom = null) {
  // macchia, rosemary, oleander: a dense dome of small leafy masses, flowers dotted over it
  const rand = randomSequence(seed), b = new Builder();
  for (let k = 0; k < n; k++) { const a = k * 2.4, d = r * Math.sqrt(k / n) * .75; b.add(blob(0), M(Math.cos(a) * d, h * (.62 - k / n * .28), Math.sin(a) * d, r * .42, h * .4, r * .42, rand() * 6), cols[k % cols.length], .14, rand); }
  if (bloom) for (let k = 0; k < n * 2; k++) { const a = rand() * 6.28, d = rand() * r * .85, y = h * (.98 - d / r * .42); b.add(blob(0), M(Math.cos(a) * d, y, Math.sin(a) * d, .07, .06, .07), bloom[k % bloom.length]); }
  return b.build();
}
export function grass(seed, tall, cols) {
  const rand = randomSequence(seed), b = new Builder();
  for (let k = 0; k < 13; k++) b.add(cone(.03, tall * (.65 + rand() * .55), 3), M((rand() - .5) * .34, 0, (rand() - .5) * .34, 1, 1, 1, rand() * 6.28, 0, .08 + rand() * .32), cols[k % cols.length], .12, rand);
  return b.build();
}
export function flower(seed, n, h, stem, petals, size) {
  const rand = randomSequence(seed), b = new Builder();
  for (let k = 0; k < n; k++) {
    const a = rand() * 6.28, d = rand() * .28, hh = h * (.7 + rand() * .5);
    b.add(cyl(.005, .009, hh, 3), M(Math.cos(a) * d, 0, Math.sin(a) * d), stem);
    b.add(blob(0), M(Math.cos(a) * d, hh, Math.sin(a) * d, size, size * .6, size), petals[k % petals.length]);
  }
  return b.build();
}
export function boulder(seed, s, color) {
  const rand = randomSequence(seed), b = new Builder();
  b.add(blob(1), M(0, s * .3, 0, s, s * .62, s * (.8 + rand() * .3), rand() * 6), color, .18, rand);
  return b.build();
}

function build() {
  const geos = {}, tree = (name, make) => { for (const lod of [0, 1, 2]) geos[`${name}${['', '-lod', '-far'][lod]}`] = make(lod); };
  const V = PACK_META.italia.variants;
  Object.entries(BROAD).forEach(([name, o], s) => { for (let v = 0; v < V[name]; v++) tree(`${name}${v}`, (l) => broadleaf(12100 + s * 31 + v, o, l)); });
  for (let v = 0; v < V.cipresso; v++) tree(`cipresso${v}`, (l) => cipresso(v, l));
  for (let v = 0; v < V.pinodom; v++) tree(`pinodom${v}`, (l) => pinodom(v, l));
  tree('palmizio0', (l) => palm(1, l));
  return Object.assign(geos, {
    macchia: mound(12301, 11, 1.1, 1.3, ['#3d5631', '#4a6238', '#34492b', '#566b3e']),
    rosmarino: mound(12302, 9, .7, .8, ['#5f7560', '#6b8069', '#536a55'], ['#8f9fd0']),
    oleandro: mound(12303, 12, 1.1, 2.2, ['#4b6b3f', '#587848', '#426038'], ['#d8689a', '#f0e9e2', '#c94f7e']),
    ginestra: mound(12304, 10, 1, 1.3, ['#5f7a3c', '#6c8744'], ['#efcf2e', '#e6c020']),
    agave: spikes(12305, 20, 1.1, .1, ['#7f9788', '#8ca394', '#728a7b']),
    erbasecca: grass(12311, .75, ['#c2ad72', '#ccb87e', '#b39d62']), erbaverde: grass(12312, .5, ['#7d9148', '#8a9d50', '#6f8440']), pratino: grass(12313, .26, ['#7f9450', '#8ca058']),
    papavero: flower(12321, 9, .42, '#6f8a48', ['#d5341f', '#e0452a', '#c62a1a'], .065), margherita: flower(12322, 11, .34, '#6f8a48', ['#f5f3ea', '#f5f3ea', '#f0d23c'], .05),
    malva: flower(12323, 9, .5, '#6b8446', ['#a96bb2', '#b97cc0'], .055), tarassaco: flower(12324, 10, .24, '#6f8a48', ['#f0c92c', '#e8bc22'], .05),
    tufo0: boulder(12331, .9, '#b9a988'), tufo1: boulder(12332, 1.5, '#c4b697'),
    itronco0: B.log(0), itronco1: B.log(1), iceppo: B.stump(1), iramo: B.deadBranch(1),
  });
}

export function makeItaliaPack(opts = {}) { return withSmooth(opts.smooth, build); }
