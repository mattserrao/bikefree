// Cape Town's Atlantic seaboard for the city blocks: white and sand-coloured villas stepped up a hillside, a strip of cafés over a beach, seaside flats in faded colours, old cottages under tin. [chapmans treatment, 24 Dec 2026]
//
//   "cityBlocks": { "boards": "en", "zones": [{ fromM, toM, side?, "kind": "cpt-villa" | "cpt-cottage-home" | "cpt-cafe" | "cpt-beachflats" | "cpt-back" }] }      minM, maxM as for every kind
//
// Only numbers and colours, as kinds-australia.js: city-blocks.js draws the walls (its types: 2 punched, 3 ribbon windows, 6 flats with balconies, 9.1 painted plaster with shutters, 9.2 coursed walls with sash windows). A route that names none of them is not touched.
const WHITE = ['#f1eee6', '#e8e3d8', '#f5f1e8', '#e2ddd2'], SAND = ['#d9c8a8', '#cbb693', '#c2a985', '#dccbb0'], STONE = ['#a89a86', '#8f8577', '#b7aa96'], FADED = ['#e9c9a4', '#e3ab94', '#a9c8c4', '#f0dba2', '#b7cbd6', '#dfb9a8', '#c9d2b0'], BRIGHT = ['#d98a62', '#7fa9b0', '#e0b85c', '#c96f5f', '#8fae8a'];
const CPT = { shop: .3, lit: .42, warm: .92, blades: 0, cornice: .5, run: [], flat: 1, awn: 0, foot: '#b9ac98', trim: '#f4efe4' }, TIN = ['#7d8a8c', '#8c5a4a', '#5f6f6a', '#a9563f'];
export const CAPE = {
  'cpt-villa': { ...CPT, mix: [[6, .40], [3, .24], [9.1, .36]], walls: [...WHITE, ...WHITE, ...SAND, ...STONE, ...FADED], minM: 6, maxM: 13, fh: 3.2, bay: 3.2, shop: 0, cornice: .3 },
  'cpt-cottage-home': { ...CPT, mix: [[9.1, .6], [9.2, .4]], walls: [...FADED, ...WHITE, ...BRIGHT], minM: 5.2, maxM: 8.5, fh: 3.1, bay: 2.6, shop: .06, flat: .1, tiles: TIN },
  'cpt-cafe': { ...CPT, mix: [[6, .45], [9.1, .35], [3, .20]], walls: [...WHITE, ...FADED, ...FADED, ...SAND], minM: 8, maxM: 15, fh: 3.6, shop: 1, lit: .6, awn: 1 },
  'cpt-beachflats': { ...CPT, mix: [[6, .55], [9.1, .25], [3, .20]], walls: [...FADED, ...WHITE, ...SAND, ...FADED], minM: 14, maxM: 38, fh: 3.1, shop: .5, lit: .5, awn: .4, cornice: .6, back: ['cpt-back', 60, 260] },
  'cpt-back': { ...CPT, mix: [[6, .5], [9.1, .3], [2, .2]], walls: [...WHITE, ...FADED, ...SAND], minM: 8, maxM: 26, fh: 3.1, shop: .1 },
};
/** what each kind sells: rooms of the city's one sheet (tools/blender/nippon/tokyo_rooms.py) */
export const CAPE_SHOPS = { 'cpt-villa': [5, 4], 'cpt-cottage-home': [5, 2, 4], 'cpt-cafe': [5, 7, 3, 0, 5, 8, 7], 'cpt-beachflats': [5, 0, 7, 4, 10, 8, 2], 'cpt-back': [5, 4, 10] };
