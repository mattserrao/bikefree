// The royal park of Monza in the last week of October, for the engine: tall planes still half green, oaks in bronze, hornbeams and limes in clear yellow, copper beeches, birches with white stems, the columns of Lombardy poplars.
// An Italian wood is ochre, olive and gold; the fiery reds are the creeper's and a few field maples'. New names only: a route has them by its ENGINE_ROUTES trees map. [monza, 28 Dec 2026]
/** name → [form, height, reach, leaves' colour (linear)], as in species.js */
export const LOMBARDY_KINDS = {
  mzplane: ['parkopen', 31, 8.6, [.330, .268, .062]],
  mzplaneg: ['parkopen', 29, 8.0, [.205, .222, .054]],
  mzoak: ['parkhall', 28, 6.8, [.232, .118, .034]],
  mzoakg: ['parkdome', 24, 6.6, [.128, .142, .038]],
  mzhornbeam: ['parkflame', 20, 4.6, [.470, .352, .052]],
  mzlime: ['parkdome', 23, 6.0, [.430, .338, .058]],
  mzbeech: ['parkhall', 27, 6.6, [.335, .162, .046]],
  mzbirch: ['mzfine', 19, 3.9, [.500, .372, .062]],
  mzpoplar: ['mzcolumn', 27, 2.5, [.400, .352, .068]],
  mzmaple: ['parklow', 10.5, 5.0, [.440, .168, .040]],
};
export const LOMBARDY_CROWNS = {
  mzcolumn: { bare: .08, env: (t) => Math.sin(Math.PI * (.20 + .74 * t)) ** .55 * 1.02, clumps: 27, per: 26, spray: 'fine', size: .36, bend: .012, trunk: .0185 },
  mzfine: { bare: .26, env: (t) => Math.sin(Math.PI * (.16 + .80 * t)) ** .85, clumps: 22, per: 26, spray: 'small', size: .30, bend: .07, trunk: .0105, flat: .9, weep: .35 },
};
export const LOMBARDY_BARK = { mzcolumn: ['#7a6f60', '#443c32'], mzfine: ['#dcd6c8', '#7d776c'] };
