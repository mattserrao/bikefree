// Light stand-ins for the new regions' trees (22 Dec 2026), one small pack a region: sonora (Arizona), annam (Vietnam), savanna (East Africa), grove (California's
// biggest redwoods), mata (southern Brazil), isles (Britain and Iceland). Ground plants come from the packs a scene lists beside it. The engine draws these trees
// itself, by the same names (js/engine/more-trees.js); Classic, which phones use, draws these.
import { PACK_META } from './meta.js';
import { withSmooth } from '../core/model-builder.js';
import { broadleaf, spikes, mound } from './italia.js';
import { MOUNTAIN_BUILDERS as MB } from './northern-rockies.js';

const round = (o) => (s, v, l) => broadleaf(s, { ...o, H: o.H * (1 + v * .12) }, l), fir = (o) => (s, v, l) => MB.conifer(s, { seg: 7, layers: 10, droop: .2, jag: .36, crown: .05, top: 'leader', ...o, H: o.H * (1 + v * .12) }, l);
const FORM = {
  saguaro: (s, v) => spikes(s, 7, 6.5 + v, .34, ['#6f8a52', '#7c965c'], .16), ocotillo: (s, v) => spikes(s, 18, 3.8 + v * .5, .06, ['#7a7a4a', '#8a6a48'], .5), paloverde: round({ H: 5.5, R: 3, fork: .3, trunkR: .14, trunk: '#8d9c45', colors: ['#a4ad4c', '#b2b858'] }),
  areca: round({ H: 11, R: 1.7, fork: .82, trunkR: .11, trunk: '#9a9284', colors: ['#5f8a3a', '#6b9644'] }),
  umbrellathorn: round({ H: 8, R: 5.4, fork: .62, trunkR: .26, trunk: '#6e6052', colors: ['#6f8240', '#7c8e48'] }), fevertree: round({ H: 14, R: 5.6, fork: .5, trunkR: .3, trunk: '#b4b862', colors: ['#7f9a44', '#8ca64e'] }), euphorbia: round({ H: 7.5, R: 2.8, fork: .4, trunkR: .26, trunk: '#6e6a52', colors: ['#5f7f48', '#6a8a50'] }),
  giantredwood: fir({ H: 58, R: 6.2, colors: ['#3a5a34', '#44663c', '#4d7044'], trunk: '#7a4c38', trunkBase: 2.2, crown: .3 }),
  araucaria: round({ H: 22, R: 5.2, fork: .8, trunkR: .4, trunk: '#6e6458', colors: ['#2f5232', '#385c3a'] }),
  rowan: round({ H: 7.5, R: 2.6, fork: .34, trunkR: .13, trunk: '#8a8478', colors: ['#6a8a42', '#78964a'] }), hawthorn: round({ H: 4.8, R: 2.5, fork: .26, trunkR: .15, trunk: '#6e665a', colors: ['#55753a', '#628244'] }), dwarfbirch: (s, v) => mound(s, 10, 1.0 + v * .2, 1.3, ['#6f8a42', '#7d964a', '#5f7a3a']),
};
const PACKS = { sonora: 27000, annam: 27200, savanna: 27400, grove: 27600, mata: 27800, isles: 28000 };
const make = (id) => (opts = {}) => withSmooth(opts.smooth, () => {
  const g = {}; Object.entries(PACK_META[id].variants).forEach(([n, k], i) => { for (let v = 0; v < k; v++) for (const l of [0, 1, 2]) g[`${n}${v}${['', '-lod', '-far'][l]}`] = FORM[n](PACKS[id] + i * 20 + v, v, l); }); return g;
});
export const NEW_LAND_PACKS = Object.fromEntries(Object.keys(PACKS).map((id) => [id, make(id)]));
