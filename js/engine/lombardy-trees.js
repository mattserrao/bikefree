// The royal park of Monza in the last week of October, for the engine: tall planes still half green, oaks in bronze, hornbeams and limes in clear yellow, copper beeches, birches with white stems, the columns of Lombardy poplars.
// An Italian wood is ochre, olive and gold; the fiery reds are the creeper's and a few field maples'. New names only: a route has them by its ENGINE_ROUTES trees map. [monza, 28 Dec 2026]
/** name → [form, height, reach, leaves' colour (linear)], as in species.js */
export const LOMBARDY_KINDS = {
  mzplane: ['parkopen', 31, 8.6, [.330, .268, .062]],
  mzplaneg: ['parkopen', 29, 8.0, [.205, .222, .054]],
  mzoak: ['parkhall', 28, 6.8, [.196, .124, .042]],
  mzoakg: ['parkdome', 24, 6.6, [.128, .142, .038]],
  mzhornbeam: ['parkflame', 20, 4.6, [.470, .352, .052]],
  mzlime: ['parkdome', 23, 6.0, [.430, .338, .058]],
  mzbeech: ['parkhall', 27, 6.6, [.285, .168, .054]],
  mzbirch: ['mzfine', 19, 3.9, [.500, .372, .062]],
  mzpoplar: ['mzflame', 27, 1.75, [.400, .352, .068]],
  mzmaple: ['parklow', 10.5, 5.0, [.380, .165, .046]],
};
export const LOMBARDY_CROWNS = {
  mzfine: { bare: .26, env: (t) => Math.sin(Math.PI * (.16 + .80 * t)) ** .85, clumps: 22, per: 26, spray: 'small', size: .30, bend: .07, trunk: .0105, flat: .9, weep: .35 },
};
export const LOMBARDY_BARK = { mzfine: ['#dcd6c8', '#7d776c'], mzflame: ['#6f6156', '#453c35'] };
