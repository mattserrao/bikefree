// Regional pack "aotearoa" (first used by the New Zealand row: Aoraki / Mount Cook, Milford Road, Crown Range, Queenstown; see
// ./meta.js). The South Island: silver and mountain beech, rimu, tree ferns and cabbage trees; the gold poplars, willows and maples the
// settlers planted round Arrowtown; tussock, flax, matagouri, toetoe, ferns; lupins in flower; greywacke, schist and wet Fiordland
// granite. [new zealand, 16 Dec 2026]
// The trees here are light stand-ins: a scene draws them as the grown species of vegetation/upstate-trees.js
// ({ aotearoa: true }) through its suite.trees map.
import { PACK_META } from './meta.js';
import { withSmooth, Builder, M, cyl, cone, blob } from '../core/model-builder.js';
import { randomSequence } from '../core/random.js';
import { broadleaf, mound, grass, flower, boulder } from './italia.js';
import { tikouka, rimu, poplar } from '../vegetation/aotearoa-forms.js';
import { treefern } from '../vegetation/andes-forms.js';

const BROAD = {
  tawhai: { H: 20, R: 4.6, fork: .34, trunkR: .42, trunk: '#6b6459', colors: ['#3d5a34', '#4a6a3c'] },
  tawhairiki: { H: 11, R: 3.4, fork: .28, trunkR: .24, trunk: '#4f473e', colors: ['#4a5c34', '#586a3c'] },
  maplegold: { H: 13, R: 5, fork: .3, trunkR: .32, trunk: '#5c5147', colors: ['#e2a22c', '#d98a26'] },
  maplered: { H: 11, R: 4.4, fork: .3, trunkR: .28, trunk: '#5c5147', colors: ['#bf4a2a', '#d2642e'] },
  wiro: { H: 13, R: 5.6, fork: .28, trunkR: .42, trunk: '#6a5e4e', colors: ['#d9b53e', '#c9a838'] },
};
const FORMS = { tikouka: tikouka, rimu: rimu, poplar: poplar, ponga: (v, l) => treefern(v, l) };

/** Flax and toetoe: strap leaves arching up and out of one crown; toetoe adds its pale plumes. */
export function straps(seed, n, h, cols, plumes = 0) {
  const rand = randomSequence(seed), b = new Builder();
  for (let k = 0; k < n; k++) { const a = k * 2.399 + rand() * .3, t = .12 + (k / n) * .7; b.add(cone(.07, h * (.75 + rand() * .4), 3), M(Math.cos(a) * .12, .02, Math.sin(a) * .12, 1, 1, .35, a, 0, t), cols[k % cols.length], .1, rand); }
  for (let k = 0; k < plumes; k++) { const a = k * 2.2, x = Math.cos(a) * .3, z = Math.sin(a) * .3, H = h * (1.35 + rand() * .3); b.add(cyl(.012, .018, H, 3), M(x, 0, z), '#b8a878'); b.add(blob(0), M(x + .08, H + .22, z, .11, .42, .11, 0, 0, -.18), ['#f1e6c8', '#e6d6b0'][k % 2], .06, rand); }
  return b.build();
}
/** Lupins: a low ruff of palmate leaves and tapering spires, the top of each still pale in bud. */
export function lupin(seed, n, cols) {
  const rand = randomSequence(seed), b = new Builder();
  for (let k = 0; k < 6; k++) { const a = k * 1.05 + rand() * .4; b.add(blob(0), M(Math.cos(a) * .22, .2 + rand() * .06, Math.sin(a) * .22, .2, .07, .2, a), ['#5d8a44', '#6b9a4e', '#527c3e'][k % 3], .1, rand); }
  for (let k = 0; k < n; k++) {
    const a = k * 2.399 + rand(), d = .06 + .3 * Math.sqrt(k / n), h = .52 + rand() * .3, x = Math.cos(a) * d, z = Math.sin(a) * d, c = cols[k % cols.length];
    b.add(cyl(.01, .013, h * .5, 3), M(x, 0, z), '#6b8a4a'); b.add(cone(.05, h * .72, 5), M(x, h * .38, z, 1, 1, 1, rand() * 6), c[0], .1, rand); b.add(cone(.026, h * .26, 4), M(x, h * .92, z), c[1]);
  }
  return b.build();
}
/** A crown of ferns: fronds arching from the centre, ankle to knee high. */
export function ferns(seed, n, r, cols) {
  const rand = randomSequence(seed), b = new Builder();
  for (let k = 0; k < n; k++) { const a = k * 2.399 + rand() * .3, t = .75 + rand() * .35; b.add(cone(.15, r * (.85 + rand() * .3), 4), M(0, .05, 0, 1, 1, .22, a, 0, t), cols[k % cols.length], .12, rand); }
  return b.build();
}

function build() {
  const geos = {}, tree = (name, make) => { for (const lod of [0, 1, 2]) geos[`${name}${['', '-lod', '-far'][lod]}`] = make(lod); };
  const V = PACK_META.aotearoa.variants;
  Object.entries(BROAD).forEach(([name, o], s) => { for (let v = 0; v < V[name]; v++) tree(`${name}${v}`, (l) => broadleaf(13900 + s * 31 + v, o, l)); });
  for (const [name, f] of Object.entries(FORMS)) for (let v = 0; v < V[name]; v++) tree(`${name}${v}`, (l) => f(v, l));
  const P = ['#6a4fb0', '#b9a6dc'], Q = ['#d0609c', '#f0bcd4'], W = ['#f2ead8', '#f7f4ea'], Y = ['#e8bc3a', '#f2dc84'], B = ['#3f5cb8', '#a3b4e4'];
  return Object.assign(geos, {
    matagouri: mound(14001, 13, .85, 1.25, ['#6d664a', '#7c7352', '#5d573f', '#847a58']), koromiko: mound(14002, 12, .8, 1.1, ['#5a7a40', '#66884a', '#4c6a38'], ['#f1ecf4', '#d9cdea']), tarata: mound(14003, 13, 1.15, 2.3, ['#4f6e38', '#5c7c42', '#446130']),
    harakeke: straps(14011, 22, 1.7, ['#5d7a44', '#6b8a4c', '#4f6c3c', '#7d9656']), toetoe: straps(14012, 16, 1.1, ['#8a9a5a', '#9aa868', '#b0a86c'], 5),
    wi: grass(14021, .78, ['#d0ad60', '#dcbc74', '#bb9750', '#e4cc8c']), wikura: grass(14022, .9, ['#c08a50', '#cf9d62', '#a87642', '#d8b074']), karaehe: grass(14023, .28, ['#a9a566', '#bcb276', '#959656']), patiti: grass(14024, .3, ['#7c9c4c', '#8aaa58', '#6c8c42']),
    piupiu: ferns(14031, 11, .85, ['#4f7c38', '#5c8c42', '#436c30', '#6d9a4c']), kiokio: ferns(14032, 9, .6, ['#6a9446', '#7aa452', '#b0764a']),
    rupi: lupin(14041, 7, [P, P, B]), rupimix: lupin(14042, 7, [Q, P, W, Q]), rupikowhai: lupin(14043, 6, [Y, W, P]), tikumu: flower(14044, 9, .34, '#7f9a5a', ['#f7f5ee', '#fbfaf4'], .075),
    toka0: boulder(14051, .8, '#8f9290'), toka1: boulder(14052, 1.5, '#7f8382'), karaka0: boulder(14053, .9, '#5a5f54'), karaka1: boulder(14054, 1.7, '#4c5249'),
  });
}

export function makeAotearoaPack(opts = {}) { return withSmooth(opts.smooth, build); }
