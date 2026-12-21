// Regional pack "pyrenees" (first used by tourmalet; see ./meta.js). The Pyrenees: Beech and silver fir in the valleys, mountain pine and Scots pine above, birch; rusty rhododendron, box, juniper, bilberry, bracken; gispet and short turf; Pyrenean iris, yellow lily, gentian, thistle; granite, limestone and schist.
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
  hetre: { H: 22, R: 6.5, fork: 0.34, trunkR: 0.42, trunk: '#8b867c', colors: ['#5f8440', '#6a8c46'] },
  bouleau: { H: 12, R: 3, fork: 0.36, trunkR: 0.16, trunk: '#e6e2d6', colors: ['#7f9f4a', '#8fae56'] },
};
const CONIFERS = {
  sapin: { H: 24, R: 2.8, colors: ['#25412f', '#2c4936', '#33523d'], trunk: '#4d4036', trunkBase: 0.32, droop: 0.18, jag: 0.32, seg: 6, layers: 10, crown: 0.03, top: 'leader' },
  pincrochet: { H: 12, R: 1.9, colors: ['#2c4430', '#334c36', '#283e2c'], trunk: '#5a4a3e', trunkBase: 0.26, droop: 0.05, jag: 0.5, seg: 6, layers: 8, crown: 0.1, top: 'leader' },
  pinsylv: { H: 18, R: 3, colors: ['#3f5a3a', '#486440'], trunk: '#a0603e', trunkBase: 0.32, trunkH: 0.6, droop: 0, jag: 0.7, seg: 6, layers: 6, crown: 0.5, top: 'nod' },
};
const petal = (P, r) => (b, x, y, z, rand) => { b.add(blob(0), M(x, y, z, r, r * .7, r, rand() * 6), P[0], .08, rand); b.add(blob(0), M(x, y + r * .4, z, r * .5, r * .4, r * .5), P[1] || P[0]); };
void petal; void Builder; void randomSequence;

function build() {
  const geos = {}, tree = (name, make) => { for (const lod of [0, 1, 2]) geos[`${name}${['', '-lod', '-far'][lod]}`] = make(lod); }, V = PACK_META['pyrenees'].variants, S = 23000;
  Object.entries(BROAD).forEach(([name, o], s) => { for (let v = 0; v < V[name]; v++) tree(`${name}${v}`, (l) => broadleaf(S + 500 + s * 31 + v, o, l)); });
  Object.entries(CONIFERS).forEach(([name, o], s) => { for (let v = 0; v < V[name]; v++) tree(`${name}${v}`, (l) => MB.conifer(S + 700 + s * 31 + v, { ...o, H: o.H * (1 + v * .12) }, l)); });
  return Object.assign(geos, {
    rhodo: bush(S + 1, 10, .7, .9, ['#3f5a34', '#4a663a', '#36502e'], 10, petal(['#d0487a', '#e0689a'], .07)), buis: mound(S + 2, 13, .7, .9, ['#3a5430', '#445e36', '#334c2c']), genevrierP: mound(S + 3, 12, .7, .6, ['#4f6a4c', '#5c7856']),
    myrtille: mound(S + 4, 12, .5, .34, ['#5c8040', '#6c904a', '#4c6e36']), fougereP: ferns(S + 5, 10, .85, ['#6a9440', '#7aa44c', '#588236']),
    gispet: grass(S + 11, .5, ['#b8b06a', '#c4bc78', '#a8a05e']), pelouse: grass(S + 12, .26, ['#7f9e48', '#8cab52', '#729040']),
    irisP: flower(S + 21, 7, .5, '#5f8a48', ['#3f5ac0', '#5a74d0'], .09), lisP: flower(S + 22, 6, .7, '#6f8f4a', ['#f2c82a', '#ecbc24'], .08), gentianeP: flower(S + 23, 10, .14, '#5f7a48', ['#2a4ab0', '#3a5ac0'], .05), chardon: flower(S + 24, 5, .5, '#7a8a6a', ['#a05aa0', '#b46ab4'], .08),
    granitP0: boulder(S + 31, 1.1, '#a8a296'), granitP1: boulder(S + 32, 2.2, '#9a9488'), calcaireP0: boulder(S + 33, .9, '#c4bdae'), calcaireP1: boulder(S + 34, 1.8, '#b8b0a0'), schisteP0: boulder(S + 35, .9, '#6f6c66'),
  });
}

export function makePyreneesPack(opts = {}) { return withSmooth(opts.smooth, build); }
