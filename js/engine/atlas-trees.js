// The High Atlas in early spring, for the engine: small almonds in nearly white flower, broad walnuts in their first leaf, old grey-green junipers bent low on the dry slopes. [tichka treatment, 24 Dec 2026]
// New names only: a route has them by naming them in its ENGINE_ROUTES entry, trees: { amandier0: 'atlasalmond' }. Joined to the engine by one line in more-trees.js.

/** name → [form, height, reach, leaves' colour (linear), in flower], as in species.js */
export const ATLAS_KINDS = {
  atlasalmond: ['yoshino', 5.4, 3.1, [.80, .655, .665], 'bloom'], atlasalmondsmall: ['yoshino', 4.2, 2.5, [.84, .73, .72], 'bloom'],
  atlaswalnut: ['wideoak', 13, 6.0, [.098, .128, .046]], atlaswalnutold: ['wideoak', 15.5, 7.2, [.082, .110, .040]],
  thurifer: ['round', 6.2, 2.7, [.066, .088, .044]], thuriferlow: ['round', 3.9, 2.4, [.075, .095, .048]],
};
