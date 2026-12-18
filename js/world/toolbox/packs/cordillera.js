// Regional pack "cordillera" (first used by Colombia's second set: Chicamocha, Alto de Letras, Valle de Cocora, Cartagena; see ./meta.js).
// The dry canyon of the Chicamocha (candelabra cactus, acacia, prickly pear, melon cactus, thorn scrub, red sandstone), the wax-palm valleys of the Quindío,
// the páramo at the Alto de Letras (frailejones, tussock grass, cushions) and the Caribbean shore (coconut palms, tropical almonds, bougainvillea).
// Stands beside the "andes" pack (the cloud forest, coffee, guadua, pasture). [colombia 2, 17 Dec 2026]
import { PACK_META } from './meta.js';
import { withSmooth, Builder, M, blob, cone } from '../core/model-builder.js';
import { randomSequence } from '../core/random.js';
import { mound, grass, flower, boulder } from './italia.js';
import { bush, tuft } from './kaap.js';
import { palmacera, frailejon, cardon, trupillo, cocotero, almendro } from '../vegetation/cordillera-forms.js';

const FORMS = { palmacera, frailejon, cardon, trupillo, cocotero, almendro };
const petal = (P, r) => (b, x, y, z, rand) => { b.add(blob(0), M(x, y, z, r, r * .7, r, rand() * 6), P[Math.floor(rand() * P.length)], .08, rand); };
/** Prickly pear: flat pads growing out of one another, red fruit along their tops. */
function tuna(seed, pads) {
  const rand = randomSequence(seed), b = new Builder(), T = [[0, 0, 0, 0]];
  for (let k = 0; k < pads; k++) { const [x, y, z, g] = T[Math.floor(rand() * Math.min(T.length, 1 + k * .7))], a = rand() * 6.283, t = (rand() - .5) * 1.1, h = .46 - g * .05, nx = x + Math.sin(t) * h * Math.cos(a), nz = z + Math.sin(t) * h * Math.sin(a), ny = y + Math.cos(t) * h; b.add(blob(1), M((x + nx) / 2, (y + ny) / 2 + .02, (z + nz) / 2, .2, h * .62, .07, a, 0, t * .7), ['#7f9a62', '#8ca870', '#728c56'][k % 3], .06, rand); T.push([nx, ny, nz, g + 1]); if (g > 0 && k % 3 === 1) b.add(blob(0), M(nx, ny + .06, nz, .05, .08, .05), '#c83a4a'); }
  return b.build();
}
/** A melon cactus: ribbed green balls with a red woolly cap. */
function melon() { const rand = randomSequence(18003), b = new Builder(); for (const [x, z, s] of [[0, 0, .24], [.42, .18, .17], [-.3, .34, .14]]) { b.add(blob(1), M(x, s * .7, z, s, s * .95, s), '#5f7f4c', .08, rand); for (let k = 0; k < 8; k++) { const a = k / 8 * 6.283; b.add(cone(.03, s * 1.5, 3), M(x + Math.cos(a) * s * .95, s * .05, z + Math.sin(a) * s * .95, 1, 1, 1, -a, 0, .18), '#8fa272'); } b.add(blob(0), M(x, s * 1.62, z, s * .4, s * .3, s * .4), '#c8553c'); } return b.build(); }
/** A cushion plant of the páramo, starred with small flowers. */
const bugambil = (seed, cols) => bush(seed, 13, 1.1, 1.9, ['#5a7a42', '#68884e', '#4c6c38'], 30, petal(cols, .13));

function build() {
  const geos = {}, tree = (name, make) => { for (const lod of [0, 1, 2]) geos[`${name}${['', '-lod', '-far'][lod]}`] = make(lod); };
  const V = PACK_META.cordillera.variants; for (const [name, f] of Object.entries(FORMS)) for (let v = 0; v < V[name]; v++) tree(`${name}${v}`, (l) => f(v, l));
  return Object.assign(geos, {
    tuna0: tuna(18001, 11), tuna1: tuna(18002, 19), melon: melon(), zarza: mound(18008, 11, 1.0, 1.0, ['#6c7a50', '#7b885a', '#5c6a44']), palito: tuft(18007, 34, .7, .8, ['#a08c68', '#b09c78', '#8c7858']), chite: tuft(18006, 40, .7, .9, ['#6f7a48', '#7f8a54', '#5f6a3e'], ['#f0c832', '#f4d64e']),
    cojin: mound(18005, 10, .55, .3, ['#7f9460', '#8ea36c', '#6f8452'], petal(['#f4f2ea', '#f0d860'], .03)), mortino: mound(18009, 10, .8, .9, ['#4f6a44', '#5e7a4f', '#7a5a4c']), hortensia: bush(18010, 10, .75, 1.0, ['#5f8a48', '#6e9a54', '#50783c'], 12, petal(['#7f9ad8', '#a8b8e8', '#b48ad0'], .15)),
    bugambil0: bugambil(18011, ['#d8287a', '#e84a92', '#c81e6a']), bugambil1: bugambil(18012, ['#e8622a', '#f07f3a', '#d84a6a']), geranio: flower(18021, 14, .4, '#5f8a3a', ['#e0303a', '#f05a6a', '#f4f2ec'], .07), botonoro: flower(18022, 14, .32, '#7a8c52', ['#f0c01e', '#f6d040'], .05), lupino: flower(18023, 12, .55, '#7a8c62', ['#6a62c0', '#8a80d8'], .06),
    pajonal: grass(18031, .85, ['#b8a566', '#c6b474', '#a4935a']), secano: grass(18032, .5, ['#cbb27c', '#d8c08c', '#b89e68']), paja: grass(18033, .34, ['#a8a05c', '#b8b06a', '#98904e']), cespedon: grass(18034, .3, ['#7fa04a', '#8cae54', '#709040']),
    arenisca0: boulder(18041, .8, '#b8764e'), arenisca1: boulder(18042, 1.7, '#a8663f'), caliza0: boulder(18043, .9, '#c0ab8c'), lava0: boulder(18044, .9, '#6f6a66'), lava1: boulder(18045, 1.8, '#625d5a'),
  });
}

export function makeCordilleraPack(opts = {}) { return withSmooth(opts.smooth, build); }
