// Scene schema: every field a "bikefree-scene-1" scene JSON may use, which toolbox part reads it, and the
// field names inside each block. Plain data (no three.js) so the build, the scene linter (tools/lint_scene.mjs,
// part of npm test), the new-route scaffold and the docs share it.
//
// normalizeScene() maps old field names onto the toolbox's names, so older scenes keep working:
//   kitExtensions ["adirondack" | "glacier"]  →  packs ["northeast" | "northern-rockies"]
//   glacier { tunnels, guardwalls, … }        →  mountainRoad { … }
import { packId } from './packs/meta.js';

const T = 'js/world/toolbox/';

// type: string | number | boolean | object | array | any; keys: known fields inside an object block (or in each
// array item); tool: the module that reads it; required: every stylized scene needs it
export const SCENE_FIELDS = {
  // identity
  format: { type: 'string', required: true, doc: 'always "bikefree-scene-1"' },
  style: { type: 'string', required: true, doc: '"stylized" (scenery) or "wireframe" (road + wire terrain, no scenery)' },
  title: { type: 'string', doc: 'scene title' },
  region: { type: 'string', doc: 'region name shown in the app' },
  description: { type: 'string', doc: 'one line about the look' },
  note: { type: 'string', doc: 'free note for builders' },
  seed: { type: 'number', doc: 'random seed for every scatter' },
  biome: { type: 'string', doc: 'forest | alpine | coast | desert | tropical | city (informational; presets are by biome)' },
  preview: { type: 'object', keys: ['positionM', 'camera', 'time'], doc: 'where the route picker preview looks' },

  // landform
  terrain: { type: 'string', required: true, tool: T + 'landscape/index.js', doc: 'authored-coast (default) | authored-region | real-coast | real-mountain | authored-city | wireframe' },
  terrainData: { type: 'object', tool: T + 'landscape/authored-region.js', keys: ['file', 'format', 'north', 'south', 'west', 'east', 'width', 'height', 'baseM', 'sdfMaxM', 'lakes'], doc: 'baked USGS grid + lakes (tools/build_scene_terrain.py)' },
  terrainGridFile: { type: 'string', tool: T + 'landscape/real-terrain.js', doc: 'real height grid (tools/build_terrain_grid.py)' },
  terrainBuild: { type: 'object', keys: ['padM', 'coarseM', 'fineM', 'fineCellM', 'lakes', 'minLakeHa', 'lakeNames', 'gpx', 'rivers', 'osmWater', 'coastline', 'osmCorridorM', 'box', 'lat0', 'lakeLevels', 'nameRadiusM', 'bareEarthM', 'spotHeights', 'flatten', 'inland', 'despikeM', 'spotReachM', 'walledRiver', 'riverPools', 'moats', 'levels', 'coastlineAll', 'harbours', 'lakeOffRoadM', 'seaPoints', 'seaSpots', 'lagoonsAtSea', 'lowLandM', 'caps', 'mapLakes'], doc: '([region toolbox] mapLakes: every mapped lake laid flat at its own height, for countries whose elevation data is radar; coastline "points" with seaPoints: a channel with land on all sides; [colombia 2] lagoonsAtSea: mapped water stands at sea level; caps [{ box [s, w, n, e], m }]: the ground there no higher than m (towers read as hills); lowLandM: the least a low coast\'s ground rises to; [france] bareEarthM: a city\'s roofs shaved off the elevation model; spotHeights [[lat, lon, m]]: pulled to known heights) settings for the terrain bake tools (a city\'s areas share one "box" and "lat0": PLAN 5.4)' },
  buildingStyles: { type: 'array', tool: T + 'structures/footprints.js', keys: ['fromM', 'toM', 'walls', 'roofs', 'trim', 'stone', 'pitch', 'eaveM', 'blockAreaM2', 'balconies'], doc: 'map-footprint buildings: wall, roof and shutter colours, stone plinths and roof pitch by stretch' },
  buildings: { type: 'object', tool: T + 'structures/footprints.js', keys: ['reachM', 'chunkM', 'landmarks'], doc: 'map-footprint buildings: draw reach, stretch size, landmark shapes by name ("tent")' },
  buildingKit: { type: 'object', tool: T + 'structures/buildings/kit.js', keys: ['detailM', 'dressingM', 'chunkM', 'reachM', 'detailReachM', 'detailBudgetMs', 'lowKeepM', 'dusk', 'cityFacades', 'styles', 'style', 'centre', 'altstadtM', 'innerM', 'overrides', 'stoneGlassM', 'why'], doc: 'map-footprint buildings drawn by the building kit (cities: homes, and textured facades for the rest): archetypes, textured walls and roofs, windows, wings, balconies, dormers, chimneys, lean-tos and ground dressing, by regional style per stretch (presets.js); style "north-german" (a city: every ordinary building, by district round centre [lat, lon] — altstadtM, innerM — footprint and the map\'s tags: north-german.js)' },
  cables: { type: 'object', tool: T + 'structures/cables.js', keys: ['lifts', 'power', 'reachM', 'move'], doc: 'ski lifts and power lines from the map (places file): pylons, stations, chairs, poles, wires' },
  dams: { type: 'object', tool: T + 'structures/dam.js', keys: ['crestM', 'lines', 'centred', 'crestWidthM', 'model', 'modelLengthM', 'extendM', 'footprintM'], doc: 'dams from the map (places file), or the scene\'s own crest lines (lines: [{ name, pts: [[lat, lon], …] }]); concrete walls along the crest; crestM by name; centred: the line is the road over the crest' },
  streetFurniture: { type: 'boolean', tool: T + 'roadside/street-furniture.js', doc: '[route polish 4] country routes: benches, bins, post boxes, café tables … by region on the sidewalks (andenes) — on by itself; false: none' },
  frontRow: { type: 'object', tool: T + 'roadside/front-row.js', keys: ['sets', 'skip'], doc: '[route polish 4] country routes: the regions\' own Blender houses (models/fronts) in the place of the map\'s buildings nearest the road — on by itself, by country; sets: other sets ([]: none); skip: [[fromM, toM], …] stretches that keep the map\'s own buildings' },
  heroFronts: { type: 'object', tool: T + 'roadside/route-place.js', keys: ['fromM', 'toM', 'maxOffM', 'maxAreaM2', 'share', 'assets'], doc: '[ascenso polish] the map\'s buildings fronting the road drawn as whole hero houses from the scene\'s kits (assets: name → [front width, depth] m), scaled, facing the road' },
  andenes: { type: 'object', tool: T + 'roadside/andenes.js', keys: ['fromM', 'toM', 'widthM', 'frontM', 'reachM', 'streetsM', 'zones', 'forecourts', 'maxGrade'], doc: '[ascenso polish] the street under a roadside town ([km18 feel] forecourts: [[fromM, toM]] gravel fronts, no walk): raised sidewalks on the built side, retaining walls, aprons up to each house front, the first stretch of each side street and stair alley (places.streets)' },
  placeLodM: { type: 'array', tool: T + 'city/kit-place.js', doc: '[km18 perf] the placed kit models\' LOD distances [lod0M, lod1M] (default [180, 600])' },
  roadWalls: { type: 'array', tool: T + 'roadside/road-walls.js', keys: ['fromM', 'toM', 'side', 'offM', 'heightM', 'graffiti', 'seed'], doc: '[km18 feel] retaining walls that follow the road between two distances on one side (side −1 the rider\'s left), graffiti 0–1 painted into the face' },
  boards: { type: 'array', tool: T + 'roadside/boards.js', keys: ['atM', 'kind', 'side', 'lateralM', 'number', 'alt', 'title', 'lines', 'auto', 'style', 'symbol', 'label'], doc: 'roadside boards in one atlas: bend (numbered hairpins), town / townEnd, col, info (tools/place_boards.py writes towns and cols)' },
  placesFile: { type: 'string', tool: T + 'landscape/real-terrain.js', doc: 'real places from OpenStreetMap: land cover, buildings, lifts, power (tools/build_places.py)' },
  places: { type: 'object', keys: ['none', 'extra', 'buildingsM', 'liftsM', 'powerM', 'landcoverCellM', 'footprints', 'landcover', 'splitLots', 'streets', 'trimM', 'lawn'], doc: 'settings for tools/build_places.py ([italy] trimM: houses reaching into the road are trimmed back to this many metres from its centre line, not dropped — old towns with lanes narrower than the road)' },
  osm: { type: 'object', keys: ['corridorM', 'tileDeg', 'buildingRelations'], doc: 'OpenStreetMap corridor for the real-place tools (tools/fetch_osm_corridor.py; [italy] buildingRelations: the buildings with courtyards too)' },
  farLand: { type: 'object', tool: T + 'landscape/far-terrain.js', keys: ['file', 'nearM', 'holeM', 'visibilityM', 'why'], doc: '[km18 open items] the land out to ~45 km beyond a route scene\'s ground (tools/far_terrain_route.py): far ridges across a valley; sunk under the ground inside nearM' },
  realHorizon: { type: 'boolean', doc: 'false: the stylized ground reaches the horizon (no streamed real terrain)' },
  reliefM: { type: 'number', doc: 'authored relief height' },
  baseElevationM: { type: 'number', doc: 'authored base elevation' },
  paving: { type: 'array', tool: T + 'landscape/real-terrain.js', keys: ['fromM', 'toM', 'reachM', 'color', 'pattern', 'mesh', 'cellM'], doc: '[italy] ([france] pattern sett | plain too; cellM: the mesh\'s cell) stretches whose ground is paved out to reachM of the road (an old town, a square, a promenade): stone slabs or brick (pattern) laid by roadside/paving.js in its colour, nothing growing; mesh false: the tint only' },
  sea: { type: 'boolean', tool: T + 'landscape/real-terrain.js', doc: '[italy] real-mountain: ground below 0 m is the sea (terrainBuild.coastline bakes it from the mapped coast)' },
  coastline: { type: 'array', tool: T + 'landscape/authored-coast.js', doc: 'authored coast or a regional scene by the sea: [[lat, lon], …]' },
  oceanSide: { type: 'string', doc: 'authored coast: which side the sea is' },
  lakes: { type: 'array', keys: ['name', 'lat', 'lon', 'radiusM', 'elevationM'], doc: 'authored lakes' },
  rivers: { type: 'array', keys: ['name', 'widthM', 'path', 'depthM'], doc: 'authored rivers (city scenes: river names)' },
  formations: { type: 'array', keys: ['name', 'lat', 'lon', 'radiusM', 'heightM', 'shape', 'island', 'color'], doc: 'authored buttes, domes, peaks' },
  islands: { type: 'array', keys: ['name', 'lat', 'lon', 'radiusM', 'heightM'], doc: 'authored islands' },
  valley: { type: 'object', keys: ['axis', 'widthM', 'heightM'], doc: 'authored canyon/valley' },
  snowLineM: { type: 'number', doc: 'snow above this elevation' },
  treelineM: { type: 'number', doc: 'trees thin out to krummholz here' },
  divide: { type: 'any', doc: 'real-mountain: the continental divide (wet west / dry east planting)' },
  glaciers: { type: 'array', tool: T + 'landscape/real-terrain.js', keys: ['name', 'lat', 'lon', 'radiusM', 'aspect', 'angle', 'dropM'], doc: 'ice fields on the real terrain' },
  burns: { type: 'array', tool: T + 'landscape/real-terrain.js', keys: ['name', 'lat', 'lon', 'lengthM', 'widthM', 'angle'], doc: 'fire scars (snags, fireweed, burned ground)' },
  streams: { type: 'array', keys: ['name', 'fromM', 'toM', 'widthM', 'minRoadM', 'searchM', 'path', 'belowRoadM', 'color'], doc: 'creeks traced down the real valleys; [peru-bolivia] path: a river as mapped ([[lat, lon], …] downstream)' },
  lakeIslands: { type: 'array', keys: ['name', 'lat', 'lon', 'lengthM', 'widthM', 'heightM', 'angle', 'trees'], doc: 'islands in real lakes' },
  sites: { type: 'array', keys: ['name', 'lat', 'lon', 'widthM', 'lengthM', 'angle', 'atRoad', 'levelM'], doc: 'flat built pads (lodges, car parks, visitor centres): cleared of trees' },

  // look
  sights: { type: 'array', tool: 'tools/polish/ride_check.mjs', keys: ['name', 'lat', 'lon', 'topM', 'footM', 'heightM', 'wideM', 'minDeg', 'share', 'asset'], doc: '[region toolbox] the place\'s great sights, named before anything is built: { name, lat, lon, topM (its height above the sea) or heightM, wideM; or asset: a placed model, whose own top counts }. Nothing is drawn from it; ride_check.mjs measures how large, clear and long each stands in the rider\'s view' },
  grade: { type: 'object', tool: T + 'atmosphere/post.js', keys: ['dof', 'dofStart', 'dofFull', 'bloom', 'grain', 'vignette', 'contact', 'temperature', 'highlights', 'shadows', 'contrast', 'saturation'], doc: '[route polish] overrides of the post chain\'s own grade (post.js GRADES): dof 0 — no softening of the distance (it starts at 150 m, full at 1.2 km), for a route whose sight is a mountain range' },
  effects: { type: 'object', tool: T + 'effects/index.js', keys: ['water', 'shoreline', 'village', 'frontYards', 'sky', 'atmosphere', 'canopyShade', 'canopyLight', 'roadLook', 'grade', 'parkFence', 'leafLitter', 'parkCurb', 'parkDecals', 'parkStone', 'parkProps', 'saltFlat'], doc: '[blocks] the shared graphics effects, as the free-ride maps use them: a key present turns one on, its object holds options; effects the route world can\'t host (needs) are skipped' },
  palette: { type: 'object', required: true, tool: T + 'materials/surfaces.js', keys: ['alpineScree', 'desert', 'turfNeutral', 'grass', 'meadow', 'rock', 'cliff', 'water', 'shallowWater', 'sand', 'forest', 'forestFloor', 'canopy', 'snow', 'ice', 'scree', 'cutRock', 'burn', 'fireweed', 'shrub', 'bluff', 'argillite', 'farTint', 'farTintAmount', 'hay', 'farmland', 'village', 'villageAmount'], doc: '6–10 muted colours (hay, farmland, village: mapped land cover)' },
  sky: { type: 'object', tool: 'js/world/pipeline.js', keys: ['shafts', 'flare', 'airDensity', 'airFalloff', 'airBaseM', 'airFarM', 'air'], doc: '[finish pilot] the post pass\'s sun: shafts (0.75), flare (1)' },
  rocks: { type: 'object', tool: T + 'materials/rock.js', keys: ['kind', 'amount', 'sizeM', 'veg', 'color', 'crags'], doc: '[shared rocks] what steep ground is made of: kind (karst, bedded, granite, gneiss, schist, volcanic), amount, sizeM, veg (grass on its ledges), crags (the stones standing out of it, toolbox/landscape/crags.js; 0: none)' },
  oldTown: { type: 'object', tool: T + 'city/old-town.js', keys: ['kit', 'stretches', 'seed', 'walls', 'busy', 'trims', 'under', 'wear', 'open', 'strings', 'things', 'sky', 'bounce'], doc: '[finish pilot] an old street closed on both sides: stretches: [{ fromM, toM, sides?, houses?, roadM (half the road), walkM, gaps: [[fromM, toM, side]], slabs: false keeps the asphalt }] — houses side by side at the back of the pavement (tools/blender/town/town.py), the pavement and the street\'s slabs, strings of lights, what stands in the street' },
  look: { type: 'string', tool: T + 'atmosphere/look.js', doc: 'cartoon look: "gentle" (the standard) | "bold"' },
  suite: { type: 'object', tool: 'js/world/world.js', keys: ['kit', 'clouds', 'trees', 'treesNote', 'vergeCards', 'note'], doc: '[suite] the common scenery suite (as CNY, SKAN, Endless): kit "common" — no cartoon look, the shared sky dome, surface detail on ground and road, trees: { pack model → common kit species }, vergeCards: { density, tint, flowers } soft grass cards along the verge' },
  timeOfDay: { type: 'string', doc: 'default time: midday | morning | afternoon | golden | night' },
  trees: { type: 'object', tool: T + 'vegetation/tree-engine.js', keys: ['nearM', 'reach', 'corridorM', 'swapS', 'sheen', 'nearRound', 'volume', 'note'], doc: '[zwift-look] the near band: trees within nearM m drawn as their grown models, cards beyond (0: cards all the way in)' },
  lighting: { type: 'object', tool: T + 'atmosphere/baked-light.js', keys: ['baked', 'sun', 'cellM', 'marginM', 'reachM', 'maxTexels', 'windowM', 'windowMoveM', 'tune', 'wet', 'night', 'shade', 'fine'], doc: 'fixed sun with baked shadows/AO: { "baked": "midday" }; [finish pilot] fine: { spanM, aheadM, zones: [[fromM, toM]] } — crisp sun shadows round the rider there (fine-sun.js; not on Light); tune: { elev, az, top, horizon, sun, hemiSky, hemiGround, sunI, hemiI, exposure } retunes the baked time\'s preset for this scene (sun, sky, haze)' },
  post: { type: 'any', tool: T + 'atmosphere/post.js', doc: 'hero post chain: bloom, grade, vignette' },
  atmosphere: { type: 'object', keys: ['fogNearM', 'fogFarM', 'fogFarRealM', 'lakeMist', 'air', 'airDensity', 'airFalloff', 'airFarM', 'haze', 'hazeM', 'hazeBaseM'], doc: 'fog distances and lake mist; haze: how much of the morning\'s low valley haze (1), hazeM its depth; [fidelity 2] the post air (pipeline.js drawFrame): air (strength, 0.35 on routes), airDensity, airFalloff (1 / scale height, m), airFarM' },
  vista: { type: 'object', tool: T + 'atmosphere/vista.js', keys: ['rock', 'snow', 'meadow', 'forest', 'haze', 'ridgeInk', 'clouds'], doc: 'distance detail, aerial haze, ridge ink, cartoon cumulus' },
  weather: { type: 'object', tool: T + 'atmosphere/weather.js', keys: ['presets', 'labels', 'bankTop', 'bank', 'bankBaseM', 'bankIn', 'bankFadeM', 'bankBurnM', 'bankSky', 'mist', 'fogInM', 'fogMinM'], doc: 'weather presets offered: clear | marine | clouds | rain | smoke; [km18 feel] fogMinM: the nearest the fog\'s far edge comes inside the bank (default 450 m); [km18] bankBaseM: the fog bank\'s floor (m above sea level), bankIn: the presets that keep the bank (a route\'s own morning fog), bankFadeM: how gradually it clears above its top, fogInM: the visibility inside it' },
  season: { type: 'string', doc: 'summer | fall' },
  cityPaving: { type: 'object', tool: T + 'city/city.js', keys: ['stretches', 'reachM', 'cellM', 'liftM', 'note'], doc: '[osn-k] an old town paved wall to wall: the paved, plaza and building land within reachM of the route over stretches [{ fromM, toM, reachM }] drawn as setts (lawns, woods and water keep their ground)' },
  streetTrees: { type: 'object', tool: T + 'city/city.js', keys: ['crown', 'palette', 'engine', 'note'], doc: '[osn-k] city street trees: crown "clumps" (three lumpy clumps, 68 triangles, in place of one 20-triangle ball), palette "autumn-de" (a German street-tree stock in mid-October: muted golds, rusts and coppers, a third still green); [osn-v3] engine {mix, turn, size, nearM, scatter}: the trees as grown models in the tree engine (vegetation/town-trees.js) in place of the instanced crowns' },
  fields: { type: 'object', tool: T + 'city/landscape.js', keys: ['list', 'meadows', 'why'], doc: '[osn-v2b] a city: the map\'s farmland and meadows as fields in their autumn crop: list [{osm, crop: stubble|ploughed|maize|sown|pasture|meadow|orchard|weltacker, ring: [[lat, lon]…]}] (tools/osnabrueck/west_osm.py); the ground\'s colour inside each ring, no kit trees or shrubs in them, and landscape.fieldAt(x, z) for the heroes (furrows, hedges); meadows [{fromM, toM, reachM}]: the other lawn by the ride there in the rough autumn grass colour' },
  litter: { type: 'number', tool: T + 'materials/surfaces.js', doc: '[osnabrueck] fall leaves on the lawns and verges (the ground shader): 0–1, drifts and single leaves near, their mean far off' },
  wire: { type: 'object', keys: ['background', 'ground', 'line', 'contourM', 'majorContourM', 'gridM'], doc: 'wireframe colours and line spacing' },

  // scenery models
  assets: { type: 'string', tool: T + 'packs/blender-kits.js', doc: 'Blender kit: models/scenery/regional.json or coastal.json' },
  extraAssets: { type: 'array', tool: T + 'packs/blender-kits.js', doc: 'more Blender kits merged in' },
  kits: { type: 'array', tool: T + 'city/kit-loader.js', doc: 'a city scene\'s Blender kits (models/<id>/*.json, bikefree-scenery-1 with LODs), loaded before its heroes: city.kits.get(name), appendKit' },
  place: { type: 'array', tool: T + 'city/kit-place.js', doc: '[visual rework] any catalogued model (ASSETS.md) placed by id: [{ asset, lat, lon | x, z, y, rot, scale }], its kit listed in "kits"' },
  placeGlow: { type: 'number', tool: T + 'city/kit-place.js', doc: '[japan] how bright the placed models\' lit parts are (a kit\'s <asset>-glow meshes: lanterns, signs, shop windows); 1 by default' },
  petals: { type: 'object', tool: T + 'effects/petals.js', keys: ['zones', 'colors', 'count', 'light'], doc: '[japan] cherry petals on the wind round the rider: zones [{ fromM, toM, k 0–1 }]; off on Light' },
  cloudSea: { type: 'object', tool: T + 'effects/cloud-sea.js', keys: ['topM', 'reliefM', 'cover', 'windMps', 'windDeg', 'lit', 'shade', 'rim', 'visibilityM', 'reachM', 'nearM', 'power'], doc: '[iconic] a sea of cloud below a high road: its top (m above the sea), how tall its billows stand, its lit, shaded and sun-side colours; needs farLand (the ground that thins its shores)' },
  aurora: { type: 'object', tool: T + 'effects/aurora.js', keys: ['curtains', 'colors', 'strength'], doc: '[norway] the northern lights, at night: curtains [{ bearingDeg, spanDeg, lowDeg, highDeg, k }], colors [low, high]' },
  placeTrim: { type: 'boolean', tool: T + 'city/kit-place.js', doc: '[colombia 2] the placed models draw their kit\'s surface cells (clay tile, render, stone, brick, timber) from the trim-sheet atlas; off: plain colours. Light draws none' },
  trimSheet: { type: 'boolean', tool: T + 'materials/trim-sheet.js', doc: 'the Osnabrück trim sheet (textures/ktx2/os-trim-*): kit pieces, the building kit\'s brick, render, sandstone, tile and slate, the city\'s sidewalks and setts read one atlas (a colour factor, one read; Ultra adds the normal/roughness/AO read, loaded lazily); Light draws none' },
  stoneBridges: { type: 'object', tool: T + 'city/bridges.js', keys: ['all', 'names', 'why'], doc: '[osn pass 2] the route\'s bridges faced in sandstone: the slab\'s fascias in the trim sheet\'s river-wall cell (wet line and moss where water runs under) and a capped parapet (stopped for the deck\'s lamps); all: every route bridge, or names: [..]' },
  heroReliefs: { type: 'object', tool: T + 'landmarks/osnabrueck/relief.js', keys: ['why'], doc: '[osn pass 2] baked masonry relief (Blender: tools/blender/osnabrueck/relief_bake.py) on the Dom\'s west front and SW tower and the Rathaus\' front: wall-plane decals from one atlas (os-hero-*: albedo with the baked occlusion on every tier, the normal and roughness on Ultra only, loaded lazily)' },
  streetDressing: { type: 'object', tool: T + 'landmarks/osnabrueck/dressing.js', keys: ['why'], doc: '[osn pass 2] the Altstadt\'s autumn street dressing: leaf drifts on kerbs and steps, lime trees on the Domhof, benches, bollards, cycle racks' },
  packs: { type: 'array', tool: T + 'packs/index.js', doc: 'procedural regional packs: northeast | northern-rockies' },
  vegetation: { type: 'object', tool: T + 'vegetation/forest.js', keys: ['maxSlope', 'coverBands', 'bareAboveM', 'bareKeep', 'bareBelowM', 'offRoad', 'offPaving', 'layout', 'species', 'trees', 'shrubs', 'cover', 'edge', 'canopyM', 'treeScale', 'coverScale', 'density', 'treeDensity', 'forestDensity', 'sliceScatter', 'vergeDensity', 'treelineM', 'rich', 'coverBoost', 'tierKeep', 'windows', 'yardTrees', 'zones', 'rocks', 'petalGlow', 'rockTint'], doc: 'planting: (maxSlope: nothing rooted on a face steeper than this rise over run) (rockTint: false — a desert pack\'s rocks keep their own colour, not the palette\'s over it) (petalGlow 0–1: blossom keeps its light in the shade) (rocks: false — no scattered rocks or outcrops, e.g. a lowland city park); layout "forest-edge" for continuous forest; ([colombia 2] zones.high { aboveM, overM, cover, ground, cards }: the plants and the turf\'s colour above a height, a páramo) "zones": species by elevation band and aspect from a pack (data-driven mountain planting)' },
  water: { type: 'object', tool: T + 'materials/surfaces.js', keys: ['style', 'lakeReachM', 'nearRouteM', 'mirror'], doc: '"lake" style: ripples and treeline reflection, no surf' },

  // road and roadside
  road: { type: 'object', tool: T + 'materials/road-surface.js', keys: ['surface', 'zones', 'markings', 'trail', 'centre', 'edges', 'pavedM', 'stretches', 'shoulder', 'coPassing', 'tint', 'soil', 'lines'], doc: 'road surface by stretch: ([km18 feel] coPassing [[fromM, toM]], markings co: double continuous yellow except on these stretches) (shoulder: { keep: ["sett", "paving"], minPavedM, hideRidden, pathCurbs } — "de": those stretches keep the pavement strip, paved the same way; hideRidden: a street the route rides on, no wider than road and strip, is not drawn again beside it; pathCurbs false: no corner sidewalks where the route through a junction is not an asphalt street); fresh, worn, patched, chip seal, frost-heaved, brick, cobble (granite setts) …; markings "eu": white dashed centre and edges; "fr": French rules in metres (T1 centre, T2 edges, solid on blind bends, villages); "de": German streets by stretch (stretches: [{ fromM, toM, surface: asphalt|park|cycle|gravel|paving|sett|cobble, pavedM, centre: "dash" }]: a white Leitlinie 3/6 m, no edge lines, the strip past pavedM cut away); trail: { surface, zones } for a city route\'s trail stretches' },
  brickStreets: { type: 'object', tool: T + 'city/city.js', keys: ['osm', 'minGrade', 'classes', 'minLengthM', 'style', 'pedestrian'], doc: 'city: brick-paved streets — the ones OSM tags brick, sett or paving stones, and steep residential streets (minGrade); style "sett": light grey small setts instead of red brick; pedestrian: true — every pedestrian street too' },
  roadAlign: { type: 'object', tool: 'js/world/toolbox/core/road-align.js', keys: ['curve', 'streets', 'bankM', 'turns'], doc: 'smooth the route (curve: Catmull-Rom centre line; turns: { minRadiusM, maxShiftM, marginM, stepDeg } eases too-tight turns and cuts the road finer there) and, in a city, street profiles' },
  roadside: { type: 'array', tool: T + 'roadside/guardrail.js', keys: ['fromM', 'toM', 'side'], doc: 'post-and-rail guardrail stretches' },
  verge: { type: 'object', tool: T + 'roadside/verge.js', keys: ['markers', 'poles', 'posts', 'debris', 'reachM', 'rails'], doc: 'mile markers, snow poles, delineators, rockfall' },
  signs: { type: 'array', tool: T + 'roadside/details.js', keys: ['atM', 'side', 'label', 'subtitle', 'direction', 'lateralM', 'kind', 'symbol'], doc: 'guide, warning, DEC and diamond signs' },
  lookouts: { type: 'array', tool: T + 'roadside/details.js', keys: ['atM', 'side', 'widthM', 'lengthM', 'style'], doc: 'turnouts / overlooks beside the road (style \'concrete\': a poured pad and balustrade; \'asphalt\': a car park with painted bays)' },
  cityBlocks: { type: 'object', tool: T + 'city/city-blocks.js', keys: ['dusk', 'chunkM', 'sky', 'zones', 'infill', 'special', 'landmarks', 'trains', 'far', 'streetLight', 'areas', 'sights', 'reliefM', 'shadows', 'skyline', 'oneSigns'], doc: '[tokyo marquee] a modern city: every building from its own outline on the map, drawn by one facade shader (rooms behind lit windows); in place of frontRow, buildingKit and farCity; streetLight: how strongly shops and lamps light the street (toolbox/city/street-light.js); areas: grounds whose buildings stay low ({ kind, maxM, pts: [[lat, lon]], drop }); sights: views kept open ({ atM, lat, lon, halfDeg, underDeg })' },
  street: { type: 'object', tool: T + 'city/tokyo-street.js', keys: ['zones', 'lamps', 'cars', 'fences', 'items', 'roofs', 'signals', 'escort', 'every', 'kit'], doc: '[tokyo, second pass] what stands in a city street, one draw for all: kerbside and wall-side sets by stretch, lamps, parked cars, fences and gates, named things at a metre, rooftop plant; escort: the race motorbike, m ahead (models: tools/blender/nippon/tokyo_street.py)' },
  sakura: { type: 'object', tool: T + 'vegetation/sakura-grove.js', keys: ['rows', 'carpet', 'rafts', 'uplight'], doc: "[tokyo's park] old cherries in full flower over the road (trees and blossom sheet: tools/blender/nippon/tokyo_sakura.py), petals fallen on road and grass, rafts of them on the water" },
  company: { type: 'number', tool: T + 'life/race-riders.js', doc: '[tokyo, second pass] how many riders share the road when no race is on (not on Light)' },
  parkGrounds: { type: 'object', tool: T + 'landscape/park-grounds.js', keys: ['file', 'reachM', 'treeScale', 'path', 'bridle', 'plaza', 'drive', 'leaves', 'leafDensity', 'leafReachM', 'edgeReachM'], doc: '[central park] a city park\'s own trees, one by one, and its paths over the lawns (the file: tools/centralpark_park.py)' },
  avenue: { type: 'object', tool: T + 'roadside/avenue.js', keys: ['stretches', 'junctions', 'crossings', 'scramble', 'lawns', 'lawn', 'gravel', 'asphalt', 'walk', 'kerb', 'stone', 'paint', 'runLine', 'bankM', 'chunkM', 'smooth', 'leaves', 'leafFrom', 'leafTo'], doc: '[tokyo marquee] the lanes, kerbs, pavements, crossings and junctions beside the ridden road' },
  streetPeople: { type: 'object', tool: T + 'life/street-people.js', keys: ['zones', 'look', 'seed'], doc: '[tokyo marquee] the game\'s figures walking the pavements: zones [{ fromM, toM, side, per100, jog, walk: [from, to] }], look: randomLook\'s options' },
  farCity: { type: 'object', tool: T + 'landmarks/far-city.js', keys: ['box', 'cellM', 'clearM', 'file', 'cores', 'maxBlocks', 'tiers', 'lowBlocks', 'landmarks', 'floorM', 'storeys', 'keepOut', 'mansard', 'walls', 'dusk'], doc: 'a distant city below the climb: WorldCover blocks (tools/build_far_city.py) and its hills\' landmarks' },
  viewLanes: { type: 'array', tool: 'js/world/stylized-terrain.js', keys: ['fromM', 'toM', 'widthM', 'lat', 'lon'], doc: '[japan] stretches (or a point: lat, lon) where the trees stand back widthM from the road, for a view down it' },
  finishView: { type: 'object', tool: 'js/world/world.js', keys: ['coastM', 'lane', 'turnDeg', 'bearingDeg', 'side', 'swingS', 'liftM', 'summaryDelayS', 'viewDeg', 'clear', 'pushM', 'pitchDeg', 'holdS', 'brakeMps2', 'arcM', 'arcUpM'], doc: 'a point-to-point finish: the roll-out eases to a lane and turns the bike toward the view; once stopped the camera swings to it apart from the bike, then the summary' },
  roadStub: { type: 'object', tool: 'js/world/stylized-terrain.js', keys: ['lengthM', 'liftM', 'path', 'markings'], doc: 'the road drawn on past a one-way stage\'s end, its corridor cleared' },
  coastRocks: { type: 'boolean', tool: T + 'roadside/details.js', doc: 'false: no shoreline rocks or sea stacks (an inland road)' },
  seaStacks: { type: 'array', keys: ['atM', 'offshoreM', 'widthM', 'heightM'], doc: 'coast: rocks offshore' },
  poles: { type: 'object', tool: T + 'structures/settlement.js', keys: ['side', 'spacingM', 'lateralM', 'fromM', 'toM', 'style', 'where'], doc: 'utility poles with wires, by houses and fields (where "all": all along); style: structures/utility-poles.js' },

  // structures
  towns: { type: 'array', tool: T + 'structures/settlement.js', keys: ['name', 'fromM', 'toM', 'setbackM', 'spacingM', 'skip'], doc: 'villages facing the road (forest-edge layout)' },
  camps: { type: 'any', tool: T + 'structures/settlement.js', doc: 'lakeside camps, docks and boats' },
  bridges: { type: 'array', tool: T + 'structures/arch-bridges.js', keys: ['fromM', 'toM', 'name', 'creek', 'arch', 'style', 'side', 'halfM', 'towers', 'anchors', 'hangerM', 'colors', 'piers', 'haunchM'], doc: 'bridges by distance; [norway] style "haunch": a box girder deepening to its piers [atM] under steel rails; [japan] style "strait": a great suspension bridge (structures/strait-bridges.js) — towers [{ atM, topM }], anchors [atM]; arch: open-spandrel concrete arch' },
  bridgeRanges: { type: 'array', keys: ['name', 'fromM', 'toM', 'depthM', 'lateralM'], doc: 'authored bridge decks' },
  bridgeColors: { type: 'object', keys: ['structure', 'rail'], doc: 'bridge colours (masonry for stone)' },
  subway: { type: 'object', tool: T + 'structures/subway.js', keys: ['kit', 'note', 'tunnelLit', 'heads', 'platforms'], doc: 'a light-rail tunnel with a lit cycle path beside the tracks, platforms, escalators (assisted conveyors) and headhouses, along the city data\'s routeUnderground / routeConveyors / subway; or (heads, platforms: tools/bake_subway_heads.mjs) only the stations\' headhouses, for a neighbouring area that rides past them on the street (F123)' },
  mountainRoad: { type: 'object', tool: T + 'structures/mountain-road.js', keys: ['culverts', 'chevrons', 'guardwalls', 'tunnels', 'waterfalls', 'buildings', 'parking', 'snowbanks'], doc: 'mountain road structures: masonry guardwalls, tunnels with galleries, arches, waterfalls, culverts, lodges, snowbanks' },

  // life
  traffic: { type: 'object', tool: T + 'life/traffic.js', keys: ['perMinute', 'mix'], doc: 'two-lane traffic; 4/min is light' },
  life: { type: 'object', tool: T + 'life/', keys: ['kit', 'lighthouses', 'cattle', 'moments', 'goats', 'bighorn', 'marmots', 'squirrels', 'bears', 'ducks', 'ravens', 'eagles', 'cows', 'sheep', 'deer', 'name', 'movers', 'birds', 'smallBirds', 'gulls'], doc: 'wildlife (mountains) or coast life (birds, cattle, lighthouse); "kit" picks one explicitly; deer: mule deer herds; movers: moving moments (toolbox/life/moments.js via life/map-life.js — ferry, boats, gliders, balloons, flock, spouts; points as [lat, lon] or { atM, side, lateralM })' },
  sound: { type: 'any', tool: null, doc: 'what should be heard where: { rules, base, sources } — kept as notes; nothing plays it since the synthesized soundscape was removed (19 Dec 2026)' },
  crowdShadows: { type: 'boolean', tool: T + 'city/life.js', doc: '[osn-v5] false: pedestrians, visitors and the race-day front row cast no live shadow (default true)' },
  shaderWarm: { type: 'boolean', tool: 'js/world/world.js', doc: '[osn-v5] true: while riding, compile the programs of streamed-in scenery ahead with compileAsync (core/shader-warm.js) instead of at their first draw' },
  levelPads: { type: 'array', tool: 'js/world/toolbox/city/landscape.js', doc: '[osn-v5] [{ lat, lon, ring: [[east, north] m], y?, padM? }]: ground levelled under a hero\'s outline (to y, else the mean of its corners) and eased back over padM (not within 5-9 m of the route\'s road), so a rigid kit piece stands level on a slope' },
  reflectorPosts: { type: 'boolean', tool: T + 'roadside/details.js', doc: 'false: no white reflector posts every 90 m (the verge kit has the road\'s own delineators)' },
  cliffRocks: { type: 'object', tool: T + 'roadside/details.js', keys: ['fromM', 'toM', 'everyM', 'reachM', 'minSlope', 'density', 'scale', 'color'], doc: 'outcrops set into the steep faces beside the road (a height field draws a sheer face as a few smooth triangles): every everyM, out to reachM, where steeper than minSlope' },
  switchbacks: { type: 'boolean', tool: T + 'landscape/real-terrain.js', doc: 'real terrain: one bank between close legs of a switchback, the inside of tight turns at the lower level (Alpe d\'Huez)' },
  hairpinWalls: { type: 'object', tool: T + 'structures/hairpin-walls.js', keys: ['minDropM', 'parapetM', 'color', 'skip', 'courses'], doc: 'dry-stone retaining walls under the upper leg of close switchbacks' },
  groundMesh: { type: 'object', tool: 'js/world/stylized-terrain.js', keys: ['fineCells', 'easeM', 'riseM', 'fineRoad', 'fineRanges', 'pathsInBank', 'pathsInBankWhy'], doc: 'cells across the finest 96 m ground patch (16 = 6 m; 32 = 3 m for hairpin roads); a city: only along fineRanges [{fromM, toM, why}] of the route (a road cut into a steep hillside); pathsInBank: a city\'s paths and sidewalks beside the route\'s road (past its shoulder) keep the ground off them within the route\'s bank too (city/landscape.js)' },
  raceDay: { type: 'object', tool: T + 'life/race-day.js', keys: ['look', 'crowd', 'camps', 'barriers', 'kom', 'kmToGo', 'flammeRouge', 'finishM', 'helicopter', 'noCrowd', 'paint', 'paintWords', 'spray', 'paintSeed', 'paintInks', 'paintLogos', 'paintClean', 'fanShirts', 'labels', 'flags', 'startM', 'peopleReachM', 'cardReachM', 'campReachM', 'banners', 'perches'], doc: 'race day: crowds, flags, camper vans, barriers, banners, finish gantry, TV helicopter (no traffic); banners: false — no banners or finish gantry' },
  eventDay: { type: 'object', tool: T + 'life/event-day.js', keys: ['name', 'taglines', 'startM', 'crowd', 'banners', 'kmBoards', 'closures', 'marshals', 'peopleReachM', 'cardReachM', 'crowdFromM', 'flags', 'barriers', 'camps'], doc: '[osnabrueck] a city on event day (taglines: the three event-banner lines under the name, e.g. place, distance, motto — shared code carries no city words): crowd-control barriers across every side street the route meets (red-white boards, closed signs and hi-vis marshals at the big ones), the start/finish gantry at startM, km boards both ways, banners across the road at banners [m], and the race-day crowd by stretch (crowd: [{ fromM, toM, perM, rows }]) on the city\'s free ground; flags: the crowd\'s flag palette (race-day.js entries), barriers and camps: the race-day kit\'s crowd barriers and tents (camps[].kinds) by stretch' },
  visitors: { type: 'object', tool: T + 'life/visitors.js', keys: ['spots', 'lookouts', 'walking', 'kids', 'dogs', 'strollers'], doc: 'people at overlooks and sites' },

  // city kit (authored-city)
  extrasFile: { type: 'string', tool: T + 'landmarks/osnabrueck/extras-station.js', doc: '[osn pass 4] OSM features the Hauptbahnhof, Schlossgarten and Schoeller-east heroes place (tools/osnabrueck/extras_osm.py): loaded into scene.extras' },
  cityData: { type: 'string', tool: T + 'city/city.js', doc: 'city data (tools/build_city.py)' },
  cityLod: { type: 'object', tool: T + 'city/city.js', keys: ['flatM', 'treeM', 'why'], doc: 'a city\'s far cut (draw calls): its sectors\' streets, sidewalks and paths drawn only within flatM of the camera, its street trees within treeM (default: all drawn)' },
  origin: { type: 'object', keys: ['lat', 'lon'], doc: 'a city of areas (PLAN 5.4): the city\'s shared frame — every area is projected around this point (js/world/world.js)' },
  streetKit: { type: 'object', tool: T + 'city/street-kit.js', keys: ['fromM', 'toM', 'rangeM', 'parkTrees', 'zones', 'clearRouteCrossings', 'labels', 'treeClear', 'treeClearWhy'], doc: 'facades, furniture, street trees; labels "de": German shop signs; treeClear: parked cars and mapped fences, walls and hedges keep clear of street-tree trunks' },
  mainStreets: { type: 'array', keys: ['name', 'fromM', 'toM'], doc: 'city main streets' },
  pondBanks: { type: 'array', tool: T + 'city/landscape.js', doc: 'a city: stretches of the route [{fromM, toM, clearM, slope, reachM, why}] where a pond (a river far below its banks) beside it gets a sloped bank down from the road (level out to clearM from its centre, then down at slope), not a basin cut at its mapped edge' },
  groundBridges: { type: 'array', tool: T + 'city/landscape.js', doc: 'a city: stretches of the route [{fromM, toM, why}] where the map\'s route bridges are drawn as ground (no deck, no ground lowered under it): a walkway hung on a river\'s wall, a path on a structure at the ground\'s level' },
  junctions: { type: 'any', tool: T + 'city/junctions.js', doc: 'junction planning ([osn-g] hideUnderRoad: junction-surface triangles wholly under the route\'s road are not drawn, city/junction-mesh.js)' },
  riverfront: { type: 'object', tool: T + 'city/riverfront.js', keys: ['maxGapM', 'spans', 'waterSteps'], doc: 'river walls, steps, trails' },
  riverFlow: { type: 'object', doc: 'river flow directions' },
  qcAccept: { type: 'array', doc: 'course QC warnings reviewed and accepted: [{check, fromM, toM, why}] (reported as info)' },
  ledge: { type: 'array', tool: T + 'landscape/real-terrain.js', keys: ['fromM', 'toM', 'benchM', 'wall', 'wallM', 'drop', 'dropM'], doc: '[peru-bolivia] a road cut into a cliff: the ground rises straight from its inner edge and falls from its outer one' },
  rideLight: { type: 'array', tool: 'js/world/world.js', keys: ['fromM', 'toM', 'to'], doc: '[peru-bolivia] the light eased to another along the ride (metres ridden): to: { elev, az, top, horizon, sun, sunI, hemiSky, hemiGround, hemiI, exposure }; live light only' },
  treeRows: { type: 'array', tool: T + 'vegetation/tree-rows.js', keys: ['fromM', 'toM', 'everyM', 'lateralM', 'sides', 'species', 'scale', 'gap', 'rows', 'rowM', 'latToM'], doc: '[france] planted rows beside a route scene\'s road (an avenue\'s planes, poplars): species are the pack\'s tree names; never in a road or a house' },
  routeTrees: { type: 'array', keys: ['fromM', 'toM', 'spacingM', 'offsetM', 'sides'], doc: 'street trees along the route' },
  bridgeFrames: { type: 'object', tool: T + 'city/bridges.js', doc: 'city bridge frames by name' },
  bridgeDecks: { type: 'object', tool: T + 'city/bridges.js', keys: ['fullLength', 'lampGaps', 'why'], doc: '[osn-g] a city: fullLength — a route bridge\'s deck reaches its mapped end (else it stops up to 5 m short); lampGaps — deck railings stop either side of the lamp posts standing on them' },
  lamps: { type: 'object', tool: T + 'city/city.js', keys: ['clearHeroesM', 'why', 'unlit'], doc: '[osn-g] a city\'s lamp posts: clearHeroesM — none on a hero\'s plan or within this of its walls (the heroes list their plans: out.plans); [osn-v2a] unlit: [{ fromM, toM, why }] — no route lamps along these stretches (OSM lit=no: park and forest paths)' },
  routeWoods: { type: 'object', tool: T + 'vegetation/route-woods.js', keys: ['areasFile', 'areas', 'stretches', 'reachM', 'cellM', 'vergeM', 'pathHalfM', 'keep', 'views', 'mix', 'turn', 'crowdVerge', 'floor', 'nearM', 'note'], doc: '[osn-v2a] broadleaf woods along a route\'s park and forest paths from the map\'s land use (wood dense, the park lighter, never on open land), the water\'s edge alder and willow with view windows, tunnel stretches whose crowns meet over the path; grown models near (nearM), cards beyond' },
  glasshouses: { type: 'array', tool: T + 'structures/glasshouse.js', keys: ['name', 'origin', 'yawDeg', 'seed', 'pathM', 'padM', 'floorDropM', 'walkM', 'gardenM', 'doorM', 'panelM', 'ribM', 'frameM', 'footprint', 'gardenBox', 'rooms', 'partitions', 'themes', 'plazas', 'features', 'art'], doc: 'conservatories the route rides through (city): glass rooms (barrel ranges, a domed palm court) in their own u/v frame, doors where the route crosses a wall, the floor following the path, themed instanced planting in peak bloom, hanging glass art, water; the ground levelled under the footprint' },
  heroes: { type: 'array', tool: T + 'city/heroes.js', keys: ['model', 'name', 'lat', 'lon', 'heightM', 'bodyM', 'radiusM', 'rebuilt', 'traced', 'turnDeg', 'halfM', 'annex', 'wintergarden', 'obelisk', 'who', 'faceLat', 'faceLon', 'scale', 'yawDeg', 'lengthM', 'drape', 'nudgeMaxM', 'pieceTris', 'dy'], doc: 'landmark buildings' },
  hotspots: { type: 'array', keys: ['name', 'lat', 'lon', 'radiusM'], doc: 'busy places (more people)' },
  overlooks: { type: 'object', keys: ['fromM', 'toM', 'count', 'spacingM', 'toward', 'look'], doc: 'city overlooks' },
  views: { type: 'array', keys: ['name', 'atM', 'rangeM', 'cam', 'look'], doc: 'named views' },
  stadiumShapes: { type: 'object', tool: T + 'city/bridges.js', doc: 'stadium footprints' },
  stadiumKit: { type: 'object', tool: T + 'structures/stadium.js', doc: '[7.8] stadiums ridden through (tools/build_stadiums.py): footprint, field, the ride\'s escalator, concourse and ramp; game on' },
  fountain: { type: 'object', keys: ['lat', 'lon', 'radiusM'], doc: 'fountain' },
};

// old names → toolbox names
export const FIELD_ALIASES = { kitExtensions: 'packs', glacier: 'mountainRoad' };

/** Map old field names onto the toolbox's names (in place; returns the scene). */
export function normalizeScene(scene) {
  if (!scene || typeof scene !== 'object') return scene;
  if (scene.kitExtensions && !scene.packs) scene.packs = scene.kitExtensions.map((n) => packId(n) || n);
  if (scene.packs) scene.packs = scene.packs.map((n) => packId(n) || n);
  if (scene.glacier && !scene.mountainRoad) scene.mountainRoad = scene.glacier;
  delete scene.kitExtensions; delete scene.glacier;
  return scene;
}

/** Which life kit a scene uses: life.kit, else wildlife on real mountains and coast life on a real coast. */
export function lifeKit(scene, landscape) {
  if (!scene.life) return null;
  return scene.life.kit || (landscape.mountain ? 'wildlife' : landscape.real ? 'coast' : null);
}

// [blocks] The free-ride road-graph maps' JSON ("bikefree-graph-1": routes/cities/<id>.json, written by
// tools/build_pgh.py from tools/city/<id>.json) shares the toolbox's rules: its "profile" (toolbox/map-profile.js:
// CNY's and SKAN's rules are the defaults) and its "effects" (the same registry as a scene's "effects").
export const GRAPH_FIELDS = {
  profile: { type: 'any', tool: T + 'map-profile.js', doc: 'the map\'s rules: a preset ("upstate" — the default — or "city") or { preset, …overrides }' },
  effects: { type: 'object', tool: T + 'effects/index.js', keys: SCENE_FIELDS.effects.keys, doc: 'the shared graphics effects' },
};

/** Problems with a graph map's toolbox fields (empty: fine). */
export function lintGraphMap(json, { presets, effects }) {
  const out = [];
  const p = json.profile;
  const preset = typeof p === 'string' ? p : p?.preset;
  if (p != null && typeof p !== 'string' && typeof p !== 'object') out.push('profile: must be a preset name or an object');
  if (preset && !presets[preset]) out.push(`profile: unknown preset "${preset}"`);
  for (const k of Object.keys(json.effects || {})) if (!effects[k]) out.push(`effects: unknown effect "${k}"`);
  return out;
}
