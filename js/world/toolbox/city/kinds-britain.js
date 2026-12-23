// British building styles for a city drawn from the map: Portland stone ministries, clubs in cream stucco, red brick with white stone, the City's glass, warehouses, flats across a river. [london treatment, 23 Dec 2026]
//
//   "cityBlocks": { "zones": [{ fromM, toM, side?, "kind": "gb-ministry" | "gb-portland" | "gb-stucco" | "gb-mansion" | "gb-city" | "gb-street" | "gb-wharf" | "gb-bankside" }] }      minM, maxM as for every kind
//
// Only numbers and colours: the walls are drawn by city-blocks.js (its types: 1 curtain wall, 2 punched stone, 4 stone fins, 8 a stone foot with plain floors, 9.0 cut stone, 9.1 plaster, 9.2 brick with white lintels). A route that names none of them is not touched.
const PORTLAND = ['#d9d3c4', '#cfc8b8', '#e0dacb', '#c8c1b1', '#d4cdbd'], STUCCO = ['#efe9dc', '#e9e2d2', '#f2ede2', '#e6dcc6', '#ece4d6'], RED = ['#8a5546', '#966050', '#7d4c3f', '#a06f5c', '#8f5a4a'], STOCK = ['#a58c66', '#b0966e', '#95805f', '#a98a5c'], GLASS = ['#5d7482', '#6f8794', '#4d6270', '#8296a0', '#53707a'];
const GB = { shop: .6, lit: .3, warm: .9, blades: 0, boards: 0, cornice: 1, awn: 0, run: [], flat: 1, foot: '#c9c2b2', trim: '#e6e1d4' };
export const BRITAIN = {
  'gb-ministry': { ...GB, mix: [[9, 1]], walls: PORTLAND, minM: 20, maxM: 27, fh: 4.4, shop: 0, lit: .34, cornice: 1.35, foot: '#c2bbab' },
  'gb-portland': { ...GB, mix: [[9, .8], [8, .2]], walls: [...PORTLAND, ...PORTLAND, ...STOCK], minM: 20, maxM: 29, fh: 3.8, shop: .85, awn: .4 },
  'gb-stucco': { ...GB, mix: [[9.1, .75], [9, .25]], walls: STUCCO, minM: 15, maxM: 21, fh: 3.9, shop: 0, lit: .36, cornice: 1.2, foot: '#e2dac8', trim: '#23262b' },
  'gb-mansion': { ...GB, mix: [[9.2, .55], [9, .45]], walls: [...RED, ...PORTLAND], minM: 21, maxM: 29, fh: 3.7, shop: .2, lit: .4, cornice: 1.2, mansard: ['#4d555c', '#59626a', '#434b52'], mansardShare: .6, foot: '#d3cbb9' },
  'gb-city': { ...GB, mix: [[9, .38], [1, .24], [4, .2], [9.2, .18]], walls: [...PORTLAND, ...GLASS, ...PORTLAND, ...RED], minM: 22, maxM: 40, fh: 3.8, shop: .8, lit: .46, warm: .75, awn: .3 },
  'gb-street': { ...GB, mix: [[9.2, .6], [9.1, .2], [9, .2]], walls: [...RED, ...STOCK, ...STUCCO], minM: 11, maxM: 17, fh: 3.4, shop: .96, lit: .42, awn: .8 },
  'gb-wharf': { ...GB, mix: [[9.2, 1]], walls: [...STOCK, ...STOCK, ...RED], minM: 14, maxM: 22, fh: 3.7, shop: .2, lit: .36, cornice: .8 },
  'gb-bankside': { ...GB, mix: [[2, .3], [9, .25], [9.2, .25], [1, .2]], walls: [...PORTLAND, ...STOCK, ...GLASS, ...RED], minM: 16, maxM: 44, fh: 3.8, shop: .4, lit: .5 },
};
