// The red-rock country of the Colorado Plateau in June, for the engine, by name only: Utah junipers twisted and open, wide at the foot, grey-green; small dark pinyons; old cottonwoods by a wash, broad and dusty over a pale furrowed trunk; a bare dead juniper. [buttevalley treatment, 26 Dec 2026]
// A route has them by naming them in its ENGINE_ROUTES entry, trees: { oak0: 'utahjuniper' }. Joined to the engine by one line in more-trees.js.

/** name → [form, height, reach, leaves' colour (linear)], as in species.js */
export const PLATEAU_KINDS = {
  utahjuniper: ['plateaujuniper', 4.6, 2.3, [.058, .082, .052]], utahjuniperlow: ['plateaujuniper', 2.9, 2.0, [.068, .090, .058]],
  mesapinyon: ['plateaupinyon', 5.2, 2.0, [.060, .082, .040]], mesapinyonlow: ['plateaupinyon', 3.4, 1.5, [.066, .088, .044]],
  washcottonwood: ['plateaucottonwood', 13.5, 5.6, [.072, .122, .050]], washcottonwoodsmall: ['plateaucottonwood', 9.2, 4.0, [.082, .132, .056]],
};
export const PLATEAU_CROWNS = {
  plateaujuniper: { bare: .04, env: (t) => (1 - t * .82) ** .5 * (.74 + .26 * Math.sin(t * 13 + 1)), clumps: 20, per: 38, spray: 'broad', size: .22, bend: .16, trunk: .075 },
  plateaupinyon: { bare: .10, env: (t) => Math.sin(Math.PI * (.22 + .70 * t)) ** .8 * (.86 + .14 * Math.sin(t * 19)), clumps: 20, per: 40, spray: 'broad', size: .20, bend: .09, trunk: .055 },
  plateaucottonwood: { bare: .20, env: (t) => (t < .38 ? .62 + t : Math.sqrt(Math.max(.02, 1 - ((t - .38) / .64) ** 2))) * (.92 + .08 * Math.sin(t * 9)), clumps: 30, per: 52, spray: 'broad', size: .19, bend: .10, trunk: .050 },
};
export const PLATEAU_BARK = { plateaujuniper: ['#8a7262', '#4e3e34'], plateaupinyon: ['#6e5444', '#3e2e26'], plateaucottonwood: ['#a3968a', '#62564c'] };
