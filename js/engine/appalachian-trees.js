// The southern Appalachians' woods in the third week of October, for the engine: tulip poplar tall and yellow, sugar maple orange, red maple and dogwood
// scarlet, oak in russet, beech in copper on smooth grey columns, birch gold, hickory; eastern hemlock and red spruce dark between them; rhododendron as a
// tree of crooked stems under shining leaves; an old orchard's apple. (24 Dec 2026, Linn Cove Viaduct)
// New names only: a route has them by naming them in its ENGINE_ROUTES entry, trees: { sugar0: 'sugarflame' }. Joined to the engine by one line in more-trees.js.
// Look at them: node tools/showcase/rshoot.mjs linncove --line "t.jpg::sugarflame,tulipgold::{}"

/** name → [form, height, reach, leaves' colour (linear)], as in species.js */
export const APPALACHIA_KINDS = {
  sugarflame: ['fullmaple', 22, 6.4, [.560, .205, .026]], sugargold: ['fullmaple', 20, 6.0, [.590, .330, .036]],
  mapleblood: ['fullmaple', 16.5, 4.9, [.400, .048, .018]], dogwoodred: ['tierlow', 6.2, 3.8, [.330, .046, .034]],
  tulipgold: ['tulip', 31, 5.4, [.580, .405, .042]], hickorygold: ['tulip', 24, 5.0, [.500, .300, .034]],
  oakrust: ['wideoak', 22, 7.6, [.270, .100, .026]], oakwine: ['wideoak', 20, 7.0, [.235, .052, .022]], oaklate: ['wideoak', 22, 7.4, [.135, .150, .032]],
  beechcopper: ['greyhall', 25, 6.2, [.430, .215, .050]], birchgold: ['birch', 16, 3.7, [.560, .410, .052]],
  hemlockdeep: ['spire', 25, 4.3, [.034, .062, .030]], redspruce: ['spire', 17, 2.5, [.030, .052, .028]],
  // on the high shoulders, kept low by the wind
  ridgeoak: ['wideoak', 9.5, 4.3, [.285, .110, .028]], ridgewine: ['wideoak', 8.5, 3.8, [.270, .056, .022]], ridgemaple: ['fullmaple', 9, 3.2, [.430, .060, .020]], ridgebirch: ['birch', 10, 2.7, [.560, .400, .050]], ridgegold: ['fullmaple', 10, 3.5, [.570, .265, .030]],
  rhodotree: ['rhodo', 3.7, 2.3, [.030, .064, .027]], heathred: ['rhodo', 1.25, 1.35, [.290, .056, .026]], applefall: ['tierlow', 5.6, 3.3, [.250, .215, .048]],
  // grown in the open, crowns round as a dome: farm and village trees [eriecanal treatment, 26 Dec 2026]
  domeflame: ['domemaple', 20, 7.0, [.560, .205, .026]], domegold: ['domemaple', 19, 6.6, [.590, .330, .036]], domeblood: ['domemaple', 16, 5.6, [.400, .048, .018]], domerust: ['domeoak', 19, 8.4, [.290, .108, .026]],
};
export const APPALACHIA_BARK = { fullmaple: ['#7b7166', '#463e36'], tulip: ['#8d857a', '#534b42'], wideoak: ['#6e655b', '#3b342d'], greyhall: ['#b3b3aa', '#85877e'], tierlow: ['#75695e', '#40372f'], rhodo: ['#8a7462', '#54443a'], domemaple: ['#7b7166', '#463e36'], domeoak: ['#6e655b', '#3b342d'] };
/** crowns drawn by trees.js' own clump grower */
export const APPALACHIA_CROWNS = {
  fullmaple: { bare: .22, env: (t) => Math.sin(Math.PI * (.13 + .79 * t)) ** .72, clumps: 27, per: 46, spray: 'broad', size: .28, bend: .05, trunk: .021 },
  tulip: { bare: .40, env: (t) => Math.sin(Math.PI * (.17 + .74 * t)) ** .60 * (1.04 - .22 * t), clumps: 25, per: 44, spray: 'broad', size: .29, bend: .018, trunk: .0155 },
  wideoak: { bare: .25, env: (t) => Math.sin(Math.PI * (.17 + .72 * t)) ** .58 * (.92 + .10 * Math.sin(t * 11)), clumps: 26, per: 44, spray: 'broad', size: .27, bend: .08, trunk: .026, flat: .78 },
  greyhall: { bare: .38, env: (t) => Math.sin(Math.PI * (.18 + .70 * t)) ** .7, clumps: 24, per: 44, spray: 'small', size: .28, bend: .03, trunk: .0165, flat: .72 },
  tierlow: { bare: .26, env: (t) => Math.sin(Math.PI * (.20 + .66 * t)) ** .6, clumps: 16, per: 42, spray: 'small', size: .30, bend: .12, trunk: .028, flat: .55 },
  rhodo: { bare: .14, env: (t) => Math.sin(Math.PI * (.24 + .58 * t)) ** .45 * (.86 + .16 * Math.sin(t * 17)), clumps: 15, per: 40, spray: 'broad', size: .25, bend: .20, trunk: .022, flat: .70, stems: 4 },
  domemaple: { bare: .20, env: (t) => Math.sqrt(Math.max(.02, 1 - ((t - .34) / (t < .34 ? .46 : .69)) ** 2)), clumps: 28, per: 46, spray: 'broad', size: .27, bend: .05, trunk: .021 },
  domeoak: { bare: .22, env: (t) => Math.sqrt(Math.max(.02, 1 - ((t - .28) / (t < .28 ? .42 : .75)) ** 2)) * (.95 + .07 * Math.sin(t * 11)), clumps: 28, per: 44, spray: 'broad', size: .26, bend: .09, trunk: .027, flat: .8 },
};
