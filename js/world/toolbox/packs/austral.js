// Regional pack "austral" (first used by the Patagonia row: Torres del Paine, Fitz Roy, Cerro Castillo, Ushuaia; see ./meta.js).
// Southern Patagonia and Tierra del Fuego: lenga beech, green and in its autumn red and gold, evergreen coihue, crooked ñirre, the "flag trees" the wind has
// combed, Lombardy poplars round the ranches; golden coirón tussocks, neneo and mata guanaco cushions, calafate thorn, notro in flower; granite. [patagonia, 18 Dec 2026]
// The lengas, coihue and poplars here are light stand-ins: a scene draws them as grown species of vegetation/upstate-trees.js through its suite.trees map.
import { PACK_META } from './meta.js';
import { withSmooth, M, blob } from '../core/model-builder.js';
import { broadleaf, mound, grass, flower, boulder } from './italia.js';
import { bush, tuft } from './kaap.js';
import { bandera, nire } from '../vegetation/austral-forms.js';

const BROAD = {
  lenga: { H: 12, R: 3.4, fork: .34, trunkR: .22, trunk: '#6f665c', colors: ['#5d7a3e', '#6c8a48'] },
  lengaroja: { H: 11, R: 3.6, fork: .32, trunkR: .22, trunk: '#6f665c', colors: ['#b8432a', '#d06a2c'] },
  lengaoro: { H: 11, R: 3.6, fork: .32, trunkR: .22, trunk: '#6f665c', colors: ['#d9982e', '#e2b240'] },
  coihue: { H: 18, R: 4.6, fork: .4, trunkR: .4, trunk: '#5c5248', colors: ['#3f5f36', '#4d6e40'] },
  alamo: { H: 18, R: 1.5, fork: .12, trunkR: .24, trunk: '#8a8172', colors: ['#7f9a44', '#93aa50'] },
};
const FORMS = { bandera, nire };
const petal = (P, r) => (b, x, y, z, rand) => { b.add(blob(0), M(x, y, z, r, r * .8, r, rand() * 6), P[Math.floor(rand() * P.length)], .08, rand); };

function build() {
  const geos = {}, tree = (name, make) => { for (const lod of [0, 1, 2]) geos[`${name}${['', '-lod', '-far'][lod]}`] = make(lod); };
  const V = PACK_META.austral.variants;
  Object.entries(BROAD).forEach(([name, o], s) => { for (let v = 0; v < V[name]; v++) tree(`${name}${v}`, (l) => broadleaf(19100 + s * 31 + v, o, l)); });
  for (const [name, f] of Object.entries(FORMS)) for (let v = 0; v < V[name]; v++) tree(`${name}${v}`, (l) => f(v, l));
  return Object.assign(geos, {
    neneo: mound(19301, 14, .85, .62, ['#7f8f52', '#8f9e5e', '#6f7f46'], petal(['#d8cf7a', '#e4dc90'], .05)), mataguanaco: mound(19302, 13, .8, .6, ['#6f7a44', '#7f8a50'], petal(['#e0582a', '#ec7a34', '#d84a24'], .075)),
    calafate: tuft(19303, 44, 1.0, 1.25, ['#4f6238', '#5e7242', '#43542f'], ['#f0b72c', '#e6a622']), matanegra: tuft(19304, 40, .95, .95, ['#4c5a40', '#5a6a4a', '#414e36']), notro: bush(19305, 11, .95, 2.1, ['#4f7040', '#5d7e4a', '#446236'], 12, petal(['#d8301e', '#e8492a', '#c8261a'], .12)),
    chaura: mound(19306, 12, .6, .42, ['#4c6a3e', '#5a7848', '#405a34'], petal(['#e07a90', '#f0a4b0'], .04)), matabarrosa: tuft(19307, 30, .5, .42, ['#8f8f68', '#a09e76', '#7e7e5a']),
    coiron: grass(19311, .62, ['#cdb573', '#dac584', '#b9a163', '#e2cf94']), coironalto: grass(19312, .92, ['#c4aa68', '#d2ba78', '#b0965a']), pastoverde: grass(19313, .3, ['#8a9c54', '#98aa60', '#7c8e4a']), turba: grass(19314, .4, ['#a8663c', '#ba7a48', '#94562f', '#b08a52']),
    lupino: flower(19321, 12, .62, '#6f8a48', ['#6a58b8', '#8a6ac4', '#c06ab0', '#f0ecf4'], .075), topatopa: flower(19322, 12, .24, '#7a8c4c', ['#f2c22a', '#f6d048'], .06), anemona: flower(19323, 11, .28, '#7a8c4c', ['#f7f5ec', '#f2eee0'], .055),
    granito0: boulder(19341, .85, '#aaa49a'), granito1: boulder(19342, 1.8, '#9c968c'), canto: boulder(19343, .5, '#8f8a82'),
  });
}

export function makeAustralPack(opts = {}) { return withSmooth(opts.smooth, build); }
