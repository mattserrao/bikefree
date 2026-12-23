// Building kit: surface codes (shared with the facade shader) and regional style presets.
//
// A style says how the buildings of one stretch of road are made: which kinds of building it has, which
// colour schemes go together, what the walls and roofs are made of, the roof shapes and pitch, the windows,
// and how often each extra (balconies, dormers, woodpiles, sundials…) turns up. A scene picks a preset by
// name for each stretch and can override any key (colours belong to the place, so a scene usually brings
// its own `schemes`):
//
//   "buildingKit": { "styles": [ { "fromM": 0, "toM": 4800, "preset": "provence", "schemes": [ … ] }, … ] }
//
// Weights ({ name: weight }) are picked from with the building's seed, so a building always comes out the same.

import { NORTH_GERMAN_PRESETS } from './north-german.js';   // [osn-f]

/** Surface codes: what a face is made of. The facade shader draws the pattern (no textures, no geometry). */
export const S = {
  PLAIN: 0, RENDER: 1, ROUGH: 2, RUBBLE: 3, ASHLAR: 4, BRICK: 5, LAP: 6, BOARDS: 7, LOGS: 8, WSHINGLE: 9,
  TIMBER: 10, METAL: 11, CONCRETE: 12, GLASS: 13, BALUSTER: 14, GENOISE: 15, SUNDIAL: 16, WOOD: 17,
  DOOR: 18, GARAGE: 19, BARNDOOR: 20, AWNING: 21, LOGEND: 22, LEAF: 23, STEEL: 24, SOLAR: 25, GRAVEL: 26,
  SOIL: 27, SOFFIT: 28, POT: 29, RAILING: 30, BENCH: 31, CLOTH: 32,   // (CLOTH [11 Dec]: sways in the wind — facade-material.js)
  // roofs
  R_CANAL: 40, R_TILE: 41, R_SCALE: 42, R_SLATE: 43, R_LAUZE: 44, R_SEAM: 45, R_CORR: 46, R_SHINGLE: 47, R_FLAT: 48, R_ASPHALT: 49,
};
/** Wall materials by name (style keys) → code. */
export const WALLS = { render: S.RENDER, rough: S.ROUGH, rubble: S.RUBBLE, ashlar: S.ASHLAR, brick: S.BRICK, lap: S.LAP,
  boards: S.BOARDS, logs: S.LOGS, shingle: S.WSHINGLE, timber: S.TIMBER, metal: S.METAL, concrete: S.CONCRETE, glass: S.GLASS };
export const ROOFS = { canal: S.R_CANAL, tile: S.R_TILE, scale: S.R_SCALE, slate: S.R_SLATE, lauze: S.R_LAUZE, seam: S.R_SEAM,
  corrugated: S.R_CORR, shingle: S.R_SHINGLE, flat: S.R_FLAT, asphalt: S.R_ASPHALT };
/** Window sets (the shader draws the window, frame, muntins, shutters, sill and surround). */
export const W = { NONE: 0, FRENCH: 1, FARM: 2, CHALET: 3, RESORT: 4, CHURCH: 5, BARN: 6, SASH: 7, SHOP: 8, PICTURE: 9, TALL: 10, LOW: 11 };
export const WINDOW_SETS = { french: W.FRENCH, farm: W.FARM, chalet: W.CHALET, resort: W.RESORT, church: W.CHURCH, barn: W.BARN, sash: W.SASH };
/** Half width and bay width (m) of each window set: a bay is a window and the wall round it. */
export const WINDOW_BAY = { [W.FRENCH]: [.5, 2.9], [W.FARM]: [.33, 2.6], [W.CHALET]: [.6, 2.8], [W.RESORT]: [1.1, 3.4], [W.CHURCH]: [.45, 4.2],
  [W.BARN]: [.3, 3.2], [W.SASH]: [.45, 2.6] };

/** Typical colours of each roof material (a scheme can override the roof colour). */
export const ROOF_COLORS = {
  canal: ['#b0664a', '#b97a5c', '#a4604a', '#bd8a68'],
  tile: ['#8e5240', '#7a4a3a', '#86604e', '#6e4e42'],
  scale: ['#87503e', '#965e48', '#7a4a3c', '#6b5a50'],
  slate: ['#4e5258', '#5a5e63', '#45484d'],
  lauze: ['#7e7a72', '#8d877c', '#6f6c66', '#938a7a'],
  // standing seam: galvanised, weathered, and the upstate farm colours (barn red, forest green, a faded blue)
  seam: ['#5f6164', '#6d5b4f', '#4c5156', '#7b7f80', '#4f5e52', '#7a2f28', '#8e3b2f', '#3f5e47', '#4a5f6e', '#9a9c9a'],
  corrugated: ['#8a8d8f', '#7a6250', '#6e7476'],
  shingle: ['#7d7266', '#8a7c6a', '#6c645a'],
  flat: ['#8f8b84', '#7f7c76'],
  // asphalt shingle: the greys and browns of real lots (weathered light grey, charcoal, driftwood, a muted green, a red)
  asphalt: ['#4b4d50', '#5c5752', '#3f4244', '#6a5f55', '#4d5547', '#5a4640', '#77736c', '#33363a', '#7f7464', '#4f5a4e', '#5a3e38', '#66686b'],
};

/** Every key a style can have, with generic defaults (a plain rendered village, pitched tile roofs). */
export const DEFAULT_STYLE = {
  // which kinds of building this stretch has (only those the footprint allows are drawn from)
  archetypes: { cottage: 1, village: 1, farmhouse: .6, chalet: 0, mazot: 0, block: .1, shed: 1 },
  // colour schemes that belong together: walls, shutters (trim), window frames, surrounds and doors (accent)
  schemes: [
    { wall: '#e3d6bd', trim: '#5f7f86', frame: '#efebe2', accent: '#f1ece2' },
    { wall: '#d9c4a0', trim: '#7d5a3c', frame: '#efebe2', accent: '#ece2cf' },
    { wall: '#ece4d4', trim: '#6c7d5c', frame: '#f3efe6', accent: '#d7cbb3' },
  ],
  walls: { render: .6, rough: .25, rubble: .15 },     // main body
  plinth: .4,                                          // share with a stone plinth (rendered walls)
  upper: {},                                           // material of a timber upper storey: { boards: .3 } (share)
  gable: {},                                           // material of the gable triangles: { boards: .3 }
  barn: { boards: .7, rubble: .3 },                    // barn ends of farmhouses, sheds
  roofs: { tile: .6, slate: .2, seam: .2 },
  forms: { gable: .7, halfHip: .15, hip: .15, stepped: 0 },
  pitch: 32, pitchJitter: 4, eaveM: .55, rakeM: .4,
  windows: 'french', shutters: .85, surrounds: .4, lintels: 0, quoins: .25, flowerBoxes: .25, genoise: 0,
  balconies: .15, galleries: 0, dormers: .2, chimneys: .7, solar: .06, leanTo: .25, garage: .15, porch: .3, frontPorch: 0,
  stair: .1, woodpile: .25, sundial: .02, shops: .5, ivy: .12,
  age: [.3, 1], upkeep: [.35, .95],
  stone: "#b3ab9c",                                    // stone colour (plinths, rubble walls, sills, steps)
  // ground dressing near the road (shares of buildings; each can be 0)
  dressing: { steps: .9, shrubs: .6, bins: .4, bench: .25, pots: .4, garden: .2, fence: .25, laundry: .08, dish: .15, hay: .3, bikes: .1, trough: .5 },
  // [km18, 12 Dec] a self-built flat roof's extras (assemble.js selfBuiltRoof): shares of flat-roofed buildings with a
  // black water tank, with the corner columns and their rebar left standing, with the next storey begun in bare brick
  roofTanks: 0, rebar: 0, unfinished: 0,
  balconyStyle: 'wood',   // [km18, 12 Dec] 'concrete': a cast slab with a parapet or an iron rail
  signLocale: null,       // [ascenso polish] 'es': painted Spanish boards over the shops (signs.js)
  blockWindows: null,     // [ascenso polish] a window set for the blocks (else 60 % the ski resort's band windows)
};

/** Regional presets (data only). Scenes pick one per stretch and override what the real place needs. */
export const STYLE_PRESETS = {
  // dry south-facing Provence edge (Gap): ochre render, canal tiles at a low pitch, génoise eaves, painted shutters
  provence: {
    archetypes: { cottage: 1, village: 1, farmhouse: .5, chalet: 0, mazot: 0, block: .15, shed: 1 },
    schemes: [
      { wall: '#e6c99a', trim: '#6f8f9a', frame: '#f2ece0', accent: '#f3ead8' },
      { wall: '#edd9b4', trim: '#8a6d9a', frame: '#f2ece0', accent: '#e7d6b6' },
      { wall: '#e3b58a', trim: '#5b7f6a', frame: '#f2ece0', accent: '#f0e3cb' },
      { wall: '#f0e2c6', trim: '#4f7d93', frame: '#f4efe5', accent: '#dcc29a' },
      { wall: '#e2a983', trim: '#9aa79a', frame: '#f4efe5', accent: '#f1e4cc' },
    ],
    walls: { render: .75, rough: .2, rubble: .05 }, plinth: .2, roofs: { canal: 1 },
    forms: { gable: .75, hip: .25 }, pitch: 22, pitchJitter: 3, eaveM: .3, rakeM: .1, genoise: .8, surrounds: .55, quoins: .2,
    dormers: 0, balconies: .1, flowerBoxes: .2,
  },
  // Champsaur and Dévoluy (Hautes-Alpes): grey limestone rubble, long farmhouses with plank barn ends, sheet-metal
  // and slate roofs, half-hipped ends, sundials
  'hautes-alpes': {
    archetypes: { cottage: .8, village: .7, farmhouse: 1.2, chalet: .15, mazot: .3, block: .08, shed: 1 },
    schemes: [
      { wall: '#cfc6b3', trim: '#6b4a35', frame: '#ece6da', accent: '#e6dfd0' },
      { wall: '#d8cdb6', trim: '#55665a', frame: '#ece6da', accent: '#c9bda6' },
      { wall: '#c2b8a6', trim: '#7a5a42', frame: '#e7e0d2', accent: '#ddd3c0' },
      { wall: '#dccbaa', trim: '#5f6f7a', frame: '#ece6da', accent: '#efe7d6' },
    ],
    walls: { rubble: .45, rough: .35, render: .2 }, plinth: .5, gable: { boards: .25 }, barn: { boards: .8, rubble: .2 },
    roofs: { seam: .35, slate: .25, tile: .2, lauze: .2 }, forms: { gable: .45, halfHip: .4, hip: .15 },
    pitch: 34, eaveM: .6, rakeM: .45, surrounds: .35, quoins: .35, sundial: .06, woodpile: .45, leanTo: .4, stair: .2,
  },
  // ([7 Dec] Long Valley's Port-Braise on Île de Braise) an Azores-like island hamlet: black basalt rubble walls, some
  // limewashed with dark quoins, slate roofs, bright shutters
  'braise-basalt': {
    archetypes: { cottage: 1.3, village: .9, farmhouse: .4, chalet: 0, mazot: 0, block: 0, shed: .6 },
    schemes: [
      { wall: '#4a4643', trim: '#8a2f24', frame: '#e9e4da', accent: '#5a5551' },
      { wall: '#3f3c3a', trim: '#2f5a6a', frame: '#ece6da', accent: '#55504c' },
      { wall: '#efe9df', trim: '#3a3634', frame: '#f4efe6', accent: '#3d3a38' },
      { wall: '#ece4d6', trim: '#2a6f4a', frame: '#f4efe6', accent: '#46423f' },
    ],
    walls: { render: 1 }, plinth: .6, gable: { boards: 0 }, barn: { boards: .3, render: .7 },   // ([7 Dec, pass 2] render takes the scheme's colour: the stone atlas read pale)
    roofs: { slate: .7, seam: .3 }, forms: { gable: .8, hip: .2 },
    pitch: 36, eaveM: .35, rakeM: .2, surrounds: .5, quoins: .45,
  },
  // Trièves / Matheysine / Beaumont (Isère): rendered houses, steep fish-scale tile roofs, crow-stepped gables
  dauphine: {
    archetypes: { cottage: 1, village: 1, farmhouse: .9, chalet: .1, mazot: 0, block: .08, shed: 1 },
    schemes: [
      { wall: '#e2d4b8', trim: '#6a7f6a', frame: '#efeae0', accent: '#f0e8d8' },
      { wall: '#d6c09c', trim: '#7a4e36', frame: '#efeae0', accent: '#e8dcc4' },
      { wall: '#e8dcc8', trim: '#5b6d82', frame: '#f2ede4', accent: '#d2c2a4' },
      { wall: '#cdb592', trim: '#8a5d40', frame: '#efeae0', accent: '#ecdfc6' },
    ],
    walls: { render: .45, rough: .35, rubble: .2 }, plinth: .4, gable: { boards: .1 }, barn: { boards: .6, rubble: .4 },
    roofs: { scale: .4, tile: .35, slate: .15, seam: .1 }, forms: { gable: .4, halfHip: .3, stepped: .3 },
    pitch: 44, pitchJitter: 5, eaveM: .45, rakeM: .2, surrounds: .45, quoins: .35, dormers: .3, woodpile: .35,
  },
  // the Oisans (Bourg-d'Oisans, Huez): render and stone, slate and lauze, wooden balconies on the upper floors
  oisans: {
    archetypes: { cottage: 1, village: 1, farmhouse: .7, chalet: .5, mazot: .25, block: .15, shed: 1 },
    schemes: [
      { wall: '#ddd0b8', trim: '#6b4a32', frame: '#ece6da', accent: '#e9e0cd' },
      { wall: '#c9bba2', trim: '#58675a', frame: '#ece6da', accent: '#ddd1bc' },
      { wall: '#e7dcc6', trim: '#7d5638', frame: '#efe9dd', accent: '#cdbfa6' },
      { wall: '#d3c2a2', trim: '#5c6b78', frame: '#ece6da', accent: '#ebe1cc' },
    ],
    walls: { render: .4, rough: .3, rubble: .3 }, plinth: .5, upper: { boards: .25 }, gable: { boards: .35 }, barn: { boards: .8, logs: .2 },
    roofs: { slate: .35, lauze: .25, seam: .3, tile: .1 }, forms: { gable: .65, halfHip: .2, hip: .15 },
    pitch: 33, eaveM: .8, rakeM: .6, balconies: .4, galleries: .25, woodpile: .45, sundial: .04, dormers: .15,
  },
  // Long Valley (fictional, Atlantic-Alpine; user, 1 Dec 2026): the coast's lime-washed houses with slate roofs and
  // painted shutters (Breton and Galician harbours), the valley's Basque-style houses — white render, red or green
  // timber, wide low gables — and granite rubble where the walls go bare
  'atlantic-alpine': {
    archetypes: { cottage: 1, village: 1, farmhouse: .5, chalet: 0, mazot: 0, block: .05, shed: .8 },
    schemes: [
      { wall: '#eeeae0', trim: '#2f5d7c', frame: '#f6f4ee', accent: '#e8e1d2' },   // lime-wash, harbour blue
      { wall: '#f1ede4', trim: '#3c6b4a', frame: '#f6f4ee', accent: '#e8e1d2' },   // lime-wash, green
      { wall: '#ebe6dc', trim: '#8a2f2a', frame: '#f6f4ee', accent: '#e6dfd0' },   // Basque white and oxblood
      { wall: '#e9e3d6', trim: '#2c4a3a', frame: '#f4f1ea', accent: '#d9cfbc' },   // white and bottle green
      { wall: '#d9d3c8', trim: '#4b5560', frame: '#f2efe8', accent: '#c9c2b4' },   // grey render, slate trim
      { wall: '#a9a396', trim: '#6b4a35', frame: '#ece6da', accent: '#bdb6a8' },   // bare granite
    ],
    // ([cdb polish, 11 Dec] the Breton set, review item 15: "American clapboard houses and sheds in the fields" — no board
    //  storeys, gables or barn ends, no porches, garages or solar; granite and lime-wash under slate: the longère)
    walls: { render: .5, rough: .15, rubble: .35 }, plinth: .55, upper: {}, gable: {}, barn: { rubble: 1 },
    roofs: { slate: .85, tile: .1, seam: .05 }, forms: { gable: .82, halfHip: .1, hip: .08 }, porch: 0, frontPorch: 0, garage: 0, solar: 0, leanTo: .15, dressRoadGap: 2.6,
    pitch: 38, pitchJitter: 6, eaveM: .35, rakeM: .2, surrounds: .55, quoins: .45, shutters: .65, flowerBoxes: .12,
    balconies: .12, dormers: .22, chimneys: .7, woodpile: .2, sundial: .02, maxFloors: 3,
  },
  // Long Valley's Kerbrume (7 Dec: the town's terraces — tools/longvalley/kerbrume_rows.py): a Breton market town's
  // houses shoulder to shoulder — granite and lime-wash, slate, dormers and tall chimneys, shops along the streets
  'kerbrume-town': {
    archetypes: { village: 1, block: .3, cottage: .15, farmhouse: 0, chalet: 0, mazot: 0, shed: 0 },
    schemes: [
      { wall: '#eeeae0', trim: '#2f5d7c', frame: '#f6f4ee', accent: '#d9d0bf' },   // lime-wash, harbour blue
      { wall: '#e8dfcc', trim: '#8a2f2a', frame: '#f6f4ee', accent: '#cfc4ae' },   // cream, oxblood
      { wall: '#ddd6c6', trim: '#2c4a3a', frame: '#f4f1ea', accent: '#c9bfab' },   // stone render, bottle green
      { wall: '#a9a396', trim: '#6b4a35', frame: '#ece6da', accent: '#bdb6a8' },   // bare granite
      { wall: '#b7ae9e', trim: '#3c4f66', frame: '#ece6da', accent: '#cbc3b2' },   // grey granite, slate blue
      { wall: '#e9d8b4', trim: '#4b5560', frame: '#f2efe8', accent: '#d6c9ad' },   // ochre wash
      { wall: '#d7c7c0', trim: '#5a3f5c', frame: '#f2efe8', accent: '#c7b8b0' },   // pink-grey wash, plum
    ],
    walls: { render: .5, ashlar: .3, rubble: .2 }, plinth: .6, upper: { timber: .06 }, gable: {}, barn: { rubble: 1 },
    roofs: { slate: .85, tile: .15 }, forms: { gable: .7, hip: .1, halfHip: .05, mansard: .15 }, pitch: 45, pitchJitter: 5, eaveM: .25, rakeM: .1,
    attached: true, shops: .55, blockShops: true, endShops: true, cornices: .35, balconies: .08, blockBalconies: .15,
    dormers: .55, chimneys: .85, surrounds: .7, quoins: .35, shutters: .55, flowerBoxes: .3, lintels: .2, genoise: 0,
    porch: 0, frontPorch: 0, leanTo: 0, garage: 0, woodpile: 0, stair: 0, solar: 0, ivy: .08, maxFloors: 4, maxRiseM: 7.5,
    age: [.45, 1], upkeep: [.55, .97],
    dressing: { steps: .7, shrubs: 0, bins: .25, bench: .1, pots: .45, garden: 0, fence: 0, laundry: 0, dish: .03, hay: 0, bikes: .25, trough: 0 },
  },
  // [Long Valley visual pass, 9 Dec] (photo look: profile.photoBuildingStyles) Kerbrume's terraces with Breton shop fronts
  // (shop-dressing.js: shop types, names on the fascia and a blade sign, display windows with depth, street life)
  // Port-Lanterne's quay (the houses facing the bay on Quai des Lanternes): seaside town houses, shops along the quay
  'port-lantern': {
    archetypes: { village: 1.4, block: .25, cottage: .2, farmhouse: 0, chalet: 0, mazot: 0, shed: 0 },
    schemes: [
      { wall: '#f2efe6', trim: '#2f5d7c', frame: '#f6f4ee', accent: '#d9d0bf' },   // lime-wash, harbour blue
      { wall: '#e9e0cb', trim: '#8a2f2a', frame: '#f6f4ee', accent: '#cfc4ae' },   // cream, oxblood
      { wall: '#d9e2e2', trim: '#24344f', frame: '#f4f1ea', accent: '#c4cccc' },   // sea-grey wash, navy
      { wall: '#a9a396', trim: '#3c4f66', frame: '#ece6da', accent: '#bdb6a8' },   // bare granite
      { wall: '#f0dcb0', trim: '#2c4a3a', frame: '#f2efe8', accent: '#d6c9ad' },   // ochre wash, bottle green
      { wall: '#e8d3cc', trim: '#5a3f5c', frame: '#f2efe8', accent: '#c7b8b0' },   // pink wash, plum
    ],
    walls: { render: .6, ashlar: .25, rubble: .15 }, plinth: .6, upper: {}, gable: {}, barn: { rubble: 1 },
    roofs: { slate: .9, tile: .1 }, forms: { gable: .75, hip: .1, halfHip: .05, mansard: .1 }, pitch: 44, pitchJitter: 5, eaveM: .25, rakeM: .1,
    shops: .85, blockShops: true, endShops: true, shopKit: 'breton', chimneysAlways: true, cornices: .25, balconies: .12, blockBalconies: .15,
    dormers: .5, chimneys: .85, surrounds: .65, quoins: .3, shutters: .6, flowerBoxes: .35, lintels: .15, genoise: 0,
    porch: 0, frontPorch: 0, leanTo: 0, garage: 0, woodpile: 0, stair: 0, solar: 0, ivy: .05, maxFloors: 3, maxRiseM: 7.5,
    age: [.4, 1], upkeep: [.6, .98],
    dressing: { steps: .5, shrubs: 0, bins: .2, bench: .15, pots: .5, garden: 0, fence: 0, laundry: 0, dish: 0, hay: 0, bikes: .2, trough: 0 },
  },
  'atlantic-alpine-farm': {
    archetypes: { cottage: .4, village: .2, farmhouse: 1.2, chalet: 0, mazot: 0, block: 0, shed: 1 },
    schemes: [
      { wall: '#a9a396', trim: '#6b4a35', frame: '#ece6da', accent: '#bdb6a8' },
      { wall: '#e9e3d6', trim: '#8a2f2a', frame: '#f4f1ea', accent: '#d9cfbc' },
      { wall: '#b8b1a3', trim: '#3c4a3a', frame: '#ece6da', accent: '#c9c2b4' },
    ],
    // ([cdb polish, 11 Dec] the Breton set: granite farm buildings, slate roofs — no plank barn ends, porches or garages)
    walls: { rubble: .75, rough: .15, render: .1 }, plinth: .5, upper: {}, gable: {}, barn: { rubble: 1 },
    roofs: { slate: .85, seam: .1, tile: .05 }, forms: { gable: .75, halfHip: .25 }, pitch: 40, eaveM: .4, rakeM: .25, porch: 0, frontPorch: 0, garage: 0, solar: 0, dressRoadGap: 2.6,
    surrounds: .3, quoins: .5, woodpile: .5, leanTo: .4, hay: .4, trough: .5,
  },
  // a modern ski resort (L'Alpe d'Huez, Superdévoluy): apartment blocks with balcony bands, newer chalets with
  // stone ground floors and timber above, low roofs, everything kept up
  'ski-resort': {
    archetypes: { cottage: .2, village: .2, farmhouse: 0, chalet: 1.2, mazot: .1, block: 1.4, shed: .6 },
    schemes: [
      { wall: '#ece6da', trim: '#7a4f2e', frame: '#6a4428', accent: '#d8cdb8' },
      { wall: '#e2d6c0', trim: '#5a3d26', frame: '#5a3d26', accent: '#c9bba2' },
      { wall: '#f1ece2', trim: '#8a5a36', frame: '#7a4f2e', accent: '#e0d4bd' },
      { wall: '#d7c9b0', trim: '#6a4428', frame: '#4f3826', accent: '#efe7d8' },
    ],
    walls: { render: .7, rubble: .15, concrete: .15 }, plinth: .6, upper: { boards: .55 }, gable: { boards: .7 }, barn: { boards: 1 },
    roofs: { seam: .55, slate: .2, lauze: .1, flat: .15 }, forms: { gable: .7, hip: .2, halfHip: .1 },
    pitch: 26, pitchJitter: 3, eaveM: 1.1, rakeM: .9, windows: 'chalet', shutters: .25, surrounds: 0, quoins: 0, flowerBoxes: .35,
    balconies: .85, galleries: .5, dormers: .1, chimneys: .4, solar: .12, leanTo: .05, garage: .2, woodpile: .15, sundial: 0, shops: .7,
    age: [0, .35], upkeep: [.75, 1], ivy: 0,
    dressing: { steps: .9, shrubs: .35, bins: .5, bench: .35, pots: .55, garden: 0, fence: .1, laundry: 0, dish: .2, hay: 0, bikes: .2, trough: .2 },
  },
  // Pittsburgh row houses (South Side, Lawrenceville-style rows): brick, two or three storeys, attached, stone lintels and
  // sills, a stoop, a side-gabled roof along the street (slate or asphalt) or a flat roof behind a cornice, front dormers
  // [km18, 12 Dec] Cali's west hills (KM 18). The ladera barrios (Terrón Colorado, Vista Hermosa, Patio Bonito): two to
  // four storeys built a floor at a time, wall to wall up the slope — painted render or bare orange hollow brick, flat
  // concrete roofs with the black water tank and the next floor's rebar, or low pitches of zinc and fibre-cement; a
  // tienda's roll-up shutter on the ground floor, washing on the balconies, a satellite dish
  'cali-ladera': { shrubForm: 'tropical',   /* [km18 realism] */
    archetypes: { village: 1, block: .03, cottage: .4, shed: .25, farmhouse: 0, chalet: 0, mazot: 0 }, maxFloors: 3,   // ([ascenso polish] 1–3 storeys)
    schemes: [
      { wall: '#f1e7d2', trim: '#2f6fa8', frame: '#e9e6df', accent: '#f4efe4' },
      { wall: '#e9c35a', trim: '#5a3a2a', frame: '#e9e6df', accent: '#f4efe4' },
      { wall: '#93b6c6', trim: '#f4f1ea', frame: '#e9e6df', accent: '#f4f1ea' },
      { wall: '#e2836a', trim: '#f2ede2', frame: '#e9e6df', accent: '#f2ede2' },
      { wall: '#a9c4b0', trim: '#3a5a48', frame: '#e9e6df', accent: '#f4efe4' },
      { wall: '#d9b0b0', trim: '#f4f1ea', frame: '#e9e6df', accent: '#f4f1ea' },
      { wall: '#f4f1ea', trim: '#c83a32', frame: '#e9e6df', accent: '#e6dfd0' },
      { wall: '#d8cdb6', trim: '#3d6e4a', frame: '#e9e6df', accent: '#efe9dc' },
    ],
    walls: { brick: .5, concrete: .25, render: .25 }   /* [km18 realism] bare brick and grey block the majority, a quarter painted */, plinth: .3, gable: {}, barn: { brick: 1 },
    roofs: { corrugated: .5, flat: .42, canal: .08 }, forms: { shed: .45, gable: .4, hip: .15 }, pitch: 12, pitchJitter: 4, eaveM: .45, rakeM: .25,
    roofColors: { corrugated: ['#8a8d8f', '#7a8287', '#4f6f93', '#a5a8aa', '#8e5a44', '#9b9a94'], canal: ['#b0664a', '#a4604a', '#b97a5c'] },
    windows: 'farm', shutters: 0, surrounds: .05, lintels: 0, quoins: 0, flowerBoxes: .05, genoise: 0, attached: true,
    balconies: .25, blockBalconies: .25, galleries: 0, dormers: 0, chimneys: 0, solar: .02, leanTo: .2, garage: .12, porch: .08, frontPorch: 0, stair: .2, woodpile: 0,
    sundial: 0, shops: .45, ivy: .05, age: [.3, 1], upkeep: [.25, .85], stone: '#a8a196',
    roofTanks: .7, rebar: .65, unfinished: .32, balconyStyle: 'concrete', signLocale: 'es',
    dressing: { steps: .9, shrubs: .3, bins: .3, bench: .1, pots: .5, garden: 0, fence: .1, laundry: .45, dish: .45, hay: 0, bikes: .2, trough: 0 },
  },
  // Santa Rita and Normandía at the foot of the climb: walled villas and apartment towers in white and cream render,
  // red clay roofs and flat terraces, balconies, gardens
  'cali-norte': { shrubForm: 'tropical',   /* [km18 realism] */
    archetypes: { block: .7, cottage: .8, village: .3, shed: .1, farmhouse: 0, chalet: 0, mazot: 0 },
    schemes: [
      { wall: '#f3efe6', trim: '#6b4a35', frame: '#e9e6df', accent: '#f6f2ea' },
      { wall: '#e8dcc6', trim: '#3f4a4f', frame: '#e9e6df', accent: '#f4efe4' },
      { wall: '#f4f1ea', trim: '#8a5a3a', frame: '#e9e6df', accent: '#e9e0cf' },
      { wall: '#d9c9ad', trim: '#4a5a4a', frame: '#e9e6df', accent: '#f4efe4' },
    ],
    walls: { render: .85, brick: .15 }, plinth: .4, gable: {}, barn: { render: 1 },
    roofs: { canal: .5, flat: .5 }, forms: { hip: .5, gable: .3, flat: .2 }, pitch: 22, pitchJitter: 3, eaveM: .7, rakeM: .4, blockShops: false, blockWindows: 'sash', signLocale: 'es',   /* [ascenso polish] */
    windows: 'sash', shutters: 0, surrounds: .25, lintels: 0, quoins: 0, flowerBoxes: .3, genoise: 0,
    balconies: .6, blockBalconies: .9, balconyStyle: 'concrete', galleries: 0, dormers: 0, chimneys: 0, solar: .05, leanTo: 0, garage: .4, porch: .3, frontPorch: .1, stair: 0, woodpile: 0,
    sundial: 0, shops: .1, ivy: .15, age: [.2, .7], upkeep: [.7, 1], stone: '#c2b8a4',
    dressing: { steps: 1, shrubs: .8, bins: .3, bench: 0, pots: .6, garden: .5, fence: .5, laundry: 0, dish: .15, hay: 0, bikes: 0, trough: 0 },
  },
  // [new regions, 22 Dec 2026] Bogotá under its eastern hills: apartment towers and town houses in red-brown brick, flat roofs, balconies, planting
  'bogota-chico': { shrubForm: 'tropical',
    archetypes: { block: 1, cottage: .5, village: .3, shed: .05, farmhouse: 0, chalet: 0, mazot: 0 },
    schemes: [
      { wall: '#a8644a', trim: '#e8e0d0', frame: '#3a3430', accent: '#d8c8b0' },
      { wall: '#9a5a42', trim: '#f2ece0', frame: '#e9e6df', accent: '#c8b8a0' },
      { wall: '#b47456', trim: '#3a2a20', frame: '#3a3430', accent: '#e0d4c0' },
      { wall: '#efe8da', trim: '#8a4a34', frame: '#3a3430', accent: '#a8644a' },
    ],
    walls: { brick: .86, render: .14 }, plinth: .4, gable: {}, barn: { brick: 1 },
    roofs: { flat: .8, canal: .2 }, forms: { hip: .3, gable: .2, flat: .5 }, pitch: 20, pitchJitter: 3, eaveM: .4, rakeM: .3, blockShops: false, blockWindows: 'sash', signLocale: 'es',
    windows: 'sash', shutters: 0, surrounds: .1, lintels: .3, quoins: 0, flowerBoxes: .35, genoise: 0,
    balconies: .5, blockBalconies: .75, balconyStyle: 'concrete', galleries: 0, dormers: 0, chimneys: .1, solar: .03, leanTo: 0, garage: .4, porch: .2, frontPorch: .05, stair: 0, woodpile: 0,
    sundial: 0, shops: .15, ivy: .2, age: [.15, .6], upkeep: [.75, 1], stone: '#b8a898',
    dressing: { steps: 1, shrubs: .9, bins: .3, bench: .05, pots: .6, garden: .5, fence: .4, laundry: 0, dish: .1, hay: 0, bikes: .1, trough: 0 },
  },
  // the hill above: fewer, walled brick houses in the eucalyptus, clay tiles
  'bogota-cerros': { shrubForm: 'tropical',
    archetypes: { cottage: 1, block: .5, village: .3, shed: .15, farmhouse: 0, chalet: 0, mazot: 0 },
    schemes: [
      { wall: '#a8644a', trim: '#3a2a20', frame: '#e9e6df', accent: '#d8c8b0' },
      { wall: '#f0e8d8', trim: '#5a3a2a', frame: '#e9e6df', accent: '#a8644a' },
      { wall: '#b0705a', trim: '#e8e0d0', frame: '#3a3430', accent: '#d8c8b0' },
    ],
    walls: { brick: .7, render: .3 }, plinth: .5, gable: {}, barn: { brick: 1 },
    roofs: { canal: .7, flat: .3 }, forms: { gable: .5, hip: .4, flat: .1 }, pitch: 24, pitchJitter: 4, eaveM: .6, rakeM: .4, blockShops: false, blockWindows: 'sash', signLocale: 'es',
    windows: 'farm', shutters: 0, surrounds: .1, lintels: .2, quoins: 0, flowerBoxes: .3, genoise: 0,
    balconies: .3, blockBalconies: .6, balconyStyle: 'concrete', galleries: .1, dormers: 0, chimneys: .35, solar: .03, leanTo: .1, garage: .3, porch: .3, frontPorch: .15, stair: .1, woodpile: .1,
    sundial: 0, shops: .05, ivy: .25, age: [.2, .8], upkeep: [.6, 1], stone: '#a89a88',
    dressing: { steps: 1, shrubs: .8, bins: .3, bench: .1, pots: .6, garden: .6, fence: .5, laundry: .05, dish: .15, hay: 0, bikes: .1, trough: 0 },
  },
  // the veredas along the Vía al Mar (El Saladito, La Elvira's roadside): one or two storeys, whitewash or bare brick,
  // a corredor on wooden posts, zinc or clay-tile roofs; the roadside tiendas and fruit stands
  'valle-vereda': { shrubForm: 'tropical',   /* [km18 realism] */
    archetypes: { cottage: 1, village: .55, shed: .45, farmhouse: 0, block: .03, chalet: 0, mazot: 0 },
    schemes: [
      { wall: '#f4f1ea', trim: '#2f6fa8', frame: '#e9e6df', accent: '#f4efe4' },
      { wall: '#f4f1ea', trim: '#c83a32', frame: '#e9e6df', accent: '#f4efe4' },
      { wall: '#f4f1ea', trim: '#3d7a4a', frame: '#e9e6df', accent: '#f4efe4' },
      { wall: '#efd98a', trim: '#5a3a2a', frame: '#e9e6df', accent: '#f4efe4' },
      { wall: '#a8d0e0', trim: '#f4f1ea', frame: '#e9e6df', accent: '#f4f1ea' },
      { wall: '#e6b4a0', trim: '#4a5a48', frame: '#e9e6df', accent: '#f4efe4' },
    ],
    walls: { brick: .4, render: .45, rough: .15 }   /* [km18 realism] */, plinth: .55, gable: {}, barn: { brick: .6, render: .4 },
    roofs: { corrugated: .62, canal: .3, flat: .08 }, forms: { gable: .6, hip: .25, shed: .15 }, pitch: 18, pitchJitter: 4, eaveM: .8, rakeM: .5,
    roofColors: { corrugated: ['#8a8d8f', '#7a6250', '#a5a8aa', '#8e5a44', '#4f6f93'], canal: ['#b0664a', '#a4604a', '#9a5a44'] },
    windows: 'farm', shutters: .25, surrounds: .1, lintels: 0, quoins: 0, flowerBoxes: .35, genoise: 0,
    balconies: .1, galleries: .2, dormers: 0, chimneys: .05, solar: .02, leanTo: .35, garage: .1, porch: .45, frontPorch: .35, stair: .1, woodpile: .1,
    sundial: 0, shops: .3, ivy: .1, age: [.3, 1], upkeep: [.3, .9], stone: '#a39c90',
    roofTanks: .3, rebar: .2, unfinished: .08, balconyStyle: 'concrete', signLocale: 'es',
    dressing: { steps: .8, shrubs: .5, bins: .25, bench: .35, pots: .7, garden: .35, fence: .4, laundry: .35, dish: .3, hay: 0, bikes: .15, trough: 0 },
  },
  // the cloud-forest fincas below KM 18: whitewashed walls, deep eaves of red clay tile against the rain, corredores
  // on turned posts painted in the trim colour, flowers everywhere; the weekend restaurants with their awnings
  'valle-finca': { shrubForm: 'tropical',   /* [km18 realism] */
    archetypes: { cottage: 1, farmhouse: 0, village: .12, shed: .35, block: 0, chalet: 0, mazot: 0 }, maxFloors: 2,   // [km18 realism] fincas and roadside restaurants: one or two storeys, never the tall white blocks that read as Alpine   // ([ascenso polish] no Alpine barn ends)
    schemes: [
      { wall: '#f6f3ec', trim: '#a8322c', frame: '#f2efe8', accent: '#f6f3ec' },
      { wall: '#f6f3ec', trim: '#2f5f8a', frame: '#f2efe8', accent: '#f6f3ec' },
      { wall: '#f6f3ec', trim: '#3d6a3f', frame: '#f2efe8', accent: '#f6f3ec' },
      { wall: '#efe2c0', trim: '#6a3a2a', frame: '#f2efe8', accent: '#f6f3ec' },
      { wall: '#f6f3ec', trim: '#d8a23a', frame: '#f2efe8', accent: '#f6f3ec' },
    ],
    walls: { render: .55, rough: .2, brick: .25 }, plinth: .6, gable: {}, barn: { render: .6, brick: .4 },   // ([ascenso polish] whitewashed gables, not dark boards)
    roofs: { canal: .55, corrugated: .45 }, forms: { hip: .45, gable: .45, halfHip: .1 }, pitch: 26, pitchJitter: 4, eaveM: 1.05, rakeM: .7,
    roofColors: { canal: ['#a85a40', '#b0664a', '#9a503a', '#b97a5c'], corrugated: ['#7a6250', '#8a8d8f', '#5a6b5a'] },
    windows: 'farm', shutters: .2, surrounds: .15, lintels: 0, quoins: 0, flowerBoxes: .08, genoise: 0,
    balconies: .15, galleries: .12, dormers: 0, chimneys: 0, solar: .03, leanTo: .3, garage: .15, porch: .35, frontPorch: .85, stair: .05, woodpile: .25,
    sundial: 0, shops: .2, ivy: .1, age: [.25, .9], upkeep: [.5, 1], stone: '#9c968a',
    roofTanks: .15, rebar: 0, unfinished: 0, signLocale: 'es',
    dressing: { steps: .9, shrubs: .7, bins: .2, bench: .45, pots: .8, garden: .55, fence: .45, laundry: .2, dish: .2, hay: 0, bikes: .1, trough: 0 },
  },
  'pittsburgh-rowhouse': {
    archetypes: { village: 1, cottage: .35, shed: .4, farmhouse: 0, chalet: 0, mazot: 0, block: 0 },
    schemes: [
      { wall: '#9a5a44', trim: '#2f3a33', frame: '#efebe2', accent: '#d8cfbd' },
      { wall: '#8a4c3a', trim: '#3a2c26', frame: '#e4dac4', accent: '#cfc4ae' },
      { wall: '#a8664c', trim: '#24313d', frame: '#efebe2', accent: '#e2d8c4' },
      { wall: '#7f4a3b', trim: '#4a3a2e', frame: '#efebe2', accent: '#c9bfaa' },
      { wall: '#b07a5c', trim: '#2b3540', frame: '#efebe2', accent: '#ddd3bf' },
      { wall: '#c9bda4', trim: '#5a2e2a', frame: '#efebe2', accent: '#efe7d8' },
    ],
    walls: { brick: .82, lap: .12, render: .06 }, plinth: .55, gable: {}, barn: { boards: 1 },
    roofs: { asphalt: .5, slate: .35, flat: .15 }, forms: { gable: .62, flat: .38 }, pitch: 30, pitchJitter: 6, eaveM: .3, rakeM: 0,
    windows: 'sash', shutters: .06, surrounds: 0, lintels: .85, quoins: 0, flowerBoxes: .05, genoise: 0, attached: true,
    balconies: 0, galleries: 0, dormers: .35, chimneys: .55, solar: .03, leanTo: 0, garage: 0, porch: .35, frontPorch: .12, stair: 0, woodpile: 0,
    sundial: 0, shops: .35, ivy: .08, age: [.45, 1], upkeep: [.25, .9], stone: '#bdb3a0',
    dressing: { steps: 1, shrubs: .25, bins: .55, bench: .05, pots: .35, garden: 0, fence: .1, laundry: 0, dish: .25, hay: 0, bikes: .1, trough: 0 },
  },
  // Pittsburgh frame houses (Mount Washington, the West End, the South Side Slopes): two or three storeys of painted
  // siding or brick, steep front gables, a deep front porch on posts, asphalt or slate roofs, dormers
  'pittsburgh-frame': {
    archetypes: { cottage: 1, chalet: 0, village: .25, shed: .6, farmhouse: 0, mazot: 0, block: 0 },
    schemes: [
      { wall: '#e8e4da', trim: '#2f3d4a', frame: '#f4f2ec', accent: '#f4f2ec' },
      { wall: '#d9cfa6', trim: '#4a5a44', frame: '#f4f2ec', accent: '#f4f2ec' },
      { wall: '#a9b7b9', trim: '#2f3540', frame: '#f4f2ec', accent: '#f1efe8' },
      { wall: '#c7d0bb', trim: '#5a3a2e', frame: '#f4f2ec', accent: '#f4f2ec' },
      { wall: '#8d9aa6', trim: '#ece8de', frame: '#f4f2ec', accent: '#ece8de' },
      { wall: '#e2cfb0', trim: '#6a2e2a', frame: '#f4f2ec', accent: '#f4f2ec' },
      { wall: '#b5644e', trim: '#2e2e2e', frame: '#efebe2', accent: '#d8cfbd' },
    ],
    walls: { lap: .62, brick: .22, shingle: .1, render: .06 }, plinth: .7, gable: { lap: .3, shingle: .15 }, barn: { boards: 1 },
    roofs: { asphalt: .7, slate: .22, seam: .08 }, forms: { gable: .72, hip: .2, halfHip: .08 }, pitch: 38, pitchJitter: 6, eaveM: .35, rakeM: .25,
    windows: 'sash', shutters: .22, surrounds: 0, lintels: .3, quoins: 0, flowerBoxes: .04, genoise: 0, frontEnd: .55,
    balconies: 0, galleries: 0, dormers: .3, chimneys: .55, solar: .04, leanTo: .06, garage: .05, porch: .2, frontPorch: .7, stair: 0, woodpile: 0,
    sundial: 0, shops: 0, ivy: .06, age: [.3, 1], upkeep: [.3, .95], stone: '#a9a294',
    dressing: { steps: 1, shrubs: .5, bins: .55, bench: .15, pots: .4, garden: .08, fence: .3, laundry: .03, dish: .25, hay: 0, bikes: .12, trough: 0 },
  },
  // CNY's suburbs (user, 22 Nov: "houses are also too generic and have far too many windows"): Camillus, Fairmount and
  // Warners — ranches and two-storey colonials of vinyl siding in the usual pale colours, some brick fronts, shutters,
  // attached garages, low gable and hip roofs of asphalt shingle; a window every ~4.4 m, not every 2.6 m
  'cny-suburban': {
    houseEngine: true,   // (structures/houses: the regional house types, built in full near the road)
    cleanShapes: true,   // (recipe.js cleanShape: tidy rectangles squared to the road, set back, an occasional wing)
    archetypes: { cottage: 1, village: .12, farmhouse: .2, chalet: 0, mazot: 0, block: 0, shed: .5 },
    schemes: [
      { wall: '#eceae3', trim: '#2f3a44', frame: '#f6f5f0', accent: '#f6f5f0' },   // white, black shutters
      { wall: '#d9cfb8', trim: '#5b4636', frame: '#f6f5f0', accent: '#f1ece0' },   // almond
      { wall: '#c6c9c7', trim: '#2b3a4c', frame: '#f6f5f0', accent: '#f6f5f0' },   // light grey
      { wall: '#aab9c5', trim: '#f2f0ea', frame: '#f6f5f0', accent: '#f2f0ea' },   // pale blue
      { wall: '#bcc4a9', trim: '#3f4a36', frame: '#f6f5f0', accent: '#f6f5f0' },   // sage
      { wall: '#e3d7a9', trim: '#3d4f3a', frame: '#f6f5f0', accent: '#f6f5f0' },   // butter yellow
      { wall: '#8494a3', trim: '#f2f0ea', frame: '#f6f5f0', accent: '#f2f0ea' },   // slate blue
      { wall: '#c8b394', trim: '#4a3b30', frame: '#f6f5f0', accent: '#efe8da' },   // tan
      { wall: '#7d8a7c', trim: '#f2f0ea', frame: '#f6f5f0', accent: '#f2f0ea' },   // dark sage
    ],
    walls: { lap: .78, brick: .1, shingle: .07, render: .05 }, plinth: .3, gable: { lap: .2, shingle: .1 }, barn: { boards: 1 },
    roofs: { asphalt: .95, seam: .05 }, forms: { gable: .6, hip: .34, halfHip: .06 }, pitch: 27, pitchJitter: 7, eaveM: .4, rakeM: .3,
    windows: 'sash', bayM: 4.4, ranch: .45, maxFloors: 2,
    shutters: .5, surrounds: 0, lintels: 0, quoins: 0, flowerBoxes: .02, genoise: 0, frontEnd: .15,
    balconies: 0, galleries: 0, dormers: .1, chimneys: .35, solar: .06, leanTo: .05, garage: .55, porch: .25, frontPorch: .35, stair: 0, woodpile: .03,
    sundial: 0, shops: 0, ivy: .02, age: [.1, .7], upkeep: [.55, 1], stone: '#b9b4a8',
    dressing: { steps: 1, shrubs: .7, bins: .5, bench: .05, pots: .2, garden: .12, fence: .15, laundry: 0, dish: .2, hay: 0, bikes: .1, trough: 0 },
  },
  // Out West's Kanab (26 Nov 2026): the desert town — low ranch houses in stucco and adobe colours, low hipped roofs in
  // tile, standing seam or pale asphalt, wide eaves for the sun, few shutters, no dormers; the odd board-and-batten
  'kanab-western': {
    houseEngine: true, cleanShapes: true,
    archetypes: { cottage: 1, village: .05, farmhouse: .12, chalet: 0, mazot: 0, block: 0, shed: .35 },
    schemes: [
      { wall: '#d8b48c', trim: '#6b4a34', frame: '#efe6d6', accent: '#efe6d6', roof: '#8e5240' },   // adobe tan, tile
      { wall: '#e6d2b0', trim: '#5a4636', frame: '#f4efe4', accent: '#f4efe4' },                     // sand stucco
      { wall: '#c98e66', trim: '#4e3a2c', frame: '#efe6d6', accent: '#efe6d6', roof: '#7a4a3a' },    // terracotta
      { wall: '#efe7d8', trim: '#7a5236', frame: '#f6f2ea', accent: '#f6f2ea' },                     // white stucco
      { wall: '#b9a58a', trim: '#4a3b30', frame: '#efe6d6', accent: '#efe6d6' },                     // dun
      { wall: '#a8b0a0', trim: '#4a3b30', frame: '#f2eee4', accent: '#f2eee4' },                     // sage green
      { wall: '#9c6e52', trim: '#e9dcc4', frame: '#efe6d6', accent: '#efe6d6' },                     // board-and-batten brown
    ],
    // (user, 26 Nov: "mixed, true to Kanab" — tan and white stucco, red brick, some sandstone or siding; metal and
    //  asphalt roofs, the odd tile; mostly ranches, a few raised ranches and capes)
    walls: { render: .45, brick: .25, lap: .18, rubble: .12 }, plinth: .2, gable: { lap: .3 }, barn: { boards: .5, metal: .5 },
    houseWalls: { render: .45, brick: .25, lap: .18, sandstone: .12 },
    houseTypes: { house: { ranch: .72, raised: .1, cape: .12, split: .06 }, rowhouse: { ranch: .8, cape: .2 } },
    roofs: { seam: .42, asphalt: .48, tile: .1 }, forms: { gable: .45, hip: .52, halfHip: .03 }, pitch: 18, pitchJitter: 5, eaveM: .7, rakeM: .45,
    windows: 'sash', bayM: 4.6, ranch: .8, maxFloors: 2,
    shutters: .08, surrounds: .2, lintels: 0, quoins: 0, flowerBoxes: 0, genoise: 0, frontEnd: .1,
    balconies: 0, galleries: 0, dormers: 0, chimneys: .2, solar: .15, leanTo: .08, garage: .6, porch: .4, frontPorch: .3, stair: 0, woodpile: .05,
    sundial: 0, shops: 0, ivy: 0, age: [.1, .6], upkeep: [.5, .95], stone: '#c4a582',
    dressing: { steps: 1, shrubs: .3, bins: .5, bench: .05, pots: .3, garden: .03, fence: .25, laundry: 0, dish: .25, hay: .02, bikes: .1, trough: .02 },
  },
  // Kanab's pioneer houses (user, 26 Nov): the 1870s-1910s brick and sandstone houses of the old town blocks — a
  // storey and a half, steep gables, a hall-and-parlor or I-house front, a small porch, tall sash windows
  'kanab-pioneer': {
    houseEngine: true, cleanShapes: true,
    archetypes: { cottage: 1, village: .2, farmhouse: 0, chalet: 0, mazot: 0, block: 0, shed: .3 },
    schemes: [
      { wall: '#e9e1d0', trim: '#4a3b30', frame: '#f4efe4', accent: '#f4efe4' },   // whitewashed
      { wall: '#d9c2a0', trim: '#5a4636', frame: '#f4efe4', accent: '#f4efe4' },   // plaster tan
      { wall: '#c9a27a', trim: '#4e3a2c', frame: '#efe6d6', accent: '#efe6d6' },   // adobe
    ],
    walls: { brick: .55, rubble: .3, render: .15 }, plinth: .4, gable: {}, barn: { boards: 1 },
    houseWalls: { brick: .55, sandstone: .33, render: .12 },
    houseTypes: { 'village-house': { ihouse: .4, gablefront: .3, upright: .3 }, house: { ihouse: .4, gablefront: .3, upright: .3 } },
    roofs: { seam: .45, shingle: .3, asphalt: .25 }, forms: { gable: .85, hip: .15 }, pitch: 36, pitchJitter: 5, eaveM: .35, rakeM: .2,
    windows: 'sash', bayM: 3.4, ranch: .2, maxFloors: 2,
    shutters: .05, surrounds: .3, lintels: .6, quoins: .05, flowerBoxes: 0, genoise: 0, frontEnd: .2,
    balconies: 0, galleries: 0, dormers: .1, chimneys: .7, solar: .03, leanTo: .3, garage: .15, porch: .5, frontPorch: .55, stair: 0, woodpile: .1,
    sundial: 0, shops: 0, ivy: 0, age: [.5, .95], upkeep: [.5, .95], stone: '#c7a37c',
    dressing: { steps: 1, shrubs: .3, bins: .4, bench: .1, pots: .3, garden: .08, fence: .45, laundry: 0, dish: .1, hay: 0, bikes: .1, trough: 0 },
  },
  // Out West's adobe (user, 26 Nov 2026: "adobe structures in the buildings of the map — residential and rural", half
  // of the homes): Pueblo Revival — one storey of earth-plastered walls in tan, rose, ochre and sand, flat roofs behind
  // soft parapets stepped up over the front, vigas and canales (assemble.js puebloRoof), small deep-set windows, a
  // portal on posts, a low adobe wall round the yard; turquoise or blue doors and trim
  'kanab-pueblo': {
    houseEngine: false, cleanShapes: true, pueblo: true,
    archetypes: { cottage: 1, village: .15, farmhouse: 0, chalet: 0, mazot: 0, block: 0, shed: .3 },
    schemes: [
      { wall: '#c9a27a', trim: '#3f7f8a', frame: '#e9dcc4', accent: '#3f7f8a' },   // adobe tan, turquoise
      { wall: '#c98e7a', trim: '#2f5d7a', frame: '#efe2cc', accent: '#2f5d7a' },   // rose, Taos blue
      { wall: '#cf9e5a', trim: '#5a3e2c', frame: '#efe2cc', accent: '#3f7f8a' },   // ochre
      { wall: '#d9bf94', trim: '#3f7f8a', frame: '#f1e7d4', accent: '#7a3a2c' },   // sand, red door
      { wall: '#a87a58', trim: '#e8dcc4', frame: '#e8dcc4', accent: '#2f5d7a' },   // earth brown
      { wall: '#d6b08a', trim: '#4e6b3a', frame: '#efe2cc', accent: '#4e6b3a' },   // pale adobe, sage
    ],
    walls: { rough: 1 }, plinth: 0, gable: {}, barn: { rough: .7, boards: .3 },
    roofs: { flat: 1 }, forms: { flat: 1 }, pitch: 8, pitchJitter: 2, eaveM: 0, rakeM: 0,
    windows: 'farm', bayM: 3.6, ranch: 1, maxFloors: 1,
    shutters: 0, surrounds: .5, lintels: .7, quoins: 0, flowerBoxes: 0, genoise: 0, frontEnd: 0,
    balconies: 0, galleries: 0, dormers: 0, chimneys: 0, solar: .05, leanTo: .2, garage: .25, porch: .55, frontPorch: .45, stair: 0, woodpile: .15,
    sundial: 0, shops: 0, ivy: 0, age: [.2, .9], upkeep: [.5, .95], stone: '#b9906c',
    dressing: { steps: .8, shrubs: .3, bins: .4, bench: .15, pots: .6, garden: .05, fence: .55, laundry: 0, dish: .1, hay: 0, bikes: .05, trough: 0 },
  },
  // Out West's rural adobe: ranch outbuildings and old homesteads of earth walls, flat or low seam roofs
  'kanab-adobe-ranch': {
    houseEngine: false, cleanShapes: true, pueblo: true,
    archetypes: { cottage: .5, village: 0, farmhouse: .2, chalet: 0, mazot: 0, block: 0, shed: 1 },
    schemes: [
      { wall: '#b88a64', trim: '#5a4636', frame: '#d8cbb4', accent: '#5a4636' },
      { wall: '#a87a58', trim: '#4a3b30', frame: '#d8cbb4', accent: '#4a3b30' },
      { wall: '#c9a27a', trim: '#3f7f8a', frame: '#e0d6c4', accent: '#3f7f8a' },
    ],
    walls: { rough: 1 }, plinth: 0, gable: {}, barn: { rough: 1 },
    roofs: { flat: .6, seam: .4 }, forms: { flat: .6, shed: .4 }, pitch: 10, pitchJitter: 3, eaveM: .2, rakeM: .1,
    windows: 'farm', bayM: 4.5, ranch: 1, maxFloors: 1,
    shutters: 0, surrounds: 0, lintels: .5, quoins: 0, flowerBoxes: 0, genoise: 0, frontEnd: 0,
    balconies: 0, galleries: 0, dormers: 0, chimneys: 0, solar: 0, leanTo: .4, garage: 0, porch: .2, frontPorch: 0, stair: 0, woodpile: .2,
    sundial: 0, shops: 0, ivy: 0, age: [.5, 1], upkeep: [.3, .8], stone: '#a8825e',
    dressing: { steps: .3, shrubs: .1, bins: .1, bench: 0, pots: .2, garden: 0, fence: .4, laundry: 0, dish: 0, hay: .2, bikes: 0, trough: .3 },
  },
  // Kanab's barns and sheds (user, 26 Nov: "timber pole barns with metal roofs"): low, wide, boards or steel, seam roofs
  'kanab-barn': {
    houseEngine: false, cleanShapes: true,
    archetypes: { cottage: 0, village: 0, farmhouse: .1, chalet: 0, mazot: 0, block: 0, shed: 1 },
    schemes: [
      { wall: '#8a6a50', trim: '#4a3b30', frame: '#d8cbb4', accent: '#d8cbb4', roof: '#8a8d8f' },   // weathered boards, galvanised
      { wall: '#a5a8a6', trim: '#5a5e60', frame: '#e0e0dc', accent: '#e0e0dc', roof: '#7a2f28' },   // steel, red roof
      { wall: '#b9a58a', trim: '#4a3b30', frame: '#e0d6c4', accent: '#e0d6c4', roof: '#5f6164' },   // tan steel, grey roof
    ],
    walls: { boards: .5, metal: .5 }, plinth: 0, gable: { boards: 1 }, barn: { boards: .5, metal: .5 },
    roofs: { seam: .7, corrugated: .3 }, forms: { gable: 1 }, pitch: 16, pitchJitter: 4, eaveM: .5, rakeM: .3,
    windows: 'barn', bayM: 5, ranch: 1, maxFloors: 1,
    shutters: 0, surrounds: 0, lintels: 0, quoins: 0, flowerBoxes: 0, genoise: 0, frontEnd: 0,
    balconies: 0, galleries: 0, dormers: 0, chimneys: 0, solar: .05, leanTo: .45, garage: 0, porch: 0, frontPorch: 0, stair: 0, woodpile: .05,
    sundial: 0, shops: 0, ivy: 0, age: [.3, .9], upkeep: [.4, .85], stone: '#c4a582',
    dressing: { steps: 0, shrubs: .1, bins: .2, bench: 0, pots: 0, garden: 0, fence: .3, laundry: 0, dish: 0, hay: .3, bikes: 0, trough: .2 },
  },
  // CNY's village cores (Camillus, Warners, Amboy, Memphis…; tools/pgh_city.py "the country", kind 16): houses of the
  // 1850s-1920s — two storeys of clapboard, the gable to the street, a front porch on most, steeper roofs, no garages
  'cny-village': {
    houseEngine: true,   // (structures/houses: the regional house types, built in full near the road)
    cleanShapes: true,   // (recipe.js cleanShape: tidy rectangles squared to the road, set back, an occasional wing)
    archetypes: { cottage: 1, village: .3, farmhouse: 0, chalet: 0, mazot: 0, block: 0, shed: .4 },
    schemes: [
      { wall: '#f1efe8', trim: '#2f3a44', frame: '#f6f5f0', accent: '#f6f5f0' },   // white, black shutters
      { wall: '#e7d9a6', trim: '#f4f1e8', frame: '#f6f5f0', accent: '#f4f1e8' },   // yellow, white trim
      { wall: '#9fb09a', trim: '#f4f1e8', frame: '#f6f5f0', accent: '#f4f1e8' },   // sage
      { wall: '#b9c4cc', trim: '#f4f1e8', frame: '#f6f5f0', accent: '#f4f1e8' },   // pale blue
      { wall: '#c9a77e', trim: '#4a3427', frame: '#f6f5f0', accent: '#f0e6d4' },   // tan, brown trim
      { wall: '#8c3f34', trim: '#f2efe6', frame: '#f6f5f0', accent: '#f2efe6' },   // red brick colour
      { wall: '#e9e4da', trim: '#3c5a3e', frame: '#f6f5f0', accent: '#f6f5f0' },   // white, green shutters
    ],
    walls: { lap: .82, brick: .1, shingle: .08 }, plinth: .5, gable: { lap: .15, shingle: .2 }, barn: { boards: 1 },
    roofs: { asphalt: .8, slate: .15, seam: .05 }, forms: { gable: .82, hip: .14, halfHip: .04 }, pitch: 38, pitchJitter: 5, eaveM: .35, rakeM: .25,
    windows: 'sash', bayM: 3.6, ranch: 0, maxFloors: 2,
    shutters: .45, surrounds: .1, lintels: 0, quoins: 0, flowerBoxes: .03, genoise: 0, frontEnd: .6,
    balconies: 0, galleries: 0, dormers: .15, chimneys: .55, solar: .03, leanTo: .2, garage: .08, porch: .3, frontPorch: .72, stair: 0, woodpile: .05,
    sundial: 0, shops: 0, ivy: .05, age: [.35, .9], upkeep: [.5, 1], stone: '#b9b4a8',
    dressing: { steps: 1, shrubs: .6, bins: .5, bench: .1, pots: .35, garden: .15, fence: .35, laundry: 0, dish: .15, hay: 0, bikes: .1, trough: 0 },
  },
  // CNY's farmhouses (kind 13: a house with a barn by it): white clapboard, two storeys, a steep side gable, a wing at
  // the back (the lean-to), a porch across the front; a woodpile, a garden, laundry
  'cny-farmhouse': {
    houseEngine: true,   // (structures/houses: the regional house types, built in full near the road)
    cleanShapes: true,   // (recipe.js cleanShape: tidy rectangles squared to the road, set back, an occasional wing)
    archetypes: { cottage: 1, village: 0, farmhouse: 0, chalet: 0, mazot: 0, block: 0, shed: .2 },
    schemes: [
      { wall: '#f3f1ea', trim: '#2f3a44', frame: '#f6f5f0', accent: '#f6f5f0' },
      { wall: '#efece3', trim: '#3c5a3e', frame: '#f6f5f0', accent: '#f6f5f0' },
      { wall: '#f1eee6', trim: '#7a2a22', frame: '#f6f5f0', accent: '#f6f5f0' },
      { wall: '#e8dfc4', trim: '#f4f1e8', frame: '#f6f5f0', accent: '#f4f1e8' },
      { wall: '#d8d6cf', trim: '#2f3a44', frame: '#f6f5f0', accent: '#f6f5f0' },
    ],
    walls: { lap: .92, shingle: .08 }, plinth: .6, gable: { lap: .1 }, barn: { boards: 1 },
    roofs: { asphalt: .6, seam: .4 }, forms: { gable: .92, hip: .08 }, pitch: 40, pitchJitter: 4, eaveM: .3, rakeM: .2,
    windows: 'sash', bayM: 3.8, ranch: 0, maxFloors: 2,
    shutters: .3, surrounds: 0, lintels: 0, quoins: 0, flowerBoxes: .02, genoise: 0, frontEnd: .2,
    balconies: 0, galleries: 0, dormers: .05, chimneys: .7, solar: .04, leanTo: .55, garage: .1, porch: .3, frontPorch: .7, stair: 0, woodpile: .4,
    sundial: 0, shops: 0, ivy: .03, age: [.4, .95], upkeep: [.45, .95], stone: '#b5ad9c',
    dressing: { steps: 1, shrubs: .4, bins: .5, bench: .1, pots: .15, garden: .4, fence: .2, laundry: .2, dish: .2, hay: .2, bikes: .05, trough: .1 },
  },
};
// [Long Valley visual pass, 9 Dec] (the photo look: profile.photoBuildingStyles) Kerbrume's terraces with Breton shop fronts
// [10 Dec, Long Valley variety] (user's photo of a Burano street: "increase the variation in the houses … height, exact
// front") the towns' rows in warmer, stronger washes beside the lime and granite — terracotta, rust, ochre, rose,
// sienna — each house its own floor height (± 8 %), more shutters, window boxes and small iron balconies, a wider spread
// of weathering, and washing strung across an upper floor of the front now and then (dressing.js frontLaundry)
const WARM_WASHES = [
  { wall: '#b9573f', trim: '#2c4a3a', frame: '#f2efe8', accent: '#cfa58f' },   // terracotta, bottle green
  { wall: '#9b3a2e', trim: '#e6dfcf', frame: '#f2efe8', accent: '#b9786a' },   // rust red, cream
  { wall: '#d8a548', trim: '#2f5d7c', frame: '#f6f4ee', accent: '#e2c182' },   // deep ochre, harbour blue
  { wall: '#cf8f86', trim: '#3c4f66', frame: '#f4f1ea', accent: '#dcb2aa' },   // rose, slate blue
  { wall: '#c4733f', trim: '#2c4a3a', frame: '#f2efe8', accent: '#d9a27c' },   // sienna, green
  { wall: '#e0a184', trim: '#24344f', frame: '#f6f4ee', accent: '#e8c1ac' },   // salmon, navy
  { wall: '#e3c06a', trim: '#7a2e26', frame: '#f6f4ee', accent: '#ebd49a' },   // burnt yellow, oxblood
];
for (const k of ['kerbrume-town', 'port-lantern']) {
  const P = STYLE_PRESETS[k];
  Object.assign(P, { schemes: [...P.schemes, ...WARM_WASHES], floorHJitter: .08, shutters: .72, flowerBoxes: .55, balconies: .2,
    age: [.45, 1], upkeep: [.42, .95], maxFloors: 4, tallTownHouses: true, archetypes: { ...P.archetypes, block: 0 },
    partyWindows: true, baseCourse: 1 });   // (a plinth of 1: the base course 45 cm over the ground floor — recipe.js plinthY = gv + plinth − .55)   // ([cdb polish 2, 12 Dec] review item 28: windows on a party wall over a lower neighbour — recipe.js R.partyNb)
  P.dressing = { ...P.dressing, frontLaundry: .22 };
}
// ([10 Dec] user: "Increase the variation in the house… height, exact front"; colours: keep each style's own mix) the
// villages and farms: storey heights that differ house to house, more flower boxes and shutters, mixed age and upkeep,
// a little washing out in the villages
for (const [k, o] of Object.entries({ 'atlantic-alpine': { flowerBoxes: .3, shutters: .72, laundry: .1 }, 'braise-basalt': { flowerBoxes: .2, shutters: .6, laundry: .12 },
  'hautes-alpes': { flowerBoxes: .35, laundry: .06 }, oisans: { laundry: .05 }, 'atlantic-alpine-farm': { laundry: .08 } })) {
  const P = STYLE_PRESETS[k]; if (!P) continue;
  const { laundry, ...rest } = o;
  Object.assign(P, { floorHJitter: .07, age: P.age || [.35, 1], upkeep: P.upkeep || [.4, .95], ...rest });
  P.dressing = { ...P.dressing, frontLaundry: laundry };
}
STYLE_PRESETS['kerbrume-shops'] = { ...STYLE_PRESETS['kerbrume-town'], shops: .8, shopKit: 'breton', chimneysAlways: true };

// [maps port, 11 Dec] the same variety on the other maps' styles, each deliberately and in its own region's terms (review
// /tmp/mapreview: PGH "48k homes in 2 styles, every cornice level"; CNY's village "identical white houses"; Alpe's provence,
// dauphine and ski-resort had none of it). Long Valley's own overlay above stays on its own presets; 'hautes-alpes' and
// 'oisans' are shared by Long Valley and Alpe d'Huez on purpose (both alpine; flower boxes and a little laundry fit both).
//   floorHJitter  each house its own storey height (± share)
//   storeyStep    the share of town houses a storey taller or lower than the footprint's height says (a row's eaves step)
// Pittsburgh: painted brick (cream, grey, green, navy), formstone (ashlar) and vinyl beside the red brick; mixed upkeep
const PGH_PAINTED = [
  { wall: '#d9d1c0', trim: '#2f3a33', frame: '#efebe2', accent: '#8a3b2e' },   // cream-painted brick, red door
  { wall: '#8d968c', trim: '#ece8de', frame: '#efebe2', accent: '#2f3a33' },   // grey-green paint
  { wall: '#4d5a66', trim: '#e9e4d8', frame: '#efebe2', accent: '#e9e4d8' },   // navy paint, white trim
  { wall: '#b9ad97', trim: '#3a2c26', frame: '#e4dac4', accent: '#cfc4ae' },   // formstone grey-tan
  { wall: '#6e3a2e', trim: '#d9cfb8', frame: '#efebe2', accent: '#d9cfb8' },   // dark oxblood brick
];
Object.assign(STYLE_PRESETS['pittsburgh-rowhouse'], { schemes: [...STYLE_PRESETS['pittsburgh-rowhouse'].schemes, ...PGH_PAINTED],
  walls: { brick: .74, ashlar: .08, lap: .12, render: .06 }, floorHJitter: .08, storeyStep: .28, maxFloors: 4, age: [.35, 1], upkeep: [.18, .95],
  cornices: .25, flowerBoxes: .08 });
Object.assign(STYLE_PRESETS['pittsburgh-frame'], { schemes: [...STYLE_PRESETS['pittsburgh-frame'].schemes,
  { wall: '#c7b07a', trim: '#3a2c26', frame: '#f4f2ec', accent: '#f4f2ec' },   // mustard siding
  { wall: '#7f9a8e', trim: '#f4f2ec', frame: '#f4f2ec', accent: '#f4f2ec' },   // teal-grey
  { wall: '#a35a4a', trim: '#f4f2ec', frame: '#f4f2ec', accent: '#f4f2ec' }],  // barn-red siding
  floorHJitter: .07, storeyStep: .2, maxFloors: 3, age: [.25, 1], upkeep: [.2, .97] });
// Pittsburgh's neighbourhoods (profile.buildingStyles "near" circles: tools/city/pgh.json): the same base, each its own colours
const pghVariant = (base, o) => ({ ...STYLE_PRESETS[base], ...o, dressing: { ...STYLE_PRESETS[base].dressing, ...(o.dressing || {}) } });
Object.assign(STYLE_PRESETS, {
  // South Side flats: tight brick rows, the most painted brick and formstone, many corner shops, two to three storeys
  'pgh-southside': pghVariant('pittsburgh-rowhouse', { schemes: [
    { wall: '#9a5a44', trim: '#2f3a33', frame: '#efebe2', accent: '#d8cfbd' }, { wall: '#7f4a3b', trim: '#4a3a2e', frame: '#efebe2', accent: '#c9bfaa' },
    { wall: '#b9ad97', trim: '#3a2c26', frame: '#e4dac4', accent: '#cfc4ae' }, { wall: '#a7a196', trim: '#5a2e2a', frame: '#efebe2', accent: '#efe7d8' },
    { wall: '#d9d1c0', trim: '#2f3a33', frame: '#efebe2', accent: '#8a3b2e' }, { wall: '#5c6a5a', trim: '#e9e4d8', frame: '#efebe2', accent: '#e9e4d8' },
    { wall: '#a8664c', trim: '#24313d', frame: '#efebe2', accent: '#e2d8c4' }],
    walls: { brick: .62, ashlar: .2, lap: .1, render: .08 }, maxFloors: 3, storeyStep: .3, shops: .45 }),
  // Lawrenceville: brick rows with painted fronts in strong colours (teal, mustard, plum, brick red, sage, sky)
  'pgh-lawrenceville': pghVariant('pittsburgh-rowhouse', { schemes: [
    { wall: '#3f7f86', trim: '#f2efe6', frame: '#f2efe6', accent: '#f2efe6' }, { wall: '#c9a03f', trim: '#2b2e33', frame: '#f2efe6', accent: '#2b2e33' },
    { wall: '#6a4a6e', trim: '#efe8da', frame: '#f2efe6', accent: '#efe8da' }, { wall: '#a8463a', trim: '#f2efe6', frame: '#f2efe6', accent: '#f2efe6' },
    { wall: '#8fa58a', trim: '#2b2e33', frame: '#f2efe6', accent: '#2b2e33' }, { wall: '#8eb3c9', trim: '#2b2e33', frame: '#f2efe6', accent: '#2b2e33' },
    { wall: '#9a5a44', trim: '#2f3a33', frame: '#efebe2', accent: '#d8cfbd' }, { wall: '#d9d1c0', trim: '#2f3a33', frame: '#efebe2', accent: '#8a3b2e' }],
    walls: { brick: .6, lap: .3, render: .1 }, upkeep: [.45, 1], flowerBoxes: .15, storeyStep: .3 }),
  // the Mexican War Streets: tall Victorian brick town houses, three storeys, cornices, painted trim in heritage colours
  'pgh-warstreets': pghVariant('pittsburgh-rowhouse', { schemes: [
    { wall: '#8a4c3a', trim: '#1f3a2e', frame: '#efebe2', accent: '#1f3a2e' }, { wall: '#9a5a44', trim: '#5a1f1c', frame: '#efebe2', accent: '#5a1f1c' },
    { wall: '#7b3f30', trim: '#e6dcc4', frame: '#efebe2', accent: '#2a3340' }, { wall: '#b07a5c', trim: '#2a3340', frame: '#efebe2', accent: '#2a3340' },
    { wall: '#c9bda4', trim: '#4a2a3a', frame: '#efebe2', accent: '#4a2a3a' }, { wall: '#6e3a2e', trim: '#c9a03f', frame: '#efebe2', accent: '#1f3a2e' },
    { wall: '#5c6a5a', trim: '#efe8da', frame: '#efebe2', accent: '#7a1f24' }],
    walls: { brick: .86, ashlar: .06, render: .08 }, maxFloors: 4, storeyStep: .25, floorHJitter: .09, cornices: .6, lintels: .95,
    upkeep: [.4, 1], flowerBoxes: .18, shops: .2 }),
  // Polish Hill: frame houses on the steep slope in vinyl and asbestos-shingle colours, a few brick
  'pgh-polishhill': pghVariant('pittsburgh-frame', { schemes: [
    { wall: '#c7b07a', trim: '#3a2c26', frame: '#f4f2ec', accent: '#f4f2ec' }, { wall: '#9fb2a0', trim: '#2f3540', frame: '#f4f2ec', accent: '#f4f2ec' },
    { wall: '#d8c9b0', trim: '#6a2e2a', frame: '#f4f2ec', accent: '#f4f2ec' }, { wall: '#a9b7c9', trim: '#2f3540', frame: '#f4f2ec', accent: '#f4f2ec' },
    { wall: '#e2d6a8', trim: '#4a5a44', frame: '#f4f2ec', accent: '#f4f2ec' }, { wall: '#b5644e', trim: '#2e2e2e', frame: '#efebe2', accent: '#d8cfbd' },
    { wall: '#e8e4da', trim: '#7a2a22', frame: '#f4f2ec', accent: '#f4f2ec' }],
    walls: { lap: .55, shingle: .25, brick: .14, render: .06 }, upkeep: [.15, .9], storeyStep: .3 }),
  // Mount Washington: frame and brick houses along the ridge, kept up, a little grander (front porches, slate)
  'pgh-mtwashington': pghVariant('pittsburgh-frame', {
    walls: { lap: .5, brick: .36, shingle: .08, render: .06 }, roofs: { asphalt: .55, slate: .35, seam: .1 }, upkeep: [.45, 1], frontPorch: .8, dormers: .4 }),
});
// NYC's side streets (urban.md: "planned as Pittsburgh brick rows with dormers and side gables … should be brownstones and
// limestone townhouses: a stoop, a bracketed cornice and a flat roof"): four- and five-storey rows of brownstone (smooth
// render in the stone's colour), limestone (ashlar) and brick, flat roofs behind the Italianate cornice (assemble.js), tall
// stone lintels and surrounds, the stoop's steps, no dormers or porches; each house its own height
STYLE_PRESETS['nyc-brownstone'] = {
  archetypes: { village: 1, cottage: .05, block: .1, shed: 0, farmhouse: 0, chalet: 0, mazot: 0 },
  schemes: [
    { wall: '#6e4a3a', trim: '#2a2622', frame: '#e9e2d4', accent: '#d8cdb8' },   // brownstone
    { wall: '#7a5040', trim: '#1f2a24', frame: '#e9e2d4', accent: '#cfc2a8' },
    { wall: '#5f4034', trim: '#2a2622', frame: '#efe9dc', accent: '#d8cdb8' },
    { wall: '#cdbfa3', trim: '#2a2622', frame: '#efe9dc', accent: '#e6dcc6' },   // limestone
    { wall: '#d8cdb6', trim: '#3a3632', frame: '#f2ede2', accent: '#ece4d2' },
    { wall: '#8c4a37', trim: '#2a2622', frame: '#efebe2', accent: '#d8cfbd' },   // red brick
    { wall: '#c9b48a', trim: '#2f3a33', frame: '#efebe2', accent: '#e6dcc4' },   // buff brick
    { wall: '#9a6a52', trim: '#2a2622', frame: '#efebe2', accent: '#d8cdb8' },   // pale brownstone
  ],
  walls: { render: .45, ashlar: .25, brick: .3 }, plinth: .8, gable: {}, barn: { brick: 1 },
  roofs: { flat: 1 }, forms: { flat: 1 }, pitch: 10, pitchJitter: 2, eaveM: 0, rakeM: 0,
  windows: 'sash', shutters: 0, surrounds: .65, lintels: .9, quoins: .05, flowerBoxes: .15, genoise: 0, attached: true,
  balconies: 0, galleries: 0, dormers: 0, chimneys: .1, solar: .02, leanTo: 0, garage: 0, porch: 0, frontPorch: 0, stair: 0, woodpile: 0,
  sundial: 0, shops: .12, ivy: .1, age: [.35, 1], upkeep: [.5, 1], stone: '#8a7d6c',
  floorHJitter: .06, storeyStep: .25, tallTownHouses: true, maxFloors: 5,
  dressing: { steps: 1, shrubs: .2, bins: .5, bench: 0, pots: .4, garden: 0, fence: .35, laundry: 0, dish: .05, hay: 0, bikes: .15, trough: 0 },
};
// Upstate New York's houses (the house engine: house-plan.js reads floorHJitter, house-engine.js the colour keys): each its
// own storey height; the village's Greek Revival houses not all white (greekWhite), trim in the scheme's colour now and
// then (oldTrim), a wider spread of age and upkeep
Object.assign(STYLE_PRESETS['cny-village'], { floorHJitter: .07, greekWhite: .35, oldTrim: .3, age: [.3, 1], upkeep: [.35, 1],
  schemes: [...STYLE_PRESETS['cny-village'].schemes,
    { wall: '#d6c08a', trim: '#3a2c26', frame: '#f6f5f0', accent: '#f4f1e8' },   // harvest gold
    { wall: '#7d8f9e', trim: '#f4f1e8', frame: '#f6f5f0', accent: '#f4f1e8' },   // slate blue
    { wall: '#b6a58e', trim: '#4a2e26', frame: '#f6f5f0', accent: '#efe6d4' },   // putty
    { wall: '#6f7d62', trim: '#efe8d4', frame: '#f6f5f0', accent: '#efe8d4' },   // olive
    { wall: '#e6dccb', trim: '#7a2a22', frame: '#f6f5f0', accent: '#7a2a22' }] });   // cream, oxblood
Object.assign(STYLE_PRESETS['cny-suburban'], { floorHJitter: .05, age: [.1, .8], upkeep: [.45, 1] });
Object.assign(STYLE_PRESETS['cny-farmhouse'], { floorHJitter: .06, greekWhite: .55, oldTrim: .15, age: [.35, 1], upkeep: [.3, .95] });
// Alpe d'Huez's other stretches (the review: "provence, dauphine and ski-resort got none of it"): the Gap edge's houses in
// their own heights and more shutters; the Trièves' and Beaumont's farms older; the resort's new blocks only a little
for (const [k, o] of Object.entries({ provence: { floorHJitter: .07, shutters: .9, flowerBoxes: .3, age: [.3, 1], upkeep: [.35, .95], laundry: .06 },
  dauphine: { floorHJitter: .07, flowerBoxes: .25, age: [.4, 1], upkeep: [.35, .95], laundry: .05 },
  'ski-resort': { floorHJitter: .04, flowerBoxes: .45, age: [0, .45], upkeep: [.7, 1], laundry: 0 } })) {
  const P = STYLE_PRESETS[k], { laundry, ...rest } = o;
  Object.assign(P, rest);
  P.dressing = { ...P.dressing, frontLaundry: laundry };
}

// [osn-f] Osnabrück's north-german styles (buildingKit.style "north-german": structures/buildings/north-german.js)
Object.assign(STYLE_PRESETS, NORTH_GERMAN_PRESETS);

/** The style for one stretch: defaults ← preset ← the scene's own keys. */
export function resolveStyle(entry = {}) {
  const preset = STYLE_PRESETS[entry.preset] || {};
  const out = { ...DEFAULT_STYLE, ...preset, ...entry };
  out.dressing = { ...DEFAULT_STYLE.dressing, ...(preset.dressing || {}), ...(entry.dressing || {}) };
  out.archetypes = { ...DEFAULT_STYLE.archetypes, ...(preset.archetypes || {}), ...(entry.archetypes || {}) };
  out.fromM = entry.fromM ?? 0; out.toM = entry.toM ?? Infinity;
  return out;
}

/** Pick a key from { key: weight } with a uniform number in [0, 1). */
export function pick(weights, r) {
  const entries = Object.entries(weights || {}).filter(([, w]) => w > 0);
  if (!entries.length) return null;
  let total = 0; for (const [, w] of entries) total += w;
  let x = r * total;
  for (const [k, w] of entries) { if ((x -= w) < 0) return k; }
  return entries[entries.length - 1][0];
}

// [spain, 16 Dec 2026] Madrid: cream, ochre and rose fronts over stone ground floors, tall windows behind iron balconies, flat and
// low tiled roofs, six to eight storeys on the Gran Via; the Basque coast: white walls, red, green or blue timber, broad low
// gables; Mallorca: honey stone, green louvres, low hips; the Asturian villages: white or bare stone, glazed corridors
Object.assign(STYLE_PRESETS, {
  madrileno: {
    bigShops: 'block', blockForms: true, minFloors: { n: 5, withinM: 130 },
    archetypes: { block: 1, village: .4, cottage: 0, farmhouse: 0, shed: 0, chalet: 0, mazot: 0 }, maxFloors: 8,
    schemes: [
      { wall: '#e6dac2', trim: '#4a4f4c', frame: '#f2eee2', accent: '#f1e9d8' }, { wall: '#dfc7a2', trim: '#3f4a44', frame: '#f2eee2', accent: '#efe4cb' },
      { wall: '#d9b59c', trim: '#4a4f4c', frame: '#f2eee2', accent: '#f0e3d2' }, { wall: '#eee7d8', trim: '#3f4a44', frame: '#f2eee2', accent: '#dccfb6' },
      { wall: '#c9906f', trim: '#4a4540', frame: '#efe8d8', accent: '#ece0c8' }, { wall: '#e3d3ae', trim: '#5a4a3a', frame: '#f2eee2', accent: '#f1ead6' },
    ],
    walls: { render: .5, ashlar: .36, brick: .14 }, plinth: .9, upper: {}, gable: {}, barn: { render: 1 }, roofs: { flat: .5, canal: .4, seam: .1 }, forms: { flat: .5, hip: .35, mansard: .15 },
    roofColors: { canal: ['#a9664a', '#9c5a42', '#b5745a'], seam: ['#8b959c', '#7f8a92'] }, pitch: 20, pitchJitter: 2, eaveM: .5, rakeM: .1, attached: true, geoTrim: true, cornices: .9,
    windows: 'french', blockWindows: 'french', shutters: .12, surrounds: .8, lintels: .3, quoins: .15, flowerBoxes: .06, balconies: .7, blockBalconies: .22, balconyStyle: 'iron', galleries: 0, dormers: .15, chimneys: .5, solar: .02,
    leanTo: 0, garage: 0, porch: 0, stair: 0, woodpile: 0, sundial: 0, shops: .85, blockShops: true, endShops: true, ivy: 0, signLocale: 'esp', tallTownHouses: true, outlineRoof: true, maxRiseM: 5,
    floorHJitter: .05, storeyStep: .2, age: [.2, .8], upkeep: [.6, .98], stone: '#c9c2b4', awningColors: ['#8f2f2a', '#2c4a3a', '#2d3f6a', '#c9a24a', '#e6dcc4'],
    dressing: { steps: .2, shrubs: 0, bins: .1, bench: 0, pots: .25, garden: 0, fence: 0, laundry: 0, dish: 0, hay: 0, bikes: .1, trough: 0 },
  },
  vasco: {
    archetypes: { village: 1, cottage: .6, farmhouse: .6, block: .45, shed: .25, chalet: 0, mazot: 0 }, maxFloors: 5,
    schemes: [
      { wall: '#f1ece0', trim: '#7c2a26', frame: '#f4f1e8', accent: '#c8b48e' }, { wall: '#efe9da', trim: '#2f5a43', frame: '#f4f1e8', accent: '#c8b48e' }, { wall: '#f3efe4', trim: '#2f5f8a', frame: '#f4f1e8', accent: '#bfae8c' },
      { wall: '#e9d9b8', trim: '#7c2a26', frame: '#f4f1e8', accent: '#efe6d2' }, { wall: '#c9b591', trim: '#5c422b', frame: '#efe9dc', accent: '#e6dabd' },
    ],
    walls: { render: .78, ashlar: .12, rubble: .1 }, plinth: 1.1, upper: {}, gable: {}, barn: { rubble: .5, render: .5 }, roofs: { canal: .55, tile: .45 }, forms: { gable: .78, halfHip: .08, hip: .14 },
    roofColors: { canal: ['#a3604a', '#93573f', '#ad6e52'], tile: ['#9c5a44', '#8a5040', '#a8664e'] }, pitch: 21, pitchJitter: 3, eaveM: .95, rakeM: .7, tallTownHouses: true,
    windows: 'french', blockWindows: 'french', shutters: .85, surrounds: .55, lintels: .4, quoins: .5, flowerBoxes: .5, balconies: .6, blockBalconies: .7, balconyStyle: 'wood', galleries: .15, dormers: .1, chimneys: .6, solar: .03,
    leanTo: .15, garage: .12, porch: .12, stair: .05, woodpile: .3, sundial: 0, shops: .4, ivy: .12, signLocale: 'esp', floorHJitter: .07, storeyStep: .2, age: [.25, .95], upkeep: [.55, 1], stone: '#b3a88e', awningColors: ['#7c2a26', '#2f5a43', '#2f5f8a', '#e6dcc4'],
    dressing: { steps: .6, shrubs: .6, bins: .25, bench: .25, pots: .8, garden: .5, fence: .25, laundry: .08, dish: .06, hay: .2, bikes: .2, trough: .1 },
  },
  mallorquin: {
    archetypes: { cottage: 1, village: .8, farmhouse: .4, block: .2, shed: .4, chalet: 0, mazot: 0 }, maxFloors: 4,
    schemes: [{ wall: '#cdb98f', trim: '#2f5a43', frame: '#efe6d2', accent: '#e2d3b0' }, { wall: '#d9c8a2', trim: '#2f5a43', frame: '#efe6d2', accent: '#bfa87c' }, { wall: '#bfa986', trim: '#3a6a52', frame: '#efe6d2', accent: '#e2d3b0' }, { wall: '#efe7d4', trim: '#2f5a43', frame: '#f2ede0', accent: '#cdb98f' }],
    walls: { rubble: .5, ashlar: .2, render: .3 }, plinth: .3, upper: {}, gable: {}, barn: { rubble: 1 }, roofs: { canal: .9, flat: .1 }, forms: { hip: .4, gable: .5, flat: .1 }, roofColors: { canal: ['#b98a62', '#ad7c56', '#c29670'] }, pitch: 17, pitchJitter: 2, eaveM: .4, rakeM: .15, genoise: .4,
    windows: 'farm', blockWindows: 'french', shutters: .95, surrounds: .4, lintels: .3, quoins: .4, flowerBoxes: .15, balconies: .12, blockBalconies: .5, galleries: 0, dormers: 0, chimneys: .5, solar: .05, leanTo: .2, garage: .05, porch: .3, stair: .15, woodpile: .2, sundial: .04, shops: .25, ivy: .2, signLocale: 'esp',
    floorHJitter: .06, age: [.4, 1], upkeep: [.5, .95], stone: '#c2ad85', awningColors: ['#2f5a43', '#e9dfc6', '#2f6fa0'], dressing: { steps: .8, shrubs: .6, bins: .1, bench: .4, pots: .9, garden: .3, fence: .1, laundry: .08, dish: .05, hay: 0, bikes: .15, trough: .1 },
  },
  asturiano: {
    archetypes: { cottage: 1, farmhouse: .7, village: .7, block: .12, shed: .7, chalet: 0, mazot: 0 }, maxFloors: 4,
    schemes: [{ wall: '#eee7d6', trim: '#6f4a30', frame: '#efe9dc', accent: '#b3a78f' }, { wall: '#e6d3a6', trim: '#5c422b', frame: '#efe9dc', accent: '#b3a78f' }, { wall: '#a89f8c', trim: '#6f4a30', frame: '#efe9dc', accent: '#cfc6b2' }, { wall: '#e9d0b4', trim: '#2f5a43', frame: '#efe9dc', accent: '#b3a78f' }, { wall: '#cfdbd2', trim: '#6f4a30', frame: '#efe9dc', accent: '#b3a78f' }],
    walls: { render: .6, rubble: .4 }, plinth: 1.0, upper: {}, gable: {}, barn: { rubble: .85, boards: .15 }, roofs: { canal: .6, tile: .4 }, forms: { gable: .65, hip: .35 }, roofColors: { canal: ['#a55f46', '#935540', '#b06e54'], tile: ['#9c5a44', '#8a5040'] }, pitch: 24, pitchJitter: 3, eaveM: .75, rakeM: .4,
    windows: 'farm', blockWindows: 'french', shutters: .3, surrounds: .6, lintels: .5, quoins: .4, flowerBoxes: .4, balconies: .35, blockBalconies: .5, balconyStyle: 'wood', galleries: .35, dormers: 0, chimneys: .7, solar: .03, leanTo: .35, garage: .15, porch: .2, stair: .2, woodpile: .55, sundial: 0, shops: .18, ivy: .15, signLocale: 'esp',
    floorHJitter: .07, age: [.35, 1], upkeep: [.4, .95], stone: '#a39b8b', awningColors: ['#2f5a43', '#2f5fa0', '#c9a24a'], dressing: { steps: .7, shrubs: .6, bins: .2, bench: .35, pots: .7, garden: .6, fence: .35, laundry: .15, dish: .15, hay: .4, bikes: .1, trough: .3 },
  },
});
// [new regions 2, 22 Dec 2026] Sri Lanka's hill country: lime and pale paints under iron and tile
STYLE_PRESETS.hillcountry = { ...STYLE_PRESETS['valle-vereda'], archetypes: { cottage: 1, village: .6, shed: .3, farmhouse: 0, block: .02, chalet: 0, mazot: 0 }, walls: { render: 1 }, upper: {}, barn: { render: 1 },
  schemes: ['#f2efe4', '#e2ead8', '#f0dcc0', '#d2e0dc', '#efd3c6', '#ece6da'].map((wall, i) => ({ wall, trim: ['#2f5a44', '#7a2f26', '#2f4f7a', '#5a3a26'][i % 4], frame: '#e9e6df', accent: '#f4efe4' })) };
// [new regions 2, 22 Dec 2026] the Bay of Kotor: Mallorca's forms in a cooler grey stone and cream lime, roofs of old tile
STYLE_PRESETS.bokelj = { ...STYLE_PRESETS.mallorquin, archetypes: { ...STYLE_PRESETS.mallorquin.archetypes, block: .06 }, roofs: { canal: 1 }, forms: { hip: .45, gable: .55 }, roofColors: { canal: ['#a8664a', '#9c5c44', '#b27254'] }, pitch: 22, stone: '#b5b0a4',
  schemes: ['#c4beb0', '#d3ccbd', '#b9b4a8', '#e4dfd2', '#cbc3b2'].map((wall, i) => ({ wall, trim: ['#2f5a43', '#3a6a52', '#2f4f5f'][i % 3], frame: '#ece7db', accent: '#d8d2c4' })) };
// [italy, 15 Dec 2026] the Italy slice's styles. Liguria's Riviera (pinks, ochres and creams, green louvred shutters, flat
// terraces among low tile hips, iron balconies); the Crete round Siena (bare tufa-and-brick farmhouses, low canal roofs,
// hardly a balcony); Siena inside the walls (tall brick palaces, shops, no gaps); the Lario (ochre and rose villas and
// stone houses, deep eaves, wooden upper galleries); the Cadore (white render below, dark larch above, long balconies)
Object.assign(STYLE_PRESETS, {
// [japan, 16 Dec 2026] machiya: Kyoto's timber town houses (lattice and plaster under grey tile, low eaves on the street); shima: the Inland
  // Sea's island villages (cream and cedar-board walls, hipped and gabled kawara, some glazed blue or russet); toshi: a regional city's
  // street (tile and concrete, three to eight storeys, flat roofs, balconies); tokyo: office fronts in pale stone, tile and glass
  machiya: {
    woods: ['#5c4636', '#6f6257'],
    archetypes: { village: 1, cottage: .7, block: .3, farmhouse: 0, shed: .1, chalet: 0, mazot: 0 }, maxFloors: 2, frontFloors: { withinM: 40, max: 2 },
    schemes: [{ wall: '#e6dcc6', trim: '#4a3324', frame: '#5a4230', accent: '#6b4f38' }, { wall: '#d6cbb4', trim: '#3f2d22', frame: '#4f3a2a', accent: '#5f4632' }, { wall: '#6f5d4e', trim: '#3a2a20', frame: '#4a3628', accent: '#e2d6bc' }, { wall: '#efe9da', trim: '#4a3324', frame: '#5a4230', accent: '#6b4f38' }, { wall: '#57483d', trim: '#33251c', frame: '#47342a', accent: '#d9cbae' }],
    walls: { render: .62, boards: .38 }, plinth: .12, upper: { boards: .25 }, gable: {}, barn: { boards: 1 }, roofs: { tile: 1 }, forms: { gable: .85, hip: .15 }, roofColors: { tile: ['#5b6166', '#4f555b', '#666b6e', '#555a60'] }, pitch: 24, pitchJitter: 2, eaveM: .95, rakeM: .4, attached: true,
    windows: 'resort', blockWindows: 'resort', shutters: 0, surrounds: 0, lintels: .5, quoins: 0, flowerBoxes: 0, balconies: .05, blockBalconies: .5, balconyStyle: 'wood', galleries: .35, dormers: 0, chimneys: 0, solar: .03, leanTo: .35, garage: .1, porch: .35, stair: 0, woodpile: 0, sundial: 0, shops: .5, blockShops: true, ivy: 0, signLocale: 'jp', tallTownHouses: true,
    floorHJitter: .05, storeyStep: .2, age: [.2, .85], upkeep: [.65, 1], stone: '#9a958b', awningColors: ['#2a2f4a', '#7a2a2e', '#3f5a44', '#e9e0cc'], dressing: { steps: .3, shrubs: .45, bins: .1, bench: .15, pots: .9, garden: .2, fence: .2, laundry: 0, dish: 0, hay: 0, bikes: .45, trough: 0 },
  },
  shima: {
    woods: ['#665040', '#7b6f64'],
    archetypes: { cottage: 1, village: .5, farmhouse: .35, block: .2, shed: .5, chalet: 0, mazot: 0 }, maxFloors: 3,
    schemes: [{ wall: '#e9e2d0', trim: '#4f3c2e', frame: '#e8e6de', accent: '#7a6048' }, { wall: '#d9cdb4', trim: '#4a3a2e', frame: '#d8d6ce', accent: '#6f5640' }, { wall: '#6f5846', trim: '#3a2c22', frame: '#c9c4b8', accent: '#e6dcc8' }, { wall: '#f0ece2', trim: '#5f6a70', frame: '#e8e6de', accent: '#8a7a66' }, { wall: '#cfd2cc', trim: '#4f565a', frame: '#e8e6de', accent: '#7f868a' }],
    walls: { render: .68, boards: .32 }, plinth: .35, upper: { boards: .2 }, gable: {}, barn: { boards: .6, metal: .4 }, roofs: { tile: .93, seam: .07 }, forms: { gable: .5, hip: .42, halfHip: .08 }, roofColors: { tile: ['#575d63', '#4c5258', '#63686c', '#3f5f86', '#8a4f3a', '#555b60'], seam: ['#7f8a8e', '#5f7f8a'] }, pitch: 25, pitchJitter: 2, eaveM: .85, rakeM: .5,
    windows: 'resort', blockWindows: 'resort', shutters: 0, surrounds: 0, lintels: .15, quoins: 0, flowerBoxes: 0, balconies: .3, blockBalconies: .7, galleries: 0, dormers: 0, chimneys: 0, solar: .22, leanTo: .35, garage: .25, porch: .35, stair: .05, woodpile: .05, sundial: 0, shops: .22, ivy: 0, signLocale: 'jp',
    floorHJitter: .05, age: [.15, .9], upkeep: [.5, 1], stone: '#a39d90', awningColors: ['#2f5f8a', '#e9e0cc', '#7a2a2e', '#3f6a4c'], dressing: { steps: .4, shrubs: .85, bins: .15, bench: .1, pots: .7, garden: .6, fence: .45, laundry: .25, dish: .2, hay: 0, bikes: .25, trough: 0 },
  },
  toshi: {
    woods: ['#665040', '#7b6f64'],
    blockForms: true, bigShops: 'block', archetypes: { block: 1, village: .7, cottage: .35, farmhouse: 0, shed: 0, chalet: 0, mazot: 0 }, maxFloors: 9,
    schemes: [{ wall: '#dcd8cc', trim: '#6a6f72', frame: '#8a9094', accent: '#c9c4b6' }, { wall: '#c9b8a0', trim: '#5f5a52', frame: '#7f8488', accent: '#e2d8c6' }, { wall: '#eceae3', trim: '#7a8084', frame: '#9aa0a4', accent: '#cfcabc' }, { wall: '#b08d74', trim: '#5a4f48', frame: '#80858a', accent: '#d9cbb6' }, { wall: '#bfc5c6', trim: '#5f676b', frame: '#8a9094', accent: '#e0e0da' }, { wall: '#e4d9c4', trim: '#6f6a60', frame: '#8f9498', accent: '#c4b8a0' }],
    walls: { render: .5, ashlar: .25, brick: .15, concrete: .1 }, plinth: .15, upper: {}, gable: {}, barn: { render: 1 }, roofs: { flat: .78, tile: .22 }, forms: { flat: .78, gable: .16, hip: .06 }, roofColors: { tile: ['#575d63', '#4c5258', '#63686c'] }, pitch: 22, pitchJitter: 2, eaveM: .25, rakeM: .15, geoTrim: true,
    windows: 'resort', blockWindows: 'resort', shutters: 0, surrounds: 0, lintels: 0, quoins: 0, flowerBoxes: 0, balconies: .3, blockBalconies: .5, balconyStyle: 'concrete', galleries: 0, dormers: 0, chimneys: 0, solar: .06, leanTo: 0, garage: .12, porch: 0, stair: .1, woodpile: 0, sundial: 0, shops: .75, blockShops: true, endShops: true, ivy: 0, signLocale: 'jp', blades: .55, outlineRoof: true, tallTownHouses: true,
    floorHJitter: .06, storeyStep: .3, age: [.15, .8], upkeep: [.6, 1], stone: '#b5b0a4', awningColors: ['#b3262e', '#1f5f8a', '#e9e0cc', '#2f6a4c', '#e2a82e'], dressing: { steps: .15, shrubs: .1, bins: .15, bench: 0, pots: .6, garden: 0, fence: 0, laundry: .1, dish: 0, hay: 0, bikes: .6, trough: 0 },
  },
  tokyo: {
    blockForms: true, bigShops: 'block', archetypes: { block: 1, village: .2, cottage: 0, farmhouse: 0, shed: 0, chalet: 0, mazot: 0 }, maxFloors: 14, minFloors: { n: 7, withinM: 120 },
    schemes: [{ wall: '#d9d6cd', trim: '#5f676c', frame: '#7f878c', accent: '#c2beb2' }, { wall: '#b9b4a8', trim: '#4f565b', frame: '#767e84', accent: '#dedad0' }, { wall: '#8f9aa0', trim: '#3f474c', frame: '#6a7278', accent: '#c9ced0' }, { wall: '#e8e4d9', trim: '#6a7074', frame: '#868d92', accent: '#cfc8b8' }, { wall: '#a58c78', trim: '#4f463f', frame: '#757b80', accent: '#d9cbb8' }, { wall: '#6f7b84', trim: '#343b40', frame: '#5f686e', accent: '#b4bcc0' }],
    walls: { ashlar: .5, render: .3, concrete: .12, brick: .08 }, plinth: .2, upper: {}, gable: {}, barn: { render: 1 }, roofs: { flat: 1 }, forms: { flat: 1 }, pitch: 20, pitchJitter: 1, eaveM: .15, rakeM: .1, attached: true, geoTrim: true, cornices: .35,
    windows: 'resort', blockWindows: 'resort', shutters: 0, surrounds: .1, lintels: 0, quoins: 0, flowerBoxes: 0, balconies: 0, blockBalconies: 0, galleries: 0, dormers: 0, chimneys: 0, solar: 0, leanTo: 0, garage: 0, porch: 0, stair: 0, woodpile: 0, sundial: 0, shops: .98, blockShops: true, endShops: true, ivy: 0, signLocale: 'jp', blades: .75, outlineRoof: true, tallTownHouses: true,
    floorHJitter: .05, storeyStep: .15, age: [.05, .5], upkeep: [.8, 1], stone: '#c2beb2', awningColors: ['#1f2f4a', '#7a1f2a', '#e9e0cc', '#2a2a2e'], dressing: { steps: .1, shrubs: 0, bins: 0, bench: 0, pots: .2, garden: 0, fence: 0, laundry: 0, dish: 0, hay: 0, bikes: .1, trough: 0 },
  },
  // [france, 15 Dec 2026] Paris: cream limestone and render in one long cornice line, five storeys, iron balconies, zinc mansards,
  // shops below; Montmartre: lower, narrower, whiter; the Pevele: red brick farms and terraces under tile
  haussmann: {
    blockForms: true, minFloors: { n: 5, withinM: 130 },
    archetypes: { block: 1, village: .5, cottage: 0, farmhouse: 0, shed: 0, chalet: 0, mazot: 0 }, maxFloors: 6,
    schemes: [
      { wall: '#e9e0d7', trim: '#8f979b', frame: '#efebe0', accent: '#efe6cf' }, { wall: '#e2d7cd', trim: '#7d868b', frame: '#efebe0', accent: '#ebe0c6' },
      { wall: '#f0e9e2', trim: '#8f979b', frame: '#f2eee4', accent: '#f1e9d6' }, { wall: '#dacfc5', trim: '#6f7a80', frame: '#efebe0', accent: '#e8dcc0' },
    ],
    walls: { ashlar: .7, render: .3 }, plinth: .5, upper: {}, gable: {}, barn: { ashlar: 1 }, roofs: { seam: .72, slate: .28 }, forms: { mansard: .9, hip: .1 },
    roofColors: { seam: ['#8b959c', '#7f8a92', '#969fa5', '#75808a'], slate: ['#4e5258', '#5a5e63'] }, pitch: 30, pitchJitter: 2, eaveM: .4, rakeM: .1, attached: true, geoTrim: true, cornices: .95,
    windows: 'french', blockWindows: 'french', shutters: .22, surrounds: .75, lintels: .35, quoins: .1, flowerBoxes: 0, balconies: .5, blockBalconies: .1, balconyStyle: 'iron', galleries: 0, dormers: .85, chimneys: .95, solar: 0,
    leanTo: 0, garage: 0, porch: 0, stair: 0, woodpile: 0, sundial: 0, shops: .8, blockShops: true, endShops: true, ivy: 0, signLocale: 'fr', tallTownHouses: true, outlineRoof: true, maxRiseM: 6.5,
    floorHJitter: .05, storeyStep: .1, age: [.3, .85], upkeep: [.6, .98], stone: '#d6cab0', awningColors: ['#8f2f2a', '#2c4a3a', '#2d3f6a', '#c9a24a', '#5a2a2e'],
    dressing: { steps: .2, shrubs: 0, bins: .1, bench: 0, pots: .25, garden: 0, fence: 0, laundry: 0, dish: 0, hay: 0, bikes: .3, trough: 0 },
  },
  montmartre: {
    blockForms: true, minFloors: { n: 3, withinM: 100 },
    archetypes: { village: 1, block: .5, cottage: .15, farmhouse: 0, shed: 0, chalet: 0, mazot: 0 }, maxFloors: 5,
    schemes: [
      { wall: '#f0e9e0', trim: '#6f8a7a', frame: '#f2eee4', accent: '#e6dcc4' }, { wall: '#e8dccb', trim: '#8f979b', frame: '#f2eee4', accent: '#f0e8d4' },
      { wall: '#e9cfb4', trim: '#5f7f86', frame: '#f2eee4', accent: '#f1ece2' }, { wall: '#f2eee8', trim: '#7a4038', frame: '#f2eee4', accent: '#dcd2bd' }, { wall: '#dfcab4', trim: '#4f6a56', frame: '#efe9dc', accent: '#efe4cc' },
    ],
    walls: { render: .8, ashlar: .2 }, plinth: .4, upper: {}, gable: {}, barn: { render: 1 }, roofs: { seam: .55, slate: .2, tile: .25 }, forms: { gable: .4, mansard: .4, hip: .2 },
    roofColors: { seam: ['#8b959c', '#7f8a92', '#969fa5'], tile: ['#9c5a42', '#8f523c', '#a96247'] }, pitch: 34, pitchJitter: 4, eaveM: .35, rakeM: .1, attached: true, geoTrim: true, cornices: .5,
    windows: 'french', blockWindows: 'french', shutters: .65, surrounds: .5, lintels: .2, quoins: .05, flowerBoxes: 0, balconies: .2, blockBalconies: .2, balconyStyle: 'iron', galleries: 0, dormers: .6, chimneys: .95, solar: 0,
    leanTo: 0, garage: 0, porch: 0, stair: .05, woodpile: 0, sundial: 0, shops: .8, blockShops: true, endShops: true, ivy: .22, signLocale: 'fr', tallTownHouses: true, outlineRoof: true, maxRiseM: 6.5,
    floorHJitter: .08, storeyStep: .3, age: [.4, 1], upkeep: [.5, .95], stone: '#cfc4ab', awningColors: ['#8f2f2a', '#2c4a3a', '#2d3f6a', '#c9a24a'],
    dressing: { steps: .5, shrubs: .1, bins: .1, bench: .1, pots: .7, garden: .05, fence: 0, laundry: 0, dish: 0, hay: 0, bikes: .3, trough: 0 },
  },
  // [peru-bolivia, 15 Dec] the Sacred Valley: adobe left bare or whitewashed over a stone foot, tile roofs, blue and green
  // doors and balconies; a storey or two
  andino: {
    archetypes: { cottage: 1, village: .7, farmhouse: .25, shed: .5, block: .06, chalet: 0, mazot: 0 }, maxFloors: 3,
    schemes: [
      { wall: '#b98d66', trim: '#2f6fa8', frame: '#8a6a48', accent: '#e9dfca' }, { wall: '#a97c56', trim: '#5c422b', frame: '#8a6a48', accent: '#d8c3a0' }, { wall: '#efe6d2', trim: '#2f6fa8', frame: '#8a6a48', accent: '#b98d66' },
      { wall: '#f2ebda', trim: '#2f7a5a', frame: '#8a6a48', accent: '#c9a06c' }, { wall: '#c49a72', trim: '#3f6a52', frame: '#8a6a48', accent: '#efe6d2' }, { wall: '#d9b98a', trim: '#7a3a2a', frame: '#8a6a48', accent: '#efe6d2' },
    ],
    walls: { rough: .62, render: .3, rubble: .08 }, plinth: .7, upper: {}, gable: {}, barn: { rough: .8, rubble: .2 }, roofs: { canal: .84, corrugated: .16 }, forms: { gable: .85, shed: .15 },
    roofColors: { canal: ['#a5603f', '#96553a', '#b06e4a', '#8a5036'], corrugated: ['#8a8d8f', '#7a6250', '#8e5a44'] }, pitch: 26, pitchJitter: 4, eaveM: .55, rakeM: .3,
    windows: 'farm', shutters: .3, surrounds: .1, lintels: .5, quoins: 0, flowerBoxes: 0, balconies: .25, blockBalconies: .5, balconyStyle: 'wood', galleries: .06, dormers: 0, chimneys: .05, solar: .02, leanTo: .3, garage: .05, porch: .1, frontPorch: .05,
    stair: .12, woodpile: .25, sundial: 0, shops: .25, ivy: .05, signLocale: 'es', floorHJitter: .08, storeyStep: .25, age: [.4, 1], upkeep: [.3, .85], stone: '#a0917f', awningColors: ['#2f6fa8', '#a7372f', '#c9a24a', '#3f6b3a'],
    dressing: { steps: .7, shrubs: .25, bins: .15, bench: .35, pots: .7, garden: .25, fence: .3, laundry: .3, dish: .2, hay: .15, bikes: .15, trough: .1 },
  },
  // Aguas Calientes: tall narrow hostels packed into the gorge, bright render over bare brick, flat roofs with their iron showing
  aguascalientes: {
    archetypes: { village: 1, block: .7, cottage: .1, shed: .1, farmhouse: 0, chalet: 0, mazot: 0 }, maxFloors: 6,
    schemes: [
      { wall: '#e9c98c', trim: '#7a3a2a', frame: '#e9e6df', accent: '#f4efe4' }, { wall: '#d98f5f', trim: '#4a3a2a', frame: '#e9e6df', accent: '#f1e2c8' }, { wall: '#f1ebdd', trim: '#2f7a5a', frame: '#e9e6df', accent: '#c9885c' }, { wall: '#b8664a', trim: '#e9e2d0', frame: '#e9e6df', accent: '#e9d2a8' },
      { wall: '#a9bfae', trim: '#5a3a2a', frame: '#e9e6df', accent: '#f1ebdd' }, { wall: '#efd9b0', trim: '#2f5f8a', frame: '#e9e6df', accent: '#b8664a' },
    ],
    walls: { render: .72, brick: .28 }, plinth: .5, upper: {}, gable: {}, barn: { brick: 1 }, roofs: { flat: .5, canal: .3, corrugated: .2 }, forms: { flat: .5, gable: .35, hip: .15 }, roofColors: { canal: ['#a5603f', '#96553a'], corrugated: ['#8a8d8f', '#5a7a5a', '#8e5a44'] }, pitch: 20, pitchJitter: 4, eaveM: .5, rakeM: .3, attached: true,
    windows: 'sash', blockWindows: 'sash', shutters: 0, surrounds: .25, lintels: 0, quoins: 0, flowerBoxes: 0, balconies: .55, blockBalconies: .85, balconyStyle: 'concrete', galleries: 0, dormers: 0, chimneys: 0, solar: .05, leanTo: 0, garage: .05, porch: .1, stair: .05, woodpile: 0, sundial: 0,
    shops: .75, blockShops: true, endShops: true, ivy: .12, signLocale: 'es', roofTanks: .55, rebar: .5, unfinished: .2, floorHJitter: .08, storeyStep: .35, age: [.3, 1], upkeep: [.35, .9], stone: '#a8a397', awningColors: ['#2f6fa8', '#a7372f', '#c9a24a', '#3f6b3a'],
    dressing: { steps: .6, shrubs: .2, bins: .3, bench: .1, pots: .7, garden: 0, fence: 0, laundry: .3, dish: .3, hay: 0, bikes: .05, trough: 0 },
  },
  // the Altiplano: low adobe and bare brick, tin and thatch, small windows, hardly a tree
  altiplano: {
    archetypes: { cottage: 1, shed: .8, farmhouse: .1, village: .15, block: .04, chalet: 0, mazot: 0 }, maxFloors: 2, maxBlockFloors: 3,
    schemes: [
      { wall: '#b08660', trim: '#3f6a86', frame: '#8a7a66', accent: '#d8c3a0' }, { wall: '#a0764f', trim: '#5c422b', frame: '#8a7a66', accent: '#c9a47a' }, { wall: '#b5694a', trim: '#e9e2d0', frame: '#c9c2b2', accent: '#d8c3a0' }, { wall: '#e6dcc6', trim: '#3f6a86', frame: '#8a7a66', accent: '#b08660' }, { wall: '#c29a70', trim: '#2f7a5a', frame: '#8a7a66', accent: '#e6dcc6' },
    ],
    walls: { rough: .62, brick: .26, render: .12 }, plinth: .3, upper: {}, gable: {}, barn: { rough: 1 }, roofs: { corrugated: .78, flat: .12, canal: .1 }, forms: { gable: .55, shed: .3, flat: .15 }, roofColors: { corrugated: ['#9a9d9c', '#8e5a44', '#a8a9a5', '#7a6250'], canal: ['#a5603f'] }, pitch: 17, pitchJitter: 3, eaveM: .3, rakeM: .2,
    windows: 'farm', shutters: 0, surrounds: .05, lintels: .4, quoins: 0, flowerBoxes: 0, balconies: 0, galleries: 0, dormers: 0, chimneys: .05, solar: .06, leanTo: .3, garage: .08, porch: .02, stair: 0, woodpile: .1, sundial: 0, shops: .14, ivy: 0, signLocale: 'es', roofTanks: .2, rebar: .3, unfinished: .16,
    floorHJitter: .05, age: [.5, 1], upkeep: [.2, .75], stone: '#b5a58e', awningColors: ['#2f6fa8', '#a7372f', '#c9a24a'], dressing: { steps: .4, shrubs: 0, bins: .15, bench: .15, pots: .1, garden: 0, fence: .15, laundry: .25, dish: .25, hay: 0, bikes: .2, trough: .05 },
  },
  pevele: {
    archetypes: { cottage: 1, village: .6, farmhouse: .5, block: .05, shed: .5, chalet: 0, mazot: 0 }, maxFloors: 3,
    schemes: [
      { wall: '#936a5a', trim: '#3f6a52', frame: '#f0ece2', accent: '#e9e2d2' }, { wall: '#875d4e', trim: '#e6e2d8', frame: '#f0ece2', accent: '#ded6c4' },
      { wall: '#9d7766', trim: '#4a6a86', frame: '#f0ece2', accent: '#efe8d8' }, { wall: '#7f5a4d', trim: '#6f3a34', frame: '#efe9dc', accent: '#e2dac8' }, { wall: '#ece6d8', trim: '#3f6a52', frame: '#f2eee6', accent: '#936a5a' },
    ],
    walls: { brick: .84, render: .16 }, plinth: .6, upper: {}, gable: {}, barn: { brick: 1 }, roofs: { tile: .8, slate: .2 }, forms: { gable: .85, halfHip: .08, hip: .07 },
    roofColors: { tile: ['#7f5242', '#744a3b', '#8a5c4a', '#694436'], slate: ['#4e5258', '#45484d'] }, pitch: 42, pitchJitter: 4, eaveM: .3, rakeM: .12,
    windows: 'french', shutters: .5, surrounds: .25, lintels: .7, quoins: .2, flowerBoxes: 0, balconies: 0, galleries: 0, dormers: .25, chimneys: .95, solar: .08,
    leanTo: .25, garage: .2, porch: .05, stair: .02, woodpile: .1, sundial: 0, shops: .25, ivy: .12, signLocale: 'fr', age: [.3, .95], upkeep: [.5, .95], stone: '#a8a194',
    dressing: { steps: .7, shrubs: .6, bins: .35, bench: .15, pots: .5, garden: .45, fence: .3, laundry: .05, dish: .12, hay: .15, bikes: .3, trough: .1 },
  },
  ligure: {
    archetypes: { village: 1, cottage: .7, block: .55, shed: .15, farmhouse: 0, chalet: 0, mazot: 0 }, maxFloors: 5,
    schemes: [
      { wall: '#e8b98f', trim: '#2f5a43', frame: '#f4efe5', accent: '#f3e6d2' }, { wall: '#e9c98c', trim: '#2f5a43', frame: '#f4efe5', accent: '#f6ead2' },
      { wall: '#dd9a83', trim: '#35634b', frame: '#f4efe5', accent: '#f2dccb' }, { wall: '#f0e3c8', trim: '#2f5a43', frame: '#f4efe5', accent: '#dcb98e' },
      { wall: '#e3a66d', trim: '#3a6a52', frame: '#f4efe5', accent: '#f4e2c6' }, { wall: '#efd7c4', trim: '#4a6f5c', frame: '#f4efe5', accent: '#d99a7c' },
    ],
    walls: { render: .95, rough: .05 }, plinth: .35, upper: {}, gable: {}, barn: { render: .6, rubble: .4 },
    roofs: { canal: .7, flat: .3 }, forms: { hip: .6, gable: .4 }, pitch: 20, pitchJitter: 3, eaveM: .4, rakeM: .15, genoise: .3,
    roofColors: { canal: ['#b5694a', '#a85f43', '#c0775a', '#9c5a42'] },
    windows: 'french', shutters: .97, surrounds: .6, lintels: 0, quoins: .3, flowerBoxes: 0, balconies: .5, blockBalconies: .9, galleries: 0, dormers: 0,
    chimneys: .4, solar: .04, leanTo: .05, garage: .15, porch: .1, stair: .08, woodpile: 0, sundial: .02, shops: .4, ivy: .1, signLocale: 'it', blockWindows: 'sash',
    floorHJitter: .08, storeyStep: .2, age: [.3, 1], upkeep: [.4, .95], stone: '#b5ab98', awningColors: ['#2f5a43', '#a7372f', '#d9b25a', '#e9e2d0'],
    dressing: { steps: .8, shrubs: .5, bins: .25, bench: .2, pots: .8, garden: .3, fence: .25, laundry: .2, dish: .1, hay: 0, bikes: .25, trough: 0, frontLaundry: .2 },
  },
  crete: {
    archetypes: { farmhouse: 1, cottage: .8, village: .5, shed: .5, block: .05, chalet: 0, mazot: 0 }, maxFloors: 3,
    schemes: [
      { wall: '#c9ab82', trim: '#6b4a33', frame: '#e7ddca', accent: '#b4714f' }, { wall: '#d6bb90', trim: '#5c6b52', frame: '#e7ddca', accent: '#ba7a57' },
      { wall: '#bf9a72', trim: '#6b4a33', frame: '#e7ddca', accent: '#a9694a' }, { wall: '#dcc69d', trim: '#7a5a40', frame: '#eee4d0', accent: '#b97b58' },
    ],
    walls: { rubble: .45, rough: .25, brick: .2, render: .1 }, plinth: .3, upper: {}, gable: {}, barn: { brick: .5, rubble: .5 },
    roofs: { canal: 1 }, forms: { hip: .5, gable: .5 }, pitch: 18, pitchJitter: 3, eaveM: .45, rakeM: .25, genoise: .5,
    roofColors: { canal: ['#a96247', '#b06d50', '#97583f', '#bb7c5e'] },
    windows: 'farm', shutters: .45, surrounds: .5, lintels: .2, quoins: .5, flowerBoxes: 0, balconies: .02, galleries: .05, dormers: 0, chimneys: .8, solar: .04,
    leanTo: .3, garage: .05, porch: .25, stair: .35, woodpile: .35, sundial: .03, shops: .05, ivy: .25, signLocale: 'it',
    floorHJitter: .06, age: [.45, 1], upkeep: [.4, .9], stone: '#bda67f',
    dressing: { steps: .8, shrubs: .6, bins: .1, bench: .3, pots: .9, garden: .4, fence: .1, laundry: .08, dish: .05, hay: .3, bikes: .1, trough: .3 },
  },
  'siena-centro': {
    archetypes: { village: 1, block: .5, cottage: 0, farmhouse: 0, shed: 0, chalet: 0, mazot: 0 }, maxFloors: 5,
    schemes: [
      { wall: '#a56b4e', trim: '#3f5a46', frame: '#e7ddca', accent: '#d9c6a2' }, { wall: '#ab7a5c', trim: '#54493b', frame: '#e7ddca', accent: '#d9c6a2' },
      { wall: '#c3a384', trim: '#3f5a46', frame: '#e7ddca', accent: '#e6d6b6' }, { wall: '#99634a', trim: '#5b4634', frame: '#e7ddca', accent: '#cfb892' },
    ],
    walls: { brick: .86, render: .08, ashlar: .06 }, plinth: .3, upper: {}, gable: {}, barn: { brick: 1 }, roofs: { canal: 1 }, forms: { hip: .4, gable: .6 },
    roofColors: { canal: ['#9c5a42', '#a96247', '#8f523c'] }, pitch: 17, pitchJitter: 2, eaveM: .6, rakeM: .1, genoise: .2, attached: true,
    windows: 'french', shutters: .8, surrounds: .55, lintels: .2, quoins: .2, flowerBoxes: 0, balconies: .04, blockBalconies: 0, galleries: 0, dormers: 0, chimneys: .5, solar: 0,
    leanTo: 0, garage: 0, porch: 0, stair: 0, woodpile: 0, sundial: .01, shops: .7, ivy: .05, signLocale: 'it', blockWindows: 'sash', tallTownHouses: true,
    floorHJitter: .08, storeyStep: .3, age: [.5, 1], upkeep: [.45, .9], stone: '#c8b795', awningColors: ['#5b2a22', '#3f5a46', '#d8c79c'],
    dressing: { steps: .6, shrubs: 0, bins: .1, bench: .1, pots: .4, garden: 0, fence: 0, laundry: 0, dish: 0, hay: 0, bikes: .2, trough: 0 },
  },
  lariana: {
    archetypes: { village: 1, cottage: 1, block: .2, shed: .3, farmhouse: .15, chalet: 0, mazot: 0 }, maxFloors: 4,
    schemes: [
      { wall: '#e6c283', trim: '#3f5f4a', frame: '#f2ede2', accent: '#efe0bf' }, { wall: '#d99f86', trim: '#4b4236', frame: '#f2ede2', accent: '#ecd6c4' },
      { wall: '#efe5cf', trim: '#3f5f4a', frame: '#f2ede2', accent: '#cbb893' }, { wall: '#cdb28c', trim: '#6b4a33', frame: '#f2ede2', accent: '#e8dbc0' },
      { wall: '#b5ab9a', trim: '#5f4432', frame: '#ece6da', accent: '#cdc4b2' },
    ],
    walls: { render: .62, rubble: .23, rough: .15 }, plinth: .55, upper: {}, gable: {}, barn: { rubble: .7, boards: .3 }, roofs: { tile: .4, canal: .35, slate: .25 },
    roofColors: { canal: ['#a3604a', '#93573f', '#ad6e52'] }, forms: { hip: .5, gable: .45, halfHip: .05 }, pitch: 25, pitchJitter: 3, eaveM: .85, rakeM: .5,
    windows: 'french', shutters: .95, surrounds: .5, lintels: 0, quoins: .3, flowerBoxes: 0, balconies: .4, blockBalconies: .7, galleries: .2, dormers: .05, chimneys: .6, solar: .04,
    leanTo: .15, garage: .2, porch: .25, stair: .15, woodpile: .2, sundial: .03, shops: .3, ivy: .3, signLocale: 'it', blockWindows: 'sash',
    floorHJitter: .07, age: [.3, 1], upkeep: [.5, .98], stone: '#a39d90', awningColors: ['#3f5f4a', '#8a2f2a', '#e8dcc0'],
    dressing: { steps: .9, shrubs: .8, bins: .2, bench: .3, pots: .8, garden: .5, fence: .35, laundry: .05, dish: .08, hay: 0, bikes: .15, trough: .1 },
  },
  cadore: {
    ...STYLE_PRESETS.oisans,
    archetypes: { chalet: 1, cottage: .6, village: .5, farmhouse: .2, mazot: .3, block: .35, shed: .6 },
    schemes: [
      { wall: '#f1ede2', trim: '#4a3226', frame: '#efe9dd', accent: '#e2d8c4' }, { wall: '#ebe2cc', trim: '#3f5f4a', frame: '#efe9dd', accent: '#d8c9a8' },
      { wall: '#f3efe6', trim: '#7a2f28', frame: '#efe9dd', accent: '#dccfb6' },
    ],
    walls: { render: .8, rubble: .2 }, upper: { boards: .7 }, gable: { boards: .85 }, roofs: { seam: .45, slate: .2, tile: .35 }, forms: { gable: .85, halfHip: .15 },
    pitch: 26, pitchJitter: 3, eaveM: 1.1, rakeM: .9, balconies: .85, blockBalconies: .95, galleries: .5, flowerBoxes: 0, woodpile: .6, shops: .25, signLocale: 'it', stone: '#b9b3a6',
  },
});
// [greece, 16 Dec 2026] kyklades: Santorini (whitewash, flat and barrel-low roofs, blue doors, steps and pots); thessalia: Kalambaka and
// Kastraki under the rocks (cream render, low tile hips, balconies); olympos: Litochoro (stone below, timber galleries, deep eaves); attiki: the
// marathon road's suburbs (two to four storeys, flat roofs, awnings, gardens); athina: the city's apartment blocks (five to seven, banded balconies)
Object.assign(STYLE_PRESETS, {
  kyklades: {
    archetypes: { cottage: 1, village: .6, farmhouse: .1, block: 0, shed: .5, chalet: 0, mazot: 0 }, maxFloors: 2, woods: ['#3f6f9a', '#6f8aa0'],
    schemes: [{ wall: '#f8f5ee', trim: '#2f66b0', frame: '#2f66b0', accent: '#ece7db' }, { wall: '#f8f5ee', trim: '#2f66b0', frame: '#f4f1e8', accent: '#ece7db' }, { wall: '#f6f2e8', trim: '#4f8f9a', frame: '#4f8f9a', accent: '#ece7db' }, { wall: '#f4e6d2', trim: '#2f66b0', frame: '#f4f1e8', accent: '#f8f5ee' }, { wall: '#f1d9c6', trim: '#7a4a36', frame: '#f4f1e8', accent: '#f8f5ee' }, { wall: '#f8f5ee', trim: '#7a4a36', frame: '#7a4a36', accent: '#ece7db' }],
    walls: { render: 1 }, plinth: 0, upper: {}, gable: {}, barn: { render: 1 }, roofs: { flat: 1 }, forms: { flat: 1 }, pitch: 4, eaveM: 0, rakeM: 0, deck: '#efe8da', roofColors: { flat: ['#f1ebdf', '#e9e2d4', '#f4efe6'] },
    windows: 'farm', blockWindows: 'french', shutters: .12, surrounds: .1, lintels: 0, quoins: 0, flowerBoxes: 0, balconies: .06, blockBalconies: .12, galleries: 0, dormers: 0, chimneys: .35, solar: .05, leanTo: .4, garage: .04, porch: .1, stair: .4, woodpile: 0, sundial: 0, shops: .3, ivy: .05, signLocale: 'gr',
    floorHJitter: .08, age: [.05, .35], upkeep: [.8, 1], stone: '#d9d2c4', awningColors: ['#f4f1e6', '#2f66b0', '#e6dcc0'], dressing: { steps: 1, shrubs: .25, bins: 0, bench: .4, pots: 1, garden: .05, fence: 0, laundry: .06, dish: 0, hay: 0, bikes: .05, trough: 0 },
  },
  thessalia: {
    archetypes: { village: 1, cottage: .8, farmhouse: .3, block: .5, shed: .25, chalet: 0, mazot: 0 }, maxFloors: 4, tallTownHouses: true,
    schemes: [{ wall: '#f1e8d4', trim: '#7a5036', frame: '#f4f0e4', accent: '#d8c8a6' }, { wall: '#f4efe2', trim: '#7a5036', frame: '#f4f0e4', accent: '#cfc0a0' }, { wall: '#ecd3a8', trim: '#5c422b', frame: '#f4f0e4', accent: '#f0e6cf' }, { wall: '#e8c3a6', trim: '#5c422b', frame: '#f4f0e4', accent: '#f0e6cf' }, { wall: '#dfe0d2', trim: '#3f5f4a', frame: '#f4f0e4', accent: '#cfc0a0' }],
    walls: { render: .86, rubble: .14 }, plinth: .7, upper: {}, gable: {}, barn: { rubble: .6, render: .4 }, roofs: { canal: .82, flat: .18 }, forms: { hip: .6, gable: .28, flat: .12 }, roofColors: { canal: ['#b5653f', '#a65a38', '#c07348'] }, pitch: 21, pitchJitter: 3, eaveM: .65, rakeM: .4,
    windows: 'farm', blockWindows: 'french', shutters: .6, surrounds: .2, lintels: .2, quoins: .15, flowerBoxes: .1, balconies: .55, blockBalconies: .8, balconyStyle: 'iron', galleries: .08, dormers: 0, chimneys: .6, solar: .2, leanTo: .15, garage: .12, porch: .25, stair: .25, woodpile: .15, sundial: 0, shops: .4, ivy: .15, signLocale: 'gr',
    floorHJitter: .06, age: [.25, .85], upkeep: [.5, .95], stone: '#b3a78e', awningColors: ['#8a3a2c', '#2f5a43', '#e6dcc0', '#2f66b0'], dressing: { steps: .6, shrubs: .6, bins: .15, bench: .35, pots: .95, garden: .5, fence: .3, laundry: .15, dish: .1, hay: .05, bikes: .1, trough: 0 },
  },
  olympos: {
    archetypes: { village: 1, cottage: .9, farmhouse: .4, block: .25, shed: .4, chalet: 0, mazot: 0 }, maxFloors: 4, woods: ['#6b4a32', '#7a6a5a'], tallTownHouses: true,
    schemes: [{ wall: '#ded5c0', trim: '#5c3f2a', frame: '#efe9dc', accent: '#a89a82' }, { wall: '#f0e8d6', trim: '#5c3f2a', frame: '#efe9dc', accent: '#a89a82' }, { wall: '#e6cfa4', trim: '#6b4a32', frame: '#efe9dc', accent: '#a89a82' }, { wall: '#cfc4ae', trim: '#4a3324', frame: '#efe9dc', accent: '#8b7e69' }],
    walls: { rubble: .45, render: .55 }, plinth: 1.6, upper: {}, gable: {}, barn: { rubble: .8, boards: .2 }, roofs: { canal: .7, tile: .3 }, forms: { hip: .6, gable: .4 }, roofColors: { canal: ['#a65a3c', '#944e34', '#b3684a'], tile: ['#8a4a36', '#7c4230'] }, pitch: 24, pitchJitter: 3, eaveM: .9, rakeM: .6,
    windows: 'farm', blockWindows: 'french', shutters: .5, surrounds: .3, lintels: .6, quoins: .6, flowerBoxes: .15, balconies: .6, blockBalconies: .7, balconyStyle: 'wood', galleries: .35, dormers: 0, chimneys: .8, solar: .1, leanTo: .2, garage: .08, porch: .25, stair: .3, woodpile: .6, sundial: 0, shops: .35, ivy: .2, signLocale: 'gr',
    floorHJitter: .07, age: [.3, .95], upkeep: [.55, .95], stone: '#a89a82', awningColors: ['#8a3a2c', '#2f5a43', '#e6dcc0'], dressing: { steps: .7, shrubs: .6, bins: .1, bench: .4, pots: .9, garden: .4, fence: .25, laundry: .1, dish: .08, hay: 0, bikes: .1, trough: .1 },
  },
  attiki: {
    archetypes: { village: 1, cottage: .5, block: .7, farmhouse: .1, shed: .15, chalet: 0, mazot: 0 }, maxFloors: 4, blockForms: true,
    schemes: [{ wall: '#f1ece0', trim: '#4a4f4c', frame: '#f4f2ea', accent: '#d9cfba' }, { wall: '#ead9b8', trim: '#5c422b', frame: '#f4f2ea', accent: '#f1ece0' }, { wall: '#e6c6a8', trim: '#5c422b', frame: '#f4f2ea', accent: '#f1ece0' }, { wall: '#dfe0d8', trim: '#3f4a44', frame: '#f4f2ea', accent: '#c9bfa8' }, { wall: '#f4f1e6', trim: '#2f66b0', frame: '#f4f2ea', accent: '#d9cfba' }],
    walls: { render: .95, ashlar: .05 }, plinth: .5, upper: {}, gable: {}, barn: { render: 1 }, roofs: { flat: .62, canal: .38 }, forms: { flat: .62, hip: .28, gable: .1 }, roofColors: { canal: ['#b5653f', '#a65a38', '#c07348'], flat: ['#cfc6b4', '#c2b9a8'] }, pitch: 20, pitchJitter: 3, eaveM: .5, rakeM: .3, roofTanks: .35,
    windows: 'french', blockWindows: 'french', shutters: .35, surrounds: .05, lintels: 0, quoins: 0, flowerBoxes: .05, balconies: .7, blockBalconies: .95, balconyStyle: 'concrete', galleries: 0, dormers: 0, chimneys: .3, solar: .3, leanTo: .05, garage: .2, porch: .2, stair: .12, woodpile: 0, sundial: 0, shops: .45, blockShops: true, ivy: .08, signLocale: 'gr',
    floorHJitter: .05, storeyStep: .15, age: [.15, .75], upkeep: [.5, .95], stone: '#c9c2b4', awningColors: ['#e0a23a', '#2f5a43', '#e6dcc0', '#2f66b0', '#b0482c'], dressing: { steps: .4, shrubs: .7, bins: .25, bench: .2, pots: .8, garden: .4, fence: .35, laundry: .15, dish: .2, hay: 0, bikes: .05, trough: 0 },
  },
  athina: {
    bigShops: 'block', blockForms: true, minFloors: { n: 4, withinM: 110 }, archetypes: { block: 1, village: .3, cottage: 0, farmhouse: 0, shed: 0, chalet: 0, mazot: 0 }, maxFloors: 8,
    schemes: [{ wall: '#efe8da', trim: '#4a4f4c', frame: '#f4f2ea', accent: '#f6f2e8' }, { wall: '#e6dac2', trim: '#4a4540', frame: '#f4f2ea', accent: '#f4eee0' }, { wall: '#dccbb0', trim: '#4a4f4c', frame: '#f4f2ea', accent: '#f1e9d8' }, { wall: '#e8cdb4', trim: '#5a4a3a', frame: '#f4f2ea', accent: '#f6f2e8' }, { wall: '#d9d8d0', trim: '#3f4a44', frame: '#f4f2ea', accent: '#f4f1e8' }],
    walls: { render: .8, ashlar: .2 }, plinth: .6, upper: {}, gable: {}, barn: { render: 1 }, roofs: { flat: .95, canal: .05 }, forms: { flat: .95, hip: .05 }, roofColors: { canal: ['#b5653f', '#a65a38'], flat: ['#cfc6b4', '#c2b9a8'] }, pitch: 18, pitchJitter: 2, eaveM: .4, rakeM: .1, attached: true, geoTrim: false, cornices: .3, roofTanks: .4,
    windows: 'french', blockWindows: 'french', shutters: .2, surrounds: .05, lintels: 0, quoins: 0, flowerBoxes: .04, balconies: .9, blockBalconies: 1, balconyStyle: 'concrete', galleries: 0, dormers: 0, chimneys: .1, solar: .25, leanTo: 0, garage: .05, porch: 0, stair: 0, woodpile: 0, sundial: 0, shops: .8, blockShops: true, endShops: true, ivy: 0, signLocale: 'gr', tallTownHouses: true, outlineRoof: true, maxRiseM: 5,
    floorHJitter: .05, storeyStep: .22, age: [.2, .8], upkeep: [.5, .95], stone: '#d2cabb', awningColors: ['#e0a23a', '#2f5a43', '#e6dcc0', '#b0482c', '#3f6f9a'], dressing: { steps: .15, shrubs: .1, bins: .2, bench: .1, pots: .5, garden: 0, fence: 0, laundry: .05, dish: .15, hay: 0, bikes: .05, trough: 0 },
  },
});

// [new zealand, 16 Dec 2026] otago: Arrowtown and the farms (weatherboard and schist, iron roofs in red, green and grey, verandahs, hedges); queenstown:
// the lakeside (timber, stone and glass, two to four storeys, decks to the view); alpine-nz: Mount Cook Village and Milford (low dark lodges, iron roofs)
Object.assign(STYLE_PRESETS, {
  otago: {
    archetypes: { cottage: 1, village: .5, farmhouse: .4, block: .05, shed: .5, chalet: 0, mazot: 0 }, maxFloors: 2, woods: ['#8a7a64', '#a8977c'],
    schemes: [{ wall: '#f1ece0', trim: '#3f5f4a', frame: '#f6f3ea', accent: '#8f877a' }, { wall: '#e2d6bc', trim: '#7a3a2c', frame: '#f6f3ea', accent: '#8f877a' }, { wall: '#cfd6cf', trim: '#33475a', frame: '#f6f3ea', accent: '#8f877a' }, { wall: '#a59a88', trim: '#4a3f34', frame: '#ece5d4', accent: '#7c7468' }, { wall: '#e8d3a6', trim: '#3f5f4a', frame: '#f6f3ea', accent: '#8f877a' }],
    walls: { lap: .62, rubble: .24, render: .14 }, plinth: .3, upper: {}, gable: {}, barn: { boards: .7, rubble: .3 }, roofs: { seam: 1 }, forms: { gable: .72, hip: .28 }, roofColors: { seam: ['#8f9a9c', '#7a3a30', '#4f6253', '#5f6a6e', '#a0a6a4'] }, pitch: 27, pitchJitter: 5, eaveM: .45, rakeM: .3,
    windows: 'farm', blockWindows: 'farm', shutters: 0, surrounds: .3, lintels: 0, quoins: .1, flowerBoxes: .1, balconies: .04, blockBalconies: .3, balconyStyle: 'wood', galleries: 0, dormers: .06, chimneys: .75, solar: .12, leanTo: .4, garage: .3, porch: .6, stair: .05, woodpile: .25, sundial: 0, shops: .3, ivy: .12, signLocale: 'nz',
    floorHJitter: .05, age: [.1, .6], upkeep: [.7, 1], stone: '#8f877a', awningColors: ['#3f5f4a', '#7a3a2c', '#e6dcc0'], dressing: { steps: .5, shrubs: .95, bins: .2, bench: .4, pots: .4, garden: .9, fence: .7, laundry: .06, dish: 0, hay: .1, bikes: .15, trough: 0 },
  },
  queenstown: {
    archetypes: { village: 1, cottage: .6, farmhouse: .1, block: .5, shed: .1, chalet: .2, mazot: 0 }, maxFloors: 4, woods: ['#7a5f46', '#5c4836'], tallTownHouses: true,
    schemes: [{ wall: '#d9d0bd', trim: '#4a3a2c', frame: '#3c4144', accent: '#8f877a' }, { wall: '#8f8270', trim: '#3c3028', frame: '#3c4144', accent: '#8f877a' }, { wall: '#eae4d6', trim: '#3c4a4c', frame: '#3c4144', accent: '#7c7468' }, { wall: '#6f665a', trim: '#b08d64', frame: '#2f3436', accent: '#aba294' }, { wall: '#b9ab92', trim: '#4f6253', frame: '#3c4144', accent: '#8f877a' }],
    walls: { lap: .4, rubble: .28, render: .32 }, plinth: .6, upper: {}, gable: {}, barn: { boards: 1 }, roofs: { seam: .8, flat: .2 }, forms: { gable: .55, hip: .25, flat: .2 }, roofColors: { seam: ['#5f6a6e', '#4a5456', '#6f7c7e', '#4f6253'] }, pitch: 22, pitchJitter: 5, eaveM: .7, rakeM: .5,
    windows: 'resort', blockWindows: 'resort', shutters: 0, surrounds: .05, lintels: 0, quoins: 0, flowerBoxes: .08, balconies: .6, blockBalconies: .9, balconyStyle: 'wood', galleries: .1, dormers: .05, chimneys: .35, solar: .1, leanTo: .1, garage: .25, porch: .2, stair: .15, woodpile: .08, sundial: 0, shops: .4, ivy: .05, signLocale: 'nz',
    floorHJitter: .05, age: [0, .35], upkeep: [.8, 1], stone: '#8f877a', awningColors: ['#2a2c2e', '#3f8a72', '#e6dcc0'], dressing: { steps: .6, shrubs: .8, bins: .2, bench: .35, pots: .5, garden: .5, fence: .2, laundry: .02, dish: .05, hay: 0, bikes: .25, trough: 0 },
  },
  'alpine-nz': {
    archetypes: { cottage: 1, village: .7, farmhouse: .1, block: .2, shed: .6, chalet: .2, mazot: 0 }, maxFloors: 2, woods: ['#5f4f3e', '#4a3e32'],
    schemes: [{ wall: '#5f6a5c', trim: '#3c4144', frame: '#e8e4d8', accent: '#8f877a' }, { wall: '#6a5644', trim: '#3c3028', frame: '#e8e4d8', accent: '#8f877a' }, { wall: '#8a3a2e', trim: '#3c3028', frame: '#f0ebde', accent: '#8f877a' }, { wall: '#b5ab98', trim: '#4a3f34', frame: '#e8e4d8', accent: '#7c7468' }],
    walls: { lap: .7, boards: .18, rubble: .12 }, plinth: .4, upper: {}, gable: {}, barn: { boards: 1 }, roofs: { seam: 1 }, forms: { gable: .85, hip: .15 }, roofColors: { seam: ['#4a5456', '#5f6a6e', '#7a3a30', '#4f6253'] }, pitch: 31, pitchJitter: 6, eaveM: .55, rakeM: .4,
    windows: 'resort', blockWindows: 'resort', shutters: 0, surrounds: .1, lintels: 0, quoins: 0, flowerBoxes: 0, balconies: .25, blockBalconies: .6, balconyStyle: 'wood', galleries: 0, dormers: .08, chimneys: .5, solar: .05, leanTo: .3, garage: .1, porch: .35, stair: .1, woodpile: .4, sundial: 0, shops: .05, ivy: 0, signLocale: 'nz',
    floorHJitter: .05, age: [.15, .6], upkeep: [.7, .95], stone: '#8a8d88', awningColors: ['#3f5f4a'], dressing: { steps: .7, shrubs: .5, bins: .2, bench: .4, pots: .1, garden: .1, fence: .1, laundry: 0, dish: .1, hay: 0, bikes: .2, trough: 0 },
  },
});

// [norway, 17 Dec 2026] fjord: the farms and villages of Møre (weatherboard in white, red and ochre, slate roofs, stone foundations); andalsnes: the
// towns (painted timber and plain render, two to four floors); rorbu: Lofoten's fishing villages in winter (red and ochre boards, snow on every roof)
const FJORD = {
  archetypes: { village: .7, cottage: 1, farmhouse: .5, block: .05, shed: .6, chalet: 0, mazot: 0 }, maxFloors: 3, woods: ['#8f3a2c', '#7a6248'],
  schemes: [{ wall: '#f2f0e8', trim: '#f6f4ee', frame: '#f6f4ee', accent: '#85888a' }, { wall: '#f2f0e8', trim: '#3f5f4a', frame: '#f6f4ee', accent: '#85888a' }, { wall: '#a5342a', trim: '#f6f4ee', frame: '#f6f4ee', accent: '#85888a' }, { wall: '#d9a94a', trim: '#f6f4ee', frame: '#f6f4ee', accent: '#85888a' }, { wall: '#c9d0cc', trim: '#f6f4ee', frame: '#f6f4ee', accent: '#85888a' }, { wall: '#6f8794', trim: '#f6f4ee', frame: '#f6f4ee', accent: '#85888a' }],
  walls: { lap: .92, render: .08 }, plinth: .6, upper: {}, gable: {}, barn: { boards: 1 }, roofs: { slate: .55, seam: .2, tile: .25 }, forms: { gable: .92, hip: .08 }, roofColors: { slate: ['#5a6468', '#4f595d', '#666f72'], seam: ['#5a6468', '#7c3a30'], tile: ['#6a4a3e', '#4a5256'] }, pitch: 36, pitchJitter: 5, eaveM: .45, rakeM: .35,
  windows: 'farm', blockWindows: 'resort', shutters: 0, surrounds: .9, lintels: 0, quoins: .2, flowerBoxes: .12, balconies: .15, blockBalconies: .6, balconyStyle: 'wood', galleries: 0, dormers: .15, chimneys: .85, solar: .02, leanTo: .25, garage: .2, porch: .6, stair: .2, woodpile: .35, sundial: 0, shops: .15, ivy: .02, signLocale: 'no',
  floorHJitter: .05, age: [.1, .5], upkeep: [.75, 1], stone: '#85888a', awningColors: ['#8f2a22', '#1f3f5c', '#f2efe6'], dressing: { steps: .9, shrubs: .6, bins: .2, bench: .4, pots: .3, garden: .5, fence: .4, laundry: .04, dish: .05, hay: .1, bikes: .15, trough: 0 },
};
Object.assign(STYLE_PRESETS, {
  fjord: FJORD,
  andalsnes: { ...FJORD, archetypes: { village: 1, cottage: .5, farmhouse: .05, block: .6, shed: .2, chalet: 0, mazot: 0 }, maxFloors: 4, tallTownHouses: true, walls: { lap: .7, render: .3 }, shops: .45, roofs: { slate: .5, tile: .2, flat: .3 }, forms: { gable: .65, hip: .1, flat: .25 }, pitch: 30, dressing: { ...FJORD.dressing, garden: .25, fence: .1, bikes: .3 } },
  rorbu: {
    ...FJORD, schemes: [{ wall: '#a5342a', trim: '#f6f4ee', frame: '#f6f4ee', accent: '#85888a' }, { wall: '#9a2f27', trim: '#f6f4ee', frame: '#f6f4ee', accent: '#85888a' }, { wall: '#d9a63c', trim: '#f6f4ee', frame: '#f6f4ee', accent: '#85888a' }, { wall: '#eceae2', trim: '#f6f4ee', frame: '#f6f4ee', accent: '#85888a' }, { wall: '#b0402f', trim: '#f6f4ee', frame: '#f6f4ee', accent: '#85888a' }],
    walls: { lap: 1 }, roofs: { seam: 1 }, forms: { gable: 1 }, roofColors: { seam: ['#eaf0f6', '#e2eaf2', '#f0f5f9'] }, deck: '#e6edf4', flowerBoxes: 0, solar: 0, dressing: { steps: .9, shrubs: 0, bins: .1, bench: .2, pots: 0, garden: 0, fence: .1, laundry: 0, dish: .05, hay: 0, bikes: .05, trough: 0 },
  },
});

// [alps, 17 Dec 2026] leventina: Airolo (granite and plain render, slab roofs, small balconies); goms: the upper Rhone's villages (sun-black larch on
// white stone, barns, geraniums); pinzgau: Fusch (white below, timber above, wide eaves, deep balconies of flowers); riviera: Montreux to Lausanne
// (pastel render, shutters, iron balconies, mansards, shops), lavaux: the winegrowers' villages (ochre render, tall, steep tiles, green shutters)
const GOMS = { ...STYLE_PRESETS.cadore, maxFloors: 3, archetypes: { chalet: 1.2, cottage: .4, village: .15, farmhouse: .4, mazot: .9, block: .08, shed: .7 }, woods: ['#5a3822', '#4a3020', '#6b4428'],
  schemes: [{ wall: '#f0ebe0', trim: '#4a3020', frame: '#f3efe4', accent: '#d8d2c2' }, { wall: '#ebe4d4', trim: '#962420', frame: '#f3efe4', accent: '#d8d2c2' }, { wall: '#f2eee4', trim: '#3f6a44', frame: '#f3efe4', accent: '#d8d2c2' }],
  walls: { render: .55, rubble: .45 }, upper: { boards: .95 }, gable: { boards: 1 }, roofs: { lauze: .4, slate: .35, shingle: .25 }, flowerBoxes: .8, balconies: .8, shops: .06, signLocale: 'fr', stone: '#8f8d86' };
Object.assign(STYLE_PRESETS, {
  goms: GOMS,
  leventina: { ...STYLE_PRESETS.cadore, maxFloors: 4, archetypes: { village: 1, cottage: .7, chalet: .15, farmhouse: .3, mazot: .1, block: .45, shed: .4 }, walls: { render: .62, rubble: .38 }, upper: { boards: .1 }, gable: { boards: .15 }, roofs: { lauze: .5, slate: .3, tile: .2 }, flowerBoxes: .35, shutters: .6, balconies: .6, stone: '#8f8d86',
    schemes: [{ wall: '#eee6d6', trim: '#5a4434', frame: '#efe9dd', accent: '#d2c8b4' }, { wall: '#e8d9b8', trim: '#4a6a50', frame: '#efe9dd', accent: '#cfc09c' }, { wall: '#e6cdb4', trim: '#6a3a2e', frame: '#efe9dd', accent: '#cdb49a' }, { wall: '#dcdcd4', trim: '#4a5660', frame: '#efe9dd', accent: '#c2c2b8' }] },
  pinzgau: { ...GOMS, maxFloors: 4, archetypes: { chalet: 1.2, farmhouse: .9, cottage: .3, village: .2, mazot: .15, block: .2, shed: .6 }, woods: ['#7a4e2e', '#8f6238', '#6a4228'], walls: { render: .95, rubble: .05 }, upper: { boards: .75 }, roofs: { shingle: .45, tile: .3, seam: .25 }, pitch: 24, eaveM: 1.3, rakeM: 1.1, balconies: 1, galleries: .7, flowerBoxes: 1, woodpile: .5 },
});
const RIVIERA = { ...STYLE_PRESETS['port-lantern'], archetypes: { village: 1, block: 1.1, cottage: .35, farmhouse: 0, chalet: 0, mazot: 0, shed: .1 }, maxFloors: 6, tallTownHouses: true, woods: ['#7a6248'],
  schemes: [{ wall: '#f1e4c0', trim: '#4a6a50', frame: '#f5f1e6', accent: '#e0d2ac' }, { wall: '#f4efe2', trim: '#6f7a80', frame: '#f5f1e6', accent: '#ded8c6' }, { wall: '#ecd0b4', trim: '#7a4a36', frame: '#f5f1e6', accent: '#d6ba9c' }, { wall: '#e8d48e', trim: '#4a6a50', frame: '#f5f1e6', accent: '#d0bc78' }, { wall: '#dfe2dc', trim: '#4f6a80', frame: '#f5f1e6', accent: '#c6cac2' }, { wall: '#efc6b0', trim: '#5a6a5a', frame: '#f5f1e6', accent: '#d8ae98' }],
  walls: { render: .85, ashlar: .15 }, plinth: .6, roofs: { tile: .5, slate: .3, flat: .2 }, forms: { gable: .3, hip: .35, mansard: .2, flat: .15 }, pitch: 32, shutters: .8, balconies: .7, blockBalconies: .9, balconyStyle: 'iron', shops: .4, flowerBoxes: .4, surrounds: .7, signLocale: 'fr', stone: '#c9bfa8', awningColors: ['#f2b52e', '#c8322a', '#3f6a44', '#f3efe4'] };
Object.assign(STYLE_PRESETS, {
  riviera: RIVIERA,
  lavaux: { ...RIVIERA, archetypes: { village: 1.2, cottage: .4, block: .1, farmhouse: .1, shed: .2, chalet: 0, mazot: 0 }, maxFloors: 4, schemes: [{ wall: '#e6d3a4', trim: '#3f6a44', frame: '#f0ead8', accent: '#cdb98a' }, { wall: '#efe6d0', trim: '#6a3a2e', frame: '#f0ead8', accent: '#d6ccb4' }, { wall: '#dcc49a', trim: '#4a6a50', frame: '#f0ead8', accent: '#c2aa80' }, { wall: '#e4d8c4', trim: '#962420', frame: '#f0ead8', accent: '#cabea8' }],
    walls: { render: .7, rough: .15, rubble: .15 }, roofs: { tile: 1 }, forms: { gable: .75, halfHip: .15, hip: .1 }, pitch: 42, shutters: .95, balconies: .15, shops: .15, flowerBoxes: .6 },
});

// [south africa, 17 Dec 2026] kaaps: the winelands' white Cape Dutch houses (thatch, curled gables, green shutters); naval: Simon's Town and the harbour villages (Victorian
// shops, tin verandas); karoo: Prince Albert's flat-roofed cottages; atlantic: the villas and flats from Hout Bay to Sea Point (white, glass, flat roofs, terraces)
const S_ZA = (trim) => ({ wall: '#f7f4ea', trim, frame: '#f7f4ea', accent: '#dcd6c6' });
const KAAPS = { ...STYLE_PRESETS.otago, archetypes: { farmhouse: 1, cottage: 1, village: .5, block: .08, shed: .3, chalet: 0, mazot: 0 }, maxFloors: 2, maxBlockFloors: 2, woods: ['#5e3f26', '#234a39'],
  schemes: [S_ZA('#2f5f4a'), S_ZA('#234a39'), S_ZA('#3a4a56'), { wall: '#efe6cf', trim: '#2f5f4a', frame: '#f7f4ea', accent: '#d8ceb4' }, { wall: '#ecd9b8', trim: '#5e3f26', frame: '#f7f4ea', accent: '#d2be98' }],
  walls: { render: 1 }, barn: { render: .7, rubble: .3 }, roofs: { shingle: .5, seam: .35, slate: .15 }, forms: { gable: .7, stepped: .12, hip: .18 }, roofColors: { seam: ['#5f6a6e', '#2f5f4a', '#8f3d2e'], shingle: ['#8d7c5c', '#7d6d50', '#9a8a68'] }, pitch: 38, pitchJitter: 4, eaveM: .4, rakeM: .1,
  shutters: .85, surrounds: .6, flowerBoxes: .1, balconies: .04, porch: .6, shops: .22, ivy: .12, signLocale: 'za', awningColors: ['#234a39', '#8f3d2e', '#f4efe0'] };
Object.assign(STYLE_PRESETS, {
  kaaps: KAAPS,
  naval: { ...KAAPS, archetypes: { village: 1, cottage: 1, block: .04, farmhouse: .1, shed: .12, chalet: 0, mazot: 0 }, maxFloors: 2, maxBlockFloors: 3,
    schemes: [S_ZA('#24508c'), { wall: '#ecdcb4', trim: '#234a39', frame: '#f7f4ea', accent: '#d2c094' }, { wall: '#b9d0d4', trim: '#8f3d2e', frame: '#f7f4ea', accent: '#98b0b4' }, { wall: '#e8c8ac', trim: '#3a4a56', frame: '#f7f4ea', accent: '#ccaa8c' }, { wall: '#d6dcc8', trim: '#5e3f26', frame: '#f7f4ea', accent: '#b8bea8' }],
    walls: { render: .8, rubble: .2 }, roofs: { seam: .75, tile: .25 }, forms: { gable: .5, hip: .4, flat: .1 }, pitch: 27, shutters: .4, balconies: .4, balconyStyle: 'iron', shops: .45, porch: .5 },
  karoo: { ...KAAPS, archetypes: { cottage: 1.2, farmhouse: .5, village: .3, block: 0, shed: .4, chalet: 0, mazot: 0 }, maxFloors: 1, schemes: [S_ZA('#4f8f92'), S_ZA('#2f5f4a'), { wall: '#f2e6c8', trim: '#8f3d2e', frame: '#f7f4ea', accent: '#d8c8a0' }, { wall: '#e6c8a4', trim: '#4f8f92', frame: '#f7f4ea', accent: '#c8a880' }, { wall: '#d8e0d8', trim: '#5e3f26', frame: '#f7f4ea', accent: '#b8c2b8' }],
    roofs: { flat: .45, seam: .55 }, forms: { flat: .45, gable: .3, hip: .25 }, pitch: 24, shutters: .9, porch: .9, shops: .12 },
  atlantic: { ...STYLE_PRESETS.queenstown, archetypes: { village: 1, block: 1, cottage: .5, farmhouse: 0, shed: 0, chalet: 0, mazot: 0 }, maxFloors: 6, schemes: [{ wall: '#f6f4ee', trim: '#4a5660', frame: '#3c4144', accent: '#d0ccc0' }, { wall: '#e9e4d8', trim: '#8a7a62', frame: '#3c4144', accent: '#c8c0ac' }, { wall: '#dfe4e2', trim: '#3c4a4c', frame: '#3c4144', accent: '#bcc4c2' }, { wall: '#f0e2cc', trim: '#8f5a3e', frame: '#f6f4ee', accent: '#d2c0a2' }, { wall: '#ecd2be', trim: '#4f6a72', frame: '#f6f4ee', accent: '#ccb09a' }],
    walls: { render: .92, rubble: .08 }, roofs: { flat: .7, tile: .3 }, forms: { flat: .7, hip: .2, gable: .1 }, pitch: 20, balconies: .85, blockBalconies: 1, balconyStyle: 'concrete', shops: .3, stone: '#b9b0a2', signLocale: 'za', awningColors: ['#f6f4ee', '#24508c', '#f2b92e'] },
});

// [australia, 17 Dec 2026] seaside: Port Campbell and Princetown (weatherboard and brick under iron, deep verandas); outback: Broken Hill and Silverton
// (corrugated iron and local stone, low, shady); highcountry: Mount Beauty, Bogong and Falls Creek (timber, stone, steep iron roofs); sydney:
// sandstone, brick and glass, towers over the Quay; terraces: The Rocks and Millers Point (stone and painted render, iron-lace balconies)
Object.assign(STYLE_PRESETS, {
  seaside: { ...STYLE_PRESETS.otago, maxFloors: 2, maxBlockFloors: 2, schemes: [{ wall: '#f0ece0', trim: '#3f6a78', frame: '#f6f3ea', accent: '#8f877a' }, { wall: '#d9c8a4', trim: '#5e4a34', frame: '#f6f3ea', accent: '#a08c6c' }, { wall: '#b9cdca', trim: '#33505a', frame: '#f6f3ea', accent: '#8f9c98' }, { wall: '#c89a78', trim: '#f0e6d0', frame: '#f6f3ea', accent: '#a87c5c' }],
    roofColors: { seam: ['#8f9a9c', '#b9bcb4', '#7a3a30', '#5f7a7c'] }, porch: .75, signLocale: 'au', awningColors: ['#1f3f78', '#a8442e', '#f4efe0'] },
  outback: { ...STYLE_PRESETS.otago, maxFloors: 1, maxBlockFloors: 2, archetypes: { cottage: 1.2, village: .4, farmhouse: .3, block: .04, shed: .8, chalet: 0, mazot: 0 }, woods: ['#8a7358', '#a08c6e'],
    schemes: [{ wall: '#c9b08a', trim: '#6a4630', frame: '#ece4d0', accent: '#a68c68' }, { wall: '#b98e6c', trim: '#f0e6d0', frame: '#ece4d0', accent: '#966e50' }, { wall: '#dcd6c4', trim: '#3f5f5a', frame: '#f0ebdc', accent: '#b4ac98' }, { wall: '#a9b0ac', trim: '#7a3a2c', frame: '#ece4d0', accent: '#868e8a' }, { wall: '#e0c48e', trim: '#5a4434', frame: '#ece4d0', accent: '#bca06c' }],
    walls: { lap: .45, rubble: .3, render: .25 }, roofColors: { seam: ['#a8adaa', '#b8b4a6', '#9a7a64', '#8a4a36'] }, pitch: 22, porch: .95, ivy: 0, stone: '#b08c68', signLocale: 'au', dressing: { ...STYLE_PRESETS.otago.dressing, garden: .15, shrubs: .3 }, awningColors: ['#a8442e', '#f4efe0', '#3f5f5a'] },
  highcountry: { ...STYLE_PRESETS['alpine-nz'], maxFloors: 3, maxBlockFloors: 4, schemes: [{ wall: '#8a7258', trim: '#3c3028', frame: '#e8e4d8', accent: '#6c5840' }, { wall: '#d8cfba', trim: '#4a5a4c', frame: '#f0ebde', accent: '#a89c84' }, { wall: '#6f7a70', trim: '#2f3a38', frame: '#e8e4d8', accent: '#545e56' }, { wall: '#a5644a', trim: '#3c3028', frame: '#f0ebde', accent: '#844c36' }], balconies: .5, signLocale: 'au' },
  terraces: { ...STYLE_PRESETS.naval, maxFloors: 3, maxBlockFloors: 5, archetypes: { village: 1.4, cottage: .4, block: .3, farmhouse: 0, shed: 0, chalet: 0, mazot: 0 }, schemes: [{ wall: '#cfa976', trim: '#3c4a4c', frame: '#f4efe0', accent: '#b08c5c' }, { wall: '#ece4d2', trim: '#1f3f5a', frame: '#f4efe0', accent: '#ccc2aa' }, { wall: '#a8654a', trim: '#f4efe0', frame: '#f4efe0', accent: '#8a4e36' }, { wall: '#b9c4c0', trim: '#4a3a34', frame: '#f4efe0', accent: '#98a4a0' }, { wall: '#e0c4a0', trim: '#2f5a4a', frame: '#f4efe0', accent: '#c0a480' }],
    walls: { render: .5, ashlar: .5 }, barn: { render: .5, ashlar: .5 }, gable: {}, upper: {}, woods: ['#8f9a98', '#b3a88e', '#6f8086'], balconies: .85, blockBalconies: .6, balconyStyle: 'iron', stone: '#c8a474', signLocale: 'au', awningColors: ['#1f3f5a', '#a8442e', '#f4efe0'] },
  sydney: { ...STYLE_PRESETS.tokyo, signLocale: 'au', blades: 0, shops: .5, schemes: [{ wall: '#cdb187', trim: '#5a4a36', frame: '#3c4448', accent: '#ab8f66' }, { wall: '#8fa4ae', trim: '#2f3f48', frame: '#2f3a40', accent: '#6f848e' }, { wall: '#b8bcb8', trim: '#3c4448', frame: '#2f3a40', accent: '#969a96' }, { wall: '#d8cfba', trim: '#4a5560', frame: '#3c4448', accent: '#b4aa92' }, { wall: '#6f8690', trim: '#22303a', frame: '#22303a', accent: '#53686f' }], awningColors: ['#1f3f5a', '#a8442e', '#f4efe0'] },
});

// [morocco, 17 Dec 2026] ksour: the earth houses of the Tafilalet and the Dadès (pisé, flat roofs, few small windows, blue and green doors); atlas: the High
// Atlas' villages (schist below, earth above, flat roofs); medina: Marrakech inside and along its walls (rose render, flat roofs, shops at street level);
// gueliz: the new town's rose blocks of flats
const S_MA = (wall, trim, accent) => ({ wall, trim, frame: '#e8d8bc', accent });
const KSOUR = { ...STYLE_PRESETS.karoo, archetypes: { cottage: 1, village: .8, farmhouse: .2, block: .15, shed: .25, chalet: 0, mazot: 0 }, maxFloors: 2, maxBlockFloors: 2, woods: ['#7a5634', '#8f6a42'],
  schemes: [S_MA('#c08a5e', '#2f6f9a', '#a4724a'), S_MA('#b97a52', '#5c4028', '#9c6240'), S_MA('#cf9c70', '#2f7a52', '#b28056'), S_MA('#ad6e4a', '#2f6f9a', '#90583a')],
  walls: { render: .8, rough: .2 }, barn: { render: 1 }, gable: {}, upper: {}, plinth: .35, stone: '#a87c58', roofs: { flat: 1 }, forms: { flat: 1 }, roofColors: { flat: ['#b08058', '#a4724c'] }, eaveM: 0, rakeM: 0, deck: '#b58660', shutters: .3, surrounds: .55, flowerBoxes: 0, balconies: .05, porch: .05, shops: .1, ivy: 0, signLocale: 'ma', awningColors: ['#b8322a', '#2456a8', '#f4eee0'] };
Object.assign(STYLE_PRESETS, {
  ksour: KSOUR,
  atlas: { ...KSOUR, schemes: [S_MA('#b0805a', '#2f6f9a', '#946844'), S_MA('#a8906e', '#5c4028', '#8c7656'), S_MA('#c49468', '#2f7a52', '#a87a50'), S_MA('#e0cdb0', '#2f6f9a', '#c0ac8c')], walls: { rubble: .45, render: .55 }, plinth: 1, stone: '#958676' },
  gojal: { ...KSOUR, archetypes: { cottage: 1, village: .7, farmhouse: .3, block: .1, shed: .35, chalet: 0, mazot: 0 }, schemes: [S_MA('#c2ab8b', '#6b4a30', '#a59076'), S_MA('#b3a08a', '#3f6f8a', '#968571'), S_MA('#cdbb9d', '#4f7a5c', '#ae9d82'), S_MA('#a89a86', '#6b4a30', '#8d806e')], walls: { rubble: .5, render: .5 }, plinth: 1, stone: '#968c7e', roofColors: { flat: ['#9a8468', '#8f7c64'] }, deck: '#9a8468', shutters: .3, surrounds: .3, shops: 0, signLocale: undefined },   // [new regions 2] Hunza: field stone and mud plaster, flat earth roofs
  medina: { ...KSOUR, archetypes: { village: 1.2, cottage: .5, block: .4, farmhouse: 0, shed: .1, chalet: 0, mazot: 0 }, maxFloors: 3, maxBlockFloors: 4, schemes: [S_MA('#c97c5e', '#2f7a52', '#a86448'), S_MA('#d68e6c', '#5c4028', '#b87254'), S_MA('#bf6f54', '#2f6f9a', '#a05840'), S_MA('#dca284', '#2f7a52', '#c08668')], walls: { render: 1 }, stone: '#b87458', roofColors: { flat: ['#c08468', '#b47458'] }, balconies: .2, shops: .6, balconyStyle: 'iron' },
  gueliz: { ...STYLE_PRESETS.atlantic, maxFloors: 5, maxBlockFloors: 6, schemes: [S_MA('#d08868', '#5c4a40', '#b47052'), S_MA('#dc9c7c', '#2f5f52', '#bf8264'), S_MA('#c87a5c', '#4a3a34', '#a86248'), S_MA('#e2b294', '#5c4a40', '#c69678')], roofs: { flat: 1 }, forms: { flat: 1 }, shops: .5, stone: '#b87458', signLocale: 'ma', awningColors: ['#b8322a', '#2f7a52', '#f4eee0'] },
});

// [iconic, 17 Dec 2026] vinschgau: the Stelvio road's villages (white and ochre render under shingle and tile, timber gables, fewer and smaller windows
// than the Alps row's, so the walls read as walls); passo: the hotels on the pass (taller render blocks under metal roofs)
Object.assign(STYLE_PRESETS, {
  vinschgau: { ...STYLE_PRESETS.pinzgau, archetypes: { village: .9, chalet: .7, farmhouse: .7, cottage: .4, mazot: .1, block: .25, shed: .5 }, bayM: 3.9, walls: { render: .86, rubble: .14 }, upper: { boards: .3 }, gable: { boards: .6 }, schemes: [{ wall: '#eee6d4', trim: '#5a3822', frame: '#f2efe6', accent: '#cfc3a8' }, { wall: '#e4cb92', trim: '#3f6a44', frame: '#f2efe6', accent: '#c4a968' }, { wall: '#e6d8c0', trim: '#8a2f26', frame: '#f2efe6', accent: '#c6b496' }, { wall: '#d9b79a', trim: '#5a3822', frame: '#f2efe6', accent: '#b8957a' }], stone: '#928d82', balconies: .7, galleries: .3, flowerBoxes: .8, signLocale: 'it' },
  passo: { ...STYLE_PRESETS.pinzgau, archetypes: { block: 1, village: .5, shed: .2, chalet: .2 }, bayM: 3.6, maxFloors: 5, maxBlockFloors: 5, walls: { render: .9, rubble: .1 }, upper: { boards: .15 }, gable: { boards: .4 }, roofs: { seam: .7, shingle: .3 }, schemes: [{ wall: '#e8dfcc', trim: '#8a2f26', frame: '#f2efe6', accent: '#c8bca2' }, { wall: '#d8a08a', trim: '#5a3822', frame: '#f2efe6', accent: '#b88068' }, { wall: '#dcc48e', trim: '#3f6a44', frame: '#f2efe6', accent: '#bca264' }], stone: '#8f8d86', balconies: .5, galleries: 0, flowerBoxes: .2, shops: .7, signLocale: 'it' },
});

// [iconic] manx: the Isle of Man's houses (white and cream roughcast over slate, low slate roofs, end chimneys, porches); hehuan: the park's plain houses on
// the high road in Taiwan (concrete render over slate, brown metal roofs, no balconies or shutters)
Object.assign(STYLE_PRESETS, {
  manx: { ...STYLE_PRESETS.otago, archetypes: { village: 1, cottage: 1, farmhouse: .3, block: .25, shed: .3, chalet: 0, mazot: 0 }, maxFloors: 3, maxBlockFloors: 3, schemes: [{ wall: '#f4f1e6', trim: '#2f5f44', frame: '#f7f5ee', accent: '#7b7f80' }, { wall: '#ece2c8', trim: '#26282a', frame: '#f7f5ee', accent: '#7b7f80' }, { wall: '#dfe4e2', trim: '#2f4f7a', frame: '#f7f5ee', accent: '#7b7f80' }, { wall: '#e8d2c0', trim: '#8a2f2a', frame: '#f7f5ee', accent: '#7b7f80' }, { wall: '#c9c4b6', trim: '#3a3f44', frame: '#f7f5ee', accent: '#7b7f80' }],
    walls: { render: .9, rubble: .1 }, barn: { rubble: .8, render: .2 }, roofs: { slate: 1 }, roofColors: { slate: ['#5f666b', '#6b7276', '#545a60'] }, forms: { gable: .85, hip: .15 }, pitch: 36, balconies: 0, blockBalconies: .1, dormers: .12, chimneys: .95, solar: .04, porch: .4, stone: '#7b7f80', shops: .35, signLocale: 'nz' },
  hehuan: { ...STYLE_PRESETS.otago, archetypes: { village: 1, cottage: .6, farmhouse: 0, block: .4, shed: .4, chalet: 0, mazot: 0 }, maxFloors: 2, maxBlockFloors: 3, schemes: [{ wall: '#dcd6c8', trim: '#6b4630', frame: '#e8e4d8', accent: '#8a8d8f' }, { wall: '#c9c4b8', trim: '#3f5f5a', frame: '#e8e4d8', accent: '#8a8d8f' }, { wall: '#cfb9a0', trim: '#4a4f52', frame: '#e8e4d8', accent: '#8a8d8f' }], walls: { render: .8, rubble: .2 }, roofColors: { seam: ['#7a4a38', '#5f6a5e', '#6a5a50'] }, balconies: 0, dormers: 0, chimneys: 0, porch: .2, stone: '#6f7276', shops: 0 },
});

// [colombia 2, 17 Dec 2026] santander: the canyon's villages (white rammed earth and render under clay tile, few windows); cafetero: the coffee country's white farm and village
// houses with painted doors, skirtings and timber galleries; salento: its streets; heroica: Cartagena's walled city (limewashed colours, long timber balconies, tile);
// manga: the republican villas and flats across the bay; bocagrande: the seafront's towers. Windows sit wider apart than the shared sets' (bayM; owner, 17 Dec: too many).
const S_CO = (wall, trim, accent) => ({ wall, trim, frame: '#efe9dc', accent });
const SANTANDER = { ...STYLE_PRESETS.andino, bayM: 4.2, tidyWindows: true, blockWindows: 'farm', forms: { gable: .7, hip: .3 }, pitch: 22, pitchJitter: 3, frontFloors: { withinM: 26, max: 2 }, maxFloors: 2, maxBlockFloors: 3, archetypes: { cottage: 1.2, village: .7, farmhouse: .3, shed: .25, block: .05, chalet: 0, mazot: 0 },
  schemes: [S_CO('#f1ece0', '#2f6b48', '#b98d66'), S_CO('#ece2cc', '#5a3a26', '#b08458'), S_CO('#f4efe4', '#2a5f9e', '#c8b08c'), S_CO('#e2c88e', '#5a3a26', '#f1ece0'), S_CO('#d8a878', '#2f6b48', '#f1ece0')],
  walls: { render: .72, rough: .28 }, plinth: .8, stone: '#a88e6c', roofs: { canal: .94, corrugated: .06 }, roofColors: { canal: ['#a5603f', '#96553a', '#b06e4a', '#9c5a3c'], corrugated: ['#8a8d8f'] }, shutters: .55, surrounds: .3, balconies: .16, blockBalconies: .3, shops: .3, rebar: 0, unfinished: 0, roofTanks: .12, upkeep: [.5, .95] };
const CAFETERO = { ...SANTANDER, bayM: 3.8, schemes: [S_CO('#f4f0e6', '#b03a2e', '#e6b12e'), S_CO('#f4f0e6', '#2f6b48', '#e8e0c8'), S_CO('#f2ecdc', '#2a5f9e', '#e6b12e'), S_CO('#f4f0e6', '#d8702c', '#2a5f9e'), S_CO('#f0ead8', '#2f8a88', '#b03a2e'), S_CO('#f4ead0', '#5a3a26', '#2f6b48'), S_CO('#e8cf86', '#2f6b48', '#f4f0e6'), S_CO('#a9c4c8', '#2a5f9e', '#f4f0e6'), S_CO('#e6b79a', '#5a3a26', '#f4f0e6')],
  walls: { render: 1 }, plinth: .9, stone: '#9c8f7e', balconies: .55, blockBalconies: .8, balconyStyle: 'wood', galleries: .3, flowerBoxes: .5, shutters: .75, surrounds: .6, porch: .25, dressing: { ...STYLE_PRESETS.andino.dressing, pots: 1, shrubs: .5 } };
Object.assign(STYLE_PRESETS, {
  santander: SANTANDER,
  cafetero: CAFETERO,
  salento: { ...CAFETERO, attached: true, bayM: 3.4, archetypes: { village: 1.2, cottage: .5, farmhouse: 0, shed: .05, block: .05, chalet: 0, mazot: 0 }, shops: .6, endShops: true, awningColors: ['#b03a2e', '#2f6b48', '#e6b12e', '#2a5f9e'] },
  heroica: { ...CAFETERO, attached: true, frontFloors: undefined, forms: { gable: .35, hip: .4, flat: .25 }, pitch: 19, bayM: 3.6, archetypes: { village: 1.3, cottage: .3, farmhouse: 0, shed: 0, block: .3, chalet: 0, mazot: 0 }, maxFloors: 3, maxBlockFloors: 4, stone: '#c0b294', plinth: .7,
    schemes: [S_CO('#dcb164', '#2f6b48', '#f4ecd8'), S_CO('#c27a5c', '#f2eee2', '#f4ecd8'), S_CO('#6688a4', '#f2eee2', '#f4ecd8'), S_CO('#f2eee2', '#2a5f9e', '#c0b294'), S_CO('#dc9c80', '#5a3a2a', '#f4ecd8'), S_CO('#d8c070', '#5a3a2a', '#f4ecd8'), S_CO('#f4e4c4', '#2f8a88', '#c0b294')], balconies: .8, blockBalconies: .9, galleries: .1, flowerBoxes: .8, shops: .45, ivy: .3, awningColors: ['#f2eee2', '#b03a2e', '#2a5f9e'] },
  manga: { ...STYLE_PRESETS.atlantic, tidyWindows: true, bayM: 4.4, maxFloors: 4, maxBlockFloors: 9, signLocale: 'es', schemes: [S_CO('#f2eee2', '#4f8f8a', '#d8cdb4'), S_CO('#ecd29a', '#7a4a30', '#f4ecd8'), S_CO('#e8ddca', '#2a5f9e', '#f4ecd8'), S_CO('#e6b89a', '#5a3a2a', '#f4ecd8'), S_CO('#dfe4e0', '#3c4a4c', '#bcc4c2')], roofs: { flat: .6, canal: .4 }, forms: { flat: .6, hip: .4 }, roofColors: { flat: ['#c8bca4', '#b8ac98'], canal: ['#a5603f', '#96553a'] } },
  bocagrande: { ...STYLE_PRESETS.atlantic, tidyWindows: true, bayM: 4.6, maxFloors: 40, maxBlockFloors: 44, signLocale: 'es', archetypes: { block: 1.4, village: .5, cottage: .1, farmhouse: 0, shed: 0, chalet: 0, mazot: 0 }, schemes: [S_CO('#f4f2ec', '#5b7f8e', '#d8dcd8'), S_CO('#ece4d4', '#6a5a48', '#d0c4ac'), S_CO('#e2e8ea', '#3c5058', '#c4ccce'), S_CO('#f0dcc2', '#7a4a38', '#d8c0a0'), S_CO('#f6f4ee', '#2f5f72', '#d0d4d0')], balconies: .9, blockBalconies: .95, shops: .3 },
});

// [route polish, 18 Dec 2026] where a mapped place of worship is a temple or a mosque, not a church: built as a house of the place (the scene's own
// models give the famous ones their shape). Kyoto's and Imabari's temples had slate spires.
for (const k of ['machiya', 'shima', 'toshi', 'tokyo', 'ksour', 'atlas', 'medina', 'gueliz', 'hehuan', 'gojal']) STYLE_PRESETS[k].worship = 'village';

// [patagonia, 18 Dec 2026] estancia: ranches and villages (corrugated iron and weatherboard in strong colours, red and green iron roofs, low against the
// wind); ushuaia: the harbour town climbing its hill (painted iron and timber, steep bright roofs, two to four floors)
Object.assign(STYLE_PRESETS, {
  estancia: { ...STYLE_PRESETS.otago, maxFloors: 2, maxBlockFloors: 2, archetypes: { cottage: 1.2, village: .4, farmhouse: .2, block: .05, shed: .6, chalet: .1, mazot: 0 }, signLocale: 'esp',
    schemes: [{ wall: '#f0ead8', trim: '#a8342a', frame: '#f6f3ea', accent: '#b4ab98' }, { wall: '#d9b25a', trim: '#5a4430', frame: '#f6f3ea', accent: '#a88a48' }, { wall: '#7fa3a8', trim: '#f0ead8', frame: '#f6f3ea', accent: '#5f8086' }, { wall: '#b5583c', trim: '#f0e6d0', frame: '#f6f3ea', accent: '#8f4630' }, { wall: '#9a7a58', trim: '#3f4a40', frame: '#ece4d0', accent: '#7a6046' }],
    walls: { lap: .7, boards: .2, rubble: .1 }, roofColors: { seam: ['#a8382c', '#3f6a4c', '#8f9a9c', '#b0482f', '#5f7a86'] }, pitch: 32, porch: .45, ivy: 0, flowerBoxes: .2, stone: '#8f8a80', woodpile: .6, awningColors: ['#a8342a', '#2f6f9a', '#f0e6d0'], dressing: { ...STYLE_PRESETS.otago.dressing, garden: .6, fence: .9, shrubs: .8 } },
  ushuaia: { ...STYLE_PRESETS.queenstown, maxFloors: 4, maxBlockFloors: 5, signLocale: 'esp', archetypes: { village: 1.2, cottage: .8, farmhouse: 0, block: .4, shed: .1, chalet: .2, mazot: 0 },
    schemes: [{ wall: '#e8dcc0', trim: '#2f5f7a', frame: '#f6f3ea', accent: '#b4a88c' }, { wall: '#c8683c', trim: '#f0e6d0', frame: '#f6f3ea', accent: '#9a4e2c' }, { wall: '#6f98a8', trim: '#f0ead8', frame: '#f6f3ea', accent: '#547684' }, { wall: '#d8b04a', trim: '#4a3a2c', frame: '#f6f3ea', accent: '#a88838' }, { wall: '#7f9a72', trim: '#f0ead8', frame: '#f6f3ea', accent: '#607a56' }, { wall: '#f0ece2', trim: '#a8342a', frame: '#f6f3ea', accent: '#b8b0a0' }],
    walls: { lap: .65, render: .25, rubble: .1 }, roofs: { seam: 1 }, forms: { gable: .78, hip: .22 }, roofColors: { seam: ['#a8382c', '#3f6a4c', '#4f6f86', '#8f9a9c', '#6a3a34'] }, pitch: 33, balconies: .3, blockBalconies: .5, shops: .4, awningColors: ['#a8342a', '#2f5f7a', '#f0e6d0'] },
});
