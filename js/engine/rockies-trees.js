// The trees of the Canadian Rockies in late September, by name only (as north-trees.js): larches in full gold, slim spruce and fir of the high valleys, lodgepole pine on a bare pole, aspen turned, and what a fire leaves. [icefields treatment, 26 Dec 2026]
// A route has them by naming them in its ENGINE_ROUTES entry, trees: { larch0: 'goldlarch' }. Look at them: node tools/showcase/rshoot.mjs icefields --line "t.jpg::goldlarch,engelmann,slimfir,polepine,fallaspen,charredspar,charredtree::{}"
/** name → [form, height, reach, leaves' colour (linear)], as in species.js */
export const ROCKIES_KINDS = {
  goldlarch: ['spire', 14.5, 3.1, [.66, .385, .035]], goldlarchlow: ['spire', 9, 2.4, [.70, .43, .05]], engelmann: ['spire', 19, 2.5, [.042, .074, .042]], slimfir: ['spire', 13.5, 1.75, [.050, .092, .056]],
  polepine: ['spire', 17, 1.55, [.062, .098, .036]], fallaspen: ['birch', 11.5, 2.3, [.62, .42, .045]], redbirch: ['low', 1.15, 1.2, [.200, .070, .034]], goldwillow: ['low', 1.5, 1.4, [.235, .175, .050]], charredspar: ['avenuespar', 14, 1.0, [.1, .1, .1]], charredtree: ['avenuespar', 9.5, .8, [.1, .1, .1]],
};
export const ROCKIES_BARK = { goldlarch: ['#7a5f4c', '#45352b'], goldlarchlow: ['#7a5f4c', '#45352b'], charredspar: ['#3a3431', '#12100f'], charredtree: ['#4a433f', '#171412'] };
