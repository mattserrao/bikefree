// Three small regional packs for the World Classics row (see ./meta.js): "pacific" (Haleakalā), "formosa" (Wuling), "manx" (Snaefell). Shrubs, grasses, flowers
// and rocks only: their trees, where there are any, come from the "alps" pack (beech, ash, spruce, fir, pine). [iconic, 17 Dec 2026]
import { withSmooth, Builder, M, blob, cyl, cone } from '../core/model-builder.js';
import { randomSequence } from '../core/random.js';
import { mound, grass, flower, boulder } from './italia.js';
import { bush, tuft } from './kaap.js';
import { straps, ferns } from './aotearoa.js';

const petal = (P, r) => (b, x, y, z, rand) => { b.add(blob(0), M(x, y, z, r, r * .75, r, rand() * 6), P[Math.floor(rand() * P.length)], .08, rand); };
/** Silverswords: globes of narrow silver leaves, all pointing out; `stalk` m high, one is in its one flowering, a tall club of maroon heads. */
function sword(seed, balls, stalk = 0) {
  const rand = randomSequence(seed), b = new Builder(), C = ['#c3cfc6', '#d8e0d8', '#aebdb4', '#e6ebe3'];
  for (const [x, z, r] of balls) { b.add(blob(0), M(x, r * .55, z, r * .5, r * .5, r * .5), C[2]); for (let k = 0, n = 46; k < n; k++) { const u = 1 - 1.15 * (k + .5) / n, a = k * 2.399; b.add(cone(r * .085, r * (.92 + rand() * .2), 3), M(x, r * .5, z, 1, 1, .45, a, 0, Math.acos(Math.max(-1, u))), C[k % 4], .06, rand); } }
  if (stalk) { const [x, z, r] = balls[0]; b.add(cone(r * .34, stalk, 7), M(x, r * .6, z), '#8d9a82'); for (let k = 0; k < 64; k++) { const t = k / 64, a = k * 2.399, q = r * .42 * (1 - t * .78); b.add(blob(0), M(x + Math.cos(a) * q, r * .85 + stalk * t * .92, z + Math.sin(a) * q, .075, .06, .075), ['#8a2f4a', '#a8445e', '#742640', '#c8a04a'][k % 4], .08, rand); } }
  return b.build();
}
/** Cane: stiff upright stems with short blades, a thicket to the knee or the chest. */
function cane(seed, n, r, h, cols) {
  const rand = randomSequence(seed), b = new Builder(); b.add(blob(0), M(0, h * .22, 0, r * .75, h * .34, r * .75), cols[2], .1, rand);
  for (let k = 0; k < n; k++) { const a = k * 2.399, d = r * Math.sqrt((k + .5) / n), x = Math.cos(a) * d, z = Math.sin(a) * d, H = h * (.72 + rand() * .4) * (1 - .25 * d / r); b.add(cone(.05, H, 3), M(x, 0, z, 1, 1, .7, a, 0, .1 + rand() * .18), cols[k % cols.length], .12, rand); for (let j = 0; j < 2; j++) b.add(cone(.03, h * .34, 3), M(x, H * (.5 + j * .22), z, 1, 1, .4, rand() * 6, 0, .9 + rand() * .4), cols[(k + j + 1) % cols.length], .12, rand); }
  return b.build();
}
const BUILD = {
  pacific: () => ({
    mamane: tuft(18101, 84, 1.15, 1.75, ['#76865a', '#86976a', '#66764a', '#95a578'], ['#eebf2e', '#f3d154']), pukiawe: tuft(18102, 46, .75, .85, ['#59683e', '#68784a', '#4c5a36'], ['#e8d8d4', '#c85a5a', '#f0e8e4']), ohelo: mound(18103, 12, .6, .5, ['#7c8a4c', '#8a6a44', '#93a05a', '#a0583c']),
    kupaoa: bush(18104, 8, .7, .8, ['#7f9470', '#90a580', '#6e8360'], 9, petal(['#e8b23a', '#d98a2e'], .06)), ahinahina: sword(18105, [[0, 0, .36], [.62, .3, .24], [-.4, .52, .2]]), ahinahinapua: sword(18106, [[0, 0, .34]], 1.5),
    pili: grass(18111, .5, ['#b8a468', '#c8b47a', '#a08c54', '#8f8c54']), hairgrass: grass(18112, .34, ['#8f9456', '#a3a468', '#7d8448']), cinderbits: flower(18113, 12, .03, '#6a4436', ['#7a4a3a', '#5c3a30', '#8f5a44'], .075),
    cinder0: boulder(18121, .5, '#6a4438'), cinder1: boulder(18122, 1.1, '#5e3d33'), aa0: boulder(18123, .8, '#4a4340'), aa1: boulder(18124, 1.7, '#544b46'),
  }),
  formosa: () => ({
    dujuan: bush(18201, 11, .95, 1.5, ['#4c6a3c', '#5a7a48', '#3f5a32'], 20, petal(['#f6dbe4', '#f2b8cc', '#fbf2f2', '#e98fb0'], .12)), yuanbai: mound(18202, 12, .9, .7, ['#4f6448', '#5c7254', '#43573c', '#6a8060']), xiaobo: bush(18203, 8, .7, 1, ['#5f7a40', '#6e8a4c', '#8a4a34'], 8, petal(['#f0cc3e'], .05)), gaoliang: mound(18204, 10, .7, .9, ['#56703e', '#64804a', '#496034']),
    jianzhu: cane(18211, 30, .55, .75, ['#8fa04c', '#a3b05a', '#7c8e40', '#b8b468']), jianzhu1: cane(18212, 34, .7, 1.35, ['#84984a', '#98a856', '#70843c', '#b0ac62']), gaoshancao: grass(18213, .34, ['#93a052', '#a8ae62', '#7f8e44']), mangcao: straps(18214, 18, 1.15, ['#8fa05a', '#a8ac68', '#b8a870'], 5),
    longdan: flower(18221, 10, .16, '#6f8a4a', ['#5a6ccc', '#7a88e0'], .05), jinmei: flower(18222, 12, .2, '#7f9450', ['#f0cc3a', '#f6da5e'], .045), baihe: flower(18223, 6, .55, '#6f8a4a', ['#f8f5ee', '#f4ece4'], .085),
    banyan0: boulder(18231, .8, '#6b6d70'), banyan1: boulder(18232, 1.7, '#7a7a78'), shale0: boulder(18233, .4, '#5c5e62'),
  }),
  manx: () => ({
    aittin: tuft(18301, 60, 1.0, 1.35, ['#4c6434', '#5a7240', '#40562c'], ['#f2c81e', '#f6d63e', '#e8b414']), freoagh: tuft(18302, 46, .75, .5, ['#6a5a44', '#7a6450', '#5c6a3e'], ['#a8569a', '#bf72b0', '#8c4484']), freoaghglas: tuft(18303, 40, .7, .45, ['#5c6a3e', '#6e7a4a', '#7a6248'], ['#9a6a94']), jialg: bush(18304, 11, 1.2, 2.2, ['#5a7a3c', '#688a48', '#4c6a32'], 16, petal(['#f7f4ea', '#f2ece0'], .09)),
    faiyr: grass(18311, .26, ['#7c9e46', '#8eae54', '#6c8e3c']), moor: grass(18312, .42, ['#b0a866', '#a0a05a', '#c2b678', '#8a9450']), leaghyr: straps(18313, 16, .7, ['#5c7a44', '#6b8a4e', '#4f6c3a']), rennagh: ferns(18314, 13, .95, ['#5c8a3c', '#6c9a46', '#4f7a34', '#8a9a46']),
    thrift: flower(18321, 14, .16, '#7a9450', ['#e88ab0', '#f0a4c4'], .05), noinyn: flower(18322, 14, .14, '#7a9e48', ['#f8f6f0', '#fbf8ee', '#f2d648'], .035), meinn: flower(18323, 8, .4, '#6f8e44', ['#c86aa8', '#d888bc'], .05),
    slate0: boulder(18331, .7, '#7b7f80'), slate1: boulder(18332, 1.4, '#6c7072'), quartz0: boulder(18333, .45, '#cfcbc0'),
  }),
};
export const makePacificPack = (opts = {}) => withSmooth(opts.smooth, BUILD.pacific);
export const makeFormosaPack = (opts = {}) => withSmooth(opts.smooth, BUILD.formosa);
export const makeManxPack = (opts = {}) => withSmooth(opts.smooth, BUILD.manx);
