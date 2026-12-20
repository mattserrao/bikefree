// PGH's city (claude/pgh-assets-plan.md, user 21 Nov: "proceed on all phases"): the Pittsburgh map's buildings, trees
// and street furniture over the whole PGH network, streamed by the graph world's tiles. tools/pgh_city.py makes the
// data with the Pittsburgh map's own extraction (routes/cities/pgh-city.json); this draws it with the Pittsburgh map's
// own builders, through the CityScene stand-in the landmarks already use (js/world/graph-heroes.js):
//   buildings   CityScene._chunkJob — the facade shader (brick, stone, metal, windows lit at night, shop rows), the
//               rooftops — and the building kit (planned sector by sector: the pittsburgh-rowhouse and pittsburgh-frame homes,
//               their porches, steps and yards near the rider)
//   trees       the tree engine (toolbox/vegetation/tree-engine.js, the northeastern hardwood kit): on the map's trees,
//               along the streets, in the yards and parks, in the woods and hedgerows (_ruralTrees)
//   furniture   the street kit's pieces (FURNITURE: signals, bus stops and shelters, benches, hydrants, bike racks,
//               bins, bollards, stop signs…) where OSM maps them; the city's street lamps along the urban streets and
//               the riverwalks; car parks with parked cars; parked cars along the main streets; fences, walls,
//               hedges, retaining walls, guard rails and jersey barriers
// and the land cover itself (landAt, a texture for the ground shader) and what each edge is made of (edgeInfo).
//
//   const c = new GraphCity(world, heroes, index); await c.loadLand()   → c.stream(cx, cz, ms) (sectors fetched as the rider nears them), c.tick(cam)
import { BK_TIME } from './toolbox/structures/buildings/facade-material.js';
import { planBocage, hedgePlants, drawBocage } from './toolbox/landscape/bocage.js';   // [Long Valley visual pass, 9 Dec] the bocage
import * as THREE from '../../vendor/three.js';
import { litMaterial } from './toolbox/materials/lit.js';
import { MeshBuilder, hash } from './toolbox/core/mesh-builder.js';
import { ParkedCars, pickCar, carMaterial, carGroundPose, contactShadowMaterial } from './toolbox/life/figures/cars.js';
import { Herds } from './toolbox/life/figures/animals.js';
import { cellKey, freezeMatrix } from './graph-world.js';
import { inRing } from './graph/poly.js';
import { gpuOnly } from './graph/mesh.js';
import { makeKitAdapter } from './graph/kit-adapter.js';
import { MOBILE } from './graph/device.js';
import { drain, runSlice, due } from './toolbox/core/jobs.js';
import { planBuildingKitJob, makeStreetIndex } from './toolbox/structures/buildings/kit.js';
import { withSurfaceDetail } from './toolbox/materials/surface-detail.js';
import { grassCard, grassMaterial, CARD } from './toolbox/landscape/grass-cards.js';
import { MAP_KINDS, FARM_CODES } from './toolbox/structures/building-engine.js';   // [blocks] one front door (buildBuilding: graph/kit-adapter.js)
import { villageFurniture } from './toolbox/city/village-street.js';
import { planFrontYard, drawFrontYard } from './toolbox/city/front-yards.js';
import { FURNITURE, makeFacadeDresser } from './toolbox/city/street-kit.js';
import { farmBuilding } from './toolbox/city/cny-farms.js';
import { GraphLife } from './toolbox/city/graph-life.js';
import { TreeEngine, LEAF_INK, LEAF_UNDER, PETAL_GLOW } from './toolbox/vegetation/tree-engine.js';
import { plantTile } from './toolbox/vegetation/planting.js';   // [blocks]
import { planHomestead, drawHomestead, drawHomesteadJob, driveStrips, nearDrive } from './toolbox/city/homesteads.js';
import { skanCrop, cropMaterial, cropCardsJob, bale, roundBale, verge, bay, farmStand, hayWagon } from './toolbox/landscape/farm-kit.js';
import { makeUpstateTrees, fallVariant, pickVariant } from './toolbox/vegetation/upstate-trees.js';
import { OldGrowth } from './toolbox/vegetation/old-growth.js';
import { planParkPlanting } from './toolbox/vegetation/park-planting.js';
import { profileY, ditchFits, ditchGeometry, DITCH_DESERT, DITCH_BRETON, culvertEnd, goldenrod, laceAndChicory, tallGrass, cattails, utilityPole, wires, scrubClump, sageClump, roadSign, delineator, mileMarker } from './toolbox/landscape/roadside-ny.js';
import { CANAL, canalAt } from './toolbox/landmarks/cny-landmarks.js';
import { DESERT_COMMUNITIES, pickShrub, desertCommunity as desertCommunityOf } from './toolbox/vegetation/desert-communities.js';   // [plants phase 4]
import { ROAD_LIFT } from './pose.js';

// (9 is the toolbox's pond; 10–12: a rural map's fields from WorldCover — tools/pgh_city.py rural_land, SKAN;
// 20–29: CNY's fields — 20-23 corn and 24-27 grain by the rows' heading, 28 hay, 29 farmyard: pgh_city.py "the country")
export const LAND = { paved: 0, grass: 1, woods: 2, water: 3, building: 4, sand: 5, plaza: 6, outside: 7, yards: 8, crops: 10, pasture: 11, wetland: 12,
  corn: 20, grain: 24, hay: 28, farmyard: 29,
  // 30–33: an old-growth hero area's own (tools/cny_forest.py: Camillus Forest Unique Area) — old growth, its woods,
  // its tall meadows, the blowdown; dressed by toolbox/vegetation/old-growth.js
  oldGrowth: 30, ogForest: 31, ogMeadow: 32, ogBlowdown: 33,
  // 40–42: the red-rock desert's (Out West): pinyon-juniper benches, sagebrush flats, bare slickrock
  pj: 40, sage: 41, slick: 42 };
const TILE = 400;
const WANT_STEP = 50;   // m the camera goes before stream() sorts its tiles again ([review 27 Nov])
// how far the city is built, by quality (Low: phones)
const VERGE_IN = 260, VERGE_OUT = 420;
/** Phones and tablets (user, 23 Nov: "even on high performance on mobile, the game should not run out of memory"):
 *  the city's tiles built no farther than Light's at any quality — the fog closes in a little sooner. */
export { MOBILE };   // ([review 27 Nov] W15: one copy, js/world/graph/device.js)
const capReach = (q) => (MOBILE ? { ...q, near: Math.min(q.near, 1300), far: Math.min(q.far, 1800) } : q);
/** Smooth value noise in [0, 1] (the verges' slow patches). */
/** [tester feedback 29 Nov] A cover's colour as the ground draws it (graph-ground.js bfLand's mid tones, sRGB): the
 *  ditch strip's outer edge blends into it. */
const EDGE_TONE = (c) => c === 2 ? '#5a4630' : c === 0 ? '#76736c' : c === 8 ? '#6d8e48' : c === 12 ? '#5b6a3a' : c >= 20 && c <= 23 ? '#7c7342' : c >= 24 && c <= 27 ? '#b49c62' : c === 28 ? '#93a04a' : c === 29 ? '#8e7c60' : c === 11 ? '#6f8c42' : '#6b8a40';
const vnoise = (x, z) => {
  const i = Math.floor(x), j = Math.floor(z), u = x - i, v = z - j, f = (t) => t * t * (3 - 2 * t), H = (a, b) => hash(a * 127.1 + b * 311.7);
  const a = H(i, j), b = H(i + 1, j), c = H(i, j + 1), d = H(i + 1, j + 1), fu = f(u), fv = f(v);
  return a + (b - a) * fu + (c - a) * fv + (a - b - c + d) * fu * fv;
};   // the verges' grass and brush: built within, dropped beyond (m from a tile's edge)
/** [open items, 6 Dec] how far a tile's small detail is drawn (m, the camera to the tile's edge — city.js lods()). */
const DETAIL_M = [[/^Driveways /, 450], [/^Wires /, 550], [/^Ditches /, 550], [/^Lamps /, 650], [/^Parked cars far /, 800], [/^Street furniture /, 1000]];
const REACH = { low: { near: 1300, far: 1800, trees: 0.6, treeNear: 450 }, balanced: { near: 2300, far: 3100, trees: 1, treeNear: 750 }, high: { near: 2300, far: 3100, trees: 1.2, treeNear: 900 }, ultra: { near: 2600, far: 3500, trees: 1.4, treeNear: 1100 } };
const CAR_HI = 40;              // m: parked cars at the kit's hi LOD within this of the camera (each car by its own distance)
const CAR_LO = 150;             // m: the lo LOD within this, the far LOD beyond
const ANIMAL_M = 480;           // m: farm animals drawn within this             // m: the kit's detailed cars within this
const PROXY_MAT = new THREE.MeshStandardMaterial({ color: '#000000' });
/** One mesh of every tree's crown (an ellipsoid; a cone for the conifers) and trunk, for the bake only: on no camera
 *  layer (the bake draws it on its own), static (bake: true). */
// (the stutter, 23 Nov: it cloned three geometries per tree and spread their arrays into one — up to ~100 ms a tile in
//  one go; now it writes straight into one array from the shapes' own triangles, and yields as it goes)
const PROXY_SHAPES = (() => {
  const tris = (g) => (g.index ? g.toNonIndexed() : g).attributes.position.array;
  // (lighter, user 23 Nov — "should not run out of memory": an octahedron crown, a 4-sided cone, a trunk with no top or bottom;
  //  no normals — the bake reads only where they stand: ~110 MB on High, streamed out to 2.3 km, now about a third)
  const trunk = new THREE.CylinderGeometry(.6, .6, 1, 4, 1, true).translate(0, .5, 0);
  return { blob: tris(new THREE.OctahedronGeometry(1, 0)), cone: tris(new THREE.ConeGeometry(1, 1, 4).translate(0, .5, 0)), box: tris(trunk) };
})();
function* treeProxiesJob(trees, kit, out) {
  const S = PROXY_SHAPES;
  let n = 0;
  for (const t of trees) if (kit[t.sp]) n += (/pine|hemlock|spruce/.test(t.sp) ? S.cone.length : S.blob.length) + S.box.length;
  if (!n) return;
  const pos = new Float32Array(n);
  let k = 0;
  const put = (src, sx, sy, sz, x, y, z) => { for (let q = 0; q < src.length; q += 3) { pos[k++] = src[q] * sx + x; pos[k++] = src[q + 1] * sy + y; pos[k++] = src[q + 2] * sz + z; } };
  for (let i = 0; i < trees.length; i++) {
    if ((i & 255) === 0 && due()) yield;
    const t = trees[i], sp = kit[t.sp]; if (!sp) continue;   // (the understory: too low to matter)
    const h = sp.h * (t.sy ?? t.s), r = sp.r * t.s;
    if (/pine|hemlock|spruce/.test(t.sp)) put(S.cone, r * .8, h * .92, r * .8, t.x, t.y + h * .08, t.z);
    else if (t.sp === 'snag') put(S.blob, r * .2, h * .2, r * .2, t.x, t.y + h * .5, t.z);   // (a dead tree: its bare limbs, a little shade)
    else put(S.blob, r * .82, h * .3, r * .82, t.x, t.y + h * .62, t.z);
    const w = Math.max(.35, r * .1); put(S.box, w, h * .5, w, t.x, t.y, t.z);
  }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.computeBoundingBox(); geo.computeBoundingSphere();
  const mesh = new THREE.Mesh(geo, PROXY_MAT);
  mesh.name = 'Tree shadow proxies'; mesh.layers.mask = 0; mesh.userData.bake = true; mesh.castShadow = false; mesh.frustumCulled = false;
  out.mesh = mesh;
}
const KIT_CFG = { detailM: 150, dressingM: 80, detailReachM: 550,
  styles: [{ preset: 'pittsburgh-rowhouse', kinds: ['rowhouse'] }, { preset: 'pittsburgh-frame', kinds: ['house', 'barn', 'shed'] }] };
/** Each road-graph city's homes (CNY: the suburbs' ranches and colonials, the villages' older houses, the farmhouses:
 *  presets.js cny-*; tools/pgh_city.py's zones give kinds 23 and 20). */
// (Out West: half the homes adobe, town and country — user, 26 Nov 2026; the shares pick by the building's place)
const OUTWEST_STYLES = [{ preset: 'kanab-pueblo', kinds: ['house', 'village-house'], share: .5 }, { preset: 'kanab-adobe-ranch', kinds: ['barn', 'shed'], share: .2 },
  { preset: 'kanab-pioneer', kinds: ['village-house'] }, { preset: 'kanab-barn', kinds: ['barn', 'shed', 'farmhouse-ny'] },
  { preset: 'kanab-western', kinds: ['house', 'rowhouse'] }];
export const KIT_STYLES = { cny: [{ preset: 'cny-village', kinds: ['village-house'] }, { preset: 'cny-farmhouse', kinds: ['farmhouse-ny', 'barn', 'shed'] },
  { preset: 'cny-suburban', kinds: ['house', 'rowhouse'] }],
  // SKAN: the same upstate styles; its houses are sorted at load (_addSector: a house by a barn is a farmhouse, one
  // among many close neighbours a village house)
  skan: [{ preset: 'cny-village', kinds: ['village-house'] }, { preset: 'cny-farmhouse', kinds: ['farmhouse-ny', 'barn', 'shed'] },
    { preset: 'cny-suburban', kinds: ['house', 'rowhouse'] }],
  // Out West's Kanab (user, 26 Nov: "restyle", mixed and true to Kanab): ranch homes in stucco, brick and the odd
  // sandstone or siding; the pioneer brick and sandstone houses of the old town centre; pole barns in metal
  outwest: OUTWEST_STYLES };
const ROADS = new Set(['primary', 'secondary', 'tertiary', 'residential', 'alley']);
const MAIN = new Set(['primary', 'secondary', 'tertiary']);
const ROAD_RANK = { primary: 3, secondary: 2, tertiary: 1 };   // (Kanab's false fronts: which street a block faces)
const POINT_FN = { signal: 'signal', bus_stop: 'busSign', bench: 'bench', hydrant: 'hydrant', bike_rack: 'bikeRack', waste: 'waste', picnic: 'picnic',
  post_box: 'postBox', drinking: 'drinking', bollard: 'bollard', shelter: 'shelter', stop_sign: 'stopSign', bike_share: 'bikeRack' };
const u8 = (t) => Uint8Array.from(atob(t), (c) => c.charCodeAt(0)).buffer;
const V = (x, y, z) => new THREE.Vector3(x, y, z);

export class GraphCity {
  /** index: routes/cities/pgh-city.json ("bikefree-pgh-city-2"): the edges, the land cover's file, the sectors' list. */
  constructor(world, heroes, index) {
    this.world = world; this.heroes = heroes; this.host = heroes.host; this.index = index;
    const proj = world.proj, host = this.host;
    const [lat0, lon0] = index.origin, U = index.unit;
    this.local = (qa, qo) => proj.toLocal(lat0 + qa * U, lon0 + qo * U);
    this.q = capReach(REACH[world.qualityKey] || REACH.balanced);
    this.gfx = { distance: 1, trees: 1, verge: true, life: true };   // (the graphics menu: setGfx)
    this.tiles = new Map(); this.stats = { buildings: 0, trees: 0, furniture: 0, cars: 0, lamps: 0, sectors: 0 };
    this.ready = false;   // (the land cover is in)

    // ---- land cover: its box now, its codes when the file is in (loadLand)
    const L = index.land, nw = proj.toLocal(L.north, L.west), se = proj.toLocal(L.south, L.east);
    this.landBox = { x0: nw.x, z0: nw.z, x1: se.x, z1: se.z, nx: L.nx, ny: L.ny };
    this.land = null; this.landTexture = null;

    // ---- the edges: what they're made of, and a segment grid for "the road near here"
    this.surfaces = index.surfaces || ['asphalt'];
    this.edgeData = index.edges || {};
    this._segGrid = new Map();
    for (const e of world.G.edges) {
      for (let i = 0; i < e.n; i++) {
        const k = cellKey(Math.floor((e.x[i] + e.x[i + 1]) / 2 / 20), Math.floor((e.z[i] + e.z[i + 1]) / 2 / 20));
        let a = this._segGrid.get(k); if (!a) this._segGrid.set(k, (a = [])); a.push(e, i);
      }
    }

    // ---- sectors (~1.6 km): fetched as the rider nears them; their buildings join the stand-in's lists
    this.sectors = new Map();   // key → { state: 'loading' | 'planning' | 'ready' | 'failed', job }
    this.buildings = [];
    this._railZones = this._railApproaches();
    this.covered = this._landmarkCover();
    this.landmarkClear = this._landmarkClear();
    this._deckGrid = this._deckIndex();
    host.buildings = this.buildings; host.buildingChunks = new Map(); host.buildingGrid = new Map();
    host.kindColors = world.profile?.kindColors || null;   // ([maps port, 11 Dec] a map's own wall colours by footprint kind: toolbox/city/city.js)
    // a footprint reaching into a way's carriageway (at its level) isn't drawn
    host._onRoute = (b) => {
      const ring = b.ring;
      for (let i = 0; i < ring.length; i++) {
        const a = ring[i], c = ring[(i + 1) % ring.length], n = Math.max(1, Math.ceil(Math.hypot(c.x - a.x, c.z - a.z) / 2));
        for (let k = 0; k <= n; k++) {
          const x = a.x + (c.x - a.x) * k / n, z = a.z + (c.z - a.z) * k / n, r = this.roadNear(x, z, 0);
          if (r && r.d < r.half - 0.6 && !r.e._deck?.[r.i] && Math.abs(r.y - world._groundH(x, z)) < 4) return true;
        }
      }
      return false;
    };
    host._crossed = () => false;
    host.chunks = new Map(); host.sectors = new Map(); host.streetKit = null;
    this.osmTrees = new Map(); this.points = new Map(); this.lots = new Map(); this.lines = new Map();

    // ---- the building kit, planned sector by sector: the homes' fronts face the nearest PGH way
    const xs = [], zs = [], lines = [];
    for (const e of world.G.edges) {
      const pts = []; for (let i = 0; i <= e.n; i++) { pts.push({ x: e.x[i], z: e.z[i] }); xs.push(e.x[i]); zs.push(e.z[i]); }
      if (!e.bridges.some(([a, b]) => b - a >= e.n - 1)) lines.push({ pts, half: world.wOf(e) / 2 + (world.walkOf(e) || 0) + 1.5 });
    }
    host.index = { xs: Float64Array.from(xs), zs: Float64Array.from(zs), nearest: () => null };
    this.kitStreets = makeStreetIndex(lines);
    this.kitScene = { ...host.route.scene, buildingKit: { ...KIT_CFG, styles: (KIT_STYLES[world.json?.id] || (world.photo && world.profile?.photoBuildingStyles) || world.profile?.buildingStyles || KIT_CFG.styles).map((st) => (st.near ? { ...st, near: st.near.map(([la, lo, r]) => ({ ...world.proj.toLocal(la, lo), r })) } : st)) } };   // ([5 Dec] a style's "near" circles: local)   // (Kanab 26 Nov: a map's own profile styles before Pittsburgh's)
    this.kit = this._kitAdapter();
    host.buildingKit = this.kit;
    this._materials();
    // the rural maps (CNY, SKAN; user, 22 Nov): no cars — other cyclists and people walking instead
    this.rural = !!world.rural;   // (the profile's country dressing: toolbox/map-profile.js)
    this.profile = world.profile;
    if (this.profile.life === 'cyclists' || this.profile.life === 'park') this.life = new GraphLife(world, host.group, { quality: world.qualityKey, uTime: this.treeTime, park: this.profile.life === 'park' });
    // the tree engine (one for the game: toolbox/vegetation/tree-engine.js) with the northeastern hardwood kit — every
    // road-graph map (PGH's western Pennsylvania has the same trees); the rural maps in early fall, PGH in summer
    this.desert = this.profile.ground === 'desert';
    // [plants phase 0] a desert map builds only what it plants: its tree mix's species and the snag (the rest were
    // atlas rows never drawn)
    const only = this.desert ? new Set([...Object.values(this.profile.treeMix || {}).flat().map(([n]) => n)]) : null;
    // ([leaf colour by limb] CNY, SKAN, NYC and PGH (user, 29 Nov: PGH added — its early-turning species showed the
    //  same lone yellow clumps); not Out West's desert kit)
    this.treeKit = makeUpstateTrees({ trunks: this.profile.trees?.trunks || null, oldGrowth: !!world.json?.oldGrowth,   // ([trunks v2, 20 Dec] the profile's "trees": { "trunks": "v2" })
       park: !!this.profile.parkTrees, bushes: !!this.profile.understory, desert: this.desert, only, limbColour: !this.desert, shapes: !MOBILE, fallMute: !!this.profile.fallMute, shrubTurn: this.profile.shrubTurn ?? 1 });
    this.fall = this.profile.season === 'early-fall' || this.profile.season === 'peak-fall';
    this.peak = this.profile.season === 'peak-fall';   // (NYC: the canopy at its height — most trees turned)
    this.cars = this.profile.cars !== false;            // (NYC: no parked cars — the streets round the park stay empty)
    // [ride test 29 Nov] "Reduce cars in PGH by 75%": the profile's share of parked cars kept (streets, lots, drives;
    //  the city preset's .25 — map-profile.js)
    this.carKeep = this.profile.carShare ?? 1;
    // ([zwift-look] a map's near band: its trees within ~nearM m drawn as their grown leaf-cluster models, not cards)
    // ([cdb polish, 11 Dec] profile.leafInk: the leaf cards' edges inked (review item 44, "white card edges"); 0 on a map without it)
    LEAF_INK.value = this.profile.leafInk ?? 0;
    PETAL_GLOW.value = 0; LEAF_UNDER.value = this.profile.leafUnder ?? 0;   // ([cdb polish 2] the crowns' undersides in the impostor photos)
    this.forest = new TreeEngine({ releaseModels: true, renderer: world.renderer, parent: host.group, quality: world.qualityKey, uTime: this.treeTime, lights: { hemi: world.hemi, sun: world.sun }, kit: this.treeKit, near: (MOBILE ? .6 : 1) * (this.profile.trees?.nearM || 0), scene: world.scene,
      // [tree-depth 3 Dec] a map's opt-ins (CNY first): depth on the cards, more photos round each tree, the blue-noise swap
      // ([Long Valley visual pass, 9 Dec] ?look=photo: profile.photoTrees over profile.trees — the map's photo-look opt-ins)
      ...(() => { const T = { ...(this.profile.trees || {}), ...(world.photo ? this.profile.photoTrees || {} : {}) }; return {
      depthCards: !!T.depthCards, angles: T.angles || 0, blue: !!T.blueDissolve, fitCells: !!T.fitCells, evenSpecies: !!T.evenSpecies, standShade: T.standShade || 0,
      sizeBands: !!T.sizeBands, volume: T.volume || 0 }; })(),
      // (and the review's further ideas 1–6: fitted cells, the shape in the depth atlas, stand shading, far thinning,
      //  bands by size, even species — tree-engine.js constructor)
      // ([flashing, 8 Dec] ?look=photo: the far woods' cards thinned out from 1.05 to 1.55 km, where the ground paints the
      //  canopy instead (graph-ground.js), and the remaining far cards' edges steadied — steadyFar)
      thinFar: world.photo ? [1050, 1550, 1] : this.profile.trees?.thinFar || null, steadyFar: !!world.photo });
  }

  /** The land cover's codes (a gzipped file of nx × ny bytes): then the ground shader and landAt have them. */
  async loadLand() {
    const res = await fetch(new URL(`../../${this.index.land.file}`, import.meta.url));
    let bytes = new Uint8Array(await res.arrayBuffer());
    if (bytes[0] === 0x1f && bytes[1] === 0x8b) bytes = new Uint8Array(await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
    this.land = bytes;
    const L = this.landBox, tex = new THREE.DataTexture(bytes, L.nx, L.ny, THREE.RedFormat, THREE.UnsignedByteType);
    tex.magFilter = tex.minFilter = THREE.NearestFilter; tex.generateMipmaps = false; tex.unpackAlignment = 1; tex.needsUpdate = true;
    this.landTexture = tex;
    // an old-growth hero area (CNY: the Camillus Forest Unique Area): its data, then its dressing
    const ogFile = this.world.json?.oldGrowth;
    if (ogFile) {
      try { const data = await (await fetch(new URL(`../../${ogFile}`, import.meta.url))).json(); if (!this.disposed) this.oldGrowth = new OldGrowth({ world: this.world, city: this, data }); }   // [review 27 Nov] (not built for a world already gone)
      catch (err) { console.warn('old growth: not loaded', err); }
    }
    this.ready = true;
  }

  /** The sectors a tile reaches into. */
  _sectorsOf(i, j) {
    const S = this.index.sectors, out = new Set(), proj = this.world.proj;
    for (const [x, z] of [[i * TILE, j * TILE], [(i + 1) * TILE, j * TILE], [i * TILE, (j + 1) * TILE], [(i + 1) * TILE, (j + 1) * TILE]]) {
      const { lat, lon } = proj.toLatLon(x, z), key = `${Math.floor((lat - S.south) / S.dlat)}_${Math.floor((lon - S.west) / S.dlon)}`;
      if (S.list[key] !== undefined) out.add(key);
    }
    return [...out];
  }
  _requestSector(key) {
    if (this.sectors.has(key)) return;
    const st = { key, state: 'loading', job: null };
    this.sectors.set(key, st);
    fetch(new URL(`../../${this.index.sectors.folder}/s_${key}.json`, import.meta.url)).then((r) => r.json())
      .then((d) => { if (this.disposed) return; st.data = d; st.state = 'decode'; })
      .catch(() => { st.state = 'failed'; });
  }

  /** A sector's data in: its buildings into the lists (hidden under landmarks and decks), its trees and furniture by
   *  tile, and its homes' plan started (a job, run in the stream's slices). */
  *_addSector(key, st) {
    const d = st.data, host = this.host;
    const B = d.buildings, h = new Uint16Array(u8(B.h)), mh = new Uint16Array(u8(B.mh)), starts = new Uint32Array(u8(B.starts)), xy = new Int16Array(u8(B.xy));
    const mine = [];
    for (let q = 0; q < B.count; q++) {
      if ((q & 31) === 0 && due()) yield;
      const ring = []; for (let i = starts[q]; i < starts[q + 1]; i++) ring.push(this.local(xy[2 * i], xy[2 * i + 1]));
      let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity, cx = 0, cz = 0;
      for (const p of ring) { x0 = Math.min(x0, p.x); x1 = Math.max(x1, p.x); z0 = Math.min(z0, p.z); z1 = Math.max(z1, p.z); cx += p.x; cz += p.z; }
      cx /= ring.length; cz /= ring.length;
      const b = { k: this.buildings.length, ring, h: h[q] / 10, mh: mh[q] / 10, kind: B.kind[q], name: B.names[q] || '', bb: [x0, x1, z0, z1], cx, cz, sector: key };
      if (this.covered(b) || this._underDeck(b)) b.hidden = true;
      if (this.profile.hideInWater && this.world.ground && this.inWater(cx, cz)) b.hidden = true;   // (a lakefront footprint past the drawn shore)
      // [Long Valley junctions, 9 Dec] (profile.hideOnRoad) a footprint standing on a way — its middle, a corner or a wall's
      // middle on the carriageway: a house in the middle of a junction (Kerbrume's Boulevard × Rue du Faubourg)
      if (this.profile.hideOnRoad && !b.hidden && this._onWay(ring, cx, cz)) { b.hidden = true; this.stats.hiddenOnRoad = (this.stats.hiddenOnRoad || 0) + 1; }
      if (FARM_CODES.has(b.kind)) b.ownModel = 'farm';   // CNY's barns: js/world/toolbox/city/cny-farms.js (_farms), not boxes
      this.buildings.push(b); mine.push(b);
      const tk = `${Math.floor(cx / TILE)},${Math.floor(cz / TILE)}`;
      if (!host.buildingChunks.has(tk)) host.buildingChunks.set(tk, []); host.buildingChunks.get(tk).push(b);
      for (let gx = Math.floor(x0 / 40); gx <= Math.floor(x1 / 40); gx++) for (let gz = Math.floor(z0 / 40); gz <= Math.floor(z1 / 40); gz++) {
        const g = `${gx},${gz}`; if (!host.buildingGrid.has(g)) host.buildingGrid.set(g, []); host.buildingGrid.get(g).push(b);
      }
    }
    const by = (x, z) => `${Math.floor(x / TILE)},${Math.floor(z / TILE)}`;
    const put = (map, k, v) => { if (!map.has(k)) map.set(k, []); map.get(k).push(v); };
    const T = d.trees ? new Int16Array(u8(d.trees)) : [];
    for (let i = 0; i < T.length; i += 2) { const p = this.local(T[i], T[i + 1]); put(this.osmTrees, by(p.x, p.z), p); }
    const S = this.index.sectors;
    if (d.points?.kind?.length) { const pxy = new Int16Array(u8(d.points.xy)); d.points.kind.forEach((c, i) => { const p = this.local(pxy[2 * i], pxy[2 * i + 1]); put(this.points, by(p.x, p.z), { ...p, kind: S.pointKinds[c] }); }); }
    if (d.lots?.xy) {
      const st2 = new Uint32Array(u8(d.lots.starts)), lxy = new Int16Array(u8(d.lots.xy));
      for (let k = 0; k + 1 < st2.length; k++) {
        const ring = []; for (let i = st2[k]; i < st2[k + 1]; i++) ring.push(this.local(lxy[2 * i], lxy[2 * i + 1]));
        if (ring.length < 3) continue;
        let cx = 0, cz = 0; for (const p of ring) { cx += p.x; cz += p.z; }
        put(this.lots, by(cx / ring.length, cz / ring.length), ring);
      }
    }
    if (d.lines?.kind?.length) {
      const st2 = new Uint32Array(u8(d.lines.starts)), nxy = new Int16Array(u8(d.lines.xy));
      d.lines.kind.forEach((c, k) => {
        const pts = []; for (let i = st2[k]; i < st2[k + 1]; i++) pts.push(this.local(nxy[2 * i], nxy[2 * i + 1]));
        if (pts.length >= 2) put(this.lines, by(pts[pts.length >> 1].x, pts[pts.length >> 1].z), { kind: S.lineKinds[c], pts });
      });
    }
    // SKAN's houses (all kind 1 in its data): one with a barn within 120 m is a farmhouse, one with a dozen buildings
    // within 90 m a village house — the CNY presets then dress them as CNY's are
    if (this.profile.classifyHomes === 'by-neighbours') {
      // the village cores' commercial buildings (tools/skan_heroes.py: their OSM outlines along Genesee, Jordan and
      // Fennell Streets, Marcellus's Main and North Streets): storefront rows; the historic houses the house engine
      // builds as their real type
      const V = this._villageData ||= this._skanVillages();
      for (const b of mine) {
        const s = V.shops.find((q) => b.cx > q.bb[0] && b.cx < q.bb[1] && b.cz > q.bb[2] && b.cz < q.bb[3] && inRing(q.ring, b.cx, b.cz));
        if (s) { b.kind = 0; b.h = Math.max(b.h, s.h); b.shop = true; continue; }
        const f = V.styles.find((q) => Math.hypot(q.x - b.cx, q.z - b.cz) < 7);
        if (f) { b.force = f; b.kind = 23; }
      }
      const barns = mine.filter((b) => b.kind === 13), all = mine;
      for (const b of mine) {
        if (b.kind !== 1 || b.force) continue;
        if (barns.some((o) => Math.hypot(o.cx - b.cx, o.cz - b.cz) < 120)) { b.kind = 20; continue; }
        let n = 0; for (const o of all) if (Math.abs(o.cx - b.cx) < 90 && Math.abs(o.cz - b.cz) < 90 && Math.hypot(o.cx - b.cx, o.cz - b.cz) < 90) n++;
        if (n >= 13) b.kind = 23;
      }
    }
    // ([maps port, 11 Dec] profile.farmBarns { barn, shed, freestall } (m²): SKAN's barns (13) and sheds (14) drawn as CNY's
    //  farm buildings (toolbox/city/cny-farms.js: red boards, gambrels, silos) — a barn of `barn` m² or more, a long one of
    //  `freestall` m² a free-stall barn, a shed of `shed` m² or more; smaller ones stay the kit's)
    const FB = this.profile.farmBarns;
    if (FB) for (const b of mine) {
      if ((b.kind !== 13 && b.kind !== 14) || b.hidden) continue;
      let a = 0; const R = b.ring; for (let i = 0; i < R.length; i++) { const p = R[i], q = R[(i + 1) % R.length]; a += p.x * q.z - q.x * p.z; }
      a = Math.abs(a) / 2;
      const long = Math.max(b.bb[1] - b.bb[0], b.bb[3] - b.bb[2]), short = Math.max(1, Math.min(b.bb[1] - b.bb[0], b.bb[3] - b.bb[2]));
      const code = b.kind === 13 ? (a >= (FB.freestall ?? 1e9) && long / short > 2.2 ? 22 : a >= (FB.barn ?? 1e9) ? 21 : 0) : a >= (FB.shed ?? 1e9) ? 24 : 0;
      if (code) { b.kind = code; b.ownModel = 'farm'; }
    }
    // Kanab (classifyHomes 'town-core', user 26 Nov): about a third of the houses within the old town's blocks are the
    // pioneer brick and sandstone houses (village-house); every building capped at the map's height (three storeys at
    // most, the shops one or two — the defaults gave 15 m rows and a 25 m "tower"); the commercial blocks on the town's streets get false fronts
    if (this.profile.classifyHomes === 'town-core') {
      const T = this.profile.townCore, c = T && this.world.proj.toLocal(T.lat, T.lon);
      for (const b of mine) {
        if (this.profile.maxBuildingM && !b.name) b.h = Math.min(b.h, b.kind === 1 || b.kind === 0 ? 7.2 : b.kind === 13 ? 7 : b.kind === 2 || b.kind === 3 ? 6.2 : this.profile.maxBuildingM);
        if (c && b.kind === 1 && Math.hypot(b.cx - c.x, b.cz - c.z) < T.r && hash(b.k * 3.17 + 5) < (T.share ?? .35)) b.kind = 23;
        if (b.kind === 0) b.kind = 2;   // (no row houses in Kanab: its few "rows" are the commercial blocks)
      }
    }
    // [nyc-alive, review] profile.shellCap [{ box: [lat0, lon0, lat1, lon1], maxH, note }]: the generic OSM shells in a
    // sightline capped (NYC: Central Park South's blocks between Columbus Circle and Fifth — from the south end's drives
    // they stood in front of the named supertalls on 57th Street and hid them). Named landmarks are not shells: untouched.
    if (this.profile.shellCap?.length) {
      const boxes = this.profile.shellCap.map((q) => { const a = this.world.proj.toLocal(q.box[0], q.box[1]), c = this.world.proj.toLocal(q.box[2], q.box[3]); return { x0: Math.min(a.x, c.x), x1: Math.max(a.x, c.x), z0: Math.min(a.z, c.z), z1: Math.max(a.z, c.z), h: q.maxH }; });
      for (const b of mine) for (const q of boxes) if (b.cx >= q.x0 && b.cx <= q.x1 && b.cz >= q.z0 && b.cz <= q.z1 && b.h > q.h) b.h = q.h;
    }
    // [maps port, 11 Dec] profile.parkFrontStone: m — NYC's review ("the park-facing row is a blue glass curtain-wall slab
    //  … CPW and Fifth are almost entirely pre-war masonry"): an unnamed glass shell (kind 5) within this far of the park's
    //  outline is a masonry tower (kind 4) instead; the named towers keep their own look
    const PF = this.profile.parkFrontStone, PO = PF && this.heroes.json?.park?.outline;
    if (PO) {
      const ring = this._parkRing ||= PO.map(([la, lo]) => this.world.proj.toLocal(la, lo));
      for (const b of mine) {
        if (b.kind !== 5 || b.name) continue;
        let d = Infinity;
        for (let i = 0; i < ring.length; i++) { const a = ring[i], c = ring[(i + 1) % ring.length], dx = c.x - a.x, dz = c.z - a.z, t = Math.max(0, Math.min(1, ((b.cx - a.x) * dx + (b.cz - a.z) * dz) / (dx * dx + dz * dz || 1))); d = Math.min(d, Math.hypot(a.x + dx * t - b.cx, a.z + dz * t - b.cz)); }
        if (d < PF) b.kind = 4;
      }
    }
    // the homes' plan: rowhouses and houses (the kit's), the rest as neighbours
    const kinds = MAP_KINDS, homes = [], neighbours = [];   // [blocks] the building engine's codes   // (13, 14: a rural map's barns and sheds, SKAN; 20, 23: CNY's farmhouses and village houses)
    for (const b of mine) {
      if (due()) yield;
      if (b.kind === 12 || b.hidden) continue;
      const pts = b.ring.map((p) => [p.x, p.z]);
      let r = 0; for (const [px, pz] of pts) r = Math.max(r, Math.hypot(px - b.cx, pz - b.cz));
      // a brick row on a main street (East Carson, Butler, Penn…): a shop row, dressed by _storefronts, not a home
      // ([10 Dec, variety] profile.noShopRows — Long Valley: its town rows are the kit's, with its Breton shop fronts, never
      //  the Pittsburgh brick storefronts: the quay, the boulevard and the faubourg had come out as American main streets)
      if (!this.profile.noShopRows && b.kind === 0 && b.h >= 6.5 && this._frontsOf(b, b.ring, null, !b.shop).length) b.shopRow = true;
      if (this.profile.falseFronts && (b.kind === 2 || b.kind === 3) && !b.hidden) {
        b.falseFront = this._streetFace(b, 45);
        // (a share of the shop blocks Pueblo-style adobe instead — user, 26 Nov: adobe across the map)
        if (b.falseFront && hash(b.k * 5.71 + 2) < (this.profile.puebloShops ?? 0)) b.falseFront.pueblo = true;
      }
      if (b.shop && !b.shopRow) { b.shopRow = true; }   // (a village core's: a storefront row even round a corner)
      const e = { x: b.cx, z: b.cz, pts, levels: 0, kind: b.shopRow ? 'other' : kinds[b.kind] || 'other', roof: -1, height: b.h, s: 0, r, name: b.name || '', key: b.k, force: b.force };
      (kinds[b.kind] && !b.shopRow ? homes : neighbours).push(e);
    }
    st.job = planBuildingKitJob({ buildings: homes, neighbours }, this.kitScene, this.kitStreets, this.host.index);
    st.state = 'planning'; st.data = null;
    this.stats.sectors++;
  }

  /** The building kit's part of the city chunk builder (graph/kit-adapter.js; [review 27 Nov] W14: its own module). */
  _kitAdapter() { return makeKitAdapter(this, { detailReachM: KIT_CFG.detailReachM }); }

  // ------------------------------------------------------------------ queries
  /** Land-cover code at (x, z) (LAND). */
  landAt(x, z) {
    if (!this.land) return LAND.outside;
    const b = this.landBox, i = Math.round((x - b.x0) / (b.x1 - b.x0) * (b.nx - 1)), j = Math.round((z - b.z0) / (b.z1 - b.z0) * (b.ny - 1));
    if (i < 0 || j < 0 || i >= b.nx || j >= b.ny) return LAND.outside;
    return this.land[j * b.nx + i];
  }
  /** What edge e is made of: { surf(i) → name, ow, lanes, walk }. */
  edgeInfo(e) {
    if (e._info) return e._info;
    const d = this.edgeData[e.id] || {}, S = this.surfaces;
    const runs = d.s || null;
    // ([9 Dec] past the runs' ends — an edge the build's graph steps lengthened after the city data was written (Long
    //  Valley's smooth_joints arcs at a rounded joint) — the nearest run's surface, not asphalt)
    const surf = (i) => { if (!runs) return S[0]; for (const r of runs) if (i >= r[0] && i <= r[1]) return S[r[2]]; const last = runs[runs.length - 1]; return i > last[1] ? S[last[2]] : i < runs[0][0] ? S[runs[0][2]] : S[0]; };
    return (e._info = { surf, ow: d.ow || 0, lanes: d.lanes || 0, walk: d.walk ?? -1, runs });
  }
  /** The nearest way to (x, z) within r of its edge: { e, i, t, d (from its centre line), half, y, dx, dz, nx, nz } or null. */
  roadNear(x, z, r = 6) {
    let best = null;
    const gx = Math.floor(x / 20), gz = Math.floor(z / 20), w = this.world;
    for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) {
      const arr = this._segGrid.get(cellKey(gx + a, gz + b)); if (!arr) continue;
      for (let k = 0; k < arr.length; k += 2) {
        const e = arr[k], i = arr[k + 1], ax = e.x[i], az = e.z[i], dx = e.x[i + 1] - ax, dz = e.z[i + 1] - az, l2 = dx * dx + dz * dz || 1;
        const t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / l2)), px = ax + dx * t, pz = az + dz * t, ex = x - px, ez = z - pz, d = Math.sqrt(ex * ex + ez * ez);
        const half = (w.wOf ? w.wOf(e) : 7) / 2;
        if (d - half > r) continue;
        if (!best || d - half < best.d - best.half) { const l = Math.sqrt(l2); best = { e, i, t, d, half, y: e.ele[i] + (e.ele[i + 1] - e.ele[i]) * t, dx: dx / l, dz: dz / l, px, pz }; }
      }
    }
    return best;
  }
  /** Is (x, z) on a way (within `margin` of its edge)? */
  /** In one of OSM's parking lots (within pad m of it)? (the tile's and its neighbours' lots) */
  _inLot(x, z, pad = 0) {
    const i0 = Math.floor(x / TILE), j0 = Math.floor(z / TILE);
    for (let i = i0 - 1; i <= i0 + 1; i++) for (let j = j0 - 1; j <= j0 + 1; j++) for (const ring of this.lots.get(`${i},${j}`) || []) {
      let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity; for (const p of ring) { x0 = Math.min(x0, p.x); x1 = Math.max(x1, p.x); z0 = Math.min(z0, p.z); z1 = Math.max(z1, p.z); }
      if (x < x0 - pad || x > x1 + pad || z < z0 - pad || z > z1 + pad) continue;
      if (inRing(ring, x, z)) return true;
      if (pad > 0) for (const [ox, oz] of [[pad, 0], [-pad, 0], [0, pad], [0, -pad]]) if (inRing(ring, x + ox, z + oz)) return true;
    }
    return false;
  }
  /** [Long Valley junctions] Does a footprint stand on a way (its middle, a corner, a wall's middle within 0.3 m of the carriageway)? */
  _onWay(ring, cx, cz) {
    // (the way's paved width: its carriageway and its sidewalks — a corner house standing over the junction's sidewalk and
    //  the bridge's mouth counts, 0.5 m of overlap allowed)
    const on = (x, z) => { const r = this.roadNear(x, z, 6); return !!r && r.d < r.half + (this.world.walkOf ? this.world.walkOf(r.e) || 0 : 0) - 0.5; };
    if (on(cx, cz)) return true;
    // (and a junction's corner: within its widest way's paved half and 3 m of the node — the curb returns' reach)
    const J = this._jnList ||= [...(this.world.arms || new Map())].filter(([, l]) => l.length >= 3).map(([id, l]) => { const { e, end } = l[0]; return { x: end ? e.x[e.n] : e.x[0], z: end ? e.z[e.n] : e.z[0], r: Math.max(...l.map(({ e: f }) => (this.world.wOf ? this.world.wOf(f) / 2 : 4) + (this.world.walkOf ? this.world.walkOf(f) || 0 : 0))) + 3 }; });
    for (const j of J) if (Math.hypot(cx - j.x, cz - j.z) < j.r + 25) for (const q of ring) if (Math.hypot(q.x - j.x, q.z - j.z) < j.r) return true;
    for (let i = 0; i < ring.length; i++) { const a = ring[i], c = ring[(i + 1) % ring.length]; if (on(a.x, a.z) || on((a.x + c.x) / 2, (a.z + c.z) / 2)) return true; }
    return false;
  }
  onRoad(x, z, margin = 0.5) { const r = this.roadNear(x, z, margin); return !!r && r.d < r.half + margin; }
  /** Rural maps: built up enough for street lamps (a village or a suburban street): houses all round within ~40 m. */
  _suburb(x, z) {
    let n = 0;
    for (let k = 0; k < 8; k++) { const a = k * .785; if (this.host.buildingNear(x + Math.cos(a) * 32, z + Math.sin(a) * 32, 9)) n++; }
    return n >= 5;
  }
  urban(x, z) { const c = this.landAt(x, z); return c === LAND.paved || c === LAND.yards || c === LAND.building || c === LAND.plaza; }
  inWater(x, z) { const w = this.world; return w._groundH(x, z) < w.poolAt(x, z) + 0.3; }
  /**
   * [maps port, 11 Dec] profile.lakeViews { every, width, reach } (SKAN's review: the Lake Loop's west shore "a tunnel of
   * trees with no water in sight"): along the roads with water within `reach` m on one side, a window `width` m wide every
   * `every` m — no tree between the road and the water there. Planned once from the graph and the land cover.
   */
  _inLakeView(x, z) {
    if (!this._lakeViewGrid) {
      const o = { every: 420, width: 70, reach: 170, ...this.profile.lakeViews }, G = new Map(), C = 50;
      for (const e of this.world.G.edges) {
        if (!ROADS.has(e.kind) || e.kind === 'alley' || !e.x) continue;
        let acc = 0;
        for (let i = 0; i < e.n; i++) {
          const dx = e.x[i + 1] - e.x[i], dz = e.z[i + 1] - e.z[i], L = Math.hypot(dx, dz) || 1;
          acc += L;
          if ((acc + hash(e.x[0] * .013 + e.z[0] * .007) * o.every) % o.every > o.width) continue;
          for (const sg of [1, -1]) {
            const nx = -dz / L * sg, nz = dx / L * sg;
            let wet = 0; for (let d = 30; d <= o.reach && !wet; d += 20) if (this.landAt(e.x[i] + nx * d, e.z[i] + nz * d) === LAND.water) wet = d;
            if (!wet) continue;
            // the corridor from the road out to the water: its cells
            for (let d = 0; d <= wet; d += 10) for (const t of [-.5, 0, .5]) {
              const px = e.x[i] + nx * d + dx * t, pz = e.z[i] + nz * d + dz * t, k = `${Math.floor(px / C)},${Math.floor(pz / C)}`;
              (G.get(k) || G.set(k, []).get(k)).push([e.x[i], e.z[i], nx, nz, dx / L, dz / L, wet]);
            }
          }
        }
      }
      this._lakeViewGrid = G;
    }
    const L = this._lakeViewGrid.get(`${Math.floor(x / 50)},${Math.floor(z / 50)}`);
    if (L) for (const [ax, az, nx, nz, tx, tz, wet] of L) { const u = (x - ax) * nx + (z - az) * nz, v = (x - ax) * tx + (z - az) * tz; if (u > -2 && u < wet + 5 && Math.abs(v) < 8) return true; }
    return false;
  }
  /** Water or wet ground here: a pond or lake, the canal, a creek's line, a marsh (the atmosphere effect's mist). */
  waterNear(x, z) { const c = this.landAt(x, z); return c === LAND.water || c === LAND.wetland || canalAt(x, z, 0) || this.inWater(x, z); }

  // ------------------------------------------------------------------ setup helpers
  /** CNY's rail bridge approaches (cny-landmarks.js railbridge): the embankments' strips along the bridge's axis, so
   *  no house, tree, fence or verge stands on them; their ends, where a stand of trees takes the line. */
  _railApproaches() {
    const out = [], proj = this.world.proj;
    for (const l of this.heroes.json?.landmarks || []) {
      if (l.model !== 'railbridge' || !l.path) continue;
      const p0 = proj.toLocal(...l.path[0]), p1 = proj.toLocal(...l.path[l.path.length - 1]), len = Math.hypot(p1.x - p0.x, p1.z - p0.z) || 20;
      const u = { x: (p1.x - p0.x) / len, z: (p1.z - p0.z) / len }, v = { x: -u.z, z: u.x }, c = { x: (p0.x + p1.x) / 2, z: (p0.z + p1.z) / 2 };
      const hl = Math.max(11, len / 2 + 2), [A0, A1] = l.approachM || [150, 60];
      out.push({ c, u, v, a0: -(hl + A0), a1: hl + A1, hw: 9, ends: [{ x: c.x + u.x * -(hl + A0), z: c.z + u.z * -(hl + A0), s: -1 }, { x: c.x + u.x * (hl + A1), z: c.z + u.z * (hl + A1), s: 1 }] });
    }
    return out;
  }
  /** Is (x, z) on a rail approach's strip (within pad)? */
  _railCovers(x, z, pad = 0) {
    for (const R of this._railZones || []) {
      const dx = x - R.c.x, dz = z - R.c.z, a = dx * R.u.x + dz * R.u.z, b = dx * R.v.x + dz * R.v.z;
      if (a > R.a0 - pad && a < R.a1 + pad && Math.abs(b) < R.hw + pad) return true;
    }
    return false;
  }

  /** SKAN's village data (graph-heroes' json: shops' outlines and styled houses), in the local frame. */
  _skanVillages() {
    const hj = this.heroes.json || {}, proj = this.world.proj;
    const shops = (hj.shops || []).map((q) => {
      const ring = q.ring.map(([a, o]) => proj.toLocal(a, o));
      let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity; for (const p of ring) { x0 = Math.min(x0, p.x); x1 = Math.max(x1, p.x); z0 = Math.min(z0, p.z); z1 = Math.max(z1, p.z); }
      return { ring, h: q.h, bb: [x0, x1, z0, z1] };
    });
    const styles = (hj.styles || []).map((q) => ({ ...proj.toLocal(q.center[0], q.center[1]), type: q.type, wall: q.wall }));
    return { shops, styles };
  }
  /** Footprints the landmarks stand on: the heroes' claimed ones and zones, the PGH landmarks' outlines, the stadiums. */
  _landmarkCover() {
    const rings = [], proj = this.world.proj, hj = this.heroes.json || {};
    for (const b of this.heroes.claimed || []) rings.push(b.ring);
    for (const l of hj.landmarks || []) if (l.ring && l.ring.length >= 4) rings.push(l.ring.map(([a, o]) => proj.toLocal(a, o)));
    for (const s of hj.stadiums || []) if (s.ring) rings.push(s.ring.map(([a, o]) => proj.toLocal(a, o)));
    if (hj.phipps) { const p = hj.phipps.origin, c = proj.toLocal(p.lat, p.lon); rings.push([[-130, -130], [130, -130], [130, 130], [-130, 130]].map(([x, z]) => ({ x: c.x + x, z: c.z + z }))); }
    const boxes = rings.map((r) => { let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity; for (const p of r) { x0 = Math.min(x0, p.x); x1 = Math.max(x1, p.x); z0 = Math.min(z0, p.z); z1 = Math.max(z1, p.z); } return { r, x0, x1, z0, z1 }; });
    const covers = this.heroes.heroes?.covers;
    return (b) => {
      if (covers && covers(b.cx, b.cz, 2)) return true;
      if (this._railCovers(b.cx, b.cz, 1) || b.ring.some((p) => this._railCovers(p.x, p.z, 0))) return true;   // (on a rail approach)
      for (const q of boxes) {
        if (b.cx < q.x0 - 4 || b.cx > q.x1 + 4 || b.cz < q.z0 - 4 || b.cz > q.z1 + 4) continue;
        if (inRing(q.r, b.cx, b.cz) || q.r.some((p) => inRing(b.ring, p.x, p.z))) return true;
      }
      return false;
    };
  }
  /** Ground kept clear of trees round the landmarks that ask for it (a landmark's clearM: NYC's, so Bethesda, Belvedere
   *  and the rest are seen from the paths) → (x, z) → true where no tree grows. */
  _landmarkClear() {
    const proj = this.world.proj, list = [];
    for (const l of this.heroes.json?.landmarks || []) {
      // (a landmark with view corridors and no clearM — the QC fixer's, tools/qc_fix.mjs — keeps just its corridors)
      if ((!(l.clearM >= 0) && !l.views?.length) || (!l.ring && !l.center)) continue;
      if (l.clearM >= 0) {
        const r = l.ring && l.ring.length >= 3 ? l.ring.map(([a, o]) => proj.toLocal(a, o)) : [proj.toLocal(l.center[0], l.center[1])];
        let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity; for (const p of r) { x0 = Math.min(x0, p.x); x1 = Math.max(x1, p.x); z0 = Math.min(z0, p.z); z1 = Math.max(z1, p.z); }
        const m = l.clearM; list.push({ r, m, x0: x0 - m, x1: x1 + m, z0: z0 - m, z1: z1 + m });
      }
      // its view corridors: from a way to it, trees kept viewM off the line
      if (!l.center) continue;
      const c = proj.toLocal(l.center[0], l.center[1]), vm = l.viewM || 3.5;
      for (const [la, lo] of l.views || []) { const a = proj.toLocal(la, lo), seg = [a, c]; list.push({ r: seg, m: vm, view: true, x0: Math.min(a.x, c.x) - vm, x1: Math.max(a.x, c.x) + vm, z0: Math.min(a.z, c.z) - vm, z1: Math.max(a.z, c.z) + vm }); }
    }
    if (!list.length) return () => false;
    const near = (r, x, z, m) => { for (let i = 0; i < r.length; i++) { const a = r[i], b = r[(i + 1) % r.length], dx = b.x - a.x, dz = b.z - a.z, l2 = dx * dx + dz * dz || 1, t = Math.max(0, Math.min(1, ((x - a.x) * dx + (z - a.z) * dz) / l2)); if (Math.hypot(a.x + dx * t - x, a.z + dz * t - z) < m) return true; } return false; };
    // (margin false: only inside an outline or a view corridor — a mapped tree stands in a landmark's margin)
    return (x, z, margin = true) => list.some((q) => x >= q.x0 && x <= q.x1 && z >= q.z0 && z <= q.z1 && ((q.r.length >= 3 && inRing(q.r, x, z)) || ((margin || q.view) && near(q.r, x, z, q.m))));
  }
  _deckIndex() {
    const grid = new Map();
    for (const e of this.world.G.edges) for (const [a, b] of e.bridges) for (let i = a + 1; i < b; i++) {
      const k = `${Math.floor(e.x[i] / 40)},${Math.floor(e.z[i] / 40)}`; if (!grid.has(k)) grid.set(k, []); grid.get(k).push(e.x[i], e.ele[i], e.z[i]);
    }
    return grid;
  }
  /** A deck (bridge, ramp) running through a footprint within its height: the building isn't drawn. */
  _underDeck(b) {
    for (let gx = Math.floor(b.bb[0] / 40); gx <= Math.floor(b.bb[1] / 40); gx++) for (let gz = Math.floor(b.bb[2] / 40); gz <= Math.floor(b.bb[3] / 40); gz++) {
      const a = this._deckGrid.get(`${gx},${gz}`); if (!a) continue;
      for (let k = 0; k < a.length; k += 3) {
        if (a[k] < b.bb[0] - 3 || a[k] > b.bb[1] + 3 || a[k + 2] < b.bb[2] - 3 || a[k + 2] > b.bb[3] + 3) continue;
        if (inRing(b.ring, a[k], a[k + 2]) && a[k + 1] < this.world._groundH(b.cx, b.cz) + b.h + 1) return true;
      }
    }
    return false;
  }

  _materials() {
    const night = this.host.night;
    // the street kit's material: vertex colour, a glow at night (aGlow: 0 none, (0, 1] warm light, 2 the colour bright)
    const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.78, metalness: 0.04 });
    m.onBeforeCompile = (shader) => {
      shader.uniforms.uNight = night;
      shader.vertexShader = shader.vertexShader.replace('#include <common>', '#include <common>\nattribute float aGlow; varying float vGlow;')
        .replace('#include <begin_vertex>', '#include <begin_vertex>\nvGlow = aGlow;');
      shader.fragmentShader = shader.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uNight; varying float vGlow;')
        .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance += mix(vec3(1., .78, .5), vColor.rgb * 3., step(1.5, vGlow)) * min(vGlow, 1.) * uNight * 1.4;');
    };
    m.customProgramCacheKey = () => 'pgh-street-kit-1';
    this.kitMaterial = m;
    // the verges' grass and brush: one-triangle blades, both faces drawn
    // the trees: the tree engine (constructor); its wind clock
    this.treeTime = { value: 0 };
    this.vergeMat = grassMaterial(this.world.renderer, this.treeTime, (this.world.renderer.bfMSAA ?? this.world.renderer.getContextAttributes?.()?.antialias) || this.world.qualityKey === 'high');   // (soft picture cards: grass-cards.js)

    // the street kit's facade dressing (shop fronts, signs, awnings, cornices, belt courses, sills)
    this.glassNight = { value: 0 };   // (the shop glass: lit, not floodlit; follows the night in tick; the signs: the windows' night)
    this.facades = makeFacadeDresser(this.host.windowNight || night, { glassNight: this.glassNight, labels: this.world.profile?.shopLabels || null,   // ([maps port] SKAN: the village's painted signs)
      lampNear: (x, z, r) => { const a = this._lampPts; if (a) for (let k = 0; k < a.length; k += 2) if (Math.hypot(a[k] - x, a[k + 1] - z) < r) return true; return false; } });
    // the city's street lamp: pole, arm, head (its lens lit at night)
    const P = new MeshBuilder();
    P.color('#3a3d40'); P.cylinder(0, 0, 0, 0.1, 7.2, 6, 0.07); P.beam(V(0, 7.1, 0), V(0, 7.25, 1.6), 0.1, 0.1);
    P.color('#2e3033'); P.box(0, 6.95, 1.75, 0.5, 0.3, 0.8);
    P.color('#fff4d6'); P.box(0, 6.9, 1.75, 0.36, 0.06, 0.6);
    this.lampGeo = P.geometry();
    // a riverwalk's lamp: a black post and an acorn globe
    const A = new MeshBuilder();
    A.color('#1f2326'); A.cylinder(0, 0, 0, 0.12, 0.5, 8, 0.1); A.cylinder(0, 0.5, 0, 0.07, 3.3, 8, 0.06); A.cylinder(0, 3.8, 0, 0.16, 0.18, 8, 0.12);
    A.color('#fff4d6'); A.cylinder(0, 3.98, 0, 0.2, 0.55, 8, 0.12);
    A.color('#1f2326'); A.cylinder(0, 4.53, 0, 0.14, 0.12, 8, 0.02);
    this.acornGeo = A.geometry();
    // ([cdb polish, 11 Dec] profile.kit 'breton': the old towns' lamps a black post lantern — a square glazed head under a
    //  little pyramid roof, like the harbour's own lantern posts — not the cobra head)
    if ((this.profile || this.world?.profile)?.kit === 'breton') {   // (the profile isn't set yet here: the world's)
      const B = new MeshBuilder();
      B.color('#1d2124'); B.cylinder(0, 0, 0, 0.13, 0.45, 8, 0.1); B.cylinder(0, 0.45, 0, 0.065, 3.05, 8, 0.055); B.box(0, 3.45, 0, 0.3, 0.08, 0.3, 0);
      B.color('#fff4d6'); B.box(0, 3.53, 0, 0.28, 0.48, 0.28, 0);
      B.color('#1d2124'); B.box(0, 4.0, 0, 0.36, 0.05, 0.36, 0); B.pyramid(0, 4.05, 0, 0.36, 0.24, 0.36); B.cylinder(0, 4.27, 0, 0.03, 0.12, 6);
      this.acornGeo = B.geometry();
    }
    const lampMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.6, metalness: 0.4 });
    lampMat.onBeforeCompile = (shader) => {
      shader.uniforms.uNight = night;
      shader.fragmentShader = shader.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uNight;')
        .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance += step(.95, vColor.b) * vec3(1., .85, .6) * uNight * 3.;');
    };
    lampMat.customProgramCacheKey = () => 'pgh-lamp-1';
    this.lampMaterial = lampMat;
    this.lotMaterial = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 });
  }

  // ------------------------------------------------------------------ streaming
  /** Fetch the sectors near (cx, cz), decode and plan them, then build and release tiles round it, all within `ms`. */
  stream(cx, cz, ms) {
    const t0 = performance.now();
    if (!this.world.ground || !this.ready) return;
    // [review 27 Nov] the tiles round the camera, nearest first, with the sectors each reaches into, made again only when
    // the camera has gone WANT_STEP or the reach changed (it had made a key string, an object and — for every tile not
    // yet built — _sectorsOf's 4 projections, a Set and strings, every frame); the sectors of a tile kept (_secs)
    const NEAR_M = this.q.near, W = this._want;
    if (!W || W.near !== NEAR_M || Math.abs(cx - W.x) > WANT_STEP || Math.abs(cz - W.z) > WANT_STEP) this._wantAt(cx, cz, NEAR_M);
    const want = this._want.list;
    let queued = 0; for (let k = 0; k < want.length; k++) if (!this.tiles.get(want[k].key)?.built) queued++;
    this.queued = queued;
    // sectors: decode one that came in, then plan (its homes) in slices
    for (const st of this.sectors.values()) {   // ([review 27 Nov] values: an entries loop made a [key, st] pair a sector a frame)
      if (st.state === 'ready' || st.state === 'failed' || st.state === 'loading') continue;
      if (performance.now() - t0 > ms) return;
      if (st.state === 'decode') { st.state = 'adding'; st.add = this._addSector(st.key, st); }
      if (st.state === 'adding') { if (!runSlice(st.add, Math.max(0.5, ms - (performance.now() - t0))).done) return; st.add = null; }
      if (st.state === 'planning') {
        const res = runSlice(st.job, Math.max(0.5, ms - (performance.now() - t0)));
        if (res.done) { this.kit.planned(res.value); st.job = null; st.state = 'ready'; } else return;
      }
    }
    // tiles: one at a time, as a job in frame-sized slices (no hitch on the ride), once its sectors are ready
    while (performance.now() - t0 < ms) {
      if (!this._job) {
        let w = null;
        for (let k = 0; k < want.length && !w; k++) { const q = want[k]; if (!this.tiles.get(q.key)?.built && this._secsReady(q.secs)) w = q; }
        if (!w) break;
        this._job = this._tileJob(w.key, w.i, w.j);
      }
      const left = ms - (performance.now() - t0);
      if (left <= 0) break;
      if (runSlice(this._job, left).done) this._job = null; else break;
    }
    // the houses' close detail near the camera (the building kit's cells), as a job in the frame's slice
    while (performance.now() - t0 < ms) {
      if (!this._cjob) this._cjob = this.kit.closeJob?.(this.world.camera.position);
      if (!this._cjob) break;
      const r = runSlice(this._cjob, ms - (performance.now() - t0));
      if (!r.done) break;
      this._cjob = null;
      if (r.value === false) break;
    }
    // verges: the nearest tile waiting for its grass, as a job in the frame's slice; far ones dropped
    while (performance.now() - t0 < ms) {
      if (!this._vjob) {
        let best = null, bd = VERGE_IN;
        let crops = false;
        for (const t of this.tiles.values()) if (!t.building && ((this.gfx.verge && t.vergePending) || t.cropsPending)) { const d = Math.hypot(t.cx - cx, t.cz - cz) - TILE * .71; if (d < bd + (t.cropsPending ? 80 : 0)) { bd = d - (t.cropsPending ? 80 : 0); best = t; crops = !!t.cropsPending; } }
        if (!best) break;
        this._vjob = { t: best, gen: crops ? this._cropsJob(best) : this._vergeJob(best) };
      }
      const left = ms - (performance.now() - t0);
      if (left <= 0) break;
      if (runSlice(this._vjob.gen, left).done) this._vjob = null; else break;
    }
    if ((this._f || 0) % 30 === 15) for (const t of this.tiles.values()) if (t !== this._vjob?.t) {
      const d = Math.hypot(t.cx - cx, t.cz - cz) - TILE * .71;
      if (t.vergeMesh && d > VERGE_OUT) this._dropVerge(t);
      if (t.cropsMesh && d > VERGE_OUT + 120) { const m = t.cropsMesh; this.host.group.remove(m); m.geometry.dispose(); t.meshes = t.meshes.filter((r) => r.m !== m); t.near = t.near.filter((x) => x !== m); t.cropsMesh = null; t.cropsPending = true; }
    }
    if ((this._f = (this._f || 0) + 1) % 30 === 0) for (const [key, t] of this.tiles) if (t.built && !t.building && Math.hypot(t.cx - cx, t.cz - cz) > this.q.far) this._release(key, t);
  }
  /** [review 27 Nov] The tiles within NEAR of (cx, cz), nearest first, each with its sectors (requested here). */
  _wantAt(cx, cz, NEAR) {
    const ci = Math.floor(cx / TILE), cj = Math.floor(cz / TILE), r = Math.ceil(NEAR / TILE), W = this._want ||= { list: [] }, S = this._secs ||= new Map();
    W.x = cx; W.z = cz; W.near = NEAR; W.list.length = 0;
    for (let i = ci - r; i <= ci + r; i++) for (let j = cj - r; j <= cj + r; j++) {
      const d = Math.hypot((i + 0.5) * TILE - cx, (j + 0.5) * TILE - cz);
      if (d > NEAR) continue;
      const key = `${i},${j}`;
      let secs = S.get(key); if (!secs) S.set(key, (secs = this._sectorsOf(i, j)));
      for (const s of secs) this._requestSector(s);
      W.list.push({ key, i, j, d, secs });
    }
    W.list.sort((a, b) => a.d - b.d);
  }
  _secsReady(secs) { for (const s of secs) { const st = this.sectors.get(s); if (!st || (st.state !== 'ready' && st.state !== 'failed')) return false; } return true; }
  /** Tiles within r of (x, z) not yet built (the loading screen waits for the start's). */
  pendingNear(x, z, r) {
    if (!this.ready) return 1;
    let n = 0;
    const ci = Math.floor(x / TILE), cj = Math.floor(z / TILE), k = Math.ceil(r / TILE);
    for (let i = ci - k; i <= ci + k; i++) for (let j = cj - k; j <= cj + k; j++) {
      if (Math.hypot((i + 0.5) * TILE - x, (j + 0.5) * TILE - z) > r) continue;
      const t = this.tiles.get(`${i},${j}`); if (!t?.built || t.building) n++;
    }
    return n;
  }

  *_tileJob(key, i, j) {
    const t = { key, i, j, cx: (i + 0.5) * TILE, cz: (j + 0.5) * TILE, built: true, building: true, meshes: [], near: [], far: [], spots: [] };
    this.tiles.set(key, t);
    const host = this.host, kitGroup = this.kit.group;
    // buildings: the city's chunk builder (and the building kit's homes) for this tile
    if (host.buildingChunks.has(key)) {
      const before = new Set(host.group.children), beforeKit = new Set(kitGroup.children);
      yield* host._chunkJob(key);
      for (const m of host.group.children) if (!before.has(m)) t.meshes.push({ m, parent: host.group });
      for (const m of kitGroup.children) if (!beforeKit.has(m)) t.meshes.push({ m, parent: kitGroup, kit: true });
      const ks = this.kitSpots?.get(key); if (ks) { t.spots.push(...ks); this.kitSpots.delete(key); }   // [Long Valley visual pass] people at the shops
      this.stats.buildings += host.buildingChunks.get(key).length;
    }
    yield;
    if (this.rural) { yield* this._planHomesteads(t); yield; }
    yield* this._trees(t); yield;
    yield* this._furniture(t); yield;
    if (this.rural) { yield* this._drawHomesteads(t); yield; yield* this._farmland(t); yield; yield* this._animals(t); yield; }
    yield* this._farms(t); yield;
    yield* this._storefronts(t); yield;
    yield* this._lots(t); yield* this._lines(t);
    if (t.bocage?.length && t.kitM) { this.stats.bocage = (this.stats.bocage || 0) + drawBocage(t.kitM, this.world, t.bocage); t.bocage = null; }   // [Long Valley visual pass] hedge banks and dry-stone walls along the lanes
    yield;   // ([perf wave A, #2] the furniture's merge in a frame of its own: the job's last stretch had run ~18 ms past its slice)
    // the street furniture, fences and walls: one mesh (one draw call) for the tile
    if (t.kitM.count) { const m = gpuOnly(new THREE.Mesh(t.kitM.geometry(), this.kitMaterial)); m.name = `Street furniture ${t.key}`; m.castShadow = true; m.receiveShadow = true; this._add(t, m); }
    t.kitM = null;
    yield;
    for (const { m } of t.meshes) freezeMatrix(m);   // (static: no per-frame matrix work)
    if (t.spots.length) this.world.tileSpots?.set(key, t.spots);
    t.building = false;
  }

  _release(key, t) {
    if (this._vjob?.t === t) this._vjob = null;
    this.kit.releaseTile?.(key);
    this.world.tileSpots?.delete(key);
    for (const { m, parent, kit } of t.meshes) {
      parent.remove(m);
      if (m.geometry && !m.userData.shared) m.geometry.dispose();
      if (kit) { const d = this.kit.details.indexOf(m); if (d >= 0) this.kit.details.splice(d, 1); }
    }
    this.host.chunks.delete(key);
    this.tiles.delete(key);
    this.forest?.removeTile(key);
  }

  _add(t, mesh, lod = null) {
    if (lod) mesh.userData.bake = false;   // (near / far detail comes and goes with the camera: the bake leaves it out)
    this.host.group.add(mesh);
    t.meshes.push({ m: mesh, parent: this.host.group });
    if (lod === 'near') t.near.push(mesh); else if (lod === 'far') t.far.push(mesh);
    else {
      // [open items, 6 Dec] a tile's small detail drawn only so far (the bake keeps it): with every tile out to the
      // 2.3 km reach built, SKAN's village drew ~520 calls on High, ~250 of them driveways, wires, ditches, lamps, far
      // parked cars and street furniture a few pixels across
      const k = DETAIL_M.find(([re]) => re.test(mesh.name));
      if (k && mesh.userData.lodM == null) { mesh.userData.lodM = k[1]; t.near.push(mesh); }
    }
  }

  /** LOD: detailed trees and cars near the camera, crowns and plain cars beyond; the kit's near detail. */
  tick(cam, time, rider = null, dt = 0) {
    this.treeTime.value = time; BK_TIME.value = time;   // ([11 Dec] the facades' cloth: laundry and flags in the wind)
    if (this.gfx.life) this.life?.tick(cam, rider?.pos || null, rider?.fwd || null, dt);
    this.glassNight.value = this.host.night.value * 0.05;
    this.forest.tick(this.world.camera);
    this.oldGrowth?.tick(this.world.camera, time);
    if ((this._lf = (this._lf || 0) + 1) % 8) return;
    this.lods(cam);
  }
  /** The tiles' near / far pieces and the building kit's detail shown for the camera at `cam` (tick: every 8th frame).
   *  A chunk built since the last pass keeps its meshes' defaults (the kit's detail shown at any distance) until the
   *  next: a still drawn straight after streaming (tools/snap_pgh.mjs) calls this first, or what it shows depends on
   *  which frame the last chunk landed in (the guard's pgh:oakland, 2.5–5 % of pixels run to run, 27 Nov). */
  lods(cam) {
    for (const t of this.tiles.values()) {
      const d = Math.hypot(t.cx - cam.x, t.cz - cam.z) - TILE * 0.71;
      for (const m of t.near) m.visible = d < (m.userData.lodM || this.q.treeNear) && !(d < m.userData.lodMin) && (this.gfx.life || !/^(Parked cars|Animals)/.test(m.name));
      for (const m of t.far) m.visible = d >= (m.userData.lodM || this.q.treeNear);
      // parked cars: per car near the camera; a tile out of reach all at the far LOD (once)
      if (t.cars) { if (this.gfx.life && d < CAR_LO) { t.cars.update(cam, CAR_HI, CAR_LO); t.carsFar = false; } else if (!t.carsFar) { t.cars.allFar(); t.carsFar = true; } }
    }
    this.kit.tick(cam);
  }

  // ------------------------------------------------------------------ trees
  *_trees(t) { yield* this._ruralTrees(t); }

  /**
   * The rural maps' trees (CNY, SKAN; user, 22 Nov 2026), drawn by the tree engine. Placed sensibly: never on or in
   * a house (no crown over a roof), a road (trunks ≥ 4 m from its edge; crowns near it kept clear of the camera), a
   * driveway, the water (≥ 3 m from it) or a field or farmyard. Where:
   *   woods       dense (a tree every ~8 m), the full upstate mix, an age mix (saplings to old giants); the woodlot's
   *               edge graded through younger trees, shrubs, sumac and saplings into the open
   *   hedgerows   along the boundaries between fields (ash, cherry, maples, a willow where it's wet) with shrubs
   *   yards       one to four trees beside or behind each house — maples, an oak, a birch, a pine or spruce
   *   streets     the villages' street trees (maples, oak)
   *   pasture     a lone shade tree now and then; wetland: red maple, willow, ash
   *   understory  near the road in the woods: ferns, logs and stumps
   */
  *_ruralTrees(t) {
    const W = this.world, x0 = t.i * TILE, z0 = t.j * TILE, out = [], kit = this.treeKit.species;
    const FIELD = (c) => c === LAND.crops || c === LAND.pasture || (c >= 20 && c <= 29);
    const edgeOf = (x, z) => { const r = this.roadNear(x, z, 30); return r ? r.d - r.half : 99; };
    // (the land cover's own water too: the canal and the ponds the ground draws as water, OSM's canal line or not —
    //  user, 23 Nov: "trees spawning in canal water is still an issue")
    const wetLand = (x, z, r) => this.landAt(x, z) === LAND.water || this.landAt(x + r, z) === LAND.water || this.landAt(x - r, z) === LAND.water || this.landAt(x, z + r) === LAND.water || this.landAt(x, z - r) === LAND.water;
    const clearOf = (x, z, crown, mapped = false) => !this.inWater(x, z) && !canalAt(x, z, Math.max(1.5, crown * .5)) && !wetLand(x, z, Math.max(1.5, crown * .5)) && !this.inWater(x + 3, z) && !this.inWater(x - 3, z) && !this.inWater(x, z + 3) && !this.inWater(x, z - 3)
      && !this.heroes.heroes?.covers?.(x, z, 3) && !this.host.buildingNear(x, z, crown) && !this.kit.occupied(x, z, Math.min(crown, 3)) && !this._inDressing(x, z)
      && !this._drivewayNear?.(x, z, 2.5) && !this._railCovers(x, z, crown * .6) && !this.landmarkClear?.(x, z, !mapped);
    const pick = (mix, r) => { let a = 0, tot = 0; for (const [, w] of mix) tot += w; for (const [n, w] of mix) { a += w / tot; if (r <= a) return n; } return mix[mix.length - 1][0]; };
    // ([test ride 28 Nov] "pine trees": more of the woods and hedgerows evergreen — white pine stands and hemlock in the
    //  upstate woods, a pine in the hedgerows — and the white pine itself fuller: upstate-trees.js whitePine)
    const MIX = {
      woods: [['sugarmaple', 26], ['redoak', 14], ['beech', 9], ['whiteash', 11], ['blackcherry', 7], ['redmaple', 9], ['whitepine', 14], ['hemlock', 10], ['birch', 3]],
      wet: [['redmaple', 40], ['willow', 28], ['whiteash', 20], ['birch', 12]],
      hedge: [['whiteash', 20], ['blackcherry', 22], ['redmaple', 15], ['sugarmaple', 15], ['redoak', 10], ['hemlock', 6], ['whitepine', 7]],
      yard: [['sugarmaple', 35], ['redmaple', 20], ['redoak', 10], ['birch', 10], ['whitepine', 10], ['spruce', 10], ['blackcherry', 5]],
      street: [['sugarmaple', 40], ['redmaple', 30], ['whiteash', 10], ['redoak', 20]],
      pasture: [['sugarmaple', 40], ['redoak', 35], ['whiteash', 15], ['willow', 10]],
      orn: [['jmaple', 16], ['crabapple', 15], ['redbud', 14], ['fdogwood', 14], ['serviceberry', 12], ['pear', 9], ['bluespruce', 12], ['arborvitae', 10], ['birchclump', 14]],   // ([tester feedback 29 Nov] + redbud, flowering dogwood, serviceberry, pear)
      arbor: [['arborvitae', 1]],
      ...(this.profile.treeMix || {}),   // (a map's own mix by role: NYC's park — elms, London planes, oaks, tupelo)
    };
    MIX.avenue ||= MIX.osm || MIX.street;
    /** A tree of `role` at (x, z) if it fits (shrunk to clear a roof or the road if it must): true if placed. */
    // (a hero area's singletrack — narrow, so the camera rides close to everything beside it: no low crown or brush
    //  card within 10 m, where it would be all magnified blur)
    const nearCf = (x, z) => { const r = this.roadNear(x, z, 11); return !!(r && r.e._cf && r.d - r.half < 10); };
    // (extra — [zwift-look] park planting: { lean: [lx, lz] the top's offset per metre up, overhang: may reach over the way })
    // (a planted tree never on pavement — a parking lot, a plaza — except a street tree on its sidewalk beside the road,
    //  or a tree OSM maps there: user, 29 Nov, "Sims store has a tree in the parking lot")
    let mappedNow = false;
    const offPaving = (x, z, role) => {
      if (mappedNow) return true;
      if (this._inLot(x, z, 1.5)) return false;   // (OSM's parking lots: drawn as asphalt over whatever the land cover says)
      if (this.landAt(x, z) !== LAND.paved) return true;
      if (role !== 'street') return false;
      const r = this.roadNear(x, z, 6); return !!r && r.d > r.half + .5;
    };
    const tree = (x, z, role, seed, age = null, extra = null) => {
      if (nearCf(x, z) || !offPaving(x, z, role)) return false;
      if (this.profile.lakeViews && role !== 'osm' && this._inLakeView(x, z)) return false;   // [maps port] (profile.lakeViews)
      const r1 = hash(seed * 7.13 + 1), r2 = hash(seed * 3.71 + 2), r3 = hash(seed * 9.17 + 3), r4 = hash(seed * 1.93 + 4);
      // ~6% dead (user, 23 Nov): snags in the woods, wet ground, hedgerows and pastures, a few by the road; none in yards or on streets
      const dead = role !== 'yard' && role !== 'street' && role !== 'osm' && (kit.snag || kit.deadpj) && hash(seed * 5.37 + 9) < (this.desert ? .04 : .06);
      // [nyc-alive, item 3] profile.treeStretches [{ lat, lon, r, mix }]: the drive's planted and mapped trees in species
      // stretches — the elms by the Mall, the London planes, the pin oaks, a run of ginkgos — not one mix stirred along it
      const st = !dead && (role === 'avenue' || role === 'osm') ? this._stretchAt(x, z) : null;
      // ([5 Dec, Long Valley's Pic des Brumes] profile.trees.alpine { fromM, fullM, sparseM, treelineM, mix }: by height,
      //  the hardwoods give way to conifers — mixed from fromM, all conifer by fullM — thinning above sparseM, none past
      //  the tree line)
      const AL = this.profile.trees?.alpine;
      let alp = false;
      // (under the snow: conifers only — no hedge, yard or orchard tree, no brush)
      const snowed = !!AL && !!this.world.snowedAt?.(x, z);
      if (this.world.volcanicAt?.(x, z) || this.world.desertAt?.(x, z, 0, false)) return false;   // ([7 Dec] Île de Braise: no trees on the ash and the lava)
      if (this.world.moorAt?.(x, z) && hash(x * .137 + z * .071) > .04) return false;   // ([7 Dec] the moor: open — a wind-bent tree now and then)
      if (snowed && (role === 'hedge' || role === 'yard' || role === 'orn' || role === 'pasture' || role === 'wet')) return false;
      if (AL && (snowed || (role !== 'street' && role !== 'osm'))) {
        const h = this.world.heightAt(x, z) ?? 0;
        if (h > AL.treelineM || (h > AL.sparseM && hash(seed * 2.31 + 5) < (h - AL.sparseM) / (AL.treelineM - AL.sparseM))) return false;
        alp = snowed || hash(seed * 4.77 + 6) < Math.min(1, Math.max(0, (h - AL.fromM) / (AL.fullM - AL.fromM)));
      }
      const name = dead ? (this.desert ? 'deadpj' : 'snag') : pick(alp ? AL.mix : st ? MIX[st] || MIX[role] : MIX[role], r1), sp = kit[name];   // (the desert's dead: silver pinyon and juniper)
      if (!sp) return false;   // (a species this map doesn't build)
      // the age mix: saplings and young trees, mostly mature, a few old giants away from the road
      // ([tester feedback 29 Nov] "size of trees": a wider age mix — ~12 % young (0.32–0.6), ~20 % half grown, ~7 % big
      //  old ones (to 1.4×) — and the height varied apart from the spread)
      let k = age ?? (r2 < .12 ? .32 + r2 / .12 * .28 : r2 < .32 ? .6 + (r2 - .12) * 1.25 : r2 > .93 ? 1.15 + (r2 - .93) * 3.5 : .85 + (r2 - .32) * .49);
      k *= .92 + r3 * .16;
      const de = edgeOf(x, z);
      const mapped = role === 'osm';   // (a map's own mapped trees — NYC's Mall elms: where OSM puts them, close to the walk, the crowns over it)
      const over = !!extra?.overhang;
      if (de < (mapped ? 1.5 : over ? 3 : 4)) return false;   // trunks ≥ 4 m from the road's edge (3 m: an avenue's)
      if (k > 1.15 && de < 14) k = 1.15;
      // ([10 Dec audit, Long Valley: "large dark flat tree cards right beside the road" at Les Granges and Le Mur] they were
      //  the alpine mix's spruces and firs, grown models, their lowest boughs sweeping out as wide as the crown — at 4 m
      //  from the edge the chase camera rode through them and big dark flat boughs filled the frame. An alpine conifer
      //  keeps its skirt's width (1.25 × the crown's) and 4 m more off the road's edge, smaller if that is what fits there.)
      if (alp && /spruce|hemlock|fir|pine/.test(name) && de < sp.r * k * 1.25 + 4) { k = Math.min(k, (de - 4) / (sp.r * 1.25)); if (k < .5) return false; }
      // a crown reaching over the road: smaller, so it clears the chase camera (an avenue's: let to arch over, its
      // crown high above the camera)
      if (sp.r * k > de + 1.5 && !mapped && !over) k = Math.max(.45, (de + 1.5) / sp.r);
      // ([cdb polish, 11 Dec] profile.trees.roadClear { trunkM, crownGapM } — Côte des Brumes, review item 3: on the Combe de
      //  Fer and the Haut-Col the chase camera rode inside the crowns, flat leaf sheets over a third of the frame: the
      //  trunks further off the edge and no crown reaching over it — smaller to fit, or none)
      const RC = !mapped && !over && this.profile.trees?.roadClear;
      if (RC) {
        // (a conifer's lowest boughs sweep out ~1.3 × its crown's radius, at the camera's height on a hillside above the road)
        const cf = /spruce|hemlock|fir|pine/.test(name), rr = sp.r * (cf ? 1.3 : 1);
        if (de < RC.trunkM + (cf ? 2 : 0)) return false;
        const reach = de - RC.crownGapM;
        if (rr * k > reach) { k = reach / rr; if (k < .45) return false; }
      }
      let crown = sp.r * k * .85;
      if (!clearOf(x, z, crown, mapped)) { k *= .6; crown = sp.r * k * .85; if (k < .35 || !clearOf(x, z, crown, mapped)) return false; }
      const T = { x, z, y: W.surfaceH(x, z) - .15, sp: name, v: pickVariant(sp, this.fall ? this._capFall(name, fallVariant(sp, r4, this.peak)) : 0, hash(seed * 2.31 + 5)), s: k, sy: k * (.84 + hash(seed * 4.77 + 6) * .3), rot: seed * 40 % 6.283, tint: .9 + r3 * .18, deep: de > 30 };
      if (extra?.lean && !/pine|hemlock|spruce|arborvitae/.test(name)) T.lean = extra.lean;
      out.push(T);
      return true;
    };
    const shrubs = this.treeKit.understory;
    // [tester feedback 29 Nov] understory families: a thicket is mostly one (sumac's, dogwood's, the hazels' …), picked
    // by a slow noise so neighbouring thickets differ
    const THICKETS = [['sumac', 'sumac2', 'sumac3', 'sumac'], ['dogwood', 'viburnum', 'dogwood'], ['buckthorn', 'dogwood'], ['spicebush', 'hazel', 'spicebush'], ['hazel', 'buckthorn', 'viburnum'], ['redcedar', 'buckthorn', 'sumac2']];
    const familyAt = (x, z) => THICKETS[Math.min(THICKETS.length - 1, Math.floor(hash(Math.floor((x + vnoise(x / 30, z / 30) * 25) / 45) * 7.31 + Math.floor((z + vnoise(x / 30 + 5, z / 30) * 25) / 45) * 3.17) * THICKETS.length))];
    const under = (x, z, name, seed, s = 1) => {
      if (!shrubs[name]) return;   // (a shrub this map doesn't build)
      if (!/rock|stump|log/.test(name) && ((this.profile.trees?.alpine && W.snowedAt?.(x, z)) || W.volcanicAt?.(x, z) || W.desertAt?.(x, z, 0, false))) return;   // ([7 Dec] none on Île de Braise either)   // ([5 Dec] no shrub or fern under the snow)
      if (edgeOf(x, z) < 2.5 || !clearOf(x, z, 1.5) || (!/fern|rock|stump|log/.test(name) && nearCf(x, z))) return;
      out.push({ x, z, y: W.surfaceH(x, z) - .05, sp: name, v: 0, s: s * (.8 + hash(seed) * .5), rot: seed * 23 % 6.283, tint: .9 + hash(seed * 3) * .2 });
    };
    // a stand of trees round each rail approach's end: the line runs off into the woods
    for (const R of this._railZones) for (const E of R.ends) {
      if (E.x < x0 - 30 || E.x >= x0 + TILE + 30 || E.z < z0 - 30 || E.z >= z0 + TILE + 30) continue;
      for (let k = 0; k < 26; k++) {
        const h = hash(k * 7.7 + E.x), along = E.s * (2 + hash(k * 3.1 + E.z) * 30), across = (hash(k * 5.3 + E.x * .1) - .5) * 26;
        const x = E.x + R.u.x * along + R.v.x * across, z = E.z + R.u.z * along + R.v.z * across;
        if (x < x0 || x >= x0 + TILE || z < z0 || z >= z0 + TILE) continue;
        // (past the end the strip is clear: trees may stand on the line's continuation, in front of it)
        if (h < .2) under(x, z, h < .1 ? 'buckthorn' : 'sapling', k + E.x); else tree(x, z, 'woods', Math.round(x * 13 + z * 7) + k, .7 + h * .4);
      }
    }
    // OSM's mapped trees
    mappedNow = true;
    for (const p of this.osmTrees.get(t.key) || []) tree(p.x, p.z, MIX.osm ? 'osm' : this.urban(p.x, p.z) ? 'yard' : 'woods', Math.round(p.x * 7 + p.z * 13));
    mappedNow = false;   // (a map's own mix for them: NYC's elms and planes)
    // street trees in the villages (the urban streets with a sidewalk or a verge)
    for (const piece of W.tiles.get(t.key)?.pieces || []) {
      if (due()) yield;
      const e = piece.e;
      if (!ROADS.has(e.kind) || e.kind === 'alley') continue;
      const half = W.wOf(e) / 2, walk = W.walkOf ? W.walkOf(e) : 0;
      for (let i = Math.max(piece.a, 2); i < Math.min(piece.b, e.n - 1); i += 2) {
        if (e._deck?.[i] || hash(e.id.length * 977 + i * 131 + e.n) < .4) continue;
        const dx = e.x[i + 1] - e.x[i - 1], dz = e.z[i + 1] - e.z[i - 1], l = Math.hypot(dx, dz) || 1;
        for (const side of [-1, 1]) {
          const off = half + (walk ? walk + 1.6 : 4.5), x = e.x[i] - dz / l * off * side, z = e.z[i] + dx / l * off * side;
          if (!this.urban(x, z) || hash(i * 17 + side * 5 + e.n * 3) < .5) continue;
          tree(x, z, 'street', i * 7 + side + e.n * 11, .7 + hash(i * 3 + side) * .3);
        }
      }
    }
    // yard trees: beside or behind each house (its front faces the road), rarely in front
    for (const b of this.host.buildingChunks.get(t.key) || []) {
      const R = this.kit.plans.get(b.k); if (!R || b.hidden || R.inCanal) continue;
      const r = R.rects?.[0] ?? R.rects?.get?.(0); if (!r) continue;
      const back = [[0, 1], [-1, 0], [0, -1], [1, 0]][R.front] || [0, 1];   // (front 0: −v, 1: +u, 2: +v, 3: −u)
      const n = 1 + Math.floor(hash(b.k * 1.7) * 3.2);
      for (let q = 0; q < n; q++) {
        const h = hash(b.k * 5.3 + q * 11), sideways = q % 2 === 1;
        const [au, av] = sideways ? [back[1] === 0 ? 0 : (h < .5 ? -1 : 1), 0] : back;
        const du = sideways ? (h < .5 ? -1 : 1) * (r.hu + 4 + h * 4) : au * (r.hu + 5 + h * 8) + (hash(q + b.k) - .5) * r.hu * 1.6;
        const dv = sideways ? (hash(q * 3 + b.k) - .5) * r.hv : av * (r.hv + 5 + h * 8) + (hash(q * 7 + b.k) - .5) * r.hv * 1.4;
        const x = r.cx + r.ux * du + r.vx * dv, z = r.cz + r.uz * du + r.vz * dv;
        tree(x, z, 'yard', b.k * 13 + q, .65 + h * .45);
      }
      // ornamentals (user, 23 Nov): by the front corners or a step out in the side yard — a Japanese maple, a crab, a blue
      // spruce, arborvitae, a birch clump; now and then a row of arborvitae along a side lot line
      if (hash(b.k * 2.9) < .75 && (R.kind === 'house' || R.kind === 'village-house' || R.kind === 'farmhouse-ny')) {
        const fu = -back[0], fv = -back[1], m = 1 + (hash(b.k * 4.1) < .45 ? 1 : 0);
        for (let q = 0; q < m; q++) {
          const h = hash(b.k * 6.7 + q * 3.3), side = (q === 0) === (h < .5) ? -1 : 1, out = 2.5 + h * 3.5;
          const du = fu ? fu * (r.hu + out) : side * (r.hu + 1.5 + h * 2), dv = fv ? fv * (r.hv + out) : side * (r.hv + 1.5 + h * 2);
          const x = r.cx + r.ux * du + r.vx * dv, z = r.cz + r.uz * du + r.vz * dv;
          tree(x, z, 'orn', b.k * 17 + q, .8 + h * .3);
        }
        if (hash(b.k * 8.3) < .12) {   // an arborvitae row down one side
          const sg = hash(b.k * 9.1) < .5 ? -1 : 1;
          for (let q = 0; q < 5; q++) {
            const along = (q / 4 - .5) * 2 * (fu ? r.hv : r.hu) * 1.2, du = fu ? sg * (r.hu + 4) : along, dv = fu ? along : sg * (r.hv + 4);
            tree(r.cx + r.ux * du + r.vx * dv, r.cz + r.uz * du + r.vz * dv, 'arbor', b.k * 19 + q, .9);
          }
        }
      }
      if ((b.k & 7) === 0) yield;
    }
    // the old-growth hero area's own stands, floor and debris (toolbox/vegetation/old-growth.js), on its own codes
    const og = this.oldGrowth;
    if (og?.touches(x0, z0, TILE)) yield* og.treesJob(x0, z0, TILE, out, this.treeKit, (x, z, r) => clearOf(x, z, r));
    // the land cover: woods (edges graded), wetland, hedgerows between fields, the odd pasture tree
    const step = 8;
    let cells = 0;
    for (let x = x0 + step / 2; x < x0 + TILE; x += step) for (let z = z0 + step / 2; z < z0 + TILE; z += step) {
      if ((++cells & 7) === 0 && due()) yield;   // ([perf wave A, #2] every 8 cells: once a 50-cell column had run ~40 ms past its slice)
      const h1 = hash(Math.round(x * 3.1) * 92821 + Math.round(z * 1.7)), jx = x + (h1 - .5) * step * .9, jz = z + (hash(Math.round(x * 5.3) + Math.round(z * 7.9) * 31) - .5) * step * .9;
      const c = this.landAt(jx, jz), seed = Math.round(jx * 11) + Math.round(jz * 13) * 7, h2 = hash(seed * 1.31);
      if (c >= LAND.oldGrowth && c <= LAND.ogBlowdown) continue;   // (the hero area's: placed above)
      // [plants phase 4, 27 Nov] the desert by plant community (DESERT_COMMUNITIES, below the class): which one from the
      // cover, the height, the slope and its aspect, the creek and the road (claude/desert-plant-life-plan.md)
      if (this.desert && (c === LAND.sand || (c >= LAND.pj && c <= LAND.slick) || c === LAND.wetland || (c === 43 && h1 < .5))) {
        const de = edgeOf(jx, jz), cm = desertCommunityOf(this, jx, jz, c, de, LAND), r = hash(seed * 2.3);
        if (h1 < cm.trees * this.q.trees) {
          tree(jx, jz, cm.role, seed, cm.role === 'woods' && c === LAND.sage ? .6 + h2 * .4 : null);
          if (cm.grove && hash(seed * 6.1) < cm.grove) { const a = hash(seed * 7.9) * 6.283, d = 3.5 + hash(seed * 2.6) * 2.5; tree(jx + Math.cos(a) * d, jz + Math.sin(a) * d, cm.role, seed * 17 + 3); }
          continue;
        }
        if (r < cm.shrubs) {
          const name = pickShrub(cm.list, hash(seed * 5.9));
          under(jx, jz, name, seed, name.startsWith('tumble') ? 1 : .8 + h2 * .4);
          // (shrubs grow in clumps round the first — sage and saltbush flats run 20–40% cover, the photos' dune margins
          //  as thick: one spot every 8 m can't reach that alone)
          for (let q = 0, nq = Math.floor(hash(seed * 8.3) * (cm.clump || 0) + .5); q < nq; q++) {
            const a = hash(seed * 3.1 + q) * 6.283, d = 1.6 + hash(seed * 6.7 + q) * 2.4, nm = hash(seed * 2.2 + q) < .6 ? name : pickShrub(cm.list, hash(seed * 9.4 + q));
            if (!nm.startsWith('tumble') && !nm.startsWith('redrock')) under(jx + Math.cos(a) * d, jz + Math.sin(a) * d, nm, seed * 13 + q, .7 + hash(seed * 1.7 + q) * .5);
          }
          if (cm.tumble && hash(seed * 4.7) < cm.tumble) under(jx + 1.1, jz + .6, 'tumbleweed', seed + 1);
        }
        continue;
      }
      if (c === LAND.woods || c === LAND.outside) {
        // how open it is round here: the woodlot's edge
        let open = 0; for (const [ox, oz] of [[11, 0], [-11, 0], [0, 11], [0, -11]]) if (this.landAt(jx + ox, jz + oz) !== c) open++;
        const de = edgeOf(jx, jz);
        if (open >= 1 && h2 < .45) {
          // the graded edge: shrubs, sumac (scarlet now), saplings, goldenrod — [tester feedback 29 Nov] in thickets
          // and gaps (a slow patchiness), each thicket one family of shrubs, not an even scatter of singles
          const r = hash(seed * 2.9), thick = vnoise(jx / 19 + 2.3, jz / 19 - 5.1);
          if (thick < .3) { if (r < .3) under(jx, jz, 'goldenrod', seed); continue; }   // a gap: grass, a little goldenrod
          const fam = familyAt(jx, jz);
          if (r < .62) {
            under(jx, jz, fam[Math.floor(hash(seed * 3.3) * fam.length)], seed);
            if (hash(seed * 4.4) < .35) { const a = hash(seed * 5.5) * 6.283, d = 1.6 + hash(seed * 6.6) * 1.4; under(jx + Math.cos(a) * d, jz + Math.sin(a) * d, fam[Math.floor(hash(seed * 7.7) * fam.length)], seed + 1); }
          }
          else if (r < .75) under(jx, jz, 'sapling', seed, .9);
          else if (r < .88) tree(jx, jz, 'woods', seed, .4 + r * .3);
          else under(jx, jz, 'goldenrod', seed);
          continue;
        }
        // the forest floor near the road (user, 23 Nov: "forest understory … 2D sprite ferns", with logs, stumps and rocks):
        // ferns in clumps where the ground's damp and shaded (a slow patchiness), a fallen log, a stump, a mossy rock
        const ferny = vnoise(jx / 17 + 4.1, jz / 17 - 2.7), fernAt = (fx, fz, k) => { if (hash(seed * 7.3 + k) < ferny * 1.1 - .15) under(fx, fz, hash(seed * 9.1 + k) < .5 ? 'fern' : 'fern2', seed * 3.7 + k, .75 + ferny * .5); };
        if (h1 < (c === LAND.woods ? .82 : .45) * this.q.trees) { if (!tree(jx, jz, this.world.nearWater?.(jx, jz) ? 'wet' : 'woods', seed) && de < 90) fernAt(jx, jz, 0); }
        else if (de < 90 && de > 4) {
          const r = hash(seed * 4.1);
          // ([nyc-alive, item 5] profile.noLogs: a kept park — no fallen logs or stumps on its lawns (the flat brown "slab"
          //  beside the East Drive by the Met was a fallen log): a fieldstone there instead)
          if (r < .06) under(jx, jz, this.profile.noLogs ? 'rock' : r < .035 ? 'log' : r < .05 ? 'stump' : 'stump2', seed);
          else if (r < .1) under(jx, jz, r < .085 ? 'rock' : 'rock2', seed);
          else fernAt(jx, jz, 1);
        }
        // a second fern in a clump, a step off
        if (c === LAND.woods && de < 90 && de > 4 && ferny > .4) for (let q = 0; q < 3; q++) fernAt(jx + (hash(seed * 5.1 + q) - .5) * 6, jz + (hash(seed * 5.5 + q) - .5) * 6, 2 + q);
      } else if (c === LAND.wetland) {
        if (h1 < .25) tree(jx, jz, 'wet', seed); else if (h1 < .4) under(jx, jz, h1 < .32 ? 'dogwood' : h1 < .36 ? 'spicebush' : 'viburnum', seed);
      } else if (FIELD(c) && c !== LAND.farmyard) {
        // a hedgerow where this field meets another (a different crop, rows, or the woods)
        let edge = false; for (const [ox, oz] of [[6, 0], [-6, 0], [0, 6], [0, -6]]) { const n = this.landAt(jx + ox, jz + oz); if (n !== c && (FIELD(n) || n === LAND.woods)) { edge = true; break; } }
        if (edge) { if (h1 < .32) tree(jx, jz, 'hedge', seed); else if (h1 < .55) { const fam = familyAt(jx, jz); under(jx, jz, fam[Math.floor(hash(seed * 3.3) * fam.length)], seed); } }
        else if (c === LAND.pasture && h1 < .006) tree(jx, jz, 'pasture', seed, 1.05 + h2 * .2);
      } else if (c === LAND.yards || c === LAND.grass) {
        // (openLawns — NYC: the lawns stay open, their trees in the margins along the paths and the woods' edges)
        if (this.profile.openLawns && c === LAND.grass) {
          let edge = false; for (const [ox, oz] of [[14, 0], [-14, 0], [0, 14], [0, -14]]) if (this.landAt(jx + ox, jz + oz) !== LAND.grass) { edge = true; break; }
          if (edge ? h1 < .22 : h1 < .006) tree(jx, jz, 'yard', seed);
        } else if (h1 < (c === LAND.yards ? (this.rural ? .02 : .1) : this.rural ? .008 : .06)) tree(jx, jz, 'yard', seed);
      } else if (!this.rural && c === LAND.paved) {
        if (h1 < .008) tree(jx, jz, 'street', seed, .8);
      }
    }
    // roadside thickets: sumac (scarlet now), dogwood and buckthorn in clumps behind the brush, every so often
    if (this.rural && !this.desert) for (const piece of W.tiles.get(t.key)?.pieces || []) {
      const e = piece.e; if (!ROADS.has(e.kind) || e.kind === 'alley' || (W.walkOf && W.walkOf(e))) continue;
      const half = W.wOf(e) / 2;
      for (let i = Math.max(piece.a, 1); i < Math.min(piece.b, e.n - 1); i += 2) for (const side of [-1, 1]) {
        const h = hash(e.x[i] * .173 + e.z[i] * .291 + side * 3.7); if (h > .22) continue;
        const dx = e.x[i + 1] - e.x[i], dz = e.z[i + 1] - e.z[i], l = Math.hypot(dx, dz) || 1, nx = -dz / l * side, nz = dx / l * side;
        const lc = this.landAt(e.x[i] + nx * (half + 7), e.z[i] + nz * (half + 7));
        if (lc === LAND.yards || lc === LAND.paved || lc === LAND.building || lc === LAND.plaza) continue;
        const n = 3 + Math.floor(h * 14);
        // ([tester feedback 29 Nov] each thicket one family: a sumac stand, a dogwood–viburnum one, hazel and spicebush …)
        const fam = hash(h * 31.7) < .4 ? THICKETS[0] : THICKETS[1 + Math.floor(hash(h * 41.3) * (THICKETS.length - 1))];
        for (let k = 0; k < n; k++) {
          const r = hash(h * 97 + k * 3.3), along = (r - .5) * 9, d = half + 5.8 + hash(h * 13 + k) * 3;
          const x = e.x[i] + dx / l * along + nx * d, z = e.z[i] + dz / l * along + nz * d, seed = Math.round(x * 7 + z * 13) + k;
          under(x, z, fam[Math.floor(hash(seed * 1.9) * fam.length)], seed);
        }
      }
    }
    // [zwift-look] the park planting along the ways (profile.avenue, profile.understory: park-planting.js)
    if (this.profile.avenue || this.profile.understory) {
      const G = new Map(), C = 6, gk = (x, z) => Math.floor(x / C) * 100003 + Math.floor(z / C);
      for (const o of out) { const k = gk(o.x, o.z); (G.get(k) || G.set(k, []).get(k)).push(o); }
      const occupied = (x, z, r) => { for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) for (const o of G.get(gk(x + a * C, z + b * C)) || []) if (Math.hypot(o.x - x, o.z - z) < r && kit[o.sp]) return true; return false; };
      // (none of it across a landmark's view: the line from it to the nearest way sample 25–160 m off — the QC's
      //  viewBlocked rule — kept 4 m clear)
      const LV = (this._lmViews ||= (this.heroes.json?.landmarks || []).filter((l) => l.center).map((l) => {
        const c = this.world.proj.toLocal(l.center[0], l.center[1]); let best = null;
        for (const e of this.world.G.edges) for (let i = 0; i <= e.n; i++) { const d = Math.hypot(e.x[i] - c.x, e.z[i] - c.z); if (d > 25 && d < 160 && (!best || d < best.d)) best = { d, x: e.x[i], z: e.z[i] }; }
        return best && { ax: best.x, az: best.z, dx: c.x - best.x, dz: c.z - best.z };
      }).filter(Boolean));
      const nearLm = (x, z) => LV.some((v) => { const L2 = v.dx * v.dx + v.dz * v.dz, t = ((x - v.ax) * v.dx + (z - v.az) * v.dz) / L2; return t > .03 && t < .92 && Math.hypot(v.ax + v.dx * t - x, v.az + v.dz * t - z) < 4; });
      const landOk = (x, z) => { if (nearLm(x, z)) return false; const c = this.landAt(x, z); return c !== LAND.water && c !== LAND.building && c !== LAND.plaza && c !== LAND.paved && !this.inWater(x, z) && !(c >= LAND.oldGrowth && c <= LAND.ogBlowdown); };
      yield* planParkPlanting({ pieces: (W.tiles.get(t.key)?.pieces || []).filter((p) => !p.e._cf), half: (e) => W.wOf(e) / 2, walk: (e) => (W.walkOf ? W.walkOf(e) : 0),
        tree, under, occupied, landOk, avenue: this.profile.avenue, understory: this.profile.understory });
    }
    // [Long Valley visual pass, 9 Dec] (?look=photo, profile.bocage) the lanes' hedge banks and walls: planned here, their
    // hedges planted with the rest (the understory's shrubs on the banks' tops), the banks drawn with the furniture
    if ((this.world.photo || this.profile.kit === 'breton') && this.profile.bocage) {   // ([cdb polish, 11 Dec] the Breton kit: in the default look too)
      yield; t.bocage = yield* planBocage(this, t, { ...this.profile.bocage, LAND, TILE });
      const HEDGE = [['buckthorn', 'buckthorn', 'hazel'], ['buckthorn', 'dogwood', 'buckthorn'], ['hazel', 'buckthorn', 'buckthorn'], ['buckthorn', 'viburnum', 'buckthorn']];   // (mostly buckthorn: it holds its green — the map's late summer)
      hedgePlants(t.bocage, (x, y, z, name, s, seed) => { if (shrubs[name]) out.push({ x, z, y, sp: name, v: 0, s: s * (.8 + hash(seed) * .5), rot: seed * 23 % 6.283, tint: .85 + hash(seed * 3) * .2 }); },
        (x, z, seed) => tree(x, z, 'hedge', Math.round(seed)), HEDGE);
    }
    yield;
    plantTile(this.forest, t.key, out);   // [blocks] the planting API
    t.trees = out;
    // the trees' stand-ins for the baked shadows (graph-world: golden hour baked): a crown and a trunk each, never drawn
    if (this.world.baked) { const px = {}; yield; yield* treeProxiesJob(out, kit, px); if (px.mesh) this._add(t, px.mesh); }
    this.stats.trees += out.length;
  }

  // ------------------------------------------------------------------ homesteads (rural maps)
  /** The nearest way of a kind a driveway meets (not a trail), searched out to maxR. */
  _roadNearFar(x, z, maxR) {
    let best = null; const R = Math.ceil(maxR / 20), gx = Math.floor(x / 20), gz = Math.floor(z / 20), w = this.world;
    for (let a = -R; a <= R; a++) for (let b = -R; b <= R; b++) {
      const arr = this._segGrid.get(cellKey(gx + a, gz + b)); if (!arr) continue;
      for (let k = 0; k < arr.length; k += 2) {
        const e = arr[k], i = arr[k + 1];
        if (e.kind === 'path' || e._deck?.[i]) continue;
        const ax = e.x[i], az = e.z[i], dx = e.x[i + 1] - ax, dz = e.z[i + 1] - az, l2 = dx * dx + dz * dz || 1;
        const t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / l2)), px = ax + dx * t, pz = az + dz * t, d = Math.hypot(x - px, z - pz);
        if (d > maxR || (best && d >= best.d)) continue;
        const l = Math.sqrt(l2); best = { e, i, d, px, pz, half: w.wOf(e) / 2, y: e.ele[i] + (e.ele[i + 1] - e.ele[i]) * t, dx: dx / l, dz: dz / l };
      }
    }
    return best;
  }
  /** Each house's driveway, mailbox and outbuildings (toolbox/city/homesteads.js), planned before the trees. */
  *_planHomesteads(t) {
    const ctx = {
      roadNear: (x, z, r) => this._roadNearFar(x, z, r),
      free: (x, z, pad) => !canalAt(x, z, pad + 1) && !this.host.buildingNear(x, z, pad) && !this.kit.occupied(x, z, pad) && !this.onRoad(x, z, pad + 1) && !this.inWater(x, z) && !this._railCovers(x, z, pad),
      breton: this.profile.kit === 'breton',   // ([cdb polish, 11 Dec] gravel cours, no mailboxes, cars or American yard props)
      groundH: (x, z) => this.world.surfaceH(x, z),   // ([cdb polish 2] no drive up to a deck)
    };
    t.homes = []; t.aprons = [];
    for (const b of this.host.buildingChunks.get(t.key) || []) {
      const R = this.kit.plans.get(b.k);
      // ([cdb polish 2, 12 Dec] review item 31) the Breton kit: every house, row and farm building stands on a strip of
      //  chippings and flags round its main block (homesteads.js driveStrips) — not straight on the grass
      if (ctx.breton && R && !b.hidden && !R.inCanal && R.rects?.[0] && !['church', 'works', 'ruin'].includes(R.archetype)) t.aprons.push({ r: R.rects[0], w: R.kind === 'rowhouse' ? 1.1 : .9 });
      if (!R || b.hidden || R.inCanal || !['house', 'village-house', 'farmhouse-ny'].includes(R.kind)) continue;
      if (ctx.breton && R.rects?.[0] && this.world.moorAt?.(R.rects[0].cx, R.rects[0].cz)) continue;   // ([cdb polish, 11 Dec] the moor: open heather, no drives)
      const H = planHomestead(R, ctx);
      if (H) t.homes.push(H);
      if (due()) yield;
    }
    this._curHomes = t.homes;
  }
  _drivewayNear(x, z, r) { return nearDrive(this._curHomes || [], x, z, r); }
  *_drawHomesteads(t) {
    if (!t.homes?.length && !t.aprons?.length) return;
    const g = (x, z) => this.world.surfaceH(x, z);   // ([test ride 28 Nov] the ground as drawn: driveways and homes no longer sunk)
    for (const H of t.homes) { yield* drawHomesteadJob(t.kitM, H, g, due); if (due()) yield; }   // ([hitch pass 30 Nov] paused between props)
    // the homes' parked cars (on the drive by the house; a farm's often a truck)
    const P = new ParkedCars();
    for (const H of t.homes) if (H.car && hash(H.car.seed * 3.9 + .7) < this.carKeep) { const c = H.car, q = carGroundPose(g, c.x, c.z, c.yaw); P.add(c.x, q.y + 0.05, c.z, c.yaw, { ...pickCar(seeded(c.seed), 'rural', c.setting), pitch: q.pitch, roll: q.roll }); this.stats.cars++; }   // ([test ride 28 Nov] on all four wheels)
    this._parked(t, P);
    // front yards (the "frontYards" effect: toolbox/city/front-yards.js): fences, hedges, foundation shrubs, beds
    if (this.world.frontYards) {
      const ctx = { free: (x, z, pad) => !canalAt(x, z, pad + 1) && !this.host.buildingNear(x, z, pad) && !this.kit.occupied(x, z, pad) && !this.onRoad(x, z, pad + 1) && !this.inWater(x, z), driveNear: (x, z, r) => this._drivewayNear(x, z, r) };
      let n = 0;
      for (const H of t.homes) { if (due()) yield; const R = this.kit.plans.get(H.key); if (R && drawFrontYard(t.kitM, planFrontYard(R, H, ctx, this.world.frontYards), g)) n++; }
      this.stats.frontYards = (this.stats.frontYards || 0) + n;
    }
    const geo = driveStrips(t.homes, g, t.aprons || []);
    if (geo) { const m = gpuOnly(new THREE.Mesh(geo, this.lotMaterial)); m.name = `Driveways ${t.key}`; m.receiveShadow = true; this._add(t, m); }   // ([cdb polish 2, owner: memory] the arrays let go once drawn: the Breton aprons had kept ~6 MB on the CPU)
    this.stats.driveways = (this.stats.driveways || 0) + t.homes.length;
  }

  // ------------------------------------------------------------------ fields and roadsides (rural maps)
  /** The crop at (x, z) for the 3D rows: CNY's corn fields (codes 20–23, their rows' heading in the code), SKAN's
   *  WorldCover cropland (code 10: the ground shader's own field pick, js/world/toolbox/landscape/farm-kit.js). */
  _cropAt(x, z) {
    const c = this.landAt(x, z);
    if (c >= 20 && c <= 23) {
      const a = (c - 20) * Math.PI / 4, ns = Math.sign(this.landBox.z0 - this.landBox.z1) || 1;
      return { crop: 'corn', heading: Math.atan2(ns * Math.sin(a), Math.cos(a)), per: .9 };
    }
    if (c === LAND.crops) { const k = skanCrop(x, z); return { crop: this.profile.cropSwap?.[k.crop] || k.crop, heading: k.heading + Math.PI / 2 }; }   // ([11 Dec] profile.cropSwap: Long Valley's soy fields are sunflowers)
    if (c === 28) return { crop: 'hay', heading: 0 };
    if (c >= 24 && c <= 27) return { crop: 'stubble', heading: 0 };
    return null;
  }
  *_farmland(t) {
    const W = this.world, x0 = t.i * TILE, z0 = t.j * TILE, g = (x, z) => W.surfaceH(x, z), M = t.kitM;   // ([test ride 28 Nov] as drawn)
    // standing corn and soybeans: row cards, near the camera only
    this.cropMat ||= cropMaterial(this.treeTime);
    // (the standing crops only near the camera, as the verges: drawn to 300 m, built within VERGE_IN + 80; ~136 MB on
    //  High when every loaded tile's were built)
    if (Math.hypot(t.cx - W.camera.position.x, t.cz - W.camera.position.z) - TILE * .71 < VERGE_IN + 80) yield* this._cropsJob(t); else t.cropsPending = true;
    yield;
    // round bales on the hay and the stubble
    for (let x = x0 + 11; x < x0 + TILE; x += 22) for (let z = z0 + 11; z < z0 + TILE; z += 22) {
      const h = hash(Math.round(x) * 7.1 + Math.round(z) * 3.3), jx = x + (h - .5) * 16, jz = z + (hash(h * 91) - .5) * 16;
      const c = this._cropAt(jx, jz), lc = this.landAt(jx, jz);
      const p = c?.crop === 'hay' ? .3 : c?.crop === 'stubble' ? .12 : lc === LAND.pasture ? .03 : 0;
      if (h >= p || this.onRoad(jx, jz, 6) || this.host.buildingNear(jx, jz, 4) || this.inWater(jx, jz) || this.world.snowedAt?.(jx, jz) || this.world.volcanicAt?.(jx, jz) || this.world.moorAt?.(jx, jz) || this.world.desertAt?.(jx, jz, 0, false)) continue;
      const n = 1 + Math.floor(hash(h * 13) * 3);   // ones and twos and threes, as the baler dropped them
      for (let k = 0; k < n; k++) (this.profile.kit === 'breton' ? roundBale : bale)(M, jx + k * 2.1 * Math.cos(h * 9), g(jx, jz), jz + k * 2.1 * Math.sin(h * 9), h * 9 + k * .2, hash(h * 5) < .3, hash(h * 17 + k));   // ([cdb polish, 11 Dec] the Breton kit: real round bales)
      // now and then a hay wagon left out by the bales, half loaded
      if (c?.crop === 'hay' && hash(h * 23) < .12 && this.profile.kit !== 'breton') { const wx = jx + Math.cos(h * 9 + 1.6) * 5, wz = jz + Math.sin(h * 9 + 1.6) * 5; if (!this.onRoad(wx, wz, 4) && !this.host.buildingNear(wx, wz, 4)) hayWagon(M, wx, g(wx, wz), wz, h * 9 + .4, hash(h * 29)); }
    }
    yield;
    // the country roads' edges: the ditch, its grass and brush, the poles (_roadsides); then fence and wall runs
    // (the grass and brush only for a tile near the camera — drawn to 240 m, built within VERGE_IN, dropped beyond
    // VERGE_OUT: user, 23 Nov, phones reloading — every loaded tile's verge to 1.3 km was 270–420 MB of geometry)
    const N = new MeshBuilder({ aGlow: 1 }), vNear = this.gfx.verge && Math.hypot(t.cx - W.camera.position.x, t.cz - W.camera.position.z) - TILE * .71 < VERGE_IN;
    yield* this._roadsides(t, N, M, vNear ? 'all' : 'struct');
    if (!vNear) t.vergePending = true;
    for (const piece of W.tiles.get(t.key)?.pieces || []) {
      if (due()) yield;
      const e = piece.e; if (!ROADS.has(e.kind) || e.kind === 'alley') continue;
      const half = W.wOf(e) / 2, walk = W.walkOf ? W.walkOf(e) : 0;
      if (walk) continue;   // (a village street with sidewalks: no fences, no verge)
      for (let i = Math.max(piece.a, 1); i < Math.min(piece.b, e.n - 1); i++) {
        if (e._deck?.[i] || e._deck?.[i + 1]) continue;
        const dx = e.x[i + 1] - e.x[i], dz = e.z[i + 1] - e.z[i], l = Math.hypot(dx, dz) || 1, nx = -dz / l, nz = dx / l;
        for (const side of [-1, 1]) {
          const at = (k, off) => ({ x: e.x[k] + nx * off * side, z: e.z[k] + nz * off * side });
          // fences and walls, in runs of ~60 m chosen by what's beside the road
          if (i < 2 || i > e.n - 3) continue;
          const blk = Math.floor(i / 6), hb = hash(e.n * 1.31 + blk * 7.7 + side * 3.3 + e.x[0] * .01);
          const o = half + 5.5, a = at(i, o), b = at(i + 1, o), m = { x: (a.x + b.x) / 2, z: (a.z + b.z) / 2 };
          const lc = this.landAt(m.x + nx * side * 4, m.z + nz * side * 4), cr = this._cropAt(m.x + nx * side * 4, m.z + nz * side * 4);
          const pasture = lc === LAND.pasture || cr?.crop === 'hay', woodsOrCrop = lc === LAND.woods || (cr && cr.crop !== 'hay');
          let kind = pasture ? (hb < .55 ? 'wire' : hb < .7 ? 'board' : null) : woodsOrCrop ? (hb < .3 ? 'stone' : null) : null;
          if (this.profile.kit === 'breton') kind = null;   // ([cdb polish, 11 Dec] no ranch fences: the lanes' hedge banks and dry-stone walls — planBocage)
          if (!kind || W.snowedAt?.(m.x, m.z) || W.volcanicAt?.(m.x, m.z) || W.moorAt?.(m.x, m.z) || W.desertAt?.(m.x, m.z, 0) || this._railCovers(m.x, m.z, 1) || this.urban(m.x, m.z) || this.inWater(m.x, m.z) || this.host.buildingNear(m.x, m.z, 2) || this._drivewayNear(m.x, m.z, 2) || this.onRoad(m.x, m.z, 1)) continue;
          bay(M, kind, a, b, g(a.x, a.z), g(b.x, b.z), hb * 1000 + i);
          if (kind !== 'stone') { const mm = at(i, o), q = at(i + 1, o); bay(M, kind, { x: (mm.x + q.x) / 2, z: (mm.z + q.z) / 2 }, q, g((mm.x + q.x) / 2, (mm.z + q.z) / 2), g(q.x, q.z), hb); }
        }
      }
    }
    if (vNear) yield* this._canalScrub(t, N);
    // the wires: no shadow, baked or live (a 2.5 cm wire's shadow drew as a thick black line across the road)
    if (t.wireM?.count) { const m = gpuOnly(new THREE.Mesh(t.wireM.geometry(), this._wireMat())); m.name = `Wires ${t.key}`; m.castShadow = false; m.userData.bake = false; this._add(t, m); }
    t.wireM = null;
    if (N.count) { const m = new THREE.Mesh(N.geometry(), this.vergeMat); m.name = `Verge ${t.key}`; m.receiveShadow = false; m.userData._rs = 1;   /* ([7 Dec] user: "grass and shrubs do not get shadows") */ m.userData.lodM = 240; const d = Math.hypot(t.cx - W.camera.position.x, t.cz - W.camera.position.z) - TILE * .71; m.visible = d < 240; this._add(t, this._gpuOnly(m), 'near'); t.vergeMesh = m; }
    // a farm stand by some farmhouses' drives (pumpkins and squash: it's September)
    for (const H of t.homes || []) {
      if (H.kind !== 'farmhouse-ny' || hash(H.key * 3.7) > .3 || H.breton) continue;
      const r = H.road, x = r.px + r.ox * (W.wOf ? 6 : 6) + r.dx * 6, z = r.pz + r.oz * 6 + r.dz * 6;
      if (this.onRoad(x, z, 1.5) || this.host.buildingNear(x, z, 2) || this._drivewayNear(x, z, 1)) continue;
      farmStand(M, x, g(x, z), z, Math.atan2(r.ox, r.oz));
      // a customer or two at the stand, and now and then the farmer behind it
      { const yaw = Math.atan2(r.ox, r.oz), fx = Math.sin(yaw), fz = Math.cos(yaw); for (let q = 0; q < 1 + (hash(H.key * 1.9) < .5 ? 1 : 0); q++) { const sx = x - fx * 1.6 + r.dx * (q - .5) * .9, sz = z - fz * 1.6 + r.dz * (q - .5) * .9; t.spots.push({ x: sx, z: sz, y: g(sx, sz), yaw, kind: 'stand' }); }
        if (hash(H.key * 4.1) < .5) t.spots.push({ x: x + fx * 1.2, z: z + fz * 1.2, y: g(x + fx * 1.2, z + fz * 1.2), yaw: yaw + Math.PI, kind: 'idle' }); }
    }
  }

  /**
   * [meadow, 29 Nov] (user: "flowers and grass along the canal and elsewhere … vary their planting (spaced out), their
   * height, the species of weeds … appear more natural"): which weed grows at (x, z) — drifts of one kind ~20–40 m
   * across (a run of asters, then clover, then goldenrod), most of the ground between them plain grass, so the flowers
   * come in spaced-out patches rather than an even sprinkle. Returns a CARD cell, or -1 for plain grass; and a height
   * factor for the drift (a tall stand, a short one).
   */
  _meadow(x, z, density = 1) {
    const cx = Math.floor(x / 26), cz = Math.floor(z / 26), d = hash(cx * 7.31 + cz * 3.17);
    // (half the cells hold no flowers at all; in the others, a patch round a point in the cell, thinning to its edge)
    if (d > .7 * density) return [-1, 1];
    const px = (cx + .2 + hash(cx * 1.9 + cz) * .6) * 26, pz = (cz + .2 + hash(cz * 2.3 + cx) * .6) * 26, rr = 7 + hash(d * 91) * 10;
    const f = 1 - Math.hypot(x - px, z - pz) / rr;
    if (f <= 0 || hash(x * 3.1 + z * 1.7) > .4 + f * .6) return [-1, 1];
    const KINDS = [CARD.aster, CARD.aster, CARD.clover, CARD.clover, CARD.goldenrod, CARD.lace, CARD.foxtail, CARD.dock];
    const kind = KINDS[Math.floor(hash(d * 17.3) * KINDS.length)], mix = hash(x * 5.7 + z * 4.3) < .18;   // (a few of another kind among them)
    return [mix ? KINDS[Math.floor(hash(x + z * 9.1) * KINDS.length)] : kind, .7 + hash(d * 33) * .7];
  }
  /**
   * [water's edge, 29 Nov] (user: the plants on the water's edge — "vary their planting (spaced out), their height, the
   * species … appear more natural"; it was an even fringe of one tall grass, a third cattails): stands and gaps along
   * the bank (a slow noise: a run of reeds, a bare muddy stretch, a clump), each stand mostly one kind — cattails, a
   * green sedge, rushes going to seed (foxtail), a purple aster or goldenrod clump, dock — and its own height, short
   * to over a metre, with plants in it varied around that.
   */
  _edgePlant(N, x, y, z, h, sc, kind) {
    const stand = vnoise(x / 9 + 11.3, z / 9 - 4.7), gap = vnoise(x / 4.5 - 2.1, z / 4.5 + 7.9);
    if (gap < .22 + (1 - stand) * .18) return;   // (the gaps: bare bank, more of them where the stand thins)
    const sp = hash(Math.floor(x / 7) * 3.7 + Math.floor(z / 7) * 9.1), height = (.55 + stand * .8) * (.8 + hash(h * 13) * .45);
    const s2 = sc * height, mixIn = kind < .2;   // (a fifth of the plants another kind among the stand)
    const pick = mixIn ? hash(h * 5.9) : sp;
    if (pick < .3) cattails(N, x, y - .02, z, h, s2 * 1.1);
    else if (pick < .52) { this._sedge = true; this._card(N, x, y, z, h, CARD.tall, s2); this._sedge = false; }   // (a green sedge: the tall card, tinted green)
    else if (pick < .66) this._card(N, x, y, z, h, CARD.foxtail, s2 * .9);
    else if (pick < .78) this._card(N, x, y, z, h, CARD.aster, s2 * .85);
    else if (pick < .88) this._card(N, x, y, z, h, CARD.goldenrod, s2 * .8);
    else if (pick < .95) this._card(N, x, y, z, h, CARD.dock, s2 * .9);
    else this._card(N, x, y, z, h, CARD.lace, s2 * .8);
  }
  /** A soft plant card (grass-cards.js): its size by kind and scale, a per-plant tint and turn. */
  _card(N, x, y, z, seed, cell, sc) {
    const SZ = [[.75, .38], [1.05, .95], [1.15, 1.3], [.95, 1.05], [1.7, 1.25], [.7, .6], [.85, .38], [.75, .62], [.85, .85], [.8, .45], [.85, .9], [.8, 1.25]][cell], k = hash(seed * 7.7 + 3.1);
    const tint = (this._tint ||= new THREE.Color());
    if (this.desert && cell >= CARD.bunch) tint.setRGB(.95 + k * .12, .93 + hash(seed * 5.3) * .1, .9 + hash(seed * 2.9) * .1);   // (the desert's own cards: drawn in their colours)
    else if (this.desert) tint.setRGB(1.05 + k * .2, .8 + hash(seed * 5.3) * .1, .42 + hash(seed * 2.9) * .1);   // (desert: cured bunchgrass, tan)
    else if (cell >= CARD.aster) { const v = .88 + k * .18; tint.setRGB(v, v * (.96 + hash(seed * 5.3) * .06), v * (.95 + hash(seed * 2.9) * .06)); }   // ([meadow] the weeds in their own colours)
    else if (this._sedge) tint.setRGB(.5 + k * .12, .7 + hash(seed * 5.3) * .14, .42 + hash(seed * 2.9) * .1);   // ([water's edge] a sedge: greener)
    else tint.setRGB(.62 + k * .18, .66 + hash(seed * 5.3) * .16, .58 + hash(seed * 2.9) * .14);
    if (cell === CARD.scrub && !this.desert) {   // (scrub: early-fall dogwood and sumac reds, olive and green)
      const SCRUB = [[.52, .62, .3], [.46, .58, .28], [.62, .26, .18], [.72, .42, .2], [.6, .56, .26], [.4, .52, .26]];
      // ([10 Dec audit] a late-summer map — profile.shrubTurn < 1, Long Valley — keeps that share of the reds; the rest green)
      let ci = Math.floor(hash(seed * 4.1) * SCRUB.length);
      if ((ci === 2 || ci === 3) && hash(seed * 8.3) > (this.profile.shrubTurn ?? 1)) ci = [0, 1, 4, 5][Math.floor(hash(seed * 9.7) * 4)];
      const c = SCRUB[ci]; tint.setRGB(c[0] * (.9 + k * .25), c[1] * (.9 + k * .25), c[2] * (.9 + k * .25));
    }
    grassCard(N, x, y, z, cell, SZ[0] * (.8 + k * .4) * Math.min(1.3, sc), SZ[1] * sc, seed * 6.283, tint);
  }
  /**
   * The wires' material (user, 24 Nov — Zwift parity: "less shimmer on wires"): a wire 5 cm thick is under a pixel
   * past ~40 m and crawls as it comes and goes between pixels; here each vertex is pushed out along its normal so the
   * wire is never thinner than about a pixel on screen, and fades to the sky's colour as it thins further (no flicker).
   */
  _wireMat() {
    if (this.wireMat) return this.wireMat;
    const m = litMaterial({ color: '#2a2a28' }, 'asphalt');
    m.onBeforeCompile = (shader) => {
      shader.vertexShader = shader.vertexShader.replace('#include <common>', '#include <common>\nvarying float vThin;')
        .replace('#include <begin_vertex>', `#include <begin_vertex>
          { vec4 wp = modelMatrix * vec4(position, 1.); float d = length(wp.xyz - cameraPosition);
            float px = d * 2. / (projectionMatrix[1][1] * 900.);   // ~a pixel's size at that distance (a 900 px tall view)
            float r = .025, want = max(r, px * .7);
            transformed += normal * (want - r); vThin = r / want; }`);
      shader.fragmentShader = shader.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vThin;')
        .replace('#include <opaque_fragment>', 'outgoingLight = mix(outgoingLight * 1.9 + vec3(.25), outgoingLight, clamp(vThin * 1.6, 0., 1.));\n#include <opaque_fragment>');
    };
    m.customProgramCacheKey = () => 'graph-wires-1';
    return (this.wireMat = m);
  }
  /** A tile's standing crops (row cards), built when the camera comes near it. */
  *_cropsJob(t) {
    const W = this.world, x0 = t.i * TILE, z0 = t.j * TILE, g = (x, z) => W.surfaceH(x, z);   // ([test ride 28 Nov] as drawn)
    t.cropsPending = false;
    const cc = {}; yield* cropCardsJob(x0, z0, TILE, (x, z) => (this.onRoad(x, z, 3.5) ? null : this._cropAt(x, z)), g, cc); /* ([2 Dec, user: "wheat/crops growing through the roads"] no row within 3.5 m of a way's edge: its 4 m segment's ends 1.5 m off it — the land raster's cropland runs on under the roads) */ const geo = cc.geo;
    if (geo) { const m = gpuOnly(new THREE.Mesh(geo, this.cropMat)); m.name = `Crops ${t.key}`; m.userData.lodM = 300; m.userData.bake = false; const d = Math.hypot(t.cx - W.camera.position.x, t.cz - W.camera.position.z) - TILE * .71; m.visible = d < 300; this._add(t, m, 'near'); t.cropsMesh = m; }
  }
  /** A tile's verge grass and brush (and the canal's bank scrub), built when the camera comes near it. */
  *_vergeJob(t) {
    const W = this.world, N = new MeshBuilder({ aGlow: 1 });
    yield* this._roadsides(t, N, new MeshBuilder(), 'grass');
    yield* this._canalScrub(t, N);
    t.vergePending = false;
    if (!N.count) return;
    const m = new THREE.Mesh(N.geometry(), this.vergeMat); m.name = `Verge ${t.key}`; m.receiveShadow = false; m.userData._rs = 1;   /* ([7 Dec] user: "grass and shrubs do not get shadows") */ m.userData.lodM = 240;
    m.visible = Math.hypot(t.cx - W.camera.position.x, t.cz - W.camera.position.z) - TILE * .71 < 240;
    this._add(t, this._gpuOnly(m), 'near'); t.vergeMesh = m;
  }
  /** The graphics menu (laptops; user, 23 Nov): how far the city's tiles reach, how many trees new tiles plant, the
   *  verges' grass and brush, and the people, parked cars and farm animals. */
  setGfx({ distance = 1, trees = 1, verge = true, life = true } = {}) {
    const base = capReach(REACH[this.world.qualityKey] || REACH.balanced);
    this.q = { ...base, near: base.near * distance, far: base.far * distance, trees: base.trees * trees };
    this.gfx = { distance, trees, verge, life };
    if (!verge) { for (const t of this.tiles.values()) this._dropVerge(t); this._vjob = null; }
    for (const c of [this.life?.bikes, this.life?.walkers, this.life?.locals]) for (const m of c?.meshes || []) m.visible = life;
  }
  /** The verge's arrays let go once they're on the GPU (no second copy in the page's memory: phones). */
  _gpuOnly(m) { m.geometry.computeBoundingSphere(); m.geometry.computeBoundingBox(); for (const a of Object.values(m.geometry.attributes)) a.onUpload(function () { if (!globalThis.BF_KEEP_GEOMETRY) this.array = null; }); if (m.geometry.index) m.geometry.index.onUpload(function () { if (!globalThis.BF_KEEP_GEOMETRY) this.array = null; }); return m; }
  /** A far tile's verge dropped (built again when the camera comes back). */
  _dropVerge(t) {
    const m = t.vergeMesh; if (!m) return;
    this.host.group.remove(m); m.geometry.dispose();
    t.meshes = t.meshes.filter((r) => r.m !== m); t.near = t.near.filter((x) => x !== m);
    t.vergeMesh = null; t.vergePending = true;
  }
  /**
   * The country roads' edges (roadside-ny.js), every ~2 m along both sides of each road without sidewalks:
   *   the ditch strip (where the ground is a shelf under the road; broken by driveways, a culvert's ends showing),
   *   a mowed strip of short grass and the odd wildflower to ~2.5 m, then unmowed brush on the berm and out to the
   *   fence line (goldenrod, Queen Anne's lace, chicory, tall grass; cattails in the wet bottoms) — lawns stay mowed,
   *   and now and then the crew mowed farther; utility poles every ~40 m along one side, wires between them.
   */
  *_roadsides(t, N, M, mode = 'all') {
    // mode: 'all'; 'struct' — the ditches, culverts, poles and wires only (a tile built far off: its grass and brush
    // come later, _vergeJob); 'grass' — the grass and brush only
    const W = this.world, sH = (x, z) => W.surfaceH(x, z), runs = [], grass = mode !== 'struct', struct = mode !== 'grass';
    const STEP = 5;   // stations per 10 m sample
    for (const piece of W.tiles.get(t.key)?.pieces || []) {
      if (due()) yield;
      const e = piece.e; if (!ROADS.has(e.kind) || e.kind === 'alley') continue;
      const half = W.wOf(e) / 2, walk = W.walkOf ? W.walkOf(e) : 0;
      if (walk) continue;
      const i0 = Math.max(piece.a, 1), i1 = Math.min(piece.b, e.n - 1);
      if (i1 <= i0) continue;
      // the normal at a sample (from its neighbours: mitred at the bends)
      const nAt = (k) => { const a = Math.max(0, k - 1), b = Math.min(e.n, k + 1), dx = e.x[b] - e.x[a], dz = e.z[b] - e.z[a], l = Math.hypot(dx, dz) || 1; return [-dz / l, dx / l, dx / l, dz / l]; };
      const poleSide = hash(e.n * .71 + e.x[0] * .013 + e.z[0] * .007) < .5 ? -1 : 1;
      for (const side of [-1, 1]) {
        let run = [], prevDrive = false, last = null;
        const close = () => { if (run.length > 1) runs.push(run); run = []; };
        for (let i = i0; i < i1; i++) {
          if (due()) yield;   // (each 10 m: a long country road's verge was one 100–180 ms block — the stutter, 23 Nov)
          const deck = e._deck?.[i] || e._deck?.[i + 1];
          const nA = nAt(i), nB = nAt(i + 1);
          for (let f = 0; f <= (i === i1 - 1 ? STEP : STEP - 1); f++) {
            const u = f / STEP, px = e.x[i] + (e.x[i + 1] - e.x[i]) * u, pz = e.z[i] + (e.z[i + 1] - e.z[i]) * u;
            let nx = nA[0] + (nB[0] - nA[0]) * u, nz = nA[1] + (nB[1] - nA[1]) * u; const nl = Math.hypot(nx, nz) || 1; nx = nx / nl * side; nz = nz / nl * side;
            const tx = nA[2], tz = nA[3];
            const rY = e.ele[i] + (e.ele[i + 1] - e.ele[i]) * u + ROAD_LIFT;
            const at = (d) => [px + nx * (half + d), pz + nz * (half + d)];
            const [bx, bz] = at(2.5), [ox, oz] = at(4.8), lc = this.landAt(bx, bz);
            const base = Math.min(sH(bx, bz), sH(ox, oz));
            const drive = this._drivewayNear(bx, bz, .6);
            const hard = deck || canalAt(bx, bz, 1) || lc === LAND.water || lc === LAND.paved || lc === LAND.building || lc === LAND.plaza || this.inWater(bx, bz) || this._railCovers(bx, bz, 1)
              || this.onRoad(bx, bz, .2) || this.onRoad(ox, oz, 0) || this.host.buildingNear(ox, oz, .8) || this.host.buildingNear(bx, bz, 0);   // ([ride test 29 Nov] bx too: no verge inside a landmark's rock — the tunnel's bore)
            const snowed = W.snowedAt?.(bx, bz, rY) || W.volcanicAt?.(bx, bz) || W.desertAt?.(bx, bz, 0);   // ([5 Dec] the Pic des Brumes: under the snow, no ditch's grass and no verge; [7 Dec] nor on Île de Braise's ash)
            const ok = !hard && !drive && !snowed && ditchFits(rY, base);
            const seed = hash(px * .913 + pz * .377 + side * 5.1);
            // the ditch run (and a culvert's ends where a driveway breaks it)
            if (ok) {
              if (prevDrive && last && struct) { culvertEnd(M, bx - tx * .2, base, bz - tz * .2, tx, tz, seed); }
              const row = { x: px + nx * half, z: pz + nz * half, nx, nz, rY, base, side, edge: this.desert ? null : EDGE_TONE(this.landAt(ox + nx * 1.5, oz + nz * 1.5)) };
              run.push(row); last = row;
            } else {
              if (drive && run.length && struct) { const r = run[run.length - 1]; const cx = r.x + r.nx * 2.5, cz = r.z + r.nz * 2.5; culvertEnd(M, cx + tx * .2, r.base, cz + tz * .2, -tx, -tz, seed); }
              close();
            }
            prevDrive = drive;
            if (hard || drive || !grass || snowed) continue;
            const yAt = (d) => { const [x, z] = at(d); return ok && d <= 4.8 ? profileY(d, rY, base) : sH(x, z); };
            // (user, 23 Nov: "more randomization to their placement and height to appear more natural"): each plant
            // jittered along the road and out from it, the stand's density and height following slow patches (a lush
            // run, a thin one, shorter where the mower last reached), each plant's own height varied on top
            const lush = vnoise(px / 23 + side * 7.1, pz / 23), tall = vnoise(px / 11 + 3.3, pz / 11 - side * 4.4);
            // the mowed strip: tufts and the odd wildflower
            const tufts = this.desert ? Math.floor(hash(seed * 23) * 1.6) : 2 + Math.floor(hash(seed * 23) * (1 + lush * 2.5));   // (desert: a sparse, dry verge)
            for (let r = 0; r < tufts; r++) {
              const j = (hash(seed * 29 + r) - .5) * 1.9, d = .3 + hash(seed * 13 + r * 5) * 2.1, [x0, z0] = at(d), x = x0 + tx * j, z = z0 + tz * j;
              // (wildflowers sparse and clumped: a few 14 m cells have a clump, most none — user, 23 Nov)
              const hs = hash(x * 1.3 + z * 2.1);
              // ([meadow] the mowed strip: low clover and the odd aster drift; foxtail where it's grown on)
              const [mw, mh] = this.desert ? [-1, 1] : this._meadow(x, z, .8), low = mw === CARD.clover || mw === CARD.aster || (mw >= 0 && hs < .3);
              const cell = this.desert ? CARD.tall : mw >= 0 && low ? (mw === CARD.aster ? CARD.aster : CARD.clover) : hs < .07 ? CARD.foxtail : CARD.turf;
              this._card(N, x, yAt(d), z, hs, cell, ((this.desert ? .45 : .6) + tall * .7 + hash(seed * 37 + r) * .35) * (cell === CARD.turf ? 1 : mh * .85));
            }
            // the ditch bottom: cattails where it stays wet, else grass
            if (ok && !this.desert && hash(Math.floor((px + pz) / 31) * 7.7 + side) < .14 && seed < .45) { const [x, z] = at(2.5 + (seed - .25) * .6); cattails(N, x, profileY(2.5, rY, base), z, seed, .75 + hash(seed * 41) * .5); }
            // the brush: berm out to the fence line, unless it's a lawn, or the crew mowed farther here
            const lawn = lc === LAND.yards || this.host.buildingNear(...at(10), 6);
            const mowed = hash(Math.floor((px * .7 + pz * .3) / 35) * 3.3 + e.n + side) < .18;
            if (lawn || mowed) continue;
            const reach = 3 + hash(Math.floor((px + pz * .6) / 17) * 2.9 + side) * 3.5, count = 2 + Math.floor(hash(seed * 43) * (1 + lush * 5.5));
            for (let r = 0; r < count; r++) {
              const h = hash(seed * 31 + r * 7), j = (hash(seed * 47 + r) - .5) * 2.2, d = 2.9 + Math.pow(hash(seed * 53 + r * 3), .8) * reach;
              const [x0, z0] = at(d), x = x0 + tx * j, z = z0 + tz * j;
              if (this.onRoad(x, z, .5) || this._drivewayNear(x, z, 1)) continue;
              const y = d <= 4.8 ? yAt(d) : sH(x, z), k = hash(seed * 17 + r * 3);
              // taller farther from the road and where the stand is lush; each its own
              const sc = (.55 + tall * .55 + lush * .25) * (.85 + Math.min(1, (d - 2.9) / 4) * .3) * (.75 + hash(seed * 59 + r) * .5);
              // patches of scrubby brush (sumac, dogwood, raspberry canes: user, 23 Nov "more scrubby brush"), goldenrod in
              // sparser drifts, tall grass between, the odd lace or chicory
              const drift = hash(Math.floor(x / 14) * 5.1 + Math.floor(z / 14) * 2.3), scrub = hash(Math.floor(x / 22) * 1.7 + Math.floor(z / 22) * 4.3 + side) < .38;
              if (this.desert) { if (k < .07) sageClump(N, x, y, z, h, sc * .75); else if (k < .4) this._card(N, x, y, z, h, CARD.cheat, sc); else if (k < .55) this._card(N, x, y, z, h, CARD.bunch, sc * .9); else if (k < .62) this._card(N, x, y, z, h, CARD.forb, sc * .9); continue; }   // (desert: sage; cheatgrass, bunchgrass and fall forbs on the disturbed strip — plants phase 3)
              if (scrub && k < .45) { this._card(N, x, y, z, h, CARD.scrub, sc); if (k < .2) this._card(N, x + .5, y, z + .3, h + 1, CARD.scrub, sc * .7); }
              else {
                // ([meadow] the weeds in drifts, spaced out; tall grass, foxtail and the old goldenrod between)
                const [mw, mh] = this._meadow(x, z);
                if (mw >= 0) this._card(N, x, y, z, h, mw, sc * mh);
                else if (k < .06 + drift * .18) this._card(N, x, y, z, h, CARD.goldenrod, sc);
                else if (k < .78) this._card(N, x, y, z, h, CARD.tall, sc);
                else if (k < .93) this._card(N, x, y, z, h, CARD.foxtail, sc * (.8 + hash(h * 9) * .5));
                else this._card(N, x, y, z, h, CARD.lace, sc);
              }
            }
          }
        }
        close();
        // utility poles along one side, every 40 m; wires to the next pole (drawn by the tile with this one)
        if (side !== poleSide || !struct) continue;
        // ([6 Dec] profile.noPoles: a regex of road names with no utility poles — Long Valley's Pic des Brumes climb)
        const noPoles = this.profile.noPoles && (this._noPolesRe ||= new RegExp(this.profile.noPoles)).test(e.name || '');
        const pole = (k) => {
          if (noPoles || k < 1 || k > e.n - 1 || e._deck?.[k]) return null;
          const n = nAt(k), nx = n[0] * side, nz = n[1] * side, x = e.x[k] + nx * (half + 4.4), z = e.z[k] + nz * (half + 4.4);
          if (this.onRoad(x, z, 1) || this.host.buildingNear(x, z, 1.5) || this._drivewayNear(x, z, 1) || this.inWater(x, z) || this._railCovers(x, z, 1)) return null;
          // ([10 Dec] profile.polesOffVillages: none through a village — houses on both sides of the road here)
          if (this.profile.polesOffVillages && this.host.buildingNear(x, z, 28) && this.host.buildingNear(e.x[k] - nx * (half + 4.4), e.z[k] - nz * (half + 4.4), 28)) return null;
          const lc = this.landAt(x, z); if (lc === LAND.paved || lc === LAND.plaza || lc === LAND.building) return null;
          return { x, z, y: sH(x, z), yaw: Math.atan2(-nz, nx), seed: hash(x * .31 + z * .77) };
        };
        // road signs (user, 23 Nov cheap wins): every ~400 m or so on a through road — a speed limit, a curve ahead
        // where it bends within the next 80 m, the odd deer crossing — on this side, facing the traffic coming
        if (e.kind !== 'path' && e.kind !== 'track' && e.kind !== 'service') for (let i = Math.ceil(i0 / 37) * 37 + 5; i < i1 - 1; i += 37) {
          const hs = hash(e.x[i] * .37 + e.z[i] * .91 + side); if (hs > .55) continue;
          const n = nAt(i), nx = n[0] * side, nz = n[1] * side, x = e.x[i] + nx * (half + 3), z = e.z[i] + nz * (half + 3);
          if (this.onRoad(x, z, .8) || this._drivewayNear(x, z, 1.5) || this.host.buildingNear(x, z, 1.5) || this.inWater(x, z)) continue;
          const j = Math.min(e.n, i + 8), turn = Math.abs(Math.atan2(n[3], n[2]) - Math.atan2(nAt(j)[3], nAt(j)[2]));
          const kind = Math.min(turn, Math.PI * 2 - turn) > .35 ? 'curve' : hs < .14 ? 'deer' : 'speed';
          roadSign(M, x, sH(x, z), z, Math.atan2(-n[2] * side, -n[3] * side), kind);
        }
        // delineators along the through roads' shoulders every ~50 m (amber on the left of the traffic), a mile marker
        // every so often — the roadside kit (fidelity step 10)
        if (e.kind === 'primary' || e.kind === 'secondary' || e.kind === 'tertiary') for (let i = Math.ceil(i0 / 5) * 5 + 2; i < i1 - 1; i += 5) {
          if (hash(e.x[i] * .13 + e.z[i] * .29 + side * 2) > .7) continue;
          const n = nAt(i), nx = n[0] * side, nz = n[1] * side, x = e.x[i] + nx * (half + .9), z = e.z[i] + nz * (half + .9);
          if (this.onRoad(x, z, .3) || this._drivewayNear(x, z, 1.5) || this.host.buildingNear(x, z, 1) || this.inWater(x, z) || e._deck?.[i]) continue;
          const yaw = Math.atan2(-n[2] * side, -n[3] * side);
          if (i % 160 === 7) mileMarker(M, x + nx * .6, sH(x, z), z + nz * .6, yaw); else delineator(M, x, sH(x, z), z, yaw, side < 0);
        }
        // ([10 Dec] profile.poleStep: the poles' spacing in samples — Long Valley's lines are sparser, one every ~80 m)
        const PS = this.profile.poleStep || 4;
        for (let i = Math.ceil(i0 / PS) * PS; i < i1; i += PS) {
          const P = pole(i); if (!P) continue;
          const A = utilityPole(M, P.x, P.y, P.z, P.yaw, P.seed);
          const Q = pole(i + PS); if (!Q) continue;
          const tmp = new MeshBuilder();   // (the next pole's attach points, without drawing it twice)
          wires(t.wireM ||= new MeshBuilder({ aGlow: 1 }), A, utilityPole(tmp, Q.x, Q.y, Q.z, Q.yaw, Q.seed));   // (their own mesh: no shadow)
        }
      }
    }
    const geo = struct ? ditchGeometry(runs, this.desert ? DITCH_DESERT : this.profile.kit === 'breton' ? DITCH_BRETON : null) : null;   // ([cdb polish] the Breton kit's duller green)
    if (geo) { const m = new THREE.Mesh(geo, this.ditchMat ||= (this.world.qualityKey === 'low' ? (x) => x : withSurfaceDetail)(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1 }), 'ditch')); m.name = `Ditches ${t.key}`; m.receiveShadow = true; m.userData.lodM = 700; this._add(t, m); }
  }
  /**
   * The canal's banks (user, 22 Nov: "the inside slope down to the water is covered with shrubs and scrubby plants"):
   * along both sides, every ~2 m, scrub clumps (dogwood, willow), tall grass and goldenrod from the water's edge up the
   * bank and over its top to the towpath (where the towpath runs right at the edge, grass only), cattails at the
   * waterline now and then. Into the tile's near mesh (drawn to 240 m).
   */
  *_canalScrub(t, N) {
    if (!CANAL.samples.length) return;
    const x0 = t.i * TILE, z0 = t.j * TILE;
    for (let k = 0; k < CANAL.samples.length; k++) {
      const p = CANAL.samples[k];
      if (p.creek) continue;   // (a creek's channel: kept clear, not dressed as the canal's banks)
      if (p.x < x0 || p.x >= x0 + TILE || p.z < z0 || p.z >= z0 + TILE) continue;
      if (k % 40 === 0 && due()) yield;
      for (const sd of [1, -1]) {
        const w = sd > 0 ? p.w1 : p.w2, g = sd > 0 ? p.g1 : p.g2, top = Math.min(.85, Math.max(.12, (g - .2) * .6));
        // up the bank and over its top, short of the towpath; on the far side's berm path (gravel on the bank's top),
        // the inside slope only
        const berm = sd !== p.trail && g >= 6, room = berm ? 1.15 : Math.min(3.2, g - .7);
        for (let f = 0; f < 3; f++) {
          const along = (f - 1) * 1.35 + (hash(k * 7 + f + sd) - .5) * .7;
          for (let r = 0; r < 4; r++) {
            const h = hash(k * 13 + f * 5 + r * 3 + sd * 7), o = w - .35 + h * Math.max(.4, room + .35);
            const x = p.x + p.nx * sd * o + p.dx * along, z = p.z + p.nz * sd * o + p.dz * along;
            if (this.onRoad(x, z, .3) || this._railCovers(x, z)) continue;
            const y = p.y - .05 + Math.max(0, Math.min(1, (o - w + .2) / 1.2)) * top, kind = hash(h * 31 + k), sc = .6 + vnoise(x / 13, z / 13) * .6 + hash(h * 7) * .35;
            if (o < w + .1) { this._edgePlant(N, x, p.y, z, h, sc, kind); continue; }
            if (room < 1) { this._edgePlant(N, x, y, z, h, sc, kind); continue; }
            if (kind < .45) this._card(N, x, y, z, h, CARD.scrub, sc);
            else if (kind < .75) this._card(N, x, y, z, h, CARD.tall, sc);
            else if (kind < .9) this._card(N, x, y, z, h, CARD.goldenrod, sc);
            else this._card(N, x, y, z, h, CARD.lace, sc);
          }
        }
      }
    }
  }

  /**
   * Farm animals (rural maps; toolbox/life/figures/animals.js; user, 23 Nov 2026): herds in the pastures — dairy
   * cows (Holsteins, some Jerseys) near the barns, horses (some blanketed), sheep and goats; chickens and a barn cat
   * by the barns; geese and ducks on the farm ponds. Kept at a medium distance from the road (≥ ~25 m; the birds by
   * a barn ≥ 12 m); a few walk slowly round a small circle, the rest graze. Drawn within ANIMAL_M of the camera.
   */
  *_animals(t) {
    const W = this.world, H = new Herds(), x0 = t.i * TILE, z0 = t.j * TILE;
    const R = (k) => hash(t.i * 7919.3 + t.j * 104729.7 + k * 13.37);
    // the barns here and round about (a herd's kind follows how near a barn is)
    const barns = [];
    for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) for (const o of this.host.buildingChunks.get(`${t.i + a},${t.j + b}`) || []) if (o.kind === 13 || o.kind === 21 || o.kind === 22) barns.push(o);
    const barnD = (x, z) => { let d = Infinity; for (const o of barns) d = Math.min(d, Math.hypot(o.cx - x, o.cz - z)); return d; };
    const clear = (x, z, road, pad) => !this.roadNear(x, z, road) && !this.inWater(x, z) && !this.host.buildingNear(x, z, pad) && !canalAt(x, z, 2);
    // (the land cover's pasture, and its hay meadows: upstate, hay and pasture are the same grass, grazed by turns)
    const pasture = (x, z) => { const c = this.landAt(x, z); return c === LAND.pasture || c === LAND.hay; };
    let k = 0;
    const put = (kind, x, z, y, walk, radius) => { H.add(kind, x, y ?? W.surfaceH(x, z), z, R(k++) * 6.283, { walk, radius, phase: R(k++) }); };
    // pastures: a herd seed every so often on a 40 m lattice
    for (let gx = 20; gx < TILE; gx += 40) for (let gz = 20; gz < TILE; gz += 40) {
      if (due()) yield;
      const cx = x0 + gx + (R(gx * 3 + gz) - .5) * 30, cz = z0 + gz + (R(gx + gz * 5) - .5) * 30;
      if (!pasture(cx, cz) || R(gx * 11 + gz * 17) > .12 || !clear(cx, cz, 25, 6)) continue;
      // (a farm's stock stays near the farm: a barn or farmhouse within 600 m)
      const dB = barnD(cx, cz), r = R(gx * 13 + gz * 7);
      if (dB > 600) continue;
      let kinds, n, spread;
      if (dB < 450 && r < .55) { kinds = R(gx + gz) < .8 ? ['holstein', 'holstein', 'holstein', 'jersey'] : ['jersey']; n = 4 + Math.floor(R(gx * 5 + gz) * 8); spread = 16; }
      else if (r < .78) { kinds = R(gx * 2 + gz) < .35 ? ['horseBlanket', 'horseBlanketGreen', 'horseBay'] : ['horseBay', 'horseChestnut', 'horseGrey', 'horseBay']; n = 2 + Math.floor(R(gx + gz * 3) * 3); spread = 12; }
      else if (r < .92) { kinds = R(gx * 7 + gz) < .4 ? ['sheepSuffolk', 'sheep', 'sheep'] : ['sheep']; n = 5 + Math.floor(R(gx * 9 + gz) * 8); spread = 10; }
      else { kinds = ['goatWhite', 'goatBrown', 'goatWhite']; n = 3 + Math.floor(R(gx * 3 + gz * 9) * 4); spread = 8; }
      for (let q = 0; q < n; q++) {
        const a = R(k++) * 6.283, d = Math.sqrt(R(k++)) * spread, x = cx + Math.cos(a) * d, z = cz + Math.sin(a) * d;
        if (!pasture(x, z) || !clear(x, z, 25, 4)) continue;
        const walk = R(k++) < .15, radius = 3 + R(k++) * 4;
        if (walk && !(pasture(x + radius, z) && pasture(x - radius, z) && pasture(x, z + radius) && pasture(x, z - radius) && clear(x + radius, z, 22, 3) && clear(x - radius, z, 22, 3) && clear(x, z + radius, 22, 3) && clear(x, z - radius, 22, 3))) { put(kinds[q % kinds.length], x, z, null, false, 0); continue; }
        put(kinds[q % kinds.length], x, z, null, walk, radius);
      }
    }
    // the barns in this tile: chickens scratching about, a cat by the wall, geese and ducks on a pond near by
    for (const o of this.host.buildingChunks.get(t.key) || []) {
      if (!(o.kind === 13 || o.kind === 21 || o.kind === 22)) continue;
      if (due()) yield;
      const s0 = Math.round(o.cx * 3.1 + o.cz * 1.7);
      if (hash(s0) < .6) {
        const n = 4 + Math.floor(hash(s0 + 1) * 6), a0 = hash(s0 + 2) * 6.283, kind = hash(s0 + 3) < .5 ? 'chickenRed' : 'chickenWhite';
        for (let q = 0; q < n; q++) {
          const a = a0 + (hash(s0 + 10 + q) - .5) * 1.4, d = 9 + hash(s0 + 20 + q) * 9, x = o.cx + Math.cos(a) * d, z = o.cz + Math.sin(a) * d;
          if (!clear(x, z, 12, 1.5)) continue;
          put(q % 3 === 0 ? (kind === 'chickenRed' ? 'chickenWhite' : 'chickenRed') : kind, x, z, null, hash(s0 + 30 + q) < .3, 1 + hash(s0 + 40 + q) * 1.5);
        }
      }
      if (hash(s0 + 5) < .5) {
        for (let tries = 0; tries < 6; tries++) {
          const a = hash(s0 + 50 + tries) * 6.283, d = 7 + hash(s0 + 60 + tries) * 4, x = o.cx + Math.cos(a) * d, z = o.cz + Math.sin(a) * d;
          if (clear(x, z, 12, .5)) { put('cat', x, z, null, false, 0); break; }
        }
      }
      // a farm pond within 250 m: its shore found along a few rays from the barn
      if (hash(s0 + 7) < .7) {
        let pond = null;
        for (let ray = 0; ray < 12 && !pond; ray++) {
          const a = ray / 12 * 6.283 + hash(s0 + 8) ;
          for (let d = 20; d < 250; d += 10) { const x = o.cx + Math.cos(a) * d, z = o.cz + Math.sin(a) * d; if (this.inWater(x, z) && this.landAt(x, z) === LAND.water) { pond = { x, z, a }; break; } }
        }
        if (pond && !this.roadNear(pond.x, pond.z, 25)) {
          const n = 3 + Math.floor(hash(s0 + 9) * 5), geese = hash(s0 + 11) < .5;
          for (let q = 0; q < n; q++) {
            const x = pond.x + Math.cos(pond.a) * (4 + q * 1.8) + (hash(s0 + 70 + q) - .5) * 5, z = pond.z + Math.sin(pond.a) * (4 + q * 1.8) + (hash(s0 + 80 + q) - .5) * 5;
            if (this.inWater(x, z)) {
              const kind = geese ? (q % 3 === 2 ? 'gooseGrey' : 'goose') : (q % 2 ? 'duckMallard' : 'duckPekin'), r = 1.5 + hash(s0 + 90 + q) * 2;
              const ok = this.inWater(x + r, z) && this.inWater(x - r, z) && this.inWater(x, z + r) && this.inWater(x, z - r);
              put(kind, x, z, W.poolAt(x, z) + 0.02, ok && hash(s0 + 95 + q) < .6, r);
            } else if (geese && clear(x, z, 15, 1)) put('gooseShore', x, z, null, false, 0);
          }
        }
      }
    }
    // [out-west] mule deer browsing the sage and the juniper's edge (a small band every so often, off the roads)
    if (this.desert) for (let gx = 40; gx < TILE; gx += 80) for (let gz = 40; gz < TILE; gz += 80) {
      const cx = x0 + gx + (R(gx * 5 + gz) - .5) * 60, cz = z0 + gz + (R(gx + gz * 7) - .5) * 60, c = this.landAt(cx, cz);
      if ((c !== LAND.sage && c !== LAND.pj) || R(gx * 13 + gz * 3) > .1 || !clear(cx, cz, 30, 8)) continue;
      const n = 2 + Math.floor(R(gx * 3 + gz * 11) * 4);
      for (let q = 0; q < n; q++) {
        const a = R(k++) * 6.283, d = Math.sqrt(R(k++)) * 14, x = cx + Math.cos(a) * d, z = cz + Math.sin(a) * d;
        if (!clear(x, z, 26, 3)) continue;
        put(q === 0 && R(k++) < .4 ? 'muleDeerBuck' : 'muleDeer', x, z, null, R(k++) < .25, 3 + R(k++) * 4);
      }
    }
    // [out-west] the small life: a jackrabbit or two in the sage, now and then a coyote crossing, lizards basking on the
    // rock beside the road (the camera passes close: they're seen)
    if (this.desert) for (let gx = 20; gx < TILE; gx += 40) for (let gz = 20; gz < TILE; gz += 40) {
      const x = x0 + gx + (R(gx * 7 + gz * 3) - .5) * 30, z = z0 + gz + (R(gx * 2 + gz * 9) - .5) * 30, c = this.landAt(x, z), r = R(gx * 17 + gz * 5);
      if (c === LAND.sage && r < .1 && clear(x, z, 10, 2)) { put('jackrabbit', x, z, null, R(k++) < .4, 2 + R(k++) * 3); if (R(k++) < .4 && clear(x + 3, z + 2, 10, 2)) put('jackrabbit', x + 3, z + 2, null, false, 0); }
      else if ((c === LAND.sage || c === LAND.pj) && r > .985 && clear(x, z, 30, 4)) put('coyote', x, z, null, true, 6 + R(k++) * 6);
      if ((c === LAND.slick || c === LAND.sage) && R(gx * 3 + gz * 13) < .35 && this.roadNear(x, z, 24) && !this.roadNear(x, z, 4) && clear(x, z, 4, .5)) put('lizard', x, z, null, false, 0);
    }
    if (!H.count) return;
    this.animalMats ||= new Map();
    const d = Math.hypot(t.cx - W.camera.position.x, t.cz - W.camera.position.z) - TILE * 0.71;
    for (const im of H.meshes(this.animalMats, this.treeTime, 'Animals')) {
      im.name += ` ${t.key}`; im.userData.lodM = ANIMAL_M; im.visible = d < ANIMAL_M;
      this._add(t, im, 'near');
    }
    this.stats.animals = (this.stats.animals || 0) + H.count;
  }
  /** CNY's barns and silos (cny-farms.js) into the tile's street-kit mesh. */
  *_farms(t) {
    let n = 0;
    for (const b of this.host.buildingChunks.get(t.key) || []) {
      if (b.ownModel !== 'farm' || b.hidden) continue;
      if (due()) yield;
      this.stats.silos = (this.stats.silos || 0) + farmBuilding(t.kitM, b, this.host.landscape); n++;
    }
    this.stats.barns = (this.stats.barns || 0) + n;
  }
  /** [nyc-detail 5 Dec] profile.fallCap { max: 1, gold: [species…] }: early fall — only the gold species (elm, beech, ash, plane, birch,
   *  willow) go all the way to their fall colour; the others (the maples', oaks' and tupelos' reds) stay at most part turned: mostly green with
   *  some gold, no pure-red crowns. Without the profile field: the stage as it was. */
  /** [nyc-alive] the tree stretch (profile.treeStretches) at (x, z): its mix's role name, or null. */
  _stretchAt(x, z) {
    const L = this.profile.treeStretches; if (!L?.length) return null;
    this._stretches ||= L.map((q) => ({ ...this.world.proj.toLocal(q.lat, q.lon), r: q.r, mix: q.mix }));
    for (const q of this._stretches) if (Math.hypot(x - q.x, z - q.z) < q.r) return q.mix;
    return null;
  }
  _capFall(name, stage) { const c = this.profile.fallCap; return !c || (c.gold || []).includes(name) ? stage : Math.min(stage, c.max ?? 1); }
  /** The main streets' buildings dressed as the Pittsburgh map's are: shop fronts with their signs (lit at night),
   *  awnings and blade signs, belt courses, cornices and sills (FACADE_STYLES: the victorian rows on the main streets,
   *  masonry blocks, tower bases, glass). Mid detail to 700 m, near detail (signs, pilasters, brackets) to 260 m. */
  *_storefronts(t) {
    const host = this.host, L = host.landscape, C = this.facades.builders();
    this._lampPts = t.lampPts || null;
    let n = 0, furniture = 0;
    for (const b of host.buildingChunks.get(t.key) || []) {
      if (due()) yield;
      // (a kit building is dressed by the kit, except a village shop row's: its awnings, signs and sidewalk furniture)
      if (b.hidden || b.onRoute || b.hero || b.kind === 12 || (this.kit.plans.has(b.k) && !(this.world.villageStreets && b.shopRow))) continue;
      const style = b.kind === 2 ? (this.world.profile?.shopLabels === 'village' && b.h < 16 ? this.world.shopStyle || 'village' : b.h < 22 ? 'victorian' : 'masonry') : b.kind === 0 ? (b.shopRow ? this.world.shopStyle || 'victorian' : 'rowhouse') : b.kind === 4 ? 'tower' : b.kind === 5 ? 'glass' : b.kind === 7 || b.kind === 11 ? 'masonry' : null;
      if (!style || b.h < 4) continue;
      let ring = b.ring, area = 0;
      for (let i = 0; i < ring.length; i++) { const a = ring[i], c = ring[(i + 1) % ring.length]; area += a.x * c.z - c.x * a.z; }
      if (area > 0) ring = ring.slice().reverse();
      let ground = Infinity, top = -Infinity;
      for (const p of ring) { const g = L.heightAt(p.x, p.z); ground = Math.min(ground, g); top = Math.max(top, g); }
      const y1 = b.h < 20 ? Math.max(ground + b.h, top + b.h * 0.7) : ground + b.h;
      const fronts = this._frontsOf(b, ring, ground, style === 'rowhouse');
      if (fronts.length && (this.facades.dress(C, b, fronts, ground, y1, style) || style !== 'rowhouse')) n++;
      // ([maps port, 11 Dec] SKAN's review: "the shop fronts stand on grass rather than a sidewalk") a village core's shop set
      // back from its street: the sidewalk carried on up to its door, a slab over the gap between the walk and the front
      if (b.shop && b.shopRow) for (const f of fronts) {
        const r = this.roadNear(f.mx + f.nx * 3, f.mz + f.nz * 3, 12); if (!r || f.base == null) continue;
        const gap = Math.hypot(f.mx - r.px, f.mz - r.pz) - r.half - (f.walk || 0);
        if (gap > .4 && gap < 10) C.mid.color('#b9b5ab').band(f.a.x, f.a.z, f.c.x, f.c.z, f.nx, f.nz, gap + .35, f.base - .45, .48);
      }
      // a village main street's sidewalk furniture along the shop fronts (the "village" effect: toolbox/city/village-street.js)
      if (this.world.villageStreets && b.shopRow && t.kitM) furniture += villageFurniture(t.kitM, fronts, 0, b.k, { ...this.world.villageStreets, spots: t.spots });
      // a few people talking in twos and threes on the shop fronts' sidewalks
      if (this.world.villageStreets && b.shopRow) for (const f of fronts) {
        if (!(f.walk >= 1.4) || f.base == null || hash(b.k * 3.3 + f.i * 7.1) > .5) continue;
        const u = f.len * (.3 + .4 * hash(b.k + f.i)), d = Math.min(f.walk * .45, 1.2), cx = f.a.x + f.tx * u + f.nx * d, cz = f.a.z + f.tz * u + f.nz * d, n = 2 + (hash(b.k * 9 + f.i) < .4 ? 1 : 0);
        for (let q = 0; q < n; q++) { const a = q / n * Math.PI * 2 + hash(b.k * 5 + q) * .6, r = .45; const px = cx + Math.sin(a) * r, pz = cz + Math.cos(a) * r; t.spots.push({ x: px, z: pz, y: f.base, yaw: Math.atan2(cx - px, cz - pz), kind: 'chat' }); }
      }
    }
    this._lampPts = null;
    this.stats.storefronts = (this.stats.storefronts || 0) + n;
    this.stats.villageFurniture = (this.stats.villageFurniture || 0) + furniture;
    for (const [B, mat, m] of [[C.mid, this.facades.material, 700], [C.near, this.facades.nearMaterial, 260]]) {
      if (!B.i.length) continue;
      const mesh = new THREE.Mesh(B.geometry(), mat); mesh.name = `Storefronts ${t.key}`; mesh.receiveShadow = true; mesh.castShadow = m > 300;
      mesh.userData.lodM = m;
      const d = Math.hypot(t.cx - this.world.camera.position.x, t.cz - this.world.camera.position.z) - TILE * 0.71;
      mesh.visible = d < m;
      this._add(t, mesh, 'near');
    }
  }
  /** Building b's walls facing a street (main streets only: `main`) within its sidewalk and a few metres:
   *  [{ i, a, c, len, tx, tz, nx, nz, mx, mz, yaw, base (the sidewalk's level there) }]. `ring` wound clockwise. */
  _frontsOf(b, ring, ground, main) {
    const out = [];
    for (let i = 0; i < ring.length; i++) {
      const a = ring[i], c = ring[(i + 1) % ring.length], len = Math.hypot(c.x - a.x, c.z - a.z);
      if (len < 4) continue;
      const tx = (c.x - a.x) / len, tz = (c.z - a.z) / len, mx = (a.x + c.x) / 2, mz = (a.z + c.z) / 2;
      let nx = tz, nz = -tx; if ((mx - b.cx) * nx + (mz - b.cz) * nz < 0) { nx = -nx; nz = -nz; }
      const r = this.roadNear(mx + nx * 3, mz + nz * 3, b.shop ? 12 : 6);   // (a village core's fronts: set back over a wide street's parking lane)
      if (!r || !ROADS.has(r.e.kind) || r.e.kind === 'alley' || r.e._deck?.[r.i] || (main && !MAIN.has(r.e.kind))) continue;
      const walk = this.world.walkOf ? this.world.walkOf(r.e) : 0;
      if (Math.hypot(mx - r.px, mz - r.pz) - r.half > walk + (b.shop ? 7 : 4) || Math.abs(r.dx * tx + r.dz * tz) < 0.6 || (ground != null && Math.abs(r.y - ground) > 4)) continue;
      if (this.host.buildingNear(mx + nx * 1.2, mz + nz * 1.2, 0)) continue;
      out.push({ i, a, c, len, tx, tz, nx, nz, mx, mz, yaw: Math.atan2(nx, nz), walk, base: walk && ground != null ? Math.max(ground, r.y + 0.15) : ground });
    }
    return out;
  }
  /**
   * The wall of b that faces its street (Kanab's false fronts): the edge, 5 m or longer, whose outward normal points at
   * the nearest street within maxD (a parking lot between is fine) — { a, c, len, nx, nz, mx, mz, yaw } or null.
   */
  _streetFace(b, maxD) {
    let best = null, bestD = Infinity;
    const ring = b.ring;
    for (let i = 0; i < ring.length; i++) {
      const a = ring[i], c = ring[(i + 1) % ring.length], len = Math.hypot(c.x - a.x, c.z - a.z);
      if (len < 5) continue;
      const tx = (c.x - a.x) / len, tz = (c.z - a.z) / len, mx = (a.x + c.x) / 2, mz = (a.z + c.z) / 2;
      let nx = tz, nz = -tx; if ((mx - b.cx) * nx + (mz - b.cz) * nz < 0) { nx = -nx; nz = -nz; }
      // (walk out along the wall's normal: roadNear only looks a cell or so round its point, and a block can stand
      //  40 m back behind its parking lot)
      let r = null;
      for (let k = 2; k <= maxD && !r; k += 10) { const q = this.roadNear(mx + nx * k, mz + nz * k, 8); if (q && ROADS.has(q.e.kind) && q.e.kind !== 'alley') r = q; }
      if (!r) continue;
      const dx = r.px - mx, dz = r.pz - mz, d = Math.hypot(dx, dz);
      if (d < 1 || (dx * nx + dz * nz) / d < .7 || Math.abs(r.dx * tx + r.dz * tz) < .75) continue;   // (facing it, and running along it)
      // (user, 26 Nov: the false front on the main street's side — the bigger the street and the longer the wall facing
      //  it, the likelier the front: a primary beats a secondary beats a side street, whatever the setback)
      const score = d - len * .6 - (ROAD_RANK[r.e.kind] || 0) * 25;
      if (score < bestD) { bestD = score; best = { i, a, c, len, tx, tz, nx, nz, mx, mz, yaw: Math.atan2(nx, nz), road: r.e.kind, street: r.e.name }; }
    }
    if (!best) return null;
    // (a traced footprint's street wall comes in pieces: every edge in line with the chosen one — same facing, on its
    //  line within 2.5 m — carries the false front too, so it spans the whole frontage)
    best.parts = [];
    for (let i = 0; i < ring.length; i++) {
      const a = ring[i], c = ring[(i + 1) % ring.length], len = Math.hypot(c.x - a.x, c.z - a.z);
      if (len < 2) continue;
      const tx = (c.x - a.x) / len, tz = (c.z - a.z) / len, mx = (a.x + c.x) / 2, mz = (a.z + c.z) / 2;
      let nx = tz, nz = -tx; if ((mx - b.cx) * nx + (mz - b.cz) * nz < 0) { nx = -nx; nz = -nz; }
      if (nx * best.nx + nz * best.nz < .97 || Math.abs((mx - best.mx) * best.nx + (mz - best.mz) * best.nz) > 2.5) continue;
      best.parts.push({ len, nx, nz, mx, mz, yaw: Math.atan2(nx, nz) });
    }
    return best;
  }
  /** A village core's shop (b.shop) within r of (x, z)? */
  _shopNear(x, z, r) {
    const G = this.host.buildingGrid;
    for (let gx = Math.floor((x - r) / 40); gx <= Math.floor((x + r) / 40); gx++) for (let gz = Math.floor((z - r) / 40); gz <= Math.floor((z + r) / 40); gz++)
      for (const b of G.get(`${gx},${gz}`) || []) if (b.shop && !b.hidden && x > b.bb[0] - r && x < b.bb[1] + r && z > b.bb[2] - r && z < b.bb[3] + r) return true;
    return false;
  }
  /** Inside the dressed Point (its own lawns and trees)? */
  _inDressing(x, z) { const D = this.world.dressing; return !!D && !!D.inside?.(x, z); }

  // ------------------------------------------------------------------ furniture, lamps, parked cars
  *_furniture(t) {
    const W = this.world, M = (t.kitM = new MeshBuilder({ aGlow: 1 })), Mc = new ParkedCars();   // (the parked cars: _parked)
    const lamps = [], acorns = [], glows = [];
    const frame = (x, y, z, yaw) => ({ x, y, z, yaw, c: Math.cos(yaw), s: Math.sin(yaw) });
    // OSM's furniture: off the carriageway (a signal mapped on the road goes to the corner), facing the road
    for (const p of this.points.get(t.key) || []) {
      if (due()) yield;
      const fn = FURNITURE[POINT_FN[p.kind]]; if (!fn) continue;
      let { x, z } = p;
      const r = this.roadNear(x, z, 8);
      // (no benches by the trails and paths — they read sunk into the verge: user, 29 Nov, "remove benches instead")
      if (p.kind === 'bench' && (!r || !ROADS.has(r.e.kind))) continue;
      let yaw = 0, y;
      if (r) {
        const nx = -r.dz, nz = r.dx; let side = Math.sign((x - r.px) * nx + (z - r.pz) * nz) || 1;
        const edge = r.half + (W.walkOf ? Math.min(W.walkOf(r.e), 1.6) : 0) + 0.7;
        if (r.d < edge) { x = r.px + nx * side * edge; z = r.pz + nz * side * edge; }
        // (one mapped on the canal's side of the towpath stood in the bank, which is built up over the ground there:
        //  user, 29 Nov, "benches are sunk into the ground" — it goes on the towpath's other side, facing the water)
        // (facing the trail, so over it to the canal)
        if (canalAt(x, z, 2.5)) { side = -side; x = r.px + nx * side * edge; z = r.pz + nz * side * edge; }
        yaw = Math.atan2(-nx * side, -nz * side);   // +z (the piece's front) towards the road
        // (off the pavement: on the ground as it's drawn — the surface's height eases to the way's level beside it, up to
        //  ~0.2 m under the ground mesh there)
        y = (W.walkOf && W.walkOf(r.e) && r.d < r.half + W.walkOf(r.e) + 1) ? r.y + 0.15 : Math.max(W.surfaceH(x, z), W._groundH(x, z));
        if (this.onRoad(x, z, 0.2) && !(r.d >= r.half)) continue;
      } else y = W._groundH(x, z);
      if (this.inWater(x, z) || this.host.buildingNear(x, z, 0.3)) continue;
      fn(M, frame(x, y, z, yaw), { arm: r ? Math.min(6, r.half + 1.5) : 4 });
      this.stats.furniture++;
    }
    // along the urban streets: lamps every ~32 m, alternating sides; parked cars on the main streets
    for (const piece of W.tiles.get(t.key)?.pieces || []) {
      if (due()) yield;
      const e = piece.e, half = W.wOf(e) / 2, walk = W.walkOf ? W.walkOf(e) : 0;
      const riverwalk = W.isRiverwalk?.(e);
      if (!ROADS.has(e.kind) && !riverwalk) continue;
      for (let i = Math.max(piece.a, 1); i < Math.min(piece.b, e.n); i++) {
        const dx = e.x[i + 1] - e.x[i - 1], dz = e.z[i + 1] - e.z[i - 1], l = Math.hypot(dx, dz) || 1, nx = -dz / l, nz = dx / l;
        const deck = e._deck?.[i];
        const nearEnd = i < 2 || i > e.n - 2;
        // lamps
        if (riverwalk ? i % 3 === 0 : (i % 3 === 0 && (walk || (this.rural ? this._suburb(e.x[i], e.z[i]) : this.urban(e.x[i], e.z[i]))) && e.kind !== 'alley')) {
          const side = riverwalk ? 1 : ((i / 3) % 2 ? 1 : -1), off = half + (riverwalk ? 0.6 : walk ? walk - 0.5 : 1.2);
          const x = e.x[i] + nx * off * side, z = e.z[i] + nz * off * side;
          if (!this.onRoad(x, z, 0.3) && !this.host.buildingNear(x, z, 0.6) && !this.inWater(x, z) && !deck) {
            const y = walk && !riverwalk ? e.ele[i] + 0.15 : Math.min(W._groundH(x, z), e.ele[i]);
            (riverwalk || this.profile.kit === 'breton' ? acorns : lamps).push({ x, y, z, yaw: Math.atan2(-nx * side, -nz * side) });   // ([cdb polish, 11 Dec] the Breton kit: post lanterns)
            (t.lampPts ||= []).push(x, z);
          }
        }
        // parked cars: main streets with sidewalks, both sides (one side on a one-way), away from junctions and decks
        // (a rural map's village main streets too, with the "village" effect: their sidewalks are only in the villages)
        if (this.cars && (!this.rural || this.world.villageStreets) && MAIN.has(e.kind) && walk && !deck && !nearEnd && i % 2 === 0 && half >= 4.2) {
          const ow = this.edgeInfo(e).ow;
          for (const side of ow ? [ow > 0 ? 1 : -1] : [-1, 1]) {
            for (const f of [0.15, 0.8]) {
              const h0 = hash(i * 31 + side * 7 + f * 100 + e.n * 13);
              if (h0 < 0.45) continue;
              const k0 = i, k1 = i + 1, x = e.x[k0] + (e.x[k1] - e.x[k0]) * f + nx * (half - 1.15) * side, z = e.z[k0] + (e.z[k1] - e.z[k0]) * f + nz * (half - 1.15) * side;
              const y = e.ele[k0] + (e.ele[k1] - e.ele[k0]) * f + 0.02;
              const yaw = Math.atan2(dx * side, dz * side);
              // (a rural map's village: only along its shop rows — the side with a shop within 14 m)
              if (this.rural && !this._shopNear(x, z, 14)) continue;
              if (hash(h0 * 7.77 + 1.3) < this.carKeep) Mc.add(x, y, z, yaw, pickCar(seeded(h0), this.rural ? 'rural' : 'city', 'street'));
              this.stats.cars++;
            }
          }
        }
      }
    }
    // along the river walls' promenades: acorn lamps every ~30 m and benches facing the water
    {
      const x0 = t.i * TILE, z0 = t.j * TILE;
      for (const Ln of W.shore ? W.shore.lines : []) {
        let acc = 0;
        for (let i = 0; i + 1 < Ln.n; i++) {
          const seg = Math.hypot(Ln.x[i + 1] - Ln.x[i], Ln.z[i + 1] - Ln.z[i]);
          if (!(Ln.walled[i] && Ln.walled[i + 1])) { acc = 0; continue; }
          acc += seg;
          const mx = Ln.x[i], mz = Ln.z[i];
          if (mx < x0 || mx >= x0 + TILE || mz < z0 || mz >= z0 + TILE) continue;
          if (W.dressing?.inside?.(mx, mz)) continue;
          const nx = Ln.nx[i], nz = Ln.nz[i], top = Ln.top[i] + 0.03;
          if (acc > 30) {
            acc = 0;
            const x = mx + nx * 1.1, z = mz + nz * 1.1;
            if (!this.onRoad(x, z, 0.4)) acorns.push({ x, y: top, z, yaw: 0 });
            const bx = mx + nx * 2.6 + (Ln.x[i + 1] - mx) * 0.5, bz = mz + nz * 2.6 + (Ln.z[i + 1] - mz) * 0.5;
            if (hash(i * 13 + Ln.n) < 0.6 && !this.onRoad(bx, bz, 1)) { FURNITURE.bench(M, frame(bx, top, bz, Math.atan2(-nx, -nz))); this.stats.furniture++; }
          }
        }
      }
    }
    // a car park's cars (in the lots of this tile)
    if (!this.rural && this.cars) for (const ring of this.lots.get(t.key) || []) { this._lotCars(ring, Mc); if (due()) yield; }
    this._parked(t, Mc);
    const lampMesh = (list, geo, name, head) => {
      if (!list.length) return;
      const im = new THREE.InstancedMesh(geo, this.lampMaterial, list.length), m4 = new THREE.Matrix4(), q = new THREE.Quaternion();
      list.forEach((l, k) => { q.setFromAxisAngle(V(0, 1, 0), l.yaw); im.setMatrixAt(k, m4.compose(V(l.x, l.y - 0.1, l.z), q, V(1, 1, 1))); glows.push({ ...V(...head).applyQuaternion(q).add(V(l.x, l.y, l.z)), size: name === 'Lamps' ? 4.2 : 2.6, color: '#ffc880' }); });
      im.instanceMatrix.needsUpdate = true; im.computeBoundingSphere(); im.userData.shared = true; im.castShadow = true; im.name = `${name} ${t.key}`;
      this._add(t, im);
      this.stats.lamps += list.length;
    };
    lampMesh(lamps, this.lampGeo, 'Lamps', [0, 6.85, 1.75]);
    lampMesh(acorns, this.acornGeo, 'Riverwalk lamps', [0, 4.25, 0]);
    if (glows.length) { const g = this.host.addGlows(glows, `Lamp glows ${t.key}`); if (g) t.meshes.push({ m: g, parent: this.host.group }); }
    // [review 27 Nov] the lamp heads kept by tile (x, y, z): the world's night lights take the nearest from here
    // (graph-world.js _lampLights had walked the scene for every lamp instance's matrix every 32 frames)
    if (glows.length) { const H = t.lampHeads = new Float32Array(glows.length * 3); glows.forEach((g, k) => { H[k * 3] = g.x; H[k * 3 + 1] = g.y; H[k * 3 + 2] = g.z; }); }
  }

  /** Parked cars (toolbox/life/figures/cars.js, the shared kit): instanced by kind, each car at the detail for its own
   *  distance ([triangle audit, 27 Nov] was per tile: a tile within CAR_HI of its nearest edge drew all its cars at the
   *  hi LOD) — hi within CAR_HI, lo to CAR_LO, far beyond (lods() keeps them up to date). */
  _parked(t, P) {
    if (!P.count) return;
    this.carMat ||= carMaterial({ dirt: this.rural ? 0.35 : 0.12, rust: this.rural ? 0.22 : 0.05, night: this.host.night });
    const set = t.cars = P.lodSet(this.carMat, 'Parked cars');
    for (const im of set.meshes) { im.name += ` ${t.key}`; im.userData.bake = false; this._add(t, im); }
    // [render wave 2, V5] a soft contact shadow under each (near only: past 300 m a car is a few pixels)
    if (this.world.qualityKey !== 'low') {
      const g = P.contactShadowGeometry();
      if (g) { const m = new THREE.Mesh(g, contactShadowMaterial()); m.name = `Car contact shadows ${t.key}`; m.renderOrder = 15; m.userData.lodM = 300; this._add(t, m, 'near'); const cam = this.world.camera.position; m.visible = Math.hypot(t.cx - cam.x, t.cz - cam.z) - TILE * .71 < 300; }
    }
    const cam = this.world.camera.position;
    if (this.gfx.life) set.update(cam, CAR_HI, CAR_LO); else set.allFar();
  }
  _lotCars(ring, Mc) {
    // rows along the lot's longest side, 2.7 m stalls, 5.5 m rows, ~55% taken
    let best = 0, ux = 1, uz = 0;
    for (let i = 0; i < ring.length; i++) { const a = ring[i], b = ring[(i + 1) % ring.length], l = Math.hypot(b.x - a.x, b.z - a.z); if (l > best) { best = l; ux = (b.x - a.x) / l; uz = (b.z - a.z) / l; } }
    const vx = -uz, vz = ux;
    let a0 = Infinity, a1 = -Infinity, b0 = Infinity, b1 = -Infinity;
    for (const p of ring) { const a = p.x * ux + p.z * uz, b = p.x * vx + p.z * vz; a0 = Math.min(a0, a); a1 = Math.max(a1, a); b0 = Math.min(b0, b); b1 = Math.max(b1, b); }
    if ((a1 - a0) * (b1 - b0) > 60000) return;   // (a huge lot: leave it to the paving)
    const pip = (x, z) => inRing(ring, x, z);
    const W = this.world;
    for (let b = b0 + 3; b < b1 - 2.5; b += 6.2) for (let a = a0 + 2; a < a1 - 1.5; a += 2.7) {
      const x = ux * a + vx * b, z = uz * a + vz * b, h0 = hash(Math.round(x * 3) * 7919 + Math.round(z * 3));
      if (h0 > 0.55) continue;
      // the car's whole outline inside the lot, clear of roads and buildings
      const corners = [[1.1, 2.4], [-1.1, 2.4], [1.1, -2.4], [-1.1, -2.4]].map(([s, l]) => [x + ux * s + vx * l, z + uz * s + vz * l]);
      if (!corners.every(([cx, cz]) => pip(cx, cz)) || this.onRoad(x, z, 2) || this.host.buildingNear(x, z, 1.2)) continue;
      const y = W.surfaceH(x, z) + 0.06, yaw = Math.atan2(vx, vz) + (h0 > 0.27 ? Math.PI : 0);
      if (hash(h0 * 5.31 + 2.7) < this.carKeep) Mc.add(x, y, z, yaw, pickCar(seeded(h0 * 1.8 % 1), 'city', 'lot'));
      this.stats.cars++;
    }
  }

  // ------------------------------------------------------------------ car parks' paving
  *_lots(t) {
    const list = this.lots.get(t.key); if (!list) return;
    const W = this.world, pos = [], col = [], c1 = new THREE.Color('#5a5b5e'), c2 = new THREE.Color('#e9e6dc');
    const tri = (a, b, c, color) => { for (const p of [a, b, c]) { pos.push(p[0], p[1], p[2]); col.push(color.r, color.g, color.b); } };
    const surf = (x, z) => Math.min(W.surfaceH(x, z) + 0.06, W.cut.cap(x, z) + 0.25);
    for (const ring of list) {
      if (due()) yield;
      let tris; try { tris = THREE.ShapeUtils.triangulateShape(ring.map((p) => new THREE.Vector2(p.x, p.z)), []); } catch { continue; }
      for (const [i, j, k] of tris) {
        const split = (a, b, c, depth) => {
          const m = Math.max(Math.hypot(a[0] - b[0], a[1] - b[1]), Math.hypot(b[0] - c[0], b[1] - c[1]), Math.hypot(c[0] - a[0], c[1] - a[1]));
          if (m <= 6 || depth > 8) { const v = (p) => [p[0], surf(p[0], p[1]), p[1]]; const A = v(a), B = v(b), C = v(c); const up = (B[0] - A[0]) * (C[2] - A[2]) - (B[2] - A[2]) * (C[0] - A[0]); if (up < 0) tri(A, B, C, c1); else tri(A, C, B, c1); return; }
          const ab = Math.hypot(a[0] - b[0], a[1] - b[1]), bc = Math.hypot(b[0] - c[0], b[1] - c[1]);
          if (m === ab) { const d = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; split(a, d, c, depth + 1); split(d, b, c, depth + 1); }
          else if (m === bc) { const d = [(b[0] + c[0]) / 2, (b[1] + c[1]) / 2]; split(a, b, d, depth + 1); split(a, d, c, depth + 1); }
          else { const d = [(c[0] + a[0]) / 2, (c[1] + a[1]) / 2]; split(a, b, d, depth + 1); split(d, b, c, depth + 1); }
        };
        split([ring[i].x, ring[i].z], [ring[j].x, ring[j].z], [ring[k].x, ring[k].z], 0);
      }
      // stall lines along the longest side
      let best = 0, ux = 1, uz = 0;
      for (let q = 0; q < ring.length; q++) { const a = ring[q], b = ring[(q + 1) % ring.length], l = Math.hypot(b.x - a.x, b.z - a.z); if (l > best) { best = l; ux = (b.x - a.x) / l; uz = (b.z - a.z) / l; } }
      const vx = -uz, vz = ux;
      let a0 = Infinity, a1 = -Infinity, b0 = Infinity, b1 = -Infinity;
      for (const p of ring) { const a = p.x * ux + p.z * uz, b = p.x * vx + p.z * vz; a0 = Math.min(a0, a); a1 = Math.max(a1, a); b0 = Math.min(b0, b); b1 = Math.max(b1, b); }
      if ((a1 - a0) * (b1 - b0) > 60000) continue;
      const pip = (x, z) => inRing(ring, x, z);
      for (let b = b0 + 0.5; b < b1 - 2.5; b += 6.2) for (let a = a0 + 0.65; a < a1 - 1.5; a += 2.7) {
        const x0 = ux * a + vx * b, z0 = uz * a + vz * b, x1 = x0 + vx * 5, z1 = z0 + vz * 5;
        if (!pip(x0, z0) || !pip(x1, z1)) continue;
        const y0 = surf(x0, z0) + 0.02, y1 = surf(x1, z1) + 0.02, w = 0.06;
        tri([x0 - ux * w, y0, z0 - uz * w], [x1 + ux * w, y1, z1 + uz * w], [x1 - ux * w, y1, z1 - uz * w], c2);
        tri([x0 - ux * w, y0, z0 - uz * w], [x0 + ux * w, y0, z0 + uz * w], [x1 + ux * w, y1, z1 + uz * w], c2);
      }
    }
    if (!pos.length) return;
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.computeVertexNormals();
    const m = new THREE.Mesh(g, this.lotMaterial); m.name = `Car parks ${t.key}`; m.receiveShadow = true;
    this._add(t, m);
  }

  // ------------------------------------------------------------------ fences, walls, hedges, rails
  *_lines(t) {
    const list = this.lines.get(t.key); if (!list) return;
    const W = this.world, M = t.kitM;
    const gy = (x, z) => W.surfaceH(x, z);
    for (const ln of list) {
      if (due()) yield;
      const pts = ln.pts;
      for (let k = 1; k < pts.length; k++) {
        const a = pts[k - 1], b = pts[k], len = Math.hypot(b.x - a.x, b.z - a.z); if (len < 0.3) continue;
        const n = Math.max(1, Math.ceil(len / 3));
        for (let s = 0; s < n; s++) {
          const p = { x: a.x + (b.x - a.x) * s / n, z: a.z + (b.z - a.z) * s / n }, q = { x: a.x + (b.x - a.x) * (s + 1) / n, z: a.z + (b.z - a.z) * (s + 1) / n };
          const mx = (p.x + q.x) / 2, mz = (p.z + q.z) / 2;
          if (this.onRoad(mx, mz, 0.4) || this.inWater(mx, mz)) continue;
          const y0 = gy(p.x, p.z), y1 = gy(q.x, q.z), seg = Math.hypot(q.x - p.x, q.z - p.z), yaw = Math.atan2(q.x - p.x, q.z - p.z), ym = Math.min(y0, y1);
          switch (ln.kind) {
            case 'fence':
              M.color('#5b5f62'); M.box(p.x, y0 - 0.1, p.z, 0.06, 1.6, 0.06, yaw);
              M.beam(V(p.x, y0 + 1.45, p.z), V(q.x, y1 + 1.45, q.z), 0.04, 0.04);
              M.color('#8b9093'); M.beam(V(p.x, y0 + 0.75, p.z), V(q.x, y1 + 0.75, q.z), 0.015, 1.35);
              break;
            case 'wall': M.color('#9a8f7e'); M.box(mx, ym - 0.3, mz, 0.35, Math.max(y0, y1) - ym + 1.3, seg + 0.05, yaw); M.color('#b2a894'); M.box(mx, Math.max(y0, y1) + 1.0, mz, 0.45, 0.1, seg + 0.05, yaw); break;
            case 'retaining_wall': M.color('#8f877a'); M.box(mx, ym - 1.2, mz, 0.5, Math.max(y0, y1) - ym + 1.6, seg + 0.05, yaw); break;
            case 'hedge': M.color('#3f6a33'); M.box(mx, ym - 0.1, mz, 0.9, 1.3 + (Math.max(y0, y1) - ym), seg + 0.1, yaw); break;
            case 'guard_rail':
              M.color('#9aa0a4'); M.box(p.x, y0 - 0.1, p.z, 0.1, 0.8, 0.1, yaw); M.beam(V(p.x, y0 + 0.6, p.z), V(q.x, y1 + 0.6, q.z), 0.06, 0.3); break;
            case 'jersey_barrier': M.color('#b5b1a8'); M.box(mx, ym - 0.05, mz, 0.6, 0.85 + (Math.max(y0, y1) - ym), seg, yaw); M.box(mx, ym + 0.75, mz, 0.25, 0.1, seg, yaw); break;
          }
        }
      }
    }
  }

  dispose() {
    this.disposed = true;
    for (const [key, t] of this.tiles) this._release(key, t);
    this.kit.material.dispose();
    this.facades.dispose(); this.life?.dispose(); this.forest.dispose();
    this.carMat?.dispose();
    for (const m of this.animalMats?.values() || []) { m.userData.depth.dispose(); m.dispose(); }
    for (const g of [this.lampGeo, this.acornGeo]) g.dispose();
    for (const m of [this.kitMaterial, this.vergeMat, this.wireMat, this.lampMaterial, this.lotMaterial, this.cropMat, this.ditchMat].filter(Boolean)) m.dispose();
    this.landTexture?.dispose();
    this.oldGrowth?.dispose?.(); this.oldGrowth = null;   // [review 27 Nov] CNY's Camillus Forest (its dispose: toolbox, this wave)
  }
}

/** A small deterministic random source from a 0–1 seed (a parked car's kind, paint and rack). */
function seeded(h) { let x = Math.floor(h * 2147483646) + 1; return () => ((x = (x * 16807) % 2147483647) / 2147483647); }
