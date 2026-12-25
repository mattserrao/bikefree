// Kigali's houses for the city blocks: glass and white offices on the ridges, shops with a deep veranda below and flats above, white villas and brick houses under tiled hipped roofs, small houses on a hillside; their boards in Kinyarwanda, French and English. [kigali treatment, 25 Dec 2026]
//
//   "cityBlocks": { "boards": "kgl", "zones": [{ fromM, toM, side?, "kind": "kg-office" | "kg-shop" | "kg-villa" | "kg-house" | "kg-hill" }] }      minM, maxM as for every kind
//   kg-office: the ridges' offices, hotels and ministries · kg-shop: a street of shops, two to four floors · kg-villa: a villa in its garden · kg-house: brick or plaster, one floor or two · kg-hill: small ones above and behind those
//
// Only numbers, colours and words, as kinds-rio.js: city-blocks.js draws the walls (its types: 1 curtain wall, 2 punched, 3 ribbon windows, 4 fins, 6 flats with balconies, 9.1 painted plaster with shutters, 9.2 coursed brick). A route that names none of these is not touched. No words here are a real shop's.
const PALE = ['#f1ece0', '#e6dfcf', '#f6f2e8', '#dcd5c6', '#e9e0cc'], WARM = ['#e3c69a', '#d9b27c', '#ecd6b0', '#cf9f6e', '#e7bd92'], BRICK = ['#a8593c', '#9a4f35', '#b5664a', '#8f4a33', '#bd7355'], COOL = ['#8fa3ad', '#a9b8bd', '#6f8792'], TILE = ['#9c4f38', '#a85a40', '#8c4632', '#b0654a'];
const KG = { noBlind: true, shop: .2, lit: .46, warm: .86, blades: 0, cornice: .3, run: [], flat: 1, awn: 0, foot: '#a88672', trim: '#f2ebdc', footM: 18 };
export const RWANDA = {
  'kg-office': { ...KG, mix: [[1, .32], [3, .24], [4, .20], [2, .14], [6, .10]], walls: [...PALE, ...PALE, ...COOL, ...WARM], minM: 14, maxM: 34, fh: 3.6, shop: .5, lit: .5, warm: .78 },
  'kg-shop': { ...KG, mix: [[6, .30], [2, .30], [9.1, .24], [3, .16]], walls: [...WARM, ...PALE, '#2f9486', '#d9a02c', '#c4553a', '#3f7cae', '#7fa7a0', '#c96f4a', '#e08a3a'], minM: 7, maxM: 14.5, fh: 3.3, shop: 1, awn: .8, lit: .52, cornice: .5, back: ['kg-house', 34, 900] },
  'kg-villa': { ...KG, lit: .36, warm: .97, mix: [[2, .6], [8, .4]], walls: [...PALE, ...PALE, ...WARM], minM: 4.4, maxM: 7.6, fh: 3.2, shop: 0, bay: 2.8, hip: TILE, cornice: 0, noParapet: true },
  'kg-house': { ...KG, lit: .38, warm: .98, mix: [[2, .5], [8, .5]], walls: [...BRICK, ...WARM, ...BRICK, ...PALE], minM: 3.8, maxM: 7, fh: 3, shop: .42, bay: 2.4, hip: TILE, cornice: 0, noParapet: true },
  'kg-hill': { ...KG, lit: .30, warm: .98, mix: [[2, .5], [8, .5]], walls: [...BRICK, ...WARM, ...BRICK, ...PALE], minM: 3.4, maxM: 6, fh: 2.9, shop: .08, bay: 2.2, hip: [...TILE, '#7f8a90'], cornice: 0, noParapet: true },
};
/** what each kind sells: rooms of the city's one sheet (tools/blender/nippon/tokyo_rooms.py) */
export const RWANDA_SHOPS = { 'kg-office': [10, 12, 5, 4], 'kg-shop': [2, 5, 0, 6, 8, 7, 4, 9, 11, 2, 12], 'kg-villa': [5], 'kg-house': [2, 5, 6], 'kg-hill': [2, 6] };
const NAME = ['IZUBA', 'UKWEZI', 'INYENYERI', 'URUMURI', 'AMAHORO', 'IKAZE', 'KU MUSOZI', 'GREEN HILL', 'SUNRISE', 'BLUE SKY', 'HILLTOP', 'CHEZ ALINE', 'KWA JEAN', 'LA COLLINE', 'BON PRIX', 'MORNING STAR', 'KWA ROSE', 'UMUCYO', 'NEW LIFE', 'LE PALMIER', 'RAINY DAY', 'CHEZ PAUL', 'GOOD HOPE', 'JACARANDA'];
const TRADE = [['IMYENDA', 'FASHION'], ['BIJOUX', 'PHONES'], ['ALIMENTATION', 'ISOKO'], ['BROCHETTES', 'RESTAURANT'], ['PAPETERIE', 'LIBRAIRIE'], ['COFFEE', 'IKAWA'], ['SALON', 'COIFFURE'], ['MILK BAR', 'AMATA'], ['INKWETO', 'SHOES'], ['PHARMACIE', 'OPTIQUE'], ['HOTEL', 'OFFICES'], ['FLEURS', 'IMBUTO'], ['QUINCAILLERIE', 'BANQUE']];
const TALL = ['IKAWA', 'SALON', 'AMATA', 'PHONES', 'IMBUTO', 'HOTEL', 'ISOKO', 'TAILOR', 'FRUITS', 'CAFE', 'VELO', 'MUSIC'];
/** a wide board: its trade first, then whose; board i is for room i % 13, eight of each        pure */
export const wideKgl = (i) => `${TRADE[i % 13][Math.floor(i / 13) % 2]} ${NAME[(i * 11 + Math.floor(i / 13) * 5) % 24]}`;
/** an upright one, a letter to a line        pure */
export const uprightKgl = (i) => TALL[(i * 7) % 12];
