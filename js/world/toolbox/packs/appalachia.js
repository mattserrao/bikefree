// Regional pack "appalachia" (first used by pittsburgh; see ./meta.js). The Allegheny Plateau: Tulip poplar, sycamore along the rivers, red oak, sugar maple, black walnut, redbud, eastern hemlock in the hollows; rosebay rhododendron, mountain laurel, sumac, spicebush; lawn and old field; Queen Anne's lace, chicory, goldenrod; sandstone and shale.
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
  tulip: { H: 30, R: 5.5, fork: 0.6, trunkR: 0.55, trunk: '#6b6459', colors: ['#5f8a3c', '#6a9444'] },
  sycamore: { H: 24, R: 8, fork: 0.35, trunkR: 0.55, trunk: '#d8d2c2', colors: ['#6a8a42', '#74944a'] },
  aoak: { H: 20, R: 7, fork: 0.34, trunkR: 0.5, trunk: '#4f4740', colors: ['#4f7236', '#5a7d3c'] },
  amaple: { H: 20, R: 6.5, fork: 0.34, trunkR: 0.45, trunk: '#5e5145', colors: ['#5f8a3c', '#6a9444'] },
  awalnut: { H: 20, R: 7, fork: 0.4, trunkR: 0.48, trunk: '#3e3630', colors: ['#7a9a48', '#86a452'] },
  aredbud: { H: 7, R: 3.5, fork: 0.28, trunkR: 0.16, trunk: '#4f453c', colors: ['#c87aa8', '#d48ab4'] },
};
const CONIFERS = {
  ahemlock: { H: 22, R: 3.4, colors: ['#2c4632', '#345038', '#2a4230'], trunk: '#5a4a3e', trunkBase: 0.4, droop: 0.35, jag: 0.3, seg: 7, layers: 10, crown: 0.06, top: 'nod' },
};
const petal = (P, r) => (b, x, y, z, rand) => { b.add(blob(0), M(x, y, z, r, r * .7, r, rand() * 6), P[0], .08, rand); b.add(blob(0), M(x, y + r * .4, z, r * .5, r * .4, r * .5), P[1] || P[0]); };
void petal; void Builder; void randomSequence;

function build() {
  const geos = {}, tree = (name, make) => { for (const lod of [0, 1, 2]) geos[`${name}${['', '-lod', '-far'][lod]}`] = make(lod); }, V = PACK_META['appalachia'].variants, S = 26000;
  Object.entries(BROAD).forEach(([name, o], s) => { for (let v = 0; v < V[name]; v++) tree(`${name}${v}`, (l) => broadleaf(S + 500 + s * 31 + v, o, l)); });
  Object.entries(CONIFERS).forEach(([name, o], s) => { for (let v = 0; v < V[name]; v++) tree(`${name}${v}`, (l) => MB.conifer(S + 700 + s * 31 + v, { ...o, H: o.H * (1 + v * .12) }, l)); });
  return Object.assign(geos, {
    rhodoA: bush(S + 1, 11, 1.1, 1.8, ['#2f4a2e', '#385634', '#2a442a'], 8, petal(['#f0d4dc', '#e8c0cc'], .08)), laurel: bush(S + 2, 10, .8, 1.2, ['#3f5a34', '#4a663a'], 9, petal(['#f6e4ea', '#f0d0dc'], .06)),
    sumacA: tuft(S + 3, 22, 1.1, 2.2, ['#5a7e3c', '#668a44', '#b8482a']), spicebush: mound(S + 4, 12, 1, 1.8, ['#6a8a42', '#74944a', '#5f803c']),
    lawnA: grass(S + 11, .16, ['#6f9a40', '#7aa44a', '#65903a']), oldfield: grass(S + 12, .7, ['#9aa458', '#a8b064', '#c2b46a']),
    queenanne: flower(S + 21, 8, .8, '#6f8f4a', ['#f8f6ee', '#f4f2e8'], .09), chicory: flower(S + 22, 10, .6, '#6f8f4a', ['#7a94dc', '#8aa4e4'], .05), goldenrodA: flower(S + 23, 9, .9, '#6f8f4a', ['#e8c42a', '#f0d040'], .07),
    sandstoneA0: boulder(S + 31, .9, '#a89a7e'), sandstoneA1: boulder(S + 32, 1.8, '#9a8c70'), ashale0: boulder(S + 33, .7, '#5a5a56'),
  });
}

export function makeAppalachiaPack(opts = {}) { return withSmooth(opts.smooth, build); }
