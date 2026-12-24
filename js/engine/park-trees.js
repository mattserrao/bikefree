// A northern city park's trees at the height of autumn, for the engine (24 Dec 2026, Central Park): tall russet oaks, hickory and copper beech with bare columns for a deep wood, willows still
// yellow-green by the water, bald cypress in rust, pale gold lindens for open lawns, low cherries for a shore. New names only: a route has them by naming them in its ENGINE_ROUTES entry,
// trees: { northoak0: 'falloak' }. Joined to the engine by one line at the foot of more-trees.js. Look at them: node tools/showcase/rshoot.mjs centralpark --line "t.jpg::falloak,fallwillow::{}"

/** name → [form, height, reach, leaves' colour (linear)], as in species.js */
export const PARK_KINDS = {
  falloak: ['parkhall', 28, 6.6, [.235, .082, .022]],
  falloakb: ['parkhall', 25, 6.2, [.300, .130, .026]],
  fallhickory: ['parkhall', 27, 5.4, [.440, .262, .030]],
  fallbeech: ['parkhall', 25, 6.4, [.375, .175, .044]],
  fallwillow: ['parkweep', 15, 7.0, [.385, .400, .070]],
  baldcypress: ['parkspire', 23, 4.0, [.330, .118, .030]],
  falllinden: ['parkdome', 20, 6.0, [.520, .400, .058]],
  fallcherry: ['parklow', 7.2, 4.6, [.470, .165, .042]],
};
export const PARK_BARK = { parkhall: ['#80786a', '#474037'], parkweep: ['#7d7160', '#453d32'], parkspire: ['#8d6f58', '#4f3d31'], parkdome: ['#7b7468', '#454039'], parklow: ['#6a5650', '#382d2a'] };
/** crowns drawn by trees.js' own clump grower */
export const PARK_CROWNS = {
  parkhall: { bare: .42, env: (t) => Math.sin(Math.PI * (.18 + .68 * t)) ** .7 * (.90 + .14 * Math.sin(t * 15)), clumps: 20, per: 34, spray: 'small', size: .30, bend: .05, trunk: .0165, flat: .70 },
  parkweep: { bare: .20, env: (t) => 1.05 - .50 * t ** 1.4, clumps: 24, per: 30, spray: 'long', size: .34, bend: .10, trunk: .024, flat: 1.05, weep: 1 },
  parkspire: { bare: .12, env: (t) => 1.02 - .88 * t ** .92, clumps: 26, per: 24, spray: 'fine', size: .33, bend: .015, trunk: .0230, flat: .62 },
  parkdome: { bare: .24, env: (t) => Math.sin(Math.PI * (.15 + .72 * t)) ** .72, clumps: 22, per: 34, spray: 'small', size: .29, bend: .04, trunk: .0190, flat: .78 },
  parklow: { bare: .26, env: (t) => Math.sin(Math.PI * (.24 + .58 * t)) ** .6, clumps: 15, per: 34, spray: 'small', size: .30, bend: .16, trunk: .030, flat: .62 },
};
