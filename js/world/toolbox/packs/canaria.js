// Regional pack "canaria" (first used by teide; see ./meta.js). The Canary Islands: Canary pine above, dragon tree and cardón below; tabaiba, white and
// yellow broom, tower of jewels; lava stones. Light stand-ins: the engine draws the trees itself, by name (js/engine/more-trees.js). [new regions, 22 Dec 2026]
import { PACK_META } from './meta.js';
import { withSmooth } from '../core/model-builder.js';
import { broadleaf, mound, grass, flower, boulder, spikes } from './italia.js';
import { MOUNTAIN_BUILDERS as MB } from './northern-rockies.js';

function build() {
  const geos = {}, tree = (name, make) => { for (const lod of [0, 1, 2]) geos[`${name}${['', '-lod', '-far'][lod]}`] = make(lod); }, V = PACK_META.canaria.variants, S = 26000;
  for (let v = 0; v < V.pinocanario; v++) tree(`pinocanario${v}`, (l) => MB.conifer(S + v, { H: 22 * (1 + v * .14), R: 3.2, colors: ['#4c6b38', '#557641', '#5f8049'], trunk: '#7a4a34', trunkBase: .4, droop: .1, jag: .45, seg: 7, layers: 9, crown: .26, top: 'leader' }, l));
  for (let v = 0; v < V.drago; v++) tree(`drago${v}`, (l) => broadleaf(S + 40 + v, { H: 7.5, R: 3.6, fork: .5, trunkR: .5, trunk: '#9a9286', colors: ['#5f7f5a', '#6b8a62'] }, l));
  for (let v = 0; v < V.cardonero; v++) tree(`cardonero${v}`, () => spikes(S + 60 + v, 26, 2.1, .13, ['#6a8a4c', '#7a9a58'], .5));
  return Object.assign(geos, {
    tabaiba: mound(S + 1, 12, .8, .9, ['#8fa05c', '#9aab66', '#7f8f4e']), retama: mound(S + 2, 13, 1.2, 1.3, ['#7f8a5c', '#8a9566', '#6f7a4e']), codeso: mound(S + 3, 12, .9, .8, ['#8a8a3e', '#a89c3a', '#777a3a']),
    aulaga: grass(S + 11, .45, ['#a89c62', '#b5a86c', '#968a54']), cerrillo: grass(S + 12, .6, ['#b8a86a', '#c4b478', '#a4955a']),
    tajinaste: flower(S + 21, 9, 1.7, '#7f8a6a', ['#b8343a', '#c8484a'], .16), margaritaC: flower(S + 22, 14, .4, '#7f9250', ['#f6f3e8', '#efc83a'], .05),
    malpais0: boulder(S + 31, .8, '#3a3431'), malpais1: boulder(S + 32, 1.6, '#4a3a34'),
  });
}
export function makeCanariaPack(opts = {}) { return withSmooth(opts.smooth, build); }
