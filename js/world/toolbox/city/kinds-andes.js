// Andean building styles for a city drawn from the map: Bogotá's brick flats with their balconies, shops along an avenue, tiled houses on a hillside, and a hill barrio's painted fronts and hollow brick, their boards in Spanish. [patios treatment, 23 Dec 2026]
//
//   "cityBlocks": { "boards": "bog", "zones": [{ fromM, toM, side?, "kind": "co-flats" | "co-avenue" | "co-offices" | "co-hill-home" | "co-barrio-row" | "co-back-row" }] }      minM, maxM as for every kind
//
// Only numbers, colours and words, as kinds-britain.js: the walls are drawn by city-blocks.js (its types: 1 curtain wall, 2 punched wall, 6 flats with balconies, 8 a plain front on a foot, 9.1 painted plaster with shutters and iron, 9.2 coursed brick). A route that names none of them is not touched. No words here are a real shop's.
const LADRILLO = ['#a8583c', '#9c4f36', '#b4674a', '#8f4732', '#bd7656', '#a35f48'], CLARO = ['#e6dfd0', '#d9cfba', '#efe9dc'], PINTADO = ['#e2b84e', '#7fa8b8', '#d98a62', '#ece2c8', '#8fb08a', '#c9674c', '#e9d7a8', '#6f9ab0', '#d9a6a0', '#efe8d8', '#5f8f86', '#e0a04a'], BLOQUE = ['#b5694a', '#a85f44', '#c07a58', '#b8ada0'];
const CO = { shop: .3, lit: .16, warm: .9, blades: 0, cornice: .6, awn: 0, run: [], flat: 1, foot: '#b9ab98', trim: '#e6ddcc', footM: 18 };      // (footM: how far a wall goes on down a hillside)
export const ANDES = {
  'co-flats': { ...CO, mix: [[6, .46], [9.2, .34], [2, .20]], walls: [...LADRILLO, ...LADRILLO, ...LADRILLO, ...CLARO], minM: 15, maxM: 30, fh: 2.9, shop: .12 },
  'co-avenue': { ...CO, mix: [[6, .40], [9.2, .40], [1, .12], [2, .08]], walls: [...LADRILLO, ...LADRILLO, ...CLARO], minM: 16, maxM: 32, fh: 3.1, shop: .9, awn: .7, lit: .24, back: ['co-flats', 40, 2000] },
  'co-offices': { ...CO, mix: [[1, .5], [4, .2], [6, .3]], walls: ['#5f7684', '#6f8794', ...LADRILLO], minM: 24, maxM: 48, fh: 3.6, shop: .6, lit: .3 },
  'co-hill-home': { ...CO, mix: [[9.2, .62], [9.1, .38]], walls: [...LADRILLO, ...LADRILLO, ...CLARO], minM: 5.6, maxM: 9, fh: 2.9, shop: 0, bay: 2.6, flat: 0, tiles: ['#a05a42', '#94503a', '#ab6448'], cornice: .3 },
  'co-barrio-row': { ...CO, mix: [[9.1, .62], [9.2, .22], [2, .16]], walls: [...PINTADO, ...PINTADO, ...BLOQUE], minM: 5.6, maxM: 10.4, fh: 2.9, shop: .92, awn: 1, bay: 2.1, lit: .3, cornice: .5, back: ['co-back-row', 26, 600] },
  'co-back-row': { ...CO, mix: [[9.2, .55], [2, .25], [9.1, .20]], walls: [...BLOQUE, ...BLOQUE, ...PINTADO], minM: 5, maxM: 8.6, fh: 2.8, shop: .04, bay: 2.2, cornice: .2 },
};
/** what each kind sells: rooms of the city's one sheet */
export const ANDES_SHOPS = { 'co-flats': [5, 4, 11, 9], 'co-avenue': [5, 0, 4, 8, 9, 11, 7, 10], 'co-offices': [10, 12, 5], 'co-barrio-row': [2, 5, 7, 6, 9, 3, 2, 12, 8], 'co-back-row': [2, 5] };
const NAME = ['LA LOMA', 'EL MIRLO', 'LOS CERROS', 'DOÑA ROSA', 'EL CÓNDOR', 'LA NIEBLA', 'SAN LUIS', 'EL PINO', 'LA CIMA', 'BUEN AIRE', 'EL ALTO', 'LA QUEBRADA', 'SOL Y LUNA', 'EL COLIBRÍ', 'LA ESQUINA', 'DON PEPE', 'LA PALOMA', 'EL ROCÍO', 'LAS FLORES', 'EL SAUCE', 'LA MONTAÑA', 'EL TREBOL', 'LA GLORIA', 'EL PORVENIR'];
const TRADE = [['MODA', 'ROPA'], ['JOYAS', 'RELOJES'], ['TIENDA', 'VÍVERES'], ['ASADERO', 'PIQUETE'], ['PAPELERÍA', 'LIBROS'], ['CAFÉ', 'TINTO'], ['PELUQUERÍA', 'BARBERÍA'], ['PANADERÍA', 'POSTRES'], ['CALZADO', 'BOTAS'], ['DROGUERÍA', 'SALUD'], ['HOTEL', 'EDIFICIO'], ['FLORES', 'PLANTAS'], ['FERRETERÍA', 'TALLER']];
const TALL = ['CAFÉ', 'PAN', 'JUGOS', 'AREPAS', 'FLORES', 'LIBROS', 'ROPA', 'TINTO', 'FRUTA', 'CALDO', 'BICIS', 'MODA'];
/** a wide board: its trade first, then its name; board i is for room i % 13, eight of each        pure */
export const wideBog = (i) => `${TRADE[i % 13][Math.floor(i / 13) % 2]} ${NAME[(i * 11 + Math.floor(i / 13) * 5) % 24]}`;
/** an upright one, a letter to a line        pure */
export const uprightBog = (i) => TALL[(i * 7) % 12];
