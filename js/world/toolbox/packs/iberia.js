// Regional pack "iberia" (first used by jaizkibel; see ./meta.js). Spain: the green north, the Balearics and Castile: Atlantic oak, beech and chestnut of the green north; cork oak, holm oak and Aleppo pine of the Balearics and Castile; gorse, heather, broom, lentisk, dwarf fan palm, rockrose; esparto and pasture; poppies, wild rocket, French lavender; limestone, slate and granite.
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
  carballo: { H: 18, R: 7, fork: 0.32, trunkR: 0.5, trunk: '#5a5046', colors: ['#4f7236', '#5a7d3c'] },
  haya: { H: 20, R: 6.5, fork: 0.34, trunkR: 0.45, trunk: '#8b867c', colors: ['#5f8440', '#6a8c46'] },
  alcornoque: { H: 10, R: 5.5, fork: 0.26, trunkR: 0.4, trunk: '#9a5e3e', colors: ['#3e5a34', '#47643a'] },
  encina: { H: 10, R: 5, fork: 0.28, trunkR: 0.34, trunk: '#4c443b', colors: ['#34502f', '#3c5a35'] },
  castano: { H: 18, R: 7, fork: 0.32, trunkR: 0.55, trunk: '#5c5147', colors: ['#54783a', '#5f8440'] },
};
const CONIFERS = {
  pinocarrasco: { H: 12, R: 3.3, colors: ['#5a7442', '#64804a', '#50683c'], trunk: '#7a6a5a', trunkBase: 0.3, trunkH: 0.55, droop: 0, jag: 0.8, seg: 6, layers: 5, crown: 0.5, top: 'nod', lopsided: true },
};
const petal = (P, r) => (b, x, y, z, rand) => { b.add(blob(0), M(x, y, z, r, r * .7, r, rand() * 6), P[0], .08, rand); b.add(blob(0), M(x, y + r * .4, z, r * .5, r * .4, r * .5), P[1] || P[0]); };
void petal; void Builder; void randomSequence;

function build() {
  const geos = {}, tree = (name, make) => { for (const lod of [0, 1, 2]) geos[`${name}${['', '-lod', '-far'][lod]}`] = make(lod); }, V = PACK_META['iberia'].variants, S = 21000;
  Object.entries(BROAD).forEach(([name, o], s) => { for (let v = 0; v < V[name]; v++) tree(`${name}${v}`, (l) => broadleaf(S + 500 + s * 31 + v, o, l)); });
  Object.entries(CONIFERS).forEach(([name, o], s) => { for (let v = 0; v < V[name]; v++) tree(`${name}${v}`, (l) => MB.conifer(S + 700 + s * 31 + v, { ...o, H: o.H * (1 + v * .12) }, l)); });
  return Object.assign(geos, {
    tojo: tuft(S + 1, 40, .8, 1.1, ['#4f6a38', '#5a7640', '#465f32'], ['#f2c82a', '#f6d84a']), brezo: mound(S + 2, 12, .6, .5, ['#5a5a38', '#66643e'], ['#b86a9c', '#a8568c']), retama: tuft(S + 3, 46, 1, 1.4, ['#7d8c4e', '#8b9a5a'], ['#f0c832']),
    lentisco: mound(S + 4, 12, 1, 1.1, ['#3f5a34', '#4a663a', '#36502e']), palmito: spikes(S + 5, 22, .9, .07, ['#6a8a4a', '#7a9655', '#5f7c42'], 1.2), jara: mound(S + 6, 11, .7, .8, ['#5f7048', '#6a7a50'], ['#f6f2ea', '#f2e8e0']),
    pasto: grass(S + 11, .36, ['#7f9e48', '#8cab52', '#729040']), esparto: grass(S + 12, .8, ['#b4a868', '#c2b676', '#a4985a']), helechal: ferns(S + 13, 10, .9, ['#6a9440', '#7aa44c', '#8a8a40']),
    amapola: flower(S + 21, 12, .34, '#7a8c52', ['#d8322a', '#e0463a'], .065), jaramago: flower(S + 22, 14, .42, '#7a8c52', ['#f2d23a', '#ecc62c'], .045), cantueso: flower(S + 23, 10, .4, '#7a8a5c', ['#7a4a9a', '#8a5aa8'], .06),
    calizo0: boulder(S + 31, .9, '#c4bba8'), calizo1: boulder(S + 32, 1.8, '#b8ae9a'), pizarra0: boulder(S + 33, .8, '#5f625f'), pizarra1: boulder(S + 34, 1.6, '#54574f'), berrocal0: boulder(S + 35, 1.2, '#b4ab9c'), berrocal1: boulder(S + 36, 2.4, '#a69e90'),
  });
}

export function makeIberiaPack(opts = {}) { return withSmooth(opts.smooth, build); }
