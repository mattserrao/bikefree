// [osn-f] The north-german building style (scene field buildingKit.style "north-german", Osnabrück): every ordinary
// map building of the city drawn by the building kit — pitched clay-tile roofs, plaster, brick and sandstone, some
// Fachwerk — chosen by district, footprint and the map's own tags, in place of the city's flat-roofed US blocks.
//
//   "buildingKit": { "style": "north-german", "centre": [52.2775, 8.0430], "altstadtM": 480, "innerM": 1500, … }
//
// Districts by distance from the Altstadt's centre (the Domhof / Marktplatz):
//  - Altstadt (< altstadtM): narrow town houses of 3–5 storeys, steep roofs (48–55°), ridges mostly along the street
//    and many gable fronts; plaster in cream, white, ochre and pale pastels, red-brown brick, Osnabrück sandstone and
//    some Fachwerk; shopfronts on the ground floor near the streets; bigger post-war and department-store blocks.
//  - Inner ring (< innerM: the Westerberg edge, Katharinenviertel, Johannisviertel, round the Hauptbahnhof):
//    Gründerzeit perimeter blocks of 4–5 storeys in plaster and brick, hipped and mansard roofs, cornices.
//  - Outer districts (the lake, Schinkel, the east loop): brick houses of 1–2 storeys under steep tile roofs,
//    post-war 3–4 storey plaster blocks under shallow roofs, steel-clad halls by the works and along the railway.
// The map's tags win where present: building:levels, building:material, roof:shape, roof:colour, building:colour and
// the building type. Every choice is seeded by the building (its index in the city data and its place), so a
// building always comes out the same.
//
// Sources (looks, not geometry): Stadt Osnabrück, "Altstadt" and "Denkmalpflege" pages (Bierstraße, Krahnstraße,
// Marienstraße: gabled Bürgerhäuser, Steinwerke, Fachwerk such as the Walhalla and the Haus Willmann); the
// Osnabrück Gründerzeit quarters (Katharinenviertel, Westerberg, Wüste: 3–5 storey plastered and brick rows with
// cornices, hipped and mansard roofs); OSM building tags in routes/scenes/osnabrueck-city.json ("tags", from
// tools/build_city.py with "buildingTags"); Ibbenbüren / Piesberg sandstone (yellow-grey), red clay pantiles and
// the anthracite glazed tiles of post-war roofs.

// ---------------------------------------------------------------------------------------------- the presets
const PLASTER = [   // cream, white, ochre and the pale pastels of the Altstadt's plastered houses
  { wall: '#ece2cc', trim: '#3d4a3e', frame: '#f2f0ea', accent: '#f4f1ea' },
  { wall: '#f1eee6', trim: '#4a3a30', frame: '#f2f0ea', accent: '#d9cfbc' },
  { wall: '#d9c9a2', trim: '#3a4048', frame: '#f2f0ea', accent: '#f1ece0' },   // ([osn-k] the ochres muted: they read orange in the golden light)
  { wall: '#e9cfc2', trim: '#4b3b35', frame: '#f2f0ea', accent: '#f4efe6' },
  { wall: '#e6dcc0', trim: '#3a4a3e', frame: '#f2f0ea', accent: '#f4f0e4' },
  { wall: '#cdd5d3', trim: '#33404a', frame: '#f2f0ea', accent: '#eeeae2' },
  { wall: '#d6dbc2', trim: '#4a4436', frame: '#f2f0ea', accent: '#f1ede4' },
  { wall: '#e0ccae', trim: '#3d3a36', frame: '#f2f0ea', accent: '#efe9dc' },
  { wall: '#c7a08c', trim: '#3a3230', frame: '#f2f0ea', accent: '#efe6d8' },
];
const INFILL = ['#efe9dc', '#f2efe7', '#e9dfc8', '#ece4d2'];   // Fachwerk's limewashed infill
const BRICK = ['#80503f', '#744a3d', '#875646', '#6d463a', '#7c4e40', '#8b5c4a'];   // lightly weathered, muted North German brick ([pass 3] was tomato: #8a4232 …)
const POSTWAR = [   // the 1950s–70s plaster: paler, greyer
  { wall: '#e6e0d2', trim: '#55585a', frame: '#f2f0ea', accent: '#d8d2c4' },
  { wall: '#d9d2bc', trim: '#4f5a5e', frame: '#f2f0ea', accent: '#e9e4d8' },
  { wall: '#e6dcc2', trim: '#5a5248', frame: '#f2f0ea', accent: '#efe9dc' },
  { wall: '#cfd3cf', trim: '#45505a', frame: '#f2f0ea', accent: '#e6e3dc' },
  { wall: '#e4d0bd', trim: '#5a4a40', frame: '#f2f0ea', accent: '#eee6da' },
];
const TILE = ['#5e3a31', '#563530', '#643f35', '#52332d', '#5f4036', '#5a3830', '#563e38'];   // red-brown clay pantiles, weathered (darker and browner than they look: the golden light warms them; [osn-k] toned from the redder F set)
const ANTHRACITE = ['#3a3a3d', '#434246', '#343538'];                              // glazed anthracite tiles (post-war)
const SLATE = ['#454850', '#3f4249', '#50535a'];
const OSN_DRESS = { steps: .9, shrubs: .3, bins: .35, bench: .08, pots: .3, garden: .05, fence: .15, laundry: 0, dish: .06, hay: 0, bikes: .25, trough: 0 };

const COMMON = {
  windows: 'sash', shutters: .02, surrounds: .3, lintels: .2, quoins: .08, flowerBoxes: .06, genoise: 0, galleries: 0, stair: 0,
  woodpile: 0, sundial: 0, ivy: .05, solar: .04, leanTo: 0, garage: 0, porch: .12, frontPorch: 0, stone: '#c2ae86',
  roofColors: { tile: [...TILE, ...ANTHRACITE.slice(0, 2)], slate: SLATE }, dressing: OSN_DRESS, barn: { brick: 1 }, maxRiseM: 8.5, outlineRoof: true,
};

export const NORTH_GERMAN_PRESETS = {
  // the Altstadt's town houses: narrow plots, gable fronts and eaves fronts, shops below
  'ng-altstadt': {
    ...COMMON, archetypes: { village: 1, block: .2, cottage: 0, farmhouse: 0, chalet: 0, mazot: 0, shed: .2 },
    schemes: PLASTER, walls: { render: .7, brick: .2, ashlar: .1 }, plinth: .55, upper: { timber: .12 }, gable: {},
    roofs: { tile: .8, slate: .2 }, forms: { gable: .74, stepped: .1, halfHip: .08, hip: .08 }, pitch: 51, pitchJitter: 4, eaveM: .3, rakeM: .15,
    attached: true, shops: .75, blockShops: true, endShops: true, balconies: 0, blockBalconies: 0, dormers: .45, chimneys: .5,
    cornices: .45, surrounds: .45, age: [.4, 1], upkeep: [.6, .98], geoTrim: true,
  },
  // the Gründerzeit and inner-ring blocks
  'ng-gruenderzeit': {
    ...COMMON, archetypes: { block: 1, village: .4, cottage: 0, farmhouse: 0, chalet: 0, mazot: 0, shed: .2 },
    schemes: PLASTER, walls: { render: .6, brick: .4 }, plinth: .6, upper: {}, gable: {},
    roofs: { tile: .7, slate: .3 }, forms: { hip: .45, gable: .35, halfHip: .05, mansard: .15 }, pitch: 42, pitchJitter: 4, eaveM: .4, rakeM: .2,
    attached: true, shops: .3, blockShops: true, balconies: .2, blockBalconies: .2, dormers: .35, chimneys: .45, cornices: .85, lintels: .45,
    age: [.35, .9], upkeep: [.55, .95], geoTrim: true,
  },
  // villas and houses of the inner districts and the Westerberg
  'ng-villa': {
    ...COMMON, archetypes: { village: 1, cottage: .6, block: 0, farmhouse: 0, chalet: 0, mazot: 0, shed: .6 },
    schemes: PLASTER, walls: { render: .55, brick: .45 }, plinth: .6, upper: {}, gable: {},
    roofs: { tile: .75, slate: .25 }, forms: { hip: .45, gable: .4, halfHip: .15 }, pitch: 42, pitchJitter: 5, eaveM: .5, rakeM: .3,
    shops: 0, balconies: .15, dormers: .4, chimneys: .55, cornices: .3, frontEnd: .3, age: [.3, .9], upkeep: [.55, .95],
  },
  // the outer districts' brick houses (Schinkel, Haste, the lake's edge)
  'ng-suburb': {
    ...COMMON, archetypes: { cottage: 1, village: .5, block: 0, farmhouse: 0, chalet: 0, mazot: 0, shed: 1 },
    schemes: POSTWAR, walls: { brick: .6, render: .4 }, plinth: .3, upper: {}, gable: {},
    roofs: { tile: 1 }, roofColors: { tile: [...TILE, ...TILE, ...ANTHRACITE, '#5a4038'] },
    forms: { gable: .72, hip: .14, halfHip: .14 }, pitch: 42, pitchJitter: 6, eaveM: .45, rakeM: .3,
    shops: 0, balconies: .08, dormers: .3, chimneys: .5, cornices: 0, frontEnd: .35, porch: .2, garage: 0, solar: .12,
    age: [.2, .8], upkeep: [.55, .98], dressing: { ...OSN_DRESS, shrubs: .6, garden: .15, fence: .35 },
  },
  // post-war blocks (the 1950s–70s rebuilding and the outer estates): plaster, shallow pitched roofs
  'ng-postwar': {
    ...COMMON, archetypes: { block: 1, village: .3, cottage: 0, farmhouse: 0, chalet: 0, mazot: 0, shed: .3 },
    schemes: POSTWAR, walls: { render: .75, brick: .25 }, plinth: .25, upper: {}, gable: {},
    roofs: { tile: .9, flat: .1 }, roofColors: { tile: [...TILE, ...ANTHRACITE, ...ANTHRACITE] },
    forms: { gable: .8, hip: .2 }, pitch: 26, pitchJitter: 4, eaveM: .45, rakeM: .3, windows: 'french',
    shops: .25, blockShops: true, balconies: .45, blockBalconies: .45, dormers: 0, chimneys: .2, cornices: 0, surrounds: .1, lintels: 0,
    age: [.3, .8], upkeep: [.5, .9],
  },
  // department stores, offices, schools: big plain blocks, flat or low roofs
  'ng-commercial': {
    ...COMMON, archetypes: { block: 1, village: 0, cottage: 0, farmhouse: 0, chalet: 0, mazot: 0, shed: .3 },
    schemes: POSTWAR, walls: { render: .5, brick: .35, concrete: .15 }, plinth: .2, upper: {}, gable: {},
    roofs: { flat: .6, tile: .4 }, roofColors: { tile: [...TILE, ...ANTHRACITE] },
    forms: { hip: .6, gable: .4 }, pitch: 24, pitchJitter: 3, eaveM: .3, rakeM: .2, windows: 'french',
    shops: .35, blockShops: true, balconies: 0, blockBalconies: 0, dormers: 0, chimneys: 0, cornices: 0, surrounds: 0, lintels: 0,
    age: [.3, .7], upkeep: [.6, .95],
  },
  // halls: steel cladding, flat or very low roofs (Felix Schoeller, along the railway)
  'ng-industrial': {
    ...COMMON, archetypes: { block: 0, village: 0, cottage: 0, farmhouse: 0, chalet: 0, mazot: 0, shed: 1 },
    schemes: [{ wall: '#a8adb0', trim: '#4a5058', frame: '#c8cccf', accent: '#d0d3d4' }, { wall: '#c4c0b6', trim: '#3f4a55', frame: '#c8cccf', accent: '#d8d6d0' },
      { wall: '#8f9a9e', trim: '#3a4048', frame: '#c8cccf', accent: '#c9cccc' }],
    walls: { metal: 1 }, plinth: 0, upper: {}, gable: {}, roofs: { corrugated: 1 }, forms: { flat: 1 }, pitch: 8, pitchJitter: 2,
    eaveM: .3, rakeM: .2, shops: 0, balconies: 0, dormers: 0, chimneys: 0, cornices: 0, age: [.3, .9], upkeep: [.4, .9],
    dressing: { ...OSN_DRESS, shrubs: 0, pots: 0, bikes: 0 },
  },
};

// ---------------------------------------------------------------------------------------------- the classifier
const h01 = (k, n) => { const x = Math.sin(k * 12.9898 + n * 78.233 + 1101) * 43758.5453; return x - Math.floor(x); };
const pickW = (w, r) => { let t = 0; for (const v of Object.values(w)) t += v; let x = r * t; for (const [k, v] of Object.entries(w)) if ((x -= v) < 0) return k; return Object.keys(w)[0]; };
const pickA = (a, r) => a[Math.floor(r * a.length) % a.length];

/** Named colours of the map's building:colour / roof:colour tags, as the kit's palette has them. */
// ([osn-k] yellow, orange and coral muted toward Osnabrück's cream and soft ochre plaster: as tagged they read orange in the golden light)
const WALL_COLOURS = { white: '#f1eee6', yellow: '#ddd3b8', beige: '#e4d6b8', tan: '#d6c29e', wheat: '#e8d9b0', cream: '#efe6cf', orange: '#d3bc9a',
  coral: '#d4ab9c', red: '#8a5446', brown: '#82604a', gray: '#b9b8b2', grey: '#b9b8b2', silver: '#c4c6c4', black: '#4a4a4c', pink: '#e6c2b8', green: '#bccab0', blue: '#b8c6d0' };
// ([osn-k] the tagged reds toned to weathered red-brown tile; the Altstadt is mostly "red" in the map)
const ROOF_COLOURS = { red: '#6e3a2f', maroon: '#62352d', brown: '#5c4136', black: '#3a3a3e', grey: '#5a5d62', gray: '#5a5d62', silver: '#8a8d90',
  salmon: '#8a5444', white: '#c9c7c0', green: '#5a7a68' };
const colour = (v, table) => !v ? null : /^#[0-9a-f]{6}$/.test(v) ? v : table[v] || null;
const MATERIAL = { brick: 'brick', bricks: 'brick', plaster: 'render', stucco: 'render', sandstone: 'ashlar', stone: 'ashlar', limestone: 'ashlar',
  concrete: 'concrete', glass: 'glass', mirror: 'glass', metal: 'metal', metal_plates: 'metal', steel: 'metal', wood: 'boards', timber_framing: 'timber' };
const SHAPE = { gabled: 'gable', hipped: 'hip', 'half-hipped': 'halfHip', flat: 'flat', skillion: 'shed', pyramidal: 'hip', mansard: 'mansard',
  gambrel: 'mansard', saltbox: 'gable', double_saltbox: 'gable', quadruple_saltbox: 'hip', round_gabled: 'gable', many: null, dome: null };
const HOUSES = new Set(['house', 'detached', 'semidetached_house', 'bungalow', 'terrace']);
const FLATS = new Set(['apartments', 'residential', 'dormitory']);
const HALLS = new Set(['industrial', 'warehouse', 'manufacture', 'service', 'hangar', 'storage_tank', 'transformer_tower']);
const SHEDS = new Set(['garage', 'garages', 'shed', 'carport', 'hut', 'allotment_house', 'kiosk', 'roof']);
const BIG = new Set(['retail', 'commercial', 'office', 'school', 'university', 'college', 'hospital', 'public', 'civic', 'government', 'supermarket', 'sports_hall', 'kindergarten', 'hotel']);

/**
 * The style for one city: { cfg (the kit's config with the north-german styles), classify(b, e) } — classify gives a
 * map building its kit kind, style and overrides, or null to leave it to the city (towers, car parks, heroes).
 * `city`: the CityScene (data, D, landscape).
 */
export function northGerman(city, cfg) {
  const [lat, lon] = cfg.centre || [52.2775, 8.043];
  const proj = city.landscape?.decoded?.proj;
  const c = proj ? proj.toLocal(lat, lon) : { x: 0, z: 0 };
  const altM = cfg.altstadtM ?? 480, innerM = cfg.innerM ?? 1500;
  // the railway (halls along it): a 60 m grid of its points
  const rail = new Set();
  for (const r of city.data?.rails || []) if (r.path && city.D?.local) for (const [a, o] of r.path) { const p = city.D.local(a, o); rail.add(Math.floor(p.x / 60) * 100003 + Math.floor(p.z / 60)); }
  const nearRail = (x, z) => { const i = Math.floor(x / 60), j = Math.floor(z / 60); for (let a = -2; a <= 2; a++) for (let b = -2; b <= 2; b++) if (rail.has((i + a) * 100003 + j + b)) return true; return false; };
  const styles = Object.keys(NORTH_GERMAN_PRESETS).map((name) => ({ name, preset: name, ...(cfg.overrides?.[name] || {}) }));
  const out = { detailM: 150, dressingM: 60, detailReachM: 500, ...cfg, styles, first: true };
  const stats = {};

  function classify(b, e) {
    if (b.hero || b.hidden || b.kind === 12) return null;
    if (![0, 1, 2, 3, 7].includes(b.kind)) return null;   // towers (4, 5), car parks (8) and the rest: the city's own
    const T = b.tags || {}, bt = T.b || '', k = b.k;
    let area = 0; const P = e.pts; for (let i = 0; i < P.length; i++) { const [x0, z0] = P[i], [x1, z1] = P[(i + 1) % P.length]; area += x0 * z1 - x1 * z0; } area = Math.abs(area / 2);
    const rc = Math.hypot(e.x - c.x, e.z - c.z);
    const zone = rc < altM ? 'alt' : rc < innerM ? 'inner' : 'outer';
    const r = (n) => h01(k, n);
    const o = {};
    let style, kind = 'town';
    const res = FLATS.has(bt) || HOUSES.has(bt) || b.kind === 0 || b.kind === 1;
    // what kind of building, by type and size
    if (b.kind === 7 || bt === 'church' || bt === 'chapel') { kind = 'church'; style = 'ng-altstadt'; o.wall = r(1) < .6 ? 'ashlar' : 'brick'; o.roof = 'slate'; }
    else if (SHEDS.has(bt) || area < 28) { o.archetype = 'shed'; style = zone === 'outer' ? 'ng-suburb' : 'ng-postwar'; o.wall = r(1) < .6 ? 'brick' : 'render'; o.form = r(2) < .7 ? 'flat' : 'gable'; o.pitch = 18; }
    else if (zone !== 'alt' && (HALLS.has(bt) || b.kind === 3 || (!res && area > 900 && zone === 'outer' && (nearRail(e.x, e.z) || area > 2500)))) {
      style = 'ng-industrial'; o.archetype = 'works';
      if (r(1) < .35) { o.form = 'gable'; o.pitch = 7 + r(2) * 5; }
      if (r(3) < .2) { o.wall = 'brick'; o.scheme = { wall: pickA(BRICK, r(4)) }; }   // the old brick works halls
    } else if (zone === 'alt') {
      if (area > 1600 || (BIG.has(bt) && area > 700)) {
        style = 'ng-commercial'; o.archetype = 'block';
        if (r(1) < .45) { o.form = 'hip'; o.pitch = 30 + r(2) * 12; o.roof = 'tile'; } else o.form = 'flat';
      } else if (area > 340) {
        style = 'ng-altstadt'; o.archetype = 'block'; o.windows = 'sash'; o.pitch = 44 + r(2) * 8;
        o.form = pickW({ gable: .55, hip: .3, halfHip: .15 }, r(1));
      } else {
        style = 'ng-altstadt'; o.archetype = 'village';
        o.gableFront = r(1) < .5;
        if (r(2) < .12) { o.upper = 'timber'; o.gable = r(3) < .7 ? 'timber' : null; o.wall = 'render'; o.scheme = { wall: pickA(INFILL, r(7)) }; }   // Fachwerk (limewashed infill) over a plastered ground floor
      }
      if (!o.wall) o.wall = pickW({ render: .66, brick: .2, ashlar: .14 }, r(5));
      if (!T.lv && o.archetype !== 'block') o.floors = Math.max(3, Math.min(5, Math.round(b.h * .8 / 3.15)));
    } else if (zone === 'inner') {
      if (HOUSES.has(bt) || (b.kind === 1 && area < 260)) { style = 'ng-villa'; o.archetype = area < 120 ? 'cottage' : 'village'; }
      else if (area > 2000 || (BIG.has(bt) && area > 600)) { style = 'ng-commercial'; o.archetype = 'block'; o.form = r(1) < .55 ? 'flat' : 'hip'; o.pitch = 24 + r(2) * 8; }
      else if (area < 70) { style = 'ng-villa'; o.archetype = 'cottage'; }
      else {
        // Gründerzeit (two in three) or a post-war infill block
        if (r(1) < .68) {
          style = 'ng-gruenderzeit'; o.archetype = 'block'; o.windows = 'sash';
          o.form = pickW({ hip: .45, gable: .3, mansard: .2, halfHip: .05 }, r(2)); o.pitch = o.form === 'mansard' ? 20 : 38 + r(3) * 8;
          if (!T.lv) o.floors = Math.max(Math.round(b.h * .8 / 2.85), 3 + (r(4) < .45 ? 1 : 0) + (r(4) < .15 ? 1 : 0));
        } else { style = 'ng-postwar'; o.archetype = 'block'; o.form = r(2) < .8 ? 'gable' : 'hip'; o.pitch = 24 + r(3) * 8; }
      }
      if (!o.wall && style === 'ng-gruenderzeit') o.wall = r(5) < .4 ? 'brick' : 'render';
    } else {
      if (HOUSES.has(bt) || (b.kind === 1) || (area < 200 && !BIG.has(bt))) {
        style = 'ng-suburb'; o.archetype = area < 75 ? 'cottage' : r(1) < .55 ? 'cottage' : 'village';
        if (!T.lv) o.floors = area < 75 ? 1 : r(2) < .3 ? 1 : 2;
      } else if (BIG.has(bt) || area > 1500) { style = 'ng-commercial'; o.archetype = 'block'; o.form = r(1) < .6 ? 'flat' : 'gable'; o.pitch = 18 + r(2) * 8; }
      else {
        style = 'ng-postwar'; o.archetype = 'block'; o.form = r(2) < .78 ? 'gable' : r(2) < .92 ? 'hip' : 'flat'; o.pitch = 22 + r(3) * 8;
        if (!T.lv) o.floors = 3 + (r(4) < .4 ? 1 : 0);
      }
      if (!o.wall && style === 'ng-suburb') o.wall = r(5) < .62 ? 'brick' : 'render';
    }
    if (!o.wall) o.wall = pickW(NORTH_GERMAN_PRESETS[style].walls, r(5));
    // brick takes a brick colour (the schemes are plaster colours)
    if (o.wall === 'brick' && !o.scheme) o.scheme = { wall: pickA(BRICK, r(6)) };
    // the map's own tags
    if (T.lv >= 1 && T.lv < 30) o.floors = Math.round(T.lv);
    const shape = SHAPE[T.rs];
    if (shape && o.archetype !== 'works') { o.form = shape; if (shape === 'gable' && o.pitch && o.pitch < 30 && style !== 'ng-postwar' && style !== 'ng-commercial') o.pitch = 42; }
    else if (shape === 'flat') o.form = 'flat';
    if (o.form === 'flat' && o.roof && o.roof !== 'flat') o.roof = undefined;
    let mat = MATERIAL[T.mat];
    // [osn-k] (buildingKit.stoneGlassM, Osnabrück 150) the glass the map tags in the Altstadt's core is building:part glass at
    // building:min_level 1 — the glazed atrium and link roofs inside the heritage blocks behind the Markt (OSM ways
    // 841963203/207, parts of the listed block 841892860) — which the city data, having no min_level, drew from the
    // ground up as a blue glass wall on the street beside St. Marien. Drawn as the Altstadt's own walls instead
    if (mat === 'glass' && rc < (cfg.stoneGlassM ?? 0)) mat = null;   // (the wall the district gave it: plaster, brick or sandstone)
    if (mat === 'timber') { o.upper = 'timber'; o.wall = 'render'; o.scheme = { wall: pickA(INFILL, r(7)) }; }
    else if (mat) { o.wall = mat; if (mat === 'brick') o.scheme = { wall: pickA(BRICK, r(6)) }; else if (o.scheme && mat !== 'brick') delete o.scheme.wall; }
    const wc = colour(T.bc, WALL_COLOURS);
    if (wc) o.scheme = { ...(o.scheme || {}), wall: wc };
    const rcol = colour(T.rc, ROOF_COLOURS);
    if (rcol) o.roofColor = rcol;
    if (T.rm === 'roof_tiles') o.roof = 'tile'; else if (T.rm === 'metal' || T.rm === 'copper') o.roof = 'seam';
    if (T.rm === 'copper' && !o.roofColor) o.roofColor = '#5f9a86';   // [osn pass 2] verdigris, as the Altstadt's real copper roofs (the trim sheet's copper cell takes it)
    stats[style] = (stats[style] || 0) + 1;
    return { kind, style, over: o };
  }
  return { cfg: out, classify, stats };
}
