// The prebuilt tours ([home, 14 Dec 2026], owner's choice: "Vuelta al Valle (now the Cali Classic), Alpine tour, West Coast tour, Upstate NY: CNY +
// SKAN"; the Alpine tour's second stage a summit finish — "Make short summit finish route" — and other CNY / SKAN routes).
// Each stage: a route item (js/app/routes-menu.js ids) and, optionally, where on it the stage starts (ridden forward to its
// end). Les 21 Virages is the Alpe's own route from Le Bourg-d'Oisans: the same scene, polished as the Tour stage was.
// [brumes tours, 14 Dec 2026] (owner: "more tours from Côte des Brumes. Several smaller ones for a few of the biomes, and one
// grand, long and challenging one") four short tours, one per biome, and the Grand Tour des Brumes through every biome, all on
// the map's own routes (js/app/routes-menu.js: builtin-graph-<preset id>). Each tour card shows one of its stages' pictures
// (`image`); the Tours tab groups them by `region`.
const LV = (preset, name, sub, laps) => ({ item: `builtin-graph-${preset}`, name, ...(sub ? { sub } : {}), ...(laps > 1 ? { laps } : {}) });   // ([1.0.2] laps: a short circuit ridden more than once)
const LV_IMG = (preset) => `routes/places/longvalley/${preset}.webp`;
export const REGIONS = ['Côte des Brumes', 'Italy', 'Colombia', 'Peru and Bolivia', 'Spain', 'Japan', 'Greece', 'New Zealand', 'Norway', 'Switzerland and Austria', 'South Africa', 'Australia', 'Patagonia', 'Morocco', 'Canary Islands', 'Vietnam', 'Iceland', 'Kenya and Rwanda', 'Brazil', 'Britain', 'World Classics', 'France', 'United States'];
export const TOURS = [
  { id: 'tour-kerbrume', name: 'Tour de Kerbrume', where: 'Côte des Brumes · the cobbles', region: 'Côte des Brumes', image: LV_IMG('lv-kerbrume-classic'), field: { size: 25, mode: 'teams' },
    stages: [LV('lv-kerbrume-circuit', 'Circuit de Kerbrume', 'Three laps of the cobbled circuit', 3), LV('lv-kerbrume-sprint', 'Sprint de Kerbrume'), LV('lv-kerbrume-classic', 'Classique de Kerbrume', 'The cobbled classic')] },
  { id: 'tour-pic', name: 'Tour du Pic', where: 'Côte des Brumes · the mountain', region: 'Côte des Brumes', image: LV_IMG('lv-pic'), field: { size: 20, mode: 'teams' },
    stages: [LV('lv-pic-haute', 'Haute Route'), LV('lv-pic', 'Ascension du Pic', 'A summit finish in the snow')] },
  { id: 'tour-braise', name: "Tour de l'Île de Braise", where: 'Côte des Brumes · the volcano island', region: 'Côte des Brumes', image: LV_IMG('lv-tour-braise'), field: { size: 20, mode: 'teams' },
    stages: [LV('lv-boucle-braise', 'Boucle de Braise', 'Three laps of the island', 3), LV('lv-tour-braise', 'Tour de Braise'), LV('lv-montee-cratere', 'Montée du Cratère', 'Up to the crater')] },
  { id: 'tour-dunes', name: 'Tour des Dunes', where: 'Côte des Brumes · the desert', region: 'Côte des Brumes', image: LV_IMG('lv-traversee-dunes'), field: { size: 20, mode: 'teams' },
    stages: [LV('lv-circuit-oasis', "Circuit de l'Oasis", 'Three laps round the oasis', 3), LV('lv-traversee-dunes', 'Traversée des Dunes'), LV('lv-montee-oasis', "Montée de l'Oasis", 'A hilltop finish by the ruins')] },
  { id: 'grand-tour-brumes', name: 'Grand Tour des Brumes', where: 'Côte des Brumes · every biome', region: 'Côte des Brumes', image: LV_IMG('lv-loop'), grand: true, field: { size: 30, mode: 'teams' },
    stages: [LV('lv-headland', 'Tours du Cap', 'Prologue: two laps of the headland', 2), LV('lv-traversee-dunes', 'Traversée des Dunes'), LV('lv-kerbrume-classic', 'Classique de Kerbrume', 'The cobbles'),
      LV('lv-valley', 'Boucle de la Vallée'), LV('lv-montee-cratere', 'Montée du Cratère', 'A short volcano summit finish'), LV('lv-wall-sky', 'Le Mur et le Ciel'),
      LV('lv-loop', 'Tour des Brumes', 'The queen stage'), LV('lv-pic', 'Ascension du Pic', 'The summit finale')] },
  // [italy, 15 Dec] (owner: "A new tour should be built from them"; the order and the name the owner's answers) sea, dust, lake, rock
  { id: 'corsa-quattro-terre', name: 'Corsa delle Quattro Terre', where: 'Italy · sea, dust, lake and rock', region: 'Italy', image: 'routes/places/siena.webp', field: { size: 25, mode: 'teams' },
    stages: [{ item: 'builtin-park-amalfi', name: 'Amalfi Coast', sub: 'Along the cliffs above the sea, then up to Ravello' }, { item: 'builtin-park-siena', name: 'Siena', sub: 'White roads to the Campo' },
      { item: 'builtin-park-ghisallo', name: 'Ghisallo', sub: 'Lake Como, then up through the chestnuts' }, { item: 'builtin-park-trecime', name: 'Tre Cime', sub: 'The summit finale in the Dolomites' }] },
  { id: 'vuelta-al-valle', name: 'Cali Classic', where: 'Colombia · the two climbs above Cali', region: 'Colombia', image: 'routes/places/picodeaguila.webp', field: { size: 20, mode: 'teams' },
    stages: [{ item: 'builtin-park-km18', name: 'KM18' }, { item: 'builtin-park-picodeaguila', name: 'Pico de Águila' }] },
  // [colombia 2, 17 Dec] owner: "Change V al Valley to 'Cali Classic'" (its id stays: tours in progress and the jerseys won hang on it); the palms, the canyon, the cloud, the sea
  { id: 'vuelta-condores', name: 'Vuelta de los Cóndores', where: 'Colombia · wax palms, the Chicamocha canyon, the Alto de Letras and the walls of Cartagena', region: 'Colombia', image: 'routes/places/cocora.webp', field: { size: 30, mode: 'teams' },
    stages: [{ item: 'builtin-park-cocora', name: 'Valle de Cocora', sub: 'Short and green: up to the wax palms' }, { item: 'builtin-park-chicamocha', name: 'Chicamocha', sub: 'Out of the canyon, then over the plateau' },
      { item: 'builtin-park-letras', name: 'Alto de Letras', sub: 'The queen stage: 39 km up, through the clouds' }, { item: 'builtin-park-cartagena', name: 'Cartagena', sub: 'Flat, and a sprint behind the clock tower at sunset' }] },
  // [peru-bolivia, 15 Dec] (owner: the four new regions' first; the third stage the Death Road's whole climb, the last out and back)
  // the valley, the citadel, the Yungas ledge, the salt
  { id: 'vuelta-altiplano', name: 'Vuelta al Altiplano', where: 'Peru and Bolivia · valley, citadel, ledge and salt', region: 'Peru and Bolivia', image: 'routes/places/uyuni.webp', field: { size: 25, mode: 'teams' },
    stages: [{ item: 'builtin-park-vallesagrado', name: 'Valle Sagrado', sub: 'Up the river to the terraces of Ollantaytambo' }, { item: 'builtin-park-machupicchu', name: 'Machu Picchu', sub: 'Hairpins through the cloud to the citadel’s gate' },
      { item: 'builtin-park-deathroad', name: 'Death Road', sub: 'The queen stage: 1,800 m up a one-lane ledge' }, { item: 'builtin-park-uyuni', name: 'Salar de Uyuni', sub: 'Out across the salt, home over the mirror' }] },
  // [spain, 16 Dec] (owner: Sa Calobra the climb only, the Angliru true to life, Madrid four laps of a golden evening)
  // the knot, the inferno, the city
  { id: 'vuelta-cuatro-vientos', name: 'Vuelta de los Cuatro Vientos', where: 'Spain · rock, inferno and the capital', region: 'Spain', image: 'routes/places/sacalobra.webp', field: { size: 30, mode: 'teams' },
    stages: [{ item: 'builtin-park-sacalobra', name: 'Sa Calobra', sub: 'From the cove, through the knot, to the pass' },
      { item: 'builtin-park-angliru', name: 'Angliru', sub: 'The queen stage: ramps of 23.5 %' }, { item: 'builtin-park-madrid', name: 'Madrid', laps: 4, sub: 'Four laps of the capital for the sprinters' }] },
  // [japan, 16 Dec] (owner: all cherry blossom; Fuji the full climb; Tokyo the Palace and Ginza at dusk, four laps)
  // the sea, the old capital, the mountain, the city at dusk
  { id: 'kaze-tour', name: 'Kaze Tour', where: 'Japan · bridges, temples, the mountain and the city at dusk', region: 'Japan', image: 'routes/places/tokyo.webp', field: { size: 30, mode: 'teams' },
    stages: [{ item: 'builtin-park-shimanami', name: 'Shimanami Kaidō', sub: 'Over the straits to Imabari Castle' }, { item: 'builtin-park-kyoto', name: 'Kyoto', sub: 'Temple to temple, then through the bamboo' },
      { item: 'builtin-park-fuji', name: 'Mount Fuji', sub: 'The queen stage: 1,375 m up to the Fifth Station' }, { item: 'builtin-park-tokyo', name: 'Tokyo', laps: 4, sub: 'Four laps at dusk for the sprinters' }] },
  // [greece, 16 Dec] (owner: a mood for each; Meteora two laps; Athens the whole marathon road)
  // the island, the rocks, the mountain, the messenger's road
  { id: 'tour-of-the-gods', name: 'Tour of the Gods', where: 'Greece · caldera, monasteries, the gods’ mountain and the road from Marathon', region: 'Greece', image: 'routes/places/santorini.webp', field: { size: 30, mode: 'teams' },
    stages: [{ item: 'builtin-park-santorini', name: 'Santorini', sub: 'Up the caldera wall, then the rim to Oia at sunset' }, { item: 'builtin-park-meteora', name: 'Meteora', laps: 2, sub: 'Two laps under the monasteries' },
      { item: 'builtin-park-olympus', name: 'Mount Olympus', sub: 'The queen stage: 1,200 m of climbing to the palace of the gods' }, { item: 'builtin-park-athens', name: 'Athens', sub: 'Forty-two kilometres to the marble stadium' }] },
  // [new zealand, 16 Dec] (owner: through Homer Tunnel to its far end)
  // the mountain, the tussock, the tunnel
  { id: 'tour-long-white-cloud', name: 'Tour of the Long White Cloud', where: 'New Zealand · glacier lakes, tussock and rainforest', region: 'New Zealand', image: 'routes/places/aoraki.webp', field: { size: 30, mode: 'teams' },
    stages: [{ item: 'builtin-park-aoraki', name: 'Aoraki / Mount Cook', sub: 'Up the Tasman valley to the foot of the mountain' }, { item: 'builtin-park-crownrange', name: 'Crown Range', sub: 'The Zig Zag, the terrace and a last wall at 11 %' },
      { item: 'builtin-park-milford', name: 'Milford Road', sub: 'The queen stage: from the fiord up through Homer Tunnel' }] },
  // [norway, 17 Dec] (owner: Lofoten "moonlit and easy to read")
  // the sea, the ladder, the summit, the night
  { id: 'tour-of-the-fjords', name: 'Tour of the Fjords', where: 'Norway · a storm road, the trolls’ ladder, a snow summit and the northern lights', region: 'Norway', image: 'routes/places/trollstigen.webp', field: { size: 30, mode: 'teams' },
    stages: [{ item: 'builtin-park-atlantic', name: 'The Atlantic Road', sub: 'Skerry to skerry in a gale' }, { item: 'builtin-park-trollstigen', name: 'Trollstigen', sub: 'Eleven hairpins round a waterfall' },
      { item: 'builtin-park-dalsnibba', name: 'Dalsnibba', sub: 'The queen stage: 1,460 m up from the fjord' }, { item: 'builtin-park-lofoten', name: 'Lofoten', sub: 'Into Reine under the northern lights' }] },
  // [alps, 17 Dec] (owner: the Grossglockner in early summer, between snow walls)
  // the setts, the source, the high road, the lake
  { id: 'tour-high-passes', name: 'Tour of the High Passes', where: 'Switzerland and Austria · three great passes and a vineyard evening by the lake', region: 'Switzerland and Austria', image: 'routes/places/glockner.webp', field: { size: 30, mode: 'teams' },
    stages: [{ item: 'builtin-park-tremola', name: 'Tremola', sub: 'Granite setts to the Gotthard' }, { item: 'builtin-park-furka', name: 'Furka Pass', sub: 'Past the glacier to 2,429 m' },
      { item: 'builtin-park-glockner', name: 'Grossglockner', sub: 'The queen stage: 1,700 m up, between walls of snow' }, { item: 'builtin-park-lavaux', name: 'Lavaux', sub: 'A fast run along Lake Geneva to Ouchy' }] },
  // [south africa, 17 Dec] the cape, the gravel mountain, the sunset
  { id: 'tour-cape', name: 'Cape Tour', where: 'South Africa · the end of the Peninsula, a gravel mountain and the Atlantic at sunset', region: 'South Africa', image: 'routes/places/chapmans.webp', field: { size: 30, mode: 'teams' },
    stages: [{ item: 'builtin-park-capepoint', name: 'Cape Point', sub: 'Penguins, fynbos and a wind from the south-east' },
      { item: 'builtin-park-swartberg', name: 'Swartberg Pass', sub: 'The mountain stage: gravel to 1,583 m' }, { item: 'builtin-park-chapmans', name: 'Chapman’s Peak', sub: 'Over the sea at sunset to a sprint at Green Point' }] },
  // [australia, 17 Dec] the cliffs, the outback, the High Country, the harbour
  { id: 'tour-southern-cross', name: 'Southern Cross Tour', where: 'Australia · the Southern Ocean, the outback at sunset, the High Country and Sydney at blue hour', region: 'Australia', image: 'routes/places/sydney.webp', field: { size: 30, mode: 'teams' },
    stages: [{ item: 'builtin-park-apostles', name: 'Twelve Apostles', sub: 'Cliff tops and a stormy swell' }, { item: 'builtin-park-silverton', name: 'Silverton & Mundi Mundi', sub: 'One red road into the sunset' },
      { item: 'builtin-park-falls', name: 'Falls Creek', sub: 'The mountain stage: out of the fog to 1,531 m' }, { item: 'builtin-park-sydney', name: 'Sydney', sub: 'Twice over the Harbour Bridge to the Opera House' }] },
  // [patagonia, 18 Dec] three days south
  { id: 'tour-fin-del-mundo', name: 'Vuelta al Fin del Mundo', where: 'Patagonia · the Castle, the Towers of Paine and Fitz Roy at sunrise', region: 'Patagonia', image: 'routes/places/paine.webp', field: { size: 30, mode: 'teams' },
    stages: [{ item: 'builtin-park-castillo', name: 'Cerro Castillo', sub: 'The mountain stage: the Devil’s Slope in red lenga' }, { item: 'builtin-park-paine', name: 'Torres del Paine', sub: 'Wind, guanacos and three blue lakes' },
      { item: 'builtin-park-chalten', name: 'Fitz Roy', sub: 'Straight at the granite as the sun comes up' }] },
  // [morocco, 17 Dec] the dunes, the gorge, the pass, the red walls
  // [new regions, 22 Dec 2026]
  { id: 'tour-dragon', name: 'Dragon Tour', where: 'Vietnam · rice fields, the Ocean Cloud pass, the deepest gorge and Hanoi at dusk', region: 'Vietnam', image: 'routes/places/mapileng.webp', field: { size: 30, mode: 'teams' },
    stages: [{ item: 'builtin-park-ninhbinh', name: 'Ninh Bình', sub: 'Between limestone towers, then up to a stone dragon' }, { item: 'builtin-park-haivan', name: 'Hải Vân Pass', sub: 'Over the pass of the ocean clouds' }, { item: 'builtin-park-mapileng', name: 'Mã Pí Lèng', sub: 'The queen stage: the ledge over the gorge' }, { item: 'builtin-park-hanoi', name: 'Hanoi', sub: 'A fast lap of West Lake as the lights come on' }] },
  { id: 'tour-ice-ash', name: 'Tour of Ice and Ash', where: 'Iceland · waterfalls, black sand and icebergs', region: 'Iceland', image: 'routes/places/vik.webp', field: { size: 25, mode: 'teams' },
    stages: [{ item: 'builtin-park-vik', name: 'Vík', sub: 'From Skógafoss to the sea stacks, in the wind' }, { item: 'builtin-park-dynjandi', name: 'Dynjandi', sub: 'Over the empty heath to the hundred-metre fall' }, { item: 'builtin-park-jokulsarlon', name: 'Jökulsárlón', sub: 'Flat and cold, to a finish among icebergs' }] },
  { id: 'tour-rift', name: 'Rift Valley Tour', where: 'Kenya and Rwanda · dirt among zebra, a 1,200 m wall, and the Kigali cobbles', region: 'Kenya and Rwanda', image: 'routes/places/hellsgate.webp', field: { size: 30, mode: 'teams' },
    stages: [{ item: 'builtin-park-hellsgate', name: 'Hell’s Gate', sub: 'Gravel, and a hard climb to the rim' }, { item: 'builtin-park-iten', name: 'Iten', sub: 'The queen stage: out of the Rift to the home of champions' }, { item: 'builtin-park-kigali', name: 'Kigali', sub: 'The Worlds circuit and the cobbles of Kimihurura' }] },
  { id: 'tour-americas', name: 'Tour of the Americas', where: 'Arizona, California and Brazil · desert, redwoods, Rio and the Serra', region: 'Brazil', image: 'routes/places/rastro.webp', field: { size: 30, mode: 'teams' },
    stages: [{ item: 'builtin-park-lemmon', name: 'Mount Lemmon', sub: 'From cactus to fir forest' }, { item: 'builtin-park-giants', name: 'Avenue of the Giants', sub: 'Fast and flat, under the tallest trees' }, { item: 'builtin-park-rio', name: 'Rio de Janeiro', sub: 'Copacabana, then the wall to the Chinese pavilion' }, { item: 'builtin-park-rastro', name: 'Serra do Rio do Rastro', sub: 'The queen stage, last: the folded wall' }] },
  { id: 'tour-isles', name: 'Tour of the Isles', where: 'The Isle of Man and Britain · the Mountain, the Lakes, the Highlands and London', region: 'Britain', image: 'routes/places/bealach.webp', field: { size: 30, mode: 'teams' },
    stages: [{ item: 'builtin-park-snaefell', name: 'Snaefell Mountain', sub: 'Over the mountain from Ramsey, then down to Douglas' }, { item: 'builtin-park-hardknott', name: 'Hardknott', sub: 'The steepest road in England' }, { item: 'builtin-park-bealach', name: 'Bealach na Bà', sub: 'The queen stage: the pass of the cattle' }, { item: 'builtin-park-london', name: 'London', sub: 'A sprint in front of the Palace' }] },
  // [new regions, 22 Dec 2026] three stages on two islands, all of it lava
  { id: 'tour-fire-islands', name: 'Tour of the Fire Islands', where: 'Lanzarote and Tenerife · a lava sea, the Masca ravine and the crater of Teide', region: 'Canary Islands', image: 'routes/places/teide.webp', field: { size: 30, mode: 'teams' },
    stages: [{ item: 'builtin-park-timanfaya', name: 'Lanzarote', sub: 'Wine pits, red craters and a lava tunnel, to a burning mountain at night' }, { item: 'builtin-park-masca', name: 'Masca', sub: 'Down the wall, up the other side, and on to the sea' },
      { item: 'builtin-park-teide', name: 'Teide', sub: 'The queen stage: through the pines and across the crater' }] },
  { id: 'tour-atlas', name: 'Tour de l’Atlas', where: 'Morocco · the dunes of Erg Chebbi, the Dadès Gorge, the High Atlas and the walls of Marrakech', region: 'Morocco', image: 'routes/places/dades.webp', field: { size: 30, mode: 'teams' },
    stages: [{ item: 'builtin-park-merzouga', name: 'Merzouga', sub: 'Flat and windy over the gravel to the dunes' }, { item: 'builtin-park-dades', name: 'Dadès Gorge', sub: 'A thousand kasbahs, then the hairpins' },
      { item: 'builtin-park-tichka', name: 'Tizi n’Tichka', sub: 'The mountain stage: over the High Atlas at 2,205 m' }, { item: 'builtin-park-marrakech', name: 'Marrakech', sub: 'Two laps of the red walls at sunset' }] },
  // [iconic, 17 Dec] (owner: "own places plus one tour") four of the world's great climbs, east about: the Irish Sea, the Alps, Taiwan, the Pacific
  { id: 'tour-world-classics', name: 'Tour of the World Classics', where: 'The Isle of Man, the Stelvio, Taiwan and Maui · four roads every cyclist knows by name', region: 'World Classics', image: 'routes/places/stelvio.webp', field: { size: 30, mode: 'teams' },
    stages: [{ item: 'builtin-park-snaefell', name: 'Snaefell Mountain', sub: 'Over the mountain from Ramsey, and a very fast run down to Douglas' }, { item: 'builtin-park-stelvio', name: 'Stelvio', sub: 'The queen stage: 1,840 m up, forty-eight hairpins' },
      { item: 'builtin-park-wuling', name: 'Wuling Pass', sub: 'Short, steep and very high, out of the trees and over the clouds' }, { item: 'builtin-park-haleakala', name: 'Haleakalā', sub: 'The last climb, to the sunrise at 10,000 feet' }] },
  // [circuits, 28 Dec 2026] (owner: "The closed circuit tracks should become their own tour too") only closed tracks, a stage more with each circuit that is accepted: a warm evening, an autumn wood, the night
  { id: 'tour-circuits', name: 'Closed Circuit Tour', where: 'Monaco, Monza and Las Vegas · three famous tracks, closed for you, from gold into night', region: 'World Classics', image: 'routes/places/monza.webp', field: { size: 30, mode: 'teams' },
    stages: [{ item: 'builtin-park-monaco', name: 'Monaco', laps: 6, sub: 'Six laps round the harbour, up to the Casino each time' }, { item: 'builtin-park-monza', name: 'Monza', laps: 2, sub: 'Two laps of the park, and the old banking by lamplight' },
      { item: 'builtin-park-lasvegas', name: 'Las Vegas', laps: 3, sub: 'Three laps down the Strip for the sprinters' }] },
  // [new routes, 20 Dec 2026] the new roads in Europe, one tour (a tour has four stages): the cobbles of Flanders, the Costiera, the Carpathians, the Pyrenees' giant
  { id: 'tour-new-roads', name: 'Tour of New Roads', where: 'Flanders, the Amalfi Coast, the Transfăgărășan and the Tourmalet · four new roads in Europe', region: 'World Classics', image: 'routes/places/amalfi.webp', field: { size: 30, mode: 'teams' },
    stages: [{ item: 'builtin-park-flanders', name: 'Flemish Ardennes', sub: 'The Kwaremont, the Paterberg and the Koppenberg' }, { item: 'builtin-park-amalfi', name: 'Amalfi Coast', sub: 'Over the sea and up to Ravello' },
      { item: 'builtin-park-transfagarasan', name: 'Transfăgărășan', sub: 'Up the ladder of hairpins to Bâlea Lac' }, { item: 'builtin-park-tourmalet', name: 'Col du Tourmalet', sub: 'The queen stage, last: the giant from Luz' }] },
  // [new routes, 20 Dec 2026] the Rockies, both sides of the border: the Icefields Parkway, then Going-to-the-Sun
  { id: 'tour-rockies', name: 'Rockies tour', where: 'Alberta and Montana · two roads between the glaciers', region: 'Canada', image: 'routes/places/icefields.webp', field: { size: 25, mode: 'teams' },
    stages: [{ item: 'builtin-park-icefields', name: 'Icefields Parkway', sub: 'Lake Louise to Bow Summit, between the icefields' }, { item: 'builtin-park-goingtothesun', name: 'Going-to-the-Sun Road', sub: 'Over Logan Pass' }] },
  // [new regions 2, 22 Dec 2026] two tours of three: the old road east, and three places as unlike as can be
  { id: 'tour-silk-road', name: 'Silk Road Tour', where: 'Montenegro, Kyrgyzstan and Pakistan · from the Adriatic to the Karakoram', region: 'World Classics', image: 'routes/places/hunza.webp', field: { size: 30, mode: 'teams' },
    stages: [{ item: 'builtin-park-kotor', name: 'Kotor', sub: 'Twenty-five hairpins straight up from the bay' }, { item: 'builtin-park-songkul', name: 'Song-Kul', sub: 'Gravel over the Moldo-Ashuu to the yurts by the lake' },
      { item: 'builtin-park-hunza', name: 'Hunza', sub: 'Along the turquoise lake to the Passu Cones' }] },
  { id: 'tour-desert-tea-tundra', name: 'Desert, Tea and Tundra', where: 'The Emirates, Sri Lanka and Alaska · three climbs on three kinds of planet', region: 'World Classics', image: 'routes/places/nuwaraeliya.webp', field: { size: 30, mode: 'teams' },
    stages: [{ item: 'builtin-park-jebeljais', name: 'Jebel Jais', sub: 'The queen stage: 1,500 m up through bare rock' }, { item: 'builtin-park-nuwaraeliya', name: 'Tea Country', sub: 'Past the waterfalls and up through the tea' },
      { item: 'builtin-park-denali', name: 'Denali Park Road', sub: 'Gravel over Sable Pass to Polychrome, in autumn red' }] },
  // [linncove, 24 Dec 2026] three roads at their reddest, one after another
  { id: 'tour-fall-colors', name: 'Fall Colors Tour', where: 'New York, Alaska and North Carolina · three roads at their reddest', region: 'World Classics', image: 'routes/places/linncove.webp', field: { size: 30, mode: 'teams' },
    stages: [{ item: 'builtin-park-centralpark', name: 'Central Park', sub: 'A fast lap under the elms' }, { item: 'builtin-park-denali', name: 'Denali Park Road', sub: 'Gravel over the crimson tundra' },
      { item: 'builtin-park-linncove', name: 'Linn Cove Viaduct', sub: 'The queen stage: out of the fog and round Grandfather Mountain' }] },
  // [venice, 24 Dec 2026] owner: "New tour of water cities": four cities that live by their water, Venice last
  { id: 'tour-water-cities', name: 'Tour of the Water Cities', where: 'Vietnam, Australia, Britain and Italy · a lake, a harbour, a river and a lagoon', region: 'World Classics', image: 'routes/places/venice.webp', field: { size: 30, mode: 'teams' },
    stages: [{ item: 'builtin-park-hanoi', name: 'Hanoi', sub: 'A fast lap of West Lake as the lights come on' }, { item: 'builtin-park-sydney', name: 'Sydney', sub: 'Over the harbour bridge and home by the wharves' },
      { item: 'builtin-park-london', name: 'London', sub: 'Along the Thames' }, { item: 'builtin-park-venice', name: 'Venice and Burano', sub: 'The queen stage: over the lagoon at sunrise, to St Mark’s Square' }] },
  // [france, 15 Dec] (owner: "Alp is stage 3, and a flat, fast finish is stage 4"; "1. Ventoux 2. Include Montmartre 3. Yes. Keep it"
  // — the Alpine tour stays beside it) the cobbles, the white mountain, the 21 bends, Paris
  { id: 'tour-legendes', name: 'Tour des Légendes', where: 'France · cobbles, two mountains and Paris', region: 'France', image: 'routes/places/paris.webp', field: { size: 30, mode: 'teams' },
    stages: [{ item: 'builtin-park-roubaix', name: 'Roubaix', sub: 'Five cobbled sectors, then a lap of the velodrome' }, { item: 'builtin-park-ventoux', name: 'Mont Ventoux', sub: 'Up to the white summit from Bédoin' },
      { item: 'builtin-park-alpedhuez', name: 'Les 21 Virages', startM: 111020, km: 15.9, climbM: 1120, sub: "Le Bourg-d'Oisans → Alpe d'Huez, a summit finish" }, { item: 'builtin-park-paris', name: 'Paris', sub: 'Over Montmartre to the sprint on the Champs-Élysées' }] },
  { id: 'alpine', name: 'Alpine tour', where: 'France', region: 'France', image: 'routes/places/alpedhuez.webp', field: { size: 30, mode: 'teams' },
    stages: [{ item: 'builtin-park-alpedhuez', name: "Gap → Alpe d'Huez" }, { item: 'builtin-park-alpedhuez', name: 'Les 21 Virages', startM: 111020, km: 15.9, climbM: 1120, sub: "Le Bourg-d'Oisans → Alpe d'Huez, a summit finish" }] },
  { id: 'west-coast', name: 'West Coast tour', where: 'California · Montana', region: 'United States', image: 'routes/places/bigsur.webp', field: { size: 25, mode: 'teams' },
    stages: [{ item: 'builtin-park-bigsur', name: 'Big Sur' }, { item: 'builtin-park-hetchhetchy', name: 'Hetch Hetchy' }, { item: 'builtin-park-goingtothesun', name: 'Going-to-the-Sun Road' }] },
  { id: 'upstate-ny', name: 'Upstate NY tour', where: 'Central New York', region: 'United States', image: 'routes/places/skaneateles.webp', field: { size: 20, mode: 'ffa' },
    // [grid replacements, 24 Dec 2026] (its stages on the old free-ride maps gave way to the two routes that took their place)
    stages: [{ item: 'builtin-park-eriecanal', name: 'Towpath Time Trial', startM: 1950, lengthM: 3300, km: 3.3, climbM: 1, sub: 'A flat gravel prologue beside the canal' },
      { item: 'builtin-park-eriecanal', name: 'Erie Canal', sub: 'Gravel towpath, farm hills and a climb through the maples' }, { item: 'builtin-park-skaneateles', name: 'Skaneateles Lake', sub: 'Along the shore, then up to Bacon Hill for the view' }] },
  // [grid replacements, 24 Dec 2026]
  { id: 'canyon-country', name: 'Canyon Country tour', where: 'Utah · Arizona', region: 'United States', image: 'routes/places/buttevalley.webp', field: { size: 24, mode: 'teams' },
    stages: [{ item: 'builtin-park-buttevalley', name: 'Butte Valley', sub: 'Gravel under the Mittens at sunset, a sprint down the movie street' }, { item: 'builtin-park-lemmon', name: 'Mount Lemmon', sub: 'From the saguaros to the pines' }] },
  // [pittsburgh, 21 Dec 2026] winter's own: the park in its last gold, the fjord road under the northern lights, then home for Christmas
  { id: 'tour-of-lights', name: 'Tour of Lights', where: 'Central Park, the Lofoten islands and Pittsburgh · from the last leaves to Christmas', region: 'United States', image: 'routes/places/pghoakland.webp', field: { size: 30, mode: 'teams' },
    stages: [{ item: 'builtin-park-centralpark', name: 'Central Park', laps: 2, sub: 'Two laps in the low autumn sun' }, { item: 'builtin-park-lofoten', name: 'Lofoten', sub: 'Snow, moonlight and the northern lights' }, { item: 'builtin-park-pghoakland', name: 'Pittsburgh: Oakland', sub: 'Through the glass rooms of Phipps, then home to the Christmas market' }] },
];
export const TOUR_BY_ID = Object.fromEntries(TOURS.map((t) => [t.id, t]));
/** A stage on a map or route that is gone → the one that took its place (tours under way and tours of your own). */
export const itemNow = (id) => { const s = String(id || ''); return /^builtin-graph-cny\b/.test(s) ? 'builtin-park-eriecanal' : /^builtin-graph-skan\b/.test(s) ? 'builtin-park-skaneateles' : /^builtin-graph-(outwest|ow)\b/.test(s) ? 'builtin-park-buttevalley' : s === 'builtin-park-pghchristmas' || /^builtin-graph-pgh\b/.test(s) ? 'builtin-park-pghoakland' : /^builtin-graph-nyc\b/.test(s) ? 'builtin-park-centralpark' : id; };
/** [retired routes, 26 Dec 2026] The routes taken off the menu (routes/catalog.json "retired") → a neighbour, for a stage that still has to be ridden. */
export const RETIRED = { 'builtin-park-windypoint': 'builtin-park-lemmon', 'builtin-park-queenstown': 'builtin-park-crownrange', 'builtin-park-franschhoek': 'builtin-park-swartberg', 'builtin-park-ushuaia': 'builtin-park-chalten', 'builtin-park-buttertubs': 'builtin-park-snaefell', 'builtin-park-jaizkibel': 'builtin-park-sacalobra', 'builtin-park-cipressapoggio': 'builtin-park-amalfi', 'builtin-park-kanab': 'builtin-park-buttevalley' };
/** A tour's stages without the retired routes. Ridden ones stay as they were. In one of our tours under way a coming stage is dropped where the tour itself
 *  dropped it, unless it is the only one left (the tour still needs its finish); otherwise the neighbour takes its place, ridden whole. */
function withoutRetired(t, active) {
  if (!Array.isArray(t?.stages)) return;
  const at = active ? t.stage || 0 : 0, def = active ? TOUR_BY_ID[t.id] : null;
  for (let i = t.stages.length - 1; i >= at; i--) {
    const now = RETIRED[t.stages[i]?.item]; if (!now) continue;
    if (def && !def.stages.some((s) => s.item === now && !t.stages.some((x) => x.item === now)) && t.stages.length - at > 1) { t.stages.splice(i, 1); continue; }
    const { name, sub } = def?.stages.find((s) => s.item === now) || {}, st = t.stages[i]; st.item = now;
    for (const k of ['startM', 'lengthM', 'km', 'climbM', 'part', 'name', 'sub']) delete st[k];
    if (name) Object.assign(st, { name, sub });
  }
}
/** A rider's saved tours ({ active, mine }) with every stage on a route that is still there: a replaced one is ridden whole. */
export function stagesNow(d) {
  withoutRetired(d?.active, true); for (const t of d?.mine || []) withoutRetired(t, false);
  for (const t of [d?.active, ...(d?.mine || [])]) for (const st of t?.stages || []) { const now = itemNow(st.item); if (now === st.item) continue; st.item = now; for (const k of ['startM', 'lengthM', 'km', 'climbM', 'part', 'name', 'sub']) delete st[k]; }
  return d;
}
export const MAX_STAGES = 4;
