// A southern mountain's woods for the engine: holm and downy oak kept low by drought, Atlas cedar in flat silver-blue tiers, a beech wood of smooth grey
// columns, black pine with a dark flat top, the last pines bent under the wind, and a cherry orchard after the picking (23 Dec 2026, Mont Ventoux).
// New names only: a route has them by naming them in its ENGINE_ROUTES entry, trees: { afir0: 'atlascedar' }. Joined to the engine by two lines at the foot of more-trees.js.
// Look at them: node tools/showcase/rshoot.mjs ventoux --line "t.jpg::atlascedar,beechhall::{}"
import * as THREE from '../../vendor/three.js';

const v3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), UP = v3(0, 1, 0), clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), GOLD = 2.39996;

/** name → [form, height, reach, leaves' colour (linear)], as in species.js */
export const PROVENCE_KINDS = {
  holmdry: ['holm', 7.4, 4.1, [.050, .076, .036]],          // evergreen, dense, almost black in its own shade
  downyoak: ['downy', 10.5, 4.7, [.104, .152, .048]],       // lighter, open, crooked
  atlascedar: ['cedar', 29, 7.6, [.066, .112, .088]],       // flat tiers, silver-blue
  youngcedar: ['cedar', 14, 4.0, [.078, .130, .100]],
  beechhall: ['hall', 29, 6.6, [.112, .212, .040]],         // no branch for half its height
  blackpinetall: ['noir', 22, 4.7, [.036, .064, .032]],
  windpine: ['windpine', 6.4, 3.4, [.046, .076, .036]],     // the last ones before the stone
  cherrygreen: ['orchard', 5.4, 2.7, [.062, .132, .030]],
};
export const PROVENCE_BARK = { holm: ['#6f675c', '#3b352f'], downy: ['#8b8272', '#4d463b'], cedar: ['#85796c', '#4b4239'], hall: ['#b4b5ac', '#878a81'], noir: ['#83766a', '#463d36'], windpine: ['#8d8273', '#50483e'], orchard: ['#7a5f55', '#40322d'] };
/** crowns drawn by trees.js' own clump grower */
export const PROVENCE_CROWNS = {
  holm: { bare: .20, env: (t) => Math.sin(Math.PI * (.20 + .66 * t)) ** .62, clumps: 20, per: 44, spray: 'small', size: .27, bend: .12, trunk: .036 },
  downy: { bare: .26, env: (t) => Math.sin(Math.PI * (.14 + .74 * t)) ** .75 * (.88 + .16 * Math.sin(t * 13)), clumps: 21, per: 38, spray: 'small', size: .30, bend: .16, trunk: .030, flat: .74 },
  hall: { bare: .50, env: (t) => Math.sin(Math.PI * (.20 + .66 * t)) ** .7, clumps: 24, per: 42, spray: 'small', size: .27, bend: .025, trunk: .0128, flat: .66 },
  noir: { bare: .50, env: (t) => 1.02 - .50 * t, clumps: 19, per: 34, spray: 'tuft', size: .30, bend: .045, trunk: .0150, flat: .50 },
  windpine: { bare: .24, env: (t) => .96 - .52 * t, clumps: 15, per: 36, spray: 'tuft', size: .31, bend: .30, trunk: .034, flat: .46 },
  orchard: { bare: .27, env: (t) => Math.sin(Math.PI * (.22 + .66 * t)) ** .7, clumps: 14, per: 42, spray: 'small', size: .30, bend: .06, trunk: .026 },
};
export const PROVENCE_FORMS = {
  // boughs in storeys, each a flat plate of short needles with sky between it and the next; an old one has a level top
  cedar(g, { H, R, r, detail, along, trunkLine, SPRAY }) {
    const near = detail === 0, old = H > 20, line = trunkLine(H * .985, .010, r, 9), tr = H * .0165, foot = old ? .17 : .06; line[0].y = -1.6;
    g.tube(line, line.map((_, i) => tr * (1 - .90 * (i / 9) ** 1.1)), near ? 12 : 6, .62, near ? .85 : .4, H);
    const tiers = old ? [19, 14, 17][detail] : [14, 9, 12][detail];
    for (let k = 0; k < tiers; k++) {
      const u = (k + .35 * r()) / (tiers - 1), t = foot + (.985 - foot) * u ** .94, wide = (old ? Math.min(1, .62 + 1.5 * u) * (1 - u ** 2.6 * .80) : (1 - u) ** .85 + .06) * (.84 + .26 * r()), n = Math.max(3, Math.round((detail === 1 ? 6 : 9) * (.5 + .6 * wide))), a0 = k * GOLD, rise = old ? .02 + .16 * u : .10 + .30 * u;
      for (let j = 0; j < n; j++) {
        const a = a0 + (j / n) * 6.283 + (r() - .5) * .5, L = R * wide * (.68 + .42 * r()), o = v3(Math.cos(a), 0, Math.sin(a)), s = v3(-o.z, 0, o.x), p = along(line, t), at = (x) => p.clone().addScaledVector(o, L * x).addScaledVector(UP, L * (rise * x * 1.5 - rise * .75 * x * x * 1.6)), ao = .40 + .46 * u, tn = r();
        if (near) g.tube([p, at(.4), at(.78)], [tr * .16 * (1.15 - u) + .025, tr * .10 * (1.15 - u) + .018, .014], 5, .5, 0, H);
        // the plate: sprays lying nearly flat along the bough and to both sides, the outer ones brighter
        const m = detail === 1 ? 3 : near ? 9 : 6; for (let q = 0; q < m; q++) {
          const x = .24 + .74 * (q + .5 * r()) / m, side = q % 3 - 1, c = at(x).addScaledVector(s, side * L * .20 * (1.15 - x * .6) * (.7 + .6 * r())), z = L * (detail === 1 ? .34 : near ? .205 : .25) * (1.08 - .35 * x) + .16, ln = v3(o.x * .35, .92, o.z * .35).normalize();
          g.card(c.addScaledVector(UP, (r() - .5) * .10 * z), v3(o.x * .16 + (r() - .5) * .42, 1, o.z * .16 + (r() - .5) * .42).normalize(), z, r() * 6.283, q % 2 ? SPRAY.tuft : SPRAY.needle, ln, clamp(ao * (.62 + .5 * x) + .06, .15, 1), tn, H);
          // (seen from the side a flat plate is a line: short upright tufts give it a thickness)
          if (detail !== 1 || q === 1) g.card(c.clone().addScaledVector(UP, z * .10), v3(s.x + (r() - .5) * .5, .12, s.z + (r() - .5) * .5).normalize(), z * .82, r() * .5, SPRAY.tuft, v3(o.x * .5, .8, o.z * .5).normalize(), clamp(ao * (.55 + .5 * x), .15, 1), tn, H, 1.25);
        }
      }
    }
    const top = line.at(-1); for (let k = 0; k < 4; k++) g.card(v3(top.x + (r() - .5) * R * .12, H * .975, top.z + (r() - .5) * R * .12), v3(Math.cos(k * .8), .4, Math.sin(k * .8)).normalize(), R * (old ? .13 : .10), r() * 6.283, SPRAY.tuft, UP, 1, .6, H);
  },
};
