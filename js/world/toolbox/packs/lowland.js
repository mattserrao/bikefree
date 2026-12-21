// Regional pack "lowland" (first used by roubaix; see ./meta.js). The Flemish lowland: Pollard willows along the ditches, pedunculate oak and alder; hawthorn hedges, bramble, nettles; pasture and reed; cow parsley, buttercups, poppies; field stones.
// The trees here are light stand-ins: a scene draws them as grown species (vegetation/upstate-trees.js REGION_SPECIES, endless-trees.js EXTRA)
// through its suite.trees map. [toolbox regions, 21 Dec 2026]
import { PACK_META } from './meta.js';
import { withSmooth, Builder, M, blob } from '../core/model-builder.js';
import { randomSequence } from '../core/random.js';
import { broadleaf, mound, grass, flower, boulder, spikes } from './italia.js';
import { bush, tuft } from './kaap.js';
import { ferns } from './aotearoa.js';
import { MOUNTAIN_BUILDERS as MB } from './northern-rockies.js';

const BROAD = {
  knotwilg: { H: 6.5, R: 3.2, fork: 0.55, trunkR: 0.45, trunk: '#6a6052', colors: ['#8aa070', '#94a87a'] },
  eik: { H: 18, R: 7, fork: 0.32, trunkR: 0.5, trunk: '#5a5046', colors: ['#4f7236', '#5a7d3c'] },
  els: { H: 12, R: 3.6, fork: 0.3, trunkR: 0.2, trunk: '#6f6a60', colors: ['#4f723a', '#5a7c40'] },
};
const CONIFERS = {};
const petal = (P, r) => (b, x, y, z, rand) => { b.add(blob(0), M(x, y, z, r, r * .7, r, rand() * 6), P[0], .08, rand); b.add(blob(0), M(x, y + r * .4, z, r * .5, r * .4, r * .5), P[1] || P[0]); };
void petal; void Builder; void randomSequence;

function build() {
  const geos = {}, tree = (name, make) => { for (const lod of [0, 1, 2]) geos[`${name}${['', '-lod', '-far'][lod]}`] = make(lod); }, V = PACK_META['lowland'].variants, S = 25000;
  Object.entries(BROAD).forEach(([name, o], s) => { for (let v = 0; v < V[name]; v++) tree(`${name}${v}`, (l) => broadleaf(S + 500 + s * 31 + v, o, l)); });
  Object.entries(CONIFERS).forEach(([name, o], s) => { for (let v = 0; v < V[name]; v++) tree(`${name}${v}`, (l) => MB.conifer(S + 700 + s * 31 + v, { ...o, H: o.H * (1 + v * .12) }, l)); });
  return Object.assign(geos, {
    meidoorn: mound(S + 1, 13, 1.1, 1.5, ['#4f7236', '#5a7d3c'], ['#f6f2ea', '#f2ece4']), braam: mound(S + 2, 12, .9, .8, ['#3f5a30', '#4a6636', '#36502c']), brandnetel: tuft(S + 3, 26, .4, .7, ['#4f7236', '#5a7d3c', '#466830']),
    weidegras: grass(S + 11, .3, ['#7fa448', '#8cb052', '#729a40']), riet: grass(S + 12, 1.4, ['#8a9a58', '#98a864', '#c2b47a']),
    fluitenkruid: flower(S + 21, 8, .8, '#6f8f4a', ['#f8f6ee', '#f4f2e8'], .09), boterbloem: flower(S + 22, 14, .36, '#7a9a4a', ['#f2cf2e', '#ecc624'], .04), klaproos: flower(S + 23, 12, .4, '#7a8c52', ['#d8322a', '#e0463a'], .065),
    veldsteen0: boulder(S + 31, .45, '#8a8478'), veldsteen1: boulder(S + 32, .8, '#7c766a'),
  });
}

export function makeLowlandPack(opts = {}) { return withSmooth(opts.smooth, build); }
