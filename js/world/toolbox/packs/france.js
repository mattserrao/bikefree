// Regional pack "france" (first used by the France row: Roubaix, Mont Ventoux, Paris; see ./meta.js). The planted trees of
// French roads: London planes (mottled trunks, pollarded avenues), limes, horse chestnuts, Lombardy poplars, pollard willows
// along the North's ditches; lavender, thyme; the North's fields: young wheat, beet, oilseed rape; field poppies,
// cornflowers. The Ventoux's oaks, cypresses and garrigue are the "italia" pack's. [france, 15 Dec 2026]
// The trees here are light stand-ins: a scene draws them as the grown species of vegetation/upstate-trees.js
// ({ italia: true }) through its suite.trees map.
import { PACK_META } from './meta.js';
import { withSmooth } from '../core/model-builder.js';
import { broadleaf, spikes, mound, grass, flower } from './italia.js';
import { peuplier, saule } from '../vegetation/italia-forms.js';

const BROAD = {
  platane: { H: 17, R: 6.5, fork: .34, trunkR: .5, trunk: '#a9a38c', colors: ['#6f8f48', '#7c9b52'] },
  tilleul: { H: 13, R: 4.6, fork: .3, trunkR: .34, trunk: '#6a6156', colors: ['#5f8440', '#6c9049'] },
  marronnier: { H: 14, R: 5.6, fork: .26, trunkR: .42, trunk: '#5c5147', colors: ['#436a34', '#4d753b'] },
};

function build() {
  const geos = {}, tree = (name, make) => { for (const lod of [0, 1, 2]) geos[`${name}${['', '-lod', '-far'][lod]}`] = make(lod); };
  const V = PACK_META.france.variants;
  Object.entries(BROAD).forEach(([name, o], s) => { for (let v = 0; v < V[name]; v++) tree(`${name}${v}`, (l) => broadleaf(12500 + s * 31 + v, o, l)); });
  for (let v = 0; v < V.peuplier; v++) tree(`peuplier${v}`, (l) => peuplier(v, l));
  for (let v = 0; v < V.saule; v++) tree(`saule${v}`, (l) => saule(v, l));
  return Object.assign(geos, {
    lavandin: mound(12601, 9, .55, .62, ['#7d8a6a', '#88956f'], ['#7a63a8', '#8871b5', '#937cbc']),
    thym: mound(12602, 8, .42, .28, ['#7f8a68', '#8c9672', '#737e5e'], ['#c9a3c4']),
    haie: mound(12603, 13, 1.3, 1.7, ['#4f7038', '#5c7d42', '#466432', '#688a4a'], ['#f0ece0']),
    ble: grass(12611, .42, ['#6f9a42', '#7ba64a', '#64903c']), bleblond: grass(12612, .85, ['#d6bd74', '#cbb068', '#e0c980']),
    betterave: spikes(12613, 12, .34, .06, ['#5f8a3c', '#6c9846', '#547d35'], 1.1),
    colza: flower(12614, 13, .95, '#7a9a48', ['#efd42e', '#e8ca22', '#f4de4a'], .085),
    coquelicot: flower(12615, 9, .45, '#6f8a48', ['#d5341f', '#e0452a'], .065), bleuet: flower(12616, 9, .42, '#6f8a48', ['#4f6fc0', '#5c7ccc'], .05),
  });
}

export function makeFrancePack(opts = {}) { return withSmooth(opts.smooth, build); }
