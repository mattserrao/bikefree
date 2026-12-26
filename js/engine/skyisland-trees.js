// The trees of the Santa Catalinas, a mountain that stands in the desert like an island: tall old saguaros and slim young ones, grey and dark evergreen oaks, alligator juniper, blue Arizona cypress, white-barked sycamore along a creek, ponderosa pine with orange bark, Douglas and corkbark fir, aspen in summer leaf. [lemmon treatment, 26 Dec 2026]
// New names only: a route has them by naming them in its ENGINE_ROUTES entry, trees: { saguaro0: 'oldsaguaro' }. Their forms are the engine's own; joined to it by two lines in more-trees.js.
/** name → [form, height, reach, leaves' colour (linear)], as in species.js */
export const SKYISLAND_KINDS = {
  oldsaguaro: ['saguaro', 13.5, 2.7, [.086, .126, .062]], youngsaguaro: ['saguaro', 7.5, 1.35, [.100, .140, .068]], greenpaloverde: ['paloverde', 6.6, 4.2, [.205, .245, .050]],
  emoryoak: ['round', 9.0, 5.4, [.050, .074, .030]], silveroakaz: ['round', 7.6, 4.8, [.098, .118, .068]], alligatorjuniper: ['atlasjuniper', 6.4, 3.0, [.080, .108, .074]],
  bluecypress: ['spire', 17, 2.7, [.072, .108, .088]], whitesycamore: ['greysyc', 17, 7.2, [.118, .190, .046]],
  redponderosa: ['pine', 27, 5.0, [.060, .094, .034]], tallponderosa: ['pine', 33, 5.4, [.054, .086, .032]], douglasfir: ['spire', 30, 4.1, [.030, .056, .030]], corkbarkfir: ['spire', 20, 2.5, [.044, .078, .060]], summeraspen: ['birch', 17, 3.2, [.165, .275, .055]],
};
export const SKYISLAND_BARK = { redponderosa: ['#b06a3c', '#6e3a22'], tallponderosa: ['#a8623a', '#663620'], whitesycamore: ['#e6e0d2', '#a89f8c'], bluecypress: ['#8a5a44', '#5a3a2e'] };
