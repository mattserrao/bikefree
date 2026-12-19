// Regional pack "parkland" (first used by Central Park; see ./meta.js). [central park, 19 Dec 2026]
// A great city park in the north-east United States at the peak of fall: American elm, London plane, pin and red oak, sugar and red maple, tupelo, ginkgo, black cherry;
// mown lawns, hydrangea, viburnum, azalea and ferns at the wood's edge, asters; Manhattan schist.
// The trees here are light stand-ins: a scene draws them as the grown species of vegetation/upstate-trees.js through its suite.trees map.
import { PACK_META } from './meta.js';
import { withSmooth, M, blob } from '../core/model-builder.js';
import { broadleaf, mound, grass, flower, boulder } from './italia.js';
import { bush, tuft } from './kaap.js';

const BROAD = {
  elm: { H: 22, R: 7, fork: .34, trunkR: .5, trunk: '#5a5048', colors: ['#d9b84a', '#c79a36'] },
  plane: { H: 22, R: 7, fork: .38, trunkR: .5, trunk: '#9d9784', colors: ['#a59a48', '#b79a48'] },
  pinoak: { H: 20, R: 5.6, fork: .42, trunkR: .4, trunk: '#5a5048', colors: ['#9a4a24', '#b2622c'] },
  redoak: { H: 21, R: 6.6, fork: .38, trunkR: .48, trunk: '#4f453c', colors: ['#8e4a22', '#a35a28'] },
  sugar: { H: 19, R: 5.8, fork: .36, trunkR: .4, trunk: '#5e5145', colors: ['#e07b22', '#eaa232'] },
  scarlet: { H: 16, R: 4.8, fork: .34, trunkR: .3, trunk: '#7c7a74', colors: ['#c4321e', '#d84a24'] },
  tupelo: { H: 15, R: 4.4, fork: .42, trunkR: .32, trunk: '#4a3f37', colors: ['#c2241c', '#d8361f'] },
  ginkgo: { H: 16, R: 4.4, fork: .3, trunkR: .36, trunk: '#6b6155', colors: ['#e9cc46', '#f0d758'] },
  late: { H: 20, R: 6, fork: .38, trunkR: .42, trunk: '#4f463d', colors: ['#6f8a3c', '#8a9440'] },
};
const petal = (P, r) => (b, x, y, z, rand) => { b.add(blob(0), M(x, y, z, r, r * .8, r, rand() * 6), P[Math.floor(rand() * P.length)], .08, rand); };

function build() {
  const geos = {}, tree = (name, make) => { for (const lod of [0, 1, 2]) geos[`${name}${['', '-lod', '-far'][lod]}`] = make(lod); };
  Object.entries(BROAD).forEach(([name, o], s) => { for (let v = 0; v < PACK_META.parkland.variants[name]; v++) tree(`${name}${v}`, (l) => broadleaf(21100 + s * 31 + v, o, l)); });
  return Object.assign(geos, {
    hydrangea: mound(21301, 14, 1.0, .95, ['#5c7240', '#6c8248', '#7d7a44'], petal(['#d9b7a0', '#c99a8a', '#e6d3bd'], .1)), viburnumb: bush(21302, 11, 1.05, 1.6, ['#7a2f34', '#8e3f38', '#a3542f'], 12, petal(['#b23a3a', '#8a2f34'], .07)), azaleab: mound(21303, 13, .95, .75, ['#5f5a34', '#6f5531', '#56663a']),
    witchhazel: bush(21304, 10, 1.1, 1.9, ['#b89a34', '#c9a93c', '#8f8f3e'], 12, petal(['#e0c24a', '#d3a93a'], .06)), fernb: tuft(21305, 34, .85, .7, ['#8a8a3c', '#a3923f', '#6f7f3a']), yew: mound(21306, 15, 1.0, .9, ['#2f4a30', '#38563a', '#284228']),
    parklawn: grass(21311, .16, ['#6f9440', '#7da04a', '#628639']), meadowgrass: grass(21312, .5, ['#a39a55', '#b5a860', '#8a9048']), aster: flower(21321, 12, .4, '#6f7f40', ['#8a76b8', '#a68fca', '#e9e4f2'], .05), leaffall: grass(21313, .07, ['#b5642a', '#c98a2f', '#9a4a24', '#d1a53c']),
    schist0: boulder(21341, .9, '#86817a'), schist1: boulder(21342, 1.9, '#7b766f'), cobblestone: boulder(21343, .4, '#8f8a82'),
  });
}
export function makeParklandPack(opts = {}) { return withSmooth(opts.smooth, build); }
