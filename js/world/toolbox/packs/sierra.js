// Regional pack "sierra" (first used by hetchhetchy; see ./meta.js). California: the Sierra and the coast: Giant sequoia, sugar pine, incense cedar, coast redwood, California black oak, coast live oak; manzanita, deerbrush, chamise, mountain misery; wild oats and bunchgrassS; California poppy, lupine, farewell-to-spring; Sierra granite.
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
  blackoakS: { H: 20, R: 7.5, fork: 0.32, trunkR: 0.5, trunk: '#3f3832', colors: ['#5a7a3a', '#66843f'] },
  liveoakS: { H: 12, R: 8, fork: 0.22, trunkR: 0.5, trunk: '#4f463e', colors: ['#3d5530', '#465e36'] },
};
const CONIFERS = {
  sequoiaS: { H: 44, R: 4.8, colors: ['#3a5a34', '#44663a', '#35522f'], trunk: '#8a4a2e', trunkBase: 1.6, trunkTop: 0.5, trunkH: 0.6, droop: 0.05, jag: 0.55, seg: 8, layers: 9, crown: 0.45, top: 'nod' },
  redwoodS: { H: 46, R: 3.8, colors: ['#2e4a2e', '#365434', '#2a442a'], trunk: '#7a3e28', trunkBase: 1.2, trunkTop: 0.3, trunkH: 0.55, droop: 0.2, jag: 0.4, seg: 8, layers: 12, crown: 0.35, top: 'leader' },
  sugarpineS: { H: 36, R: 4.8, colors: ['#3e5a3c', '#46643f', '#36503a'], trunk: '#6a5440', trunkBase: 0.8, trunkH: 0.55, droop: 0, jag: 0.9, seg: 7, layers: 7, crown: 0.4, top: 'fork', lopsided: true },
  incenseS: { H: 24, R: 3.3, colors: ['#4e6e34', '#58783a', '#46642f'], trunk: '#8a4e32', trunkBase: 0.55, droop: 0.2, jag: 0.35, seg: 7, layers: 11, crown: 0.1, top: 'leader' },
};
const petal = (P, r) => (b, x, y, z, rand) => { b.add(blob(0), M(x, y, z, r, r * .7, r, rand() * 6), P[0], .08, rand); b.add(blob(0), M(x, y + r * .4, z, r * .5, r * .4, r * .5), P[1] || P[0]); };
void petal; void Builder; void randomSequence;

function build() {
  const geos = {}, tree = (name, make) => { for (const lod of [0, 1, 2]) geos[`${name}${['', '-lod', '-far'][lod]}`] = make(lod); }, V = PACK_META['sierra'].variants, S = 27000;
  Object.entries(BROAD).forEach(([name, o], s) => { for (let v = 0; v < V[name]; v++) tree(`${name}${v}`, (l) => broadleaf(S + 500 + s * 31 + v, o, l)); });
  Object.entries(CONIFERS).forEach(([name, o], s) => { for (let v = 0; v < V[name]; v++) tree(`${name}${v}`, (l) => MB.conifer(S + 700 + s * 31 + v, { ...o, H: o.H * (1 + v * .12) }, l)); });
  return Object.assign(geos, {
    manzanita: bush(S + 1, 10, 1, 1.6, ['#5f7a58', '#6a8462', '#56704e'], 0, null), deerbrush: mound(S + 2, 12, 1, 1.4, ['#5a7a3a', '#66843f'], ['#f2f0ea', '#c8d4f0']), chamise: tuft(S + 3, 36, .8, 1.2, ['#4f6a38', '#5a7640', '#465f32']), misery: mound(S + 4, 12, .8, .3, ['#5a7a3a', '#66843f', '#4f7034']),
    wildoats: grass(S + 11, .7, ['#cdb678', '#d8c286', '#c0a86a']), bunchgrassS: grass(S + 12, .45, ['#a8a868', '#b6b474', '#9a9a5c']),
    poppyS: flower(S + 21, 12, .3, '#7a9a6a', ['#f29a1e', '#f6ae2e'], .06), lupinS: flower(S + 22, 8, .5, '#6f8a5a', ['#5a6ad0', '#7a8ae0'], .06), clarkia: flower(S + 23, 10, .4, '#7a8a5a', ['#e08ab4', '#d878a8'], .055),
    sgranite0: boulder(S + 31, 1.2, '#b8b4aa'), sgranite1: boulder(S + 32, 2.6, '#aca89e'), sgranite2: boulder(S + 33, 4, '#a09c92'),
  });
}

export function makeSierraPack(opts = {}) { return withSmooth(opts.smooth, build); }
