// Regional pack "japan" (first used by the Japan row: Shimanami, Kyoto, Mount Fuji, Tokyo; see ./meta.js). Honshū and Shikoku in the first
// week of April: cherries in flower, cedar and pine, timber bamboo, camphor, zelkova and oak in young leaf; clipped azalea domes,
// camellia, dwarf bamboo, pampas; rape flower, violets, fallen petals. [japan, 16 Dec 2026]
// The trees here are light stand-ins: a scene draws them as the grown species of vegetation/upstate-trees.js
// ({ japan: true }) through its suite.trees map.
import { PACK_META } from './meta.js';
import { withSmooth, Builder, M, blob } from '../core/model-builder.js';
import { randomSequence } from '../core/random.js';
import { broadleaf, mound, grass, flower, boulder } from './italia.js';
import { sugi, matsu, madake, shidare } from '../vegetation/japan-forms.js';

const BROAD = {
  sakura: { H: 8.5, R: 5.2, fork: .24, trunkR: .3, trunk: '#4a3f3b', colors: ['#f6cdd8', '#f9dbe2'] },
  yamazakura: { H: 12, R: 4.8, fork: .3, trunkR: .28, trunk: '#5a4a42', colors: ['#f4e6e6', '#d9b3a6'] },
  kusu: { H: 17, R: 8, fork: .26, trunkR: .7, trunk: '#5f554a', colors: ['#4f7636', '#5f863e'] },
  keyaki: { H: 17, R: 6.5, fork: .3, trunkR: .42, trunk: '#7a7066', colors: ['#93b25a', '#a3c068'] },
  konara: { H: 14, R: 5, fork: .34, trunkR: .3, trunk: '#6b6256', colors: ['#a3b86a', '#b3c67c'] },
  icho: { H: 10.5, R: 2.7, fork: .28, trunkR: .17, trunk: '#80776a', colors: ['#8fae4c', '#9dbb58'] },
  momiji: { H: 7, R: 3.8, fork: .26, trunkR: .16, trunk: '#6a6055', colors: ['#a9c456', '#bcd068'] },
};
const FORMS = { sugi: [sugi, 0], akamatsu: [matsu, 0], kuromatsu: [matsu, 1], madake: [madake, 0], shidare: [shidare, 0] };

/** Petals lying where they fell: a loose scatter of flat pink flecks. */
function petals(seed) {
  const rand = randomSequence(seed), b = new Builder(), C = ['#f7d3dc', '#f1bccb', '#fbe8ec'];
  for (let k = 0; k < 16; k++) { const a = rand() * 6.28, d = Math.sqrt(rand()) * .75; b.add(blob(0), M(Math.cos(a) * d, .012, Math.sin(a) * d, .035 + rand() * .02, .006, .028, rand() * 6), C[k % 3]); }
  return b.build();
}

function build() {
  const geos = {}, tree = (name, make) => { for (const lod of [0, 1, 2]) geos[`${name}${['', '-lod', '-far'][lod]}`] = make(lod); };
  const V = PACK_META.japan.variants;
  Object.entries(BROAD).forEach(([name, o], s) => { for (let v = 0; v < V[name]; v++) tree(`${name}${v}`, (l) => broadleaf(12900 + s * 31 + v, o, l)); });
  for (const [name, [f, v0]] of Object.entries(FORMS)) for (let v = 0; v < V[name]; v++) tree(`${name}${v}`, (l) => f(v0 + v, l));
  return Object.assign(geos, {
    tsutsuji: mound(13001, 13, .8, .95, ['#4f6f38', '#5b7c40', '#466432'], ['#e0568c', '#f3d9e4', '#d2407a']), karikomi: mound(13002, 14, .95, 1.15, ['#3f6234', '#4a6e3a', '#37582e', '#527640']),
    tsubaki: mound(13003, 12, 1.2, 2.3, ['#2f5230', '#385e36', '#294a2c'], ['#c2283a', '#d8414c']), sasa: grass(13011, .8, ['#7f9f52', '#93ad62', '#6c8f48', '#c6c78e']),
    shibakusa: grass(13012, .24, ['#8aa654', '#98b160', '#7c984a']), kayakusa: grass(13013, .7, ['#b9a868', '#a89a5c', '#8fa055']), susuki: grass(13014, 1.35, ['#cdb987', '#d9c998', '#b9a676']),
    nanohana: flower(13021, 14, .75, '#7fa048', ['#f2d62e', '#ead024', '#f6df52'], .075), sumire: flower(13022, 9, .18, '#6f8a48', ['#7f63b0', '#8f74bf'], .04), renge: flower(13023, 10, .22, '#6f9048', ['#cf77ad', '#dc8fbf'], .045),
    hanabira: petals(13031), iwa0: boulder(13041, .8, '#8d8a82'), iwa1: boulder(13042, 1.4, '#7e7b74'), yogan0: boulder(13043, .9, '#5a4a44'), yogan1: boulder(13044, 1.5, '#4c4240'),
  });
}

export function makeJapanPack(opts = {}) { return withSmooth(opts.smooth, build); }
