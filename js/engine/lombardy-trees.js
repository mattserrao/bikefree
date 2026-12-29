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
  mzhazel: ['mzbush', 5.2, 3.1, [.440, .350, .066]],
  mzdogwood: ['mzbush', 3.8, 2.6, [.250, .110, .046]],
  mzyoung: ['mzsapling', 9.5, 2.9, [.520, .400, .060]],
  mzmaple: ['parklow', 10.5, 5.0, [.380, .165, .046]],
};
export const LOMBARDY_CROWNS = {
  mzbush: { bare: .06, env: (t) => Math.sin(Math.PI * (.24 + .64 * t)) ** .55 * (.86 + .16 * Math.sin(t * 17)), clumps: 13, per: 26, spray: 'small', size: .36, bend: .24, trunk: .015, flat: .8, stems: 5 },
  mzsapling: { bare: .16, env: (t) => Math.sin(Math.PI * (.14 + .80 * t)) ** .8, clumps: 13, per: 22, spray: 'small', size: .34, bend: .08, trunk: .010, flat: .8, stems: 2 },
  mzfine: { bare: .26, env: (t) => Math.sin(Math.PI * (.16 + .80 * t)) ** .85, clumps: 22, per: 26, spray: 'small', size: .30, bend: .07, trunk: .0105, flat: .9, weep: .35 },
};
export const LOMBARDY_BARK = { mzfine: ['#dcd6c8', '#7d776c'], mzbush: ['#7a6a58', '#4d4238'], mzsapling: ['#857966', '#544a3d'], mzflame: ['#6f6156', '#453c35'] };
