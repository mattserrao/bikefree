// The houses of a mild lake shore north of the Alps for a town drawn from the map: villas and flats in cream, straw, rose and pearl plaster with shutters under brown tiles, old towns, wine villages. [lavaux treatment, 24 Dec 2026]
//
//   "cityBlocks": { "zones": [{ fromM, toM, side?, "kind": "ch-villa" | "ch-quay" | "ch-old" | "ch-wine" }], "otherwise": "ch-villa" }      minM, maxM as for every kind
//
// Only numbers and colours: the walls are drawn by city-blocks.js (its type 9.1: painted plaster with shutters). A route that names none of them is not touched.
const PLASTER = ['#efe7d6', '#ecdcb2', '#e6c8b6', '#e2dfd6', '#f2ecdf', '#e6d09e', '#d8ddd8', '#ecd6c2', '#e9dfc6', '#d0d9d1'], TILES = ['#8f5a45', '#9c634a', '#7f5444', '#a56c52', '#8a5f50'], SLATE = ['#6a727a', '#757d84', '#5f676f'];
const CH = { mix: [[9.1, 1]], blades: 0, boards: 0, warm: .95, lit: .34, cornice: .7, run: [], awn: 0, trim: '#f1ebdd', foot: '#cfc6b2' };
export const LEMAN = {
  'ch-villa': { ...CH, walls: PLASTER, minM: 6.4, maxM: 9.8, fh: 3, shop: 0, tiles: TILES },
  'ch-quay': { ...CH, mix: [[9.1, .7], [9, .3]], walls: PLASTER, minM: 13, maxM: 19, fh: 3.3, shop: .5, cornice: 1, awn: 1, run: [1], mansard: SLATE },
  'ch-old': { ...CH, walls: PLASTER, minM: 9, maxM: 13, fh: 3, shop: .35, tiles: TILES },
  'ch-wine': { ...CH, walls: PLASTER, minM: 6.4, maxM: 10, fh: 2.9, shop: 0, tiles: TILES },
};
