// Toolbox vegetation: new kinds that show off the shared trunk kit (trunks v2; owner, 20 Dec 2026: "available for use"
// in the toolbox, not in the active routes). Each is a kind a region's real roadsides have and its pack didn't: the
// character trees where a trunk is the point of the tree. Always built on trunks v2 (whatever the scene's switch), and
// only when a scene names one (its suite.trees / tree mix through `only`) or while a kit is built with trunks v2 on.
//
//   name         region                 the tree
//   oakOld       northeast US           an open-grown "wolf" white oak: a huge flared bole, heavy low limbs spreading near level
//   olivoAntico  Italy, Greece, Spain,  an ancient olive: a short, twisted, fluted trunk (two stems grown into one), a low
//                Morocco                broad crown of silver-green
//   ceiba        Andes / Colombia       the kapok (ceiba): a straight grey column on tall plank buttresses, a high flat
//                                       crown on near-level limbs (the plaza and pasture giant)
//   ghostgum     Australia              the ghost gum: a chalk-white, crooked trunk and limbs, a thin drooping crown
//   lenga        Patagonia              lenga (Nothofagus pumilio): crooked, leaning, two-stemmed, flagged by the west wind
//   kauri        New Zealand            a kauri: a massive clean grey column with flaky bark, heavy limbs in a crown on top
//   keyakiOld    Japan                  an old shrine zelkova: a buttressed foot and a vase of steep limbs, mottled bark
//   oldspruce    Alps, Norway           an old forest Norway spruce: a buttressed foot, a bare lower bole hung with dead
//                                       branches and lichen, drooping limbs, a broken top on some
//   cedreAtlas   Morocco                the Atlas cedar: a thick trunk, flat wide tiers, a forked, flat top
//
// The grown kinds use upstate-trees.js grow() (the table is in its format); the conifers the northern-rockies conifer().
const BARK = 1, PLATED = 3;

export const TRUNK_GROWN = {
  oakOld: { leaf: 1.15, H: 22, R: 10, fork: .28, trunkR: .75, trunk: '#5a5046', bark: BARK, bark2: 11, stem: 'oak', flat: true, gnarl: .42, up: .03, sweep: .2,
    levels: [[6, .25, 1.05, .55], [4, .3, .75, .27], [3, .35, .7, .12]], greens: ['#44632f', '#4c6c34', '#3d5a2b'], fall: ['#7f3f22', '#94502a', '#6f3e26'], turn: [0, .4] },
  olivoAntico: { leaf: .62, H: 6.4, R: 4.2, fork: .2, trunkR: .55, trunk: '#6b6152', bark: BARK, bark2: 11, stem: 'gnarled', gnarl: 1, up: -.01, stems: 2, stubs2: 0,
    levels: [[5, .45, .95, .5], [4, .4, .72, .26], [3, .35, .6, .12]], greens: ['#8a9778', '#98a488', '#7d8b6c'], fall: ['#8a9778', '#98a488'], turn: [0, 0] },
  ceiba: { leaf: 1.15, H: 30, R: 13, fork: .62, trunkR: .85, trunk: '#9a978c', bark: BARK, bark2: 12, stem: 'kapok', leader: true, flat: true, gnarl: .28, up: -.03, sweep: 0,
    levels: [[6, .7, 1.4, .5], [4, .3, .7, .24], [3, .35, .6, .11]], greens: ['#4f7a33', '#58823a', '#467030'], fall: ['#4f7a33', '#58823a'], turn: [0, 0] },
  ghostgum: { leaf: .7, H: 14, R: 5.5, fork: .36, trunkR: .3, trunk: '#ece8dc', bark: BARK, bark2: 9, stem: 'gum', gnarl: .9, up: .04, sweep: .7,
    levels: [[4, .4, .8, .45], [3, .4, .7, .26], [3, .35, .7, .12]], greens: ['#6f8a5e', '#7a9468', '#647f55'], fall: ['#6f8a5e', '#7a9468'], turn: [0, 0] },
  lenga: { leaf: .8, H: 11, R: 5, fork: .3, trunkR: .3, trunk: '#6f665b', bark: BARK, bark2: 11, stem: 'gnarled', gnarl: .75, up: .02, stems: 2, lop: .75, lopA: 0,
    levels: [[4, .35, .9, .45], [3, .35, .7, .25], [3, .35, .6, .12]], greens: ['#4f6a38', '#5d7a42', '#43592f'], fall: ['#b84a24', '#c8642c', '#a33e22'], turn: [0, .7] },
  kauri: { leaf: .9, H: 34, R: 9, fork: .6, trunkR: 1.05, trunk: '#8f8d84', bark: BARK, bark2: 9, stem: 'plain', leader: false, gnarl: .32, up: .02, sweep: 0, stubs2: 0,
    levels: [[5, .55, 1.05, .42], [4, .3, .75, .24], [3, .35, .6, .11]], greens: ['#4a5f3a', '#536a41', '#425634'], fall: ['#4a5f3a', '#536a41'], turn: [0, 0] },
  keyakiOld: { leaf: .85, H: 24, R: 9, fork: .16, trunkR: .8, trunk: '#7d776a', bark: BARK, bark2: 9, stem: 'fig', gnarl: .25, up: .12, sweep: .25,
    levels: [[6, .15, .5, .62], [4, .4, .62, .26], [3, .35, .55, .12]], greens: ['#4f7436', '#58803b', '#476b31'], fall: ['#b8742c', '#a45e28', '#c8883a'], turn: [0, .5] },
};
// conifer() options (packs/northern-rockies.js), built with trunks v2
export const TRUNK_CONIFERS = {
  oldspruce: { h: 30, r: 3.4, make: (v) => ({ H: 28 + v * 4, R: 3.2 + v * .3, colors: ['#25412f', '#2d4b37', '#345440'], trunk: '#4d3b2e', trunkBase: .62, trunkTop: .16, trunkH: .55,
    stem: 'cedar', droop: .55, jag: .3, seg: 7, layers: 10, crown: .14, top: v === 1 ? 'broken' : 'leader', stubs: 4, deadTwigs: 5, lichen: true, under: 6, limbTiers: 3, leanDeg: 3 }) },
  cedreAtlas: { h: 22, r: 7, make: (v) => ({ H: 20 + v * 3, R: 6.4 + v * .6, colors: ['#3e5a48', '#46634f', '#365242'], trunk: '#5f5348', bark: PLATED, trunkBase: .75, trunkTop: .3, trunkH: .5,
    stem: 'oak', droop: .02, jag: .55, seg: 8, layers: 5, crown: .3, taper: .42, tierH: .4, top: 'fork', lopsided: true, under: 4, limbTiers: 3, leanDeg: 2 }) },
};
// the gallery's rows (tools/trunk-gallery.html): where each belongs
export const TRUNK_SPECIES_REGIONS = { 'new (trunks v2)': [...Object.keys(TRUNK_GROWN), ...Object.keys(TRUNK_CONIFERS)] };
export const TRUNK_SPECIES_HOME = {
  oakOld: ['northeast'], olivoAntico: ['italy', 'greece', 'spain', 'morocco'], ceiba: ['andes', 'colombia'], ghostgum: ['australia'], lenga: ['patagonia'],
  kauri: ['newzealand'], keyakiOld: ['japan'], oldspruce: ['alps', 'norway'], cedreAtlas: ['morocco'],
};
