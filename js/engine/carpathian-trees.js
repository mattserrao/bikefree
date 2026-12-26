// The Southern Carpathians' woods in the first days of October, for the engine: beech in gold, copper and late green on smooth grey columns, sycamore maple yellow, birch, old dark spruce hung to the ground, silver fir, larch turning, dwarf pine in low mats and red rowan at the edge of the trees; pears and walnuts of a village street.
// New names only: a route has them by naming them in its ENGINE_ROUTES entry, trees: { fag0: 'fagaur' }. Joined to the engine at the foot of more-trees.js. [transfagarasan treatment, 26 Dec 2026]
// Look at them: node tools/showcase/rshoot.mjs transfagarasan --line "t.jpg::fagaur,fagarama,fagverde,molidbatran::{}"

/** name → [form, height, reach, leaves' colour (linear)], as in species.js */
export const CARPATHIAN_KINDS = {
  fagaur: ['hall', 28, 6.4, [.500, .275, .036]], fagarama: ['hall', 26, 6.0, [.365, .130, .030]], fagverde: ['hall', 27, 6.2, [.250, .235, .042]],      // beech: gold, copper, the last green
  paltingalben: ['greysyc', 18, 6.4, [.520, .345, .040]], frasin: ['airyash', 19, 5.6, [.330, .310, .050]], mesteacan: ['birch', 15, 3.4, [.540, .400, .048]],
  molidbatran: ['spire', 30, 3.7, [.030, .062, .036]], molidtanar: ['spire', 20, 2.9, [.038, .076, .040]], bradalb: ['spire', 27, 4.1, [.040, .080, .058]], zadaaurie: ['spire', 19, 3.0, [.430, .270, .040]],
  jneapan: ['windnire', 1.9, 2.5, [.034, .066, .032]], scorus: ['fellthorn', 4.6, 2.7, [.285, .078, .030]], parsat: ['fellthorn', 6.4, 3.4, [.330, .250, .045]],
};
