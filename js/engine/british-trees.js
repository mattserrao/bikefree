// Britain's northern woods in June, for the engine: sessile oak, crooked and mossy, in close woods; ash, pale and airy; silver birch; alder by the becks; hawthorn white with may; larch in plantations; thorns bent by the west wind.
// New names only: a route has them by naming them in its ENGINE_ROUTES entry, trees: { oak0: 'felloak' }. Joined to the engine by one line in more-trees.js. [hardknott treatment, 25 Dec 2026]
// Look at them: node tools/showcase/rshoot.mjs hardknott --line "t.jpg::felloak,mossoak,fellash,silverbirch,maythorn::{}"

/** name → [form, height, reach, leaves' colour (linear)], as in species.js */
export const BRITISH_KINDS = {
  felloak: ['crookoak', 15, 7.2, [.074, .122, .028]], mossoak: ['crookoak', 11.5, 5.4, [.086, .142, .030]], parkoak: ['crookoak', 18, 8.6, [.066, .112, .028]],
  fellash: ['airyash', 19, 5.6, [.112, .172, .046]], fellsycamore: ['greysyc', 17, 6.6, [.060, .110, .032]], silverbirch: ['birch', 13.5, 3.2, [.128, .205, .050]], beckalder: ['airyash', 11, 3.4, [.056, .098, .030]],
  // [hardknott, second round, 28 Dec 2026] the same woods in the last week of September: oak still green with bronze in it, ash and birch going yellow, sycamore and rowan ahead of them, haws red on the thorns
  septoak: ['crookoak', 15, 7.2, [.150, .128, .026]], septmossoak: ['crookoak', 11.5, 5.4, [.205, .125, .024]], septash: ['airyash', 19, 5.6, [.300, .255, .040]], septsyc: ['greysyc', 17, 6.6, [.330, .175, .030]], septbirch: ['birch', 13.5, 3.2, [.470, .330, .042]], septrowan: ['airyash', 8.5, 3.2, [.400, .085, .024]], septlarch: ['spire', 21, 3.1, [.330, .270, .046]], septthorn: ['fellthorn', 4.8, 2.9, [.215, .070, .026]],
  maythorn: ['fellthorn', 5.0, 3.0, [.66, .70, .54]], greenthorn: ['fellthorn', 4.6, 2.9, [.074, .130, .034]], windthorn: ['bentthorn', 4.2, 2.8, [.080, .128, .038]], intakelarch: ['spire', 21, 3.1, [.096, .160, .046]],
};
export const BRITISH_BARK = { crookoak: ['#7d8468', '#3c4130'], airyash: ['#8f8f82', '#5a5a4e'], greysyc: ['#8d897e', '#5c584e'], fellthorn: ['#75705f', '#423e33'], bentthorn: ['#7c7768', '#48443a'] };
/** crowns drawn by trees.js' own clump grower */
export const BRITISH_CROWNS = {
  crookoak: { bare: .20, env: (t) => Math.sin(Math.PI * (.19 + .69 * t)) ** .52 * (.90 + .13 * Math.sin(t * 13)), clumps: 27, per: 46, spray: 'small', size: .27, bend: .16, trunk: .031, flat: .70 },
  airyash: { bare: .30, env: (t) => Math.sin(Math.PI * (.15 + .77 * t)) ** .68, clumps: 23, per: 38, spray: 'small', size: .30, bend: .05, trunk: .018, flat: .84 },
  greysyc: { bare: .20, env: (t) => Math.sin(Math.PI * (.18 + .72 * t)) ** .50, clumps: 28, per: 48, spray: 'broad', size: .27, bend: .04, trunk: .022, flat: .80 },
  fellthorn: { bare: .22, env: (t) => Math.sin(Math.PI * (.18 + .72 * t)) ** .58, clumps: 18, per: 46, spray: 'small', size: .30, bend: .20, trunk: .032, flat: .66 },
  bentthorn: { bare: .26, env: (t) => Math.sin(Math.PI * (.26 + .60 * t)) ** .60, clumps: 15, per: 42, spray: 'small', size: .30, bend: .42, trunk: .034, flat: .56 },
};
