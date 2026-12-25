// The High Atlas in early spring, for the engine: small almonds in nearly white flower, broad walnuts in their first leaf, old grey-green junipers bent low on the dry slopes. [tichka treatment, 24 Dec 2026]
// New names only: a route has them by naming them in its ENGINE_ROUTES entry, trees: { amandier0: 'atlasalmond' }. Joined to the engine by one line in more-trees.js.

/** name → [form, height, reach, leaves' colour (linear), in flower], as in species.js */
export const ATLAS_KINDS = {
  atlasalmond: ['atlasbloom', 5.6, 3.0, [.80, .655, .665], 'bloom'], atlasalmondsmall: ['atlasbloom', 4.4, 2.4, [.84, .73, .72], 'bloom'],
  atlaswalnut: ['atlasnut', 13, 5.8, [.098, .128, .046]], atlaswalnutold: ['atlasnut', 15.5, 6.8, [.082, .110, .040]],
  thurifer: ['round', 6.2, 2.7, [.098, .112, .062]], thuriferlow: ['round', 3.9, 2.4, [.108, .120, .068]],
};
/** the crowns: an almond's open, on several bare boughs, light between its sprays; a walnut's round and full of small sprays over a tall pale trunk */
export const ATLAS_CROWNS = {
  atlasbloom: { bare: .36, env: (t) => Math.sin(Math.PI * (.14 + .74 * t)) ** .8, clumps: 19, per: 34, spray: 'broad', size: .21, bend: .12, trunk: .042 },
  atlasnut: { bare: .30, env: (t) => Math.sin(Math.PI * (.16 + .74 * t)) ** .62, clumps: 34, per: 58, spray: 'broad', size: .185, bend: .07, trunk: .034 },
};
export const ATLAS_BARK = { atlasbloom: ['#6b5a50', '#3b302b'], atlasnut: ['#9a8d80', '#5e5248'] };
