// What a place's people wear: randomLook's options by country. [vehicles and people plan, step 4, 21 Dec 2026]
// (owner: variety in "Regional dress"). The game's own garments in a place's colours and shares — the bright layered skirts and
// hats of the Andes, Morocco's long robes in earth and cream, Japan's quiet navy and grey, the Alps' and Norway's walking jackets,
// a summer south. A route's own raceDay.look still comes first (race-day.js).
const SKIN = {
  light: ['#e0bba2', '#dcb193', '#d0a081', '#e8c8ae'],
  south: ['#d0a081', '#dcb193', '#bd8a69', '#e0bba2'],
  andes: ['#a06c4c', '#bd8a69', '#83543a', '#a87a58'],
  mixed: ['#dcb193', '#bd8a69', '#83543a', '#a06c4c', '#593a2a', '#d0a081'],
  north_africa: ['#bd8a69', '#a06c4c', '#d0a081', '#83543a'],
  east_africa: ['#593a2a', '#6a4632', '#4a2f22', '#7a5038'],
  east_asia: ['#e8c4a8', '#dcb193', '#e0bba2', '#d4ad8e'],
};
const DARK_HAIR = [0, 0, 0, 1, 1], FAIR_HAIR = [1, 2, 2, 3, 4, 4], MID_HAIR = [0, 1, 1, 2, 2, 4];
const SUMMER = { shirts: ['#f4f2ea', '#2f4f7a', '#e8d8b8', '#7fb3d5', '#c0392b', '#f5b7b1', '#1b1b1b', '#a3c585', '#e67e22'], skin: SKIN.south, hairs: MID_HAIR, sleeves: .3, jackets: .05, caps: .2, skirts: .2 };
const ALPINE = { shirts: ['#c0392b', '#2e86c1', '#27ae60', '#f1c40f', '#34495e', '#ecf0f1', '#e67e22', '#5d6d7e'], skin: SKIN.light, hairs: FAIR_HAIR, jackets: .5, hoodies: .12, beanies: .12, caps: .15, skirts: .08 };

const DRESS = {
  Italy: SUMMER, Spain: SUMMER, 'Canary Islands': SUMMER, Greece: { ...SUMMER, shirts: ['#f4f2ea', '#2f6aa8', '#e8d8b8', '#1b1b1b', '#7fb3d5', '#c0392b'] },
  France: { ...SUMMER, shirts: ['#f4f2ea', '#2f4f7a', '#1b1b1b', '#c0392b', '#e8d8b8', '#7fb3d5', '#f1c40f'], caps: .15 },
  Switzerland: ALPINE, Austria: ALPINE, Norway: { ...ALPINE, shirts: ['#c0392b', '#1c2a4a', '#2e86c1', '#ecf0f1', '#27ae60', '#f1c40f'], jackets: .6 }, Canada: ALPINE,
  Belgium: { shirts: ['#f1c40f', '#1b1b1b', '#c0392b', '#2e86c1', '#ecf0f1', '#5d6d7e'], skin: SKIN.light, hairs: FAIR_HAIR, jackets: .55, hoodies: .15, beanies: .1, caps: .15 },
  'Isle of Man': { shirts: ['#c8102e', '#1c2a4a', '#ecf0f1', '#27ae60', '#5d6d7e'], skin: SKIN.light, hairs: FAIR_HAIR, jackets: .6, hoodies: .15, beanies: .08 },
  Peru: { shirts: ['#c8102e', '#e84393', '#e67e22', '#16a085', '#2e86c1', '#8e44ad', '#f1c40f'], skirtCols: ['#c8102e', '#e84393', '#2e86c1', '#16a085', '#8e44ad', '#1b1b1b'], skirts: .42, longHair: .6, skin: SKIN.andes, hairs: [0, 0, 0, 1], caps: .35, jackets: .3, hoodies: .1, sleeves: .75 },
  Vietnam: { shirts: ['#f4f2ea', '#da251d', '#2f6aa8', '#e8d8b8', '#5d6d7e', '#ffcd00', '#7fb3a0'], skin: SKIN.east_asia, hairs: DARK_HAIR, caps: .3, jackets: .1, sleeves: .25, skirts: .1 },
  Iceland: { shirts: ['#02529c', '#dc1e35', '#ecf0f1', '#34495e', '#e67e22', '#5d6d7e'], skin: SKIN.light, hairs: FAIR_HAIR, jackets: .7, hoodies: .15, beanies: .35, caps: .05 },
  Kenya: { shirts: ['#bb0000', '#006600', '#1a1a1a', '#f4f2ea', '#f1c40f', '#2e86c1', '#e67e22'], skin: SKIN.east_africa, hairs: [0], caps: .3, jackets: .15, sleeves: .2, skirts: .25 },
  Rwanda: { shirts: ['#00a1de', '#fad201', '#20603d', '#f4f2ea', '#c0392b', '#e67e22'], skin: SKIN.east_africa, hairs: [0], caps: .25, jackets: .1, sleeves: .2, skirts: .3 },
  Mexico: { shirts: ['#f3ead8', '#d8327a', '#2f8f8a', '#e8a12e', '#6a3f9a', '#c8302c'], skin: SKIN.andes, hairs: DARK_HAIR, caps: .06, jackets: .04, sleeves: .6, skirts: .35 },
  Brazil: { shirts: ['#fedd00', '#009739', '#f4f2ea', '#2e86c1', '#e67e22', '#c0392b'], skin: SKIN.mixed, hairs: DARK_HAIR, caps: .35, jackets: .03, sleeves: .1, skirts: .2 },
  Britain: { shirts: ['#c8102e', '#1c2a4a', '#ecf0f1', '#27ae60', '#5d6d7e', '#f1c40f'], skin: ['#e0bba2', '#dcb193', '#d0a081', '#e8c8ae', '#a06c4c', '#6a4632'], hairs: FAIR_HAIR, jackets: .5, hoodies: .15, beanies: .08, caps: .12 },
  Colombia: { shirts: ['#fcd116', '#003893', '#ce1126', '#ecf0f1', '#27ae60', '#e67e22', '#f5b7b1'], skin: SKIN.mixed, hairs: DARK_HAIR, caps: .35, jackets: .05, sleeves: .2, skirts: .15 },
  Morocco: { shirts: ['#f4f2ea', '#e8d8b8', '#8a6a4a', '#5d6d7e', '#3a5f8a', '#c0392b', '#7a3a2a'], skirtCols: ['#f4f2ea', '#e8d8b8', '#8a6a4a', '#3a5f8a', '#5d4e37'], skirts: .35, skin: SKIN.north_africa, hairs: DARK_HAIR, sleeves: .8, caps: .15, jackets: .05 },
  Japan: { shirts: ['#f4f2ea', '#1c2a4a', '#5d6d7e', '#1b1b1b', '#e8d8b8', '#7fb3d5', '#a3c585'], pants: ['#1c2833', '#1b1b1b', '#5d4e37', '#7f8c8d', '#283747'], skin: SKIN.east_asia, hairs: [0, 0, 0, 0, 1, 1, 2], caps: .12, jackets: .35, packs: .2, skirts: .2 },
  Taiwan: { shirts: ['#f4f2ea', '#1c2a4a', '#c0392b', '#5d6d7e', '#7fb3d5', '#f1c40f'], skin: SKIN.east_asia, hairs: [0, 0, 0, 1, 1], caps: .25, jackets: .1, sleeves: .3 },
  'South Africa': { shirts: ['#007749', '#ffb81c', '#de3831', '#002395', '#ecf0f1', '#1b1b1b', '#e67e22'], skin: SKIN.mixed, hairs: [0, 0, 0, 1, 2, 4], caps: .3, jackets: .1, sleeves: .25 },
  Australia: { shirts: ['#00843d', '#ffcd00', '#ecf0f1', '#2e86c1', '#1c2a4a', '#e67e22'], skin: SKIN.light, hairs: MID_HAIR, caps: .4, jackets: .08, sleeves: .2 },
  'New Zealand': { shirts: ['#1b1b1b', '#ecf0f1', '#2e86c1', '#27ae60', '#c0392b'], skin: SKIN.light, hairs: MID_HAIR, caps: .3, jackets: .3, hoodies: .1, beanies: .06 },
  'United States': { skin: SKIN.mixed, caps: .3, jackets: .2, hoodies: .12 },
};
DRESS.Bolivia = DRESS.Peru; DRESS.Chile = { ...ALPINE, skin: SKIN.south, hairs: DARK_HAIR }; DRESS.Argentina = DRESS.Chile; DRESS.Romania = { ...ALPINE, skin: SKIN.light, hairs: MID_HAIR };

/** randomLook's options for a country (race-boards.js countryOf), or null where the game's defaults stand */
export function dressFor(country) { return DRESS[country] || null; }
