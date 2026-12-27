// Asturias in September, for the engine: sweet chestnut broad and light, its first leaves turning; oak; birch with gold in its crown; beech in a high hall and, where it is young, low and thick; ash by the stream; old apple trees red with fruit; hawthorn with its berries on the limestone.
// New names only: a route has them by naming them in its ENGINE_ROUTES entry, trees: { castano0: 'castanu' }. They grow on forms that stand already (british-trees.js, provence-woods.js). Joined to the engine at the foot of more-trees.js. [angliru treatment, 26 Dec 2026]
// Look at them: node tools/showcase/rshoot.mjs angliru --line "t.jpg::castanu,carbayu,faya,abedul,pumar::{}"

/** name → [form, height, reach, leaves' colour (linear)], as in species.js */
export const ASTURIAN_KINDS = {
  castanu: ['crookoak', 17, 8.2, [.112, .176, .037]], castanunuevu: ['greysyc', 13, 5.4, [.160, .200, .044]], carbayu: ['crookoak', 16, 7.2, [.078, .132, .036]],
  faya: ['hall', 25, 5.8, [.120, .190, .046]], fayamoza: ['greysyc', 11, 4.6, [.150, .220, .050]], abedul: ['birch', 15, 3.6, [.270, .310, .055]], fresnu: ['airyash', 18, 5.4, [.105, .185, .062]],
  pumar: ['fellthorn', 5.4, 3.5, [.135, .205, .055]], pumarroxu: ['fellthorn', 5.0, 3.3, [.120, .180, .048]], espineru: ['bentthorn', 4.0, 2.7, [.150, .150, .042]],
};
