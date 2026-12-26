// The Canary pine in its ages for the engine: the old giant with a bare red bole and a ragged, layered crown; one that a fire went through, its bark charcoal and new green out of it all the way up; the blue-green young one; the short, wide, wind-worn one at the edge of the trees. [teide treatment, 26 Dec 2026]
// New names only: trees: { pinocanario0: 'pinoviejo', scots0: 'pinoquemado', arolle0: 'pinojoven', alarch0: 'pinocumbre' } in a route's ENGINE_ROUTES entry. Joined by two lines at the foot of more-trees.js.
// Look at them: node tools/showcase/rshoot.mjs teide --line "t.jpg::pinoviejo,pinocanario,pinoquemado,pinotizon,pinojoven,pinocumbre::{}"
import * as THREE from '../../vendor/three.js';
import { stem } from './gum-trees.js';
const v3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), GOLD = 2.39996;

/** name → [form, height, reach, leaves' colour (linear)], as in species.js */
export const PINE_KINDS = {
  pinoviejo: ['oldcanarypine', 32, 6.4, [.040, .078, .038]], pinoalto: ['oldcanarypine', 25, 5.0, [.044, .084, .042]], pinoquemado: ['burntcanarypine', 23, 2.9, [.058, .108, .034]], pinotizon: ['burntcanarypine', 15, 2.0, [.064, .118, .034]],
  pinojoven: ['youngcanarypine', 8.5, 1.9, [.070, .118, .082]], pinocumbre: ['ridgecanarypine', 12.5, 4.6, [.050, .088, .044]],
};
export const PINE_CROWNS = {
  oldcanarypine: { bare: .46, env: (t) => (.62 + .46 * Math.sin(Math.PI * (.12 + .74 * t)) ** .7) * (.78 + .24 * Math.sin(t * 19)) * (1 - .30 * t), clumps: 21, per: 25, spray: 'tuft', size: .36, bend: .035, trunk: .0205, flat: .36 },
  youngcanarypine: { bare: .08, env: (t) => 1.02 - .84 * t, clumps: 20, per: 26, spray: 'tuft', size: .36, bend: .02, trunk: .014, flat: .8 },
  ridgecanarypine: { bare: .26, env: (t) => .58 + .50 * Math.sin(Math.PI * (.10 + .80 * t)) ** .7 * (1 - .18 * t), clumps: 16, per: 26, spray: 'tuft', size: .37, bend: .20, trunk: .030, flat: .48 },
  burntcanarypine: { bare: .16 },
};
export const PINE_BARK = { oldcanarypine: ['#7c5242', '#4a3026'], youngcanarypine: ['#7d5a44', '#4e3628'], ridgecanarypine: ['#775244', '#46302a'], burntcanarypine: ['#2c2725', '#110e0d'] };
/** a pine's crown: limbs that rise a little, each with plumes of long needles at its end and along it, sky between them        q: { bare, limbs, env, rise, plume, trunk, bend } */
function plumed(g, { H, R, r, detail, along, trunkLine, SPRAY }, q) {
  const near = detail === 0, line = trunkLine(H * .97, q.bend, r), tr = H * q.trunk, UP = v3(0, 1, 0); g.tube(line, line.map((_, i) => tr * (1 - .86 * (i / 8) ** 1.15)), near ? 10 : 6, .55, near ? .95 : .5, H);
  const n = Math.round(q.limbs * [1, .72, .9][detail]), a0 = r() * 6.283, star = (p, d, L, k, ao) => { const s = v3(-d.z, 0, d.x).normalize(); for (let j = 0; j < k; j++) { const u = k > 1 ? (j / (k - 1) - .5) * 2 : 0, e = d.clone().addScaledVector(s, u * 1.25).addScaledVector(UP, .16 + .34 * r() - .25 * Math.abs(u)).normalize(), l = L * (1 - .22 * Math.abs(u)) * (.82 + .36 * r()); g.bough(p, e, l, l * [.30, .42, .34][detail], SPRAY.needle, e.clone().multiplyScalar(.55).addScaledVector(UP, .62).normalize(), clamp(ao + .16 * r() - .08), r(), H, .26, (j % 2 ? .5 : -.5) + (r() - .5) * .4); } };
  for (let k = 0; k < n; k++) { const t = (k + .5) / n, y = q.bare + (.985 - q.bare) * t ** .92, a = a0 + k * GOLD + (r() - .5) * .5, L = R * q.env(t) * (.78 + .40 * r()), p = along(line, y / .985), d = v3(Math.cos(a), q.rise + .55 * t * t + (r() - .5) * .16, Math.sin(a)).normalize(), at = (u) => p.clone().addScaledVector(d, L * u).addScaledVector(UP, L * .10 * u * u), w = Math.max(.04, tr * .30 * (1 - .6 * t)), z = R * q.plume * (1 - .28 * t), ao = .44 + .44 * t;
    if (detail < 2 || k % 2) g.tube([at(0), at(.5), at(1)], [w, w * .7, w * .25], near ? 5 : 3, .45, 0, H);
    star(at(.94), d, z, near ? 6 : 4, ao + .12); star(at(.60), d, z * .92, near ? 5 : 3, ao); if (near && L > z * 1.2) star(at(.32), d, z * .74, 3, ao - .14); }
  const top = along(line, 1); for (let k = 0; k < (near ? 9 : 6); k++) { const a = k * GOLD, d = v3(Math.cos(a), .5 + .9 * r(), Math.sin(a)).normalize(); g.bough(top, d, R * q.plume * .72, R * q.plume * .24, SPRAY.needle, UP, .94, r(), H, .12, k % 2 ? .5 : -.5); }
}
const clamp = (x) => Math.max(.12, Math.min(1, x));
export const PINE_FORMS = {
  oldcanarypine: (g, o) => plumed(g, o, { bare: .47, limbs: 38, env: (t) => (.70 + .38 * Math.sin(Math.PI * (.10 + .72 * t))) * (.80 + .22 * Math.sin(t * 23)) * (1 - .42 * t ** 2), rise: .12, plume: .40, trunk: .0205, bend: .035 }),
  ridgecanarypine: (g, o) => plumed(g, o, { bare: .26, limbs: 30, env: (t) => .62 + .46 * Math.sin(Math.PI * (.10 + .80 * t)) * (1 - .22 * t), rise: .18, plume: .40, trunk: .030, bend: .20 }),
  youngcanarypine: (g, o) => plumed(g, o, { bare: .07, limbs: 34, env: (t) => 1.04 - .86 * t, rise: .25, plume: .46, trunk: .014, bend: .02 }),
  burntcanarypine(g, { H, R, r, detail, SPRAY }) {
    const near = detail === 0, lean = (r() - .5) * .05 * H, w = H * .0165 + .05, at = (y) => v3(lean * (y / H) ** 2, y, 0), rad = (y) => w * (1 - .78 * Math.min(1, y / H));
    stem(g, [-.4, H * .06, H * .3, H * .6, H * .85, H].map(at), [1.55, 1.15, .95, .7, .42, .12].map((k) => w * k), near ? 9 : 5, H, { flare: .25, sag: 0, light: 1 });
    const limbs = near ? 15 : 8; for (let k = 0; k < limbs; k++) { const y = H * (.34 + .56 * (k + .5) / limbs), a = k * GOLD + r(), L = R * (.75 + .5 * r()) * (1.15 - .55 * y / H), p = at(y), d = v3(Math.cos(a), .10 + .25 * r(), Math.sin(a)); g.tube([p, p.clone().addScaledVector(d, L * .55), p.clone().addScaledVector(d, L).add(v3(0, L * .12, 0))], [.055 + .04 * r(), .045, .012], near ? 4 : 3, .5, 0, H); }
    // new needles straight out of the black bark: thick sleeves of green with gaps where it burnt hottest
    const n = [760, 300, 380][detail], s = r() * 9; for (let k = 0; k < n; k++) { const u = (k + r()) / n, y = H * (.20 + .79 * u), a = k * GOLD + r() * 1.3, thick = .5 + .5 * Math.sin(u * 21 + s + .8 * Math.sin(a)); if (thick < .52 - .35 * u && u < .86) continue; const o = v3(Math.cos(a), 0, Math.sin(a)), z = R * (.13 + .12 * u) * (.65 + .5 * thick) * (.8 + .5 * r()) * [.78, 1.2, 1.1][detail], p = at(y).addScaledVector(o, rad(y) + z * .42 + R * (.08 + .34 * u) * thick * r() ** 1.6); g.card(p, o.clone().add(v3((r() - .5) * 1.1, .4 + r() * .5, (r() - .5) * 1.1)).normalize(), z, r() * 6.283, SPRAY.long || SPRAY.tuft, v3(o.x * .8, .6, o.z * .8).normalize(), .45 + .5 * r(), r(), H, 1); }
  },
};
