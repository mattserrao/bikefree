// What the weather is like where a map is, for what its people wear. [people v2, 19 Dec 2026] (owner: "Clothes by region and weather", on every map)
// Read off the scene's own `region` line: a name for local dress (wardrobe.js LOCAL) and a spring-to-summer day's warmth at sea level; 6 degrees are taken off for every kilometre up,
// person by person, so a pass is dressed for and the valley under it isn't. A scene may say otherwise: "people": { "region": "andes", "tempC": 12 }.
const PLACES = [
  [/tokyo/i, 'japan', 15], [/japan/i, 'japan', 17], [/taiwan/i, '', 27], [/nordland/i, 'norway', 1], [/norway/i, 'norway', 14], [/isle of man/i, 'britain', 14], [/germany/i, '', 13],
  [/switzerland|austria|alps|tyrol|dolomites|isère/i, 'alps', 24], [/france/i, 'france', 23], [/italy/i, 'italy', 25], [/spain/i, 'spain', 25], [/greece/i, 'greece', 27],
  [/bolivia|peru/i, 'andes', 32], [/colombia/i, 'colombia', 30], [/tierra del fuego/i, '', 8], [/chile|argentina/i, '', 13], [/new zealand/i, '', 17], [/australia/i, 'australia', 25], [/south africa/i, 'africa', 24], [/morocco/i, 'maghreb', 30],
  [/hawaii/i, '', 29], [/glacier/i, '', 24], [/sierra/i, '', 27], [/coast/i, '', 17], [/pittsburgh/i, '', 15],
];
export function climateOf(scene = {}, wet = 0) {
  const p = scene.people || {}, hit = PLACES.find(([re]) => re.test(scene.region || '')) || [null, '', scene.season === 'fall' ? 13 : 18], snow = scene.weather?.presets?.includes('snow');
  return { region: p.region ?? hit[1], tempC: p.tempC ?? (snow ? Math.min(hit[2], 1) : hit[2] - (scene.season === 'fall' ? 5 : 0)), wet };
}
