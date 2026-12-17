// Regional pack "maghreb" (first used by the Morocco row: Merzouga, the Dadès, the Tizi n'Tichka, Marrakech; see ./meta.js).
// The Atlas and the desert's edge: date palms, street oranges, almonds in blossom, walnuts, tamarisks, junipers; Damask roses along the Dadès,
// oleander in the dry rivers, prickly pear, esparto, thorn cushions, broom; poppies, marigolds, asphodels; red sandstone, black desert gravel, grey schist.
// [morocco, 17 Dec 2026]
import { PACK_META } from './meta.js';
import { withSmooth, Builder, M, blob } from '../core/model-builder.js';
import { randomSequence } from '../core/random.js';
import { mound, grass, flower, boulder } from './italia.js';
import { bush, tuft } from './kaap.js';
import { dattier, oranger, amandier, noyer, tamaris, genevrier } from '../vegetation/maghreb-forms.js';

const FORMS = { dattier, oranger, amandier, noyer, tamaris, genevrier };
const petal = (P, r) => (b, x, y, z, rand) => { b.add(blob(0), M(x, y, z, r, r * .7, r, rand() * 6), P[0], .08, rand); b.add(blob(0), M(x, y + r * .4, z, r * .5, r * .4, r * .5), P[1] || P[0]); };
/** Prickly pear: flat pads growing out of one another, red fruit along their tops. */
function pear(seed, pads) {
  const rand = randomSequence(seed), b = new Builder(), T = [[0, 0, 0, 0]];
  for (let k = 0; k < pads; k++) { const [x, y, z, g] = T[Math.floor(rand() * Math.min(T.length, 1 + k * .7))], a = rand() * 6.283, t = (rand() - .5) * 1.1, h = .5 - g * .05, nx = x + Math.sin(t) * h * Math.cos(a), nz = z + Math.sin(t) * h * Math.sin(a), ny = y + Math.cos(t) * h; b.add(blob(1), M((x + nx) / 2, (y + ny) / 2 + .02, (z + nz) / 2, .22, h * .62, .07, a, 0, t * .7), ['#7f9a62', '#8ca870', '#728c56'][k % 3], .06, rand); T.push([nx, ny, nz, g + 1]); if (g > 0 && k % 2) for (let j = 0; j < 2; j++) b.add(blob(0), M(nx + (j - .5) * .16 * Math.cos(a), ny + .06, nz + (j - .5) * .16 * Math.sin(a), .05, .07, .05), '#c83a4a'); }
  return b.build();
}

function build() {
  const geos = {}, tree = (name, make) => { for (const lod of [0, 1, 2]) geos[`${name}${['', '-lod', '-far'][lod]}`] = make(lod); };
  const V = PACK_META.maghreb.variants; for (const [name, f] of Object.entries(FORMS)) for (let v = 0; v < V[name]; v++) tree(`${name}${v}`, (l) => f(v, l));
  return Object.assign(geos, {
    rosier: bush(17001, 10, .7, 1.1, ['#5f7a48', '#6d8854', '#526c3e'], 11, petal(['#e88aa4', '#f6bccb'], .075)), laurier: bush(17002, 11, .9, 1.9, ['#5c7650', '#6a845c', '#4e6844'], 12, petal(['#e8708e', '#f2a0b2'], .085)), figuier0: pear(17003, 12), figuier1: pear(17004, 20),
    coussin: mound(17005, 9, .6, .5, ['#8f9a70', '#9ca67c', '#7f8a62']), genet: tuft(17006, 46, 1, 1.3, ['#7d8c4e', '#8b9a5a', '#6e7c42'], ['#f0c832', '#f4d64e']), buisson: tuft(17007, 30, .6, .5, ['#a09a74', '#aea884', '#8f8a66']), jujubier: mound(17008, 10, 1.1, 1.2, ['#7c8458', '#8a9264', '#6c744a']),
    alfa: grass(17011, .78, ['#b4a868', '#c2b676', '#a4985a']), herbe: grass(17012, .34, ['#8fa254', '#9cae60', '#82944a']), orge: grass(17013, .6, ['#9ab054', '#a8bc62', '#8aa048']), seche: grass(17014, .4, ['#ccb27c', '#d8c08c', '#bca26c']),
    coquelicot: flower(17021, 12, .34, '#7a8c52', ['#d8322a', '#e0463a'], .065), souci: flower(17022, 14, .26, '#7a8c52', ['#f0a01e', '#f6b840'], .05), asphodele: flower(17023, 8, .62, '#8a9a6a', ['#f6f2ec', '#f2e4e2'], .05),
    gres0: boulder(17031, .9, '#b4623e'), gres1: boulder(17032, 1.8, '#a65636'), hamada0: boulder(17033, .4, '#5a4a40'), hamada1: boulder(17034, .8, '#6a5446'), schiste0: boulder(17035, .9, '#948a7e'), schiste1: boulder(17036, 1.9, '#867c70'),
  });
}

export function makeMaghrebPack(opts = {}) { return withSmooth(opts.smooth, build); }
