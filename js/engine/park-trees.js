// A northern city park's trees at the height of autumn, for the engine (24 Dec 2026, Central Park): tall russet oaks, hickory and copper beech with bare columns for a deep wood, willows still
// yellow-green by the water, bald cypress in rust, pale gold lindens for open lawns, low cherries for a shore. New names only: a route has them by naming them in its ENGINE_ROUTES entry,
// trees: { northoak0: 'falloak' }. Joined to the engine by one line at the foot of more-trees.js. Look at them: node tools/showcase/rshoot.mjs centralpark --line "t.jpg::falloak,fallwillow::{}"

/** name → [form, height, reach, leaves' colour (linear)], as in species.js */
export const PARK_KINDS = {
  falloak: ['parkhall', 28, 6.6, [.235, .082, .022]],
  fallhickory: ['parkhall', 27, 5.4, [.440, .262, .030]],
  fallbeech: ['parkhall', 25, 6.4, [.375, .175, .044]],
  fallwillow: ['parkweep', 15, 7.0, [.385, .400, .070]],
  baldcypress: ['parkspire', 23, 4.0, [.330, .118, .030]],
  falllinden: ['parkdome', 20, 6.0, [.520, .400, .058]],
  fallelm: ['parkvase', 23, 7.6, [.500, .340, .046]],
  fallpinoak: ['parkcone', 22, 5.2, [.300, .070, .022]],
  fallplane: ['parkopen', 25, 7.4, [.420, .300, .070]],
  fallginkgo: ['parkflame', 21, 3.7, [.640, .470, .040]],
  fallcherry: ['parklow', 7.2, 4.6, [.470, .165, .042]],
};
export const PARK_BARK = { parkhall: ['#80786a', '#474037'], parkweep: ['#7d7160', '#453d32'], parkspire: ['#8d6f58', '#4f3d31'], parkdome: ['#7b7468', '#454039'], parklow: ['#6a5650', '#382d2a'], parkvase: ['#6f675b', '#3d3831'], parkcone: ['#6d6559', '#3f3930'], parkopen: ['#b9b19a', '#7d7360'], parkflame: ['#7b7061', '#453e34'] };
/** crowns drawn by trees.js' own clump grower */
export const PARK_CROWNS = {
  parkhall: { bare: .40, env: (t) => Math.sin(Math.PI * (.12 + .78 * t)) ** .8 * (.92 + .12 * Math.sin(t * 15)), clumps: 24, per: 40, spray: 'broad', size: .30, bend: .05, trunk: .0165 },
  parkweep: { bare: .20, env: (t) => 1.05 - .50 * t ** 1.4, clumps: 25, per: 40, spray: 'long', size: .25, bend: .10, trunk: .024, flat: 1.05, weep: 1 },
  parkspire: { bare: .12, env: (t) => 1.02 - .88 * t ** .92, clumps: 26, per: 24, spray: 'fine', size: .33, bend: .015, trunk: .0230, flat: .62 },
  parkdome: { bare: .22, env: (t) => Math.sin(Math.PI * (.10 + .82 * t)) ** .82, clumps: 25, per: 42, spray: 'broad', size: .30, bend: .04, trunk: .0190 },
  // the American elm: limbs that part low and rise like a fountain, widest near the top, the ends hanging over
  parkvase: { bare: .30, env: (t) => (.30 + .86 * t ** .85) * (1 - .55 * Math.max(0, (t - .80) / .20) ** 2), clumps: 25, per: 40, spray: 'broad', size: .31, bend: .09, trunk: .0205, flat: .86 },
  // the pin oak: a straight stem to the top, its lowest branches the longest and hanging
  parkcone: { bare: .15, env: (t) => 1.06 - .84 * t ** 1.15, clumps: 27, per: 34, spray: 'broad', size: .28, bend: .015, trunk: .0195, flat: .74 },
  // the London plane: big, loose, light between its limbs, a pale trunk
  parkopen: { bare: .26, env: (t) => Math.sin(Math.PI * (.14 + .74 * t)) ** .7 * (.80 + .30 * Math.sin(t * 11 + 1)), clumps: 19, per: 40, spray: 'broad', size: .33, bend: .10, trunk: .0225 },
  // the ginkgo: a narrow flame of clear yellow
  parkflame: { bare: .16, env: (t) => Math.sin(Math.PI * (.16 + .80 * t ** .8)) ** .75 * (.9 + .16 * Math.sin(t * 17)), clumps: 24, per: 32, spray: 'fine', size: .33, bend: .03, trunk: .0190 },
  parklow: { bare: .26, env: (t) => Math.sin(Math.PI * (.24 + .58 * t)) ** .6, clumps: 15, per: 34, spray: 'small', size: .30, bend: .16, trunk: .030, flat: .62 },
};
