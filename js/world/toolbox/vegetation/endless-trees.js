// Toolbox vegetation: the endless map's tree kit — CNY's and SKAN's upstate kit (upstate-trees.js: the defaults) with
// the other biomes' species added the same way (grown with the northern-rockies pack's conifer builder, three detail
// levels each), so one tree engine draws every biome:
//   alpine   subalpine fir, Engelmann spruce, larch (gold)      arctic   black spruce (thin, ragged), tamarack
//   coast    Monterey cypress (flat, wind-shorn), shore pine     desert   pinyon pine, one-seed juniper
// and the understory: krummholz, juniper mats, sagebrush, yucca, cholla, boulders, talus.
import { Builder, M, blob, cone, cyl, withSmooth } from '../core/model-builder.js';
import { randomSequence } from '../core/random.js';
import { MOUNTAIN_BUILDERS as MB } from '../packs/northern-rockies.js';
import { makeUpstateTrees, growConifer } from './upstate-trees.js';

// [tree-growth 8 Dec] every species here grown as the rest are (upstate-trees.js growConifer → tree-growth.js): a crown
// envelope colonized by limbs, needle / scale-leaf / tuft cards where the light reaches
const LOD3 = (fn) => [0, 1, 2].map((lod) => fn(lod));
const G = (seed, c) => LOD3((lod) => growConifer(seed, c, lod));
const EXTRA = {
  fir: { h: 16, r: 1.5, make: (v) => G(7101 + v, { H: 14 + v * 3, R: 1.4 + v * .15, shape: 'narrowcone', base: .03, trunkR: .13, trunk: '#4d4036', leaf: 'needle', sag: .05, colors: ['#25412f', '#2c4936', '#33523d'] }) },
  alpspruce: { h: 26, r: 2.7, make: (v) => G(7201 + v, { H: 24 + v * 4, R: 2.6 + v * .25, shape: 'narrowcone', base: .07, trunkR: .2, trunk: '#5a4434', leaf: 'needle', sag: .35, colors: ['#2c4a3d', '#345445', '#3b5b4a'] }) },
  larch: { h: 24, r: 2.6, make: (v) => G(7301 + v, { H: 22 + v * 3, R: 2.6, shape: 'cone', base: .15, trunkR: .2, trunk: '#8a5434', leaf: 'tuft', leafSize: 1.5, whorls: { side: 1, sideK: .4 }, sag: .08, colors: ['#d2a53a', '#ddb54a', '#c3922e'] }) },
  // ([alp trees] European larch in summer: the same open, airy crown, light green — Alpe d'Huez's midsummer)
  summerlarch: { h: 24, r: 2.6, make: (v) => G(7351 + v, { H: 22 + v * 3, R: 2.6, shape: 'cone', base: .15, trunkR: .2, trunk: '#8a5434', leaf: 'tuft', leafSize: 1.5, whorls: { side: 1, sideK: .4 }, sag: .08, colors: ['#7c9a4c', '#87a556', '#718f45'] }) },
  blackspruce: { h: 9, r: 1, make: (v) => G(7401 + v, { H: 7 + v * 2.5, R: .9 + v * .1, shape: 'narrowcone', base: .04, trunkR: .07, trunk: '#3e352d', leaf: 'needle', gnarl: .5, sag: .2, colors: ['#1f3529', '#26402f', '#2c4634'] }) },
  tamarack: { h: 12, r: 1.6, make: (v) => G(7501 + v, { H: 10 + v * 2, R: 1.6, shape: 'cone', base: .12, trunkR: .1, trunk: '#6e4a32', leaf: 'tuft', leafSize: 1.5, whorls: { side: 1, sideK: .4 }, colors: ['#c9a440', '#d6b250', '#b88e34'] }) },
  // Monterey cypress: a short leaning trunk, flat wind-shorn tiers of dark scale-leaf fans spreading to the lee
  cypress: { h: 14, r: 5.5, make: (v) => G(7601 + v, { H: 12 + v * 3, R: 5.2, shape: 'flattop', base: .35, leaderK: false, trunkR: .24, trunk: '#5a4535', bark: 1, leaf: 'scale', leafSize: 1.2, gnarl: .55, lop: .55, lopA: .4, sag: 0, up: .02, colors: ['#24402d', '#2b4a33', '#1f3a29'] }) },
  shorepine: { h: 12, r: 2.6, make: (v) => G(7701 + v, { H: 10 + v * 2, R: 2.4, shape: 'round', base: .25, leaderK: .75, trunkR: .15, trunk: '#5b4232', leaf: 'pine', gnarl: .5, lop: .35, lopA: v * 2, colors: ['#33502f', '#3d5a35', '#2e4a2b'] }) },
  pinyon: { h: 7, r: 2.4, make: (v) => G(7801 + v, { H: 6 + v * 1.5, R: 2.3, shape: 'round', base: .18, leaderK: false, trunkR: .13, trunk: '#6a5240', bark: 1, leaf: 'pine', leafSize: .8, gnarl: .55, colors: ['#4a5f3c', '#536a43', '#425635'] }) },
  juniperTree: { h: 5, r: 2, make: (v) => G(7901 + v, { H: 4.5 + v, R: 1.9, shape: 'round', base: .06, stems: 2, leaderK: false, trunkR: .1, trunk: '#7a6450', bark: 1, leaf: 'scale', gnarl: .7, colors: ['#5d735a', '#687e62', '#536850'] }) },
};
const tiers = (variants) => variants.map((t) => t.map((g, k) => (k < 2 && g.isBufferGeometry ? { wood: g, leaves: null } : g)));

function sage(seed) {
  const rand = randomSequence(seed), b = new Builder();
  for (let k = 0; k < 7; k++) b.add(blob(0), M((rand() - .5) * 1.1, .3 + rand() * .2, (rand() - .5) * 1.1, .45 + rand() * .2, .3 + rand() * .15, .45 + rand() * .2), ['#8c9a7c', '#97a487', '#7f8e72'][k % 3], .12, rand);
  return b.build();
}
function yucca(seed) {
  const rand = randomSequence(seed), b = new Builder();
  for (let k = 0; k < 22; k++) { const a = k * 2.4 + rand(), t = .5 + rand() * .7; b.add(cone(.05, .9, 3), M(0, .1, 0, 1, 1, 1, a, 0, t), ['#6e8a4a', '#7c9655'][k % 2], .1, rand); }
  b.add(cyl(.02, .03, 2.2, 3), M(0, 0, 0), '#9a8a5a'); b.add(blob(0), M(0, 2.3, 0, .14, .45, .14), '#efe6c4');
  return b.build();
}
function cholla(seed) {
  const rand = randomSequence(seed), b = new Builder();
  b.add(cyl(.09, .11, 1.1, 5), M(), '#7f9058');
  for (let k = 0; k < 5; k++) { const a = rand() * 6.28; b.add(cyl(.06, .08, .6, 4), M(Math.cos(a) * .08, .6 + rand() * .4, Math.sin(a) * .08, 1, 1, 1, a, 0, .8), '#899a60', .1, rand); }
  return b.build();
}
function boulder(seed, s, color) {
  const rand = randomSequence(seed), b = new Builder();
  b.add(blob(1), M(0, s * .35, 0, s, s * .7, s * (.8 + rand() * .3), rand() * 6), color, .2, rand);
  return b.build();
}

/** The endless map's kit: { species, understory } for the tree engine. */
export function makeEndlessTrees(opts = {}) {
  // ([alp trees] opts.summer: green shrubs; opts.only: the species a map plants — a scene's suite.trees swap grows those,
  //  not all ~30: that was ~45 MB of Alpe d'Huez's heap)
  const kit = makeUpstateTrees(opts);
  withSmooth(true, () => {
    for (const [name, o] of Object.entries(EXTRA)) if (!opts.only || opts.only.has(name)) kit.species[name] = { h: o.h, r: o.r, variants: tiers([0, 1].map((v) => o.make(v))), turn: [0, 0] };
    Object.assign(kit.understory, {
      krummholz: MB.krummholz(0), juniper: MB.juniper(), talus: MB.talus(0), talus2: MB.talus(1),
      sage: sage(8101), sage2: sage(8102), yucca: yucca(8201), cholla: cholla(8301),
      redrock: boulder(8401, 1.4, '#a5583a'), redrock2: boulder(8402, 2.2, '#b5684a'),
      greyrock: boulder(8501, 1.2, '#8a8a84'), snowrock: boulder(8601, 1.1, '#9da3a8'),
    });
  });
  return kit;
}
