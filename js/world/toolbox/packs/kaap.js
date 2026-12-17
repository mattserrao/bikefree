// Regional pack "kaap" (first used by the South Africa row: Cape Point, Franschhoek Pass, Swartberg Pass, Chapman's Peak; see ./meta.js).
// The Western Cape: fynbos — proteas, pincushions, restios, heaths —, blue gums, milkwoods and silver trees; the Karoo's sweet thorn,
// aloes, spekboom and grey bush; arums, agapanthus and carpets of vygies; sandstone, red quartzite and round Atlantic granite.
// Pines, oaks and cypresses are the "italia" pack's. [south africa, 17 Dec 2026]
import { PACK_META } from './meta.js';
import { withSmooth, Builder, M, cyl, cone, blob } from '../core/model-builder.js';
import { randomSequence } from '../core/random.js';
import { mound, grass, flower, boulder } from './italia.js';
import { bloekom, soetdoring, silwerboom, melkhout } from '../vegetation/kaap-forms.js';

const FORMS = { bloekom, soetdoring, silwerboom, melkhout };

/** A flowering fynbos bush: a leafy dome carrying big heads. `head(b, x, y, z, rand)` draws one. */
function bush(seed, n, r, h, leaf, heads, head) {
  const rand = randomSequence(seed), b = new Builder();
  for (let k = 0; k < n; k++) { const a = k * 2.4, d = r * Math.sqrt(k / n) * .75; b.add(blob(0), M(Math.cos(a) * d, h * (.58 - k / n * .24), Math.sin(a) * d, r * .42, h * .4, r * .42, rand() * 6), leaf[k % leaf.length], .14, rand); }
  for (let k = 0; k < heads; k++) { const a = k * 2.399 + rand() * .4, d = r * .82 * Math.sqrt((k + .4) / heads); head(b, Math.cos(a) * d, h * (1.02 - .36 * (d / r) ** 2), Math.sin(a) * d, rand); }
  return b.build();
}
const king = (P, C, s = 1) => (b, x, y, z, rand) => {   // a goblet of stiff pointed bracts round a pale dome
  for (let k = 0; k < 9; k++) { const a = k / 9 * 6.283; b.add(cone(.05 * s, .26 * s, 3), M(x, y, z, 1, 1, .5, a, 0, .62), P[k % P.length], .08, rand); }
  b.add(blob(0), M(x, y + .07 * s, z, .085 * s, .085 * s, .085 * s), C);
};
const pin = (P, s = 1) => (b, x, y, z, rand) => {   // a pincushion: a ball of curved pins
  b.add(blob(0), M(x, y + .05 * s, z, .1 * s, .085 * s, .1 * s), P[0]);
  for (let k = 0; k < 12; k++) { const t = 1 - 1.2 * (k + .5) / 12, q = Math.sqrt(1 - t * t), a = k * 2.399; b.add(cone(.013 * s, .16 * s, 3), M(x + Math.cos(a) * q * .06 * s, y + .05 * s + t * .05 * s, z + Math.sin(a) * q * .06 * s, 1, 1, 1, a, 0, Math.acos(Math.max(-1, Math.min(1, t)))), P[1 + k % (P.length - 1)], .08, rand); }
};
/** Cape reeds: a dense tussock of thin upright stems, tipped brown. */
function restio(seed, n, h, cols, tip) {
  const rand = randomSequence(seed), b = new Builder();
  for (let k = 0; k < n; k++) { const a = k * 2.399, d = .3 * Math.sqrt(k / n), t = d * .9 + rand() * .08, H = h * (.75 + rand() * .4); b.add(cone(.03, H, 3), M(Math.cos(a) * d, 0, Math.sin(a) * d, 1, 1, 1, a, 0, t), cols[k % cols.length], .12, rand); if (k % 2) b.add(cone(.035, H * .2, 3), M(Math.cos(a) * (d + H * .82 * Math.sin(t)), H * .8 * Math.cos(t), Math.sin(a) * (d + H * .82 * Math.sin(t)), 1, 1, 1, a, 0, t), tip); }
  return b.build();
}
/** The bitter aloe: a single stem in its skirt of dead leaves, a rosette of fat blades, candles of red flower. */
function aloe(seed, h, candles) {
  const rand = randomSequence(seed), b = new Builder(); b.add(cyl(.16, .2, h, 6), M(), '#8a7358', .1, rand); b.add(cyl(.3, .16, h * .8, 7), M(0, h * .12, 0), '#9a8260', .14, rand);
  for (let k = 0; k < 18; k++) { const a = k * 2.399, t = .25 + k / 18 * 1.15; b.add(cone(.075, .85, 4), M(0, h, 0, 1, 1, .5, a, 0, t), ['#7f9a82', '#8fa88e', '#6f8a74', '#a08a6a'][k % 4], .08, rand); }
  for (let k = 0; k < candles; k++) { const a = k * 2.1 + .4, x = Math.cos(a) * .22, z = Math.sin(a) * .22; b.add(cyl(.018, .03, .7, 4), M(x * .6, h + .1, z * .6), '#8a6a4a'); b.add(cone(.075, .55, 6), M(x * .7, h + .6, z * .7), ['#e0502a', '#d8401f', '#ee7a30'][k % 3], .08, rand); }
  return b.build();
}

function build() {
  const geos = {}, tree = (name, make) => { for (const lod of [0, 1, 2]) geos[`${name}${['', '-lod', '-far'][lod]}`] = make(lod); };
  const V = PACK_META.kaap.variants; for (const [name, f] of Object.entries(FORMS)) for (let v = 0; v < V[name]; v++) tree(`${name}${v}`, (l) => f(v, l));
  const F = ['#5f7646', '#6d8450', '#51683c', '#7a8d5a'], B = ['#6f7a58', '#7c8662', '#626c4c', '#8a8f6a'];
  return Object.assign(geos, {
    protea: bush(15001, 10, .85, 1.15, F, 6, king(['#e2849a', '#eda6b4', '#d46a84'], '#f4e6dc', 1.25)), suikerbos: bush(15002, 13, 1.15, 1.9, ['#6a8258', '#788f64', '#5a724a'], 9, king(['#f0cfae', '#e89a90', '#f4dfc0'], '#f7eedc', .8)),
    speldekussing: bush(15003, 11, 1, 1.15, F, 11, pin(['#d8641e', '#f0902c', '#f5b23c', '#e8742a'], 1.15)), kreupelhout: bush(15004, 13, 1.3, 1.9, ['#8a9a7c', '#97a688', '#7c8c6e'], 12, pin(['#e0b828', '#f2d23e', '#f5de66'], .95)),
    erica: mound(15011, 10, .55, .6, ['#6a7a4a', '#788856', '#5c6c40'], ['#d8608a', '#e88aaa', '#c84a78']), ericawit: mound(15012, 10, .6, .65, ['#6a7a4a', '#788856'], ['#f2ece6', '#e6d4da']), boegoe: mound(15013, 9, .7, .75, B, ['#e8dfe6']), renosterbos: mound(15014, 10, .65, .8, ['#8a8c72', '#97987c', '#7c7e64']),
    spekboom: mound(15015, 12, 1, 1.5, ['#7a9a4e', '#88a85a', '#6c8a44']), karoobos: mound(15016, 8, .45, .4, ['#8f8468', '#9c9074', '#7e745a', '#a49a7a']), brakbos: mound(15017, 10, .7, .8, ['#9aa292', '#a8ae9c', '#8a9282']),
    dekriet: restio(15021, 26, 1.25, ['#7c8c4a', '#8a9a56', '#6e7e40', '#9aa262'], '#8a6236'), besemriet: restio(15022, 20, .8, ['#8f9450', '#a0a25e', '#7e8444'], '#94643a'),
    aalwyn0: aloe(15031, 1.3, 4), aalwyn1: aloe(15032, 2.1, 5), aalwyn2: aloe(15033, .5, 2),
    rooigras: grass(15041, .7, ['#c08a56', '#cc9a64', '#b07a48', '#d4aa74']), kweek: grass(15042, .26, ['#8f9e50', '#9cab5c', '#a8ac64']), geelgras: grass(15043, .6, ['#d2b874', '#dec684', '#c4a862']),
    varklelie: flower(15051, 7, .55, '#4f7a3e', ['#f8f6ee', '#f8f6ee', '#f2d24a'], .075), agapant: flower(15052, 7, .75, '#5f8a48', ['#4f6ad0', '#6a84e0', '#8a9eea'], .12), vygie: flower(15053, 26, .13, '#7a8a5a', ['#e0409a', '#ee66b0', '#f2a03a', '#e0409a'], .06), botterblom: flower(15054, 14, .24, '#7a8a4a', ['#f2922e', '#f6b04a', '#f8f2e2'], .06),
    sandklip0: boulder(15061, .9, '#b5aa98'), sandklip1: boulder(15062, 1.7, '#a89d8a'), rooiklip0: boulder(15063, .9, '#b0704c'), rooiklip1: boulder(15064, 1.6, '#a06444'), graniet0: boulder(15065, 1.1, '#b9b0a2'), graniet1: boulder(15066, 2.4, '#aca395'),
  });
}

export function makeKaapPack(opts = {}) { return withSmooth(opts.smooth, build); }
