// Regional pack "carpathia" (first used by transfagarasan; see ./meta.js). The Southern Carpathians: Beech, sycamore and birch below, Norway spruce, silver fir and larch above; juniper, dwarf pine, bilberry, rhododendron, hazel; meadow and mat-grass; gentian, arnica, bellflower, ox-eye daisy; crystalline schist and granite.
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
  fag: { H: 22, R: 6.5, fork: 0.34, trunkR: 0.42, trunk: '#8b867c', colors: ['#5f8440', '#6a8c46'] },
  paltin: { H: 20, R: 7, fork: 0.36, trunkR: 0.46, trunk: '#7a7064', colors: ['#4f7a38', '#5a843e'] },
  mesteacan: { H: 12, R: 3, fork: 0.36, trunkR: 0.16, trunk: '#e6e2d6', colors: ['#7f9f4a', '#8fae56'] },
};
const CONIFERS = {
  molid: { H: 26, R: 2.6, colors: ['#2c4a3d', '#345445', '#3b5b4a'], trunk: '#5a4434', trunkBase: 0.34, droop: 0.25, jag: 0.38, seg: 7, layers: 10, crown: 0.05, top: 'leader' },
  brad: { H: 24, R: 2.8, colors: ['#25412f', '#2c4936', '#33523d'], trunk: '#4d4036', trunkBase: 0.32, droop: 0.18, jag: 0.32, seg: 6, layers: 10, crown: 0.03, top: 'leader' },
  zada: { H: 22, R: 2.6, colors: ['#7c9a4c', '#87a556', '#718f45'], trunk: '#8a5434', trunkBase: 0.4, droop: 0.1, jag: 0.5, seg: 6, layers: 8, crown: 0.1, top: 'leader' },
};
const petal = (P, r) => (b, x, y, z, rand) => { b.add(blob(0), M(x, y, z, r, r * .7, r, rand() * 6), P[0], .08, rand); b.add(blob(0), M(x, y + r * .4, z, r * .5, r * .4, r * .5), P[1] || P[0]); };
void petal; void Builder; void randomSequence;

function build() {
  const geos = {}, tree = (name, make) => { for (const lod of [0, 1, 2]) geos[`${name}${['', '-lod', '-far'][lod]}`] = make(lod); }, V = PACK_META['carpathia'].variants, S = 24000;
  Object.entries(BROAD).forEach(([name, o], s) => { for (let v = 0; v < V[name]; v++) tree(`${name}${v}`, (l) => broadleaf(S + 500 + s * 31 + v, o, l)); });
  Object.entries(CONIFERS).forEach(([name, o], s) => { for (let v = 0; v < V[name]; v++) tree(`${name}${v}`, (l) => MB.conifer(S + 700 + s * 31 + v, { ...o, H: o.H * (1 + v * .12) }, l)); });
  return Object.assign(geos, {
    jneapan: mound(S + 1, 12, .7, .6, ['#4f6a4c', '#5c7856', '#435c42']), jneapanita: mound(S + 2, 13, 1.1, 1.0, ['#2c4430', '#334c36', '#283e2c']), afin: mound(S + 3, 12, .5, .34, ['#5c8040', '#6c904a', '#4c6e36']),
    smirdar: bush(S + 4, 10, .6, .7, ['#3f5a34', '#4a663a'], 9, petal(['#d0487a', '#e0689a'], .065)), alun: mound(S + 5, 12, 1.3, 2.2, ['#5a7e3c', '#668a44', '#4f7236']),
    iarba: grass(S + 11, .4, ['#7f9e48', '#8cab52', '#729040']), paius: grass(S + 12, .3, ['#9a9a5a', '#a8a866', '#8a8a50']),
    ghintura: flower(S + 21, 10, .14, '#5f7a48', ['#2a4ab0', '#3a5ac0'], .05), arnicaC: flower(S + 22, 10, .4, '#6f8f4a', ['#f2a82a', '#f6bc3a'], .055), clopotel: flower(S + 23, 11, .32, '#6f8f4a', ['#6f7fd0', '#8494dc'], .045), margareta: flower(S + 24, 14, .4, '#7a9a4a', ['#f8f6ee', '#f2d23a'], .05),
    sist0: boulder(S + 31, .9, '#8a8e84'), sist1: boulder(S + 32, 1.8, '#7c8076'), granitC0: boulder(S + 33, 1.1, '#a8a49a'), granitC1: boulder(S + 34, 2.2, '#9a968c'),
  });
}

export function makeCarpathiaPack(opts = {}) { return withSmooth(opts.smooth, build); }
