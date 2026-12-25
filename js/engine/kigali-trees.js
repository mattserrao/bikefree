// Kigali's trees for the engine: jacarandas that keep their colour quiet in the dusk, the broad fig that stands by old homes, silver oaks and fever trees along the avenues. [kigali treatment, 25 Dec 2026]
// New names only: a route has them by naming them in its ENGINE_ROUTES entry, trees: { gualanday0: 'jakaranda' }. The forms are more-trees.js' and rain-trees.js' own. Joined to the engine by a line at the foot of more-trees.js.
/** name → [form, height, reach, leaves' colour (linear), 'bloom'?], as in species.js */
export const KIGALI_KINDS = {
  jakaranda: ['round', 10.5, 5.8, [.128, .080, .205], 'bloom'],      // in flower, a dusky violet
  umuvumu: ['shade', 13, 7.6, [.060, .125, .030]],                   // a wild fig: as wide as it is high
  gereveriya: ['column', 15, 2.9, [.082, .128, .060]],               // silver oak: slim and feathery, along a road
  umwembe: ['round', 8.6, 4.9, [.052, .118, .028]],                  // a mango: dense and low
};
