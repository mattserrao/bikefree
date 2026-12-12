// Toolbox: the map profile — the rules a free-ride road-graph map is drawn by, as data instead of a list of map ids
// (user, 24 Nov 2026: "update all maps to the same rules … when conflicts arise, CNY and SKAN should win and be
// defaults"; review in the bikefree Project doc claude/building-blocks-review.md).
//
// A graph map's JSON may carry "profile": a preset name ("upstate" | "city") or an object
// { "preset": "city", …overrides }. With no profile a map gets the defaults, which are CNY's and SKAN's.
//
//   light      'golden-upstate'  a fixed low sun (GOLDEN_UPSTATE) with its shadows baked round the rider
//              'free'            the rider's own time-of-day setting, live sun (PGH)
//   roads      'worn'            upstate winter-worn asphalt and worn paint, trail banks, road-end trims, spill aprons
//              'city'            clean city asphalt and fresh paint
//   ground     'upstate'         the ground shader's upstate grass and early-fall crops (NYGRASS)
//              'desert'          red-rock country: sand on the flats, sandstone on the slopes, strata bands by height
//              'plain'
//   life       'cyclists'        other cyclists and walkers, no cars (graph-life.js)
//              'none'
//   dressing   'country'         homesteads, farmland, animals; sparse yard trees; parked cars only by shops; country cars
//              'city'            denser yard and street trees, car parks, city cars
//   season     'early-fall' | 'summer'   the tree kit's colour
//   clouds     the sky dome's cloud cover (0–1)
//   verge      the mown verge's colour
//   buildingStyles   the building kit's styles for the map's homes (toolbox/structures/buildings/presets.js)
//   softCover        the land covers' edges only wander (a soft ragged line), no scatter of grains — read as a blocky
//                    stipple (NYC's review; on every map since the 25 Nov fix pass, CNY's meadow/forest edges)
//   hideInWater      hide map footprints standing past the drawn shore (SKAN's lakefront)
//   classifyHomes    'town-core': houses within townCore.r of townCore's centre are a share (townCore.share) village
//                    houses, heights capped at maxBuildingM; falseFronts: commercial blocks get Western false fronts
//   kit        'breton' ([cdb polish, 11 Dec], Côte des Brumes): the Breton set in place of the upstate kit — the bocage's
//              hedge banks and dry-stone walls (in the default look too) and no board or wire fences, post lanterns not
//              cobra heads, gravel cours with no mailboxes, parked cars or American yard props, granite sheds, round
//              bales; the lawn blades off the moor, the grass a drier green (graph-city.js, homesteads.js, graph-world.js)
//   classifyHomes    'by-neighbours': a house with a barn near is a farmhouse, one in a dozen a village house, and
//                    the village cores' shops become storefront rows (SKAN's data has every house as kind 1)
const PITTSBURGH_STYLES = [{ preset: 'pittsburgh-rowhouse', kinds: ['rowhouse'] }, { preset: 'pittsburgh-frame', kinds: ['house', 'barn', 'shed'] }];
export const PROFILE_PRESETS = {
  upstate: { light: 'golden-upstate', roads: 'worn', ground: 'upstate', life: 'cyclists', dressing: 'country', season: 'early-fall', clouds: 0.5, verge: '#78974a',
    buildingStyles: [{ preset: 'cny-suburban', kinds: ['house', 'rowhouse'] }], hideInWater: false, classifyHomes: null, softCover: true },
  // (Out West, 26 Nov 2026: red-rock desert round Kanab — golden hour baked, desert ground by slope and strata, dry
  // shrubland cover, cottonwoods by the washes, pinyon and juniper on the benches)
  desert: { light: 'golden-upstate', roads: 'worn', ground: 'desert', life: 'cyclists', dressing: 'country', season: 'early-fall', clouds: 0.35, verge: '#a99a6a',
    buildingStyles: [{ preset: 'kanab-pueblo', kinds: ['house', 'village-house'], share: .5 }, { preset: 'kanab-adobe-ranch', kinds: ['barn', 'shed'], share: .2 },
      { preset: 'kanab-pioneer', kinds: ['village-house'] }, { preset: 'kanab-barn', kinds: ['barn', 'shed', 'farmhouse-ny'] },
      { preset: 'kanab-western', kinds: ['house', 'rowhouse'] }], hideInWater: false, softCover: true, puebloShops: .3,
    // Kanab's old town (user, 26 Nov): a third of its houses the pioneer type; two storeys at most unless named; false fronts
    farTerrain: true, classifyHomes: 'town-core', townCore: { lat: 37.0475, lon: -112.5266, r: 650, share: .35 }, maxBuildingM: 10.5, falseFronts: true,
    // ([ride test 29 Nov] "fewer leafy trees": the town's and the fields' broadleaves mostly juniper and pinyon now)
    // ([11 Dec, map review] no broadleaf crowns out on the dry benches: the hedgerows' and the pastures' cottonwoods are pinyon —
    //  the cottonwoods keep to the washes (wet, riparian) and the town's yards and streets)
    treeMix: { woods: [['juniper', 60], ['pinyon', 40]], wet: [['cottonwood', 1]], hedge: [['juniper', 85], ['pinyon', 15]],
      // (town, user 26 Nov: cottonwood, Arizona ash, Russian olive, juniper; plants plan 27 Nov: Siberian elm, poplars)
      yard: [['cottonwood', 12], ['aash', 8], ['rolive', 12], ['selm', 6], ['juniper', 40], ['pinyon', 22]], street: [['cottonwood', 25], ['aash', 25], ['selm', 15], ['rolive', 15], ['juniper', 20]],
      pasture: [['juniper', 80], ['pinyon', 20]],
      orn: [['rolive', 30], ['juniper', 30], ['poplar', 30], ['pinyon', 10]], arbor: [['poplar', 1]], osm: [['cottonwood', 50], ['aash', 50]],
      // [plants phase 4] the desert's communities (graph-city.js DESERT_COMMUNITIES): the creek's thicket, the upper
      // benches with oak and mahogany, the plateau's ponderosa, and the dead
      riparian: [['cottonwood', 30], ['tamarisk', 45], ['cwillow', 25]], upper: [['pinyon', 45], ['juniper', 35], ['gambel', 8], ['mahogany', 12]],
      ponderosa: [['ponderosa', 70], ['gambel', 20], ['pinyon', 10]], dead: [['deadpj', 1]] },
    // the desert's fall golden hour: a lower, redder sun, warm dust in the air, red light bounced up off the rock
    wind: [.75, .66], windK: 1.25,   // (the afternoon wind up the desert from the south-west)
    // [evidence 27 Nov] a clear sky with the sun 11° up gives level ground about 1.5–2× as much direct light as sky light
    // (clear-sky irradiance: ~600 W/m² beam × sin 11° ≈ 115 against ~60 diffuse); it had 0.7×, so the sky's blue
    // outweighed the sun on the flats and the near sand went mauve (matched shots: land hue 30–41° toward magenta)
    sun: { elev: 11, az: 248, sky: '#93abd2', fog: '#e2c3a0', hemiSky: '#ffd6aa', hemiGround: '#9a5a3a', sun: '#ffb36a', sunI: 5.0, hemiI: .8, exposure: .98 } },
  // ([ride test 29 Nov] "Reduce cars in PGH by 75%": carShare — the share of parked cars kept on streets, lots and drives)
  city: { light: 'free', roads: 'city', ground: 'plain', life: 'none', dressing: 'city', season: 'summer', clouds: 0.35, verge: '#7b8556', carShare: .25,
    buildingStyles: PITTSBURGH_STYLES, hideInWater: false, classifyHomes: null, softCover: true },
};
const DEFAULT_PROFILE = 'upstate';
export { PITTSBURGH_STYLES };

/** The resolved profile of a graph map's JSON (always a full object; unknown keys are kept for new kits). */
export function mapProfile(json) {
  const p = json?.profile;
  const spec = typeof p === 'string' ? { preset: p } : p || {};
  const base = PROFILE_PRESETS[spec.preset || DEFAULT_PROFILE];
  if (!base) throw new Error(`map profile: unknown preset "${spec.preset}"`);
  const { preset, ...over } = spec;
  return { preset: preset || DEFAULT_PROFILE, ...base, ...over };
}
