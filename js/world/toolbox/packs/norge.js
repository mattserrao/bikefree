// Regional pack "norge" (first used by the Norway row: the Atlantic Road, Trollstigen, Dalsnibba, Lofoten; see ./meta.js). The fjord country:
// downy birch, rowan, grey alder and Scots pine; juniper and mountain willow, heather and bilberry; cotton grass, fireweed, harebells,
// buttercup meadows, bracken; lichened gneiss, and for a winter scene bare birches, frosted tussocks and snow drifts. [norway, 17 Dec 2026]
// The trees here are light stand-ins: a scene draws them as the grown species of vegetation/upstate-trees.js through its suite.trees map.
import { PACK_META } from './meta.js';
import { withSmooth, Builder, M, blob } from '../core/model-builder.js';
import { randomSequence } from '../core/random.js';
import { broadleaf, mound, grass, flower, boulder } from './italia.js';
import { lupin, ferns } from './aotearoa.js';
import { furu, vinterbjork, vintereik, snogran } from '../vegetation/norge-forms.js';

const BROAD = {
  bjork: { H: 11, R: 3, fork: .36, trunkR: .16, trunk: '#e6e2d6', colors: ['#7f9f4a', '#8fae56'] },
  rogn: { H: 7, R: 2.6, fork: .3, trunkR: .12, trunk: '#7c776c', colors: ['#5f8640', '#b8482a'] },
  older: { H: 9, R: 3, fork: .28, trunkR: .16, trunk: '#6f6a60', colors: ['#567a3c', '#648a46'] },
};
const FORMS = { furu, vinterbjork, vintereik, snogran };

/** A drift of snow: a low smooth swell, blue in its hollow. */
function drift(seed, r) {
  const rand = randomSequence(seed), b = new Builder();
  for (let k = 0; k < 4; k++) { const a = k * 1.7 + rand(), d = k ? r * .55 : 0; b.add(blob(1), M(Math.cos(a) * d, -.04, Math.sin(a) * d * .6, r * (k ? .6 : .95), r * (.2 + rand() * .08), r * (k ? .45 : .62), a), ['#f2f6fa', '#e6eef6', '#f7fafc'][k % 3], .03, rand); }
  return b.build();
}

function build() {
  const geos = {}, tree = (name, make) => { for (const lod of [0, 1, 2]) geos[`${name}${['', '-lod', '-far'][lod]}`] = make(lod); };
  const V = PACK_META.norge.variants;
  Object.entries(BROAD).forEach(([name, o], s) => { for (let v = 0; v < V[name]; v++) tree(`${name}${v}`, (l) => broadleaf(14900 + s * 31 + v, o, l)); });
  for (const [name, f] of Object.entries(FORMS)) for (let v = 0; v < V[name]; v++) tree(`${name}${v}`, (l) => f(v, l));
  return Object.assign(geos, {
    einer: mound(15001, 12, .7, 1.5, ['#4f6a4c', '#5c7856', '#435c42']), vier: mound(15002, 13, .95, 1.2, ['#7f9468', '#8fa478', '#6c8258']), lyng: mound(15003, 13, .55, .42, ['#5a5a38', '#6a6640', '#4c4e32'], ['#a8568c', '#b86a9c', '#8f4a7c']), blabar: mound(15004, 12, .5, .34, ['#5c8040', '#6c904a', '#4c6e36']),
    gress: grass(15011, .34, ['#86a850', '#96b65e', '#769844']), eng: grass(15012, .62, ['#9aae58', '#aabb66', '#8a9e4c', '#c2b66e']), strandrug: grass(15013, .85, ['#9fae84', '#b0bb92', '#8d9d74', '#c9bd8a']), bregne: ferns(15014, 10, .8, ['#6a9440', '#7aa44c', '#588236']),
    myrull: flower(15021, 12, .42, '#8a9a5c', ['#f7f6f0', '#fbfaf6'], .07), geitrams: lupin(15022, 6, [['#c24a94', '#e6a8cc'], ['#b8408a', '#dc98c2']]), blaklokke: flower(15023, 11, .32, '#6f8f4a', ['#6f7fd0', '#8494dc'], .045), smorblomst: flower(15024, 14, .36, '#7a9a4a', ['#f2cf2e', '#ecc624'], .04),
    frostgress: grass(15031, .42, ['#e9eef0', '#f4f7f8', '#dde4e8', '#ffffff']), sno0: drift(15041, .9), sno1: drift(15042, 1.7),
    stein0: boulder(15051, .8, '#8d8f8c'), stein1: boulder(15052, 1.6, '#7d807c'), svaberg: boulder(15053, 2.2, '#a09c94'),
  });
}

export function makeNorgePack(opts = {}) { return withSmooth(opts.smooth, build); }
