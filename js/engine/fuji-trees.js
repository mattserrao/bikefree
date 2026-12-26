// Trees at the upper edge of Mount Fuji's woods: the larch that the wind has combed all one way, the same larch creeping over the slag knee-high, and the pale, crooked mountain birch; an oak in its first leaf for the lower woods. New names on forms the engine has
// (steppe-trees.js, wind-trees.js): a route has them by naming them in its ENGINE_ROUTES entry, trees: { arolle0: 'kazelarch' }. Joined to the engine at the foot of more-trees.js. [fuji treatment, 26 Dec 2026]
// Look at them: node tools/showcase/rshoot.mjs fuji --line "t.jpg::kazelarch,kazelow,dakekanba,karekanba::{}"
/** name → [form, height, reach, leaves' colour (linear)], as in species.js */
export const FUJI_KINDS = { kazelarch: ['windlenga', 6.2, 4.0, [.098, .104, .042]], kazelow: ['windnire', 2.3, 2.4, [.070, .076, .036]], dakekanba: ['windbirch', 7.8, 4.2, [.098, .128, .050]], wakaba: ['round', 10.5, 5.0, [.074, .122, .034]], karekanba: ['windseco', 6.4, 3.0, [.12, .11, .09]] };
export const FUJI_BARK = { kazelarch: ['#7d5f4c', '#46362d'], kazelow: ['#75594a', '#43342c'], dakekanba: ['#e8dccb', '#a58d78'], karekanba: ['#c9c3b8', '#77706a'] };
