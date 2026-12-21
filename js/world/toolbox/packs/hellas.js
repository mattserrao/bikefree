// Regional pack "hellas" (first used by meteora; see ./meta.js). Greece: the mainland hills and the Aegean: Greek fir on Olympus, Aleppo pine, plane trees along the streams, kermes oak, Hungarian oak, cypress and olive; phrygana: thyme, spiny burnet, lentisk, sage and spurge, oleander in the dry beds; dry and green grass; anemones, poppies, chamomile; white limestone, schist and the dark pumice of Santorini.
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
  platanos: { H: 17, R: 6.2, fork: 0.38, trunkR: 0.3, trunk: '#aaa48e', colors: ['#6f8f48', '#7c9b52'] },
  prinari: { H: 5, R: 3, fork: 0.2, trunkR: 0.16, trunk: '#5a4e44', colors: ['#3f5a32', '#4a6638'] },
  dryos: { H: 13, R: 5.5, fork: 0.34, trunkR: 0.36, trunk: '#5e5348', colors: ['#5d7b41', '#688648'] },
  kyparissi: { H: 14, R: 1.3, fork: 0.1, trunkR: 0.2, trunk: '#5a4a3a', colors: ['#2f4a2e', '#355232'] },
  elia: { H: 5.5, R: 3, fork: 0.28, trunkR: 0.3, trunk: '#6f6557', colors: ['#8a9778', '#96a284'] },
};
const CONIFERS = {
  elatos: { H: 16, R: 2.5, colors: ['#24402e', '#2b4834', '#30503a'], trunk: '#5a4a3e', trunkBase: 0.3, droop: 0.12, jag: 0.3, seg: 6, layers: 10, crown: 0.04, top: 'leader' },
  pefko: { H: 12, R: 3.3, colors: ['#5a7442', '#64804a', '#50683c'], trunk: '#7a6a5a', trunkBase: 0.3, trunkH: 0.55, droop: 0, jag: 0.8, seg: 6, layers: 5, crown: 0.5, top: 'nod', lopsided: true },
};
const petal = (P, r) => (b, x, y, z, rand) => { b.add(blob(0), M(x, y, z, r, r * .7, r, rand() * 6), P[0], .08, rand); b.add(blob(0), M(x, y + r * .4, z, r * .5, r * .4, r * .5), P[1] || P[0]); };
void petal; void Builder; void randomSequence;

function build() {
  const geos = {}, tree = (name, make) => { for (const lod of [0, 1, 2]) geos[`${name}${['', '-lod', '-far'][lod]}`] = make(lod); }, V = PACK_META['hellas'].variants, S = 22000;
  Object.entries(BROAD).forEach(([name, o], s) => { for (let v = 0; v < V[name]; v++) tree(`${name}${v}`, (l) => broadleaf(S + 500 + s * 31 + v, o, l)); });
  Object.entries(CONIFERS).forEach(([name, o], s) => { for (let v = 0; v < V[name]; v++) tree(`${name}${v}`, (l) => MB.conifer(S + 700 + s * 31 + v, { ...o, H: o.H * (1 + v * .12) }, l)); });
  return Object.assign(geos, {
    thymari: mound(S + 1, 10, .4, .3, ['#7a7a58', '#86845e'], ['#c48ab4', '#b47aa4']), astivida: mound(S + 2, 12, .5, .45, ['#8a8a5c', '#969466', '#7e7e54']), schinos: mound(S + 3, 12, 1, 1.1, ['#3f5a34', '#4a663a', '#36502e']),
    pikrodafni: bush(S + 4, 11, .9, 1.9, ['#5c7650', '#6a845c', '#4e6844'], 12, petal(['#e8708e', '#f2a0b2'], .085)), faskomilo: mound(S + 5, 10, .5, .5, ['#9aa292', '#a8ae9c', '#8a9282']), galatsida: tuft(S + 6, 30, .55, .6, ['#8a9a4a', '#98a854', '#a8b05a']),
    xera: grass(S + 11, .42, ['#ccb27c', '#d8c08c', '#bca26c']), chorti: grass(S + 12, .34, ['#8fa254', '#9cae60', '#82944a']),
    anemoni: flower(S + 21, 10, .22, '#6f8a4a', ['#c8283a', '#7a3a9a', '#f2ece6'], .06), paparouna: flower(S + 22, 12, .34, '#7a8c52', ['#d8322a', '#e0463a'], .065), chamomili: flower(S + 23, 16, .26, '#7a8c52', ['#f6f4ec', '#f2d23a'], .045),
    asvestolithos0: boulder(S + 31, .9, '#d4cdbd'), asvestolithos1: boulder(S + 32, 1.9, '#c8c0ae'), sxistolithos0: boulder(S + 33, .9, '#8a867a'), sxistolithos1: boulder(S + 34, 1.7, '#7c786c'), elafropetra0: boulder(S + 35, .8, '#5a4a44'), elafropetra1: boulder(S + 36, 1.6, '#4e403a'),
  });
}

export function makeHellasPack(opts = {}) { return withSmooth(opts.smooth, build); }
