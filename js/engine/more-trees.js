// More kinds of tree for the engine: the new regions' (22 Dec 2026: Canary Islands, Arizona, Vietnam, East Africa, Brazil, Iceland,
// Britain) and the redwoods of Big Sur, which had fallen back to a hemlock. A tree that species.js has no name for is not drawn
// at all, so a new kind goes here: its row in KINDS, and a form if none of trees.js fits. Joined to the engine by one line in
// species.js and three in trees.js. Look at them: node tools/showcase/rshoot.mjs bigsur --line "t.jpg::redwood,saguaro::{}"
import { CANARY_KINDS, CANARY_FORMS, CANARY_BARK, CANARY_CROWNS } from './canary-trees.js';
import * as THREE from '../../vendor/three.js';
import { GUM_KINDS, GUM_FORMS, GUM_BARK, GUM_CROWNS } from './gum-trees.js';
import { NORTH_KINDS } from './north-trees.js';
import { ROCKIES_KINDS, ROCKIES_BARK, ROCKIES_FORMS } from './rockies-trees.js';
import { SKYISLAND_KINDS, SKYISLAND_BARK } from './skyisland-trees.js';
import { ICELAND_KINDS } from './iceland-trees.js';
import { PACIFIC_KINDS } from './pacific-trees.js';
import { WIND_KINDS, WIND_FORMS, WIND_BARK, WIND_CROWNS } from './wind-trees.js';
import { ANDES_KINDS } from './andes-trees.js';
import { PARAMO_KINDS, PARAMO_FORMS, PARAMO_BARK, PARAMO_CROWNS } from './paramo-trees.js';
import { PARK_KINDS, PARK_CROWNS, PARK_BARK } from './park-trees.js';
import { RAIN_KINDS, RAIN_CROWNS, RAIN_BARK } from './rain-trees.js';
import { PROVENCE_KINDS, PROVENCE_FORMS, PROVENCE_BARK, PROVENCE_CROWNS } from './provence-woods.js';
import { APPALACHIA_KINDS, APPALACHIA_BARK, APPALACHIA_CROWNS } from './appalachian-trees.js';
import { AVENUE_KINDS, AVENUE_FORMS, AVENUE_BARK, AVENUE_CROWNS } from './avenue-redwoods.js';
import { BRITISH_KINDS, BRITISH_BARK, BRITISH_CROWNS } from './british-trees.js';

const v3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), UP = v3(0, 1, 0), clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), GOLD = 2.39996;

/** name → [form, height, reach, leaves' colour (linear), 'bloom'?], as in species.js */
export const KINDS = {
  // California
  redwood: ['redwood', 44, 5.2, [.040, .078, .030]], giantredwood: ['redwood', 72, 7.6, [.038, .074, .029]], sequoia: ['redwood', 60, 7.2, [.046, .082, .036]],
  // Arizona
  saguaro: ['saguaro', 9, 2.0, [.092, .122, .066]], paloverde: ['paloverde', 6, 3.6, [.190, .235, .055]], ocotillo: ['wands', 4.2, 1.9, [.080, .150, .040]],
  // Canary Islands
  pinocanario: ['canarypine', 24, 4.6, [.066, .112, .046]], drago: ['dragon', 8.5, 4.4, [.085, .135, .085]], cardonero: ['candelabra', 2.2, 1.6, [.105, .165, .075]],
  // East Africa
  umbrellathorn: ['thorn', 9, 7.2, [.092, .135, .036]], fevertree: ['fever', 16, 7.5, [.125, .185, .050]], euphorbia: ['candelabra', 9, 3.4, [.060, .108, .040]],
  // [cocora treatment, 23 Dec 2026] cattle country in the Andes, so that not every tree is a ball: the yarumo's pale open crown, the guamo's wide flat one, a small bent cloud-forest tree
  openyarumo: ['openyarumo', 14, 5.4, [.115, .165, .085]], guamoancho: ['acacia', 11, 7.4, [.044, .108, .026]], guadual: ['guadual', 19, 6, [.100, .168, .040]], nublado: ['cloudtree', 9, 5.4, [.052, .094, .032]],
  // Brazil, Vietnam
  araucaria: ['araucaria', 25, 6.2, [.030, .062, .028]], areca: ['palm', 13, 2.3, [.062, .130, .026]],
  // the Tian Shan's spruce, tall, narrow, almost black; Hunza's poplars and apricots in October
  tianshan: ['spire', 27, 2.15, [.021, .044, .022]], lombardy: ['column', 21, 1.32, [.50, .345, .040]], apricot: ['round', 8.5, 4.0, [.50, .185, .026]],
  // Sri Lanka's tea country: silver oak (grevillea), tall and thin, ferny leaves with a silver back
  silveroak: ['grevillea', 21, 2.7, [.105, .160, .085]],
  // the Bay of Kotor: downy oak and hornbeam kept low by wind and goats; the plateau's beech
  maquisoak: ['low', 5.2, 3.1, [.052, .076, .036]], karstbeech: ['round', 13, 5, [.050, .092, .030]],
  // Britain, Iceland
  rowan: ['round', 8.5, 3.2, [.105, .175, .042]], hawthorn: ['hawthorn', 5.4, 3.0, [.070, .130, .034]], dwarfbirch: ['low', 1.3, 1.3, [.084, .118, .040]],
  // Patagonia's lenga in April: slim, layered, small leaves
  lengagold: ['lenga', 12, 3.3, [.50, .262, .030]], lengared: ['lenga', 10, 2.9, [.400, .074, .020]],
  // the Emirates, Alaska
  // [haleakala treatment] Hawaiʻi's māmane in flower: a small crooked tree of the high slopes, yellow over grey-green (the pack's shrub has the name mamane)
  mamanetree: ['hawthorn', 5.2, 3.0, [.250, .232, .056]],
  ghaf: ['acacia', 9, 5.4, [.098, .124, .056]], blackspruce: ['taiga', 12, 1.15, [.034, .054, .027]],
};
export const KIND_ALIAS = [[/^redwood/, 'redwood'], [/^sequoia/, 'sequoia']];
/**
 * Planted by routes on main today and not drawn by the engine (found 22 Dec: hazel, alder scrub, willow and dwarf pine on some
 * twenty mountain routes, cedar and hemlock at Going-to-the-Sun, two of Central Park's trees, Hetch Hetchy's incense cedar and
 * sugar pine shown as hemlock). Not switched on here, because it changes finished routes: add it to KINDS to do so.
 */
export const LOST = {
  hazel: ['low', 4.5, 2.6, [.090, .165, .036]], greenalder: ['low', 2.6, 2.0, [.066, .130, .032]], awillow: ['low', 1.8, 1.5, [.120, .160, .080]], pinmugo: ['low', 2.2, 2.2, [.036, .070, .028]],
  cedar: ['spire', 26, 4.0, [.050, .092, .032]], whemlock: ['spire', 24, 3.4, [.036, .068, .026]], incense: ['spire', 27, 3.4, [.056, .094, .034]], sugarpine: ['pine', 32, 6, [.048, .084, .040]],
  scarlet: ['round', 18, 5.6, [.333, .072, .022]], late: ['round', 19, 6, [.100, .150, .032]], elia: ['low', 5.5, 3.1, [.211, .256, .159]], kyparissi: ['column', 14, 1.2, [.030, .058, .022]], platanos: ['round', 18, 7, [.110, .180, .040]],
};

/** crowns drawn by trees.js' own clump grower */
export const CROWNS_MORE = {
  cloudtree: { bare: .30, env: (t) => (t < .35 ? .7 + t * .85 : 1 - ((t - .35) / .72) ** 2 * .72), clumps: 15, per: 40, spray: 'small', size: .30, bend: .20, trunk: .026, flat: .58, stems: 3 },
  openyarumo: { bare: .50, env: (t) => (t < .3 ? .55 + t * 1.5 : Math.sqrt(Math.max(0, 1 - ((t - .3) / .78) ** 2))), clumps: 13, per: 34, spray: 'broad', size: .36, bend: .06, trunk: .012, flat: .55 },
  grevillea: { bare: .34, env: (t) => Math.sin(Math.PI * (.22 + .66 * t)) ** .7 * (1.05 - .35 * t), clumps: 20, per: 30, spray: 'fine', size: .40, bend: .10, trunk: .015, flat: .85 },
  canarypine: { bare: .30, env: (t) => .55 + .62 * Math.sin(Math.PI * (.16 + .74 * t)) ** .8 * (1 - .45 * t), clumps: 24, per: 34, spray: 'long', size: .30, bend: .03, trunk: .016, flat: .66 },
  paloverde: { bare: .26, env: (t) => Math.sin(Math.PI * (.20 + .70 * t)) ** .7, clumps: 17, per: 34, spray: 'fine', size: .25, bend: .14, trunk: .030, flat: .74 },
  lenga: { bare: .30, env: (t) => (.42 + .62 * Math.sin(Math.PI * (.10 + .78 * t)) ** .8) * (.86 + .22 * Math.sin(t * 17.)), clumps: 24, per: 40, spray: 'small', size: .30, bend: .15, trunk: .017, flat: .50 },
  hawthorn: { bare: .22, env: (t) => Math.sin(Math.PI * (.16 + .76 * t)) ** .7, clumps: 17, per: 46, spray: 'small', size: .30, bend: .22, trunk: .032, flat: .72 },
};
/** a kind's own bark, where its form's will not do */
export const KIND_BARK = { safeda: ['#f6eeda', '#cfc3a8'], safedayoung: ['#f6eeda', '#cfc3a8'] };
export const BARK_MORE = { guadual: ['#8f9a4a', '#6b7a34'], cloudtree: ['#8b8272', '#57503f'], openyarumo: ['#b3aea2', '#827c70'], lenga: ['#8f887c', '#5d554a'], grevillea: ['#8d8375', '#564d43'], redwood: ['#80604f', '#4a352b'], thorn: ['#6e6052', '#40362d'], fever: ['#b9bd62', '#8b9546'], canarypine: ['#8a5238', '#4f3426'], paloverde: ['#8d9c45', '#65782f'], hawthorn: ['#7b7267', '#4a4339'], dragon: ['#a89f92', '#75695d'], candelabra: ['#7d7362', '#57503f'], araucaria: ['#6a4f41', '#3f2f28'], wands: ['#7d7a58', '#55523a'], saguaro: ['#7a6a4f', '#5a4c38'] };

/** A column along pts with `ribs` ridges (cacti, euphorbias): its colour is the leaves'. */
function ribbed(g, pts, w, ribs, S, H, tone = .5) {
  const X = v3(), Y = v3(), n = pts.length - 1; let q = null, side = null;
  for (let i = 0; i <= n; i++) {
    const d = v3().subVectors(pts[Math.min(i + 1, n)], pts[Math.max(i - 1, 0)]).normalize(); if (!side) side = Math.abs(d.y) > .9 ? v3(1, 0, 0) : v3().crossVectors(d, UP).normalize(); X.copy(side).addScaledVector(d, -side.dot(d)).normalize(); side = X.clone(); Y.crossVectors(d, X);
    const end = (n - i) / n, k = w(i / n), nq = [];
    for (let j = 0; j <= S; j++) { const a = (j / S) * 6.283, rib = .5 + .5 * Math.cos(a * ribs), o = v3().addScaledVector(X, Math.cos(a)).addScaledVector(Y, Math.sin(a)); nq.push(g.v(pts[i].clone().addScaledVector(o, k * (.86 + .16 * rib)), o.clone().addScaledVector(d, end < .12 ? .8 : .05).normalize(), j / S, i / n, [.42 + .58 * rib, tone + .22 * rib, 0, 1])); }
    if (q) for (let j = 0; j < S; j++) g.q(q[j], q[j + 1], nq[j + 1], nq[j]); q = nq;
  }
}
/** A big trunk with buttresses running up it. */
function fluted(g, line, rad, S, H, deep) {
  let q = null; line.forEach((p, i) => { const t = i / (line.length - 1), f = deep * (1 - t) ** 3, nq = []; for (let j = 0; j <= S; j++) { const a = (j / S) * 6.283, w = .5 * Math.cos(a * 6 + 1 + t * 1.6) + .3 * Math.cos(a * 11 + 2.2) + .2 * Math.cos(a * 17), k = rad[i] * (1 + f * w), c = Math.cos(a), s = Math.sin(a); nq.push(g.v(v3(p.x + c * k, p.y, p.z + s * k), v3(c + s * f * Math.sin(a * 6 + 1) * 1.6, .03, s - c * f * Math.sin(a * 6 + 1) * 1.6).normalize(), (j / S) * 3, p.y, [.42 + .42 * clamp(.5 + w), .5, clamp(p.y / H) ** 2 * .5, -1])); } if (q) for (let j = 0; j < S; j++) g.q(q[j], q[j + 1], nq[j + 1], nq[j]); q = nq; });
}

/** Africa's flat trees: a few stems spreading from low down into thin, wide layers of small leaves. layers: [height, reach, thickness, share] */
function parasol(g, { H, R, r, detail, SPRAY }, { stems, split, layers, leaf, size, rad }) {
  const near = detail === 0, ends = [], S = near ? 8 : 5, a0 = r() * 6.283, base = v3(0, H * split, 0); g.tube([v3(0, -.4, 0), v3(.05, H * split * .5, 0), base], [rad * 1.35, rad * 1.05, rad], near ? 11 : 6, .6, .7, H);
  for (let k = 0; k < stems; k++) { const a = a0 + (k / stems) * 6.283 + (r() - .5) * .5, [ly, lr] = layers[k % layers.length], d = R * lr * (.30 + .16 * r()), q = v3(Math.cos(a) * d, H * ly * .80, Math.sin(a) * d), m = base.clone().lerp(q, .5).add(v3(-Math.cos(a) * d * .16, 0, -Math.sin(a) * d * .16)); g.tube([base, m, q], [rad * .78, rad * .56, rad * .42], S, .6, 0, H);
    for (let j = 0; j < 4; j++) { const b = a + (j - 1.5) * .62 + (r() - .5) * .3, e = R * lr * (.62 + .30 * r()), z = v3(Math.cos(b) * e, H * (ly - .012), Math.sin(b) * e), c = q.clone().lerp(z, .5).addScaledVector(UP, H * .015); g.tube([q, c, z], [rad * .34, rad * .22, rad * .08], S - 2, .55, 0, H); ends.push(z); } }
  for (const [ly, lr, thick, share] of layers) { const n = Math.round([leaf, leaf * .26, leaf * .5][detail] * share), z = size * [1, 1.9, 1.4][detail]; for (let k = 0; k < n; k++) { const e = Math.sqrt((k + .5) / n), a = k * GOLD + r() * .5, edge = 1 + .13 * Math.sin(a * 5 + ly * 40) + .09 * Math.sin(a * 11 + 2), lump = Math.sin(a * 4 + e * 7 + ly * 30) * .5 + .5; if (r() < .10 + .22 * (1 - lump)) continue; const top = r(), p = v3(Math.cos(a) * e * R * lr * edge, H * ly + H * thick * ((1 - e * e) * .75 + (top - .5) * (.55 + .45 * lump)), Math.sin(a) * e * R * lr * edge), n1 = v3((r() - .5) * 1.3, .8 + .4 * r(), (r() - .5) * 1.3).normalize();
    g.card(p, n1, z * (.75 + .5 * r()), r() * 6.283, SPRAY.small, v3(Math.cos(a) * e * .55, .9, Math.sin(a) * e * .55).normalize(), clamp(.30 + .62 * top + .1 * e, .15, 1), r(), H); } }
}

/** form → (g: the growing mesh, o: { H, R, r (random), detail 0 near · 1 middle · 2 for the card, along, trunkLine, SPRAY }) */
export const FORMS = {
  // [cocora treatment, 23 Dec 2026] guadua: arching culms leafy to their very tips at every distance (trees.js' own bamboo leaves its far tips bare, and they stand out as spikes)
  guadual(g, { H, R, r, detail, along, SPRAY }) {
    const n = [15, 8, 12][detail], m = [17, 10, 16][detail]; for (let k = 0; k < n; k++) { const a = k * GOLD, d = Math.sqrt(k / n) * R * .32, h = H * (.72 + .3 * r()), c = Math.cos(a), s = Math.sin(a), L = Array.from({ length: 7 }, (_, i) => { const t = i / 6, o = d + R * .66 * t ** 2.6; return v3(c * o, h * (t - .10 * t ** 4), s * o); });
      g.tube(L, L.map((_, i) => .055 * (1 - .9 * i / 6) * H / 12), 5, .6, 0, H); for (let j = 0; j < m; j++) { const t = j === m - 1 ? 1 : .30 + .68 * (j + r()) / m, o = v3(r() - .5, r() * .5, r() - .5).normalize(); g.card(along(L, t).addScaledVector(o, t === 1 ? 0 : R * .2), o, R * (detail === 1 ? .38 : .28), r() * 6.283, SPRAY.long, v3(c * .7, .6, s * .7).normalize(), .35 + .6 * t, r(), H); } }
  },
  // a black spruce: a thin pole with short drooping boughs of uneven length, gaps in it, and a tufted top
  taiga(g, { H, R, r, detail, along, trunkLine, SPRAY }) {
    const line = trunkLine(H * .99, .014, r, 8), n = [150, 54, 110][detail], ph = r() * 9; g.tube(line, line.map((_, i) => H * .0095 * (1 - .82 * i / 8) + .01), detail === 0 ? 8 : 5, .7, .5, H);
    for (let k = 0; k < n; k++) { const u = (k + r()) / n, t = .07 + .91 * u, wob = .62 + .30 * Math.sin(u * 19 + ph) + .22 * Math.sin(u * 47 + ph * 2), top = Math.exp(-(((t - .93) / .045) ** 2)), L = R * Math.max(.16, (1.04 - .78 * t) * wob * (.65 + .6 * r()) + .26 * top), a = k * GOLD + (r() - .5), d = v3(Math.cos(a), -.42 + .55 * t + (r() - .5) * .3, Math.sin(a)).normalize(), p = along(line, t), ln = v3(d.x * .85, .6, d.z * .85).normalize(); for (const q of [.5, -.5]) g.bough(p, d, L, L * (detail === 1 ? .46 : .34), SPRAY.needle, ln, .36 + .5 * t * r() + .1, r(), H, .20 * (1 - t), q + (r() - .5) * .5); }
    const p = line.at(-1); for (let k = 0; k < 2; k++) g.card(v3(p.x, H * .985, p.z), v3(Math.cos(k * 1.57), 0, Math.sin(k * 1.57)), H * .022, 1.57, SPRAY.needle, UP, 1, .6, H, 1.1);
  },
  thorn: (g, o) => parasol(g, o, { stems: 4, split: .20, layers: [[.90, 1, .070, 1]], leaf: 1500, size: o.R * .085, rad: o.H * .026 }),
  fever: (g, o) => parasol(g, o, { stems: 5, split: .30, layers: [[.90, .74, .085, .34], [.76, 1, .080, .42], [.62, .80, .070, .24]], leaf: 1900, size: o.R * .088, rad: o.H * .020 }),
  redwood(g, { H, R, r, detail, along, trunkLine, SPRAY }) {
    const near = detail === 0, line = trunkLine(H * .99, .008, r, 12), tr = H * (.014 + .00030 * H), foot = H > 55 ? .40 : .30; line[0].y = -.6; line.splice(1, 0, line[0].clone().lerp(line[1], .10), line[0].clone().lerp(line[1], .34));
    fluted(g, line, line.map((p) => { const t = clamp(p.y / H); return tr * (1 - .93 * t ** .92) * (1 + .62 * Math.exp(-Math.max(0, p.y) / (tr * 1.5))); }), near ? 40 : 14, H, near ? .20 : .12);
    const n = Math.round([300, 120, 230][detail] * Math.min(1.5, H / 44)), bole = line.slice(2);
    for (let k = 0; k < n; k++) {   // (each bough on its own, not in rings: an old redwood's crown is ragged)
      const u = clamp(((k + r()) / n) ** .92), t = foot + (1 - foot) * u, ragged = .62 + .38 * Math.sin(u * 23 + Math.sin(u * 9) * 2), L = R * (.46 + .58 * Math.sin(Math.PI * clamp(.10 + u * .62)) ** 1.1) * (1 - u ** 2.8) * ragged * (.62 + .55 * r()) + .014 * H, a = k * GOLD + (r() - .5) * 1.1;
      const up = -.34 + .72 * u + (r() - .5) * .34, d = v3(Math.cos(a), up, Math.sin(a)).normalize(), l = L * (.72 + .4 * r()), p = along(bole, clamp((t * H - bole[0].y) / (H * .99 - bole[0].y))), ln = v3(d.x * .85, .60, d.z * .85).normalize(), ao = .34 + .5 * u ** .7 + .14 * r(), tn = r(), dr = .16 * (1 - u) - .05;
      if (detail !== 0 || l < 1.2) { for (const q of [.55, -.55]) g.bough(p, d, l, l * (detail === 1 ? .48 : .38), SPRAY.needle, ln, ao, tn, H, dr, q + (r() - .5) * .5); continue; }
      const at = (x) => p.clone().addScaledVector(d, l * x).addScaledVector(UP, -dr * l * x * x), s = v3(-d.z, 0, d.x); g.tube([p, at(.45), at(.85)], [tr * .05 + .03, .04, .012], 4, .5, 0, H);
      for (const q of [.5, -.5]) g.bough(at(.20), d.clone().addScaledVector(UP, -dr * .35).normalize(), l * .84, l * .24, SPRAY.needle, ln, ao, tn, H, dr * .6, q + (r() - .5) * .4);
      for (const [x, e, q] of [[.24, 1, .50], [.32, -1, .48], [.48, .8, .42], [.56, -.8, .38]]) g.bough(at(x), d.clone().addScaledVector(s, e * (.7 + .5 * r())).addScaledVector(UP, -.12 - dr * .5 + (r() - .5) * .3).normalize(), l * q * 1.15, l * .19, SPRAY.needle, ln, ao * (.7 + x * .5), tn, H, .12, e * -.35);
    }
    const top = line.at(-1); for (let k = 0; k < 3; k++) g.card(v3(top.x, H * .975, top.z), v3(Math.cos(k * 1.05), 0, Math.sin(k * 1.05)), H * .022, 1.57, SPRAY.needle, UP, 1, .6, H, 1.1);
  },
  saguaro(g, { H, R, r, detail }) {
    const near = detail === 0, S = near ? 44 : detail === 1 ? 12 : 24, ribs = near ? 11 : 6, up = (x, z, y0, h, n = 9) => Array.from({ length: n }, (_, i) => v3(x, y0 + h * [0, .16, .34, .52, .68, .82, .92, .975, 1][i], z)), w = (k) => (t) => k * (t > .97 ? .12 : t > .9 ? .72 : t > .8 ? .93 : .84 + .16 * Math.sin(Math.PI * clamp(t * .9 + .1)));
    ribbed(g, up(0, 0, -.25, H + .25), w(.30), ribs, S, H); const arms = 2 + Math.floor(r() * 3.4);
    for (let k = 0; k < arms; k++) { const a = k * 2.5 + r() * .7, y = H * (.30 + .20 * r()), d = R * (.42 + .22 * r()), h = H * (.24 + .24 * r()), c = Math.cos(a), s = Math.sin(a), P = []; for (let i = 0; i <= 5; i++) { const q = (i / 5) * 1.5708; P.push(v3(c * (.12 + (d - .12) * Math.sin(q)), y + d * .62 * (1 - Math.cos(q)) + .04 * i, s * (.12 + (d - .12) * Math.sin(q)))); } const e = P.at(-1); for (const t of [.3, .6, .84, .95, 1]) P.push(v3(e.x, e.y + h * t, e.z)); ribbed(g, P, (t) => .205 * (t > .985 ? .12 : t > .93 ? .74 : t < .1 ? .78 : 1), ribs, S, H); }
  },
  candelabra(g, { H, R, r, detail }) {
    const near = detail === 0, small = H < 4, trunk = small ? 0 : H * .30, n = small ? 22 : 34; if (trunk) g.tube([v3(0, -.3, 0), v3(.05, trunk * .5, 0), v3(.08, trunk * 1.15, .04)], [H * .040, H * .032, H * .028], near ? 10 : 6, .7, .5, H);
    for (let k = 0; k < n; k++) { if (detail === 1 && k % 2) continue; const a = k * GOLD + r() * .4, e = Math.sqrt((k + .5) / n), d = R * e * (.86 + .2 * r()), c = Math.cos(a), s = Math.sin(a), y0 = small ? -.1 : trunk * (.80 + .35 * (1 - e)), top = H * (1.0 - .30 * e * e) * (.90 + .13 * r()), low = y0 + (top - y0) * (small ? .12 : .30) * e; const P = [v3(c * d * .10, y0, s * d * .10), v3(c * d * .55, y0 + (low - y0) * .35, s * d * .55), v3(c * d * .92, low, s * d * .92)]; for (const t of [.35, .7, .92, 1]) P.push(v3(c * d, low + (top - low) * t, s * d)); ribbed(g, P, (t) => (small ? .055 : .115) * (detail === 1 ? 1.5 : 1) * (t > .97 ? .2 : t > .84 ? .8 : 1), 4, near ? 8 : 5, H, .3 + .3 * r()); }
  },
  dragon(g, { H, R, r, detail, SPRAY }) {
    const near = detail === 0, tips = [], S = near ? 9 : 5, y0 = H * .40; g.tube([v3(0, -.3, 0), v3(.06, y0 * .5, .03), v3(.02, y0, 0)], [H * .072, H * .054, H * .058], near ? 12 : 7, .6, .5, H);
    const fork = (p, d, L, rad, lv) => { const q = p.clone().addScaledVector(d, L), m = p.clone().lerp(q, .5).addScaledVector(UP, L * .04); g.tube([p, m, q], [rad, rad * .84, rad * .92], S - lv, .5 + lv * .1, 0, H); if (lv === 3) { tips.push([q, d]); return; } const n = lv ? 2 + (r() < .45 ? 1 : 0) : 5, a0 = r() * 6.283; for (let k = 0; k < n; k++) { const a = a0 + (k / n) * 6.283, x = v3().crossVectors(d, Math.abs(d.y) > .95 ? v3(1, 0, 0) : UP).normalize(), y = v3().crossVectors(d, x), w = lv ? .52 : .78; fork(q, d.clone().addScaledVector(x, Math.cos(a) * w).addScaledVector(y, Math.sin(a) * w).addScaledVector(UP, .16).normalize(), lv ? L * .80 : H * .155, rad * (lv ? .70 : .62), lv + 1); } };
    fork(v3(.02, y0 * .96, 0), UP.clone(), H * .035, H * .054, 0); let far = .1; for (const [p] of tips) far = Math.max(far, Math.hypot(p.x, p.z)); const k0 = (R * .84) / far, hi = 0; void k0; void hi;
    for (const [p, d] of tips) { const n = near ? 9 : detail === 1 ? 3 : 6, sz = R * (detail === 1 ? .27 : .205); for (let k = 0; k < n; k++) { const a = k * GOLD, o = v3(Math.cos(a) * .9, .35 + .5 * r(), Math.sin(a) * .9).addScaledVector(d, .4).normalize(), c = p.clone().addScaledVector(o, sz * .52).addScaledVector(UP, sz * .22); g.card(c, v3(-Math.sin(a), .25, Math.cos(a)).addScaledVector(o, .25).normalize(), sz * (.85 + .3 * r()), r() * .5, SPRAY.long, o.clone().addScaledVector(UP, .5).normalize(), .42 + .5 * clamp(o.y), r(), H); } }
  },
  araucaria(g, { H, R, r, detail, along, trunkLine, SPRAY }) {
    const near = detail === 0, line = trunkLine(H * .97, .008, r, 8); g.tube(line, line.map((_, i) => H * .0165 * (1 - .55 * i / 8)), near ? 12 : 6, .75, .4, H);
    const T = [[.79, .80, .13], [.86, 1.0, .125], [.92, .94, .085], [.97, .62, .055]];
    for (const [t, k, rise] of T) { const n = Math.round((detail === 1 ? 7 : 10) * (.55 + .45 * k)), a0 = r() * 6.283; for (let j = 0; j < n; j++) { const a = a0 + (j / n) * 6.283 + (r() - .5) * .28, L = R * k * (.84 + .24 * r()), c = Math.cos(a), s = Math.sin(a), b = along(line, t), P = [0, .35, .7, 1].map((u) => v3(b.x + c * L * u, b.y + H * (rise * u * u * .75 - .035 * Math.sin(u * 3.1)), b.z + s * L * u)); g.tube(P, [H * .0042, H * .0036, H * .003, H * .002], near ? 5 : 3, .5, 0, H);
      const m = near ? 8 : detail === 1 ? 3 : 5; for (let q = 0; q < m; q++) { const u = .66 + .42 * (q + r()) / m, p = P[2].clone().lerp(P[3], clamp((u - .7) / .3, -.2, 1.3)), o = v3(c * .5 + (r() - .5), .75 + .4 * r(), s * .5 + (r() - .5)).normalize(), z = R * (detail === 1 ? .27 : .185) * (.8 + .4 * r()); g.card(p.addScaledVector(o, z * .45), o, z, r() * 6.283, SPRAY.tuft, v3(c * .4, .9, s * .4).normalize(), .40 + .52 * clamp(o.y) * (.6 + .4 * u), r(), H); } } }
  },
  wands(g, { H, R, r, detail, along, SPRAY }) {
    const n = detail === 1 ? 9 : 17; for (let k = 0; k < n; k++) { const a = k * GOLD, e = Math.sqrt((k + .4) / n), h = H * (.80 + .24 * r()), w = R * e, L = Array.from({ length: 6 }, (_, i) => { const t = i / 5; return v3(Math.cos(a + t * .3) * w * t ** .8, h * t * (1 - .10 * e * t) - (i ? 0 : .15), Math.sin(a + t * .3) * w * t ** .8); }); g.tube(L, [.045, .040, .034, .028, .020, .010], detail ? 3 : 5, .8, 0, H); for (let j = 0, m = detail === 1 ? 4 : 10; j < m; j++) { const t = .18 + .78 * (j + r()) / m, o = v3(r() - .5, .6, r() - .5).normalize(); g.card(along(L, t), v3(Math.cos(j * 2 + a), .1, Math.sin(j * 2 + a)), .19 * (detail === 1 ? 1.7 : 1), 1.57, SPRAY.small, o, .75, r(), H, .6); } }
  },
};
// [flanders treatment, 24 Dec 2026] A willow cut back to its trunk every few years: a short thick bole, a knob, a round head of young shoots. By name only (routes.js "trees").
Object.assign(KINDS, { pollard: ['pollard', 5.8, 2.1, [.165, .240, .105]] }); Object.assign(CROWNS_MORE, { pollard: { bare: .42, env: (t) => Math.sin(Math.PI * (.30 + .56 * t)) ** .55, clumps: 12, per: 50, spray: 'long', size: .30, bend: .05, trunk: .085, flat: 1.05 } }); Object.assign(BARK_MORE, { pollard: ['#7a7060', '#463e34'] });
// [hunza treatment, 24 Dec 2026] The poplars and apricots of Gojal, in gold: slender, no two alike in height, a pale trunk that shows under the leaves. By name only, as above.
Object.assign(KINDS, { safeda: ['column', 21, 1.40, [.50, .345, .040]], safedayoung: ['column', 13.5, 1.05, [.47, .35, .050]] }); 
KINDS.northpoplar = ['column', 23, 1.55, [.054, .106, .034]];      // [roubaix treatment, 25 Dec 2026] the black poplars of the northern plain in April, dark and slim; by name only
KINDS.jacarandablue = ['round', 11, 6, [.29, .17, .56], 'bloom'];      // [sydney treatment, 23 Dec 2026] in full flower; by name only, as below: a route has it with trees: { mulga0: 'jacarandablue' }
KINDS.someiyoshino = ['yoshino', 8.9, 6.3, [.74, .53, .585], 'bloom']; CROWNS_MORE.yoshino = { bare: .30, env: (t) => Math.sin(Math.PI * (.17 + .72 * t)) ** .7, clumps: 27, per: 46, spray: 'broad', size: .30, bend: .08, trunk: .030 }; BARK_MORE.yoshino = ['#7a655e', '#4a3a38']; KINDS.yamahana = ['round', 11.5, 5.4, [.68, .47, .47], 'bloom'];      // [shimanami treatment, 24 Dec 2026] cherries of the parks, nearly white; the hills' own, warmer with their young leaves
Object.assign(KINDS, GUM_KINDS); Object.assign(FORMS, GUM_FORMS); Object.assign(BARK_MORE, GUM_BARK); Object.assign(CROWNS_MORE, GUM_CROWNS);   // (Australia's mountain trees, by name only: gum-trees.js)
Object.assign(KINDS, ICELAND_KINDS); Object.assign(KINDS, NORTH_KINDS); Object.assign(KINDS, WIND_KINDS); Object.assign(FORMS, WIND_FORMS); Object.assign(BARK_MORE, WIND_BARK); Object.assign(CROWNS_MORE, WIND_CROWNS);   // (trees bent by the sea wind, by name only: wind-trees.js)
Object.assign(KINDS, PACIFIC_KINDS);   // (the California coast's, by name only: pacific-trees.js)
// Patagonia's, bent by the west wind: steppe-trees.js [paine treatment]
import { STEPPE_KINDS, STEPPE_FORMS, STEPPE_BARK, STEPPE_CROWNS } from './steppe-trees.js';
Object.assign(KINDS, STEPPE_KINDS); Object.assign(FORMS, STEPPE_FORMS); Object.assign(BARK_MORE, STEPPE_BARK); Object.assign(CROWNS_MORE, STEPPE_CROWNS);
Object.assign(KINDS, ANDES_KINDS);   // (Bogotá's streets and hills, by name only: andes-trees.js)
Object.assign(KINDS, PARAMO_KINDS); Object.assign(FORMS, PARAMO_FORMS); Object.assign(BARK_MORE, PARAMO_BARK); Object.assign(CROWNS_MORE, PARAMO_CROWNS);   // (the high Andes', by name only: paramo-trees.js)
Object.assign(KINDS, RAIN_KINDS); Object.assign(BARK_MORE, RAIN_BARK); Object.assign(CROWNS_MORE, RAIN_CROWNS);   // (a temperate rainforest's, by name only: rain-trees.js)
Object.assign(KINDS, PROVENCE_KINDS); Object.assign(FORMS, PROVENCE_FORMS); Object.assign(BARK_MORE, PROVENCE_BARK); Object.assign(CROWNS_MORE, PROVENCE_CROWNS);   // (a southern mountain's woods, by name only: provence-woods.js)
Object.assign(KINDS, PARK_KINDS); Object.assign(BARK_MORE, PARK_BARK); Object.assign(CROWNS_MORE, PARK_CROWNS);   // (a city park's in October, by name only: park-trees.js)
Object.assign(KINDS, BRITISH_KINDS); Object.assign(BARK_MORE, BRITISH_BARK); Object.assign(CROWNS_MORE, BRITISH_CROWNS);   // (Britain's northern woods, by name only: british-trees.js)
Object.assign(KINDS, APPALACHIA_KINDS); Object.assign(BARK_MORE, APPALACHIA_BARK); Object.assign(CROWNS_MORE, APPALACHIA_CROWNS);   // (the southern Appalachians in October, by name only: appalachian-trees.js)
// Patagonia's lenga in autumn, tall in the valley and flat at the treeline: lenga-trees.js [castillo treatment]
import { LENGA_KINDS, LENGA_FORMS, LENGA_BARK, LENGA_CROWNS } from './lenga-trees.js';
Object.assign(KINDS, LENGA_KINDS); Object.assign(FORMS, LENGA_FORMS); Object.assign(BARK_MORE, LENGA_BARK); Object.assign(CROWNS_MORE, LENGA_CROWNS);
import { SIERRA_KINDS } from './sierra-trees.js';
Object.assign(KINDS, SIERRA_KINDS);   // (the Sierra's foothills, by name only: sierra-trees.js)
// Taiwan's high forest: hemlock in level storeys, the treeline's fir: formosa.js [wuling treatment]
import { FORMOSA_KINDS } from './formosa.js';
import { ATLAS_KINDS, ATLAS_CROWNS, ATLAS_BARK } from './atlas-trees.js';
Object.assign(KINDS, FORMOSA_KINDS);
import { HAGIANG_KINDS } from './hagiang.js';
Object.assign(KINDS, HAGIANG_KINDS);      // (Hà Giang's sa mộc, by name only: hagiang.js [mapileng treatment])
Object.assign(KINDS, ATLAS_KINDS); Object.assign(CROWNS_MORE, ATLAS_CROWNS); Object.assign(BARK_MORE, ATLAS_BARK);      // (the High Atlas, by name only: atlas-trees.js)
import { PLATEAU_KINDS, PLATEAU_CROWNS, PLATEAU_BARK } from './plateau-trees.js';
Object.assign(KINDS, PLATEAU_KINDS); Object.assign(CROWNS_MORE, PLATEAU_CROWNS); Object.assign(BARK_MORE, PLATEAU_BARK);      // (the Colorado Plateau, by name only: plateau-trees.js) [buttevalley treatment]
// Central Vietnam: the flame tree and the crape myrtle: annam-trees.js [haivan treatment]
import { ANNAM_KINDS } from './annam-trees.js';
Object.assign(KINDS, ANNAM_KINDS);
// Rio: royal palms, sea almonds and the Atlantic forest: rio-trees.js [rio treatment]
import { RIO_KINDS, RIO_FORMS, RIO_BARK, RIO_CROWNS } from './rio-trees.js';
import { KIGALI_KINDS } from './kigali-trees.js';
Object.assign(KINDS, KIGALI_KINDS);      // (Kigali's avenues and gardens, by name only: kigali-trees.js)
Object.assign(KINDS, RIO_KINDS); Object.assign(FORMS, RIO_FORMS); Object.assign(BARK_MORE, RIO_BARK); Object.assign(CROWNS_MORE, RIO_CROWNS);
Object.assign(KINDS, ROCKIES_KINDS); Object.assign(FORMS, ROCKIES_FORMS); Object.assign(KIND_BARK, ROCKIES_BARK);      // (golden larches and the woods of the Canadian Rockies: rockies-trees.js [icefields treatment])
Object.assign(KINDS, SKYISLAND_KINDS); Object.assign(KIND_BARK, SKYISLAND_BARK);      // (a mountain in the desert, saguaro to fir: skyisland-trees.js [lemmon treatment])
Object.assign(KINDS, AVENUE_KINDS); Object.assign(FORMS, AVENUE_FORMS); Object.assign(BARK_MORE, AVENUE_BARK); Object.assign(CROWNS_MORE, AVENUE_CROWNS);      // (the old redwood groves, by name only: avenue-redwoods.js [giants treatment])
Object.assign(KINDS, CANARY_KINDS); Object.assign(FORMS, CANARY_FORMS); Object.assign(BARK_MORE, CANARY_BARK); Object.assign(CROWNS_MORE, CANARY_CROWNS);      // [timanfaya treatment] (the Canary palm, by name only)
import { LAUREL_KINDS, LAUREL_CROWNS, LAUREL_BARK } from './laurel-trees.js';
Object.assign(KINDS, LAUREL_KINDS); Object.assign(CROWNS_MORE, LAUREL_CROWNS); Object.assign(BARK_MORE, LAUREL_BARK);      // [masca treatment] (the laurel forest, by name only)
import { BEECH_KINDS, BEECH_FORMS, BEECH_BARK, BEECH_CROWNS } from './southern-beech.js';
Object.assign(KINDS, BEECH_KINDS); Object.assign(FORMS, BEECH_FORMS); Object.assign(BARK_MORE, BEECH_BARK); Object.assign(CROWNS_MORE, BEECH_CROWNS);      // (mountain beech of the Southern Alps: southern-beech.js [aoraki treatment])
import { CARPATHIAN_KINDS } from './carpathian-trees.js';
Object.assign(KINDS, CARPATHIAN_KINDS);   // (the Făgăraș mountains' in October, by name only: carpathian-trees.js)
import { PINE_KINDS, PINE_FORMS, PINE_BARK, PINE_CROWNS } from './canary-pines.js';
Object.assign(KINDS, PINE_KINDS); Object.assign(FORMS, PINE_FORMS); Object.assign(BARK_MORE, PINE_BARK); Object.assign(CROWNS_MORE, PINE_CROWNS);      // [teide treatment] (the Canary pine in its ages, by name only)
import { FUJI_KINDS, FUJI_BARK } from './fuji-trees.js';
Object.assign(KINDS, FUJI_KINDS); Object.assign(KIND_BARK, FUJI_BARK);      // [fuji treatment, 26 Dec 2026] (larch and birch at the tree line, on the wind's own forms)
import { ASTURIAN_KINDS } from './asturian-trees.js';
Object.assign(KINDS, ASTURIAN_KINDS);   // [angliru treatment, 26 Dec 2026] (Asturias in September, by name only: asturian-trees.js)
import { CEYLON_KINDS } from './ceylon-trees.js';
Object.assign(KINDS, CEYLON_KINDS);      // [nuwaraeliya treatment, 26 Dec 2026] (the tulip tree of Ceylon's hill roads, by name only)
import { HOLLOW_KINDS, HOLLOW_FORMS, HOLLOW_BARK, HOLLOW_CROWNS } from './hollow-trees.js';
Object.assign(KINDS, HOLLOW_KINDS); Object.assign(FORMS, HOLLOW_FORMS); Object.assign(BARK_MORE, HOLLOW_BARK); Object.assign(CROWNS_MORE, HOLLOW_CROWNS);      // [sleepy hollow, 28 Dec 2026] (bare trees of late October, by name only)
import { LOMBARDY_KINDS, LOMBARDY_CROWNS, LOMBARDY_BARK } from './lombardy-trees.js';
Object.assign(KINDS, LOMBARDY_KINDS); Object.assign(CROWNS_MORE, LOMBARDY_CROWNS); Object.assign(BARK_MORE, LOMBARDY_BARK);      // [monza, 28 Dec 2026] (the park of Monza in October, by name only)
