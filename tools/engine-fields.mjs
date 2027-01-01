// The engine's switches: every key a route's entry in routes.js (ENGINE_ROUTES) may have, what kind of value it takes, the
// keys inside it, which file reads it and what it does. Plain data for the linter (tools/lint_engine_routes.mjs) and for ASSETS.md.
// The game never loads this file: nothing under js/ may import it (test/engine-fields.test.mjs looks). A new switch gets its line here.
//
// type: string | number | boolean | object | array | function | regexp, or two of them with a | between; keys: the known keys
// inside an object (or inside each object of an array); open: true: its keys are data (names of trees), not switches;
// reads: the file that takes it from the route's settings (null: none does), the one that does the work standing in the doc;
// unused: true: no route has it at present.
const LOOK = ['label', 'cleared', 'amber', 'sun', 'sky', 'exp', 'key', 'sat', 'con', 'haze', 'mist', 'clean', 'fill', 'shade', 'veg', 'lo', 'hi', 'mistH', 'wet', 'dusk', 'deck', 'glow', 'lamps', 'sunK', 'storm', 'mirror', 'aurora', 'night', 'lamp', 'skyK', 'cloudK', 'halo'];

export const ENGINE_FIELDS = {
  // light and sky
  look: { type: 'object', keys: LOOK, reads: 'js/engine/place.js', doc: 'the route\'s own light, on top of what its scene says: label, sun [height, compass], sky, exp (exposure), haze, mist, sat, con, lo/hi (tint of the darks and the brights), veg (tint of the green), dusk, lamps …' },
  rainLook: { type: 'object', keys: LOOK, reads: 'js/engine/place.js', doc: 'what the route\'s own hour makes of the rain: the same keys as look, on top of the usual rain light' },
  rideLook: { type: 'array', keys: ['fromM', 'toM', 'look'], reads: 'js/engine/world.js', doc: 'light that changes on stretches of the ride: [{ fromM, toM, look }], eased in steps; not used where rideLight is' },
  rideLight: { type: 'object', keys: ['turnAz', 'keys', 'laps', 'tracks', 'linger', 'round', 'drift'], reads: 'js/engine/place.js', doc: 'light that runs on through the ride (ride-light.js): keys [{ atM, look }], each going on from the one before; turnAz: where the clouds\' bright side is held; drift: how far they have moved round by every kilometre (degrees); laps: the keys count on over so many laps; round: the last key is the first look again; tracks: a value with a course of its own' },
  only: { type: 'boolean', reads: 'js/engine/place.js', doc: 'a scene made for one light: no other time of day or weather to choose' },
  fogSky: { type: 'object', keys: ['heightM', 'reachM', 'bank', 'thick', 'gaps', 'leaveK', 'easeM'], reads: 'js/engine/world.js', doc: 'the fog bank closes over the sky as well as the land (fog-sky.js): heightM above the rider, reachM toward the horizon, bank and thick: how many times as thick, gaps: where it opens for a view' },
  deck: { type: 'object', keys: ['looks'], reads: 'js/engine/world.js', doc: 'a gale\'s low torn cloud deck (storm-deck.js); looks: [cover, gap, dark, rain] for the other lights; the route\'s own stands in its look' },
  moon: { type: 'object', keys: ['fromM', 'toM', 'az', 'el', 'size', 'glow', 'sun', 'bright'], reads: 'js/engine/world.js', doc: 'a full moon rising over a stretch of the ride (moon.js): fromM, toM, az: compass bearing, el: [from, to] degrees, size: degrees, glow, bright, sun: true: it stands where the night\'s light comes from' },
  earth: { type: 'array', reads: 'js/engine/world.js', doc: 'what the ground gives back of the light, [r, g, b]: white salt lights things from below (sky.js makeSky)' },
  airM: { type: 'number', reads: 'js/engine/world.js', doc: 'the height, metres above the sea, from which the low haze of the air is counted (lit.js uAirM; the sea\'s level if that is higher)' },
  flatMist: { type: 'number', reads: 'js/engine/world.js', doc: 'mist that lies flat by the road wherever it runs, high or low: its floor is so many metres under the rider, not at the foot of the valley' },
  flecks: { type: 'number', reads: 'js/engine/world.js', doc: 'sun flecks through the crowns onto the road and its verges, 0–1 (lit.js); for routes whose shade is all trees\'' },
  nightGlow: { type: 'number', reads: 'js/engine/world.js', doc: 'at dusk and at night what is truly bright (lamps, signs, lit windows) spreads a halo of its own, this strong (post.js)' },
  streak: { type: 'boolean', reads: 'js/engine/world.js', doc: 'what stands still streaks past at speed, from 20 km/h, in full at 55: High quality only, with the rider\'s "Motion blur" switch' },
  sharp: { type: 'number', reads: 'js/engine/world.js', doc: 'so many times the usual pixels on a route that draws fast, never more than the screen\'s own; High only, let go when frames come too slowly (sharp.js)' },
  bore: { type: 'object', keys: ['fromM', 'toM', 'dark', 'inM', 'outM', 'flare', 'flareM', 'rim', 'halfM', 'bowed', 'second', 'both', 'night', 'lamp', 'lit', 'lift'], reads: 'js/engine/world.js', doc: 'dark inside a tunnel and the light at its end (bore-light.js): fromM, toM, dark: what is left of the day, night: the same after dark, inM and outM: how far it takes, flare: how much too bright the day is at first, lamp, rim, halfM, bowed: a cave on a bend, second: another tunnel, both: the second as dark' },

  // land
  ground: { type: 'object', keys: ['turf', 'dry', 'wood', 'soil', 'steep0', 'steep1', 'rock', 'rock2', 'wall', 'gravel', 'sand', 'ledge', 'gully', 'town', 'high', 'stain', 'slab', 'kind', 'talus', 'noPush', 'crowns', 'jungle', 'laneK', 'bare', 'wear', 'scree', 'cloudRun', 'fell', 'heatherBare', 'pave', 'snowy', 'litter', 'strata', 'snow', 'screeM', 'rugged', 'krag', 'scrub', 'windWaves', 'wallRock', 'rockM', 'yushania', 'dujuan', 'moor', 'fields', 'pale', 'mosaic', 'pan', 'scrubC', 'tundra', 'loam'], reads: 'js/engine/place.js', doc: 'the land\'s own colours (turf, dry, wood, soil, rock, sand, gravel, wall …) and kinds: steep0/steep1: where a slope turns to rock, ledge, gully, town, high: what grows high up, kind and rugged (land-kinds.js), slab, jungle, litter, snow …' },
  green: { type: 'number', reads: 'js/engine/place.js', doc: 'how green the land is, 0–1; without it the biome\'s own' },
  rockKind: { type: 'string', reads: 'js/engine/place.js', doc: 'which rock the land is made of: granite | bedded | karst | schist | gneiss | volcanic' },
  fallow: { type: 'boolean', reads: 'js/engine/world.js', doc: 'the map\'s farmland lies as meadow, with its grass (land.js)' },
  towers: { type: 'array', keys: ['atM', 'side', 'h', 'w', 'y', 'wood'], reads: 'js/engine/land-kinds.js', doc: 'limestone towers by the road: [{ atM, side, h, w, y, wood }]' },
  saltPan: { type: 'object', keys: ['shore', 'water', 'tracks'], reads: 'js/engine/world.js', doc: 'a salt flat (salt-pan.js): shore: metre of the road where the salt begins, water: { fromM, fullM }, tracks: wheel tracks beside the ridden one' },
  seat: { type: 'boolean', reads: 'js/engine/world.js', doc: 'land that lies higher than the road\'s shoulder begins beyond it, so its 2 m cells cut no steps into the edge (a default: defaults.js)' },

  // what grows
  under: { type: 'object', keys: ['grass', 'tall', 'shrub', 'sage', 'fern', 'flower', 'stones', 'agave', 'shrubC', 'sageC', 'flowerC', 'byM', 'more', 'matte', 'grazed', 'noShade', 'stonesTo', 'woodyTopM', 'stoneSl'], reads: 'js/engine/place.js', doc: 'what grows along the road and how thick: grass, tall, shrub, sage, fern, flower, stones, agave; colours (shrubC, sageC, flowerC); byM: other amounts by stretch; more: kinds of their own' },
  trees: { type: 'object', open: true, reads: 'js/engine/world.js', doc: 'a planted name → the engine\'s kind of tree that grows for it (species.js, more-trees.js and the regions\' own …-trees.js)' },
  swap: { type: 'object', open: true, reads: 'js/engine/world.js', doc: 'a planted name → another kind of tree, as trees, but only in the engine\'s own table (trees wins where both name one)' },
  treeTopM: { type: 'number', reads: 'js/engine/world.js', doc: 'where trees stop, metres above the sea: no tree stands higher' },
  treeTops: { type: 'object', open: true, reads: 'js/engine/world.js', doc: 'where trees stop, kind by kind: planted name → metres above the sea' },
  treesNear: { type: 'number', reads: 'js/engine/world.js', doc: 'how far off the grown trees stand before they are cards: 1 = 120 m' },
  oneShape: { type: 'boolean', reads: 'js/engine/world.js', doc: 'a single shape for each kind of tree: half the draws where a wood has many kinds' },
  cardsM: { type: 'number', reads: 'js/engine/world.js', doc: 'the far trees\' cards in one draw a square of so many metres (trees.js _gather)' },

  // road
  road: { type: 'object', keys: ['tone', 'mossy', 'grassy', 'fine', 'tight', 'vergeSoil', 'dusty', 'patched', 'poured', 'centre', 'seam', 'wide', 'grassyTo', 'puddles', 'even', 'kerbM', 'ruts', 'tarEnd', 'hard', 'skip', 'loose', 'snowy', 'edges', 'crisp', 'hues'], reads: 'js/engine/world.js', doc: 'the ridden road\'s surface and edges (ground.js makeRoad): tone, mossy, grassy, fine, dusty, ruts, patched, poured, puddles, kerbM (metres to its edge on a one-surface road), centre, seam, loose …' },
  softVerge: { type: 'string|boolean', reads: 'js/engine/world.js', doc: 'the gravel\'s edge is soft; \'fine\': it ends in loose stones, fewer and fewer, not in a line (a default: defaults.js)' },
  roadPast: { type: 'boolean', reads: 'js/engine/world.js', doc: 'the way goes on past a one-way route\'s finish in the ridden road\'s own surface (a default: defaults.js)' },
  roadOn: { type: 'boolean', reads: 'js/engine/world.js', doc: 'past the finish the scene\'s own road-on ribbon stays drawn, and roadPast is not put on by itself' },
  pastOver: { type: 'number', reads: 'js/engine/world.js', doc: 'roadPast begins so many metres under the ridden road\'s end, so that no wedge opens where the end lies in a bend' },
  stubM: { type: 'number', reads: 'js/engine/world.js', doc: 'how long the scene\'s stub of road beyond its ends is, metres, in place of the scene\'s own' },
  gravelPads: { type: 'boolean', reads: 'js/engine/world.js', doc: 'the overlooks\' pads are laid in gravel (shingle), and nothing grows up through them' },
  tarPads: { type: 'string|boolean', reads: 'js/engine/adopt.js', doc: 'the scene\'s car park in the road\'s own asphalt, its painted bays kept; \'even\': new asphalt, laid in one go' },

  // water
  lake: { type: 'object', keys: ['water', 'shallow', 'gain', 'mirror', 'trees', 'glitter', 'sky'], reads: 'js/engine/world.js', doc: 'the scene\'s lakes: water and shallow (colours), gain: how bright, mirror 0–1, trees: colour of the mirrored shore, glitter, sky: [horizon, top] in the water' },
  sea: { type: 'object', keys: ['water', 'shoal', 'swell', 'calm', 'mirror', 'surf'], reads: 'js/engine/world.js', doc: 'the sea (ocean.js): water and shoal (colours), swell: waves so many times as high, surf: the surf alone, calm 0–1: a landlocked bay, mirror: still water between houses mirrors them (sea-mirror.js)' },
  seaToM: { type: 'number', reads: 'js/engine/world.js', doc: 'beyond this metre of the ride no sea is in sight, and none is drawn' },
  clearLakes: { type: 'boolean', reads: 'js/engine/world.js', doc: 'no boulders or grass stand up through a shallow lagoon' },
  falls: { type: 'array', keys: ['kind', 'atM', 'side', 'y', 'scale', 'spray', 'faceM'], reads: 'js/engine/land-kinds.js', doc: 'waterfalls by the road (falls.js): [{ kind, atM, side, y, scale, spray }]; faceM: the metre of the road it looks at' },
  wallFalls: { type: 'object', keys: ['widthK', 'wet'], reads: 'js/engine/world.js', doc: 'the scene\'s mountainRoad.waterfalls drawn as white water down a valley\'s walls (wall-falls.js): widthK: how much wider, wet: how dark the rock beside them' },
  steam: { type: 'array', keys: ['atM', 'side', 'h', 'w'], reads: 'js/engine/land-kinds.js', doc: 'steam rising by the road (falls.js): [{ atM, side, h, w }]' },

  // the scene's own things, and what stands about
  keep: { type: 'array', reads: 'js/engine/world.js', doc: 'names of scene fields the engine would drop (world.js "drop": rocks, coastRocks, scrub …) that this route keeps' },
  noPlace: { type: 'function', reads: 'js/engine/world.js', doc: 'a test on each of the scene\'s placed models: true leaves it out' },
  plain: { type: 'regexp', reads: 'js/engine/adopt.js', doc: 'meshes with these names keep their own plain surface, as painted vehicles do: no stone, wood or other texture is laid on them' },
  quiet: { type: 'regexp', reads: 'js/engine/adopt.js', doc: 'meshes with these names throw no shadow' },
  nameless: { type: 'boolean', reads: 'js/engine/adopt.js', doc: 'the route\'s own title does not choose the surface of all that stands in it ("… Viaduct" laid masonry on every fence)' },
  castWalls: { type: 'array', reads: 'js/engine/adopt.js', doc: 'its "Terrace walls" are poured concrete, not laid stone (cast-wall.js): [their lean in metres a metre, a height near the middle of them]' },
  herdM: { type: 'number', reads: 'js/engine/props.js', doc: 'flocks and herds farther off than so many metres are not drawn' },
  settle: { type: 'boolean', reads: 'js/engine/route-race.js', unused: true, doc: 'spectators stand on the ground as it is drawn (a default in defaults.js, so no route needs to ask; false switches it off)' },

  // speed
  shade: { type: 'object', keys: ['smallM', 'far', 'near', 'none', 'treesM', 'every', 'dusk', 'duskFrom', 'rest'], reads: 'js/engine/world.js', doc: 'fewer things in the shadow maps (sun-shadow.js lessShade): names in none, in the near map only, in the far one only; smallM: nor what is smaller; treesM: how far trees throw; every, rest, dusk, duskFrom: how seldom a new map is drawn' },
  pieces: { type: 'number', reads: 'js/engine/world.js', doc: 'long merged models are cut into pieces of at least so many triangles, for fewer draws (thin.js gather)' },

  // read nowhere
  wallRock: { type: 'boolean', reads: null, doc: 'read nowhere at this level: the switch the engine reads is ground.wallRock (the walls holding up the road are the mountain\'s own cut rock)' },
};
