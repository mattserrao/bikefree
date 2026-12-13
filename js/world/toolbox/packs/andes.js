// Regional pack "andes" (first used by KM 18; see ./meta.js): the Valle del Cauca's slopes above Cali — the dry west
// hills (guinea-grass pasture, guamo and samán in the gullies, guadua along every stream), the cloud forest from about
// 1,700 m (roble andino, encenillo, yarumo, tree ferns, eucalyptus and pine plantations by KM 18) and the town and finca
// edge (royal palms, plantain, guayacán and gualanday in flower). Plus the understory (heliconia, bracken, elephant ear,
// fique, coffee bushes), andesite boulders, and the roadside: a Virgin's grotto, barbed-wire fences on living posts and
// black water tanks. [km18, 12 Dec]
// The trees here are light stand-ins: a scene draws them as the grown species and modelled forms of
// vegetation/upstate-trees.js ({ andes: true }) through its suite.trees map, as Alpe d'Huez does with the Alps pack.
import { randomSequence } from '../core/random.js';
import { PACK_META } from './meta.js';
import { Builder, M, cyl, cone, blob, box, withSmooth } from '../core/model-builder.js';
import { MOUNTAIN_BUILDERS as B, SURFACE } from './northern-rockies.js';
import { palm as palmForm, treefern as fernForm, guadua as guaduaForm, platano as platanoForm, yarumo as yarumoForm } from '../vegetation/andes-forms.js';

const { BARK, LEAF } = SURFACE;

/** A stand-in broadleaf: trunk and a few crown masses (the suite draws the grown tree). */
function broadleaf(seed, o, lod) {
  const rand = randomSequence(seed), b = new Builder(), H = o.H, R = o.R;
  b.as(BARK).add(cyl(o.trunkR * .5, o.trunkR, H * o.fork, lod ? 4 : 6), M(), o.trunk).as(LEAF || 0);
  const n = lod === 2 ? 2 : lod ? 3 : 5;
  for (let k = 0; k < n; k++) {
    const a = k * 2.4 + rand(), d = k ? R * .45 : 0;
    b.add(blob(lod ? 0 : 1), M(Math.cos(a) * d, H * (o.fork + (1 - o.fork) * .5), Math.sin(a) * d, R * .62, H * (1 - o.fork) * .42, R * .62), o.colors[k % o.colors.length], .12, rand);
  }
  return b.build();
}
const BROAD = {
  saman: { H: 16, R: 12, fork: .3, trunkR: .7, trunk: '#5a4e42', colors: ['#4f7733', '#58803a'] },
  guamo: { H: 11, R: 5.5, fork: .3, trunkR: .32, trunk: '#5d554b', colors: ['#2f5a2c', '#376331'] },
  roble: { H: 24, R: 6.5, fork: .4, trunkR: .5, trunk: '#4a423a', colors: ['#2c4f2c', '#33582f'] },
  encenillo: { H: 14, R: 5, fork: .35, trunkR: .3, trunk: '#5b4a3e', colors: ['#3c5e34', '#56603a'] },
  eucalipto: { H: 28, R: 4, fork: .55, trunkR: .38, trunk: '#c9c2b0', colors: ['#6f8a74', '#7a957d'] },
  mango: { H: 10, R: 5.5, fork: .28, trunkR: .36, trunk: '#4e443a', colors: ['#1f4224', '#264a28'] },   // [km18 realism] yard trees
  guayabo: { H: 6, R: 3.5, fork: .25, trunkR: .16, trunk: '#9a7a5a', colors: ['#5a7a38', '#64843e'] },
  guayacan: { H: 13, R: 6, fork: .32, trunkR: .34, trunk: '#5e544a', colors: ['#f2c418', '#e8b912'] },
  gualanday: { H: 14, R: 6.5, fork: .32, trunkR: .34, trunk: '#5a5048', colors: ['#6f8a4a', '#9a8cb8'] },
};

// ---- understory and ground cover ----
function heliconia() {
  // heliconia: tall paddle leaves and hanging red-and-yellow bracts (the gullies, the fincas' gardens)
  const rand = randomSequence(9701), b = new Builder();
  for (let k = 0; k < 6; k++) { const a = k * 2.4 + rand(); b.add(cyl(.02, .03, 1.5, 3), M(Math.cos(a) * .2, 0, Math.sin(a) * .2, 1, 1, 1, a, 0, .15), '#5d7c38'); b.add(blob(0), M(Math.cos(a) * .55, 1.55, Math.sin(a) * .55, .55, .06, .2, -a), ['#4f7a32', '#5a8637'][k % 2], .1, rand); }
  for (let k = 0; k < 3; k++) { const a = k * 2.1; for (let j = 0; j < 4; j++) b.add(cone(.07, .22, 3), M(Math.cos(a) * .15, 1.3 - j * .2, Math.sin(a) * .15, 1, 1, 1, a, 0, Math.PI), j % 2 ? '#e8b730' : '#d8322a'); }
  return b.build();
}
function helecho() {
  // bracken on the cut banks: a knee-high spray of fronds
  const rand = randomSequence(9711), b = new Builder();
  for (let k = 0; k < 9; k++) { const a = k * 2.4 + rand(); b.add(blob(0), M(Math.cos(a) * .35, .45, Math.sin(a) * .35, .5, .08, .22, -a, 0, .4), ['#5a7d36', '#668a3c', '#4f7030'][k % 3], .12, rand); }
  return b.build();
}
function bore() {
  // elephant ear (bore): a few huge heart-shaped leaves on long stalks, waist high
  const rand = randomSequence(9721), b = new Builder();
  for (let k = 0; k < 5; k++) { const a = k * 2.4 + rand(); b.add(cyl(.02, .03, .9, 3), M(0, 0, 0, 1, 1, 1, a, 0, .35), '#6b8a40'); b.add(blob(0), M(Math.cos(a) * .4, 1, Math.sin(a) * .4, .45, .05, .38, -a, 0, .5), '#3f6e2c', .08, rand); }
  return b.build();
}
function fique() {
  // fique (Furcraea): a rosette of stiff grey-green swords, the old fibre crop of the Andes
  const rand = randomSequence(9731), b = new Builder();
  for (let k = 0; k < 18; k++) { const a = k * 2.4 + rand() * .3, t = .25 + (k / 18) * .9; b.add(cone(.07, 1.3, 3), M(0, .1, 0, 1, 1, 1, a, 0, t), ['#7d9070', '#86997a', '#71866a'][k % 3], .08, rand); }
  return b.build();
}
function bromelia() {
  // [km18 realism, 13 Dec] a ground bromeliad (Guzmania / Tillandsia on the cloud forest's banks): a cup of broad strap leaves,
  // green going wine-red at the heart, a scarlet flower spike in some
  const rand = randomSequence(9761), b = new Builder();
  for (let k = 0; k < 14; k++) { const a = k * 2.4 + rand() * .3, t = .35 + (k / 14) * .8; b.add(cone(.09, .75, 3), M(0, .04, 0, 1.6, 1, .5, a, 0, t), k < 5 ? ['#7a2a3a', '#8a3442'][k % 2] : ['#4f7a34', '#5a8a3a', '#46703a'][k % 3], .08, rand); }
  b.add(cone(.05, .5, 4), M(0, .2, 0), '#d8342a', .05, rand);
  return b.build();
}
function musgo() {
  // [km18 realism] moss cushions and the low fern-and-moss mat of the cloud forest floor and its road cuts
  const rand = randomSequence(9771), b = new Builder();
  for (let k = 0; k < 6; k++) b.add(blob(0), M((rand() - .5) * .7, 0, (rand() - .5) * .7, .35 + rand() * .25, .12 + rand() * .06, .35 + rand() * .25), ['#4a6a2a', '#56782e', '#3f5f28'][k % 3], .1, rand);
  return b.build();
}
function cafeto() {
  // a coffee bush: dark glossy, a little taller than a person, under the guamos
  const rand = randomSequence(9741), b = new Builder();
  b.as(BARK).add(cyl(.03, .05, .6, 4), M(), '#5d5048').as(0);
  for (let k = 0; k < 5; k++) b.add(blob(0), M((rand() - .5) * .5, .7 + k * .28, (rand() - .5) * .5, .55 - k * .07, .3, .55 - k * .07), ['#24472a', '#2b5030'][k % 2], .1, rand);
  return b.build();
}
function guinea(seed, tall, col) {
  // guinea grass (Megathyrsus): the dry hills' tall clumps, straw-gold in the dry months
  const rand = randomSequence(seed), b = new Builder();
  for (let k = 0; k < 14; k++) { const a = rand() * 6.28, t = .1 + rand() * .35; b.add(cone(.04, tall * (.7 + rand() * .5), 3), M((rand() - .5) * .3, 0, (rand() - .5) * .3, 1, 1, 1, a, 0, t), col[k % col.length], .1, rand); }
  return b.build();
}
function boulder(seed, s, color) {
  const rand = randomSequence(seed), b = new Builder();
  b.add(blob(1), M(0, s * .3, 0, s, s * .65, s * (.8 + rand() * .3), rand() * 6), color, .2, rand);
  return b.build();
}

// roadside wildflowers: montbretia (lirio, orange sprays on every Andean cut bank), busy lizzie (besito, pink and red in
// the cloud forest's damp verges), white daisies and the yellow botoncillo (Bidens)
function flower(seed, n, h, stem, petals, size = .07) {
  const rand = randomSequence(seed), b = new Builder();
  for (let k = 0; k < n; k++) {
    const a = rand() * 6.28, d = rand() * .25, hh = h * (.7 + rand() * .5), t = (rand() - .5) * .3;
    b.add(cyl(.006, .01, hh, 3), M(Math.cos(a) * d, 0, Math.sin(a) * d, 1, 1, 1, a, 0, t), stem);
    b.add(blob(0), M(Math.cos(a) * d + Math.sin(t) * hh, hh, Math.sin(a) * d, size, size * .55, size), petals[k % petals.length]);
  }
  return b.build();
}

// ---- the roadside ----
function gruta() {
  // a Virgin's grotto: a small whitewashed niche on a stepped plinth, a blue-and-white figure, plastic flowers
  const b = new Builder();
  b.add(box(1.3, .5, .9), M(), '#bdb6a8');
  b.add(box(1.1, 1.6, .8), M(0, .5, 0), '#f1efe8');
  b.add(box(.7, 1.1, .1), M(0, .75, .36), '#5d87b8');   // the niche (sky blue inside)
  b.add(cyl(.09, .14, .7, 6), M(0, .8, .3), '#f4f2ec');  // the figure
  b.add(blob(0), M(0, 1.6, .3, .08, .09, .08), '#f4f2ec');
  b.add(box(1.2, .12, .9), M(0, 2.1, 0), '#9a4a36');     // a little tiled roof
  for (const x of [-.4, .4]) b.add(blob(0), M(x, .6, .48, .14, .12, .1), x < 0 ? '#e0405a' : '#f0c040');
  return b.build();
}
function cerca() {
  // 6 m of fence: living posts (matarratón, sprouting at the top) and three strands of barbed wire
  const rand = randomSequence(9801), b = new Builder();
  for (let k = 0; k < 3; k++) { b.add(cyl(.06, .08, 1.5, 4), M(k * 3 - 3, 0, 0), '#6a5a48'); b.add(blob(0), M(k * 3 - 3, 1.65, 0, .4, .3, .4), '#5a8237', .15, rand); }
  for (const y of [.45, .85, 1.2]) b.add(box(6, .015, .015), M(0, y, 0), '#5b5650');
  return b.build();
}
function tanque() {
  // the black plastic water tank on every roof and finca stand (1,000 litres)
  const b = new Builder();
  b.add(cyl(.55, .5, 1.1, 10), M(), '#1e2124');
  b.add(cone(.56, .18, 10), M(0, 1.1, 0), '#25282c');
  return b.build();
}

// [ascenso polish, 12 Dec] the road furniture the settlement planner places by name (structures/settlement.js): the
// Valle's grey concrete electricity poles (wires at 9.35 m: Settlement._wires) and galvanised W-beam guardrail on
// steel posts where the road runs above a drop
function poste() {
  const b = new Builder();
  b.add(cyl(.11, .19, 11, 8), M(0, -.6, 0), '#a8a59d');
  b.add(box(2.2, .14, .14), M(0, 9.1, 0), '#9c998f');
  for (const x of [-1, 0, 1]) b.add(cyl(.05, .06, .22, 6), M(x, 9.24, 0), '#d8dcd8');
  // [km18 realism, 13 Dec] the street light: a galvanised arm curving up and out over the road (the owner's photo), its
  // lamp head at the end — not a short straight bracket
  const arm = [[-.12, 7.6, 0], [-.45, 8.1, 0], [-.95, 8.45, 0], [-1.5, 8.6, 0], [-1.95, 8.62, 0]];   // (−X: toward the road for the left-side poles, settlement.js)
  for (let k = 0; k < arm.length - 1; k++) {
    const [x0, y0, z0] = arm[k], [x1, y1, z1] = arm[k + 1], L = Math.hypot(x1 - x0, y1 - y0, z1 - z0);
    b.add(cyl(.035, .04, L, 6), M(x0, y0, z0, 1, 1, 1, 0, 0, Math.atan2(-(x1 - x0), y1 - y0)), '#9aa0a5');
  }
  b.add(box(.55, .1, .22), M(-2.1, 8.52, 0), '#7d8388');   // the lamp head
  b.add(box(.4, .02, .16), M(-2.1, 8.5, 0), '#f2ecd8');   // its lens
  return b.build();
}
function defensa() {
  // one 4 m bay: an I-section steel post and the W-beam (two rounded ribs), x across, z along
  const b = new Builder();
  b.add(box(.1, .95, .14), M(0, -.25, 0), '#7d8184');
  b.add(box(.05, .14, 4.1), M(-.11, .66, 2), '#c3c7c9');
  b.add(box(.05, .14, 4.1), M(-.11, .5, 2), '#b4b8ba');
  b.add(box(.03, .3, 4.1), M(-.08, .44, 2), '#a3a7a9');
  return b.build();
}

export function makeAndesPack(opts = {}) {
  return withSmooth(opts.smooth, () => buildAndes());
}

// [km18 feel, 13 Dec] plantation pine (Pinus patula), back by owner's request for Los Pinos only (vegetation.zones.stands):
// the Rockies' conifer builder, a soft light crown — as it was before the 13 Dec "no pines" pass
const pine = (v, lod) => B.conifer(9601 + v, { H: 24 + v * 3, R: 3, colors: ['#3f5f3a', '#486a40', '#36553a'], trunk: '#5e4636',
  trunkBase: .38, droop: .3, jag: .3, seg: 7, layers: 9, crown: .05, top: 'leader', under: 3 }, lod);

function buildAndes() {
  const geos = {};
  const tree = (name, make) => { for (const lod of [0, 1, 2]) geos[`${name}${['', '-lod', '-far'][lod]}`] = make(lod); };
  let s = 0;
  for (const [name, o] of Object.entries(BROAD)) { s++; for (let v = 0; v < PACK_META.andes.variants[name]; v++) tree(`${name}${v}`, (l) => broadleaf(9900 + s * 31 + v, o, l)); }
  for (let v = 0; v < 2; v++) tree(`palma${v}`, (l) => palmForm(v, l));
  for (let v = 0; v < 2; v++) tree(`sarro${v}`, (l) => fernForm(v, l));
  for (let v = 0; v < 2; v++) tree(`guadua${v}`, (l) => guaduaForm(v, l));
  for (let v = 0; v < 2; v++) tree(`platano${v}`, (l) => platanoForm(v, l));
  for (let v = 0; v < 2; v++) tree(`yarumo${v}`, (l) => yarumoForm(v, l));
  for (let v = 0; v < 2; v++) tree(`pino${v}`, (l) => pine(v, l));   // [km18 feel] Los Pinos only
  Object.assign(geos, {
    heliconia: heliconia(), helecho: helecho(), bore: bore(), fique: fique(), cafeto: cafeto(), bromelia: bromelia(), musgo: musgo(),
    guinea: guinea(9811, 1.4, ['#8c8f4e', '#9d995c', '#83884a'])   /* [ascenso polish] olive, straw */, guineaseca: guinea(9812, 1.3, ['#c2aa66', '#cdb672', '#b49c5a']),
    pastocorto: guinea(9813, .45, ['#6c7f40', '#788745']),
    lirio: flower(9831, 9, .65, '#5f8a3a', ['#e8622a', '#f07a30', '#d8521f'], .06), besito: flower(9832, 12, .3, '#4f7a32', ['#e84a8a', '#d8283a', '#f07ab0', '#f4f2ec'], .055),
    margarita: flower(9833, 10, .45, '#5f8a3a', ['#f4f2ea', '#f4f2ea', '#f2d03a'], .06), botoncillo: flower(9834, 10, .5, '#5f8a3a', ['#f2c81e', '#f4f2ea'], .05),
    andesita0: boulder(9821, 1.1, '#7c7a72'), andesita1: boulder(9822, 1.8, '#8a877e'),
    gruta0: gruta(), cerca0: cerca(), tanque0: tanque(), pole0: poste(), guardrail0: defensa(),
    // [ascenso polish, 12 Dec] the forest floor: fallen trunks, stumps and branches (the shared mountain builders), where
    // the roles had put grey boulders
    tronco0: B.log(0), tronco1: B.log(1), tocon: B.stump(1), rama: B.deadBranch(1),
  });
  return geos;
}
