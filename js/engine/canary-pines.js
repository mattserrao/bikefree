// The Canary pine in its ages for the engine: the old giant with a bare red bole and a ragged, layered crown; one that a fire went through, its bark charcoal and new green out of it all the way up; the blue-green young one; the short, wide, wind-worn one at the edge of the trees. [teide treatment, 26 Dec 2026]
// New names only: trees: { pinocanario0: 'pinoviejo', scots0: 'pinoquemado', arolle0: 'pinojoven', alarch0: 'pinocumbre' } in a route's ENGINE_ROUTES entry. Joined by two lines at the foot of more-trees.js.
// Look at them: node tools/showcase/rshoot.mjs teide --line "t.jpg::pinoviejo,pinocanario,pinoquemado,pinotizon,pinojoven,pinocumbre::{}"
import * as THREE from '../../vendor/three.js';
import { stem } from './gum-trees.js';
const v3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), GOLD = 2.39996;

/** name → [form, height, reach, leaves' colour (linear)], as in species.js */
export const PINE_KINDS = {
  pinoviejo: ['oldcanarypine', 32, 6.4, [.052, .094, .036]], pinoalto: ['oldcanarypine', 25, 5.0, [.056, .100, .040]], pinoquemado: ['burntcanarypine', 23, 2.9, [.058, .108, .034]], pinotizon: ['burntcanarypine', 15, 2.0, [.064, .118, .034]],
  pinojoven: ['youngcanarypine', 8.5, 1.9, [.070, .118, .082]], pinocumbre: ['ridgecanarypine', 12.5, 4.6, [.064, .104, .042]],
};
export const PINE_CROWNS = {
  oldcanarypine: { bare: .46, env: (t) => (.62 + .46 * Math.sin(Math.PI * (.12 + .74 * t)) ** .7) * (.78 + .24 * Math.sin(t * 19)) * (1 - .30 * t), clumps: 22, per: 34, spray: 'long', size: .30, bend: .035, trunk: .0205, flat: .50 },
  youngcanarypine: { bare: .08, env: (t) => 1.02 - .84 * t, clumps: 20, per: 30, spray: 'long', size: .34, bend: .02, trunk: .014, flat: .8 },
  ridgecanarypine: { bare: .26, env: (t) => .58 + .50 * Math.sin(Math.PI * (.10 + .80 * t)) ** .7 * (1 - .18 * t), clumps: 17, per: 34, spray: 'long', size: .33, bend: .20, trunk: .030, flat: .48 },
  burntcanarypine: { bare: .16 },
};
export const PINE_BARK = { oldcanarypine: ['#7c5242', '#4a3026'], youngcanarypine: ['#7d5a44', '#4e3628'], ridgecanarypine: ['#775244', '#46302a'], burntcanarypine: ['#2c2725', '#110e0d'] };
export const PINE_FORMS = {
  burntcanarypine(g, { H, R, r, detail, SPRAY }) {
    const near = detail === 0, lean = (r() - .5) * .05 * H, w = H * .0165 + .05, at = (y) => v3(lean * (y / H) ** 2, y, 0), rad = (y) => w * (1 - .78 * Math.min(1, y / H));
    stem(g, [-.4, H * .06, H * .3, H * .6, H * .85, H].map(at), [1.55, 1.15, .95, .7, .42, .12].map((k) => w * k), near ? 9 : 5, H, { flare: .25, sag: 0, light: 1 });
    const limbs = near ? 15 : 8; for (let k = 0; k < limbs; k++) { const y = H * (.34 + .56 * (k + .5) / limbs), a = k * GOLD + r(), L = R * (.75 + .5 * r()) * (1.15 - .55 * y / H), p = at(y), d = v3(Math.cos(a), .10 + .25 * r(), Math.sin(a)); g.tube([p, p.clone().addScaledVector(d, L * .55), p.clone().addScaledVector(d, L).add(v3(0, L * .12, 0))], [.055 + .04 * r(), .045, .012], near ? 4 : 3, .5, 0, H); }
    // new needles straight out of the black bark: thick sleeves of green with gaps where it burnt hottest
    const n = [760, 300, 380][detail], s = r() * 9; for (let k = 0; k < n; k++) { const u = (k + r()) / n, y = H * (.20 + .79 * u), a = k * GOLD + r() * 1.3, thick = .5 + .5 * Math.sin(u * 21 + s + .8 * Math.sin(a)); if (thick < .52 - .35 * u && u < .86) continue; const o = v3(Math.cos(a), 0, Math.sin(a)), z = R * (.13 + .12 * u) * (.65 + .5 * thick) * (.8 + .5 * r()) * [.78, 1.2, 1.1][detail], p = at(y).addScaledVector(o, rad(y) + z * .42 + R * (.08 + .34 * u) * thick * r() ** 1.6); g.card(p, o.clone().add(v3((r() - .5) * 1.1, .4 + r() * .5, (r() - .5) * 1.1)).normalize(), z, r() * 6.283, SPRAY.long || SPRAY.tuft, v3(o.x * .8, .6, o.z * .8).normalize(), .45 + .5 * r(), r(), H, 1); }
  },
};
