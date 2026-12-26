// Iceland's birch, by name only (as wind-trees.js): the low crooked birch of a sheltered valley, and the thicket the wind keeps shorn. A route has them by naming them in its ENGINE_ROUTES entry, trees: { bjork0: 'dalbirki' }. [dynjandi treatment, 25 Dec 2026]
// Look at them: node tools/showcase/rshoot.mjs dynjandi --line "t.jpg::dalbirki,kjarrbirki::{}"
/** name → [form, height, reach, leaves' colour (linear)], as in species.js; the forms are species.js's birch and steppe-trees.js's windnire */
export const ICELAND_KINDS = { dalbirki: ['birch', 5.0, 2.2, [.112, .150, .044]], kjarrbirki: ['windnire', 2.7, 2.7, [.098, .132, .040]] };
