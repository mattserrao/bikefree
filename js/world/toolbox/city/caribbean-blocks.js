// A Caribbean city for the city blocks: republican villas under tiles, low painted houses, white balconied towers over a beach, shops below, their boards in Spanish. [cartagena treatment, 23 Dec 2026]
//
//   "cityBlocks": { "boards": "co", "zones": [{ fromM, toM, side?, "kind": "ct-villa" | "ct-casa" | "ct-tienda" | "ct-hotel" | "ct-torre" }] }      minM, maxM as for every kind
//   ct-villa: an island suburb's villas, two tall floors · ct-casa: low painted houses · ct-tienda: a shopping street, two to five floors · ct-hotel: the hotels on a beach front · ct-torre: what stands behind them
//
// Only numbers, colours and words: city-blocks.js draws the walls (its types: 1 curtain wall, 2 punched, 3 ribbon windows, 6 balconied flats, 9.1 painted plaster with shutters). A route that names none of these is not touched. No words here are a real shop's.
const LIME = ['#f3ecdc', '#efe4cc', '#f6f1e6', '#e9dcc0', '#f1e7d4'], PAINT = ['#e0b45c', '#d98a62', '#8fb4b8', '#e6c9a0', '#c96f56', '#a9c2a4', '#efe0c0', '#d9a07c'], WHITE = ['#f2f1ec', '#e9e8e2', '#f6f3ea', '#dfe3e4', '#efe6d6', '#e4ddcf'];
const CT = { shop: .3, lit: .4, warm: .9, blades: 0, cornice: .8, run: [], flat: 1, awn: 1, foot: '#cdbfa4' }, TILES = ['#a8573c', '#b4664a', '#9c5038'];
export const CARIBBEAN = {
  'ct-villa': { ...CT, mix: [[9.1, 1]], walls: [...LIME, ...LIME, ...PAINT], minM: 7.5, maxM: 11, fh: 4, bay: 2.8, shop: .12, awn: 0, cornice: 1, tiles: TILES, flat: 0, back: ['ct-casa', 26, 400] },
  'ct-casa': { ...CT, mix: [[9.1, 1]], walls: [...PAINT, ...LIME], minM: 5, maxM: 8.5, fh: 3.4, bay: 2.5, shop: .2, awn: 0, tiles: TILES, flat: .3 },
  'ct-tienda': { ...CT, mix: [[9.1, .5], [3, .2], [6, .3]], walls: [...LIME, ...WHITE, ...PAINT], minM: 9, maxM: 20, fh: 3.6, shop: 1, lit: .5 },
  'ct-hotel': { ...CT, mix: [[6, .66], [3, .2], [1, .14]], walls: WHITE, minM: 34, maxM: 72, fh: 3.4, shop: 1, lit: .5, warm: .85, cornice: .4 },
  'ct-torre': { ...CT, mix: [[6, .6], [3, .25], [1, .15]], walls: WHITE, minM: 40, maxM: 104, fh: 3.3, shop: .7, lit: .45, warm: .85, cornice: .3, awn: .3, back: ['ct-tienda', 70, 240] },
};
/** what each kind sells: rooms of the city's one sheet (tools/blender/nippon/tokyo_rooms.py) */
export const CARIBBEAN_SHOPS = { 'ct-villa': [5, 4, 10], 'ct-casa': [5, 2], 'ct-tienda': [0, 5, 8, 2, 7, 4, 9, 11, 1, 5, 3], 'ct-hotel': [10, 5, 7, 0, 5, 12], 'ct-torre': [5, 0, 7, 10, 2, 8] };
const NAME = ['LA BRISA', 'EL CORALITO', 'MAR ADENTRO', 'LA CEIBA', 'EL FARO', 'SOL Y SAL', 'LA PALMERA', 'EL TAMARINDO', 'LAS OLAS', 'EL BALCÓN', 'LA GAVIOTA', 'EL MANGO', 'BUENAVISTA', 'LA MAREA', 'EL CANGREJO', 'LUNA LLENA', 'LA PERLA', 'EL TIMÓN', 'CARACOL', 'EL TRAPICHE', 'LA CUMBIA', 'EL ANCLA', 'PLAYA LINDA', 'EL COCOTAL'];
const TRADE = [['MODA', 'LINO'], ['JOYAS', 'ESMERALDAS'], ['TIENDA', 'MERCADO'], ['BAR', 'CANTINA'], ['LIBROS', 'PAPEL'], ['CAFÉ', 'PANADERÍA'], ['BELLEZA', 'SPA'], ['RESTAURANTE', 'CEVICHERÍA'], ['SOMBREROS', 'HAMACAS'], ['DROGUERÍA', 'ÓPTICA'], ['HOTEL', 'HOSTAL'], ['FLORES', 'FRUTAS'], ['BANCO', 'VIAJES']];
const TALL = ['HOTEL', 'BAR', 'CAFÉ', 'HELADOS', 'COCO', 'JUGOS', 'PESCADO', 'AREPAS', 'MODA', 'SPA', 'RON', 'SALSA', 'PLAYA', 'FRUTAS', 'BUCEO', 'LINO'];
/** a wide board: its trade first, then its name; board i is for room i % 13, eight of each        pure */
export const wideCo = (i) => `${TRADE[i % 13][Math.floor(i / 13) % 2]} ${NAME[(i * 11 + Math.floor(i / 13) * 5) % 24]}`;
/** an upright one, a letter to a line        pure */
export const uprightCo = (i) => TALL[(i * 7) % 16];
