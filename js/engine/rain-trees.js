// A temperate rainforest's trees for the engine (23 Dec 2026, Milford Road): southern beech in flat layers on a mossy bole, weeping rimu, the crowded young wood under
// them, and tall tree ferns. New names only: a route has them by naming them in its ENGINE_ROUTES entry, trees: { tawhai0: 'mossbeech' }.
// Joined to the engine by the lines at the foot of more-trees.js. Look at them: node tools/showcase/rshoot.mjs milford --line "t.jpg::mossbeech,rimutree::{}"

/** name → [form, height, reach, leaves' colour (linear)], as in species.js */
export const RAIN_KINDS = {
  mossbeech: ['layered', 27, 6.4, [.052, .098, .030]],      // silver beech, grown, in the valley
  polebeech: ['layered', 17, 3.5, [.066, .118, .034]],      // a young one, reaching for the light
  hillbeech: ['layered', 11.5, 4.0, [.070, .104, .036]],    // mountain beech: lower and broader
  rimutree: ['weeping', 29, 4.7, [.092, .118, .034]],       // a conifer of hanging, bronze-green strings
  underwood: ['thicket', 4.6, 2.3, [.040, .076, .022]],     // what fills the forest below the crowns
  tallfern: ['softfern', 6.6, 3.7, [.090, .190, .042]],     // the tree fern of the gullies (gum-trees.js softfern, grown)
};
export const RAIN_CROWNS = {
  layered: { bare: .27, env: (t) => (.50 + .58 * Math.sin(Math.PI * (.12 + .74 * t)) ** .8) * (.84 + .20 * Math.sin(t * 21)), clumps: 26, per: 31, spray: 'small', size: .345, bend: .085, trunk: .0205, flat: .40 },
  weeping: { bare: .24, env: (t) => 1.02 - .66 * t ** 1.15, clumps: 25, per: 30, spray: 'long', size: .33, bend: .035, trunk: .0165, flat: .95, weep: 1 },
  thicket: { bare: .10, env: (t) => (1.12 - .72 * t) * (.72 + .34 * Math.sin(t * 19 + 1)), clumps: 16, per: 22, spray: 'fine', size: .40, bend: .22, trunk: .018, flat: .44, stems: 2 },
};
/** Moss from the ground to the first limbs: green above brown, wet. */
export const RAIN_BARK = { layered: ['#6b7044', '#3d3f28'], weeping: ['#71634c', '#42392b'], thicket: ['#62613f', '#3b3a27'] };
