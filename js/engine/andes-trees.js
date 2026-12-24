// The trees of Bogotá and its eastern hills: the ashes of the avenues, jacaranda and the hills' purple sietecueros in flower, the dark cloud-forest encenillo. [patios treatment, 23 Dec 2026]
// New names only: a route has them by naming them in its ENGINE_ROUTES entry, trees: { gualanday0: 'jacaranda' }. Forms are species.js' own. Joined to the engine by one line at the foot of more-trees.js.
/** name → [form, height, reach, leaves' colour (linear), 'bloom'?], as in species.js */
export const ANDES_KINDS = {
  urapan: ['round', 16, 5.8, [.070, .122, .034]],               // the ash of Bogotá's streets
  urapantall: ['round', 21, 6.6, [.058, .104, .030]],
  jacaranda: ['round', 12.5, 6.0, [.205, .150, .340], 'bloom'],
  sietecuero: ['low', 5.6, 3.0, [.120, .060, .150], 'bloom'],
  encenillodark: ['round', 13, 4.8, [.046, .074, .028]],
};
