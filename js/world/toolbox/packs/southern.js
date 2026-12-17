// Regional pack "southern" (first used by the Australia row: Twelve Apostles, Silverton, Falls Creek, Sydney; see ./meta.js).
// South-east Australia: alpine ash, red gum, snow gum and tree ferns; the outback's mulga, saltbush, bluebush and spinifex; coast tea-tree
// and banksia; Norfolk Island pines and Moreton Bay figs in town; wattle, bottlebrush, waratah, everlastings; limestone, ironstone, granite.
// [australia, 17 Dec 2026]
import { PACK_META } from './meta.js';
import { withSmooth, Builder, M, cyl, cone, blob } from '../core/model-builder.js';
import { randomSequence } from '../core/random.js';
import { mound, grass, flower, boulder } from './italia.js';
import { bush, tuft } from './kaap.js';
import { treefern } from '../vegetation/andes-forms.js';
import { alpineash, redgum, snowgum, mulga, norfolk, fig } from '../vegetation/southern-forms.js';

const FORMS = { alpineash, redgum, snowgum, mulga, norfolk, fig, ponga2: (v, l) => treefern(v, l) };

/** A candle or a brush: banksia, bottlebrush, waratah — upright flower heads on a leafy bush. */
const candle = (P, h, r) => (b, x, y, z, rand) => { b.add(cyl(r * .8, r, h, 6), M(x, y, z), P[0], .1, rand); b.add(blob(0), M(x, y + h, z, r * .8, r * .6, r * .8), P[1] || P[0]); };
/** Spinifex: a prickly, pale, round hummock. */
function hummock(seed, r, cols) {
  const rand = randomSequence(seed), b = new Builder(); b.add(blob(1), M(0, r * .22, 0, r * .72, r * .42, r * .72, rand() * 6), cols[0], .1, rand);
  for (let k = 0; k < 46; k++) { const y = 1 - 1.05 * (k + .5) / 46, q = Math.sqrt(Math.max(0, 1 - y * y)), a = k * 2.399; b.add(cone(.02, r * (.5 + rand() * .25), 3), M(Math.cos(a) * q * r * .6, r * (.2 + y * .4), Math.sin(a) * q * r * .6, 1, 1, 1, a, 0, Math.acos(Math.max(-1, Math.min(1, y))) * .9), cols[k % cols.length], .12, rand); }
  return b.build();
}

function build() {
  const geos = {}, tree = (name, make) => { for (const lod of [0, 1, 2]) geos[`${name}${['', '-lod', '-far'][lod]}`] = make(lod); };
  const V = PACK_META.southern.variants; for (const [name, f] of Object.entries(FORMS)) for (let v = 0; v < V[name]; v++) tree(`${name}${v}`, (l) => f(v, l));
  return Object.assign(geos, {
    wattle: mound(16001, 13, 1.3, 2.4, ['#6c7850', '#7a865c', '#5e6a46'], ['#f0c62e', '#f6d450', '#e8b81e', '#f0c62e']), banksia: bush(16002, 10, .95, 1.7, ['#5f7450', '#6d825c', '#526644'], 6, candle(['#d8a83a', '#b8862a'], .26, .075)), bottlebrush: bush(16003, 10, .9, 1.8, ['#66804e', '#74905a', '#587042'], 8, candle(['#d0302e', '#e04a3e'], .24, .06)),
    waratah: bush(16004, 8, .7, 1.5, ['#4f6e3e', '#5c7c48', '#446034'], 4, candle(['#c81e34', '#e0344a'], .13, .11)), teatree: tuft(16005, 46, 1.2, 1.6, ['#5a6a48', '#687854', '#4e5c3e'], ['#f2ece4', '#f6f0ea']), coastbush: mound(16006, 12, 1.15, 1.1, ['#66705a', '#747e66', '#59634e']),
    saltbush: tuft(16011, 40, .85, .75, ['#9aa698', '#a8b2a4', '#8b988a']), bluebush: tuft(16012, 34, .6, .5, ['#a4b2b0', '#b2bebc', '#94a3a2']), spinifex0: hummock(16013, .75, ['#b8ad6a', '#c8bc7a', '#a89c5c', '#d4c888']), spinifex1: hummock(16014, 1.1, ['#b0a664', '#c4b876', '#a29858']), heath: tuft(16015, 32, .55, .55, ['#6a7a4c', '#788858', '#5e6c42'], ['#e4a4b4', '#f2e8e4']),
    kangaroograss: grass(16021, .72, ['#b88a54', '#c49a62', '#a87c48', '#cba86e']), tussock: grass(16022, .55, ['#a8a868', '#b6b476', '#98985a']), lawn: grass(16023, .24, ['#7c9050', '#889c5c', '#70844a']), drygrass: grass(16024, .42, ['#d0bc82', '#dcc890', '#c2ae74']),
    everlasting: flower(16031, 14, .32, '#8a9468', ['#f2c62e', '#f6d658', '#f8f4e6'], .055), desertpea: flower(16032, 9, .16, '#8a9a7a', ['#d0201e', '#c01818', '#241a18'], .085), paperdaisy: flower(16033, 13, .28, '#8a9468', ['#f8f5ea', '#f8f5ea', '#f4c8d2'], .055),
    limestone0: boulder(16041, .9, '#d8b98a'), limestone1: boulder(16042, 1.7, '#cba878'), ironstone0: boulder(16043, .7, '#9c5a3a'), ironstone1: boulder(16044, 1.4, '#8c4e32'), tor0: boulder(16045, 1.1, '#a8a298'), tor1: boulder(16046, 2.2, '#9a948a'),
  });
}

export function makeSouthernPack(opts = {}) { return withSmooth(opts.smooth, build); }
