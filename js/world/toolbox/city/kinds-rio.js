// Rio's houses for the city blocks: pale balconied flats along a beach, shops with flats over them, low painted houses on a hillside and hollow brick stepped up behind, their boards in Portuguese. [rio treatment, 24 Dec 2026]
//
//   "cityBlocks": { "boards": "rio", "zones": [{ fromM, toM, side?, "kind": "rj-orla" | "rj-loja" | "rj-predio" | "rj-casa" | "rj-morro" }] }      minM, maxM as for every kind
//   rj-orla: the front row on a beach, ten to thirteen floors · rj-predio: the flats behind it · rj-loja: a shopping street · rj-casa: a quiet street of painted houses · rj-morro: a hillside of small brick and plaster houses
//
// Only numbers, colours and words, as kinds-andes.js: city-blocks.js draws the walls (its types: 1 curtain wall, 2 punched, 3 ribbon windows, 6 flats with balconies, 9.1 painted plaster with shutters, 9.2 coursed brick). A route that names none of these is not touched. No words here are a real shop's.
const CLARO = ['#f2eee4', '#e9e3d5', '#f6f3ec', '#e2dccd', '#ece4d2', '#dfe2e0'], AREIA = ['#dcc9a4', '#cfb88f', '#e4d3b2', '#c9ad86'], PASTEL = ['#e8c8a4', '#a9c8c2', '#e6b29c', '#efdba6', '#bccfd8', '#d9b9ac', '#c5d1ae'], VIVO = ['#e0a53f', '#4f93a4', '#d5684c', '#6fa27c', '#e6c65c', '#c0607c', '#efe6d2', '#3f7fa8', '#dd8a4a'], TIJOLO = ['#b8674a', '#ab5c40', '#c4775a', '#c9bfae'];
const RJ = { shop: .3, lit: .42, warm: .88, blades: 0, cornice: .4, run: [], flat: 1, awn: 0, foot: '#c2b49c', trim: '#f4efe4', footM: 16 };
export const RIO = {
  'rj-orla': { ...RJ, mix: [[6, .70], [3, .18], [1, .12]], walls: [...CLARO, ...CLARO, ...AREIA, '#b9c9cc'], minM: 32, maxM: 44, fh: 3.2, bay: 3.4, shop: .72, lit: .5, awn: .5, back: ['rj-predio', 46, 900] },
  'rj-predio': { ...RJ, mix: [[6, .52], [2, .24], [3, .16], [9.1, .08]], walls: [...CLARO, ...AREIA, ...PASTEL], minM: 18, maxM: 38, fh: 3.1, shop: .3 },
  'rj-loja': { ...RJ, mix: [[6, .46], [9.1, .32], [3, .14], [2, .08]], walls: [...CLARO, ...PASTEL, ...AREIA], minM: 11, maxM: 26, fh: 3.3, shop: 1, lit: .5, awn: 1, cornice: .6, back: ['rj-predio', 34, 900] },
  'rj-casa': { ...RJ, mix: [[9.1, 1]], walls: [...VIVO, ...PASTEL, ...CLARO], minM: 6, maxM: 9.5, fh: 3.3, bay: 2.5, shop: .16, cornice: .8, flat: .15, tiles: ['#b0603f', '#a4553a', '#bd6f4d'] },
  'rj-morro': { ...RJ, mix: [[9.2, .42], [2, .28], [9.1, .30]], walls: [...TIJOLO, ...VIVO, ...TIJOLO], minM: 5, maxM: 11, fh: 2.8, bay: 2.2, shop: .06, cornice: .15 },
};
/** what each kind sells: rooms of the city's one sheet (tools/blender/nippon/tokyo_rooms.py) */
export const RIO_SHOPS = { 'rj-orla': [10, 5, 7, 0, 5, 12, 3], 'rj-predio': [5, 4, 9, 2], 'rj-loja': [5, 0, 3, 8, 2, 7, 4, 9, 11, 1, 6], 'rj-casa': [5, 2, 7], 'rj-morro': [2, 5] };
const NAME = ['DA PRAÇA', 'DO ZÉ', 'BOA ONDA', 'DA ESQUINA', 'BEIRA-MAR', 'SOL NASCENTE', 'DA TIA LU', 'MARESIA', 'DO PORTO', 'DAS FLORES', 'LUA CHEIA', 'DO MORRO', 'ALVORADA', 'BEM-TE-VI', 'DA GÁVEA', 'SABIÁ', 'DO JOCA', 'PRIMAVERA', 'DA PONTE', 'CAJUEIRO', 'DO HORTO', 'AZULÃO', 'DA LAGOA', 'PITANGA'];
const TRADE = [['MODA', 'BIQUÍNIS'], ['JOIAS', 'RELÓGIOS'], ['MERCADO', 'QUITANDA'], ['BOTECO', 'BAR'], ['LIVROS', 'PAPELARIA'], ['CAFÉ', 'PADARIA'], ['SALÃO', 'BARBEARIA'], ['SUCOS', 'AÇAÍ'], ['SURFE', 'CHINELOS'], ['FARMÁCIA', 'ÓTICA'], ['HOTEL', 'POUSADA'], ['FLORES', 'FRUTAS'], ['CÂMBIO', 'VIAGENS']];
const TALL = ['SUCOS', 'BAR', 'CAFÉ', 'PASTEL', 'AÇAÍ', 'CHOPE', 'PRAIA', 'SAMBA', 'MODA', 'SURFE', 'FRUTAS', 'LIVROS', 'COCO', 'HOTEL', 'PEIXE', 'DISCOS'];
/** a wide board: its trade first, then whose; board i is for room i % 13, eight of each        pure */
export const wideRio = (i) => `${TRADE[i % 13][Math.floor(i / 13) % 2]} ${NAME[(i * 11 + Math.floor(i / 13) * 5) % 24]}`;
/** an upright one, a letter to a line        pure */
export const uprightRio = (i) => TALL[(i * 7) % 16];
