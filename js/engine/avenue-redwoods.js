// The old groves of the Avenue of the Giants: coast redwoods as seen from under them. A bole with a buttressed foot and deep fibrous bark, its first boughs forty metres up, so few triangles go where nobody looks; the crown of a tree as wide as a house (its bole is
// js/world/toolbox/vegetation/grand-trees.js); one that has burned and sprouts green all the way up its black bole, as redwoods do; a black spar; and what lives in their shade: tan oak in flat layers, big-leaf maple hung with moss, a slim young redwood. (25 Dec 2026, Avenue of the Giants)
// New names only: a route has them by naming them in its ENGINE_ROUTES entry, trees: { giantredwood0: 'avold' }, or in its scene's "grandTrees". Joined to the engine by one line in more-trees.js.
// Look at them: node tools/showcase/rshoot.mjs giants --line "t.jpg::avold,avtall,avburnt,avtanoak::{}"
import * as THREE from '../../vendor/three.js';

const v3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), UP = v3(0, 1, 0), clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), GOLD = 2.39996;

/** name → [form, height, reach, leaves' colour (linear)], as in species.js */
export const AVENUE_KINDS = {
  avold: ['avenueold', 74, 8.0, [.036, .068, .026]], avtall: ['avenueold', 60, 6.0, [.042, .078, .029]], avyoung: ['avenueyoung', 24, 3.6, [.056, .104, .034]],
  avcrown: ['avenuecrown', 92, 12.5, [.036, .068, .026]], avburnt: ['avenueburnt', 48, 2.6, [.078, .150, .034]], avspar: ['avenuespar', 19, 1.4, [.1, .1, .1]],
  avtanoak: ['tanoak', 13, 5.6, [.044, .074, .028]], avmaple: ['mossmaple', 17, 7.4, [.066, .108, .028]], avmaplelow: ['mossmaple', 9.5, 4.8, [.078, .122, .030]],
};
export const AVENUE_BARK = { avenueold: ['#94705a', '#46322a'], avenuecrown: ['#94705a', '#46322a'], avenueyoung: ['#9a6a50', '#523529'], avenueburnt: ['#37302c', '#15110f'], avenuespar: ['#3a332f', '#171311'], tanoak: ['#8c8578', '#5a5348'], mossmaple: ['#7b8054', '#4b4a34'] };
/** crowns drawn by trees.js' own clump grower: light ones, there are many of them */
export const AVENUE_CROWNS = {
  tanoak: { bare: .30, env: (t) => Math.sin(Math.PI * (.20 + .66 * t)) ** .55 * (.90 + .16 * Math.sin(t * 19)), clumps: 17, per: 22, spray: 'broad', size: .40, bend: .13, trunk: .017, flat: .42 },
  mossmaple: { bare: .32, env: (t) => Math.sin(Math.PI * (.22 + .62 * t)) ** .5 * (.92 + .14 * Math.sin(t * 13)), clumps: 18, per: 24, spray: 'broad', size: .40, bend: .15, trunk: .021, flat: .56 },
};

/** A bole: rings of sides whose foot spreads into buttresses, the ridges of its bark running up it. rad(y): its radius there; k: how deep the ridges are; wrap: how often the bark's grain goes round it. */
function bole(g, r, { H, y0 = -.7, y1, rad, S, rings, k = .16, wrap = 5, lean = .012 }) {
  const ph = r() * 9, n = 5 + Math.floor(r() * 3), a1 = r() * 6.283, at = (y) => { const t = clamp(y / H); return v3(Math.cos(a1) * lean * H * t * t, y, Math.sin(a1) * lean * H * t * t); }; let q = null;
  for (let i = 0; i <= rings; i++) {
    const t = i / rings, y = y0 + (y1 - y0) * t ** 1.9, foot = Math.exp(-Math.max(0, y) / (rad(0) * 1.25)), c = at(y), R = rad(y), nq = [], f = k * (.30 + .70 * foot);
    for (let j = 0; j <= S; j++) { const a = (j / S) * 6.283, w = .58 * Math.cos(a * n + ph + .10 * y / R) + .27 * Math.cos(a * (n * 2 + 1) + ph * 2) + .15 * Math.cos(a * (n * 3 + 2) - ph), d = R * (1 + f * w), nx = Math.cos(a), nz = Math.sin(a), s = f * n * .58 * Math.sin(a * n + ph + .10 * y / R); nq.push(g.v(v3(c.x + nx * d, y, c.z + nz * d), v3(nx - nz * s, .04, nz + nx * s).normalize(), (j / S) * wrap, y, [clamp(.40 + .42 * (.5 + w * .6), .2, .95), .5, clamp(y / H) ** 2 * .35, -1])); }
    if (q) for (let j = 0; j < S; j++) g.q(q[j], q[j + 1], nq[j + 1], nq[j]); q = nq;
  }
  return at;
}
const taper = (r0, H, flare = .62) => (y) => { const t = clamp(y / H); return r0 * ((1 - .90 * t ** 1.05) + flare * Math.exp(-Math.max(0, y) / (r0 * 1.35))); };

/** Ragged boughs of an old redwood from height `foot` up, each on its own. */
function boughs(g, { H, R, r, detail, SPRAY }, at, rad, n, foot) {
  for (let k = 0; k < n; k++) {
    const u = clamp(((k + r()) / n) ** .90), t = foot + (.985 - foot) * u, ragged = .60 + .40 * Math.sin(u * 21 + Math.sin(u * 8) * 2), L = R * (.44 + .60 * Math.sin(Math.PI * clamp(.12 + u * .62)) ** 1.1) * (1 - u ** 2.6) * ragged * (.66 + .55 * r()) + .018 * H, a = k * GOLD + (r() - .5) * 1.1, d = v3(Math.cos(a), -.30 + .66 * u + (r() - .5) * .3, Math.sin(a)).normalize();
    const p = at(t * H).addScaledVector(v3(d.x, 0, d.z), rad(t * H) * .6), ln = v3(d.x * .85, .60, d.z * .85).normalize(), ao = .34 + .5 * u ** .7 + .14 * r(), tone = r(), dr = .17 * (1 - u) - .04, w = detail === 1 ? .50 : .36;
    for (const q of [.55, -.55]) g.bough(p, d, L, L * w, SPRAY.needle, ln, ao, tone, H, dr, q + (r() - .5) * .5);
    if (detail === 0) { const m = p.clone().addScaledVector(d, L * .42).addScaledVector(UP, -dr * L * .18), s = v3(-d.z, 0, d.x); for (const e of [1, -1]) g.bough(m, d.clone().multiplyScalar(.7).addScaledVector(s, e * .8).addScaledVector(UP, -.16).normalize(), L * .56, L * .25, SPRAY.needle, ln, ao, tone, H, .12, e * -.3); }
  }
  const top = at(H * .985); for (let k = 0; k < 3; k++) g.card(v3(top.x, H * .97, top.z), v3(Math.cos(k * 1.05), 0, Math.sin(k * 1.05)), H * .024, 1.57, SPRAY.needle, UP, 1, .6, H, 1.1);
}

export const AVENUE_FORMS = {
  avenueold(g, o) {
    const { H, r, detail } = o, near = detail === 0, r0 = H * .0215, rad = taper(r0, H), at = bole(g, r, { H, y1: H * .98, rad, S: near ? 36 : 12, rings: near ? 13 : 7, k: near ? .21 : .15, wrap: 6 });
    boughs(g, o, at, rad, [120, 96, 120][detail], .40);
    if (near) for (let k = 0; k < 4; k++) { const y = H * (.16 + .20 * r()), a = r() * 6.283, d = v3(Math.cos(a), .25, Math.sin(a)), p = at(y).addScaledVector(d, rad(y) * .8); g.tube([p, p.clone().addScaledVector(d, 1.3)], [.16, .05], 4, .5, 0, H); }      // (the stubs of boughs long gone)
  },
  avenueyoung(g, o) {
    const { H, r, detail } = o, near = detail === 0, rad = taper(H * .0125, H, .5), at = bole(g, r, { H, y1: H * .98, rad, S: near ? 12 : 6, rings: near ? 8 : 5, k: .10, wrap: 2, lean: .03 }); boughs(g, o, at, rad, [90, 60, 80][detail], .20);
  },
  /** the upper half of a tree whose lower bole is built elsewhere: H is the whole tree's height */
  avenuecrown(g, o) {
    const { H, r, detail } = o, near = detail === 0, rad = (y) => 1.85 * (1 - .92 * clamp((y - H * .32) / (H * .68))), at = bole(g, r, { H, y0: H * .32, y1: H * .98, rad, S: near ? 18 : 10, rings: 8, k: .10, wrap: 5, lean: 0 }); boughs(g, o, at, rad, [190, 130, 170][detail], .385);
  },
  avenueburnt(g, o) {
    const { H, R, r, detail, SPRAY } = o, near = detail === 0, rad = taper(H * .0215, H, .55), at = bole(g, r, { H, y1: H * .97, rad, S: near ? 30 : 11, rings: near ? 12 : 7, k: near ? .22 : .15, wrap: 5 }), n = [1050, 430, 520][detail];
    for (let k = 0; k < n; k++) { const u = (k + r()) / n, y = H * (.13 + .85 * u), a = k * GOLD + r() * 1.4, thick = .62 + .38 * Math.sin(u * 23 + a * .3); if (thick < .34) continue; const o = v3(Math.cos(a), 0, Math.sin(a)), z = R * (.11 + .13 * u) * thick * (.8 + .6 * r()) * [.60, 1.05, 1.0][detail], p = at(y).addScaledVector(o, rad(y) + z * .35); g.card(p, o.clone().add(v3((r() - .5) * 1.2, .25 + r() * .5, (r() - .5) * 1.2)).normalize(), z, r() * 6.283, SPRAY.tuft, v3(o.x * .8, .6, o.z * .8).normalize(), .45 + .45 * r(), r(), H, 1); }      // (new leaves right out of the black bark, all the way up)
  },
  avenuespar(g, { H, r, detail }) {
    const near = detail === 0, rad = taper(H * .048, H * 1.7, .5), at = bole(g, r, { H, y1: H * (.80 + .12 * r()), rad, S: near ? 22 : 9, rings: near ? 8 : 5, k: .22, wrap: 4, lean: .05 }), top = at(H * .86);
    for (let k = 0; k < 4; k++) { const a = r() * 6.283, b = rad(H * .84) * .7; g.tube([v3(top.x + Math.cos(a) * b, H * .78, top.z + Math.sin(a) * b), v3(top.x + Math.cos(a) * b * .8, H * (.90 + .10 * r()), top.z + Math.sin(a) * b * .8)], [b * .75, .03], 4, .5, 0, H); }      // (its splintered top)
  },
};
