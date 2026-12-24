// Australian building styles for a city drawn from the map: honey sandstone offices and public buildings, painted Victorian terraces, brick bond stores, harbour flats, the city's glass and stone. [sydney treatment, 23 Dec 2026]
//
//   "cityBlocks": { "zones": [{ fromM, toM, side?, "kind": "au-sandstone" | "au-civic" | "au-city" | "au-terrace" | "au-rocks" | "au-wharf" | "au-flats" }] }      minM, maxM as for every kind
//
// Only numbers and colours, as kinds-britain.js: the walls are drawn by city-blocks.js (its types: 1 curtain wall, 2 punched stone, 3 ribbon windows, 4 stone fins, 6 flats with balconies, 9.2 coursed walls with stone lintels and sash windows). A route that names none of them is not touched.
const SAND = ['#d2b98e', '#c9ad80', '#dcc59c', '#c2a577', '#d8c096'], PAINT = ['#e6dcc6', '#d9c7a6', '#cfd6d2', '#e3cdb0', '#c9b79a', '#dfe0d8'], BRICK = ['#93594a', '#84503f', '#a0664f', '#8c5544'], GLASS = ['#4f6b7c', '#5f7c8c', '#435a69', '#73909c', '#3d5563'], PALE = ['#cfc6b4', '#d8d2c4', '#bdb6a8', '#c8bfae'];
const AU = { shop: .6, lit: .34, warm: .9, blades: 0, boards: 0, cornice: 1, awn: 0, run: [], flat: 1, foot: '#c4a97c', trim: '#efe6d2' };
export const AUSTRALIA = {
  'au-sandstone': { ...AU, mix: [[9.2, 1]], walls: SAND, minM: 16, maxM: 26, fh: 4.0, shop: .85, awn: .7 },
  'au-civic': { ...AU, mix: [[9.2, 1]], walls: SAND, minM: 11, maxM: 19, fh: 4.3, shop: 0, lit: .4, cornice: .95 },
  'au-city': { ...AU, mix: [[1, .40], [4, .26], [9.2, .22], [3, .12]], walls: [...GLASS, ...PALE, ...SAND], minM: 24, maxM: 74, fh: 3.9, shop: .8, lit: .5, warm: .7, awn: .5 },
  'au-terrace': { ...AU, mix: [[9.2, 1]], walls: [...PAINT, ...PAINT, ...SAND, ...BRICK], minM: 7.5, maxM: 11, fh: 3.4, shop: .12, lit: .4, cornice: .8, foot: '#b59a72' },
  'au-rocks': { ...AU, mix: [[9.2, 1]], walls: [...SAND, ...SAND, ...BRICK, '#e6dcc6'], minM: 8, maxM: 15, fh: 3.6, shop: .6, lit: .44, awn: .6 },
  'au-wharf': { ...AU, mix: [[9.2, 1]], walls: [...BRICK, ...BRICK, ...SAND], minM: 12, maxM: 19, fh: 3.9, shop: .3, lit: .4, cornice: .8 },
  'au-flats': { ...AU, mix: [[6, .5], [9.2, .5]], walls: [...PALE, ...BRICK, ...PAINT], minM: 9, maxM: 26, fh: 3.1, shop: .1, lit: .42 },
};
