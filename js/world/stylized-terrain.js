import { riderPose, ROAD_LIFT } from './toolbox/core/road-frame.js';   // [monza]
import * as THREE from '../../vendor/three.js';
import { planBraids, braidClearings } from './toolbox/landscape/braid-plan.js';
import { randomSequence, smoothstep, vhash, vnoise } from './toolbox/core/random.js';
import { makeTreeCards } from './toolbox/vegetation/tree-cards.js';
import { loadSceneryAssets } from './toolbox/packs/blender-kits.js';
import { cityCourse, countryKey, soilOf } from './toolbox/region.js';   // [route polish 3]
import { vineSlopes } from './toolbox/materials/vine-slopes.js';
import { landPaint, paintSlopes } from './toolbox/materials/land-paint.js';
import { makeGroundMaterial, setGroundHandoff, makeSeaMaterial, makeLakeWaterMaterial, makeLakeMistMaterial, decorateSceneryMaterial } from './toolbox/materials/surfaces.js';
import { scenePacks, PACK_META } from './toolbox/packs/index.js';
import { normalizeScene, lifeKit } from './toolbox/scene-schema.js';
import { ForestPlanner, TILE_M, makeClearings } from './toolbox/vegetation/forest.js';
import { TreeEngine, PETAL_GLOW, packKit, laneFit } from './toolbox/vegetation/tree-engine.js';
import { withTrunks } from './toolbox/vegetation/trunks.js';   // [trunks v2, 20 Dec]
import { makeEndlessTrees } from './toolbox/vegetation/endless-trees.js';   // [suite]
import { makeUpstateTrees } from './toolbox/vegetation/upstate-trees.js';   // [hetchhetchy] species the common kit lacks
import { grassCard, grassMaterial, CARD } from './toolbox/landscape/grass-cards.js';   // [suite]
import { MeshBuilder } from './toolbox/core/mesh-builder.js';   // [suite]
import { planTreeRows } from './toolbox/vegetation/tree-rows.js';
import { planGrandTrees } from './toolbox/vegetation/grand-trees.js';   // [france]
import { recordsFromMatrices, plantTile } from './toolbox/vegetation/planting.js';   // [blocks]
import { TREE_RULES, keepTree, plantHash } from './toolbox/vegetation/tree-rules.js';   // [tree-look 30 Nov]
import { GroundBlocks, InstancePool, packMatrices, proxyGroup } from './toolbox/core/pools.js';
import { Subway } from './toolbox/structures/subway.js';   // [subway]
import { MountainRoad } from './toolbox/structures/mountain-road.js';
import { planSettlement, Settlement } from './toolbox/structures/settlement.js';
import { streetDist, inStreet, boxPts } from './toolbox/roadside/route-place.js';
import { Andenes } from './toolbox/roadside/andenes.js';   // [ascenso polish]
import { RoadWalls } from './toolbox/roadside/road-walls.js';   // [km18 feel]
import { planRoadOn, roadReallyEnds } from './toolbox/roadside/road-on.js';   // [route polish 4]
import { planHeroFronts, placeAlongRoute } from './toolbox/roadside/route-place.js';   // [ascenso polish]
import { RoadsideDetails, fitBridgeToRoad, roadFrame } from './toolbox/roadside/details.js';
import { landscapeJobBuilder } from './toolbox/landscape/index.js';
import { setClimate, climate, setSheets } from './toolbox/life/figures/people.js'; import { climateOf } from './toolbox/life/figures/climate.js';
import { drain, due, runSlice } from './toolbox/core/jobs.js';   // [F30] built as a job: at once, or in frame slices (an area built on the ride)
import { CityScene } from './toolbox/city/city.js';
import { ArchBridges } from './toolbox/structures/arch-bridges.js';
import { Petals } from './toolbox/effects/petals.js';   // [japan]
import { LeafStorm } from './toolbox/effects/leaf-storm.js';   // [ghisallo treatment]
import { Aurora } from './toolbox/effects/aurora.js';   // [norway]
import { HighwayTraffic } from './toolbox/life/traffic.js';
import { CoastLife } from './toolbox/life/coast-life.js';
import { Wildlife } from './toolbox/life/wildlife.js';
import { SmallBirds } from './toolbox/life/small-birds.js';
import { groundDrape, DRAPE_MAX_DROP, DRAPE_MAX_PATCH } from './toolbox/landscape/ground-drape.js';   // [w2-align]
import { makeRouteIndex } from './geo.js';
import { vistaConfig, makeSoftCloudAtlas } from './toolbox/atmosphere/vista.js';
import { Verge } from './toolbox/roadside/verge.js';
import { Paving } from './toolbox/roadside/paving.js';
import { buildGuardrail } from './toolbox/roadside/guardrail.js';
import { Visitors } from './toolbox/life/visitors.js';
import { planFootprints, Footprints } from './toolbox/structures/footprints.js';
import { BuildingKit } from './toolbox/structures/buildings/kit.js';
import { Cables } from './toolbox/structures/cables.js';
import { Dams } from './toolbox/structures/dam.js';
import { RaceDay } from './toolbox/life/race-day.js';
import { sceneLife } from './toolbox/life/map-life.js';   // [11 Dec] moving moments
import { EventDay } from './toolbox/life/event-day.js';   // [osnabrueck] a city on event day
import { RouteWoods } from './toolbox/vegetation/route-woods.js';
import { TownTrees } from './toolbox/vegetation/town-trees.js';   // [osn-v3] streetTrees.engine.scatter   // [osn-v2a] a scene's routeWoods: broadleaf woods from the map's land use
import { HairpinWalls } from './toolbox/structures/hairpin-walls.js';
import { rockUniforms } from './toolbox/materials/rock.js';   // [shared rocks]
import { matchRoad } from './toolbox/roadside/avenue.js';
import { Boards } from './toolbox/roadside/boards.js';
import { sceneIdOf } from '../segments.js';   // [11 Dec, segments on every map] the route's segments file
import { PHONE_UA } from './graph/device.js';
import { thereAndBack, rider as rideSpot } from './toolbox/core/ride-spot.js';
import { installTrimSheet } from './toolbox/materials/trim-sheet.js';
import { preloadRelief } from './toolbox/landmarks/osnabrueck/relief.js';   // [osn detail]

// Tree cards stream in large tiles, at a fraction of the scatter's candidate density.
const FAR_TREE_TILE_M = 768, FAR_TREE_DENSITY = .3;

// flowers by zone (vegetation.rich): the northern-rockies pack's drifts (toolbox/packs/meta.js)
const FLOWERS = PACK_META['northern-rockies'].flowerZones;
// Ground cover by zone for mountain scenes: Going-to-the-Sun's by default, or a pack's from "vegetation.zones"
// (flowers: the pack's flowerZones; grasses: [name, cutoff] by zone; under: four plants under the trees).
const GRASSES = {
  east: [['drygrass', .55], ['bunchgrass', 1]], alpine: [['sedge', .6], ['grass', 1]],
  subalpine: [['meadowgrass', .4], ['bunchgrass', .7], ['grass', 1]], valley: [['meadowgrass', .45], ['sedge', .75], ['grass', 1]],
};
function coverZones(Z) {
  return { flowers: { ...(Z?.pack ? PACK_META[Z.pack].flowerZones : FLOWERS), ...(Z?.flowers || {}) }, bareAboveM: Z?.bareAboveM ?? 1e9, bare: Z?.bare, grasses: { ...GRASSES, ...(Z?.grasses || {}) },
    under: Z?.under || ['fern', 'huckleberry', 'sedge', 'mossmat0'], dryBelowM: Z?.dryBelowM || 0 };
}
const pickGrass = (list, k) => { for (const [n, c] of list) if (k < c) return n; return list.at(-1)[0]; };

// Ground cover streams in small tiles: full density within COVER_FULL_M of the camera, half out to COVER_RANGE_M.
const CLIFF_OK = /^(rock|outcrop|stone|talus|.*fern|helecho|bregne|karaehe|piupiu|kiokio|musgo|mossmat|amoss)/;   // [route polish 3]
const COVER_TILE_M = 96, COVER_FULL_M = 110, COVER_RANGE_M = 220;
const fract = (v) => v - Math.floor(v);

/** [route polish 5] A flower's rawest colours (not its greens) drawn a third of the way to their own grey, in place. */
function softenFlowers(g) {
  const c = g.attributes?.color; if (!c || g.userData.softened) return; g.userData.softened = true;
  for (let i = 0; i < c.count; i++) {
    const r = c.getX(i), q = c.getY(i), b = c.getZ(i), hi = Math.max(r, q, b), lo = Math.min(r, q, b); if (hi < .22 || (hi - lo) / hi < .82 || q >= hi - .02 && b < r) continue;   // (linear values: a strong, bright colour)
    const l = .3 * r + .59 * q + .11 * b, k = .2; c.setXYZ(i, (r + (l - r) * k) * .93, (q + (l - q) * k) * .93, (b + (l - b) * k) * .93);
  }
  c.needsUpdate = true;
}

/** Run a build job (generator) to the end at once. */
function runJob(job) { for (;;) { const r = job.next(); if (r.done) return r.value; } }

export const SCENERY_QUALITY = {
  // forestRange: tiles of real trees in forest scenes; nearM/midM: tile-centre distances for the detail tiers;
  // buildMs: time per frame for building streamed tiles (ground, plants, forest) while riding;
  // farTreeM: how far the flat tree cards reach beyond the real trees (0 = none)
  low: { pixelRatio: 1, samples: 2, shadows: false, scatterRange: 2, candidates: 150, coverCandidates: 100, forestRange: 3, nearM: 0, midM: 380, buildMs: 3, farTreeM: 0 },
  balanced: { pixelRatio: 1.5, samples: 2, shadows: true, scatterRange: 3, candidates: 230, coverCandidates: 320, forestRange: 4, nearM: 170, midM: 450, buildMs: 4, farTreeM: 1600 },
  high: { pixelRatio: 2, samples: 4, shadows: true, scatterRange: 4, candidates: 310, coverCandidates: 480, forestRange: 5, nearM: 240, midM: 560, buildMs: 5, farTreeM: 2200 },
  // Ultra (desktops with headroom): denser scatter and cover, forest and near detail farther out
  ultra: { pixelRatio: 2, samples: 4, shadows: true, scatterRange: 5, candidates: 380, coverCandidates: 620, forestRange: 6, nearM: 300, midM: 680, buildMs: 6, farTreeM: 2800 },
};

/** Bundled style-C coastal scene. No tile/imagery requests, including offline. */
export class StylizedTerrain {
  constructor(scene, proj, routeIndex, opts) {
    this.scene = scene;
    this.config = normalizeScene(opts.route.scene);   // old field names → the toolbox's
    this.proj = proj;
    this.route = opts.route;
    this.index = routeIndex;
    this.quality = SCENERY_QUALITY[opts.quality] || SCENERY_QUALITY.balanced;
    this.qualityKey = SCENERY_QUALITY[opts.quality] ? opts.quality : 'balanced';
    // [route polish 4, 17 Dec] a country route's houses and placed models with their surfaces (materials/trim-sheet.js: masonry, plaster, roofs, rooms behind
    //  the glass, shopfronts), not on Light. (config is this scene's own copy)
    this.surfaceSheet = this.config.surfaceSheet = !!countryKey(this.config) && this.qualityKey !== 'low';
    this.lookKey = opts.look || null;   // cartoon look test: the kit is built with smooth shading
    this.renderer = opts.renderer || null;   // (the tree engine photographs its impostors with it)
    // [F30] the build is a job (js/world/toolbox/core/jobs.js): run at once here, or — opts.deferred, an area the world
    // builds on the ride — handed to the caller as `this.job` to run in frame slices (same steps, same order, same result)
    const job = this._initJob(scene, proj, routeIndex, opts);
    if (opts.deferred) {
      this.ready = new Promise((ok) => { this._built = ok; });
      this.job = job;
      return;
    }
    drain(job);
  }

  /** [F30] The build: the landscape, ground, water, clouds and roadside now; then (once the kit's assets are in) the rest. */
  *_initJob(scene, proj, routeIndex, opts) {
    this.landscape = yield* landscapeJobBuilder(this.config)(this.config, proj, routeIndex, opts.route);
    // fog (the weather's fog bank) lies on this level: the sea, or a city's rivers
    this.fogBase = this.landscape.fogBase ?? 0;
    if (this.landscape.fogField) { if (this.landscape.fogFieldJob) yield* this.landscape.fogFieldJob(); this._makeRiverMask(); }
    if (due()) yield;
    this.inlandAt = this.landscape.inlandAt || ((x, z) => x - this.landscape.coastX(z));
    // [osn-v2a] scene "routeWoods": the broadleaf woods along the park and forest paths, from the map's land use
    // (toolbox/vegetation/route-woods.js): their floor in the ground's colour, the crowd kept out of them (woodsAt)
    if (this.config.routeWoods?.areas) {
      const W = this.routeWoods = new RouteWoods(this.config.routeWoods, { route: this.route, index: routeIndex, proj, landscape: this.landscape, heightAt: (x, z) => this.landscape.heightAt(x, z), city: () => this.city });
      const prev = this.landscape.colorAt;
      if (W.floor) this.landscape.colorAt = (x, z) => W.floorAt(x, z) || prev?.(x, z) || null;
      this.landscape.woodsAt = (x, z) => W.woodsAt(x, z);
    }
    this.lookoutFootprints = (this.config.lookouts || []).map((l) => ({ ...l,
      ...roadFrame(this.route, routeIndex, l.atM, (l.side === 'inland' ? -1 : 1) * (3.5 + l.widthM / 2)) }));
    // (a city's areas share one set: the weather and the time drive them all — PLAN 5.4)
    this.uniforms = opts.uniforms || { uTime: { value: 0 }, uSunDir: { value: new THREE.Vector3(0, 1, 0) },
      uSkyTop: { value: new THREE.Color() }, uSkyHorizon: { value: new THREE.Color() },
      // weather (js/world/toolbox/atmosphere/weather.js): cloud cover/shadow/drift, wind, wet ground, sea roughness
      bfCloud: { value: new THREE.Vector4(.12, .5, .8, .57) }, bfWind: { value: .3 }, bfWet: { value: 0 }, bfRough: { value: .7 } };
    this.group = new THREE.Group();
    this.group.name = `${this.config.title || this.route.name} · stylized scenery`;
    if (opts.hidden) this.group.visible = false;   // [F30] (an area built on the ride: hidden until the world draws it)
    scene.add(this.group);
    this.patches = new Map();
    this.farTrees = new Map();
    this.scatter = new Map();
    this.cover = new Map();
    this.landmarkGeometries = new Set();
    this.stats = { ready: 0, loading: 1, queued: 0, errors: 0 };
    this.palette = Object.fromEntries(Object.entries(this.config.palette).map(([k, v]) => [k, new THREE.Color(v)]));
    // Hand-off to the real far terrain (set by the world once it has loaded; off = stylized all the way out).
    this.farUniform = { value: new THREE.Vector4(opts.farInner ?? 1500, opts.farBand ?? 400, 0, 0) };
    // Northern forest scenes: a continuous canopy, villages and camps planned from the real shoreline
    this.forestLayout = this.config.vegetation?.layout === 'forest-edge';
    // real buildings from the map (toolbox/structures/footprints.js): planned now so the trees keep clear of them
    this.footprintPlan = this.landscape.real && this.config.places?.buildings ? planFootprints(this.config, this.proj, routeIndex) : null;
    if (!this.footprintPlan && (this.config.braids || this.config.keepClear) && this.landscape.real) this.footprintPlan = { buildings: [], clearings: [] };      // [denali treatment] (a road without houses still has its clearings)
    // [ascenso polish, 12 Dec] a route kit's placed models (landmarks, stands, race furniture; scene "place"): where they
    // go, now — their clearM takes the map's buildings out, and the trees keep clear of them
    this._routePlace = this.config.kits?.length && this.config.place?.length && !this.config.city
      ? placeAlongRoute(this.config.place, this.route, routeIndex, (la, lo) => this.proj.toLocal(la, lo), this.config.andenes?.widthM ?? 1.8) : [];
    // [ascenso polish, 12 Dec] a town with sidewalks (andenes): no map building reaching onto the carriageway (a split lot's
    // corner; qc:clipping found the rider riding through one at Santa Rita)
    if (this.footprintPlan && this.config.andenes) {
      // ([13 Dec] owner: "no buildings landed in the street" — the footprint's edges, sampled every metre, measured to the
      //  centre line between samples; the sidewalk may be overlapped, the carriageway never)
      this.footprintPlan.buildings = this.footprintPlan.buildings.filter((b) => !(b.r + 3.6 > (streetDist(routeIndex, b.x, b.z, b.r + 6)) && inStreet(routeIndex, b.pts)));
    }
    // [13 Dec] place entries with unlessBuilt (m): left out where a map building stands that near (a fence run through a house)
    if (this.footprintPlan && this._routePlace.some((q) => q.unlessBuilt)) {
      const B = this.footprintPlan.buildings;
      this._routePlace = this._routePlace.filter((q) => !q.unlessBuilt || !B.some((b) => Math.abs(b.x - q.x) < 40 && Math.abs(b.z - q.z) < 40 && Math.hypot(b.x - q.x, b.z - q.z) < b.r + q.unlessBuilt));
    }
    // [japan] viewLanes: [{ fromM, toM, widthM }] — the wood stands this far back from the road's centre, so the mountain at its end is seen
    if (this.footprintPlan) for (const v of this.config.oldTown?.stretches || []) for (let m = v.fromM; m <= v.toM; m += 8) { const f = roadFrame(this.route, routeIndex, m, 0); (this.footprintPlan.clearings ||= []).push({ x: f.position.x, z: f.position.z, r: 19 }); }   // [finish pilot] (no trees where an old street's houses stand)
    if (this.config.homes && this.footprintPlan) { const clear = (m, lat, r) => { const f = roadFrame(this.route, routeIndex, m, lat); (this.footprintPlan.clearings ||= []).push({ x: f.position.x, z: f.position.z, r }); }; for (const v of this.config.homes.villages || []) for (let m = v.fromM; m <= v.toM; m += 8) clear(m, 0, (v.setbackM ?? 11) + 10); for (const p of this.config.homes.place || []) clear(p.atM, (p.side === 'left' ? -1 : 1) * ((p.offM ?? 12) + 5), 11); }   // [building sets]
    if (this.footprintPlan && this.config.finishView?.clearM && this.config.finishView.bearingDeg != null) { const v = this.config.finishView, k = this.route.turnIdx || this.route.dist.length - 1, q = this.proj.toLocal(this.route.lat[k], this.route.lon[k]); for (let o = -28; o <= 28; o += 7) { const a = (v.bearingDeg + o) * Math.PI / 180; for (let t = 6; t < v.clearM; t += 11) this.footprintPlan.clearings.push({ x: q.x + Math.sin(a) * t, z: q.z - Math.cos(a) * t, r: 9 }); } }   // (the finish view's own clearing)
    // ([sights, 23 Dec 2026] a glance's clearM: on its stretch the wood stands clear that far out along the lines to the sight, so the view opens where the camera turns)
    if (this.footprintPlan) for (const g of this.config.glances || []) if (g.clearM) { const o = this.proj.toLocal(g.lat, g.lon), D = this.route.dist; let last = -1e9; D.forEach((d, i) => { if (d < g.fromM || d > g.toM || d - last < 12) return; last = d; const q = this.proj.toLocal(this.route.lat[i], this.route.lon[i]), dx = o.x - q.x, dz = o.z - q.z, l = Math.hypot(dx, dz) || 1; for (let t = 12; t < Math.min(g.clearM, l); t += 12) this.footprintPlan.clearings.push({ x: q.x + dx * t / l, z: q.z + dz * t / l, r: 10 + t * .06 }); }); }
    if (this.footprintPlan) for (const v of this.config.viewLanes || []) if (v.lat != null) { const q = this.proj.toLocal(v.lat, v.lon); this.footprintPlan.clearings.push({ x: q.x, z: q.z, r: v.widthM || 13 }); } else this.route.dist.forEach((d, i) => { if (d < v.fromM || d > v.toM) return; const q = this.proj.toLocal(this.route.lat[i], this.route.lon[i]); this.footprintPlan.clearings.push({ x: q.x, z: q.z, r: v.widthM || 13 }); });
    if (this.footprintPlan && this._routePlace.length) {
      const cut = this._routePlace.filter((q) => q.clearM);
      this.footprintPlan.buildings = this.footprintPlan.buildings.filter((b) => !cut.some((q) => Math.hypot(b.x - q.x, b.z - q.z) < q.clearM + b.r * .5));
      for (const q of this._routePlace) this.footprintPlan.clearings.push({ x: q.x, z: q.z, r: q.clearM || 4 });
    }
    if (this.footprintPlan && this.config.braids) this.footprintPlan.clearings.push(...braidClearings(planBraids(this.config.braids, (la, lo) => this.proj.toLocal(la, lo), 12)));      // [denali treatment] (no trees on a river's gravel)
    // [italy, 15 Dec] places.trimM (an old town's lanes): the crowd stands anywhere outside the walls themselves — the trees' clearings
    // are circles round each house, and a palace's circle covers the square in front of it
    if (this.footprintPlan && this.config.places.trimM) {
      const G = 24, grid = new Map(), walls = this.footprintPlan.buildings.map((b) => ({ x: b.x, z: b.z, r: b.r, pts: b.pts }));
      for (const q of this._routePlace) if (q.boxM) walls.push({ x: q.x, z: q.z, r: Math.hypot(...q.boxM) / 2, pts: boxPts(q.x, q.z, q.rot || 0, q.boxM[0], q.boxM[1]) });
      for (const b of walls) for (let i = Math.floor((b.x - b.r - 1) / G); i <= Math.floor((b.x + b.r + 1) / G); i++) for (let j = Math.floor((b.z - b.r - 1) / G); j <= Math.floor((b.z + b.r + 1) / G); j++) { const k = `${i},${j}`; if (!grid.has(k)) grid.set(k, []); grid.get(k).push(b.pts); }
      const inPts = (x, z, p) => { let r = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) { const a = p[i], c = p[j]; if ((a[1] > z) !== (c[1] > z) && x < (c[0] - a[0]) * (z - a[1]) / (c[1] - a[1]) + a[0]) r = !r; } return r; };
      this.landscape.canStand = (x, z) => { const c = grid.get(`${Math.floor(x / G)},${Math.floor(z / G)}`); if (!c) return true; for (const p of c) for (const [dx, dz] of [[.45, 0], [-.45, 0], [0, .45], [0, -.45]]) if (inPts(x + dx, z + dz, p)) return false; return true; };
    }
    // [km18 realism, 13 Dec] roadStub: { lengthM } — the real road goes on past a one-way stage's end (KM 18's road on to Dagua):
    // a stretch of the same road straight on along the last heading, its corridor cleared of map buildings and planting
    this._stub = null;
    const stub = this.config.roadStub, endS = this.route.turnS, rid = (this.config.placesFile || this.config.terrainGridFile || '').split('/').pop();
    // [route polish 4, 17 Dec] a country route's road goes on past its end by itself where the real one does (toolbox/roadside/road-on.js; world.js draws it with the road's own materials)
    if (stub && endS && (stub.lengthM ?? 80) < 10 && countryKey(this.config) && !roadReallyEnds(rid)) this.roadOn = planRoadOn(this.landscape, this.route, routeIndex);
    if (this.roadOn) {
      const P = this.roadOn.filter((_, i) => i % 2 === 0), prev = this.landscape.canPlant, near = makeClearings(P.map((p) => ({ x: p.x, z: p.z, r: 7.5 })));
      if (this.footprintPlan) this.footprintPlan.buildings = this.footprintPlan.buildings.filter((b) => !P.some((p) => Math.hypot(b.x - p.x, b.z - p.z) < 6 + b.r));
      this.landscape.canPlant = (x, z) => !near.at(x, z) && (!prev || prev(x, z));
    } else if (stub && endS) {
      const L = stub.lengthM ?? 80, f0 = roadFrame(this.route, routeIndex, endS - .5), f1 = roadFrame(this.route, routeIndex, endS - 12);
      const dx = f0.position.x - f1.position.x, dz = f0.position.z - f1.position.z, dl = Math.hypot(dx, dz) || 1;
      const g = (f0.position.y - f1.position.y) / dl;
      this._stub = { x: f0.position.x, z: f0.position.z, y: f0.position.y + (stub.liftM ?? .14), fx: dx / dl, fz: dz / dl, g, L };   // (liftM: the drawn road's own lift over its centre line)
      // [italy] roadStub.path [[lat, lon], …]: the road past the end as the map has it, where it bends; markings 'it': white only
      this._stub.white = stub.markings === 'it';
      if (stub.path?.length) {
        const V = [{ x: this._stub.x, z: this._stub.z }, ...stub.path.map(([la, lo]) => this.proj.toLocal(la, lo))], P = [];
        for (let i = 0; i + 1 < V.length; i++) { const a = V[i], b = V[i + 1], n = Math.max(1, Math.round(Math.hypot(b.x - a.x, b.z - a.z) / 3)); for (let k = 0; k < n; k++) P.push({ x: a.x + (b.x - a.x) * k / n, z: a.z + (b.z - a.z) * k / n }); }
        P.push(V[V.length - 1]);
        for (let t = 0; t < 14; t++) for (let i = 1; i + 1 < P.length; i++) { P[i].x = (P[i - 1].x + P[i].x * 2 + P[i + 1].x) / 4; P[i].z = (P[i - 1].z + P[i].z * 2 + P[i + 1].z) / 4; }
        this._stub.path = P;
      }
      const pts = this._stub.path ? this._stub.path.filter((_, i) => i % 2 === 0) : []; if (!this._stub.path) for (let d = 0; d <= L; d += 6) pts.push({ x: this._stub.x + this._stub.fx * d, z: this._stub.z + this._stub.fz * d });
      if (this.footprintPlan) {
        this.footprintPlan.buildings = this.footprintPlan.buildings.filter((b) => !pts.some((p) => Math.hypot(b.x - p.x, b.z - p.z) < 6 + b.r * .6));
        for (const p of pts) this.footprintPlan.clearings.push({ x: p.x, z: p.z, r: 7 });
      }
    }
    if (this._stub) this._buildStub();
    // [km18 open items, 13 Dec] finishView.clear: { fromDeg, toDeg, rM, dipDeg } — (owner: the view left from the top, toward the
    // coast side) the map buildings and planting that would stand in the stopped rider's view: a cone from fromDeg to toDeg
    // left of the last heading (right with side 'right'), out to rM; a building or a tree goes only where it would reach
    // over a sight line dipping dipDeg from the lifted camera (the ground falls away; the low roofs further down stay)
    const fvc = this.config.finishView?.clear;
    if (fvc && endS && this.footprintPlan) {
      const f = roadFrame(this.route, routeIndex, endS - .5), fx = f.position.x, fz = f.position.z;
      const fb = roadFrame(this.route, routeIndex, endS - 12), a0 = Math.atan2(-(fz - fb.position.z), fx - fb.position.x);
      const sg = this.config.finishView.side === 'right' ? -1 : 1, eye = f.position.y + 4.5, dip = Math.tan((fvc.dipDeg ?? 2) * Math.PI / 180), R = fvc.rM ?? 160;
      const angOf = (x, z) => { let d = (Math.atan2(-(z - fz), x - fx) - a0) * sg; return Math.atan2(Math.sin(d), Math.cos(d)) * 180 / Math.PI; };
      const inCone = (x, z) => {
        const r = Math.hypot(x - fx, z - fz); if (r > R || r < 3) return 0;
        const d = angOf(x, z);
        return d >= fvc.fromDeg && d <= fvc.toDeg ? r : 0;
      };
      // (buildM, nearDeg: [from, to] — every building that near, in the camera's whole frame round its glide, goes)
      const BM = fvc.buildM ?? 0, ND = fvc.nearDeg || [fvc.fromDeg, fvc.toDeg];
      const nearCut = (b) => { const r = Math.hypot(b.x - fx, b.z - fz); if (r > BM + b.r) return false; const d = angOf(b.x, b.z); return d >= ND[0] && d <= ND[1]; };
      const before = this.footprintPlan.buildings.length;
      this.footprintPlan.buildings = this.footprintPlan.buildings.filter((b) => { if (BM && nearCut(b)) return false; const r = inCone(b.x, b.z); return !r || this.heightAt(b.x, b.z) + (b.height || (b.levels || 2) * 3) < eye - r * dip; });
      let n = 0;
      // (pastureM: out to there the slope below is open pasture whatever its height — (owner: "see the valley below", the
      //  photo from the top: fields falling away, a few clumps and hedges); a hash leaves one cell in seven to its trees)
      const PM = fvc.pastureM ?? 0, keep = fvc.keep ?? .14;
      for (let r = 6; r <= Math.max(R, PM); ) {
        const dr = Math.max(8, r * .06), da = dr * .9 / r * 180 / Math.PI;
        for (let d = fvc.fromDeg - 4; d <= fvc.toDeg + 4; d += da) {
          const a = a0 + sg * d * Math.PI / 180, x = fx + Math.cos(a) * r, z = fz - Math.sin(a) * r;
          const h = Math.sin(x * 12.9898 + z * 78.233) * 43758.5453, rnd = h - Math.floor(h);
          if ((r <= PM && rnd > keep) || (r <= R && this.heightAt(x, z) + 12 > eye - r * dip)) { this.footprintPlan.clearings.push({ x, z, r: dr * .8 }); n++; }
        }
        r += dr;
      }
      this.finishClear = { buildings: before - this.footprintPlan.buildings.length, clearings: n };   // (for the checks)
    }
    if (this.footprintPlan) {
      const yards = makeClearings(this.footprintPlan.clearings);
      const prev = this.landscape.canPlant;
      this.landscape.canPlant = (x, z) => !yards.at(x, z) && (!prev || prev(x, z));
    }
    if (this.forestLayout) {
      this.settlementPlan = planSettlement(this.config, this.route, routeIndex, this.landscape, this.footprintPlan?.buildings);
      // built sites (lodges, visitor centres, parking) are cleared of trees too
      const sites = (this.landscape.sites || []).map((t) => ({ x: t.x, z: t.z, r: Math.hypot(t.hw, t.hl) + 6 }));
      const yards = this.footprintPlan?.clearings || [];
      const clearings = sites.length || yards.length ? makeClearings([...this.settlementPlan.clearings.items, ...sites, ...yards]) : this.settlementPlan.clearings;
      this.forest = new ForestPlanner(this.config, this.landscape, routeIndex, (x, z) => this.heightAt(x, z), clearings, this.route);
      this.canopyUniform = { value: new THREE.Vector4(0, 160, this.config.vegetation.canopyM ?? 16, 1) };
      this._setCanopyStart();
      this.forestTiles = new Map(); this.forestQueue = [];
    }
    this.vista = vistaConfig(this.config);   // vista kit (js/world/toolbox/atmosphere/vista.js): distance detail, haze, clouds
    // [route-perf] no discard in the ground's shader where nothing needs one (no subway holes, no real far horizon to
    // fade into): a discarding shader keeps the GPU from skipping hidden ground (surfaces.js opts.noCut)
    const noCut = !this.config.subway && this.config.realHorizon === false;
    // [osn-v2e] scene `fields` (a city's landscape.fieldRaster): the fields' crops and rows in the ground's shader
    const fr = this.landscape.fieldRaster?.(), fields = fr && (() => {
      const tex = new THREE.DataTexture(fr.data, fr.w, fr.h, THREE.RGBAFormat);
      tex.magFilter = tex.minFilter = THREE.NearestFilter; tex.generateMipmaps = false; tex.needsUpdate = true;
      this._fieldTex = tex;   // (freed in dispose())
      return { tex, box: [fr.x0, fr.z0, fr.cell] };
    })();
    this.groundMaterial = makeGroundMaterial(this.config.palette, this.config, this.farUniform, this.canopyUniform, this.uniforms, this.vista, this._vkAttr(), { ...(this.config.rocks ? { rocks: this.rockUniforms = rockUniforms(this.config.rocks, this.qualityKey === 'low') } : {}), noCut, ...(fields ? { fields } : {}), ...(this.config.vineTerraces && !this.config.engine2 ? { vines: this._vines = vineSlopes(this.config.vineTerraces, (la, lo) => this.proj.toLocal(la, lo)) } : {}) , ...(this.config.landPaint && !this.config.engine2 ? { paint: paintSlopes(this._paint = landPaint(this.config.landPaint, (la, lo) => this.proj.toLocal(la, lo))) } : {}) });
    if (countryKey(this.config)) this.groundMaterial.userData.shadeLift = .85;   // ([route polish, 18 Dec] baked-light.js)
    this._makeOcean();
    if (due()) yield;
    this._makeClouds();
    this._makeShadows();
    this._makeRoadside();
    const assets = loadSceneryAssets(this.config.assets, { uniforms: this.uniforms, extraPaths: this.config.extraAssets });
    const failed = (err) => { this.stats.loading = 0; this.stats.errors++; this.lastError = String(err?.stack || err).slice(0, 600); opts.onError?.(err); };   // (lastError: [visual review] what broke, for the tools)
    if (!opts.deferred) {
      // (straight through, as drain() would, but settling any wait the build yields: [osnabrueck] a city's scene kits)
      this.ready = assets.then(async (kit) => {
        if (this.disposed) { kit.dispose(); return; }
        const job = this._kitJob(kit);
        for (let r = runSlice(job, Infinity); !r.done; r = runSlice(job, Infinity)) if (r.wait) await r.wait;
      }).catch(failed);
      return;
    }
    this._assets = { assets, failed };   // [F30] deferred: the caller runs kitJob() next (after the road, as the world did)
  }

  /** [F30] Deferred build, second half: wait for the kit's assets, then build with them (the city too) a slice at a time. */
  *kitJob() {
    const { assets, failed } = this._assets;
    let kit = null, error = null;
    yield { wait: assets.then((k) => { kit = k; }, (err) => { error = err; }) };
    try {
      if (error) throw error;
      if (this.disposed) { kit.dispose(); return; }
      yield* this._kitJob(kit, true);
    } catch (err) { failed(err); } finally { this._built(); }
  }

  /** [F30] What is built with the kit's assets (as a job; `sliced`: the city too, in slices). */
  *_kitJob(kit, sliced = false) {
    this.kit = kit;
    for (const pack of scenePacks(this.config)) this._addPack(kit, pack);   // regional packs (toolbox/packs)
    if (this.settlementPlan) this.settlement = new Settlement(this.group, this.settlementPlan, kit, this.uniforms, this.config);
    // [ascenso polish, 12 Dec] a route scene's own Blender kits ("kits"; a city loads its own): loaded here, then the hero
    // houses take the place of the map's buildings that front the road (heroFronts), and "place" sets models by distance
    let heroPlace = [];
    if (this.config.kits?.length && !this.city) {
      let kits = null;
      yield { wait: import('./toolbox/city/kit-loader.js').then(({ loadKits }) => loadKits(this.config.kits)).then((k) => { kits = k; }, () => {}) };
      this.routeKits = kits;
      if (kits && this.footprintPlan && this.config.heroFronts) {
        const hf = planHeroFronts(this.footprintPlan.buildings, this.route, this.index, this.config.heroFronts, this.config.andenes?.widthM ?? 1.8);
        if (this.config.oldTown) hf.place = hf.place.filter((h) => !this.config.oldTown.stretches.some((z) => h.s > z.fromM - 5 && h.s < z.toM + 5));   // [colombia finish] (an old street brings its own)
        this.footprintPlan = { ...this.footprintPlan, buildings: hf.keep, heroes: hf.place };
        heroPlace = hf.place;
      }
    }
    // [route polish 4, 17 Dec] country routes: the regions' own houses in the place of the map's buildings nearest the road (toolbox/roadside/front-row.js)
    let frontPlace = [], homePlace = [];
    // [tokyo marquee, 19 Dec 2026] "cityBlocks": a modern city, every building from its own outline on the map (toolbox/city/city-blocks.js), in place of the front row, the building kit and the far city's boxes
    // [apostles treatment, 23 Dec 2026] white water thrown up by sea stacks and blowholes (toolbox/effects/swell-bursts.js)
    if (this.config.fanSmoke && this.landscape.frameAt) yield { wait: import('./toolbox/effects/fan-smoke.js').then((x) => (this._ownFx ||= []).push(new x.FanSmoke(this.group, this.config.fanSmoke, { frameAt: (s) => this.landscape.frameAt(s), heightAt: (a, b) => this.surfaceH?.(a, b) ?? this.landscape.heightAt(a, b), low: this.qualityKey === 'low' }))) };   // [flanders treatment, 24 Dec 2026] smoke from fans' torches
    if (this.config.roadDust?.length && this.landscape.frameAt) yield { wait: import('./toolbox/effects/road-dust.js').then((x) => (this._ownFx ||= []).push(new x.RoadDust(this.group, this.config.roadDust, { frameAt: (s) => this.landscape.frameAt(s), end: this.route.turnS || this.route.dist.at(-1), ride: () => rideSpot.ride, low: this.qualityKey === 'low' }))) };   // [roubaix treatment, 25 Dec 2026] dust over the stones
    if (this.config.bowlCrowd) yield { wait: import('./toolbox/life/bowl-crowd.js').then((x) => (this.config.bowlCrowd.more ? x.bowlCrowds : x.bowlCrowd)(this.group, this.config.bowlCrowd, { lamps: () => this.lampsNow * (1 - (this._dark || 0)), toLocal: (la, lo) => this.proj.toLocal(la, lo), low: this.qualityKey === 'low', ride: () => rideSpot.ride })).then((c) => (this._ownFx ||= []).push(c)).catch((e) => console.warn(`bowl crowd: ${e.message}`)) };   // [roubaix treatment, 25 Dec 2026] a packed stadium
    if (this.config.terraceDance) yield { wait: import('./toolbox/life/terrace-dance.js').then((x) => x.terraceDance(this.group, this.config.terraceDance, { toLocal: (la, lo) => this.proj.toLocal(la, lo), low: this.qualityKey === 'low' })).then((c) => (this._ownFx ||= []).push(c)).catch((e) => console.warn(`terrace dance: ${e.message}`)) };   // [vallesagrado treatment, 26 Dec 2026] a festival on a hillside
    if (this.config.snowPlume && this.landscape.frameAt) yield { wait: import('./toolbox/effects/snow-plume.js').then((x) => (this._ownFx ||= []).push(new x.SnowPlume(this.group, this.config.snowPlume, { frameAt: (s) => this.landscape.frameAt(s), heightAt: (a, b) => this.surfaceH?.(a, b) ?? this.landscape.heightAt(a, b), low: this.qualityKey === 'low' }))) };   // [glockner treatment, 24 Dec 2026] snow thrown by a snow blower
    // [hunza treatment, 24 Dec 2026] a village street and what stands beside a country road, in one draw
    // [skaneateles treatment, 24 Dec 2026] a village's pavements on a country road (without city blocks): what stands there stands on them
    if (this.config.avenue && !this.config.cityBlocks && this.landscape.frameAt) yield { wait: import('./toolbox/roadside/avenue.js').then((x) => { this.avenue = new x.Avenue(this.group, this.landscape, this.route, this.index, this.config.avenue, { buildings: [], low: this.qualityKey === 'low' }); }) };
    // [gpx upload, 2 Jan 2027] everyday road types and structures for routes built from the map: a median with the other carriageway, a bike path's bollards and signs, a way passing over the road, a level crossing, wetland. Each off unless its field is in the scene; laid: what the engine keeps its land under
    for (const [key, load, cls] of [['median', () => import('./toolbox/roadside/median.js'), 'Median'], ['bikePath', () => import('./toolbox/roadside/bike-path.js'), 'BikePath'], ['underpasses', () => import('./toolbox/structures/underpass.js'), 'Underpasses'], ['levelCrossings', () => import('./toolbox/structures/level-crossing.js'), 'LevelCrossings'], ['wetland', () => import('./toolbox/landscape/wetland.js'), 'Wetland'], ['sideRoads', () => import('./toolbox/roadside/side-road.js'), 'SideRoads']]) {
      const cfg = this.config[key]; if (!cfg || (Array.isArray(cfg) && !cfg.length) || !this.landscape.frameAt) continue;
      yield { wait: load().then((x) => { const R = new x[cls](this.group, cfg, { frameAt: (s) => this.landscape.frameAt(s), heightAt: (a, b) => this.landscape.heightAt(a, b), low: this.qualityKey === 'low' }); (this.everyday ||= []).push(R); if (R.laid) this.laidGround = [...(this.laidGround || []), ...R.laid]; }).catch((e) => console.warn(`${key}: ${e.message}`)) };
    }
    if (this.config.roadKit && this.landscape.frameAt) yield { wait: import('./toolbox/roadside/road-kit.js').then(async (x) => { this.streetKit = await x.roadKit(this.group, this.config.roadKit, { frameAt: (s) => this.landscape.frameAt(s), heightAt: (a, b) => this.avenue?.groundAt(a, b) ?? this.landscape.heightAt(a, b), toLocal: (la, lo) => this.proj.toLocal(la, lo), land: () => { const L = this.drawnLand, A = this.avenue; return !A || !L ? L : { has: (x, z) => A.groundAt(x, z) != null || L.has?.(x, z), linAt: (x, z) => A.groundAt(x, z) ?? L.linAt?.(x, z) }; }, low: this.qualityKey === 'low' }); }) };
    // [lofoten treatment, 24 Dec 2026] orcas along the shore; skiers' headlamps on a slope
    if (this.config.seaPods && this.landscape.frameAt) yield { wait: import('./toolbox/life/sea-pod.js').then((x) => (this._ownFx ||= []).push(new x.SeaPods(this.group, this.config.seaPods, { frameAt: (s) => this.landscape.frameAt(s), heightAt: (a, b) => this.landscape.heightAt(a, b), where: (c) => { const h = this.index.nearest(c.x, c.z, 60); return h ? this.route.dist[h.i] : null; }, low: this.qualityKey === 'low' }))) };
    // [skaneateles treatment, 24 Dec 2026] fireworks from rafts on a country road (without city blocks)
    if (this.config.fireworks?.from && !this.config.cityBlocks) yield { wait: import('./toolbox/effects/fireworks.js').then((x) => { this.fireworks = new x.Fireworks(this.group, [], { low: this.qualityKey === 'low', seconds: this.config.fireworks.seconds }); this.fireworks.risesFrom(this.config.fireworks.from.map(([la, lo, y]) => ({ ...this.proj.toLocal(la, lo), y })), this.config.fireworks); }) };
    // … fires round a lake's shore
    if (this.config.shoreFires?.points?.length) yield { wait: import('./toolbox/effects/shore-fires.js').then((x) => { const end = this.route.turnS || Infinity; (this._ownFx ||= []).push(new x.ShoreFires(this.group, this.config.shoreFires, { toLocal: (la, lo) => this.proj.toLocal(la, lo), metre: (p) => { const h = this.index.nearest(p.x, p.z, 160); return h ? Math.min(end, this.route.dist[h.i]) : null; }, low: this.qualityKey === 'low' })); }) };
    if (this.config.hillHomes || this.config.ringLights) { const o = { toLocal: (la, lo) => this.proj.toLocal(la, lo), heightAt: (x, z) => this.landscape.heightAt(x, z), metre: (c) => { const h = this.index.nearest(c.x, c.z, 60); return h ? this.route.dist[h.i] : null; }, low: this.qualityKey === 'low' }; yield { wait: Promise.all([this.config.hillHomes ? Promise.all([import('./toolbox/effects/hill-homes.js'), fetch(new URL(`../../${this.config.hillHomes.file}`, import.meta.url)).then((r) => r.json())]).then(([x, d]) => (this._ownFx ||= []).push(new x.HillHomes(this.group, this.config.hillHomes, d, o))).catch((e) => console.warn('homes on the hills:', e)) : null, this.config.ringLights ? import('./toolbox/effects/ring-lights.js').then((x) => (this._ownFx ||= []).push(new x.RingLights(this.group, this.config.ringLights, o))) : null]) }; }   // [kigali treatment]
    if (this.config.slopeLights && this.landscape.frameAt) yield { wait: import('./toolbox/effects/slope-lights.js').then((x) => (this._ownFx ||= []).push(new x.SlopeLights(this.group, this.config.slopeLights, { frameAt: (s) => this.landscape.frameAt(s), heightAt: (a, b) => (this.drawnLand?.has(a, b) ? this.drawnLand.linAt(a, b) : this.landscape.heightAt(a, b)), where: (c) => { const h = this.index.nearest(c.x, c.z, 60); return h ? this.route.dist[h.i] : null; }, low: this.qualityKey === 'low' }))) };
    if (this.config.balloons && this.landscape.frameAt) yield { wait: import('./toolbox/effects/balloons.js').then((x) => { this.balloons = new x.Balloons(this.group, this.config.balloons, { frameAt: (s) => this.landscape.frameAt(s), heightAt: (x2, z2) => this.landscape.heightAt(x2, z2), low: this.qualityKey === 'low' }); }) };      // [uyuni treatment]
    if (this.config.zipLine) yield { wait: import('./toolbox/effects/zip-line.js').then((x) => { this.zipLine = new x.ZipLines(this.group, this.config.zipLine, { toLocal: (la, lo) => this.proj.toLocal(la, lo), low: this.qualityKey === 'low' }); }) };      // [jebeljais treatment]
    if (this.config.hoists) yield { wait: import('./toolbox/effects/rope-hoist.js').then((x) => { this.hoists = new x.RopeHoists(this.group, this.config.hoists, { toLocal: (la, lo) => this.proj.toLocal(la, lo), low: this.qualityKey === 'low' }); }) };      // [meteora treatment]
    if (this.config.swellBursts?.length && this.landscape.frameAt) { let X = null; yield { wait: import('./toolbox/effects/swell-bursts.js').then((x) => { X = x; }) }; this.swellBursts = new X.SwellBursts(this.group, this.config.swellBursts, { frameAt: (s) => this.landscape.frameAt(s), heightAt: (x, z) => this.surfaceH?.(x, z) ?? this.heightAt(x, z), low: this.qualityKey === 'low' }); (this._ownFx ||= []).push(this.swellBursts); }
    const CB = !this.city && this.footprintPlan && this.config.cityBlocks;
    if (CB) {
      let m = null, data = null, SK = null, SL = null, kitData = null; yield { wait: Promise.all([import('./toolbox/city/city-blocks.js').then((x) => { m = x; }), import('./toolbox/city/street-light.js').then((x) => { SL = x; }), this.config.street ? import('./toolbox/city/tokyo-street.js').then(async (x) => { SK = x; kitData = await x.loadStreetKit(this.config.street.kit, this.config.street.kits); }).catch((e) => { SK = null; console.warn(`street kit: ${e.message}`); }) : null, CB.far ? fetch(new URL(`../../${CB.far.file}`, import.meta.url)).then((x) => x.json()).then((x) => { data = x; }, () => {}) : null]) };
      const toLocal = (la, lo) => this.proj.toLocal(la, lo), heightAt = (x, z) => this.heightAt(x, z), low = this.qualityKey === 'low';
      // [central park, 19 Dec 2026] named towers at their real places (toolbox/city/skyline.js), in place of the map's plain ones
      let sky = null; if (CB.skyline) { yield { wait: import('./toolbox/city/skyline.js').then((x) => x.loadSkyline(CB.skyline, { toLocal, heightAt, low, lit: .5 * (CB.dusk || 0) })).then((x) => { sky = x; }, (e) => console.warn(`skyline: ${e.message}`)) }; if (sky) { sky.add(this.group); this.skyline = sky; } }
      // [pittsburgh, 21 Dec 2026] landmarks and bridges from one baked file, drawn with the city's own walls (toolbox/city/baked-landmarks.js); the map's own buildings there go first, or their neighbours keep a blank wall towards them
      if (CB.downtown) { const q = toLocal(...CB.downtown.at); CB.downtown.xz = [q.x, q.z]; } if (CB.glassTree?.lat != null) { const t = CB.glassTree, q = toLocal(t.lat, t.lon); CB.glassTree = [q.x, heightAt(q.x, q.z), q.z, t.h]; }      // (the part of the city dressed as a downtown: city-blocks.js townlights)
      let BK = null; if (CB.baked) yield { wait: import('./toolbox/city/baked-landmarks.js').then((x) => x.loadBaked({ snow: CB.snow, glass: CB.glass, fine: CB.fine, ...CB.baked }, { toLocal })).then((x) => { BK = x; }, (e) => console.warn(`landmarks: ${e.message}`)) };
      // [chapmans treatment, 24 Dec 2026] fromM: the city begins there; the houses before it stay the country's own (homes, front row, building kit), laid aside until the city stands
      let country0 = null; if (CB.fromM != null) { const all = this.footprintPlan.buildings, ds = this.route.dist, own = (b) => { const h = this.index.nearest(b.x, b.z, 2500); return !!h && ds[h.i] >= CB.fromM; }; country0 = all.filter((b) => !own(b)); this.footprintPlan = { ...this.footprintPlan, buildings: all.filter(own) }; }
      let left = null; if (CB.leave) { let g = null; yield { wait: import('./toolbox/city/kinds-greece.js').then((x) => { g = x; }) }; const [own, rest] = g.leaveSmall(this.footprintPlan.buildings, CB.leave, (x, z) => { const n = this.index.nearest(x, z, 900); return n ? this.route.dist[n.i] : -1; }); left = rest; this.footprintPlan = { ...this.footprintPlan, buildings: own }; }      // [athens treatment, 24 Dec 2026] city and country on one route: the country's small houses stay with "homes"
      const plan = m.planCity(this.footprintPlan.buildings.filter((b) => !sky?.covers(b.x, b.z) && !BK?.covers(b.x, b.z) && !this.landscape.sheltered?.(b.x, b.z, 10)), this.index, this.config.oldTown ? { ...CB, fronts: this.config.oldTown.stretches } : CB.keepStreets ? { ...CB, streets: this.config.avenue?.streets } : CB, toLocal, this.route.dist);
      this.footprintPlan = { ...this.footprintPlan, buildings: plan.map((b) => ({ x: b.x, z: b.z, pts: b.pts, s: b.s, r: Math.max(...b.pts.map(([x, z]) => Math.hypot(x - b.x, z - b.z))), kind: 'commercial', levels: 0, height: b.H, name: b.name })) };
      // the avenue first: what stands beside the road stands on it, not on the ground 0.6 m under it
      if (this.config.avenue && this.landscape.frameAt) { let a = null; yield { wait: import('./toolbox/roadside/avenue.js').then((x) => { a = x; }) }; this.avenue = new a.Avenue(this.group, this.landscape, this.route, this.index, this.config.avenue.one ? { ...this.config.avenue, lampAt: this.config.street?.lamps, ...(this.config.engine2 ? {} : { centre: { stone: (this.config.road?.zones || []).filter((z) => z.centre === 0).map((z) => [z.fromM, z.toM]) } }) } : this.config.avenue, { buildings: this.footprintPlan.buildings, low }); }
      if (this.avenue && this.config.avenue.link) { let l = null; yield { wait: import('./toolbox/roadside/road-link.js').then((x) => { l = x; }) }; l.roadLink(this.avenue, (s) => this.landscape.frameAt(s), this.route.turnS || this.route.dist.at(-1), this.config.avenue, (x, z) => this.heightAt(x, z)); }      // [paris treatment]
      if (this.config.bankWalls && this.avenue) { let w = null; yield { wait: import('./toolbox/roadside/bank-walls.js').then((x) => { w = x; }) }; this.bankWalls = new w.BankWalls(this.group, this.config.bankWalls, { avenue: this.avenue, frameAt: (s) => this.landscape.frameAt(s), heightAt: (x, z) => this.landscape.heightAt(x, z), buildings: this.footprintPlan.buildings, end: this.route.turnS || this.route.dist.at(-1), low }); this.avenue.wallAt = (s, sd) => this.bankWalls.topAt(s, sd) != null; (this._ownFx ||= []).push(this.bankWalls); }      // [patios treatment]
      // [central park, 19 Dec 2026] a city park's own trees and paths (toolbox/landscape/park-grounds.js)
      if (this.config.parkGrounds) { let g = null, G = null; yield { wait: import('./toolbox/landscape/park-grounds.js').then(async (x) => { g = x; G = await x.loadGrounds(this.config.parkGrounds); }).catch((e) => { G = null; console.warn(`park grounds: ${e.message}`); }) }; if (G) { const o = { toLocal, heightAt, index: this.index, low, avenue: this.avenue }; this._grounds = { g, G, o }; if (G.edge) this.parkEdge = new g.ParkEdge(this.group, G, this.config.parkGrounds, { ...o, buildings: this.footprintPlan.buildings }); this.parkPaths = new g.ParkPaths(this.group, G, this.config.parkGrounds, o); this._parkTiles = G.treeTiles(o); this._plantPark(); } }
      const floorAt = (x, z) => this.avenue?.groundAt(x, z) ?? heightAt(x, z), crowded = (s) => (this.config.raceDay?.crowd || []).some((c) => (c.perM ?? .3) >= .2 && s > c.fromM - 4 && s < c.toM + 4);
      // [tokyo, second pass] the street's own light (toolbox/city/street-light.js): shop fronts, signs, lamps
      if (CB.live && this.config.engine2) CB.duskU = this.duskU = { value: CB.dusk || 0 };      // [paris treatment, 23 Dec 2026] lamps that come on during the ride (toolbox/city/live-light.js); the older look keeps its own hour
      let light = null; if (CB.dusk && CB.streetLight !== 0 && (!CB.live || this.duskU)) { let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity; for (let i = 0; i < this.index.xs.length; i++) { x0 = Math.min(x0, this.index.xs[i]); x1 = Math.max(x1, this.index.xs[i]); z0 = Math.min(z0, this.index.zs[i]); z1 = Math.max(z1, this.index.zs[i]); } light = new SL.StreetLight({ x0: x0 - 90, z0: z0 - 90, x1: x1 + 90, z1: z1 + 90 }, { cellM: CB.lightCellM ? CB.lightCellM * (low ? 1.4 : 1) : low ? 3.5 : 2.5, k: CB.streetLight ?? 1, ...(CB.lightHighM ? { y0: CB.lightHighM[0], highM: CB.lightHighM[1] } : {}), fx: !!(this.config.greatTrees || this.config.fireworks) }); if (CB.mirror) light.mirror = CB.mirror; if (CB.roof) light.roof(CB.roof.map((q) => ({ ...q, path: q.path.map(([la, lo, y]) => { const p = toLocal(la, lo); return [p.x, p.z, y]; }) }))); }
      let extra = null; if (CB.landmarks) { let lm = null; yield { wait: import('./toolbox/city/tokyo-landmarks.js').then((x) => { lm = x; }) }; extra = (chunk, K) => lm.build(chunk, K, { toLocal, heightAt: floorAt, low, light, list: CB.landmarks.map((q) => q.kind === 'arches' ? { ...q, spots: (this._routePlace || []).filter((b) => b.asset === 'jp_koka').map((b) => ({ x: b.x, z: b.z, y: b.yAbs ?? 0, fx: Math.cos((b.rot || 0) * Math.PI / 180), fz: -Math.sin((b.rot || 0) * Math.PI / 180) })) } : q.kind === 'stands' ? { ...q, look: this.config.streetPeople?.look, spots: (this._routePlace || []).filter((b) => b.asset === 'cp_stand').map((b) => ({ x: b.x, z: b.z, rot: b.rot || 0 })) } : q.kind === 'boaters' ? { ...q, look: this.config.streetPeople?.look, boats: (this._routePlace || []).filter((b) => b.asset === 'jp_boto').map((b) => ({ x: b.x, z: b.z, y: b.yAbs ?? 0, rot: b.rot || 0 })) } : q), avenue: this.avenue, frameAt: (s) => this.landscape.frameAt(s), crowdAt: crowded }); }
      if (BK) { const own = extra; extra = (chunk, K) => { own?.(chunk, K); BK.add(chunk, K, { heightAt, ...(CB.fine ? { floorAt } : {}), low, near: (x, z) => this.index.nearest(x, z, 4000)?.d ?? 1e9 }); }; }
      this.cityBlocks = new m.CityBlocks(this.group, plan, { heightAt: floorAt, cfg: CB, low, extra, light, rooms: m.roomSheet(low, this.renderer), far: data && m.farBlocks(data, CB.far, toLocal, heightAt, { step: low ? 3 : 1, sights: plan.sights }) });
      // [pittsburgh showcase, 22 Dec 2026] the lit city mirrored in its rivers (toolbox/city/river-lights.js)
      if (CB.riverLights && this.lakeMaterial) { let r = null; yield { wait: import('./toolbox/city/river-lights.js').then((x) => { r = x; }) }; this.riverMap = r.riverLights(this.lakeMaterial, { plan, baked: BK, level: CB.riverLights.level, toLocal, cfg: CB.riverLights }); if (CB.riverLights.day) r.followEvening(this.lakeMaterial, CB.riverLights, () => this.duskU?.value); }
      // [tokyo's park] old cherries over the road and the water, and their petals (toolbox/vegetation/sakura-grove.js)
      if (this.config.sakura && this.avenue) {
        let g = null, G = null; yield { wait: import('./toolbox/vegetation/sakura-grove.js').then(async (x) => { g = x; G = await x.loadGrove(); }).catch((e) => { G = null; console.warn(`cherry grove: ${e.message}`); }) };
        if (G) { const q = this.config.sakura; this._groveAt = g.planGrove(q, { route: this.route, index: this.index, groundAt: floorAt, buildings: this.footprintPlan.buildings, shores: this.avenue.shores }); this.grove = new g.SakuraGrove(this.group, G, this._groveAt, { low, uplight: q.uplight ?? .6, bands: q.bands }); this.petalFall = new g.PetalFall(this.group, q, { frameAt: (s) => this.landscape.frameAt(s), groundAt: floorAt, heightAt, low }); if (light) for (const t of this._groveAt) light.spot(t.x, t.z, 7.5, '#ffd2b8', .5 * (q.uplight ?? .6)); }
      }
      if (SK && this.avenue) {
        const trees = this.config.treeRows?.length ? Object.values(planTreeRows(this.config.treeRows, this.route, this.index, floorAt, this.footprintPlan.buildings, { avenue: this.config.avenue, toLocal: (la, lo) => this.proj.toLocal(la, lo) })).flat() : [], clear = [...(this._groveAt || []).map((t) => ({ x: t.x, z: t.z, r: .7 })), ...trees.map((t) => ({ x: t.x, z: t.z, r: .7 })), ...(this._routePlace || []).map((q) => ({ x: q.x, z: q.z, r: q.clearM ? 3 : .8 }))];
        const list = SK.planStreet(this.config.street, { A: this.avenue, frameAt: (s) => this.landscape.frameAt(s), buildings: this.footprintPlan.buildings.map((b, i) => ({ ...b, near: plan[i].near, y: plan[i].y })), clear, crowd: crowded, low });
        // [pittsburgh, second polish] where a side street leaves nothing stands but its own things (toolbox/roadside/side-streets.js)
        const SS = this.avenue.side; if (SS) { for (let i = list.length - 1; i >= 0; i--) { const q = list[i]; if (q.foot !== false && !q.keep && !/^(hill|cl_|cm_|cv_|ch_|hc_|sis_|smi_|track|stack|gantry|loco|hopper|boxcar)/.test(q.asset) && SS.covers(q.x, q.z, .9)) list.splice(i, 1); } { const G = new Map(), k = (x, z) => `${Math.floor(x / 40)},${Math.floor(z / 40)}`; for (const b of this.footprintPlan.buildings) for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) { const c = k(b.x + i * 40, b.z + j * 40); (G.get(c) || G.set(c, []).get(c)).push(b); } const walled = (x, z) => (G.get(k(x, z)) || []).some((b) => { let c = false; const P = b.pts; for (let i = 0, j = P.length - 1; i < P.length; j = i++) if ((P[i][1] > z) !== (P[j][1] > z) && x < (P[j][0] - P[i][0]) * (z - P[i][1]) / (P[j][1] - P[i][1]) + P[i][0]) c = !c; return c; }); list.push(...SS.things.filter((q) => kitData.get(q.asset) && !walled(q.x, q.z))); } const M = list.filter((q) => q.asset === 'sig_mast'); for (let i = list.length - 1; i >= 0; i--) { const q = list[i]; if (!q.keep && !/^(ov_|light|gate-)/.test(q.asset) && M.some((m) => Math.abs(m.x - q.x) < 2.3 && Math.abs(m.z - q.z) < 2.3)) list.splice(i, 1); } }      // (nor inside a signal's mast)
        if (this._grounds) { const { g, G, o } = this._grounds; list.push(...g.planGrounds(G, o), ...(this.parkEdge?.cars || []).filter((q) => !q.moves)); if (this.config.parkGrounds.leaves !== false) this.leafCarpet = new g.LeafCarpet(this.group, [...Object.values(G.treeTiles(o)).flat(), ...trees], this.config.parkGrounds, o); this._grounds = null; }
        if (this.config.street.escort) { this._moto = { asset: 'motobike', x: 0, y: -50, z: 0, rot: 0, paint: '#f4f5f4' }; if (!this.parkEdge) list.push(this._moto); }
        this.streetKit = new SK.StreetKit(this.group, kitData, list, { low, sky: CB.sky, fade: this.config.street.nearK || !!this.config.street.fade, ...(this.config.street.near ? { near: this.config.street.near } : {}), ...(this.config.street.order ? { order: true } : {}), ...(this.config.street.skin ? { skin: this.config.street.skin === true ? {} : this.config.street.skin } : {}), ...(this.config.street.name ? { name: this.config.street.name } : {}) }); if (this.config.street.stone) yield { wait: import('./toolbox/materials/kit-stone.js').then((x) => x.stoneKit(this.streetKit.material, this.uniforms.uTime)) }; this.streetList = list; this._kitShape = (a) => kitData.get(a)?.geos[0]; if (this.parkEdge) this.trafficKit = new SK.StreetKit(this.group, kitData, [...this.parkEdge.moving, ...(this._moto ? [this._moto] : [])], { low, sky: CB.sky, name: 'Traffic' });   // (what moves has a batch of its own: a batch sends every thing's place again when one of them moves)
        if (light) for (const q of list) { if (q.asset === 'lamp') light.spot(q.x, q.z, 15, '#ffe0b0', .95); else if (q.asset === 'gaslamp') light.spot(q.x, q.z, 10, '#ffd49a', .95); else if (q.asset === 'jihans') light.spot(q.x, q.z, 6, '#dfeeff', .9); else if (q.asset === 'busstop' || q.asset === 'chika' || q.asset === 'koban') light.spot(q.x, q.z, 8, '#fff0d4', .9); else if (q.asset === 'chochins' || q.asset === 'izaka') light.spot(q.x, q.z, 6, '#ff8a50', .7); else if (q.asset === 'funsui') light.spot(q.x, q.z, 16, '#cfefff', .7); else if (q.asset === 'toro' || q.asset === 'mon') light.spot(q.x, q.z, 6, '#ffd08a', .5); }
      }
      // [london treatment, 23 Dec 2026] a bridge that opens as you come by (toolbox/city/drawbridge.js)
      if (SK && kitData && this.config.drawbridge) { let d = null; yield { wait: import('./toolbox/city/drawbridge.js').then((x) => { d = x; }) }; this.drawbridge = new d.Drawbridge(this.group, SK.StreetKit, kitData, this.config.drawbridge, { toLocal, low, sky: CB.sky, fade: !!this.config.street.fade, whereAt: (p) => { const h = this.index.nearest(p.x, p.z, 70); return h ? this.route.dist[h.i] : null; } }); }
      // [pittsburgh, 21 Dec 2026] what goes by itself beside the road: a train, towboats, an incline's cars, sledges (toolbox/city/street-movers.js)
      if (SK && kitData && this.config.street.movers?.length && this.landscape.frameAt) { let mv = null; yield { wait: import('./toolbox/city/street-movers.js').then((x) => { mv = x; }) }; this.movers = new mv.StreetMovers(this.group, SK.StreetKit, kitData, this.config.street.movers, { frameAt: (s) => this.landscape.frameAt(s), heightAt: floorAt, toLocal, low, sky: CB.sky, fade: !!this.config.street.fade, roadAt: (x, z) => this.avenue?.road(x, z) }); }
      // [pittsburgh, 21 Dec 2026] strings of lights the whole way (toolbox/city/festive.js, toolbox/atmosphere/festive-lights.js)
      if (this.config.festive && this.landscape.frameAt) {
        let P = null, L = null; yield { wait: Promise.all([import('./toolbox/city/festive.js').then((x) => { P = x; }), import('./toolbox/atmosphere/festive-lights.js').then((x) => { L = x; })]) }; const E = this.config.festive;
        const strings = P.planFestive({ ...E, trees: (E.trees || []).map((t) => { const q = toLocal(t.lat, t.lon); return { ...t, at: [q.x, t.y ?? heightAt(q.x, q.z), q.z] }; }) }, { plan, list: this.streetList || [], kit: kitData || {}, baked: BK, frameAt: (s) => this.landscape.frameAt(s), avenue: this.avenue, end: this.route.dist.at(-1), low });
        this.festive = new L.FestiveLights(this.group, strings, { low, k: E.k ?? 1 }); if (low && (this.config.engine2 || this.config.road?.one)) { this.festive.uniforms.uK.value *= 1.9; this.festive.uniforms.uSz.value = 5.4; }   // (a third of the bulbs, each a little bigger and brighter, or the trees stand dark on a phone)
        if (light && kitData?.glow) for (const q of this.streetList || []) { const g = kitData.glow[q.asset]; if (g) { light.spot(q.x, q.z, g[0], g[1], g[2]); if (this.avenue?.side) { const tall = /lamp/.test(q.asset) ? (q.asset === 'sidelamp' ? 6.4 : /furnace/.test(q.asset) ? 0 : 4.3) : /cone|greattree/.test(q.asset) ? 5 : /spruce|orb|star/.test(q.asset) ? 2.6 : /canopy/.test(q.asset) ? 7 : /^ov_/.test(q.asset) ? 5.6 : q.asset === 'sig_mast' ? 7.6 : /gate|arch/.test(q.asset) ? 6.4 : 0; if (tall) light.source(q.x, q.y + tall * (q.scale || 1), q.z, g[1], (/lamp/.test(q.asset) ? 1 : .55) * Math.min(1.2, g[2])); } } }
        if (light && this.avenue?.side) { for (const q of this.avenue.side.lights) light.source(q.x, q.y, q.z, q.color, q.p); for (const q of strings) if (q.star) light.source(...q.star, '#ffcf6a', .9); }
      }
      // [pittsburgh showcase, third polish, 23 Dec 2026] glows about great lamps, beams, lit steam (toolbox/atmosphere/city-haze.js)
      if (this.config.cityHaze) { let h = null; yield { wait: import('./toolbox/atmosphere/city-haze.js').then((x) => { h = x; }) }; this.cityHaze = new h.CityHaze(this.group, this.config.cityHaze, { low }); }
      // [pittsburgh showcase, second polish, 22 Dec 2026] the great tree and its moment, fireworks when a ride is finished, what crosses the sky (toolbox/city/great-tree.js, effects/fireworks.js, effects/sky-sleigh.js)
      if ((this.config.greatTrees || this.config.fireworks || this.config.skySleigh || this.config.flypast || this.config.eveningFlight) && this.landscape.frameAt) {
        if (this.config.eveningFlight) yield { wait: import('./toolbox/effects/evening-flight.js').then((x) => { this.eveningFlight = new x.EveningFlight(this.group, this.config.eveningFlight, { toLocal, low }); }) };      // [sydney treatment, 23 Dec 2026]
        let G = null, W = null, Y = null; if (this.config.flypast) yield { wait: import('./toolbox/effects/flypast.js').then((x) => { this.flypast = new x.Flypast(this.group, this.config.flypast, { frameAt: (s) => this.landscape.frameAt(s), low }); }) };
        yield { wait: Promise.all([this.config.greatTrees && import('./toolbox/city/great-tree.js').then((x) => { G = x; }), this.config.fireworks && import('./toolbox/effects/fireworks.js').then((x) => { W = x; }), this.config.skySleigh && import('./toolbox/effects/sky-sleigh.js').then((x) => { Y = x; })]) };
        const spot = (q) => { if (q.xz) return { x: q.xz[0], z: q.xz[1] }; const f = this.landscape.frameAt(q.atM), l = (q.side === 'left' ? -1 : 1) * (q.lat || 0); return { x: f.x - f.fz * l, z: f.z + f.fx * l }; };
        if (this.config.greatTrees) { const L = this.config.greatTrees.map((q) => { const p = spot(q); light?.spot(p.x, p.z, q.h * .85, '#ffd9a0', q.moment ? .3 : 1); return { ...q, ...p, y: floorAt(p.x, p.z) + (q.up || 0) }; }); this.greatTrees = new G.GreatTrees(this.group, L, { low, light }); }
        if (W) { const q = this.config.fireworks, p = spot(q); this.fireworks = new W.Fireworks(this.group, plan.filter((b) => b.H > 12 && Math.hypot(b.x - p.x, b.z - p.z) < (q.reachM || 220)).map((b) => ({ x: b.x, y: (b.y || 0) + b.H, z: b.z, pts: b.pts, r: Math.max(...b.pts.map(([x, z]) => Math.hypot(x - b.x, z - b.z))) })), { low, light, seconds: q.seconds }); }
        if (W && this.config.fireworks.from) this.fireworks.risesFrom(this.config.fireworks.from.map(([la, lo, y]) => ({ ...toLocal(la, lo), y })), { ...this.config.fireworks, more: this.config.fireworks.more?.map((q) => ({ ...q, places: q.from.map(([la, lo, y]) => ({ ...toLocal(la, lo), y })) })) });      // [sydney treatment] (off a bridge or from boats, in place of the roofs)
        if (Y) this.skySleigh = new Y.SkySleigh(this.group, this.config.skySleigh, { frameAt: (s) => this.landscape.frameAt(s), low });
      }
      if (this.config.street?.shadow && this.streetKit?.mesh) yield { wait: import('./toolbox/roadside/road-kit.js').then((x) => { if (this.streetKit?.mesh) x.farShadows(this.streetKit, this.config.street.shadow); }) };      // [kyoto treatment]
      if (this.config.fieldFireflies && this.landscape.frameAt) yield { wait: import('./toolbox/effects/field-fireflies.js').then((x) => { (this._glassOwn ||= []).push(new x.FieldFireflies(this.group, this.config.fieldFireflies, { frameAt: (s) => this.landscape.frameAt(s), heightAt, low })); }) };      // [kyoto treatment]
      if (this.config.waterLanterns && this.landscape.frameAt) yield { wait: import('./toolbox/effects/water-lanterns.js').then((x) => { (this._glassOwn ||= []).push(new x.WaterLanterns(this.group, this.config.waterLanterns, { frameAt: (s) => this.landscape.frameAt(s), heightAt, low })); }) };      // [hanoi treatment]
      // [pittsburgh showcase, 22 Dec 2026] a conservatory the road goes through (toolbox/structures/glasshouse.js), its lamps and domes lit after dark
      if (this.config.glasshouses?.length) {
        if (this.config.streetPeople?.smooth) setClimate(climateOf(this.config, 0));   // (its visitors are dressed as they are made: for the winter outside, boots and all)
        let g = null, M = null; yield { wait: Promise.all([import('./toolbox/structures/glasshouse.js').then((x) => { g = x; }), import('./toolbox/city/materials.js').then((x) => { M = x; })]) };
        const night = { value: CB.dusk || 0 }, own = (o) => { (this._glassOwn ||= []).push(o); return o; }, H = { route: this.route, index: this.index, landscape: this.landscape, D: { proj: this.proj }, group: this.group, uniforms: this.uniforms, night, own, qualityKey: this.qualityKey, light, kit: SK && kitData ? { K: kitData, StreetKit: SK.StreetKit, sky: CB.sky } : null };
        H.addGlows = (list, name) => { const geo = own(new THREE.PlaneGeometry(1, 1)), col = new Float32Array(list.length * 3), c = new THREE.Color(), im = new THREE.InstancedMesh(geo, H.glowMaterial ||= own(M.cityGlowMaterial(night)), list.length), m = new THREE.Matrix4(), q0 = new THREE.Quaternion(); list.forEach((e, i) => { im.setMatrixAt(i, m.compose(new THREE.Vector3(e.x, e.y, e.z), q0, new THREE.Vector3(e.size || 3, e.size || 3, e.size || 3))); c.set(e.color || '#ffe2b0').toArray(col, i * 3); if (light && (e.size || 3) < 5) light.spot(e.x, e.z, 9, e.color, .8); }); geo.setAttribute('aGlow', new THREE.InstancedBufferAttribute(col, 3)); im.computeBoundingSphere(); im.name = name; im.renderOrder = 5; this.group.add(im); return im; };
        this.glasshouses = yield* g.buildGlasshousesJob(H);
      }
      if (CB.live && light) { let l = null; yield { wait: import('./toolbox/city/live-light.js').then((x) => { l = x; }) }; l.feedLamps(light, { list: this.streetList, kit: kitData, placed: this._routePlace, frameAt: (s) => this.landscape.frameAt(s), end: this.route.turnS || this.route.dist.at(-1), fill: CB.roadFill, side: this.avenue?.side, spots: (CB.lightSpots || []).map((q) => { if (q.atM == null) return { ...q, ...toLocal(q.lat, q.lon) }; const f = this.landscape.frameAt(q.atM), l = (q.side === 'left' ? -1 : 1) * q.lat; return { ...q, x: f.x - f.fz * l, z: f.z + f.fx * l }; }), floorAt }); for (const k of [this.streetKit, this.movers?.kit, this.trafficKit, this.drawbridge?.kit]) l.liveKit(k?.material, this.duskU, CB.sparkle ? this.starU ||= { value: new THREE.Vector2() } : null, !!CB.dayGlass); if (CB.sparkle) this._stars = (this.streetKit?.items || []).filter((q) => q.asset === CB.sparkle.asset); }
      if (light && CB.mirror) { light.mirrorView = !!CB.mirror.view; light.mirrorSoft = !!CB.mirror.view?.soft; let w = null; yield { wait: import('./toolbox/city/wet-mirror.js').then((x) => { w = x; }) }; w.streetSources(light, CB.mirror, { list: this.streetList, kit: kitData, live: !!CB.live }); }      // [tokyo treatment]
      if (light) { if (CB.evenRoad) light.even(CB.evenRoad, (s) => this.landscape.frameAt(s)); light.ground(floorAt); this.streetLight = light.bake(); }
      if (country0) { this._townOwn = this.footprintPlan.buildings; this.footprintPlan = { ...this.footprintPlan, buildings: country0 }; }
      if (left) { this._cityOwn = this.footprintPlan.buildings; this.footprintPlan = { ...this.footprintPlan, buildings: [...this._cityOwn, ...left] }; }      // [athens treatment]
    }
    // [shared rocks, 19 Dec 2026] stones standing out of the steep ground beside the road (toolbox/landscape/crags.js)
    if (this.config.rocks && this.config.rocks.crags !== 0 && this.landscape.frameAt) {
      let m = null, K = null; yield { wait: import('./toolbox/landscape/crags.js').then(async (x) => { m = x; K = await x.loadRocks(); }).catch((e) => console.warn(`crags: ${e.message}`)) };
      if (K) { const list = m.planCrags(this.config.rocks, { end: this.route.dist?.at(-1) ?? 0, index: this.index, frameAt: (s) => this.landscape.frameAt(s), heightAt: (x, z) => this.heightAt(x, z), solid: [...(this.footprintPlan?.buildings || []).map((b) => ({ x: b.x, z: b.z, r: b.r || 8 })), ...(this._routePlace || []).map((q) => ({ x: q.x, z: q.z, r: Math.max(3, q.clearM || 0) }))], stretches: this.config.oldTown?.stretches || [], low: this.qualityKey === 'low' }); this.crags = new m.Crags(this.group, K, list, { cfg: this.config.rocks, palette: this.config.palette, low: this.qualityKey === 'low', uniforms: this.rockUniforms }); }
    }
    // [scenery, 20 Dec 2026] what grows past the verge, and the stones lying in it (toolbox/landscape/scrub.js)
    if (this.config.scrub && this.landscape.vegetationAt && this.index.nearest) {
      let m = null; yield { wait: import('./toolbox/landscape/scrub.js').then((x) => { m = x; }).catch((e) => console.warn(`scrub: ${e.message}`)) };
      if (m) {
        const C = 16, houses = new Map(), key = (i, j) => i * 100003 + j, streets = (this.config.oldTown?.stretches || []).map((q) => [q.fromM - 20, q.toM + 20]), dist = this.route.dist, L = this.landscape;
        for (const b of this.footprintPlan?.buildings || []) { const r = (b.r || 8) + 1.5; for (let i = Math.floor((b.x - r) / C); i <= (b.x + r) / C; i++) for (let j = Math.floor((b.z - r) / C); j <= (b.z + r) / C; j++) { const k = key(i, j); (houses.get(k) || houses.set(k, []).get(k)).push([b.x, b.z, r * r]); } }
        const blocked = (x, z) => { const q = houses.get(key(Math.floor(x / C), Math.floor(z / C))); if (q) for (const [a, b, r] of q) if ((a - x) ** 2 + (b - z) ** 2 < r) return true; if (streets.length) { const h = this.index.nearest(x, z, 60); if (h) { const s = dist[h.i]; for (const [a, b] of streets) if (s > a && s < b) return true; } } return false; }, wet = (x, z) => !!L.isWater?.(x, z, this.heightAt(x, z)) || !!L.pavedAt?.(x, z);
        this.scrub = new m.Scrub(this.group, this.config.scrub, { road: (x, z) => { const h = this.index.nearest(x, z, 34); return h ? h.d > 20 ? h.d : segDist(this.index, h.i, x, z) : 99; }, vegetationAt: (x, z) => L.vegetationAt(x, z), heightAt: (x, z) => this.heightAt(x, z), cover: (x, z) => this.forest?.cover(x, z) || 0, wet, blocked }, { quality: this.qualityKey, rock: this.config.rocks?.color || this.config.palette.cutRock || this.config.palette.rock, uTime: this.uniforms.uTime, msaa: !!(this.renderer?.bfMSAA ?? this.renderer?.getContextAttributes?.()?.antialias) || this.qualityKey === 'high' });
      }
    }
    // [finish pilot, 19 Dec 2026] an old street closed on both sides (scene "oldTown"): its houses in place of the map's nearest the road
    if (this.config.oldTown && this.footprintPlan && this.landscape.frameAt) {
      const O = this.config.oldTown; let m = null, K = null; yield { wait: import('./toolbox/city/old-town.js').then(async (x) => { m = x; K = await x.loadTown(O.kit); }).catch((e) => console.warn(`old town: ${e.message}`)) };
      if (K) { const plan = m.planOldTown(O, { frameAt: (s) => this.landscape.frameAt(s), index: this.index, dist: this.route.dist, K, solid: (this._routePlace || []).filter((q) => q.clearM >= 9 && !q.overRoad).map((q) => ({ x: q.x, z: q.z, r: Math.min(14, q.clearM * .6) })).concat((O.open || []).map(([la, lo, r]) => ({ ...this.proj.toLocal(la, lo), r }))) }); this.footprintPlan = { ...this.footprintPlan, buildings: this.footprintPlan.buildings.filter((b) => !plan.clear(b)) }; this.oldTown = new m.OldTown(this.group, K, plan, { cfg: O, low: this.qualityKey === 'low', sky: { top: this.config.lighting?.tune?.top, horizon: this.config.lighting?.tune?.horizon } }); this.oldTown.houseOf = (n) => K.get(n); }
    }
    // [building sets, 20 Dec 2026] a region's free-standing houses, sheds, yards and village pieces (scene "homes"; no route has it unless its scene says so)
    const cityOwn = this._cityOwn && new Set(this._cityOwn); if (cityOwn) this.footprintPlan = { ...this.footprintPlan, buildings: this.footprintPlan.buildings.filter((b) => !cityOwn.has(b)) };      // [athens treatment] (what the city has drawn is no plot for a home)
    if (this.config.homes && this.landscape.frameAt) {
      const C = this.config.homes; let m = null, K = null; yield { wait: import('./toolbox/city/homes.js').then(async (x) => { m = x; K = await x.loadHomes(C); }).catch((e) => console.warn(`homes: ${e.message}`)) };
      if (K) { const plan = m.planHomes(C, { frameAt: (s) => this.landscape.frameAt(s), index: this.index, dist: this.route.dist, heightAt: (x, z) => this.heightAt(x, z), buildings: this.footprintPlan?.buildings || [], config: this.config, solid: (this._routePlace || []).filter((q) => q.clearM >= 3).map((q) => ({ x: q.x, z: q.z, r: q.clearM * .7 })) }); if (this.footprintPlan) this.footprintPlan = { ...this.footprintPlan, buildings: plan.keep }; this.homes = m.makeHomes(this.group, K, plan, { cfg: C, low: this.qualityKey === 'low', sky: { top: this.config.lighting?.tune?.top, horizon: this.config.lighting?.tune?.horizon } }); homePlace = this.homePlace = plan.houses.map((h) => ({ x: h.x - h.fx * h.d / 2, z: h.z - h.fz * h.d / 2, s: h.s, r: Math.hypot(h.w, h.d) / 2, w: h.w, d: h.d, fx: h.fx, fz: h.fz })); }
    }
    if (cityOwn) this.footprintPlan = { ...this.footprintPlan, buildings: [...cityOwn] };      // (a small house that no home fits stays away)
    const country = this.city || (CB && CB.fromM == null) || !this.footprintPlan || !this.config.buildingKit ? null : countryKey(this.config);
    if (country && !globalThis.BF_NO_FRONTS) {
      let m = null, kits = null; yield { wait: import('./toolbox/roadside/front-row.js').then((x) => { m = x; }) };
      const id = (this.config.placesFile || '').split('/').pop(), sets = m.frontSets(country, id, this.config);
      if (sets.length) yield { wait: import('./toolbox/city/kit-loader.js').then(({ loadKits }) => loadKits(sets.map((n) => `models/fronts/${n}.json`))).then((k) => { kits = k; }, () => {}) };
      if (kits?.names.length) {
        const fr = m.planFrontRow(this.footprintPlan.buildings, this.index, { sets, without: m.frontWithout(id), config: this.config, heightAt: (x, z) => this.heightAt(x, z) });
        this.footprintPlan = { ...this.footprintPlan, buildings: fr.keep }; frontPlace = fr.place;
        this.frontRow = new m.FrontRow(this.group, kits, frontPlace, { heightAt: (x, z) => this.heightAt(x, z), trim: !!this.surfaceSheet, night: this.config.buildingKit.dusk || 0, low: this.qualityKey === 'low', reachM: this.config.buildingKit.reachM });
      }
    }
    frontPlace = frontPlace.concat(homePlace);   // (pavements, herds and street furniture know the houses, whichever kit they came from)
    // [ascenso polish, 12 Dec] a far city below the climb (toolbox/landmarks/far-city.js): its blocks file loaded beside the
    // build, never holding it up (a stalled fetch held the whole kit job once: no buildings, no crowd)
    // ([13 Dec] farCity.lowBlocks: on Light, an even sample of that many blocks — Cali is the view of the climb, and 1,500
    //  boxes are 15k triangles in one draw call, a few hundred KB)
    const fcLow = this.qualityKey === 'low' && this.config.farCity?.lowBlocks;
    if (this.config.farCity?.file && (fcLow || (this.config.farCity.tiers || ['balanced', 'high']).includes(this.qualityKey))) {
      Promise.all([fetch(new URL(`../../${this.config.farCity.file}`, import.meta.url)).then((r) => r.json()), import('./toolbox/landmarks/far-city.js')])
        .then(([data, { FarCity }]) => { if (!this.disposed && this.group) this.farCity = new FarCity(this.group, fcLow ? { ...data, blocks: data.blocks.filter((_, i) => i % Math.max(1, Math.ceil(data.blocks.length / fcLow)) === 0) } : data, this.duskU ? { ...this.config.farCity, dusk: 1, duskU: this.duskU } : this.config.farCity, (la, lo) => this.proj.toLocal(la, lo), (x, z) => this.heightAt(x, z)); })
        .catch((err) => console.warn(`far city: ${err.message}`));
    }
    // [ascenso polish, 12 Dec] buildingKit.lowKeepM: on Light, only the buildings within that distance of the road (the
    // phone's memory: Ascenso's split barrio lots added ~110 MB on Light; the hillsides beyond stay as land cover)
    const lowKeep = this.qualityKey === 'low' && this.config.buildingKit?.lowKeepM;
    if (lowKeep && this.footprintPlan?.buildings) {
      const keep = this.footprintPlan.buildings.filter((b) => this.index.nearest(b.x, b.z, lowKeep));
      this.footprintPlan = { ...this.footprintPlan, buildings: keep };
    }
    // map footprints: the building kit when the scene asks for it (toolbox/structures/buildings), else the plain extrusions
    if (this.footprintPlan && (!CB || CB.fromM != null)) this.footprints = this.config.buildingKit
      ? new BuildingKit(this.group, this.footprintPlan, this.landscape, this.config, this.uniforms, this.index)
      : new Footprints(this.group, this.footprintPlan, this.landscape, this.config, this.uniforms);
    if (this._townOwn) { this.footprintPlan = { ...this.footprintPlan, buildings: [...this.footprintPlan.buildings, ...this._townOwn] }; this._townOwn = null; }      // (from here on one town again, for pavements, herds and shade)
    if (this.footprints) this.footprints.qualityKey = this.qualityKey;   // [ascenso polish] (the kit's shop signs: not on Light)
    // [ascenso polish, 12 Dec] the street under a roadside town: sidewalks, aprons, retaining walls, side streets
    if (this.config.andenes && this.footprintPlan) {
      const fronts = [...this.footprintPlan.buildings, ...heroPlace.map((h) => ({ x: h.x, z: h.z, s: h.s, r: 4.5 * h.scale })), ...frontPlace];
      this.andenes = new Andenes(this.group, this.route, this.index, this.landscape, fronts, countryKey(this.config) ? { ...this.config.andenes, lane: soilOf(this.config.palette), paved: cityCourse(this.config) } : this.config.andenes, this.config.places, this.proj);
    }
    // [km18 feel, 13 Dec] retaining walls along the road, with graffiti (La curva de San Ignacio)
    // [jokulsarlon treatment, 25 Dec 2026] glacier tongues, the road through one, and the ice that floats and lies about
    if (this.config.iceTongues || this.config.iceCaves || this.config.icebergs || this.config.veilFalls || this.config.iceBreaks) {
      const o = { frameAt: (s) => this.landscape.frameAt?.(s), toLocal: (la, lo) => this.proj.toLocal(la, lo), heightAt: (x, z) => this.landscape.heightAt(x, z), uTime: this.uniforms.uTime, low: this.qualityKey === 'low', engine: !!this.config.engine2, whereAt: (p) => { const h = this.index.nearest(p.x, p.z, 160); return h ? this.route.dist[h.i] : null; }, roadNear: (x, z, r) => { const h = this.index.nearest(x, z, r); return h && { d: h.d, s: this.route.dist[h.i], y: this.route.ele[h.i] }; } };
      if (this.config.iceTongues) yield { wait: import('./toolbox/landscape/ice-tongues.js').then((x) => { (this._ownFx ||= []).push(new x.IceTongues(this.group, this.config.iceTongues, o)); }) };
      if (this.config.iceCaves && o.frameAt(0)) yield { wait: import('./toolbox/landscape/ice-cave.js').then((x) => { (this._ownFx ||= []).push(new x.IceCaves(this.group, this.config.iceCaves, o)); }) };
      if (this.config.veilFalls) yield { wait: import('./toolbox/effects/veil-falls.js').then((x) => { (this._ownFx ||= []).push(new x.VeilFalls(this.group, this.config.veilFalls, o)); }) };
      if (this.config.iceBreaks) yield { wait: import('./toolbox/effects/ice-break.js').then((x) => { (this._ownFx ||= []).push(new x.IceBreaks(this.group, this.config.iceBreaks, o)); }) };      // [furka treatment]
      if (this.config.icebergs) yield { wait: import('./toolbox/effects/icebergs.js').then((x) => { (this._ownFx ||= []).push(new x.Icebergs(this.group, this.config.icebergs, o)); }) };
    }
    // [timanfaya treatment, 25 Dec 2026] a burning volcano and its rivers, a road through a lava tube, wine pits in black ash, a frozen sea of lava
    if (this.config.lavaFire || this.config.lavaTube || this.config.winePits || this.config.lavaSea || this.config.camelTrain || this.config.shoreRock || this.config.saltPans || this.config.hornitos) {
      const o = { frameAt: (s) => this.landscape.frameAt?.(s), toLocal: (la, lo) => this.proj.toLocal(la, lo), heightAt: (x, z) => this.landscape.heightAt(x, z), land: () => this.drawnLand, uTime: this.uniforms.uTime, low: this.qualityKey === 'low', engine: !!this.config.engine2, roadNear: (x, z, r) => { const h = this.index.nearest(x, z, r); return h && { d: h.d, s: this.route.dist[h.i] }; }, whereAt: (p) => { const h = this.index.nearest(p.x, p.z, 160); return h ? this.route.dist[h.i] : null; } };
      if (this.config.lavaSea && o.frameAt(0)) yield { wait: import('./toolbox/landscape/lava-sea.js').then((x) => { (this._ownFx ||= []).push(new x.LavaSea(this.group, this.config.lavaSea, o)); }) };
      if (this.config.winePits) yield { wait: import('./toolbox/landscape/wine-pits.js').then((x) => { (this._ownFx ||= []).push(new x.WinePits(this.group, this.config.winePits, o)); }) };
      if (this.config.lavaTube && o.frameAt(0)) yield { wait: import('./toolbox/landscape/lava-tube.js').then((x) => { (this.lineside ||= []).push(new x.LavaTube(this.group, this.config.lavaTube, o)); }) };
      if (this.config.shoreRock && o.frameAt(0)) yield { wait: import('./toolbox/landscape/shore-rock.js').then((x) => { (this._ownFx ||= []).push(new x.ShoreRock(this.group, this.config.shoreRock, o)); }) };
      if (this.config.camelTrain && o.frameAt(0)) yield { wait: import('./toolbox/life/camel-train.js').then((x) => { (this._ownFx ||= []).push(new x.CamelTrains(this.group, this.config.camelTrain, o)); }) };
      if (this.config.saltPans) yield { wait: import('./toolbox/landscape/salt-pans.js').then((x) => { (this._ownFx ||= []).push(new x.SaltPans(this.group, this.config.saltPans, o)); }) };
      if (this.config.hornitos && o.frameAt(0)) yield { wait: import('./toolbox/landscape/hornitos.js').then((x) => { (this._ownFx ||= []).push(new x.Hornitos(this.group, this.config.hornitos, o)); }) };
      if (this.config.lavaFire) yield { wait: import('./toolbox/effects/lava-fire.js').then((x) => { const F = new x.LavaFire(this.group, this.config.lavaFire, o); (this.lineside ||= []).push(F); }) };
    }
    if (this.config.murals?.length && globalThis.document) { let M = null; yield { wait: import('./toolbox/roadside/murals.js').then((x) => { M = x; }) }; (this._ownFx ||= []).push(new M.Murals(this.group, this.config.murals, { frameAt: (s) => this.landscape.frameAt(s), low: this.qualityKey === 'low', town: this.oldTown?.plan.houses, houseOf: this.oldTown?.houseOf })); }   // [km18 treatment]
    if (this.config.cliffDivers?.length && this.landscape.frameAt) { let X = null; yield { wait: import('./toolbox/life/cliff-divers.js').then((x) => { X = x; }) }; (this._ownFx ||= []).push(new X.CliffDivers(this.group, this.config.cliffDivers, { frameAt: (s) => this.landscape.frameAt(s) })); }   // [amalfi treatment]
    if (this.config.coastLights?.points?.length) { let X = null; yield { wait: import('./toolbox/effects/coast-lights.js').then((x) => { X = x; }) }; const end = this.route.turnS || Infinity; (this._ownFx ||= []).push(new X.CoastLights(this.group, this.config.coastLights, { toLocal: (la, lo) => this.proj.toLocal(la, lo), heightAt: (x, z) => this.landscape.heightAt(x, z), metre: (p) => { const m = thereAndBack(this.route); if (m != null) return m; const h = this.index.nearest(p.x, p.z, 120); if (!h) return null; const s = this.route.dist[h.i]; return s > end ? 2 * end - s : s; } })); }   // [amalfi treatment]
    if (this.config.phantomShip) { let G = null; yield { wait: import('./toolbox/effects/phantom-ship.js').then((x) => { G = x; }) }; const end = this.route.turnS || Infinity; (this._ownFx ||= []).push(new G.PhantomShip(this.group, this.config.phantomShip, { kits: this.routeKits, low: this.qualityKey === 'low', toLocal: (la, lo) => this.proj.toLocal(la, lo), metre: (p) => { const h = this.index.nearest(p.x, p.z, 120); if (!h) return null; const s = this.route.dist[h.i]; return s > end ? 2 * end - s : s; } })); }   // [capepoint treatment]
    if (this.config.rideBoats || this.config.boatNight) { let A = null, B = null; yield { wait: Promise.all([import('./toolbox/effects/ride-boats.js').then((x) => { A = x; }), import('./toolbox/effects/boat-night.js').then((x) => { B = x; })]) }; const end = this.route.turnS || Infinity, o = { kits: this.routeKits, low: this.qualityKey === 'low', height: () => this.renderer?.domElement?.height || 900, toLocal: (la, lo) => this.proj.toLocal(la, lo), heightAt: (x, z) => this.landscape.heightAt(x, z), metre: (p) => { const h = this.index.nearest(p.x, p.z, 120); if (!h) return null; const s = this.route.dist[h.i]; return s > end ? 2 * end - s : s; } }; if (this.config.rideBoats) (this._ownFx ||= []).push(new A.RideBoats(this.group, this.config.rideBoats, o)); if (this.config.boatNight) (this._ownFx ||= []).push(new B.BoatNight(this.group, this.config.boatNight, o)); }   // [kotor treatment]
    if (this.config.lampPools) yield { wait: import('./toolbox/effects/lamp-pools.js').then((x) => (this._ownFx ||= []).push(new x.LampPools(this.group, this.config.lampPools, { toLocal: (la, lo) => this.proj.toLocal(la, lo), heightAt: (a, b) => this.landscape.heightAt(a, b), metre: (c) => { if (this.config.lampPools.laps) return this.rideM ?? rideSpot.ride; const h = this.index.nearest(c.x, c.z, 90); return h ? this.route.dist[h.i] : null; }, land: () => this.drawnLand, road: (x, z) => { const h = this.config.bankedTrack ? null : this.index.nearest(x, z, 9); return h && h.d < 9 ? this.landscape.frameAt(this.route.dist[h.i]).y + .12 - .05 * Math.max(0, h.d - 3.9) : null; }, low: this.qualityKey === 'low' }))) };   // [giants treatment]
    if (this.config.fireflies && this.landscape.frameAt) yield { wait: import('./toolbox/effects/fireflies.js').then((x) => (this._ownFx ||= []).push(new x.Fireflies(this.group, this.config.fireflies, { frameAt: (s) => this.landscape.frameAt(s), heightAt: (a, b) => this.landscape.heightAt(a, b), metre: (c) => { const h = this.index.nearest(c.x, c.z, 90); return h ? this.route.dist[h.i] : null; }, low: this.qualityKey === 'low' }))) };   // [giants treatment]
    if (this.config.petalTrail && this.landscape.frameAt) yield { wait: import('./toolbox/effects/petal-trail.js').then((x) => (this._ownFx ||= []).push(new x.PetalTrail(this.group, this.config.petalTrail, { frameAt: (s) => this.landscape.frameAt(s), metre: (c) => { const h = this.index.nearest(c.x, c.z, 90); return h ? this.route.dist[h.i] : null; }, dusk: () => (this.duskU ? this._lampK ?? 0 : null), low: this.qualityKey === 'low' }))) };   // [guanajuato]
    if (this.config.candleWake && this.landscape.frameAt) yield { wait: import('./toolbox/effects/candle-wake.js').then((x) => (this._ownFx ||= []).push(new x.CandleWake(this.config.candleWake, { terrain: this, endM: this.route.dist.at(-1), frameAt: (s) => this.landscape.frameAt(s), metre: (c) => { const h = this.index.nearest(c.x, c.z, 90); return h ? this.route.dist[h.i] : null; } }))) };   // [guanajuato]
    if (this.config.procession && this.landscape.frameAt) yield { wait: import('./toolbox/life/procession.js').then((x) => (this._ownFx ||= []).push(new x.Procession(this.group, this.config.procession, { frameAt: (s) => this.landscape.frameAt(s), index: this.index, dist: this.route.dist, uTime: this.uniforms.uTime, quality: this.qualityKey, dusk: () => (this.duskU ? this._lampK ?? 0 : null) }))) };   // [guanajuato]
    if (this.config.lampRise) yield { wait: import('./toolbox/effects/lamp-rise.js').then((x) => (this._ownFx ||= []).push(new x.LampRise(this.group, this.config.lampRise, { toLocal: (la, lo) => this.proj.toLocal(la, lo), heightAt: (a, b) => this.landscape.heightAt(a, b), metre: (c) => { const h = this.index.nearest(c.x, c.z, 90); return h ? this.route.dist[h.i] : null; }, dusk: () => (this.duskU ? this._lampK ?? 0 : null), light: () => this.streetLight, low: this.qualityKey === 'low' }))) };   // [marrakech treatment]
    if (this.config.kites?.length && this.landscape.frameAt) { let K = null; yield { wait: import('./toolbox/effects/kites.js').then((x) => { K = x; }) }; (this._ownFx ||= []).push(new K.Kites(this.group, this.config.kites, { frameAt: (s) => this.landscape.frameAt(s), heightAt: (x, z) => this.landscape.heightAt(x, z) })); }   // [km18 treatment]
    if (this.config.bankedTrack) yield { wait: import('./toolbox/roadside/banked-track.js').then((x) => { (this._ownFx ||= []).push(this.bankedTrack = new x.BankedTrack(this.group, this.config.bankedTrack, { frameAt: (s) => { const q = riderPose(this.route, this.index, s, 0); return { x: q.centre.x, z: q.centre.z, y: q.centre.y + ROAD_LIFT, rx: q.right.x, rz: q.right.z }; }, heightAt: (a, b) => this.landscape.heightAt(a, b), low: this.qualityKey === 'low', gain: this.config.engine2 ? 1 : 1.4 })); }).catch((e) => console.warn(`banked track: ${e.message}`)) };      // [monza, 28 Dec 2026]
    if (this.config.hungLamps) yield { wait: import('./toolbox/effects/hung-lamps.js').then((x) => (this._ownFx ||= []).push(this.hungLamps = new x.HungLamps(this.group, this.config.hungLamps, { frameAt: (s) => { const q = riderPose(this.route, this.index, s, 0); return { x: q.centre.x, z: q.centre.z, y: q.centre.y + ROAD_LIFT, fx: q.flat.x, fz: q.flat.z, rx: q.right.x, rz: q.right.z }; }, ride: () => this.rideM ?? rideSpot.ride, at: () => rideSpot.ride ?? 0, uTime: this.uniforms.uTime, low: this.qualityKey === 'low' }))).catch((e) => console.warn(`hung lamps: ${e.message}`)) };      // [monza, second round]
    if (this.config.lanternWalk) yield { wait: import('./toolbox/life/lantern-walk.js').then((x) => (this._ownFx ||= []).push(new x.LanternWalk(this.group, this.config.lanternWalk, { frameAt: (s) => { const q = riderPose(this.route, this.index, s, 0); return { x: q.centre.x, z: q.centre.z, y: q.centre.y, fx: q.flat.x, fz: q.flat.z, rx: q.right.x, rz: q.right.z }; }, heightAt: (a, b) => this.landscape.heightAt(a, b), toLocal: (la, lo) => this.proj.toLocal(la, lo), crest: (n, s) => this.bankedTrack?.crest(n, s), light: (n, f, k) => this.bankedTrack?.lamp(n, f, k), wave: (n, s, k) => this.bankedTrack?.wave(n, s, k), land: () => this.drawnLand, ride: () => this.rideM ?? rideSpot.ride, at: () => rideSpot.ride ?? 0, lap: this.route.dist.at(-1), uTime: this.uniforms.uTime, low: this.qualityKey === 'low' }))).catch((e) => console.warn(`lantern walk: ${e.message}`)) };      // [monza, 28 Dec 2026]
    if (this.config.relay) yield { wait: import('./toolbox/life/relay.js').then((x) => (this._ownFx ||= []).push(new x.Relay(this.group, this.config.relay, { frameAt: (s) => { const q = riderPose(this.route, this.index, s, 0); return { x: q.centre.x, z: q.centre.z, y: q.centre.y, fx: q.flat.x, fz: q.flat.z, rx: q.right.x, rz: q.right.z }; }, at: () => rideSpot.ride, others: () => rideSpot.others, uTime: this.uniforms.uTime, quality: this.qualityKey, low: this.qualityKey === 'low' }))).catch((e) => console.warn(`relay: ${e.message}`)) };      // [philadelphia, 30 Dec 2026]
    if (this.config.motoCrew) yield { wait: import('./toolbox/life/moto-crew.js').then((x) => (this._ownFx ||= []).push(new x.MotoCrew(this.group, this.config.motoCrew, { frameAt: (s) => { const q = riderPose(this.route, this.index, s, 0); return { x: q.centre.x, z: q.centre.z, y: q.centre.y, fx: q.flat.x, fz: q.flat.z, rx: q.right.x, rz: q.right.z }; }, at: () => rideSpot.ride, night: this.uniforms.uNight }))).catch((e) => console.warn(`moto crew: ${e.message}`)) };      // [philadelphia, 31 Dec 2026]
    if (this.config.glints?.points?.length) yield { wait: import('./toolbox/effects/water-glints.js').then((x) => (this._ownFx ||= []).push(new x.WaterGlints(this.group, this.config.glints, { toLocal: (la, lo) => this.proj.toLocal(la, lo) }))).catch((e) => console.warn(`glints: ${e.message}`)) };      // [philadelphia, 31 Dec 2026]
    if (this.config.catches?.length) yield { wait: import('./toolbox/effects/catch.js').then((x) => (this._ownFx ||= []).push(new x.Catches(this.group, this.config.catches, { frameAt: (s) => { const q = riderPose(this.route, this.index, s, 0); return { x: q.centre.x, z: q.centre.z, y: q.centre.y, fx: q.flat.x, fz: q.flat.z, rx: q.right.x, rz: q.right.z }; }, at: () => rideSpot.ride, hand: (v) => rideSpot.body?.handAt?.('L', v), take: () => rideSpot.body?.emote?.('catchLeft', { force: true }), uTime: this.uniforms.uTime }))).catch((e) => console.warn(`catches: ${e.message}`)) };
    if (this.config.showLights?.file) yield { wait: Promise.all([import('./toolbox/city/show-lights.js'), fetch(new URL(`../../${this.config.showLights.file}`, import.meta.url)).then((r) => { if (!r.ok) throw new Error(`HTTP ${r.status}`); return r.json(); })]).then(([X, d]) => (this._ownFx ||= []).push(this.showLights = new X.ShowLights(this.group, this.config.showLights, d, { ride: () => this.rideM ?? rideSpot.ride, dusk: this.duskU || null, low: this.qualityKey === 'low' }))).catch((e) => console.warn(`show lights: ${e.message}`)) };   // [lasvegas, 28 Dec 2026]
    if (this.config.livingScreens?.items?.length) yield { wait: import('./toolbox/city/living-screens.js').then((x) => (this._ownFx ||= []).push(this.livingScreens = new x.LivingScreens(this.group, this.config.livingScreens, { toLocal: (la, lo) => this.proj.toLocal(la, lo), ride: () => this.rideM ?? rideSpot.ride, dusk: this.duskU || null, low: this.qualityKey === 'low' }))).catch((e) => console.warn(`living screens: ${e.message}`)) };   // [lasvegas second round, 28 Dec 2026]
    if (this.config.searchLights?.items?.length) yield { wait: import('./toolbox/effects/search-lights.js').then((x) => (this._ownFx ||= []).push(this.searchLights = new x.SearchLights(this.group, this.config.searchLights, { toLocal: (la, lo) => this.proj.toLocal(la, lo), ride: () => this.rideM ?? rideSpot.ride, dusk: this.duskU || null }))).catch((e) => console.warn(`searchlights: ${e.message}`)) };   // [lasvegas second round, 28 Dec 2026]
    if (this.config.jetWave) yield { wait: import('./toolbox/effects/jet-wave.js').then((x) => (this._ownFx ||= []).push(new x.JetWave(this.group, this.config.jetWave, { toLocal: (la, lo) => this.proj.toLocal(la, lo), ride: () => this.rideM ?? rideSpot.ride, dusk: this.duskU || null, low: this.qualityKey === 'low' }))).catch((e) => console.warn(`jet-wave: ${e.message}`)) };   // [lasvegas, 28 Dec 2026]
    if (this.config.skyFigures) yield { wait: import('./toolbox/effects/sky-figures.js').then((x) => (this._ownFx ||= []).push(new x.SkyFigures(this.group, this.config.skyFigures, { toLocal: (la, lo) => this.proj.toLocal(la, lo), ride: () => this.rideM ?? rideSpot.ride, dusk: this.duskU || null, low: this.qualityKey === 'low' }))).catch((e) => console.warn(`sky-figures: ${e.message}`)) };   // [lasvegas, 28 Dec 2026]
    if (this.config.passingShower) yield { wait: import('./toolbox/effects/passing-shower.js').then((x) => (this._ownFx ||= []).push(new x.PassingShower(this.group, this.config.passingShower, { toLocal: (la, lo) => this.proj.toLocal(la, lo), ride: () => this.rideM ?? rideSpot.ride, dusk: this.duskU || null, low: this.qualityKey === 'low' }))).catch((e) => console.warn(`passing-shower: ${e.message}`)) };   // [lasvegas, 28 Dec 2026]
    if (this.config.signWave?.items?.length && this.landscape.frameAt && globalThis.document) { let X = null; yield { wait: import('./toolbox/city/sign-wave.js').then((x) => { X = x; }) }; (this._ownFx ||= []).push(new X.SignWave(this.group, this.config.signWave, { frameAt: (s) => this.landscape.frameAt(s), toLocal: (la, lo) => this.proj.toLocal(la, lo), where: (c) => { const h = this.index.nearest(c.x, c.z, 60); return h ? this.route.dist[h.i] : null; }, dusk: this.duskU || null, low: this.qualityKey === 'low' })); }   // [madrid treatment]
    if (this.config.fountainJets?.length) { let X = null; yield { wait: import('./toolbox/effects/fountain-jets.js').then((x) => { X = x; }) }; (this._ownFx ||= []).push(new X.FountainJets(this.group, this.config.fountainJets, { toLocal: (la, lo) => this.proj.toLocal(la, lo), where: (c) => { const h = this.index.nearest(c.x, c.z, 60); return h ? this.route.dist[h.i] : null; }, dusk: this.duskU || null, low: this.qualityKey === 'low' })); }   // [madrid treatment]
    if (this.config.flagToss?.length) { let K = null; yield { wait: import('./toolbox/effects/flag-toss.js').then((x) => { K = x; }) }; (this._ownFx ||= []).push(new K.FlagToss(this.group, this.config.flagToss, { toLocal: (la, lo) => this.proj.toLocal(la, lo) })); }   // [siena treatment]
    if (this.config.roadWalls?.length) this.roadWalls = new RoadWalls(this.group, this.route, this.index, this.landscape, this.config.roadWalls);
    if (this.surfaceSheet) installTrimSheet(this.renderer, this.qualityKey);
    if (this.routeKits && (heroPlace.length || this._routePlace?.length)) {
      const { placeKitAssets } = yield* (function* () { let m = null; yield { wait: import('./toolbox/city/kit-place.js').then((x) => { m = x; }) }; return m; })();
      // [13 Dec] no placed model in the street either: its LOD 0 box, turned, kept off the carriageway (the owner's rule)
      const box = (name) => { const g = this.routeKits.get?.(name); if (!g) return null; g.boundingBox || g.computeBoundingBox(); return g.boundingBox; };
      const clearOfStreet = (q) => {
        const bb = box(q.asset); if (!bb) return true;
        const sc = q.scale || 1, cx = (bb.min.x + bb.max.x) / 2 * sc, cz = (bb.min.z + bb.max.z) / 2 * sc, a = (q.rot || 0) * Math.PI / 180;
        const ox = q.x + cx * Math.cos(a) + cz * Math.sin(a), oz = q.z - cx * Math.sin(a) + cz * Math.cos(a);
        return !inStreet(this.index, boxPts(ox, oz, q.rot || 0, bb.max.x - bb.min.x, bb.max.z - bb.min.z, sc));
      };
      const list = [...heroPlace, ...(this._routePlace || [])].filter((q) => q.overRoad || clearOfStreet(q));   // (overRoad: a footbridge, the finish barriers, a painted hump)
      this.placedOutOfStreet = heroPlace.length + (this._routePlace?.length || 0) - list.length;
      // ([km18 perf, 13 Dec] placeLodM: the scene's LOD distances for its placed models; default kit-place PLACE_LOD_M)
      const surfaces = !!this.surfaceSheet || !!this.config.placeTrim && this.qualityKey !== 'low';   // (the models' surfaces: every country route, and [colombia 2] a scene that asks with placeTrim)
      if (surfaces && !this.surfaceSheet) installTrimSheet(this.renderer, this.qualityKey);
      this.placed = placeKitAssets(this.routeKits, list, { heightAt: (x, z) => this.landscape.heightAt(x, z), glow: this.config.placeGlow ?? 1, trim: surfaces, ...(this.config.placeLodM ? { lodM: this.config.placeLodM } : {}), ...(this.config.placeReachM ? { reachM: this.config.placeReachM } : {}), ...(list.some((q) => q.rideM) ? { sAt: (x, z) => { const m = thereAndBack(this.route); if (m != null) return m; const h = this.index.nearest(x, z, 130); return h ? this.route.dist[h.i] : NaN; } } : {}) });
      this.placed.group.name = 'Placed models (route kit)';
      // [silverton treatment, 23 Dec 2026] a railway and its train beside the road (toolbox/life/lineside-train.js), a dry creek's sand (toolbox/roadside/dry-creek.js); laidGround: what the engine keeps its land under
      if ((this.config.linesideTrain || this.config.teaPickers || this.config.dryCreeks || this.config.groundFlocks || this.config.herdSpots || this.config.herdRun) && this.landscape.frameAt) { const o = { frameAt: (s) => this.landscape.frameAt(s), heightAt: (x, z) => this.landscape.heightAt(x, z), kits: this.routeKits, index: this.index, dist: this.route.dist, low: this.qualityKey === 'low', toLocal: (la, lo) => this.proj.toLocal(la, lo) }; this.lineside = []; if (this.config.dryCreeks) yield { wait: import('./toolbox/roadside/dry-creek.js').then((x) => { this.lineside.push(new x.DryCreeks(this.group, this.config.dryCreeks, o)); }) }; if (this.config.linesideTrain) yield { wait: import('./toolbox/life/lineside-train.js').then((x) => { this.lineside.push(new x.LinesideTrain(this.group, this.config.linesideTrain, o)); }) }; if (this.config.groundFlocks) yield { wait: import('./toolbox/life/ground-flock.js').then((x) => { this.lineside.push(new x.GroundFlocks(this.group, this.config.groundFlocks, o)); }) }; if (this.config.herdSpots) yield { wait: import('./toolbox/life/herd-spots.js').then((x) => { this.lineside.push(new x.HerdSpots(this.group, this.config.herdSpots, { ...o, uTime: this.uniforms.uTime })); }) }; if (this.config.teaPickers) yield { wait: import('./toolbox/life/tea-pickers.js').then((x) => { this.lineside.push(new x.TeaPickers(this.group, this.config.teaPickers, o)); }) }; if (this.config.herdRun) yield { wait: import('./toolbox/life/herd-run.js').then((x) => { this.lineside.push(new x.HerdRun(this.group, this.config.herdRun, o)); }) }; this.laidGround = this.lineside.flatMap((q) => q.laid || []); }
      // [central park treatment] geese off a water, leaves over the road
      if ((this.config.skein || this.config.leafWaves) && this.landscape.frameAt) { const o = { frameAt: (s) => this.landscape.frameAt(s), index: this.index, dist: this.route.dist, low: this.qualityKey === 'low' }; if (this.config.skein) yield { wait: import('./toolbox/life/skein.js').then((x) => { (this.lineside ||= []).push(new x.Skein(this.group, this.config.skein, o)); }) }; if (this.config.leafWaves && !o.low) yield { wait: import('./toolbox/effects/leaf-waves.js').then((x) => { (this.lineside ||= []).push(new x.LeafWaves(this.group, this.config.leafWaves, o)); }) }; }
      if (this.config.jets && this.landscape.frameAt) yield { wait: import('./toolbox/effects/jet-fountain.js').then((x) => { (this.lineside ||= []).push(new x.JetFountains(this.group, this.config.jets, { frameAt: (s) => this.landscape.frameAt(s), toLocal: (la, lo) => this.proj.toLocal(la, lo), low: this.qualityKey === 'low' })); }) };      // [central park, second round]
      // [alpedhuez treatment] fans who run beside the rider and step out of his way
      if (this.config.fanRun && this.landscape.frameAt) yield { wait: import('./toolbox/life/fan-run.js').then((x) => { (this.lineside ||= []).push(new x.FanRun(this.group, this.config.fanRun, { frameAt: (s) => this.landscape.frameAt(s), index: this.index, dist: this.route.dist, uTime: this.uniforms.uTime, quality: this.qualityKey })); }) };
      if (this.config.roadsidePeople && this.landscape.frameAt) yield { wait: import('./toolbox/life/roadside-people.js').then((x) => { (this.lineside ||= []).push(new x.RoadsidePeople(this.group, this.config.roadsidePeople, { frameAt: (s) => this.landscape.frameAt(s), toLocal: (la, lo) => this.proj.toLocal(la, lo), heightAt: (a, b) => this.landscape.heightAt(a, b), waterAt: this.landscape.waterLevelAt, near: (a, b, r) => this.index.nearest(a, b, r), uTime: this.uniforms.uTime, quality: this.qualityKey, land: () => this.drawnLand })); }) };      // [pico de águila treatment]
      if (this.config.gorgeRiver) yield { wait: import('./toolbox/landscape/gorge-river.js').then((x) => { const R = new x.GorgeRiver(this.group, this.config.gorgeRiver, { heightAt: (a, b) => this.landscape.heightAt(a, b), toLocal: (a, b) => this.proj.toLocal(a, b), uTime: this.uniforms.uTime, low: this.qualityKey === 'low' }); (this.lineside ||= []).push(R); this.laidGround = [...(this.laidGround || []), ...R.laid]; }) };      // [chicamocha treatment]
      if (this.config.runGroups && this.landscape.frameAt) yield { wait: import('./toolbox/life/run-group.js').then((x) => { const R = new x.RunGroups(this.group, this.config.runGroups, { frameAt: (s) => this.landscape.frameAt(s), heightAt: (a, b) => this.landscape.heightAt(a, b), toLocal: (a, b) => this.proj.toLocal(a, b), where: (c) => { const h = this.index.nearest(c.x, c.z, 90); return h ? this.route.dist[h.i] : null; }, uTime: this.uniforms.uTime, quality: this.qualityKey, land: () => this.drawnLand }); (this.lineside ||= []).push(R); }) };      // [iten treatment]
      // [trollstigen treatment, 24 Dec 2026] a great waterfall in leaps beside the road, and the rock the road is cut into
      if (this.config.stepFalls) yield { wait: import('./toolbox/landscape/step-falls.js').then((x) => { (this.lineside ||= []).push(new x.StepFalls(this.group, this.config.stepFalls, { heightAt: (a, b) => this.landscape.heightAt(a, b), toLocal: (a, b) => this.proj.toLocal(a, b), uTime: this.uniforms.uTime, low: this.qualityKey === 'low', gain: this.config.engine2 ? 1 : 5 })); }) };
      if (this.config.veilWall) yield { wait: import('./toolbox/landscape/veil-wall.js').then((x) => { (this.lineside ||= []).push(new x.VeilWall(this.group, this.config.veilWall, { heightAt: (a, b) => this.landscape.heightAt(a, b), toLocal: (a, b) => this.proj.toLocal(a, b), uTime: this.uniforms.uTime, low: this.qualityKey === 'low', gain: this.config.engine2 ? 1 : 5 * (this.config.veilWall[0]?.phone ?? 1) })); }) };      // [dynjandi treatment, 25 Dec 2026]
      if (this.config.cliffFaces) yield { wait: import('./toolbox/landscape/cliff-face.js').then((x) => { (this.lineside ||= []).push(new x.CliffFaces(this.group, this.config.cliffFaces, { heightAt: (a, b) => this.landscape.heightAt(a, b), toLocal: (a, b) => this.proj.toLocal(a, b), roadNear: (a, b, r) => !!this.index.nearest(a, b, r), low: this.qualityKey === 'low', gain: this.config.engine2 ? 1 : 5 * (this.config.cliffFaces[0]?.phone ?? 1) })); }) };
      if (this.config.sculptedRock) yield { wait: import('./toolbox/landscape/sculpted-rock.js').then((x) => x.sculptedRock(this.group, this.config.sculptedRock, { toLocal: (a, b) => this.proj.toLocal(a, b), low: this.qualityKey === 'low', gain: this.config.engine2 ? 1 : 5 })).then((R) => { (this.lineside ||= []).push(R); }) };      // [vik treatment, 25 Dec 2026]
      if (this.config.sandWall && this.landscape.frameAt) yield { wait: import('./toolbox/effects/sand-wall.js').then((x) => { (this.lineside ||= []).push(new x.SandWall(this.group, this.config.sandWall, { frameAt: (s) => this.landscape.frameAt(s), heightAt: (a, b) => this.landscape.heightAt(a, b), ride: () => rideSpot.ride, low: this.qualityKey === 'low' })); }) };      // [merzouga treatment]
      if (this.config.duneField) yield { wait: import('./toolbox/landscape/dune-field.js').then((x) => x.duneField(this.group, this.config.duneField, { toLocal: (a, b) => this.proj.toLocal(a, b), low: this.qualityKey === 'low', engine: !!this.config.engine2 })).then((R) => { (this.lineside ||= []).push(R); }) };      // [merzouga treatment, 26 Dec 2026]
      if (this.config.snowPatches && this.landscape.frameAt) yield { wait: import('./toolbox/landscape/snow-patches.js').then((x) => { (this.lineside ||= []).push(new x.SnowPatches(this.group, this.config.snowPatches, { frameAt: (s) => this.landscape.frameAt(s), heightAt: (a, b) => this.landscape.heightAt(a, b), low: this.qualityKey === 'low', gain: this.config.engine2 ? 1 : 1.6 })); }) };
      if (this.config.terraceWalls && this.landscape.frameAt) yield { wait: import('./toolbox/roadside/terrace-walls.js').then((x) => { (this.lineside ||= []).push(new x.TerraceWalls(this.group, this.config.terraceWalls, { frameAt: (s) => this.landscape.frameAt(s), heightAt: (a, b) => this.landscape.heightAt(a, b), end: this.route.turnS || this.route.total, low: this.qualityKey === 'low' })); }) };      // [stelvio treatment]
      if (this.config.rockCuts && this.landscape.frameAt) yield { wait: import('./toolbox/roadside/rock-cut.js').then((x) => { (this.lineside ||= []).push(new x.RockCuts(this.group, this.config.rockCuts, { frameAt: (s) => this.landscape.frameAt(s), heightAt: (a, b) => this.landscape.heightAt(a, b), end: this.route.turnS || this.route.total, low: this.qualityKey === 'low', gain: this.config.engine2 ? 1 : 10 })); }) };
      // [deathroad treatment, 24 Dec 2026] a road hewn into a jungle cliff, and the water that falls on it
      if (this.config.ledgeRock && this.landscape.frameAt) yield { wait: import('./toolbox/roadside/ledge-rock.js').then((x) => { (this.lineside ||= []).push(new x.LedgeRock(this.group, this.config.ledgeRock, { frameAt: (s) => this.landscape.frameAt(s), heightAt: (a, b) => this.landscape.heightAt(a, b), end: this.route.turnS || this.route.total, low: this.qualityKey === 'low', gain: this.config.engine2 ? 1 : 3 })); }) };
      if (this.config.ledgeFalls && this.landscape.frameAt) yield { wait: import('./toolbox/roadside/ledge-falls.js').then((x) => { (this.lineside ||= []).push(new x.LedgeFalls(this.group, this.config.ledgeFalls, { frameAt: (s) => this.landscape.frameAt(s), heightAt: (a, b) => this.landscape.heightAt(a, b), uTime: this.uniforms.uTime, low: this.qualityKey === 'low' })); }) };
      if (this.config.weepWall && this.landscape.frameAt) yield { wait: import('./toolbox/landscape/weep-wall.js').then((x) => { this.lineside ||= []; this.lineside.push(new x.WeepWall(this.group, this.config.weepWall, { frameAt: (s) => this.landscape.frameAt(s), uTime: this.uniforms.uTime, low: this.qualityKey === 'low', gain: this.config.engine2 ? 1 : 4, walls: this.lineside.find((k) => k.walls && k.group?.name === 'Rock cuts')?.walls })); }) };
      // [atlantic treatment, 23 Dec 2026] boats in the swell, orcas, a lighthouse's lamp (toolbox/effects/afloat.js)
      if (this.config.breach?.length && this.landscape.frameAt) { let X = null; yield { wait: import('./toolbox/effects/breach.js').then((x) => { X = x; }) }; (this._ownFx ||= []).push(new X.Breach(this.group, this.config.breach, { frameAt: (s) => this.landscape.frameAt(s), kits: this.routeKits, whereAt: (p) => { const h = this.index.nearest(p.x, p.z, 70); return h ? this.route.dist[h.i] : null; }, low: this.qualityKey === 'low' })); }      // [chapmans treatment]
      if (this.config.stackFall?.length && this.landscape.frameAt) yield { wait: import('./toolbox/effects/stack-fall.js').then((x) => { (this._ownFx ||= []).push(new x.StackFalls(this.group, this.config.stackFall, { frameAt: (s) => this.landscape.frameAt(s), kits: this.routeKits, whereAt: (p) => { const h = this.index.nearest(p.x, p.z, 70); return h ? this.route.dist[h.i] : null; }, low: this.qualityKey === 'low', gain: this.config.engine2 ? 1 : .34 })); }) };      // [apostles treatment]
      if (this.config.pursuer && this.landscape.frameAt) yield { wait: import('./toolbox/life/pursuer.js').then((x) => x.pursuer(this.group, this.config.pursuer, { frameAt: (s) => this.landscape.frameAt(s), heightAt: (a, b) => this.landscape.heightAt(a, b), land: () => this.drawnLand, toLocal: (a, b) => this.proj.toLocal(a, b), low: this.qualityKey === 'low' })).then((o) => { (this.lineside ||= []).push(o); this.pursuer = o; }).catch((e) => console.warn('pursuer', e)) };      // [sleepy hollow]
      if (this.config.lanternLight && !this.streetLight) yield { wait: import('./toolbox/effects/lantern-light.js').then((x) => { this.streetLight = x.lanternLight(this.config.lanternLight, { index: this.index, toLocal: (la, lo) => this.proj.toLocal(la, lo), heightAt: (a, b) => this.landscape.heightAt(a, b), low: this.qualityKey === 'low' }); this._lanterns = x.litBy; this._carried = x.carried; }) };      // [sleepy hollow treatment]
      if (this.config.wingedHorse && this.landscape.frameAt) yield { wait: import('./toolbox/life/winged-horse.js').then((x) => x.wingedHorse(this.group, this.config.wingedHorse, { frameAt: (s) => this.landscape.frameAt(s), whereAt: (p) => { const h = this.index.nearest(p.x, p.z, 70); return h ? this.route.dist[h.i] : null; } })).then((o) => { (this._ownFx ||= []).push(o); }).catch((e) => console.warn('winged horse', e)) };      // [olympus treatment]
      if (this.config.skyBolts?.length && this.landscape.frameAt) yield { wait: import('./toolbox/effects/sky-bolt.js').then((x) => { (this._ownFx ||= []).push(new x.SkyBolts(this.group, this.config.skyBolts, { frameAt: (s) => this.landscape.frameAt(s), whereAt: (p) => { const h = this.index.nearest(p.x, p.z, 70); return h ? this.route.dist[h.i] : null; }, low: this.qualityKey === 'low' })); }) };      // [olympus treatment]
      if (this.config.lakeFleet && this.landscape.frameAt) yield { wait: import('./toolbox/life/lake-fleet.js').then((x) => { (this._ownFx ||= []).push(new x.LakeFleet(this.group, this.config.lakeFleet, { frameAt: (s) => this.landscape.frameAt(s), kits: this.routeKits, toLocal: (la, lo) => this.proj.toLocal(la, lo), where: (c) => { const h = this.index.nearest(c.x, c.z, 160); return h ? this.route.dist[h.i] : null; }, low: this.qualityKey === 'low' })); }) };      // [skaneateles treatment]
      if (this.config.towBoat && this.landscape.frameAt) yield { wait: import('./toolbox/life/tow-boat.js').then((x) => { (this._ownFx ||= []).push(new x.TowBoats(this.group, this.config.towBoat, { frameAt: (s) => this.landscape.frameAt(s), heightAt: (a, b) => this.landscape.heightAt(a, b), kits: this.routeKits, where: (c) => { const h = this.index.nearest(c.x, c.z, 90); return h ? this.route.dist[h.i] : null; } })); }) };      // [eriecanal treatment]
      if (this.config.afloat?.length && this.landscape.frameAt) { let X = null; yield { wait: import('./toolbox/effects/afloat.js').then((x) => { X = x; }) }; this.afloat = new X.Afloat(this.group, this.config.afloat, { frameAt: (s) => this.landscape.frameAt(s), kits: this.routeKits, toLocal: (la, lo) => this.proj.toLocal(la, lo), low: this.qualityKey === 'low' }); }
      if (this.config.braids && this.config.braidSheet !== false) yield { wait: import('./toolbox/landscape/braid-sheet.js').then((x) => { (this.lineside ||= []).push(new x.BraidSheet(this.group, planBraids(this.config.braids, (la, lo) => this.proj.toLocal(la, lo), this.qualityKey === 'low' ? 7 : 5), { heightAt: (a, b) => this.landscape.heightAt(a, b), colors: this.config.braids[0].colors })); }) };      // [denali treatment] (the engine draws them in its own ground)
      if (this.config.herdCrossing && this.landscape.frameAt) yield { wait: import('./toolbox/life/herd-crossing.js').then((x) => { (this.lineside ||= []).push(new x.HerdCrossing(this.group, this.config.herdCrossing, { frameAt: (s) => this.landscape.frameAt(s), heightAt: (a, b) => this.landscape.heightAt(a, b), low: this.qualityKey === 'low', land: () => this.drawnLand })); }) };      // [denali treatment]
      if (this.config.cattleDrove && this.landscape.frameAt) yield { wait: import('./toolbox/life/cattle-drove.js').then((x) => { (this.lineside ||= []).push(new x.CattleDrove(this.group, this.config.cattleDrove, { frameAt: (s) => this.landscape.frameAt(s), heightAt: (a, b) => this.landscape.heightAt(a, b), low: this.qualityKey === 'low', land: () => this.drawnLand })); }) };      // [bealach treatment]
      if (this.config.marchingColumn && this.landscape.frameAt) yield { wait: import('./toolbox/life/marching-column.js').then((x) => { (this.lineside ||= []).push(new x.MarchingColumns(this.group, this.config.marchingColumn, { frameAt: (s) => this.landscape.frameAt(s), heightAt: (a, b) => this.landscape.heightAt(a, b), kits: this.routeKits, uTime: this.uniforms.uTime, quality: this.qualityKey, land: () => this.drawnLand })); }) };      // [hardknott, second round]
      if (this.config.mailCoach && this.landscape.frameAt) yield { wait: import('./toolbox/life/mail-coach.js').then((x) => { (this.lineside ||= []).push(new x.MailCoaches(this.group, this.config.mailCoach, { frameAt: (s) => this.landscape.frameAt(s), kits: this.routeKits, ...(this.config.mailCoach.some((c) => c.climbs) ? { heightAt: (a, b) => this.landscape.heightAt(a, b), land: () => this.drawnLand } : {}) })); }) };      // [tremola treatment]
      if (CB?.trains) { let m = null; yield { wait: import('./toolbox/city/tokyo-landmarks.js').then((x) => { m = x; }) }; this.trains = new m.Trains(this.group, this.routeKits, CB.trains, (la, lo) => this.proj.toLocal(la, lo)); }
      this.group.add(this.placed.group);
      // [people v2] and who stands at them (their places were in the models: life/scene-people.js)
      if (list.some((q) => this.routeKits.get?.(q.asset)?.userData.people)) { let m = null; yield { wait: import('./toolbox/life/scene-people.js').then((x) => { m = x; }) }; setClimate(climateOf(this.config, this.uniforms.bfWet?.value ?? 0)); setSheets({ half: this.qualityKey === 'low' }); const spots = m.sceneSpots(this.routeKits, list, (q) => q.yAbs != null ? q.yAbs : this.landscape.heightAt(q.x, q.z) + (q.y ?? 0)); if (spots.length) this.scenePeople = new m.ScenePeople(this.group, spots, this.uniforms.uTime, this.qualityKey); }
    }
    if (this.config.grandTrees?.boles && this.landscape.frameAt) yield { wait: import('./toolbox/vegetation/grand-trees.js').then((x) => { (this.lineside ||= []).push(new x.GrandTrees(this.group, this.config.grandTrees, { frameAt: (s) => this.landscape.frameAt(s), heightAt: (a, b) => this.landscape.heightAt(a, b), low: this.qualityKey === 'low' })); }) };      // [giants treatment]
    if (this.config.groundFlocks && !this.placed && this.landscape.frameAt) yield { wait: import('./toolbox/life/ground-flock.js').then((x) => { (this.lineside ||= []).push(new x.GroundFlocks(this.group, this.config.groundFlocks, { frameAt: (s) => this.landscape.frameAt(s), heightAt: (x2, z) => this.landscape.heightAt(x2, z), index: this.index, dist: this.route.dist, low: this.qualityKey === 'low' })); }) };      // (a scene without placed models: the flocks used to come with those only) [ninhbinh treatment]
    if (this.config.waterMist) yield { wait: import('./toolbox/effects/water-mist.js').then((x) => { (this.lineside ||= []).push(new x.WaterMist(this.group, this.config.waterMist, { toLocal: (a, b) => this.proj.toLocal(a, b), uTime: this.uniforms.uTime, low: this.qualityKey === 'low' })); }) };      // [ninhbinh treatment]
    if (this.config.karstTowers || this.config.riverCave) { const o = { heightAt: (a, b) => this.landscape.heightAt(a, b), toLocal: (a, b) => this.proj.toLocal(a, b), frameAt: (s) => this.landscape.frameAt?.(s), uTime: this.uniforms.uTime, metre: (c) => { const h = this.index.nearest(c.x, c.z, 90); return h ? this.route.dist[h.i] : null; }, low: this.qualityKey === 'low', gain: 1 }; const C = this.config.riverCave; let hole = null; if (C && o.frameAt(0)) yield { wait: import('./toolbox/landscape/river-cave.js').then((x) => { hole = x.caveHole(C); (this.lineside ||= []).push(new x.RiverCave(this.group, C, o)); }) }; if (this.config.karstTowers) yield { wait: import('./toolbox/landscape/karst-towers.js').then((x) => { (this.lineside ||= []).push(new x.KarstTowers(this.group, this.config.karstTowers, { ...o, hole })); }) }; }      // [ninhbinh treatment]
    if (this.config.columnRock) yield { wait: import('./toolbox/landscape/column-rock.js').then((x) => { (this.lineside ||= []).push(new x.ColumnRock(this.group, this.config.columnRock, { heightAt: (a, b) => this.landscape.heightAt(a, b), toLocal: (a, b) => this.proj.toLocal(a, b), low: this.qualityKey === 'low', gain: this.config.engine2 ? 1 : 10 })); }) };      // [hellsgate treatment]
    if (this.config.casedPyramids) yield { wait: import('./toolbox/landmarks/cased-pyramids.js').then((x) => { (this.lineside ||= []).push(new x.CasedPyramids(this.group, this.config.casedPyramids, { toLocal: (a, b) => this.proj.toLocal(a, b), where: (c) => { const h = this.index.nearest(c.x, c.z, 90); return h ? this.route.dist[h.i] : null; }, low: this.qualityKey === 'low' })); }) };      // [cairo]
    if ((this.config.groundSteam || this.config.stampede) && this.landscape.frameAt) { const o = { frameAt: (s) => this.landscape.frameAt(s), heightAt: (a, b) => this.landscape.heightAt(a, b), where: (c) => { const h = this.index.nearest(c.x, c.z, 90); return h ? this.route.dist[h.i] : null; }, low: this.qualityKey === 'low', land: () => this.drawnLand }; if (this.config.groundSteam) yield { wait: import('./toolbox/effects/ground-steam.js').then((x) => { (this.lineside ||= []).push(new x.GroundSteam(this.group, this.config.groundSteam, o)); }) }; if (this.config.stampede) yield { wait: import('./toolbox/life/stampede.js').then((x) => { (this.lineside ||= []).push(new x.Stampede(this.group, this.config.stampede, o)); }) }; }      // [hellsgate treatment]
    if (this.config.wallGoats && this.landscape.frameAt) yield { wait: import('./toolbox/life/wall-goats.js').then((x) => { (this.lineside ||= []).push(new x.WallGoats(this.group, this.config.wallGoats, { frameAt: (s) => this.landscape.frameAt(s), heightAt: (a, b) => this.landscape.heightAt(a, b), where: (c) => { const h = this.index.nearest(c.x, c.z, 90); return h ? this.route.dist[h.i] : null; }, low: this.qualityKey === 'low', land: () => this.drawnLand })); }) };      // [sacalobra treatment]
    // [grid replacements, 24 Dec 2026] red-rock country: canyon walls, hoodoos, arches, a bored tunnel (toolbox/landscape/red-rock.js)
    if (this.config.redRock) { let X = null; yield { wait: import('./toolbox/landscape/red-rock.js').then((x) => { X = x; }) }; const at = (x, z, r) => { const h = this.index.nearest(x, z, r); return h ? h.d : r; };
      this.redRock = new X.RedRock(this.group, { heightAt: (x, z) => this.landscape.heightAt(x, z), toLocal: (la, lo) => this.proj.toLocal(la, lo), wayDist: at, ground: this.landscape, uTime: this.uniforms.uTime }); yield { wait: this.redRock.load(this.config.redRock).catch((e) => console.error('red rock:', e)) }; }
    // lifts and power lines, dams (toolbox/structures): from the map, when the scene has a places file
    if (this.config.places && this.config.cables) this.cables = new Cables(this.group, this.config.places, this.landscape, this.proj, this.index, this.config.cables, this.uniforms);
    // ([hetchhetchy] or the scene's own crest lines — dams.lines [{ name, pts: [[lat, lon], …] }] — with no places file)
    const damPlaces = this.config.places?.dams?.length ? this.config.places : this.config.dams?.lines?.length ? { dams: this.config.dams.lines } : null;
    if (damPlaces && this.config.dams) this.dams = new Dams(this.group, damPlaces, this.landscape, this.proj, this.config.dams, this.kit);
    if (this.config.boards?.length) this.boards = new Boards(this.group, this.route, this.index, this.avenue ? this.config.boards.map((b) => { const p = this.avenue.profile(b.atM); return { ...b, lateralM: b.lateralM ?? (b.side === 'left' ? p.left : p.right) + 1.5 }; }) : this.config.boards);   // bend, town and col boards (toolbox/roadside)
    this._makeLandmarks();
    if (this.landscape.real) this.bridges = new ArchBridges(this.group, this.landscape, this.uniforms);
    if (this.landscape.real && this.config.bridges?.some((b) => b.style === 'strait')) { let m = null; yield { wait: import('./toolbox/structures/strait-bridges.js').then((x) => { m = x; }) }; this.straitBridges = new m.StraitBridges(this.group, this.landscape, this.uniforms); }   // [japan]
    if (this.config.aurora) { this.aurora = new Aurora(this.group, this.config.aurora); this.aurora.setNight(this._night || 0); }   // [norway]
    if (this.config.leafStorm) this.leafStorm = new LeafStorm(this.group, this.config.leafStorm, { quality: this.qualityKey, end: this.route.turnS || this.route.total, frameAt: (s, lat) => roadFrame(this.route, this.index, s, lat) });   // [ghisallo treatment]
    if (this.config.petals && this.qualityKey !== 'low') this.petals = new Petals(this.group, this.config.petals, this.qualityKey, this.streetLight);
    if (this.config.skyLanterns) { let m = null; yield { wait: import('./toolbox/effects/sky-lanterns.js').then((x) => { m = x; }) }; this.skyLanterns = new m.SkyLanterns(this.group, this.config.skyLanterns, { low: this.qualityKey === 'low' }); }      // [tokyo, round 2]
    if (this.config.petals?.storm && this.landscape.frameAt) { let m = null; yield { wait: import('./toolbox/effects/petal-storm.js').then((x) => { m = x; }) }; this.petalStorm = new m.PetalStorm(this.group, this.config.petals.storm, { low: this.qualityKey === 'low', light: this.streetLight, routeDir: (s) => this.landscape.frameAt(s) }); }      // [tokyo treatment]
    // life kit (toolbox/life): wildlife or coast life, by "life.kit" or the landform
    const life = lifeKit(this.config, this.landscape);
    if (life === 'wildlife') this.life = new Wildlife(this.group, this.landscape, this.route, this.index, this.uniforms, countryKey(this.config) && countryKey(this.config) !== 'usa' ? { ...this.config.life, soft: { cow: 'brownSwiss', sheep: 'sheep', goat: 'goatWhite' } } : this.config.life);
    // [13 Dec] tanagers and hummingbirds around the rider (toolbox/life/small-birds.js; not on Light)
    if (this.config.life?.smallBirds && this.qualityKey !== 'low') this.smallBirds = new SmallBirds(this.group, this.landscape, this.route, this.index, this.uniforms, this.config.life.smallBirds);
    else if (life === 'coast') this.life = new CoastLife(this.group, this.landscape, this.proj, this.route, this.index, this.uniforms, this.config.life);
    this.life?.setNight(this._night || 0);
    // [route polish 5, 17 Dec] the regions' own animals beside the road (toolbox/life/regional-herds.js)
    if (countryKey(this.config) && !this.city && !this.config.noHerds && !globalThis.BF_NO_HERDS) {
      let m = null; yield { wait: import('./toolbox/life/regional-herds.js').then((x) => { m = x; }) };
      this.herds = new m.RegionalHerds(this.group, this.landscape, this.route, this.index, this.uniforms.uTime, { country: countryKey(this.config), id: (this.config.placesFile || '').split('/').pop(), buildings: [...(this.footprintPlan?.buildings || []), ...frontPlace], low: this.qualityKey === 'low' });
    }
    // [11 Dec, the maps port] moving moments (life.movers): toolbox/life/map-life.js
    try { this.mapLife = sceneLife(this); this.mapLife?.setNight(this._night || 0); } catch (err) { console.warn(`scene life: ${err.message}`); }
    if (this.config.traffic) {
      this.traffic = new HighwayTraffic(this.group, this.route, this.index, this.landscape, this.uniforms, this.qualityKey, this.config.traffic);
      this.traffic.setNight(this._night || 0);
    }
    if (this.config.stillWater) this.landscape.still = this.config.stillWater.map((q) => ({ ...this.proj.toLocal(q.lat, q.lon), r: q.r }));      // [shimanami treatment]
    this.details = new RoadsideDetails(this.group, this.route, this.index, this.landscape, kit, this.uniforms);
    if (this.config.verge && this.landscape.frameAt) this.verge = new Verge(this.group, this.landscape, this.route, this.avenue ? { ...this.config.verge, offAt: (s, side) => { const p = this.avenue.profile(s); return (side < 0 ? p.left : p.right) - 3.5; } } : this.config.verge);
    if (this.config.paving?.length && this.landscape.pavedAt) this.paving = new Paving(this.group, this.landscape, this.route, this.index, this.config.paving, { low: this.qualityKey === 'low' });   // [italy]
    if (this.config.hairpinWalls) this.hairpinWalls = new HairpinWalls(this.group, this.landscape, this.route, this.config.hairpinWalls);   // retaining walls on switchbacks (toolbox/structures)
    // [route polish 4, 18 Dec] country routes: benches, bins, post boxes, café tables … on the towns' sidewalks (toolbox/roadside/street-furniture.js)
    if (this.andenes?.sidewalkM && countryKey(this.config) && this.config.streetFurniture !== false && !this.city && !globalThis.BF_NO_FURNITURE) {
      const id = (this.config.placesFile || '').split('/').pop(), country = countryKey(this.config); let m = null, kits = null; yield { wait: import('./toolbox/roadside/street-furniture.js').then((x) => { m = x; }) };
      if (m.furnitureSet(country, id)) yield { wait: import('./toolbox/city/kit-loader.js').then(({ loadKits }) => loadKits(['models/fronts/street.json'])).then((k) => { kits = k; }, () => {}) };
      if (kits?.names.length) {
        const heightAt = (x, z) => this.heightAt(x, z), trees = this.config.treeRows?.length ? Object.values(planTreeRows(this.config.treeRows, this.route, this.index, heightAt, this.footprintPlan?.buildings, { avenue: this.config.avenue, toLocal: (la, lo) => this.proj.toLocal(la, lo) })).flat() : [];
        const clear = [...trees.map((t) => ({ x: t.x, z: t.z, r: .6 })), ...(this._routePlace || []).map((q) => ({ x: q.x, z: q.z, r: q.clearM ? 2 : .5 })), ...heroPlace.map((q) => ({ x: q.x, z: q.z, r: 4.5 * (q.scale || 1) })),
          ...(this.config.boards || []).filter((b) => b.atM != null).map((b) => { const p = roadFrame(this.route, this.index, b.atM, (b.side === 'left' ? -1 : 1) * (b.lateralM || 5)).position; return { x: p.x, z: p.z, r: 1.6 }; })];
        const list = m.planFurniture({ country, id, andenes: this.andenes, route: this.route, index: this.index, buildings: [...(this.footprintPlan?.buildings || []), ...frontPlace], clear, skip: m.crowded(this.config.raceDay), bridgeAt: (x, z, r) => this.landscape.bridgeAt?.(x, z, r), heightAt });
        if (list.length) this.furniture = new m.StreetFurniture(this.group, kits, list, { low: this.qualityKey === 'low', night: this.config.buildingKit?.dusk || 0 });
      }
    }
    // [km18 finish, 14 Dec] (owner: the fans on the bridge were floating) perches on a placed model: { asset } — stood on that
    // model where it was actually placed (its x, z, turn and the ground under its origin), not on a frame worked out again
    for (const pc of this.config.raceDay?.perches || []) {
      const q = pc.asset && (this._routePlace || []).find((r) => r.asset === pc.asset);
      if (q) pc.anchor = { x: q.x, z: q.z, y: q.yAbs ?? this.landscape.heightAt(q.x, q.z) + (q.y || 0), rot: (q.rot || 0) * Math.PI / 180 };
    }
    // [people v2] what is worn here: by the place, the height, and whether it rains when they come out
    setClimate(climateOf(this.config, this.uniforms.bfWet?.value ?? 0)); setSheets({ half: this.qualityKey === 'low' });
    this._across = this.avenue ? (s) => { const p = this.avenue.profile(s); return Math.max(p.left, p.right); } : null;
    if (this.config.raceDay && this.landscape.frameAt) this.raceDay = new RaceDay(this.group, this.landscape, this.route, this.index, this.uniforms, { ...this.config.raceDay, kerbs: this.config.avenue?.stretches, place: { title: this.config.title, region: this.config.region }, townAt: this._townAt(), ...(countryKey(this.config) ? { cloth: true } : {}), ...(this.avenue ? { acrossM: this._across } : {}) }, this.qualityKey, this.renderer);   // race day (toolbox/life; the renderer bakes the crowd's impostors)
    if (this.raceDay && this.avenue) this.raceDay.setSidewalk(this.avenue);
    if (this.oldTown?.light && this.raceDay) this.oldTown.light.light(this.raceDay.group, { k: .62, up: .1, wrap: .1, pale: .55 });   // [finish pilot] the lanterns' light on the people too
    if (this.config.streetPeople && this.landscape.frameAt) { let m = null; yield { wait: import('./toolbox/life/street-people.js').then((x) => { m = x; }) }; let W = null, walks = null; if (!this.avenue) { yield { wait: import('./toolbox/roadside/walk-profile.js').then((x) => { W = x; }) }; walks = new W.WalkProfile({ config: this.config, route: this.route, index: this.index, frameAt: (s) => this.landscape.frameAt(s), town: this.oldTown, andenes: this.andenes }); }      // [km18 treatment] the walks of an old street
      const crowd = (this.config.raceDay?.crowd || []).filter((c) => (c.perM ?? .3) >= .2); this.streetPeople = new m.StreetPeople(this.group, this.landscape, this.route, this.uniforms.uTime, this.config.streetPeople, this.qualityKey, { wet: this.uniforms.bfWet, spots: walks ? W.standing(this.config.streetPeople.spots, { frameAt: (s) => this.landscape.frameAt(s), topAt: (s, l) => walks.topAt(s, l), heightAt: (x, z) => this.landscape.heightAt(x, z) }) : this.streetList ? m.peopleSpots(this.streetList, this.avenue, { low: this.qualityKey === 'low', crowdAt: (s) => crowd.some((c) => s >= c.fromM && s <= c.toM) }) : [], avenue: this.avenue || walks, crowdAt: (s) => crowd.some((c) => s >= c.fromM && s < c.toM), ...(this.config.streetPeople.oldTown ? { old: this.oldTown } : {}), ...(this.config.streetPeople.smooth ? { buildings: this.footprintPlan?.buildings || [], solids: [...(this.streetList || []), ...(walks ? (this._routePlace || []).filter((q) => this.routeKits?.get?.(q.asset)?.userData.people).map((q) => ({ x: q.x, z: q.z, r: 1.15 })) : []), ...(this.config.greatTrees || []).filter((q) => q.atM != null).map((q) => { const f = this.landscape.frameAt(q.atM), l = (q.side === 'left' ? -1 : 1) * q.lat; return { x: f.x - f.fz * l, z: f.z + f.fx * l, r: q.r * .95 }; })], shape: this._kitShape, land: () => this.drawnLand } : {}) }); this._kitShape = null; if (this.movers?.items.some((q) => q.m.rider)) this.streetPeople.sledges = this.movers; }
    if (this.raceDay && this.andenes) this.raceDay.setSidewalk(this.oldTown || this.avenue ? { topAt: (s, lat) => this.oldTown?.topAt(s, lat) ?? this.avenue?.topAt(s, lat) ?? this.andenes.topAt(s, lat) } : this.andenes);   // [ascenso polish] the crowd on the walks (the walks are built first)
    if (this.config.visitors && this.landscape.frameAt) this.visitors = new Visitors(this.group, this.landscape, this.route, this.index, this.uniforms, this.config.visitors, this.qualityKey, this.config.lookouts || []);
    if (this.config.mountainRoad) {   // tunnels, masonry guardwalls, arches, waterfalls (toolbox/structures)
      // [13 Dec] guardwalls[].openAtBuildingsM: no rail across a house's front — open where a map building stands within that
      // distance of the road's edge (Ascenso: the W-beam passed fincas near 12.5 km)
      let cfg = this.config;
      const GW = [].concat(cfg.mountainRoad.guardwalls || []);
      if (GW.some((g) => g.openAtBuildingsM) && this.footprintPlan?.buildings?.length) {
        const opened = GW.map((g) => {
          if (!g.openAtBuildingsM) return g;
          const gaps = [...(g.gaps || [])];
          for (const b of this.footprintPlan.buildings) {
            if (b.s < g.fromM - 20 || b.s > g.toM + 20) continue;
            const { position: p, right } = roadFrame(this.route, this.index, b.s);
            const lat = (b.x - p.x) * right.x + (b.z - p.z) * right.z;
            if (Math.abs(lat) - 3.5 - (b.r || 4) > g.openAtBuildingsM) continue;
            gaps.push({ fromM: b.s - (b.r || 4) - 8, toM: b.s + (b.r || 4) + 8, side: Math.sign(lat) || 1 });
          }
          return { ...g, gaps };
        });
        cfg = { ...cfg, mountainRoad: { ...cfg.mountainRoad, guardwalls: opened } };
      }
      this.landmarks = new MountainRoad(this.group, this.landscape, this.route, this.index, this.proj, cfg, kit, this.uniforms);
      this.landmarks.setNight(this._night || 0);
    }
    if (this.landscape.city) {
      if (due()) yield;
      const t0 = performance.now();
      // ([osnabrueck] its job is run here either way — in slices, or straight through — so a wait it yields, a city's
      //  scene kits, reaches this job's runner; built straight through, nothing else differs)
      //  (this.city is set once it is built, as before: the frames tick it from then on)
      // [osn detail] a scene with "trimSheet": the trim-sheet atlas loads behind the build (Ultra: its nra too, lazily) — materials/trim-sheet.js
      if (this.config.trimSheet && this.qualityKey !== 'low') { const q = this.qualityKey; installTrimSheet(this.renderer, q).then(() => this.config.heroReliefs && preloadRelief(q)); }   // [osn-v5] the hero atlas too, now
      const city = new CityScene(this.group, this.route, this.index, this.landscape, kit, this.uniforms, this.qualityKey, true);
      if (sliced) this.city = city;
      yield* city.job;   // [F30] (its steps in slices, when sliced)
      if (!sliced) { this.city = city; this.cityMs = Math.round(performance.now() - t0); }   // (areas, PLAN 5.4: what building an area costs)
      this.city.setNight(this._night || 0);
      // [osnabrueck] event day (toolbox/life): closures, the gantry, km boards, banners and the crowd, on the city's ground
      if (this.config.eventDay) this.eventDay = new EventDay(this.group, this.city, this.route, this.index, this.uniforms, this.config.eventDay, this.qualityKey, this.renderer);
    }
    // [subway] a tunnel, its platforms and escalators along the line's underground stretch (toolbox/structures)
    if (this.config.subway && this.config.city?.routeUnderground) this.subway = new Subway(this.group, this.route, this.index, this.config.city, this.uniforms, this.config.subway, this.groundMaterial, this.landscape);
    // [F123] a neighbouring area that rides past the stations on the street draws their headhouses (scene subway.heads)
    else if (this.config.subway?.heads?.length) this.subway = new Subway(this.group, this.route, this.index, { heads: this._subwayHeads(), platforms: this.config.subway.platforms }, this.uniforms, this.config.subway, this.groundMaterial, this.landscape);
    this._lastX = Infinity;
    this.stats.loading = 0;
    this._segmentArches(); this.streetReady = true;
  }

  /** [tokyo, second pass] The race's motorbike, some way ahead of the rider with its lamp lit ("street": { "escort": m ahead }). */
  /** [central park, 19 Dec 2026] The park's ground pieces far off lie behind woods and rises: past these distances they aren't drawn. */
  _cullPark(camera) {
    if ((this._cullT = (this._cullT || 0) + 1) % 12 !== 1) return; const c = camera.position || camera;
    for (const [q, far] of [[this.parkPaths, 560], [this.leafCarpet, 420], [this.avenue, 760], [this.parkEdge, 900]]) for (const m of q?.group.children || []) { const s = m.geometry?.boundingSphere; if (s) m.visible = Math.hypot(s.center.x - c.x, s.center.z - c.z) - s.radius < far; }
  }
  _escort(dt, camera) {
    const q = this._moto, K = this.trafficKit || this.streetKit; if (!q || !K || !this.avenue) return; const c = camera.position || camera, r = this.avenue.road(c.x, c.z); if (!r) return; const end = this.avenue.end; this._motoT = (this._motoT || 0) + dt;
    const want = r.s + this.config.street.escort + 9 * Math.sin(this._motoT * .13); let s = q.s ?? want, d = want - s; if (Math.abs(d) > 90) s = want; else s += d * Math.min(1, dt * 1.4); q.s = s; const m = ((s % end) + end) % end, f = this.landscape.frameAt(Math.min(end - .5, m)); if (!f) return;
    K.move(q, f.x - f.fz * 2.3, f.y + .1, f.z + f.fx * 2.3, Math.atan2(-f.fx, -f.fz) * 180 / Math.PI);
  }
  /** [tokyo, second pass, 19 Dec] Once road, weather and people are there: one asphalt across the street, wet in the rain from kerb to kerb, and the street's light on all that stands in it. */
  lightStreet(world) {
    if (this._carried && this.streetLight) this._carried(this.streetLight, this.config.lanternLight, world.s || 0, world.rider?.group?.position);
    if (this._lanterns && this.streetLight && (this._lanternN = (this._lanternN || 0) + 1) % 40 === 1 && this._lanternN < 500) { this._streetLit = true; this._lanterns(this.streetLight, this, world.engine); if (!world.engine && world.rider?.group) { this.streetLight.light(world.rider.group, { k: .35, up: .05, wrap: .15 }); if (world.road) this.streetLight.light(world.road, { k: .4, up: .05 }); } return; }      // [sleepy hollow treatment] (parts come in one after the other: looked for again over the first seconds)
    if (this._streetLit || !this.streetReady || !this.avenue || !world.road || this.config.road?.one && !this.config.engine2 && world._riderModel === 'loading') return; this._streetLit = true; const L = this.streetLight, wet = this.uniforms.bfWet, mats = new Set(); world.road.traverse((o) => { if (o.material?.isMeshStandardMaterial) mats.add(o.material); });
    if (L && this.config.road?.one && !this.config.engine2) { L.light(this.groundMaterial, { k: 1.15, up: .06, wrap: .12 }); L.light(world.rider.group, { k: .55, up: .05, wrap: .1 }); L.u.uSlK.value *= .62; }   // (the older look: the lawns' snow and the rider stand in the lamps' light as the pavements do)
    if (this.config.road?.one && world.shoulder) world.shoulder.visible = false;   // (its lanes and pavements lie where the old road's gravel edge was: far off it came through them in dark strips)
    for (const m of mats) matchRoad(m, this.config.avenue); if (world.weather) world.weather._wetRoad({ isGroup: true, children: [{ material: this.avenue.surface }] }); if (!L) return;
    for (const m of mats) L.surface(m, wet); L.surface(this.avenue.surface, wet, { damp: !!(world.engine && this.config.road?.one) }); if (this.avenue.gold) L.light(this.avenue.gold, { k: .8, up: .05 }); L.light(this.avenue.paint, { k: .8, up: .05 }); L.light(this.cityBlocks.group, this.duskU ? { k: .8, up: .075 } : { k: .62, up: .17 });
    for (const m of this.glasshouses?.meshes || []) if (m.material?.isMeshStandardMaterial && !m.material.transparent) L.light(m, { k: .75, up: .06, wrap: .15 });
    if (this.oldTown?.lamplit) L.light(this.oldTown.group, { up: .05, ...this.oldTown.lamplit });      // [marrakech treatment] (walls under floodlights)
    if (this.grove) { L.light(this.grove.group, { k: .55, up: .07 }); L.light(this.petalFall.material, { k: .8, up: .1 }); }
    if (this.paving && this.config.cityBlocks.lightPaving) L.light(this.paving.group, { k: .9, up: .05 });      // [cartagena treatment] (a square's own floor under its lamps)
    if (this.streetKit) L.light(this.streetKit.group, { k: this.config.cityBlocks.kitLight ?? .72, up: .12 }); if (this.movers) L.light(this.movers.group, { k: .6, up: .12 }); if (this.drawbridge) L.light(this.drawbridge.group, { k: .6, up: .12 }); for (const g of [this.raceDay?.group, this.streetPeople?.group, ...(this._ownFx || []).map((q) => q.people)]) if (g) L.light(g, { k: this.config.cityBlocks.peopleLight ?? .62, up: .1, wrap: .1, pale: .55 }); if (this.streetPeople) this.streetPeople.light = (o) => L.light(o, { k: .7, up: .1 }); for (const g of [this.placed?.group, this.verge?.group, this.boards?.group]) if (g) L.light(g, { k: .7, up: .14 });
  }
  /** [11 Dec, segments on every map] The timed segments' gantries (toolbox/roadside/segment-arches.js) from the route's
   *  segments file (routes/cities/<scene>-segments.json, tools/segments/build_segments.mjs), when it has one — built
   *  behind the scene (a small fetch); race day's own summit banners and finish keep their places. */
  _segmentArches() {
    const id = sceneIdOf(this.route);
    if (!id) return;
    import('./toolbox/roadside/segment-arches.js').then(async ({ SceneSegmentArches, loadSegmentsFile }) => {
      const doc = await loadSegmentsFile(id);
      if (!doc?.segments?.length || this.disposed || !this.landscape.frameAt) return;
      const rd = this.config.raceDay, skipM = rd ? [...(rd.kom || []).map((k) => k.atM), rd.finishM ?? (this.route.turnS || this.route.total) - 40] : []; skipM.push(...(this.config.noGantryM || []));
      this.segmentArches = new SceneSegmentArches(this.group, this.landscape, doc, { skipM, acrossM: this._across, skipStartM: this.config.noStartGantryM || [] });
    }).catch(() => {});
  }

  /** [F123] The scene's subway.heads (another area's stations seen from the street): each a short piece of the subway
   *  line (its 10 m samples from s0, the app's own heights) as a route and index of its own, in the city's frame. */
  _subwayHeads() {
    return this._heads ||= this.config.subway.heads.map((h) => {
      const n = h.pts.length, dist = new Float64Array(n), lat = new Float64Array(n), lon = new Float64Array(n), ele = new Float64Array(n);
      h.pts.forEach(([la, lo, z], k) => { dist[k] = k * 10; lat[k] = la; lon[k] = lo; ele[k] = z; });
      const route = { dist, lat, lon, ele, total: (n - 1) * 10, closed: false, scene: { roadAlign: { curve: true } } };
      return { name: h.name, dir: h.dir, fromM: h.fromM, toM: h.toM, s0: h.s0, route, index: makeRouteIndex(route, this.proj) };
    });
  }

  /** [subway] Does a ground patch lie over (or within 40 m of) an underground stretch of the line? Its skirts stay
   *  shallow there: the usual 20 m curtains would hang into the tunnel. */
  _overTunnel(x, z, size) {
    const U = this.config.city?.routeUnderground;
    if (!U?.length && !this.config.subway?.heads?.length) return false;
    if (!this._tunnelPts) {
      this._tunnelPts = [];
      const d = this.route.dist;
      if (U?.length) {
        for (let i = 0; i < d.length && d[i] <= (this.route.turnS || this.route.total); i++) if (U.some((u) => d[i] >= u.fromM - 20 && d[i] <= u.toM + 20)) this._tunnelPts.push([this.index.xs[i], this.index.zs[i]]);
      } else for (const h of this._subwayHeads()) for (let i = 0; i < h.index.xs.length; i++) this._tunnelPts.push([h.index.xs[i], h.index.zs[i]]);   // [F123] a headhouse's shaft
    }
    const m = 40;
    return this._tunnelPts.some(([px, pz]) => px > x - m && px < x + size + m && pz > z - m && pz < z + size + m);
  }

  /** Ground carries the vista kit's road-cut / fire-scar attribute (mountain scenes with rock cuts or burns). */
  _vkAttr() { return !!(this.vista && this.landscape.mountain && (this.vista.rock?.cuts || this.landscape.burnAt)); }

  _setCanopyStart() {
    // the canopy shell rises where the last tier of real trees ends
    this.canopyUniform.value.x = this.quality.forestRange * TILE_M - 150;
  }

  /** A regional pack's models join the kit: near, far (-lod/-far) and soft ground-cover materials shared by all. */
  _addPack(kit, { make, category, decorateNear }) {
    const geos = withTrunks(this.config.trees?.trunks || null, () => make({ fall: this.config.season === 'fall', smooth: !!this.lookKey }));   // ([trunks v2, 20 Dec] the pack's trees on the trunk kit when the scene asks)
    const near = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .95 });
    // a pack can give its near trees a surface shader (northern-rockies: bark, foliage clumps, aspen flutter, moss)
    if (decorateNear) decorateNear(near, this.uniforms);
    const far = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1 });   // [one lighting model] PBR: lit by the sky environment
    const soft = decorateSceneryMaterial(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .98, side: THREE.DoubleSide }), 'groundcover', this.uniforms);
    const first = !this.kitMaterials;
    (this.kitMaterials ||= []).push(near, far, soft);
    // [route polish 5] flowers on a country route: the rawest reds, oranges and yellows a step calmer (12 routes: "a raw, strong colour")
    if (countryKey(this.config)) for (const [name, g] of Object.entries(geos)) if (category[name] === 'groundcover') softenFlowers(g);
    (this._softMats ||= new Set()).add(soft);
    for (const [name, geometry] of Object.entries(geos)) {
      const material = category[name] === 'groundcover' ? soft : /-(lod|far)$/.test(name) ? far : near;
      kit.assets[name] = { geometry, material };
    }
    if (!first) return;   // several packs: one dispose for all their materials
    const dispose = kit.dispose;
    kit.dispose = () => { dispose(); this.kitMaterials.forEach((m) => m.dispose()); };
  }

  _makeShadows() {
    const canvas = document.createElement('canvas'); canvas.width = canvas.height = 32;
    const ctx = canvas.getContext('2d');
    const gradient = ctx.createRadialGradient(16, 16, 1, 16, 16, 15);
    gradient.addColorStop(0, 'rgba(27,48,31,.28)'); gradient.addColorStop(1, 'rgba(27,48,31,0)');
    ctx.fillStyle = gradient; ctx.fillRect(0, 0, 32, 32);
    const geometry = new THREE.PlaneGeometry(1, 1); geometry.rotateX(-Math.PI / 2);
    const material = new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(canvas), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 });
    this.shadowAsset = { geometry, material };
  }

  _makeRoadside() {
    this.roadside = buildGuardrail(this.config, this.route, this.index, this.landscape);   // toolbox/roadside/guardrail.js
    this.group.add(this.roadside);
  }

  _makeClouds() {
    // Soft, unlit billboards: shaded spheres read as grey boulders hanging in the sky.
    // A five-puff blob: the peak caps' texture (mountain scenes only)
    const blob = () => {
      const canvas = document.createElement('canvas'); canvas.width = 128; canvas.height = 64;
      const ctx = canvas.getContext('2d');
      for (const [x, y, r, a] of [[64, 36, 30, .9], [40, 40, 22, .75], [88, 40, 24, .75], [52, 28, 20, .6], [78, 27, 18, .6]]) {
        const g = ctx.createRadialGradient(x, y, 1, x, y, r);
        g.addColorStop(0, `rgba(255,255,255,${a})`); g.addColorStop(1, 'rgba(255,255,255,0)');
        ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 64);
      }
      const texture = new THREE.CanvasTexture(canvas); texture.colorSpace = THREE.SRGBColorSpace;
      return texture;
    };
    // one draw call for the whole ring: camera-facing quads drawn by a small shader (was a Sprite each)
    // vista kit: cartoon cumulus (four shapes in one texture), lower and closer, so they sit among the peaks;
    // elsewhere four soft heaps (the five-puff blob above is kept for the peak caps)
    const C = this.vista?.clouds, atlas = makeSoftCloudAtlas();   // [fidelity2, user 6 Dec: realistic sky, soft clouds] the soft shapes for the vista kit's clouds too (was the cartoon cumulus)
    const rand = randomSequence(1101);
    const base = C ? (C.baseM ?? this.route.maxEle + 900) : Math.max(1800, this.route.maxEle + 1100);
    const centers = [], corners = [], sizes = [], cells = [], idx = [];
    // [7.3] Not polka dots: the clouds were one shape each, the same size on screen (size grew with
    // distance) and spread evenly round the sky (golden-angle steps). Now they gather in groups of 1–4
    // that overlap into bigger formations at random bearings, with open sky between, and their sizes vary
    // a lot (a few big ones, many small). Same number of quads: no extra cost.
    const n = C ? C.count : 26;
    for (let i = 0; i < n;) {
      const group = Math.min(n - i, 1 + Math.floor(rand() * 4));
      const angle = rand() * Math.PI * 2, radius = C ? C.minM + rand() * (C.maxM - C.minM) : 9000 + rand() * 7000;
      const scale = .55 + Math.pow(rand(), 2) * 1.3;   // the group's size: mostly modest, now and then a big one
      const y0 = base + rand() * (C ? C.spanM : 900);
      let along = 0;
      for (let g = 0; g < group; g++, i++) {
        const w = (C ? (900 + rand() * 1400) * radius / 10000 : 2000 + rand() * 2400) * scale * (g ? .55 + rand() * .5 : 1);
        const h = w * (C ? .5 : .42 + rand() * .14), k = centers.length / 3;
        // members step sideways along the ring, overlapping the one before by about a third
        if (g) along += (rand() < .5 ? -1 : 1) * w * (.45 + rand() * .3);
        const a = angle + along / radius, r = radius * (1 + (rand() - .5) * .08);
        const c = [Math.cos(a) * r, y0 + (rand() - .5) * h * .35, Math.sin(a) * r];
        const cell = atlas.cells[Math.floor(rand() * 4)];
        for (const [u, v] of [[-.5, -.5], [.5, -.5], [.5, .5], [-.5, .5]]) { centers.push(...c); corners.push(u, v); sizes.push(w, h); cells.push(...cell); }
        idx.push(k, k + 1, k + 2, k, k + 2, k + 3);
      }
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(centers, 3));
    geo.setAttribute('aCorner', new THREE.Float32BufferAttribute(corners, 2));
    geo.setAttribute('aSize', new THREE.Float32BufferAttribute(sizes, 2));
    geo.setAttribute('aCell', new THREE.Float32BufferAttribute(cells, 2));
    geo.setIndex(idx);
    const material = new THREE.ShaderMaterial({
      uniforms: { map: { value: atlas.texture }, color: { value: new THREE.Color('#ffffff') }, opacity: { value: C ? .97 : .85 },
        uCellSize: { value: new THREE.Vector2(...atlas.cellSize) } },
      transparent: true, depthWrite: false, fog: false,
      vertexShader: `
        #include <common>
        #include <logdepthbuf_pars_vertex>
        attribute vec2 aCorner; attribute vec2 aSize; attribute vec2 aCell; uniform vec2 uCellSize; varying vec2 vUv;
        void main() {
          vUv = aCell + (aCorner + .5) * uCellSize;
          vec4 mvPosition = modelViewMatrix * vec4(position, 1.);
          mvPosition.xy += aCorner * aSize;
          gl_Position = projectionMatrix * mvPosition;
          #include <logdepthbuf_vertex>
        }`,
      fragmentShader: `
        #include <common>
        #include <logdepthbuf_pars_fragment>
        uniform sampler2D map; uniform vec3 color; uniform float opacity; varying vec2 vUv;
        void main() {
          #include <logdepthbuf_fragment>
          vec4 t = texture2D(map, vUv);
          gl_FragColor = vec4(color * t.rgb, t.a * opacity);
          if (gl_FragColor.a < .005) discard;
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }`,
    });
    // `color` mirrors SpriteMaterial's, so night can tint it
    Object.defineProperty(material, 'color', { get: () => material.uniforms.color.value });
    this.clouds = new THREE.Mesh(geo, material); this.clouds.name = 'clouds';
    this.clouds.frustumCulled = false; this.clouds.renderOrder = -1;
    this.group.add(this.clouds);
    if (this.landscape.mountain) this._makePeakClouds(blob());
  }

  // Mountains: cloud caps that hang on the summits and drift through the cirques (weather "clouds" and "rain")
  _makePeakClouds(texture) {
    const T = this.landscape.terrain, rand = randomSequence(2207);
    const end = this.route.turnIdx || this.index.xs.length - 1;
    let minX = Infinity, maxX = -Infinity, minZ = Infinity, maxZ = -Infinity;
    for (let i = 0; i <= end; i += 20) { minX = Math.min(minX, this.index.xs[i]); maxX = Math.max(maxX, this.index.xs[i]); minZ = Math.min(minZ, this.index.zs[i]); maxZ = Math.max(maxZ, this.index.zs[i]); }
    const peaks = [];
    for (let x = minX - 7000; x <= maxX + 7000; x += 450) for (let z = minZ - 7000; z <= maxZ + 7000; z += 450) {
      const h = T.at(x, z);
      if (h < (this.config.snowLineM || 2250) + 50) continue;
      let top = true;
      for (let k = 0; k < 8 && top; k++) if (T.at(x + Math.cos(k * .785) * 700, z + Math.sin(k * .785) * 700) > h) top = false;
      if (top) peaks.push({ x, z, h });
    }
    // one draw call: camera-facing quads drawn by a small shader (a Sprite per cloud would be one call each)
    const centers = [], corners = [], sizes = [], phases = [], idx = [];
    for (const p of peaks) for (let k = 0; k < 3; k++) {
      const w = 700 + rand() * 900, h = w * (.34 + rand() * .14), cx = p.x + (rand() - .5) * 600, cy = p.h - 120 + rand() * 260, cz = p.z + (rand() - .5) * 600, ph = rand() * 6.28;
      const base = centers.length / 3;
      for (const [u, v] of [[-.5, -.5], [.5, -.5], [.5, .5], [-.5, .5]]) { centers.push(cx, cy, cz); corners.push(u, v); sizes.push(w, h); phases.push(ph); }
      idx.push(base, base + 1, base + 2, base, base + 2, base + 3);
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(centers, 3));
    geo.setAttribute('aCorner', new THREE.Float32BufferAttribute(corners, 2));
    geo.setAttribute('aSize', new THREE.Float32BufferAttribute(sizes, 2));
    geo.setAttribute('aPhase', new THREE.Float32BufferAttribute(phases, 1));
    geo.setIndex(idx); geo.computeBoundingSphere(); geo.boundingSphere.radius += 1500;
    this.peakUniforms = { ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog), map: { value: texture }, uTime: this.uniforms.uTime,
      bfOpacity: { value: 0 }, bfColor: { value: new THREE.Color('#f4f5f6') }, bfDrop: { value: 0 } };
    this.peakMaterial = new THREE.ShaderMaterial({
      uniforms: this.peakUniforms, transparent: true, depthWrite: false, fog: true,
      vertexShader: `
        #include <common>
        #include <logdepthbuf_pars_vertex>
        #include <fog_pars_vertex>
        attribute vec2 aCorner; attribute vec2 aSize; attribute float aPhase; uniform float uTime; uniform float bfDrop; varying vec2 vUv;
        void main() {
          vUv = aCorner + .5;
          vec3 c = position + vec3(sin(uTime * .02 + aPhase) * 120., -bfDrop, cos(uTime * .017 + aPhase) * 90.);
          vec4 mvPosition = modelViewMatrix * vec4(c, 1.);
          mvPosition.xy += aCorner * aSize;
          gl_Position = projectionMatrix * mvPosition;
          #include <logdepthbuf_vertex>
          #include <fog_vertex>
        }`,
      fragmentShader: `
        #include <common>
        #include <logdepthbuf_pars_fragment>
        #include <fog_pars_fragment>
        uniform sampler2D map; uniform float bfOpacity; uniform vec3 bfColor; varying vec2 vUv;
        void main() {
          #include <logdepthbuf_fragment>
          vec4 t = texture2D(map, vUv);
          gl_FragColor = vec4(bfColor * t.rgb, t.a * bfOpacity);
          if (gl_FragColor.a < .01) discard;
          #include <colorspace_fragment>
          #include <fog_fragment>
        }`,
    });
    this.peakClouds = new THREE.Mesh(geo, this.peakMaterial); this.peakClouds.name = 'peak clouds'; this.peakClouds.visible = false; this.peakClouds.renderOrder = 4;
    this.group.add(this.peakClouds);
  }

  /** Weather: how much cloud hangs on the peaks (0 none, 1 broken caps, >1 low and heavy in the rain). */
  setPeakClouds(amount, rain = 0) {
    if (!this.peakClouds) return;
    this.peakUniforms.bfOpacity.value = Math.min(.92, amount * .75);
    this.peakUniforms.bfColor.value.set(rain > .3 ? '#c9ced2' : '#f4f5f6');
    this.peakClouds.visible = amount > .02;
    this.peakUniforms.bfDrop.value = rain * 160;
  }

  /** A city's rivers as the fog bank's "shore": distance to the water (R) and ground height (G). */
  _makeRiverMask() {
    const R = this.landscape.fogField(), data = new Uint16Array(R.nx * R.nz * 2);
    for (let k = 0; k < R.field.length; k++) { data[k * 2] = THREE.DataUtils.toHalfFloat(R.field[k]); data[k * 2 + 1] = THREE.DataUtils.toHalfFloat(R.ground[k]); }
    const texture = new THREE.DataTexture(data, R.nx, R.nz, THREE.RGFormat, THREE.HalfFloatType);
    texture.magFilter = texture.minFilter = THREE.LinearFilter; texture.needsUpdate = true;
    this.shoreTexture = texture;
    this.shoreBox = new THREE.Vector4(R.x0, R.z0, (R.nx - 1) * R.dx, (R.nz - 1) * R.dz);
  }

  /** Real coast: the shoreline distance (R) and ground height (G) as a texture for the water shader. */
  _makeShoreTexture() {
    const S = this.landscape.shore, T = this.landscape.terrain;
    // ([alp memory] a long route's field is big — Alpe d'Huez 6.9 M cells, 26 MB as this texture: past 4 M cells every
    //  other cell (32 m; the water's shallows and the valley fog read it smoothly filtered), and the CPU copy dropped
    //  once it's on the GPU — nothing reads it back)
    const st = S.nx * S.nz > 4e6 ? 2 : 1, nx = Math.ceil(S.nx / st), nz = Math.ceil(S.nz / st);
    const data = new Uint16Array(nx * nz * 2);
    for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) {
      const si = Math.min(S.nx - 1, i * st), sj = Math.min(S.nz - 1, j * st), k = j * nx + i;
      // ([pico, 13 Dec] a lake within water.lakeReachM but outside the shore box leaves the field at its 1e9 "no shore"
      //  everywhere: past half-float range, and three warns once per cell — millions of warnings stalled the load. Clamped
      //  to ±60 km: still "far" to every shader that reads it, so the picture is unchanged)
      data[k * 2] = THREE.DataUtils.toHalfFloat(Math.max(-6e4, Math.min(6e4, S.field[sj * S.nx + si])));
      data[k * 2 + 1] = THREE.DataUtils.toHalfFloat(T.at(S.x0 + si * S.cell, S.z0 + sj * S.cell));
    }
    const texture = new THREE.DataTexture(data, nx, nz, THREE.RGFormat, THREE.HalfFloatType);
    texture.magFilter = texture.minFilter = THREE.LinearFilter; texture.needsUpdate = true;
    texture.onUpdate = () => { texture.image.data = null; texture.onUpdate = null; };
    this.shoreTexture = texture;
    this.shoreBox = new THREE.Vector4(S.x0, S.z0, (nx - 1) * st * S.cell, (nz - 1) * st * S.cell);
    return { texture, box: this.shoreBox };
  }

  _makeOcean() {
    const shore = this.landscape.real ? this._makeShoreTexture() : null;
    const material = makeSeaMaterial(this.landscape, this.uniforms, this.config.palette.water, this.config.palette.shallowWater, shore);
    this.ocean = new THREE.Mesh(new THREE.PlaneGeometry(160000, 160000), material);
    this.ocean.rotation.x = -Math.PI / 2;
    this.ocean.position.y = .05;
    this.ocean.name = 'Sea';
    this.ocean.visible = this.landscape.hasOcean !== false;
    // drawn after the land: with a normal depth buffer the GPU then skips the (costly) water under hills
    this.ocean.renderOrder = 1;
    this.group.add(this.ocean);
    this.lakeMeshes = [];
    if (this.landscape.gridLakes) this._makeGridLakes();
    if (this.landscape.real) return;   // surf and shallows come from the shoreline texture
    // White surf follows the authored coastline rather than the road.
    const pos = [], idx = [];
    const start = this.landscape.coast[0].z - 6000, end = this.landscape.coast.at(-1).z + 6000;
    for (let z = start, i = 0; z <= end; z += 25, i++) {
      const x = this.landscape.coastX(z);
      pos.push(x - 5 - Math.sin(z / 37) * 2, .22, z, x + 1, .22, z);
      if (i) { const a = (i - 1) * 2; idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); }
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setIndex(idx); geo.computeVertexNormals();
    this.surf = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: '#e1ead4', transparent: true, opacity: .28, side: THREE.DoubleSide }));
    this.group.add(this.surf);
    this.surf.visible = this.landscape.hasOcean !== false;
    this.lakeMeshes = [];
    if (this.landscape.terrain) this._makeTerrainLakes();
    for (const lake of this.landscape.lakes || []) {
      const mesh = new THREE.Mesh(new THREE.CircleGeometry(1, 96), material);
      mesh.rotation.x = -Math.PI / 2; mesh.scale.set(lake.rx, lake.rz, 1);
      mesh.position.set(lake.x, lake.level, lake.z); mesh.name = lake.name;
      if (!mesh.material.transparent) mesh.renderOrder = 1;   // after the land (see the sea)
      this.lakeMeshes.push(mesh); this.group.add(mesh);
    }
  }

  // Real lakes from the baked shoreline: water drawn on the terrain grid, in ~800 m chunks so the
  // chunks beyond the hand-off can give way to the real horizon (whose aerial photos show the same lakes).
  _makeTerrainLakes() {
    const t = this.landscape.terrain, meta = this.config.terrainData, W = meta.width, H = meta.height, g = meta.grid;
    const water = this.config.water || {};
    const material = makeLakeWaterMaterial(this.uniforms, this.config.palette.water, water.shallowWater || this.config.palette.shallowWater, this.config.palette.canopy);
    this.mistOpacity = { value: 0 };
    this.mistMaterial = makeLakeMistMaterial(this.uniforms, this.mistOpacity);
    this.lakeMaterial = material; if (water.mirror != null) material.uniforms.bfMirror.value = water.mirror;
    const nw = this.landscape.terrain.bounds, dx = (nw.maxX - nw.minX) / (W - 1), dz = (nw.maxZ - nw.minZ) / (H - 1);
    const levels = new Map(t.lakes.map((l) => [l.id, l.level]));
    const CH = 26;   // cells per chunk side (~800 m)
    const reach = (this.config.water?.nearRouteM ?? 3000);
    // "Within reach of the road" uses a coarse index (the 40 m road index scans ~26,000 grid cells per
    // query at this range, which froze the page for minutes on Route 28). Whole chunks clearly inside or
    // outside the reach are settled from their centre; only chunks straddling the edge test each cell.
    const coarse = makeRouteIndex(this.route, this.proj, Math.max(200, reach / 2));
    const near = (x, z, r) => coarse.nearest(x, z, r);
    const halfDiag = Math.hypot(CH * dx, CH * dz) / 2;
    for (let cj = 0; cj < H - 1; cj += CH) for (let ci = 0; ci < W - 1; ci += CH) {
      const ccx = nw.minX + Math.min(ci + CH / 2, W - 1) * dx, ccz = nw.minZ + Math.min(cj + CH / 2, H - 1) * dz;
      const hit = near(ccx, ccz, reach + halfDiag);
      if (!hit) continue;   // the whole chunk is beyond reach
      const allNear = hit.d + halfDiag <= reach;
      const pos = [], shore = [], idx = [], vid = new Map();
      const vert = (i, j, level) => {
        const key = j * W + i;
        if (vid.has(key)) return vid.get(key);
        const x = nw.minX + i * dx, z = nw.minZ + j * dz;
        pos.push(x, level + .12, z); shore.push(g.sdf[key] / 10);
        vid.set(key, pos.length / 3 - 1); return pos.length / 3 - 1;
      };
      for (let j = cj; j < Math.min(H - 1, cj + CH); j++) for (let i = ci; i < Math.min(W - 1, ci + CH); i++) {
        const k = j * W + i, corners = [k, k + 1, k + W, k + W + 1];
        if (!corners.some((c) => g.sdf[c] < 0)) continue;
        const id = corners.map((c) => g.ids[c]).find((v) => v) || 0, level = levels.get(id);
        if (level == null) continue;
        const cx = nw.minX + (i + .5) * dx, cz = nw.minZ + (j + .5) * dz;
        if (!allNear && !near(cx, cz, reach)) continue;
        const a = vert(i, j, level), b = vert(i + 1, j, level), c = vert(i, j + 1, level), d = vert(i + 1, j + 1, level);
        idx.push(a, c, b, b, c, d);
      }
      if (!idx.length) continue;
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      geo.setAttribute('aShore', new THREE.Float32BufferAttribute(shore, 1));
      geo.setIndex(idx); geo.computeBoundingSphere();
      const mesh = new THREE.Mesh(geo, material); mesh.name = 'Lake'; mesh.receiveShadow = false;
      mesh.userData.r = geo.boundingSphere.radius; mesh.userData.c = geo.boundingSphere.center;
      if (!mesh.material.transparent) mesh.renderOrder = 1;   // after the land (see the sea)
      this.lakeMeshes.push(mesh); this.group.add(mesh);
      const mist = new THREE.Mesh(geo, this.mistMaterial); mist.position.y = 1.6; mist.name = 'Lake mist'; mist.renderOrder = 2;
      mist.userData = mesh.userData; mist.visible = false;
      (this.mistMeshes ||= []).push(mist); this.group.add(mist);
    }
  }

  // Mountain lakes (build_terrain_grid.py "lakes" mode): water at each lake's own level on the 20 m lake
  // raster, in ~800 m chunks so they cull; the shore distance shades shallows and the far-shore treeline.
  _makeGridLakes() {
    const L = this.landscape.gridLakes, shore = this.landscape.shore, water = this.config.water || {};
    const material = makeLakeWaterMaterial(this.uniforms, this.config.palette.water, water.shallowWater || this.config.palette.shallowWater, this.config.palette.canopy || this.config.palette.forest);
    this.mistOpacity = { value: 0 };
    this.mistMaterial = makeLakeMistMaterial(this.uniforms, this.mistOpacity);
    this.lakeMaterial = material; if (water.mirror != null) material.uniforms.bfMirror.value = water.mirror;
    const W = L.nx, H = L.ny, B = water.lakeBlock ?? 0, CH = B ? 480 : 120, done = B ? new Uint8Array(W * H) : null;   // ~2.4 km chunks: the lakes are big and flat, few draw calls
    const lakeOf = (k) => L.byId.get(L.ids[k]);
    for (let cj = 0; cj < H - 1; cj += CH) for (let ci = 0; ci < W - 1; ci += CH) {
      const pos = [], sh = [], idx = [], vid = new Map();
      const vert = (i, j, level) => {
        const key = j * W + i;
        if (vid.has(key)) return vid.get(key);
        const x = L.x0 + i * L.dx, z = L.z0 + j * L.dz;
        pos.push(x, level + .12, z); sh.push(shore.sample(x, z) ?? -60);
        vid.set(key, pos.length / 3 - 1); return pos.length / 3 - 1;
      };
      for (let j = cj; j < Math.min(H - 1, cj + CH); j++) for (let i = ci; i < Math.min(W - 1, ci + CH); i++) {
        const k = j * W + i, corners = [k, k + 1, k + W, k + W + 1];
        if (done?.[k]) continue;
        const lake = corners.map(lakeOf).find(Boolean);
        if (!lake) continue;
        // ([kyoto] water.lakeBlock: a fine raster's open water goes into squares of so many cells, its shore keeps the small ones)
        if (B && (i - ci) % B === 0 && (j - cj) % B === 0 && i + B < W && j + B < H && i + B <= ci + CH && j + B <= cj + CH) {
          let whole = true;
          for (let v = 0; whole && v <= B; v++) for (let u = 0; u <= B; u++) if (L.ids[k + v * W + u] !== L.ids[k] || !L.ids[k]) { whole = false; break; }
          if (whole) {
            for (let v = 0; v < B; v++) done.fill(1, k + v * W, k + v * W + B);
            const a = vert(i, j, lake.level), b = vert(i + B, j, lake.level), c = vert(i, j + B, lake.level), d = vert(i + B, j + B, lake.level);
            idx.push(a, c, b, b, c, d); continue;
          }
        }
        // ([hh dam] not over a gorge below a dam: a 20 m lake cell straddling the dam reached out over the drop)
        if (this.landscape.baseHeight && this.landscape.baseHeight(L.x0 + (i + .5) * L.dx, L.z0 + (j + .5) * L.dz) < lake.level - 25) continue;
        const a = vert(i, j, lake.level), b = vert(i + 1, j, lake.level), c = vert(i, j + 1, lake.level), d = vert(i + 1, j + 1, lake.level);
        idx.push(a, c, b, b, c, d);
      }
      if (!idx.length) continue;
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      geo.setAttribute('aShore', new THREE.Float32BufferAttribute(sh, 1));
      geo.setIndex(idx); geo.computeBoundingSphere();
      const mesh = new THREE.Mesh(geo, material); mesh.name = 'Lake'; mesh.receiveShadow = false;
      mesh.userData.r = geo.boundingSphere.radius; mesh.userData.c = geo.boundingSphere.center;
      if (!mesh.material.transparent) mesh.renderOrder = 1;   // after the land (see the sea)
      this.lakeMeshes.push(mesh); this.group.add(mesh);
      const mist = new THREE.Mesh(geo, this.mistMaterial); mist.position.y = 1.6; mist.name = 'Lake mist'; mist.renderOrder = 2;
      mist.userData = mesh.userData; mist.visible = false;
      (this.mistMeshes ||= []).push(mist); this.group.add(mist);
    }
  }

  /** [km18 realism, 13 Dec] The road on past the stage's end (roadStub): 7 m of asphalt, a double yellow centre line, white
   *  edges, on the last grade, never under the ground. One mesh. */
  _buildStub() {
    const S = this._stub, cv = document.createElement('canvas'); cv.width = 64; cv.height = 256;
    const g = cv.getContext('2d'); const plain = this.config.roadStub.markings === 'none'; g.fillStyle = plain ? '#5d5853' : '#505257'; g.fillRect(0, 0, 64, 256);      // ([pico de águila treatment] 'none': a narrow country road without lines, worn as the one that leads to it)
    for (let i = 0; i < 900; i++) { const v = 70 + Math.random() * 25; g.fillStyle = `rgb(${v},${v},${v + 3})`; g.fillRect(Math.random() * 64, Math.random() * 256, 1, 1); }
    if (plain); else if (S.white) { g.fillStyle = '#d8d8d2'; g.fillRect(31, 0, 1.4, 90); } else { g.fillStyle = '#d9b02a'; g.fillRect(30, 0, 1.2, 256); g.fillRect(33, 0, 1.2, 256); }
    if (!plain) { g.fillStyle = '#d8d8d2'; g.fillRect(3, 0, 1.2, 256); g.fillRect(60, 0, 1.2, 256); }
    const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.wrapT = THREE.RepeatWrapping; tex.anisotropy = 8;
    const pos = [], uv = [], idx = [], W = plain ? 3.3 : 3.5, n = S.path ? S.path.length - 1 : Math.floor(S.L / 3);
    let rx = -S.fz, rz = S.fx;
    for (let d = 0, k = 0; k <= n; d += 3, k++) {
      const p = S.path?.[k], cx = p ? p.x : S.x + S.fx * d, cz = p ? p.z : S.z + S.fz * d, line = S.y + S.g * d;
      if (p && k) { const a = S.path[k - 1], b = S.path[Math.min(n, k + 1)], l = Math.hypot(b.x - a.x, b.z - a.z) || 1; rx = -(b.z - a.z) / l; rz = (b.x - a.x) / l; }
      for (const side of [-1, 1]) {
        const x = cx + rx * W * side, z = cz + rz * W * side, y = Math.max(line, this.landscape.heightAt(x, z) + .04) + .02;
        pos.push(x, y, z); uv.push(side < 0 ? 0 : 1, d / 14);
      }
      if (k) { const a = (k - 1) * 2; idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); }
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); geo.setIndex(idx); geo.computeVertexNormals();
    const mesh = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: tex, roughness: .92, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -1 }));
    mesh.name = 'Road on past the end'; mesh.receiveShadow = true; this.group.add(mesh);
  }

  /** Morning mist on the lakes, a little at golden hour. */
  setTime(key) {
    this._timeKey = key;   // ([11 Dec] the moments' time of day: toolbox/life/map-life.js)
    if (!this.mistOpacity) return;
    const mist = this.config.atmosphere?.lakeMist ?? 0;
    this.mistOpacity.value = mist * ({ morning: 1, golden: .55 }[key] || 0);
    for (const m of this.mistMeshes || []) m.visible = this.mistOpacity.value > 0;
  }

  /** Inside the river cave (scene "riverCave") nothing grows. [ninhbinh treatment] */
  _inCave(x, z) { const C = this.config.riverCave; if (!C) return false; const h = this.index.nearest(x, z, 30), s = h ? this.route.dist[h.i] : -1; return s > C.fromM && s < C.toM; }
  /** The floor's colour in the mapped woods (treeRows plots with "ground"), or null. */
  _woodFloor(x, z) {
    if (this._woods === undefined) { const C = 14, set = new Map(); for (const w of this.config.treeRows || []) if (w.ring && w.ground) { const col = new THREE.Color(w.ground), P = w.ring.map(([a, b]) => this.proj.toLocal(a, b)), zs = P.map((p) => p.z), z1 = Math.max(...zs);
      for (let r = Math.floor(Math.min(...zs) / C); r <= z1 / C; r++) { const zc = (r + .5) * C, X = []; for (let i = 0, j = P.length - 1; i < P.length; j = i++) if (P[i].z > zc !== P[j].z > zc) X.push(P[i].x + (zc - P[i].z) / (P[j].z - P[i].z) * (P[j].x - P[i].x)); X.sort((a, b) => a - b); for (let i = 0; i + 1 < X.length; i += 2) for (let q = Math.round(X[i] / C); q < Math.round(X[i + 1] / C); q++) set.set(`${q},${r}`, col); } }
      this._woods = set.size ? { C, set } : null; }
    return this._woods ? this._woods.set.get(`${Math.floor(x / this._woods.C)},${Math.floor(z / this._woods.C)}`) || null : null;
  }

  _makeLandmarks() {
    for (const landmark of this.landscape.landmarks) {
      const asset = this.kit.assets[landmark.asset];
      if (!asset) continue;
      const fitted = ['bridge', 'viaduct'].includes(landmark.asset) ? fitBridgeToRoad(asset.geometry, this.route, this.index, landmark) : null;
      if (fitted) this.landmarkGeometries.add(fitted);
      const mesh = new THREE.Mesh(fitted || asset.geometry, asset.material);
      const forward = new THREE.Vector3(landmark.fx, landmark.slope, landmark.fz).normalize();
      const right = new THREE.Vector3(forward.z, 0, -forward.x).normalize();
      const up = forward.clone().cross(right).normalize();
      if (!fitted) {
        mesh.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(right, up, forward));
        mesh.position.set(landmark.x, landmark.y, landmark.z);
      }
      mesh.name = landmark.name;
      mesh.castShadow = mesh.receiveShadow = true;
      mesh.userData.road = !!fitted;
      (fitted || asset.geometry).computeBoundingSphere?.();
      mesh.userData.r = ((fitted || asset.geometry).boundingSphere?.radius || 0) * Math.max(mesh.scale.x, mesh.scale.z);
      (this.landmarkMeshes ||= []).push(mesh);
      this.group.add(mesh);
    }
  }

  _makePatch(x, z, size) { return runJob(this._patchJob(x, z, size)); }

  /** A ground patch, built a row at a time (yields between rows so the ride can spread it over frames). */
  *_patchJob(x, z, size) {
    // the finest (96 m) patches: 16 cells (6 m); the scene can ask for finer ground where the road turns back on itself
    const fine = size <= 96 && this.config.groundMesh?.fineCells && this.landscape.fineGroundAt?.(x + 1, z + 1);
    const S = fine ? this.config.groundMesh.fineCells : 16, N = S + 1;
    const positions = [], colors = [], indices = [], normals = [], realH = [], canopy = [], vk = [];
    const vkOn = this._vkAttr();
    const c = new THREE.Color();
    const P = this.palette;
    const floor = this.forestLayout && P.forestFloor;
    const real = this.farOn && this.realHeightAt;
    for (let j = 0; j <= S; j++) for (let i = 0; i <= S; i++) {
      const px = x + size * i / S, pz = z + size * j / S;
      const y = this.heightAt(px, pz);
      positions.push(px, y, pz);
      // real ground height here: the ground morphs toward it approaching the hand-off to the far terrain
      realH.push(real ? this._smoothRealHeight(px, pz, y) : y);
      let v_ = null; const coastal = this.inlandAt(px, pz);
      const patch = .5 + Math.sin(px / 130 + Math.sin(pz / 260)) * Math.cos(pz / 190) * .5;
      c.copy(P.grass).lerp(P.meadow, smoothstep(.15, .9, patch) * .65);
      const hx = this.heightAt(px + 4, pz), hz = this.heightAt(px, pz + 4);
      const normal = new THREE.Vector3((y - hx) / 4, 1, (y - hz) / 4).normalize(); normals.push(normal.x, normal.y, normal.z);
      const rise = Math.hypot(hx - y, hz - y) / 4;
      c.lerp(P.rock, smoothstep(.45, 1.4, rise));
      c.lerp(P.cliff, (1 - smoothstep(20, 85, coastal)) * .65);
      if (this.landscape.mountain) {
        // Glacier: subalpine meadows, dark conifer forest below the treeline, talus and rock on the steep ground
        const v = v_ = this.landscape.vegetationAt(px, pz);
        c.copy(P.meadow).lerp(P.grass, v.moist).lerp(P.forest, v.forest * .92);
        // mapped land cover: hay meadows, ploughed and mown fields, villages, scree (palette keys are optional)
        if (v.lc === 5 && P.farmland) c.lerp(P.farmland, .55 + .3 * vnoise(px / 60, pz / 60));
        else if ((v.lc === 4 || v.lc === 13) && P.hay) c.lerp(P.hay, .45 + .35 * vnoise(px / 45, pz / 45));
        else if (v.lc === 10 && P.village) c.lerp(P.village, this.config.palette.villageAmount ?? .35);   // ([ascenso polish] a scene's own share: the barrios' bare ground)
        else if (v.lc === 8 && P.scree) c.lerp(P.scree, .7);
        else if (v.lc === 7 && P.rock) c.lerp(P.rock, .55);
        // [colombia 2, 17 Dec] vegetation.zones.high.ground: the turf's colour above that height (the páramo's straw and peat)
        const HG = this.config.vegetation?.zones?.high; if (HG?.ground) c.lerp(this._highGround ||= new THREE.Color(HG.ground), smoothstep(-(HG.overM || 80), HG.overM || 80, y - HG.aboveM + (vnoise(px / 40, pz / 40) - .5) * 60) * (.62 + .3 * vnoise(px / 23, pz / 23)));
        // [pittsburgh, 21 Dec 2026] a wood's own floor under the trees of a treeRows plot with "ground": bare twigs and leaves through the snow
        const wd = this._woodFloor(px, pz); if (wd) c.lerp(wd, .45 + .4 * vnoise(px / 19, pz / 19));
        c.lerp(P.rock, smoothstep(.5, 1.2, rise) * .7);
        // ([italy] palette.alpineScree 0–1: pale broken rock through the turf above the treeline — the Dolomites)
        if (P.scree && this.config.palette.alpineScree) c.lerp(P.scree, Math.min(1, this.config.palette.alpineScree) * smoothstep(-150, 220, y - (this.config.treelineM ?? 1950)) * smoothstep(.3 - Math.max(0, this.config.palette.alpineScree - 1) * .6, .62 - Math.max(0, this.config.palette.alpineScree - 1) * .6, vnoise(px / 62, pz / 62) * .6 + vnoise(px / 17, pz / 17) * .4 + rise * .25));
        c.lerp(P.sand, (1 - smoothstep(4, 22, coastal)) * .8);   // lake shore gravel
        const ice = this.landscape.glacierAt?.(px, pz) || 0;
        if (ice) c.lerp(P.ice || P.snow, ice);
      } else if (this.landscape.real) {
        // Big Sur: golden grass, olive scrub on the shaded faces, dark canyon forest
        const v = this.landscape.vegetationAt(px, pz);
        c.copy(P.meadow).lerp(P.grass, smoothstep(.2, .75, v.scrub) * .9).lerp(P.forest, v.forest * .9);
        c.lerp(P.rock, smoothstep(.55, 1.3, rise) * .8);
        c.lerp(P.cliff, (1 - smoothstep(10, 70, coastal)) * smoothstep(.35, .9, rise) * .7);
        if (P.sand) c.lerp(P.sand, (1 - smoothstep(2.5, 6, y)) * (1 - smoothstep(60, 140, coastal)));
      }
      if (vkOn) {
        // vista kit: how deep the road cut is here (real ground above the pressed ground), and fire scars
        const cut = this.landscape.baseHeight ? Math.max(0, this.landscape.baseHeight(px, pz) - y) : 0;
        const burn = this.landscape.burnAt?.(px, pz) || 0;
        vk.push(this.index.nearest(px, pz, 40) ? cut : 0, burn);
        if (burn) { c.lerp(P.burn || P.rock, burn * .3); }
      }
      if (this.forest) {
        const cover = this.forest.cover(px, pz);
        canopy.push(this._woods && this._woodFloor(px, pz) ? 1 : cover);
        if (floor) c.lerp(floor, cover * .75);
      }
      const paved = this.landscape.pavedAt?.(px, pz);   // [italy] a town's paving
      if (paved) c.copy(new THREE.Color(paved.color || '#b5a48c')).multiplyScalar(.94 + .12 * vnoise(px / 7, pz / 7));
      const regionalColor = this.landscape.colorAt?.(px, pz);
      if (regionalColor) c.lerp(new THREE.Color(regionalColor), .8);
      // City bluffs (Mount Washington): the real slope shows through the land-use colour as banded sandstone
      if (regionalColor && P.bluff) c.lerp(P.bluff, smoothstep(.8, 1.6, rise) * (.55 + .3 * Math.sin(y * .9 + px * .01)));
      c.multiplyScalar(.94 + Math.sin(px / 47 + pz / 73) * .035);
      if (this.config.relief && v_) { const k = smoothstep(.12, .5, rise); c.multiplyScalar(1 + (v_.ridge * .2 - v_.valley * .42) * k); }   // [scenery] the gullies lie in their own shade, the ribs catch the light (tools/relief.py)
      colors.push(c.r, c.g, c.b);
      if (i < S && j < S) {
        const a = j * N + i, b = a + 1, d = a + N, e = d + 1;
        indices.push(a, d, b, b, d, e);
      }
      if (i === S && j % 2) yield;
    }
    // [w2-align] keep the mesh off the streets: lower the bank vertices whose triangles would cover a street's
    // uphill edge (js/world/toolbox/landscape/ground-drape.js), a slice of street points at a time
    if (size <= DRAPE_MAX_PATCH && this.landscape.groundClearPoints) {
      const hs = new Float64Array(N * N);
      for (let k = 0; k < N * N; k++) hs[k] = positions[k * 3 + 1];
      const drape = groundDrape(hs, x, z, size / S, S, (px, pz) => this.heightAt(px, pz), { maxDrop: DRAPE_MAX_DROP, fixed: this.landscape.groundDrapeFixed, last: this.landscape.groundDrapeLast });
      const points = this.landscape.groundClearPoints(x, z, x + size, z + size, Math.max(2, size / S / 3));
      for (let k = 0; k < points.length; k += 120) { drape.add(points.slice(k, k + 120)); yield; }
      const { drop } = drape.apply();
      for (let k = 0; k < N * N; k++) if (drop[k] > 0) {
        positions[k * 3 + 1] = hs[k];
        if (!real) realH[k] = hs[k];
      }
    }
    // Skirts close gaps between different terrain levels of detail.
    for (const edge of [Array.from({ length: N }, (_, i) => i), Array.from({ length: N }, (_, i) => S * N + i),
      Array.from({ length: N }, (_, i) => i * N), Array.from({ length: N }, (_, i) => i * N + S)]) {
      const base = positions.length / 3;
      for (const depth of [0, this._overTunnel(x, z, size) ? 1.5 : Math.max(20, size * .6)]) for (const k of edge) {
        positions.push(positions[k * 3], positions[k * 3 + 1] - depth, positions[k * 3 + 2]);
        realH.push(realH[k] - depth);
        if (this.forest) canopy.push(canopy[k]);
        if (vkOn) vk.push(vk[k * 2], vk[k * 2 + 1]);
        colors.push(...colors.slice(k * 3, k * 3 + 3));
      }
      for (let i = 0; i < S; i++) indices.push(base + i, base + N + i, base + i + 1, base + i + 1, base + N + i, base + N + i + 1);
    }
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
    geometry.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));
    geometry.setAttribute('aRealH', new THREE.Float32BufferAttribute(realH, 1));
    if (this.forest) geometry.setAttribute('aCanopy', new THREE.Float32BufferAttribute(canopy, 1));
    if (vkOn) geometry.setAttribute('aVk', new THREE.Float32BufferAttribute(vk, 2));
    geometry.setIndex(indices); geometry.computeVertexNormals();
    geometry.attributes.normal.array.set(normals); geometry.computeBoundingSphere();
    // the morph toward real heights moves vertices up or down: keep the culling sphere honest
    let morph = 0;
    for (let k = 0; k < realH.length; k++) morph = Math.max(morph, Math.abs(realH[k] - positions[k * 3 + 1]));
    geometry.boundingSphere.radius += morph + (this.forest ? this.canopyUniform.value.z : 0);
    // an unrendered stand-in (the ground pool draws every patch in one call); QC tools inspect these
    const mesh = new THREE.Mesh(geometry, this.groundMaterial);
    mesh.userData.patch = fine ? { x, z, size, fine } : { x, z, size };
    // the pool's blocks share one vertex layout: finer patches (groundMesh.fineCells) have a pool of their own
    const poolKey = fine ? 'groundPoolFine' : 'groundPool';
    if (!this[poolKey]) {
      const attributes = { position: 3, normal: 3, color: 3, aRealH: 1 };
      if (this.forest) attributes.aCanopy = 1;
      if (vkOn) attributes.aVk = 2;
      this[poolKey] = new GroundBlocks(this.group, this.groundMaterial, { vertices: positions.length / 3, indices: Uint32Array.from(indices), attributes });
    }
    return mesh;
  }

  _makeScatter(cx, cz, detailed = false, coverOnly = false, thin = false) { return runJob(this._scatterJob(cx, cz, detailed, coverOnly, thin)); }

  /**
   * A tile of plants and rocks, built a few dozen candidates at a time. Ground cover uses smaller tiles
   * (COVER_TILE_M) kept within COVER_RANGE_M of the camera; `thin` keeps half of it (the same half at
   * any time, picked by position) for the outer ring, where knee-high plants are a few pixels tall.
   */
  *_scatterJob(cx, cz, detailed = false, coverOnly = false, thin = false) {
    const size = coverOnly ? COVER_TILE_M : 192, rand = randomSequence((cx * 73856093 ^ cz * 19349663) + this.config.seed + (coverOnly ? 7711 : 0));
    const lists = {}, country = countryKey(this.config);   // ([route polish 3] toolbox/region.js)
    const pavedAt = this.landscape.pavedAt;   // [italy]
    const onLookout = (x, z) => !!pavedAt?.(x, z) || onLookout0(x, z), onLookout0 = (x, z) => this.lookoutFootprints.some((l) => {
      const dx = x - l.position.x, dz = z - l.position.z;
      return Math.abs(dx * l.right.x + dz * l.right.z) < l.widthM / 2 + .8
        && Math.abs(dx * l.forward.x + dz * l.forward.z) < l.lengthM / 2 + .8;
    });
    const matrix = new THREE.Matrix4(), q = new THREE.Quaternion(), p = new THREE.Vector3(), scale = new THREE.Vector3();
    // the trees go to the tree engine (one for the game: its tiers, impostors and swaps), the rest to the pools
    const te = coverOnly ? null : this._treeEngine(), engineTrees = te ? [] : null;
    const noRocks = this.config.vegetation?.rocks === false;   // [osn-k] a lowland city's parks: no scattered rocks or outcrops
    let dropped = false;   // ([tree-look 30 Nov] the last tree thinned out by the world-wide rules: its shadow decal goes with it)
    // ([ascenso polish, 12 Dec] vegetation.zones.swap: { kitName: packName } — the generic mountain scatter's Rockies plants
    //  (alpine flowers, sage, the kit's shrubs and rocks) as the scene's own; Ascenso: botoncillo, fique, bore, café)
    const swap = this.config.vegetation?.zones?.swap;
    const offRoad = this.config.vegetation?.offRoad && this.landscape.onRoadAt;
    const bareLow = this.config.vegetation?.bareBelowM;   // ([peru-bolivia] nothing at all grows on the salt)
    const bareM = this.config.vegetation?.bareAboveM, bareKeep = this.config.vegetation?.bareKeep ?? .1;   // ([france] the Ventoux's white top: next to nothing grows)
    const maxSlope = this.config.vegetation?.maxSlope;   // [iconic] (rise over run, measured over 3 m: nothing with roots on a face steeper than this)
    const add = (name, x, y, z, width, height = width) => {
      if (bareLow != null && y < bareLow) return;
      if (maxSlope && !/^(rock|outcrop)\d$/.test(name) && Math.hypot(this.heightAt(x + 1.5, z) - this.heightAt(x - 1.5, z), this.heightAt(x, z + 1.5) - this.heightAt(x, z - 1.5)) / 3 > maxSlope) return;
      if (offRoad && this.landscape.onRoadAt(x, z)) return;   // ([peru-bolivia] no tuft in the lane on a hairpin's eased inside)
      if (bareM != null && y > bareM && Math.abs(Math.sin(x * 12.9898 + z * 78.233) * 43758.5453) % 1 > Math.max(bareKeep, 1 - (y - bareM) / 120)) return;
      let swapped = false;
      if (swap?.[name]) {   // (a swapped plant stays a plain instance, never the tree engine's; and, a shrub or an agave
        name = swap[name]; swapped = true;   //  where a flower stood, it keeps 7.5 m off the road's centre: qc:clipping, 13 Dec)
        if (width > .6 && this.index.nearest(x, z, 7.5)) return;   // (grass and flowers may stay at the verge)
      }
      if (!this.kit.assets[name] && name !== 'shadow') return;
      const turn = rand() * Math.PI * 2;
      // [route polish 3, 17 Dec] nothing roots on a cliff (42 routes had grass and flowers standing out of sheer rock): past 50° only a fern or moss in a
      // crack, and rocks (after the draw: every other plant stays where it was)
      if (country && name !== 'shadow' && !CLIFF_OK.test(name)) { const ax = this.heightAt(x + 1, z) - this.heightAt(x - 1, z), az = this.heightAt(x, z + 1) - this.heightAt(x, z - 1); if (ax * ax + az * az > 5.2) return; }
      // [route polish 5] nothing low roots in the road (9 routes), and by the road a flower or grass stays under a metre (10 routes had them at 1.2–2.2 m)
      if (country && name !== 'shadow' && !swapped) {
        const a = this.kit.assets[name], g = a.geometry; g.boundingBox || g.computeBoundingBox(); const tall = g.boundingBox.max.y * height;
        if (tall < 3) { const r = this.index.nearest(x, z, 12); if (r && r.d < 3.7) return; if (r && this._softMats?.has(a.material) && tall > .95) { const k = .95 / tall; width *= Math.sqrt(k); height *= k; } }
      }
      if (noRocks && /^(rock|outcrop)\d$/.test(name)) return;   // [osn-k] vegetation.rocks false (after the draw: the rest stay put)
      if (thin && fract(Math.sin(x * 12.9898 + z * 78.233) * 43758.5453) < .5) return;
      if (name === 'shadow' && te) { if (dropped) { dropped = false; return; } width *= TREE_RULES.grow; height *= TREE_RULES.grow; }
      if (te && !swapped && this._townScatter && this.config.vegetation?.trees?.includes(name.replace(/-lod$/, ''))) {
        // [osn-v3] streetTrees.engine.scatter: the scene's scattered trees grown as the town's (town-trees.js)
        const r = this.index.nearest(x, z, 60);
        engineTrees.push(this._townScatter.record({ x, z, s: width }, r ? r.d : Infinity, y, () => true));
        const last = engineTrees.at(-1); last.v = Math.min(last.v, (this._townStages?.[last.sp] ?? 1) - 1);
        return;
      }
      if (te && !swapped) {
        const sp0 = name.replace(/-lod$/, ''), sp = this._oneKind?.to.get(sp0) || sp0, e = te.index.get(`${sp}:0`);   // ([scenery run 1] the kind's one set of pictures, as the forest's: the scattered trees fell back to the pack's faceted models)
        // (the engine applies the rules — tree-rules.js; here only whether this one goes, for its shadow)
        if (e) { dropped = e.box.max.y * height >= TREE_RULES.smallM && !keepTree(x, z); engineTrees.push({ x, y, z, sp, v: 0, s: width, sy: height, rot: turn }); return; }
      }
      if (this.config.engine2 || name === 'frostgress' && this.config.road?.one) return;   // (a city's lawns under snow: no grass through it)
      q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), turn);
      p.set(x, y, z); scale.set(width, height, width);
      (lists[name] ||= []).push(matrix.compose(p, q, scale).clone());
    };
    const vegetation = this.config.vegetation || {};
    const count = (coverOnly ? this.quality.coverCandidates * (size / 192) ** 2 * (vegetation.coverBoost || 1) : this.quality.candidates) * (vegetation.density || 1);
    const coverScale = vegetation.coverScale || [.75, 1.95];
    // [colombia 2, 17 Dec] zones.high { aboveM, overM, cover }: above that height (its edge broken over overM) the ground plants are these — the páramo's straw tussock
    const HI = vegetation.zones?.high, high = HI ? (x, y, z) => y > HI.aboveM + (vnoise(x / 40, z / 40) - .5) * (HI.overM || 80) : null;
    const coverAt = (y) => vegetation.coverBands?.find((b) => b.maxM == null || y < b.maxM);   // ([iconic] coverBands [{ maxM, cover, keep }]: the cover and how thick it is, by height)
    for (let k = 0; k < count; k++) {
      if (k % 24 === 23) yield;
      const x = cx * size + rand() * size, z = cz * size + rand() * size;
      const inland = this.inlandAt(x, z), y = this.heightAt(x, z);
      if (inland < 10 || y < 1 || this.landscape.onStreet?.(x, z, 1) || this.landscape.isWater?.(x, z, y) || this.landscape.bridgeAt(x, z, 10) || this.landscape.creekAt(x, z) || onLookout(x, z)) continue;
      if (this.landscape.canPlant && !this.landscape.canPlant(x, z)) continue; if (this._inCave(x, z)) continue;
      const road = this.index.nearest(x, z, 10);
      if (road && road.d < 7.5) continue;
      const slope = Math.hypot(this.heightAt(x + 4, z) - y, this.heightAt(x, z + 4) - y) / 4;
      if (slope > 1.3) continue;
      const pick = rand();
      if (coverOnly) {
        const band = coverAt(y); if (band?.keep != null && rand() > band.keep) continue;
        const name = band ? band.cover[Math.floor(pick * band.cover.length)] : vegetation.cover ? vegetation.cover[Math.floor(pick * vegetation.cover.length)] : pick < .12 ? 'poppy' : pick < .18 ? 'lupine' : pick < .33 ? 'succulent' : pick < .4 ? 'flowers' : 'grass';
        const k = rand();
        if (this.landscape.mountain) {
          // under the forest: ferns and huckleberry; in the meadows: beargrass, paintbrush, glacier lilies
          const v = this.landscape.vegetationAt(x, z), byRoad = this.index.nearest(x, z, 14);
          const cover = this.forest ? this.forest.cover(x, z) : v.forest;
          // an old burn: fireweed in drifts, a little grass
          if ((this.landscape.burnAt?.(x, z) || 0) > .5) { add(pick < .45 ? 'fireweed' : pick < .8 ? 'grass' : 'huckleberry', x, y - .06, z, coverScale[0] + k * (coverScale[1] - coverScale[0])); continue; }
          if (high && cover < .45 && high(x, y, z)) { add(HI.cover[Math.floor(pick * HI.cover.length)], x, y - .06, z, coverScale[0] + k * (coverScale[1] - coverScale[0])); continue; }
          if (vegetation.rich) {
            // drifts of one flower, grass kinds by zone, a brighter strip along the verge
            const Z = this._coverZones ||= coverZones(vegetation.zones);
            if (y > Z.bareAboveM) { if (pick < .14) add(Z.bare || Z.under[0], x, y - .05, z, coverScale[0] + k * (coverScale[1] - coverScale[0])); continue; }   // ([norway] bareAboveM: rock and old snow, a stone here and there)
            if (cover > .45) { if (k < .45 || byRoad) add(Z.under[k < .5 ? 0 : k < .62 ? 1 : k < .8 ? 2 : 3], x, y - .05, z, coverScale[0] + k * (coverScale[1] - coverScale[0])); continue; }
            const zone = this.landscape.nearCreek?.(x, z, 14) ? 'creek' : v.east > .5 || (Z.dryBelowM && (v.south ?? 0) > .45 && y < Z.dryBelowM) ? 'east' : v.alpine > .45 ? 'alpine' : v.alpine > .1 || v.moist < .55 ? 'subalpine' : 'valley';
            const drift = vnoise(x / 16, z / 16) * .7 + vnoise(x / 5, z / 5) * .3;
            const verge = byRoad && byRoad.d < 11.5 ? .3 : 0;
            if (drift + verge > .6) {
              const list = Z.flowers[zone], cell = vhash(Math.floor(x / 28), Math.floor(z / 28));
              const flower = list[Math.floor(cell * list.length) % list.length];
              add(flower, x, y - .05, z, coverScale[0] + k * (coverScale[1] - coverScale[0]) * .8);
              continue;
            }
            const kind = vnoise(x / 9 + 50, z / 9);
            const grass = pickGrass(Z.grasses[zone === 'creek' ? 'valley' : zone], kind);
            add(grass, x, y - .05, z, .8 + k * .6);
            continue;
          }
          const plant = cover > .45 ? (k < .5 ? 'fern' : k < .62 ? 'huckleberry' : null)
            : v.east > .5 ? (pick < .55 ? 'grass' : pick < .7 ? 'huckleberry' : pick < .8 ? 'paintbrush' : 'sage')
            : v.alpine > .4 ? (pick < .14 ? 'beargrass' : pick < .38 ? 'glacierlily' : pick < .6 ? 'paintbrush' : pick < .8 ? 'alpineflowers' : 'grass')
            : (pick < .12 ? 'beargrass' : pick < .3 ? 'paintbrush' : pick < .52 ? 'alpineflowers' : pick < .7 ? 'huckleberry' : 'grass');
          if (!plant || (cover > .45 && !byRoad && k > .35)) continue;
          add(plant, x, y - .06, z, coverScale[0] + k * (coverScale[1] - coverScale[0]));
          continue;
        }
        // under the forest canopy: sparse ferns only
        if (this.forestLayout && !this.index.nearest(x, z, 14) && (k < .7 || name !== 'fern')) continue;
        add(name, x, y - .09, z, coverScale[0] + k * (coverScale[1] - coverScale[0]));
        continue;
      }
      if (this.landscape.mountain) {
        const v = this.landscape.vegetationAt(x, z);
        if (pick < v.forest * .62 && slope < 1.15) {
          // west-side cedar and hemlock in the valleys, spruce and subalpine fir up high, lodgepole and aspen on the dry east side
          const r = rand();
          const name = v.alpine > .5 ? `fir${r < .7 ? 1 : 0}` : v.east > .5 ? (r < .45 ? `broadleaf${Math.floor(rand() * 2)}` : `pine${Math.floor(rand() * 2)}`) : r < .75 ? `fir${Math.floor(rand() * 2)}` : `pine${Math.floor(rand() * 2)}`;
          const tree = !detailed && this.kit.assets[`${name}-lod`] ? `${name}-lod` : name;
          const tall = (name.startsWith('fir') ? 1.35 + rand() * .75 : .85 + rand() * .45) * (1 - v.alpine * .45);
          add(tree, x, y - .15, z, (.7 + rand() * .5) * (1 - v.alpine * .3), tall);
          if (detailed) add('shadow', x, y + .045, z, 8);
        } else if (pick < .18 + v.scrub * .45) {
          const width = .6 + rand() * 1.1;
          add(rand() < .25 ? 'sage' : `shrub${Math.floor(rand() * 2)}`, x, y - .12, z, width, width * (.7 + v.scrub * .4));
          if (detailed) add('shadow', x, y + .04, z, width * 2.5);
        } else if (slope > .45 && pick < .85 && rand() < .35) { const rs = .5 + rand() * 1.3; add(`rock${Math.floor(rand() * 2)}`, x, y - .3 - slope * rs * 1.2, z, rs); }
        else if (detailed && pick < .92) add(v.alpine > .3 && rand() < .5 ? 'alpineflowers' : 'grass', x, y - .08, z, .8 + rand() * .8);
        continue;
      }
      if (this.landscape.real) {
        const v = this.landscape.vegetationAt(x, z);
        if (pick < v.forest * .5 && slope < 1.1) {
          // redwoods deep in the canyons, oaks and pines on their flanks, cypress on the sea bluffs
          const name = v.forest > .55 && v.valley > .3 ? `fir${Math.floor(rand() * 2)}` : rand() < .6 ? `broadleaf${Math.floor(rand() * 2)}` : `pine${Math.floor(rand() * 2)}`;
          const tree = !detailed && this.kit.assets[`${name}-lod`] ? `${name}-lod` : name;
          const tall = name.startsWith('fir') ? 1.3 + rand() * .7 : .8 + rand() * .45;
          add(tree, x, y - .15, z, .75 + rand() * .55, tall);
          if (detailed) add('shadow', x, y + .045, z, 8);
        } else if (inland < 220 && inland > 25 && pick > .985) {
          const name = `cypress${Math.floor(rand() * 3)}`;
          add(!detailed && this.kit.assets[`${name}-lod`] ? `${name}-lod` : name, x, y - .15, z, .8 + rand() * .5, .8 + rand() * .4);
        } else if (pick < .2 + v.scrub * .4) {
          const width = .6 + rand() * 1.2;
          add(rand() < .3 ? 'sage' : `shrub${Math.floor(rand() * 2)}`, x, y - .12, z, width, width * (.7 + v.scrub * .5));
          if (detailed) add('shadow', x, y + .04, z, width * 2.5);
        } else if (slope > .5 && pick < .8 && rand() < .25) { const rs = .5 + rand() * 1.4; add(`rock${Math.floor(rand() * 2)}`, x, y - .3 - slope * rs * 1.2, z, rs); }
        else if (detailed && pick < .9) add('grass', x, y - .08, z, .9 + rand());
        continue;
      }
      const grove = .5 + Math.sin(x / 125 + Math.cos(z / 260)) * .32 + Math.sin(z / 180) * .22;
      if (grove > (this.config.biome === 'forest' ? .18 : .5) && pick < (vegetation.treeDensity ?? .14) * Math.max(this.config.biome === 'forest' ? .5 : 0, grove) && inland > 65 && slope < .8 && y < (vegetation.treelineM || Infinity)) {
        const width = .7 + rand() * .55;
        const name = vegetation.trees ? vegetation.trees[Math.floor(rand() * vegetation.trees.length)] : inland > 350 && grove > .7 ? `pine${Math.floor(rand() * 2)}` : `cypress${Math.floor(rand() * 3)}`;
        if (!name) continue;
        const tree = !detailed && this.kit.assets[`${name}-lod`] ? `${name}-lod` : name;
        add(tree, x, y - .15, z, width, .8 + rand() * .45);
        if (detailed) add('shadow', x, y + .045, z, width * 8);
      } else if (slope > .25 && pick < .16 && !this.index.nearest(x, z, 16)) {
        const width = .45 + rand() * .95;
        add(`outcrop${Math.floor(rand() * 2)}`, x, y - width * (.9 + slope * 2.4), z, width, width * (.65 + rand() * .65));   // (sunk by the slope: the downhill edge never floats)
      } else if (pick < .57) {
        const width = .65 + rand() * 1.1;
        const shrub = vegetation.shrubs ? vegetation.shrubs[Math.floor(rand() * vegetation.shrubs.length)] : `shrub${Math.floor(rand() * 2)}`;
        add(shrub, x, y - .12, z, width);
        if (detailed) add('shadow', x, y + .04, z, width * 2.5);
      }
      else if (pick < .69) { const rs = .5 + rand() * 1.4; add(`rock${Math.floor(rand() * 2)}`, x, y - .3 - slope * rs * 1.2, z, rs); }
      else if (detailed && pick < .79) add('grass', x, y - .08, z, .9 + rand());
    }
    if (!coverOnly && te && this.routeWoods) for (const t of this.routeWoods.tile(cx, cz, size)) engineTrees.push(t);   // [osn-v2a]
    if (coverOnly && !this.landscape.city) {
      // A denser verge reads from the bike without filling distant hills with
      // tiny meshes. These placements remain deterministic across quality tiers.
      for (let i = 0; i < (this.route.turnIdx || this.index.xs.length - 1); i += 2) {
        const x0 = this.index.xs[i], z0 = this.index.zs[i];
        if (x0 < cx * size || x0 >= (cx + 1) * size || z0 < cz * size || z0 >= (cz + 1) * size) continue;
        yield;
        const dx = this.index.xs[i + 1] - x0, dz = this.index.zs[i + 1] - z0, len = Math.hypot(dx, dz) || 1;
        const vergeCount = (this.quality === SCENERY_QUALITY.low ? 28 : this.quality === SCENERY_QUALITY.high ? 132 : 96) * (vegetation.vergeDensity || 1);
        for (let k = 0; k < vergeCount; k++) {
          const off = (k % 2 ? -1 : 1) * (5.4 + rand() * 11), along = (rand() - .5) * 18;
          const x = x0 - dz / len * off + dx / len * along, z = z0 + dx / len * off + dz / len * along;
          if (this.inlandAt(x, z) < 8 || this.landscape.bridgeAt(x, z, 14) || this.landscape.creekAt(x, z) || onLookout(x, z) || this._inCave(x, z)) continue;
          const y = this.heightAt(x, z), pick = rand();
          if (this.landscape.isWater?.(x, z, y)) continue;
          const band = coverAt(y); if (band?.keep != null && rand() > band.keep) continue;
          const C = high && high(x, y, z) ? HI.cover : band ? band.cover : vegetation.cover, name = C ? C[Math.floor(pick * C.length)] : pick < .2 ? 'poppy' : pick < .28 ? 'lupine' : pick < .42 ? 'succulent' : 'grass';
          add(name, x, y - .09, z, vegetation.coverScale ? coverScale[0] + rand() * (coverScale[1] - coverScale[0]) * .9 : .8 + rand() * .9);
        }
      }
    }
    // Going-to-the-Sun: dense short grass right beside the road in the near cover tiles (the chase camera
    // looks along the verge), on a jittered ~0.9 m grid from the shoulder out to 12 m
    if (coverOnly && !thin && vegetation.rich && this.landscape.mountain && this.kit.assets.tuft0) {
      const g = .9;
      for (let gx = 0; gx < size / g; gx++) {
        if (gx % 8 === 7) yield;
        for (let gz = 0; gz < size / g; gz++) {
          const x = cx * size + (gx + rand()) * g, z = cz * size + (gz + rand()) * g;
          const road = this.index.nearest(x, z, 12);
          if (!road || road.d < 4.9) { rand(); continue; }
          const y = this.heightAt(x, z);
          if (this.landscape.isWater?.(x, z, y) || this.landscape.creekAt(x, z) || onLookout(x, z) || Math.abs(y - road.ele) > 3.5) { rand(); continue; }
          if ((this.landscape.burnAt?.(x, z) || 0) > .5 && rand() < .5) continue;
          rand(); add('tuft0', x, y - .03, z, .7 + vnoise(x / 4, z / 4) * .8);
        }
      }
    }
    // Going-to-the-Sun: flower drifts in the meadows near the road — patches of one flower, thick in the
    // middle and thinning to the edges, by zone (valley, subalpine, alpine, the dry east side, creeks)
    if (coverOnly && !thin && vegetation.rich && this.landscape.mountain) {
      const g = 1.6;
      for (let gx = 0; gx < size / g; gx++) {
        if (gx % 6 === 5) yield;
        for (let gz = 0; gz < size / g; gz++) {
          const x = cx * size + (gx + rand()) * g, z = cz * size + (gz + rand()) * g, r = rand();
          const drift = vnoise(x / 16, z / 16) * .7 + vnoise(x / 5, z / 5) * .3;
          if (drift < .6 || r > (drift - .6) * 4) continue;
          const road = this.index.nearest(x, z, 45);
          if (!road || road.d < 5.2) continue;
          const v = this.landscape.vegetationAt(x, z);
          if (v.slope > .9 || (this.forest && this.forest.cover(x, z) > .45)) continue;
          const y = this.heightAt(x, z);
          if (this.landscape.isWater?.(x, z, y) || this.landscape.creekAt(x, z) || onLookout(x, z)) continue;
          const zone = (this.landscape.burnAt?.(x, z) || 0) > .5 ? null : this.landscape.nearCreek?.(x, z, 14) ? 'creek' : v.east > .5 ? 'east' : v.alpine > .45 ? 'alpine' : v.alpine > .1 || v.moist < .55 ? 'subalpine' : 'valley';
          const list = zone ? FLOWERS[zone] : ['fireweed'];
          const flower = list[Math.floor(vhash(Math.floor(x / 28), Math.floor(z / 28)) * list.length) % list.length];
          add(this.kit.assets[`${flower}D`] ? `${flower}D` : flower, x, y - .05, z, .85 + r * .5);
        }
      }
    }
    // [suite] soft grass cards along the verge (the free-ride maps' grass-cards.js): two crossed picture cards a
    // plant, swaying, on a jittered grid from the shoulder out to vergeCards.outM, thinning outward; none on water,
    // creeks, lookouts, steep ground or over the snow line
    let cards = null;
    const VC = this.config.suite?.kit === 'common' ? this.config.suite.vergeCards : null;
    if (coverOnly && !thin && VC && !this.landscape.city) {
      // [route polish 3, 17 Dec] a country route's verge as full as Big Sur's (the owner's best photo; most had a third of its grass), deserts and snow apart
      const thick = !country ? VC.density ?? .8 : VC.density < .15 ? VC.density * 1.4 : Math.min(.78, VC.density * 2.1 + .1), big = country ? 1.3 : 1;
      const M = new MeshBuilder(), g = VC.gridM ?? .8, outM = VC.outM ?? 9, tints = (VC.tint || ['#8e9a56', '#a3a65f', '#7d8d4a']).map((c) => new THREE.Color(c)), snow = this.config.snowLineM ?? 1e9;
      const tint = new THREE.Color();
      for (let gx = 0; gx < size / g; gx++) {
        if (gx % 8 === 7) yield;
        for (let gz = 0; gz < size / g; gz++) {
          const x = cx * size + (gx + rand()) * g, z = cz * size + (gz + rand()) * g, r = rand();
          const road = this.index.nearest(x, z, outM + 40);
          if (!road) continue;
          road.d = segDist(this.index, road.i, x, z);   // to the road line, not the nearest (sparse) route point
          if (road.d < 4.6 || road.d > outM) continue;
          if (r > thick * (1 - (road.d - 4.6) / (outM - 4.6) * .6)) continue;
          const y = this.heightAt(x, z);
          if (y > snow || Math.abs(y - road.ele) > 2.5 || this.landscape.isWater?.(x, z, y) || this.landscape.creekAt(x, z) || onLookout(x, z) || this.landscape.bridgeAt(x, z, 8)) continue;
          if ((this.landscape.burnAt?.(x, z) || 0) > .6) continue;
          const k = vnoise(x / 9, z / 9), c = tints[Math.floor(vhash(Math.floor(x / 6), Math.floor(z / 6)) * tints.length) % tints.length];
          tint.copy(c).multiplyScalar(.88 + k * .24);
          { const HG = this.config.vegetation?.zones?.high; if (HG?.ground) tint.lerp(this._highCard ||= new THREE.Color(HG.cards || HG.ground), smoothstep(-(HG.overM || 80), HG.overM || 80, y - HG.aboveM) * .9); }
          // ([meadow, 29 Nov] the flowers in drifts of one kind, spaced out — asters, clover, goldenrod, lace — and foxtail
          // in the longer grass; each drift its own height)
          const fl = VC.flowers ?? .04, patch = vhash(Math.floor(x / 24) + 7, Math.floor(z / 24) - 3), inDrift = patch < .45 && vnoise(x / 6 + 3, z / 6) > .55;
          const FL = [CARD.aster, CARD.clover, CARD.goldenrod, CARD.lace, CARD.aster, CARD.clover];
          const cell = (r < fl * 2.5 && inDrift) || r < fl * .3 ? FL[Math.floor(patch / .45 * FL.length) % FL.length] : road.d > outM * .6 && k > .55 ? (k > .8 ? CARD.foxtail : CARD.tall) : CARD.turf;
          const SZ = [[.75, .38], [1.05, .95], [1.15, 1.3], [.95, 1.05], [1.7, 1.25], [.7, .6], [.85, .38], [.75, .62], [.85, .85], [.8, .3], [.85, .9], [.8, 1.25]][cell], sc = (.8 + k * .5) * (cell >= CARD.aster ? .75 + vhash(Math.floor(x / 24), Math.floor(z / 24)) * .6 : 1);
          if (cell >= CARD.aster) tint.setRGB(.95, .94, .93);   // (the weeds in their own colours)
          grassCard(M, x, y - .02, z, cell, SZ[0] * sc * big, SZ[1] * sc * (cell === CARD.turf ? big : 1), r * 40, country ? tint.multiplyScalar(1 / Math.max(tint.r, tint.g, tint.b, .001)).clone().multiplyScalar(.86 + k * .24) : [tint.r, tint.g, tint.b]);   // ([route polish 3] MeshBuilder.color doesn't read an array: the scenes' tints had never shown, every blade was the picture's green)
        }
      }
      if (M.count) {
        this._vergeMat ||= grassMaterial(this.renderer, this.uniforms.uTime, (this.renderer?.bfMSAA ?? this.renderer?.getContextAttributes?.()?.antialias) || this.qualityKey === 'high', country ? { root: .86, lift: 1.75 } : undefined);
        cards = new THREE.Mesh(M.geometry(), this._vergeMat); cards.name = `Verge cards ${cx},${cz}`; cards.frustumCulled = true; cards.receiveShadow = true;
        this.group.add(cards);
      }
    }
    // [ascenso polish, 12 Dec] vegetation.sliceScatter: the verge cards' build and the packing below were one ~19 ms step on
    // Ascenso's dense verges; sliced there (a scene key: other routes keep their tile timing, the guard's stills unchanged)
    const slice = !!this.config.vegetation?.sliceScatter;
    if (slice) yield;
    const packed = {};
    let packedN = 0;
    const ownGrass = (this.config.scrub?.tufts ?? 0) > 0 && this.qualityKey !== 'low';   // [scenery] the meadow's tufts (landscape/scrub.js) stand in for the packs' broad-bladed grass
    for (const [name, matrices] of Object.entries(lists)) {
      if (ownGrass && /^(shortgrass|haygrass|adrygrass|pratino|erbaverde|erbasecca)$/.test(name)) continue;
      if (slice && (packedN += matrices.length) > 3000) { packedN = 0; yield; }
      let colors = null;
      if (name !== 'shadow') {
        const tint = this.config.biome === 'desert' && this.config.vegetation?.rockTint !== false && /^(rock|outcrop)/.test(name) ? new THREE.Color(this.config.palette.rock) : new THREE.Color(1, 1, 1);
        colors = new Float32Array(matrices.length * 3);
        for (let i = 0; i < matrices.length; i++) { const k = .9 + (i % 5) * .04; colors.set([tint.r * k, tint.g * k, tint.b * k], i * 3); }
      }
      packed[name] = { matrices: packMatrices(matrices), colors };
    }
    // drawn by the instance pools; the group is an unrendered stand-in for QC tools
    return { x: cx * size, z: cz * size, size, detailed, lists: packed, group: proxyGroup(packed, (n) => this._asset(n)), engineTrees, cards };
  }

  _asset(name) { return name === 'shadow' ? this.shadowAsset : this.kit.assets[name]; }

  /** Shadow flags for a pooled plant: near trees and rocks cast (see the shadow range in SCENERY_QUALITY). */
  _scatterFlags(name, tile) {
    return { cast: !!tile.detailed && /^(cypress|pine|fir|broadleaf|palm|rock|outcrop)/.test(name) && !name.endsWith('-lod'), receive: name !== 'shadow' };
  }

  /**
   * Stream the ground and scenery around (cx, cz). Missing tiles are built nearest first within
   * `budgetMs` (the ride passes a few ms a frame; tools call it without one and get everything at once).
   * Each layer swaps in only once all of its wanted tiles are built, so nothing opens a gap meanwhile.
   */
  update(cx, cz, budgetMs = Infinity) {
    if (!this.groundPool) budgetMs = Infinity;   // nothing on screen yet: build it all now
    const deadline = performance.now() + budgetMs;
    if (Math.hypot(cx - this._lastX, cz - this._lastZ) >= 36) this._plan(cx, cz);
    if (this._want) this._build(deadline);
    this.stats.ready = this.patches.size;
  }

  /** What should be shown around (cx, cz): ground patches (quadtree), scatter, cover and forest tiles. */
  _plan(cx, cz) {
    this._lastX = cx; this._lastZ = cz;
    const want = { at: [cx, cz], patches: new Map(), scatter: new Map(), cover: new Map(), forest: null };
    const visit = (x, z, size) => {
      const d = Math.hypot(Math.max(x - cx, 0, cx - x - size), Math.max(z - cz, 0, cz - z - size));
      if (size > 96 && d < size * 1.15) {
        for (const [dx, dz] of [[0, 0], [1, 0], [0, 1], [1, 1]]) visit(x + dx * size / 2, z + dz * size / 2, size / 2);
        return;
      }
      want.patches.set(`${x}/${z}/${size}`, { x, z, size, d });
    };
    const size = 1536, ix = Math.floor(cx / size), iz = Math.floor(cz / size);
    const ring = this.config.engine2 ? -1 : this.farOn ? 2 : 5;   // [engine] js/engine draws the ground and what grows on it: only the trees are planned here
      // with the real far terrain on, the stylized ground only needs ~3 km
    for (let x = ix - ring; x <= ix + ring; x++) for (let z = iz - ring; z <= iz + ring; z++) visit(x * size, z * size, size);
    this._cullFar(cx, cz);
    this.clouds.position.set(cx, 0, cz);   // the sky travels with you
    if (this.kit) {
      const sx = Math.floor(cx / 192), sz = Math.floor(cz / 192), range = this.quality.scatterRange;
      want.scatterSquare = [sx, sz, range];
      if (!this.forestLayout) for (let x = sx - range; x <= sx + range; x++) for (let z = sz - range; z <= sz + range; z++) {
        const d = Math.hypot((x + .5) * 192 - cx, (z + .5) * 192 - cz), detailed = d < 260;
        want.scatter.set(`${x}/${z}/${detailed}`, { x, z, detailed, d });
      }
      // ground cover: a circle of small tiles around the camera, full near, thinned in the outer ring
      if (!this.config.engine2) { const T = COVER_TILE_M, tx = Math.floor(cx / T), tz = Math.floor(cz / T), r = Math.ceil(COVER_RANGE_M / T);
      for (let x = tx - r; x <= tx + r; x++) for (let z = tz - r; z <= tz + r; z++) {
        const d = Math.hypot(Math.max(x * T - cx, 0, cx - (x + 1) * T), Math.max(z * T - cz, 0, cz - (z + 1) * T));
        if (d > COVER_RANGE_M) continue;
        const thin = d > COVER_FULL_M;
        want.cover.set(`${x}/${z}/${thin}`, { x, z, d, thin });
      } }
      if (this.forestLayout) want.forest = this._planForestTiles(cx, cz);
      want.far = this._planFarTrees(cx, cz);
    }
    want.queue = [];
    for (const layer of ['patches', 'cover', 'scatter', 'forest', 'far']) for (const [key, w] of want[layer] || []) {
      if (!this._built(layer, key, w)) want.queue.push([layer, key, w]);
    }
    want.queue.sort((a, b) => a[2].d - b[2].d);
    want.dirty = new Set(['patches', 'cover', 'scatter', 'forest', 'far']);
    this._want = want;
    this.forestQueue = want.queue.filter((q) => q[0] === 'forest');   // tools wait on this
  }

  _built(layer, key, w) {
    if (layer === 'patches') return this.patches.has(key);
    if (layer === 'scatter') return this.scatter.has(key);
    if (layer === 'cover') return this.cover.has(key);
    if (layer === 'far') return this.farTrees.has(key);
    const ft = this.forestTiles.get(key);
    return !!ft && (ft.engine || ft.tier === w.tier);
  }

  _build(deadline) {
    const want = this._want;
    let steps = 0;
    // at least one step a frame, then as many as fit in the budget; a tile can take several frames
    while (want.queue.length && (steps === 0 || performance.now() < deadline)) {
      const item = want.queue[0], [layer, key, w] = item;
      if (this._built(layer, key, w)) { want.queue.shift(); continue; }
      item.job ||= layer === 'patches' ? this._patchJob(w.x, w.z, w.size)
        : layer === 'scatter' ? this._scatterJob(w.x, w.z, w.detailed)
        : layer === 'cover' ? this._scatterJob(w.x, w.z, true, true, w.thin)
        : layer === 'far' ? this._farTreeJob(w.x, w.z)
        : (function* (t) { return t._makeForestTile(w); })(this);
      const step = item.job.next();
      steps++;
      if (!step.done) continue;
      want.queue.shift();
      (layer === 'patches' ? this.patches : layer === 'scatter' ? this.scatter : layer === 'cover' ? this.cover : layer === 'far' ? this.farTrees : this.forestTiles).set(key, step.value);
    }
    if (this.forestQueue) this.forestQueue = want.queue.filter((q) => q[0] === 'forest');
    this.stats.queued = want.queue.length;
    // swap in every layer whose wanted tiles are all built (and drop what is no longer wanted)
    const [cx, cz] = want.at;
    for (const layer of [...want.dirty]) {
      const wanted = want[layer];
      if (!wanted) { want.dirty.delete(layer); continue; }
      if (want.queue.some((q) => q[0] === layer)) continue;
      want.dirty.delete(layer);
      if (layer === 'patches') {
        for (const key of [...this.patches.keys()]) if (!wanted.has(key)) { this.patches.get(key).geometry.dispose(); this.patches.delete(key); }
        const all = [...this.patches].map(([k, m]) => [k, { ...m.userData.patch, geometry: m.geometry }]);
        if (this.groundPool) this.groundPool.set(new Map(all.filter(([, p]) => !p.fine)));
        if (this.groundPoolFine) this.groundPoolFine.set(new Map(all.filter(([, p]) => p.fine)));
      } else {
        const map = layer === 'forest' ? this.forestTiles : layer === 'far' ? this.farTrees : this[layer];
        for (const key of [...map.keys()]) if (!wanted.has(key)) { const tl = map.get(key); if (tl?.engine) this._te?.removeTile(tl.engineKey ?? key); if (tl?.cards) { tl.cards.removeFromParent(); tl.cards.geometry.dispose(); } map.delete(key); }
        // the scatter's and far tiles' trees go into the tree engine as their tiles swap in (not before: no doubles)
        if (this._te) for (const [key, tl] of map) if (tl.engineTrees && !tl.engine) { tl.engineKey = `${layer}:${key}`; tl.engine = true; plantTile(this._te, tl.engineKey, tl.engineTrees); }
        if (!(layer === 'forest' && this._te) && !(layer === 'far' && this._te)) this._pool(layer).set(map.values(), cx, cz);
        if (layer === 'scatter' && this._te) { const [sx, sz, r] = want.scatterSquare; this._te.hideFar = [(sx - r) * 192, (sz - r) * 192, (sx + r + 1) * 192, (sz + r + 1) * 192]; this._te._at = null; }
        // the tree cards step aside where the real trees are (the scatter square around the camera)
        if (layer === 'far' && this.farCards) this.farCards.reach.value = this.farOn ? this.farUniform.value.x - this.farUniform.value.y * .5 - 60 : 1e9;
        if (layer === 'scatter' && this.farCards) {
          const [sx, sz, r] = want.scatterSquare;
          this.farCards.hide.value.set((sx - r) * 192, (sz - r) * 192, (sx + r + 1) * 192, (sz + r + 1) * 192);
        }
      }
    }
  }

  _pool(layer) {
    this.pools ||= {};
    if (!this.pools[layer] && layer === 'far') {
      this.pools.far = new InstancePool(this.group, 'Tree cards', (n) => this._farCardAsset(n), () => ({ cast: false, receive: false }));
    }
    if (!this.pools[layer]) {
      const flags = layer === 'forest'
        ? (name, tile) => ({ cast: tile.tier === 0 && !/^(goldenrod|blueberry|mossmat|branch|stone|juniper|fireweed|beargrass|huckleberry|talus|amoss|abranch|astone|ajuniper|alpenrose|lavender|ascree)/.test(name), receive: tile.tier === 0 })
        : (name, tile) => this._scatterFlags(name, tile);
      this.pools[layer] = new InstancePool(this.group, layer === 'cover' ? 'Ground cover' : layer === 'forest' ? 'Forest' : 'Scenery', (n) => this._asset(n), flags);
    }
    return this.pools[layer];
  }

  // ---- Tree cards: one camera-facing silhouette per tree beyond the real trees (not in forest-canopy scenes) ----
  _planFarTrees(cx, cz) {
    const want = new Map();
    if (this.forestLayout || this.landscape.city || !this.quality.farTreeM) return want;
    // with the real horizon on, stop short of where the ground starts to morph toward it
    const reach = this.farOn ? this.farUniform.value.x - this.farUniform.value.y * .5 - 100 : this.quality.farTreeM;
    const inner = (this.quality.scatterRange + .5) * 192, T = FAR_TREE_TILE_M;
    const tx = Math.floor(cx / T), tz = Math.floor(cz / T), r = Math.ceil(reach / T);
    for (let x = tx - r; x <= tx + r; x++) for (let z = tz - r; z <= tz + r; z++) {
      const near = Math.hypot(Math.max(x * T - cx, 0, cx - (x + 1) * T), Math.max(z * T - cz, 0, cz - (z + 1) * T));
      const far = Math.hypot(Math.max(Math.abs(x * T - cx), Math.abs((x + 1) * T - cx)), Math.max(Math.abs(z * T - cz), Math.abs((z + 1) * T - cz)));
      if (near > reach || far < inner) continue;   // out of reach, or wholly inside the real trees
      want.set(`${x}/${z}/${this.farOn ? 1 : 0}`, { x, z, d: near });
    }
    return want;
  }

  /** A tile of tree cards: the same planting rules as the scatter's trees, at a lower density. */
  *_farTreeJob(tx, tz) {
    const T = FAR_TREE_TILE_M, rand = randomSequence((tx * 19349663 ^ tz * 83492791) + this.config.seed + 4409);
    const vegetation = this.config.vegetation || {}, L = this.landscape;
    const lists = { conifer: [], broadleaf: [] }, colors = { conifer: [], broadleaf: [] };
    const m = new THREE.Matrix4(), p = new THREE.Vector3(), q = new THREE.Quaternion(), sc = new THREE.Vector3();
    const count = this.quality.candidates * (T / 192) ** 2 * FAR_TREE_DENSITY * (vegetation.density || 1);
    const te = this._treeEngine(), engineTrees = te ? [] : null;
    const add = (name, x, y, z, width, tall) => {
      // with the tree engine: its impostors (the same photos as the near trees), only beyond the real trees
      if (te) { if (te.index.has(`${name}:0`)) engineTrees.push({ x, y, z, sp: name, v: 0, s: width, sy: width * tall, rot: rand() * 6.283, farOnly: true }); return; }
      const kind = /^(broadleaf|palm)/.test(name) ? 'broadleaf' : 'conifer', size = this._farCardSize(name);
      if (!size) return;
      p.set(x, y - .3, z); sc.set(size.w * width * 1.1, size.h * width * tall, 1);
      lists[kind].push(m.compose(p, q, sc).clone());
      const c = size.color, k = 1.05 + rand() * .3;   // a touch lighter: flat cards read darker than the lit models
      colors[kind].push(c.r * k, c.g * k, c.b * k);
    };
    for (let k = 0; k < count; k++) {
      if (k % 24 === 23) yield;
      const x = tx * T + rand() * T, z = tz * T + rand() * T, pick = rand(), r1 = rand(), r2 = rand(), r3 = rand();
      const inland = this.inlandAt(x, z), y = this.heightAt(x, z);
      if (inland < 10 || y < 1 || L.isWater?.(x, z, y) || L.creekAt(x, z)) continue;
      if (L.canPlant && !L.canPlant(x, z)) continue;
      const slope = Math.hypot(this.heightAt(x + 6, z) - y, this.heightAt(x, z + 6) - y) / 6;
      if (L.mountain || L.real) {
        const v = L.vegetationAt(x, z);
        if (pick >= v.forest * (L.mountain ? .62 : .5) || slope > 1.1) continue;
        const name = L.mountain ? (v.east > .5 && r1 < .45 ? 'broadleaf0' : 'fir0') : (v.forest > .55 && v.valley > .3 ? 'fir0' : r1 < .6 ? 'broadleaf0' : 'pine0');
        add(name, x, y, z, .75 + r2 * .5, (name.startsWith('fir') ? 1.3 + r3 * .7 : .85 + r3 * .45) * (1 - (v.alpine || 0) * .45));
        continue;
      }
      const grove = .5 + Math.sin(x / 125 + Math.cos(z / 260)) * .32 + Math.sin(z / 180) * .22;
      if (!(grove > (this.config.biome === 'forest' ? .18 : .5) && pick < (vegetation.treeDensity ?? .14) * Math.max(this.config.biome === 'forest' ? .5 : 0, grove)
        && inland > 65 && slope < .8 && y < (vegetation.treelineM || Infinity))) continue;
      const name = vegetation.trees ? vegetation.trees[Math.floor(r1 * vegetation.trees.length)] : inland > 350 && grove > .7 ? 'pine0' : 'cypress0';
      if (name) add(name, x, y, z, .7 + r2 * .55, .8 + r3 * .45);
    }
    const packed = {};
    for (const kind of ['conifer', 'broadleaf']) if (lists[kind].length) packed[kind] = { matrices: packMatrices(lists[kind]), colors: Float32Array.from(colors[kind]) };
    return { x: tx * T, z: tz * T, size: T, lists: packed, engineTrees };
  }

  /** Card width, height and colour for a tree model (from the model's own size and mean vertex colour). */
  _farCardSize(name) {
    this._cardSizes ||= {};
    if (name in this._cardSizes) return this._cardSizes[name];
    const asset = this.kit.assets[`${name}-lod`] || this.kit.assets[name];
    let out = null;
    if (asset) {
      const g = asset.geometry; if (!g.boundingBox) g.computeBoundingBox();
      const b = g.boundingBox, color = new THREE.Color(.2, .3, .2), c = g.attributes.color;
      if (c) {
        // the foliage's colour: the mean of the upper two thirds (leaves, not trunk)
        let r = 0, gg = 0, bb = 0, n = 0;
        const pos = g.attributes.position, cut = b.min.y + (b.max.y - b.min.y) / 3;
        for (let i = 0; i < c.count; i++) if (pos.getY(i) > cut) { r += c.getX(i); gg += c.getY(i); bb += c.getZ(i); n++; }
        if (n) color.setRGB(r / n, gg / n, bb / n);
      }
      out = { w: Math.max(b.max.x - b.min.x, b.max.z - b.min.z), h: b.max.y - Math.max(0, b.min.y), color };
    }
    return (this._cardSizes[name] = out);
  }

  _farCardAsset(kind) {
    if (!this.farCards) this.farCards = makeTreeCards(this.uniforms);
    return this.farCards[kind];
  }

  /** Every streamed tile's stand-in group (for QC tools): scatter, ground cover and forest. */
  streamedGroups() {
    return [...this.scatter.values(), ...this.cover.values(), ...(this.forestTiles?.values() || [])].map((t) => t.group);
  }

  // ---- Forest tiles: wanted tiers by distance ----
  _planForestTiles(cx, cz) {
    const range = this.quality.forestRange, sx = Math.floor(cx / TILE_M), sz = Math.floor(cz / TILE_M);
    const want = new Map();
    for (let x = sx - range; x <= sx + range; x++) for (let z = sz - range; z <= sz + range; z++) {
      const d = Math.hypot((x + .5) * TILE_M - cx, (z + .5) * TILE_M - cz);
      if (d > (range + .6) * TILE_M) continue;
      want.set(`${x}/${z}`, { x, z, d, tier: d < this.quality.nearM ? 0 : d < this.quality.midM ? 1 : 2 });
    }
    return want;
  }

  /**
   * The tree engine (one for the game: toolbox/vegetation/tree-engine.js) for a forest scene, made when the kit's
   * assets are in: the scene's own pack models and materials (packKit), its near and mid tiers, the impostors past
   * them, the engine's per-tree LOD swaps and wind. Lit for the impostor photos by the world's own lights.
   */
  _treeEngine() {
    if (this._te !== undefined) return this._te;
    if (!this.renderer) return (this._te = null);
    if (this.config.engine2) return (this._te = this._engineTrees());   // [engine, 21 Dec 2026] js/engine/trees.js: the same planting, its own trees
    const lights = { hemi: this.scene.children.find((o) => o.isHemisphereLight), sun: this.scene.children.find((o) => o.isDirectionalLight) };
    const kit = packKit(this.kit.assets);
    // [suite] the common tree kit (the Endless map's species — grown, not modelled): a scene's suite.trees maps its
    // pack models' names onto them, so the planners keep their names and the engine draws the common species
    const swap = this.config.suite?.kit === 'common' ? this.config.suite.trees : null, fine = this.config.trees?.look === 'fine', trunks = this.config.trees?.trunks || null;   // [tree pilot, 20 Dec 2026] ([trunks v2, 20 Dec] "trees": { "trunks": "v2" }: vegetation/trunks.js)
    if (swap) {
      // ([alp trees] green shrubs unless it's fall; only the mapped species; one shape each on a phone, as the free-ride
      //  maps — the grown models are ~24 MB of Alpe d'Huez's heap with every shape)
      const onPhone = typeof navigator !== 'undefined' && PHONE_UA.test(navigator.userAgent || '');
      const common = makeEndlessTrees({ fine, trunks, summer: this.config.season !== 'fall', only: new Set(Object.values(swap)), shapes: !onPhone });
      // ([hetchhetchy] a species the common kit doesn't grow — the desert kit's ponderosa, its oaks — grown on its own)
      const missing = new Set(Object.values(swap).filter((sp) => !common.species[sp]));
      if (missing.size) Object.assign(common.species, makeUpstateTrees({ fine, trunks, desert: true, andes: true, italia: true, japan: true, aotearoa: true, norge: true, kaap: true, southern: true, maghreb: true, cordillera: true, austral: true, centralpark: true, regional: true, only: missing }).species);   // ([km18, 12 Dec] andes: the Valle del Cauca's)
      for (const [name, sp] of Object.entries(swap)) {
        // ([tree pilot] one set of pictures a kind, however many of the pack's models stand for it: the room goes to its ages)
        if (fine && common.species[sp]) { const K = this._oneKind ||= { by: new Map(), to: new Map() }, first = K.by.get(sp); if (first) { K.to.set(name, first); delete kit.species[name]; continue; } K.by.set(sp, name); K.to.set(name, name); }
        if (common.species[sp]) kit.species[name] = common.species[sp];
        // ([alp trees] an understory piece too — a pack's shrub onto a grown one: Alpe d'Huez's hazel, alder, willow)
        else if (common.understory?.[sp] && kit.understory[name]) kit.understory[name] = common.understory[sp];
      }
    }
    // [tree pilot, 20 Dec 2026] only what the scene plants, in its season: the photos' picture was shared by some 190 rows, most never drawn (palms and cactus on the Angliru, every maple's
    // autumn), so each tree had 119 px. What is left gets the room: about twice as sharp from the same memory
    if (fine) {
      const words = new Set((JSON.stringify([((Z) => [Z.bands, Z.alpine, Z.broadleaf, Z.conifer, Z.evergreen, Z.town, Z.roles, Z.high].map((v) => v && typeof v === 'object' && !Array.isArray(v) ? [Object.keys(v).filter((k) => typeof v[k] === 'number'), Object.values(v)] : v))(this.config.vegetation?.zones || {}), this.config.treeRows || [], this.config.vegetation?.trees || [], this.config.vegetation?.species || {}, this.config.streetTrees || {}]).match(/[A-Za-z]+\d*/g) || []).map((w) => w.replace(/\d+$/, ''))), K = this._oneKind;
      const used = new Set(); for (const [name, to] of K?.to || []) if (words.has(name.replace(/\d+$/, ''))) used.add(to); for (const name of Object.keys(kit.species)) if (words.has(name.replace(/\d+$/, ''))) used.add(K?.to.get(name) || name);
      if (!this.forest && swap) for (const name of Object.keys(swap)) used.add(K?.to.get(name) || name);      // (scattered trees only: the coast's and the canyon's scatter plants every kind of the map)
      if (used.size > 2) {
        for (const [name, sp] of Object.entries(kit.species)) { if (!used.has(name)) { delete kit.species[name]; continue; } if (sp.stages > 1 && this.config.season !== 'fall') kit.species[name] = { ...sp, variants: sp.variants.filter((_, i) => i % sp.stages === 0), turn: sp.turn.slice(0, 1), stages: 1 }; }
        const stand = [...used].find((n) => /beech|roverella|castagno|leccio/.test(n)) || [...used][0]; this._oneKind ||= { by: new Map(), to: new Map() }; this._oneKind.other = stand;
      }
    }
    // [osn-v2a] the route woods' grown species (upstate-trees.js; one form each), as rw_<name>: the scene's own trees keep theirs
    if (this.routeWoods) {
      const grown = makeUpstateTrees({ trunks, only: new Set(this.routeWoods.species), shapes: false });
      for (const [name, sp] of Object.entries(grown.species)) { kit.species[`rw_${name}`] = sp; this.routeWoods.stages[name] = sp.variants.length; }
    }
    // [osn-v3] the town trees' grown species (scene streetTrees.engine: town-trees.js), as tt_<name> (elm and plane are
    // the park forms)
    const TE = this.config.streetTrees?.engine;
    if (TE?.mix) {
      const grown = makeUpstateTrees({ trunks, only: new Set(Object.keys(TE.mix)), park: true, shapes: false });
      this._townStages = {};
      if (TE.scatter) this._townScatter = new TownTrees(TE);
      for (const [name, sp] of Object.entries(grown.species)) { kit.species[`tt_${name}`] = sp; this._townStages[`tt_${name}`] = sp.variants.length; }
    }
    // ([zwift-look] a scene's near band — "trees": { "nearM" } — its trees inside it drawn as their grown models)
    const phone = typeof navigator !== 'undefined' && PHONE_UA.test(navigator.userAgent || '');   // ([review 27 Nov] W15: graph/device.js)
    PETAL_GLOW.value = this.config.vegetation?.petalGlow ?? 0;   // [japan] blossom keeps its light in the shade
    this._te = new TreeEngine({ renderer: this.renderer, parent: this.group, quality: this.qualityKey, uTime: this.uniforms.uTime, lights, kit, shadows: !!this.quality.shadows, ...(({ reach, corridorM, swapS, sheen, nearRound, volume }) => (phone || this.qualityKey === 'low' ? { swapS, volume, nearRound } : { reach, corridorM, swapS, sheen, nearRound, volume }))(this.config.trees || {}), fine, ...(fine && !phone && this.qualityKey !== 'low' ? { fitCells: true, evenSpecies: true } : {}), near: (phone ? .6 : 1) * (this.config.trees?.nearM || this.config.routeWoods?.nearM || 0), nearMarked: !this.config.trees?.nearM && !!this.config.routeWoods?.nearM, scene: this.scene, releaseModels: true });   // ([vivid routes] the cards baked under the sky's light, as the maps')
    // [france, 15 Dec] planted rows beside the road (an avenue's planes, the North's poplars)
    if (this.config.treeRows?.length) for (const [key, list] of Object.entries(planTreeRows(this.config.treeRows, this.route, this.index, (x, z) => this.avenue?.groundAt(x, z) ?? this.heightAt(x, z), this.footprintPlan?.buildings, { avenue: this.config.avenue, toLocal: (la, lo) => this.proj.toLocal(la, lo) }))) plantTile(this._te, key, list.filter((t) => kit.species[t.sp]));
    this._plantGrand(this._te, kit, true);
    this._plantPark();
    return this._te;
  }
  /** [engine] The new engine's trees behind the planners' calls (engine2: { trees(terrain) }). */
  _engineTrees() {
    const te = this.config.engine2.trees(this); this._te = te; if (this.routeWoods) for (const n of this.routeWoods.species) this.routeWoods.stages[n] = 1;
    const TE = this.config.streetTrees?.engine; if (TE?.mix) { this._townStages = Object.fromEntries(Object.keys(TE.mix).map((n) => [`tt_${n}`, 1])); if (TE.scatter) this._townScatter = new TownTrees(TE); }
    if (this.config.treeRows?.length) for (const [key, list] of Object.entries(planTreeRows(this.config.treeRows, this.route, this.index, (x, z) => this.avenue?.groundAt(x, z) ?? this.heightAt(x, z), this.footprintPlan?.buildings, { toLocal: (la, lo) => this.proj.toLocal(la, lo), ...(this.config.treeTileM ? { tileM: this.config.treeTileM } : {}) }))) plantTile(te, key, list.filter((t) => te.kit.species[t.sp]));
    this._plantGrand(te, te.kit, false);
    this._plantPark(); return te;
  }
  /** [giants treatment] The scene's "grandTrees": trees set one by one, and the crowns of the great boles (toolbox/vegetation/grand-trees.js). */
  _plantGrand(te, kit, phone) { const C = this.config.grandTrees; if (!C || !this.landscape.frameAt) return; const by = {}; for (const t of planGrandTrees(C, { frameAt: (s) => this.landscape.frameAt(s), heightAt: (x, z) => this.heightAt(x, z), phone })) (by[`grand:${Math.floor(t.x / 480)},${Math.floor(t.z / 480)}`] ||= []).push(t); for (const [key, list] of Object.entries(by)) plantTile(te, key, list.filter((t) => kit.species[t.sp])); }
  /** [central park] The park's own trees into the engine, once both are there. */
  _plantPark() { if (!this._te || !this._parkTiles) return; const T = this._parkTiles; this._parkTiles = null; for (const [key, list] of Object.entries(T)) plantTile(this._te, key, list.filter((t) => this._te.kit?.species ? this._te.kit.species[t.sp] : true)); }

  /** ([race-day boards, 21 Dec] owner: barriers where the people are, the countryside open) Is metre s of the ride in a town? Five or more of the map's
   *  buildings within 80 m of the road there, or one of the scene's old-town stretches. */
  _townAt() {
    const B = this.footprintPlan?.buildings || [], G = 80, grid = new Map(); for (const b of B) { const k = `${Math.floor(b.x / G)},${Math.floor(b.z / G)}`; (grid.get(k) || grid.set(k, []).get(k)).push(b); }
    const zones = [...(this.config.oldTown?.stretches || []), ...(this.config.andenes?.zones || [])];
    return (s) => {
      if (zones.some((z) => s >= (z.fromM ?? z[0]) && s <= (z.toM ?? z[1]))) return true;
      const f = this.landscape.frameAt?.(s); if (!f) return false; let n = 0;
      for (let i = Math.floor((f.x - G) / G); i <= Math.floor((f.x + G) / G); i++) for (let j = Math.floor((f.z - G) / G); j <= Math.floor((f.z + G) / G); j++) for (const b of grid.get(`${i},${j}`) || []) if (Math.hypot(b.x - f.x, b.z - f.z) < 80) n++;
      return n >= 5;
    };
  }

  _makeForestTile(w) {
    const te = this._treeEngine();
    if (te) {
      // the engine draws every tier itself: the planner's full (near-tier) stand, once per tile
      const trees = recordsFromMatrices(this.forest.tile(w.x, w.z, 0), (name) => !!this.kit.assets[name]);   // [blocks] the planting API
      if (this.config.trees?.look === 'fine') for (const t of trees) {      // [scenery run 1] a conifer's lowest branches reach the ground: one beside the road is narrow enough to keep clear of the rider's lane
        const sp = this.config.suite?.trees?.[t.sp] || t.sp; if (!/spruce|fir|cedar|hemlock|sugi|hinoki|hemlock|larch/.test(sp)) continue;
        const h = this.index.nearest(t.x, t.z, 14); if (!h) continue; const d = segDist(this.index, h.i, t.x, t.z), e = te.index.get(`${this._oneKind?.to.get(t.sp) || t.sp}:0`), R = (e?.box.max.x || 0) * t.s;
        if (R > d - 4.2) { const k = Math.max(.35, (d - 4.2) / R); t.s *= k; t.sy *= Math.max(.7, k); }
      }
      if (this._oneKind) for (const t of trees) {      // [tree pilot] which of its kind's ages a tree is: by its place, so it never changes; the young ones stand together
        let to = this._oneKind.to.get(t.sp) || t.sp; if (!te.kit.species[to]) { if (te.kit.understory[to] || !this._oneKind.other) continue; to = this._oneKind.other; } t.sp = to; const K = te.kit.species[to], n = K?.variants.length || 1; if (n < 2) continue;
        const by = this.index.nearest(t.x, t.z, 24); if (by && segDist(this.index, by.i, t.x, t.z) < 11) continue;      // (beside the road the grown form, whose crown clears the rider: a young one's, or a broad one's, hung over the lane)
        const r = plantHash(t.x * 1.3 + 7, t.z * .9), young = vnoise(t.x / 38, t.z / 38); t.v = K.stages ? Math.min(n - 1, Math.floor(r * (K.shapes || 1))) * (K.stages > 1 ? K.stages : 1) : n >= 4 ? (r < young * .55 ? 1 : r < .62 ? 0 : r < .82 ? 3 : 2) : Math.floor(r * n);
      }
      for (let i = trees.length - 1; i >= 0; i--) {      // [route QC, 20 Dec 2026] nothing of a tree below 5.2 m within 4 m of the road's middle: its real limbs (trunks v2), not its crown's table size, decide (KM18: low saman and oak limbs across the lane)
        const t = trees[i], h = this.index.nearest(t.x, t.z, 22); if (!h) continue; const d = segDist(this.index, h.i, t.x, t.z), e = te.index.get(`${t.sp}:${t.v || 0}`); if (!e) continue;
        const k = laneFit(e, d, t.s, t.sy ?? t.s); if (k >= 1) continue;
        if (k < .55) { trees.splice(i, 1); continue; } t.s *= k; t.sy = (t.sy ?? t.s / k) * Math.max(.8, k);
      }
      plantTile(te, `${w.x}/${w.z}`, trees);
      return { x: w.x * TILE_M, z: w.z * TILE_M, size: TILE_M, tier: w.tier, engine: true, lists: {}, group: new THREE.Group() };
    }
    const lists = this.forest.tile(w.x, w.z, w.tier), packed = {};
    for (const [name, matrices] of Object.entries(lists)) if (this.kit.assets[name] && matrices.length) packed[name] = { matrices: packMatrices(matrices), colors: null };
    return { x: w.x * TILE_M, z: w.z * TILE_M, size: TILE_M, tier: w.tier, lists: packed, group: proxyGroup(packed, (n) => this._asset(n)) };
  }

  // Real ground height, lightly smoothed: the stylized patches are coarser than the real terrain, so blending
  // toward a smoothed target keeps neighbouring patches from opening cracks in steep country.
  _smoothRealHeight(x, z, fallback) {
    let sum = 0, n = 0;
    for (const [dx, dz] of [[0, 0], [70, 0], [-70, 0], [0, 70], [0, -70]]) {
      const h = this.realHeightAt(x + dx, z + dz);
      if (h != null) { sum += h; n++; }
    }
    return n ? sum / n : fallback;
  }

  /** Turn the hand-off to the real far terrain on or off (off when it can't load, e.g. offline). */
  setFar(on) {
    on = !!on;
    if (on === !!this.farOn) return;
    this.farOn = on;
    this.farUniform.value.z = on ? 1 : 0;
    setGroundHandoff(this.groundMaterial, on);   // 7.3b: the band fades the ground out over the far terrain (blended, no dither)
    // rebuild the ground so every patch knows the real height it morphs toward
    for (const mesh of this.patches.values()) mesh.geometry.dispose();
    this.patches.clear();
    this.groundPool?.clear(); this.groundPoolFine?.clear();
    // rebuild now, not next frame: an empty frame would show the sea plane through the missing ground
    const x = this._lastX, z = this._lastZ;
    this._lastX = Infinity;
    if (Number.isFinite(x)) this.update(x, z);
  }

  // Beyond the hand-off, stylized stand-ins (mesas, peaks, lakes) would double up with the real ones.
  _cullFar(cx, cz) {
    this.landmarks?.cullWalls?.(cx, cz);
    this.footprints?.cull(cx, cz);
    this.andenes?.cull(cx, cz); this.roadWalls?.cull(cx, cz);
    this.verge?.cull(cx, cz); this.paving?.cull(cx, cz);
    const limit = this.farUniform.value.x + this.farUniform.value.y * 0.5;
    for (const m of this.landmarkMeshes || []) m.visible = !this.farOn || m.userData.road || Math.hypot(m.position.x - cx, m.position.z - cz) - (m.userData.r || 0) < limit;
    // a scene can stop drawing lakes beyond a distance (lakeReachM: small far tarns cost a call each)
    const lakeReach = this.config.water?.lakeReachM ?? Infinity;
    for (const m of this.lakeMeshes || []) {
      const c = m.userData.c, d = c ? Math.hypot(c.x - cx, c.z - cz) - m.userData.r : Math.hypot(m.position.x - cx, m.position.z - cz) - Math.max(m.scale.x, m.scale.y);
      m.visible = (!this.farOn || d < limit) && d < lakeReach;
    }
    if (this.mistMeshes) for (const m of this.mistMeshes) m.visible = this.mistOpacity.value > 0 && (!this.farOn || Math.hypot(m.userData.c.x - cx, m.userData.c.z - cz) - m.userData.r < limit);
  }

  /**
   * Areas (PLAN 5.4): an area built but not drawn yet streams its ground, plants and city chunks around the
   * camera at a small frame budget, so it is ready when the world swaps to it. Its life doesn't run.
   */
  prepare(cx, cz, budgetMs = 2) {
    const deadline = performance.now() + budgetMs;
    if (Math.hypot(cx - this._lastX, cz - this._lastZ) >= 36) this._plan(cx, cz);
    if (this._want) this._build(deadline);
    this.stats.ready = this.patches.size;
    this.city?._stream(cx, cz, Math.max(.5, deadline - performance.now()));
  }

  /** [F111] Metres the chase camera's look point rises at (x, z): up into a glasshouse's dome (0 elsewhere). */
  cameraLookUp(x, z) { return (this.city?.glasshouses || this.glasshouses)?.lookUp?.(x, z) || 0; }

  /**
   * [osn-v3] The city's town trees (scene streetTrees.engine) into the tree engine, once the city has placed them: in
   * 192 m tiles (a tile far off and settled is skipped by the engine's re-sort), each at a stage its species grows, and
   * none where the route woods plant their own stand (no doubles in the lake park and Heger Holz).
   */
  _plantTownTrees() {
    this._townPlanted = true;
    const W = this.routeWoods, tiles = new Map();
    for (const t of this.city.engineTrees) {
      if (W?.plantsAt?.(t.x, t.z)) continue;
      t.v = Math.min(t.v, (this._townStages?.[t.sp] ?? 1) - 1);
      const key = `town:${Math.floor(t.x / 192)},${Math.floor(t.z / 192)}`;
      if (!tiles.has(key)) tiles.set(key, []);
      tiles.get(key).push(t);
    }
    for (const [key, list] of tiles) plantTile(this._te, key, list);
    this.townTreeCount = [...tiles.values()].reduce((a, l) => a + l.length, 0);
  }

  /** A ride or a race is finished: the scene's fireworks. */
  celebrate() { this.fireworks?.start(); }

  /** Every frame (the city's traffic, people and boats move continuously). */
  tick(camera, dt, rider) {
    if (this._te && this.camera) this._te.tick(this.camera);
    if (this._te && this.city?.engineTrees && !this._townPlanted) this._plantTownTrees();
    this.city?.tick(camera, dt, this.uniforms.uTime.value, rider);
    this.traffic?.tick(dt, rider);
    this.life?.tick(dt, camera); this.herds?.tick(camera);
    this.smallBirds?.tick(dt, camera);
    this.visitors?.tick(dt, camera);
    { const w = (this.uniforms.bfWet?.value ?? 0) > .25 ? 1 : 0; if (climate().wet !== w && (climate().wet > .25 ? 1 : 0) !== w) setClimate(climateOf(this.config, w)); }   // (it came on to rain: coats, hoods)
    this.raceDay?.tick(dt, camera); this.streetPeople?.tick(dt, camera); this.scenePeople?.tick(camera); this.trains?.tick(dt); this.streetKit?.tick(dt, camera); this.movers?.tick(dt, camera); if (this.parkEdge) { this.trafficKit?.tick(dt, camera); this.parkEdge.tick(dt, this.trafficKit, camera); this._cullPark(camera); } this._escort(dt, camera); this.grove?.tick(dt, this.camera?.getWorldDirection ? this.camera : camera); this.petalFall?.tick(dt);
    this.drawbridge?.tick(dt, this.camera?.position ? this.camera : camera);
    this.aurora?.tick(dt, camera); this.festive?.tick(dt, camera, this.renderer?.domElement?.height); this.glasshouses?.tick?.(dt, this.camera || camera, this.renderer?.domElement?.height); if (this.festive && !this.parkEdge) this._cullPark(camera); this.cityHaze?.tick(dt, camera);
    if (this.cityBlocks?.reachM && !((this._cbN = (this._cbN || 0) + 1) % 20 - 1)) { const p = (this.camera || camera)?.position; if (p) { const hit = this.index.nearest(p.x, p.z, 70), s = hit ? this.route.dist[hit.i] : -1; this.cityBlocks.within(p, (this.config.cityBlocks.reachFree || []).some(([a, b]) => s >= a && s <= b)); } }
    if (this._stars) { const q = this.config.cityBlocks.sparkle, on = this._gtS >= q.fromM && this._gtS < q.toM; for (const i of this._stars) i.hidden = !on; this.starU.value.set(this.uniforms.uTime.value % 100, on ? q.aboveM ?? 60 : 0); }
    for (const o of this._ownFx || []) o.tick(dt, this.camera || camera);
    if (this.greatTrees || this.skySleigh || this.fireworks || this.flypast || this.eveningFlight) { const c = this.camera || camera, h = this.renderer?.domElement?.height, p = c?.position; if (p && !((this._gtN = (this._gtN || 0) + 1) % 5 - 1)) { const hit = this.index.nearest(p.x, p.z, 70); this._gtS = hit ? this.route.dist[hit.i] : NaN; } this.greatTrees?.tick(dt, c, h, this._gtS); this.skySleigh?.tick(dt, c, h, this._gtS); this.flypast?.tick(dt, c, h, this._gtS); this.fireworks?.ride?.(this._gtS, this.rideM); this.eveningFlight?.tick(dt, this._gtS); this.fireworks?.tick(dt, c, h); }
    this.balloons?.tick(dt, rider);   // [uyuni treatment]
    if (this.zipLine) this.zipLine.tick(dt, rider ? rider.out : null);   // [jebeljais treatment]
    if (this.hoists && rider) this.hoists.tick(dt, rider.out);   // [meteora treatment]
    if (this.lineside) for (const q of this.lineside) q.tick?.(dt, this.camera || camera);   // [silverton treatment]
    this.redRock?.tick(this.uniforms.uTime.value, (this.camera || camera)?.position);
    this.afloat?.tick(dt, (this.camera || camera)?.position);   // [atlantic treatment]
    if (this.skyLanterns) { const p = camera?.position || camera, hit = p && this.index.nearest(p.x, p.z, 60); this.skyLanterns.tick(dt, hit ? this.route.dist[hit.i] : NaN); }
    if (this.petalStorm) { const p = camera?.position || camera, hit = p && this.index.nearest(p.x, p.z, 60); this.petalStorm.tick(dt, camera, hit ? this.route.dist[hit.i] : NaN); }
    if (this.petals) { const p = camera?.position || camera, hit = p && this.index.nearest(p.x, p.z, 60); this.petals.tick(dt, camera, hit ? this.route.dist[hit.i] : NaN); }   // [japan]
    if (this.leafStorm) { const p = camera?.position || camera, hit = p && this.index.nearest(p.x, p.z, 60); this.leafStorm.tick(dt, camera, hit ? this.route.dist[hit.i] : NaN); }   // [ghisallo treatment]
    this.footprints?.step?.();   // [ascenso polish] the building kit's near detail, a slice a frame
    this.furniture?.tick(camera?.position ? camera : { position: camera });
    this.crags?.tick(camera);   // [shared rocks]
    if (camera) this.scrub?.tick(camera);   // [scenery]
    this.homes?.tick(camera, this.uniforms.bfWet?.value || 0, this._night || 0);
    this.oldTown?.tick(camera, this.uniforms.bfWet?.value || 0, this._night || this._lampK || 0);   // [finish pilot]
    this.frontRow?.tick(camera?.position ? camera : { position: camera });   // [route polish 4]
    this.placed?.tick(camera?.position ? camera : { position: camera });   // [ascenso polish] the route kit's models: their LOD by distance (camera: a camera or its position)
    this.eventDay?.tick(dt, camera);
    this.subway?.tick(dt, rider);
    this.mapLife?.tick(camera, dt, rider);
  }

  setNight(v) {
    this._night = v; this.aurora?.setNight(v); this.city?.setNight(v); this.landmarks?.setNight(v); this.traffic?.setNight(v); this.life?.setNight(v); this.mapLife?.setNight(v);
    this.clouds?.material.color.set(v ? '#3b4157' : '#ffffff');
  }

  /** [paris treatment] How far on the city's lamps are, 0–1 (js/engine/ride-light.js): its windows, signs, street things, lanterns. */
  /** [monza, second round] the lamplight that falls on a rider at metre s of the lap: { crest: 0-1 from the lanterns on a banking (high: its side), hung: 0-1 from lamps on wires } */
  lampAt(s) { const o = this._lampQ ||= { crest: 0, hung: 0, high: 'left' }, L = this.config.bankedTrack; o.crest = 0; if (this.bankedTrack && L) for (let i = 0; i < L.length; i++) if (s > L[i].fromM && s < L[i].toM) { o.crest = this.bankedTrack.lampK(i, s); o.high = L[i].high || 'left'; } o.hung = this.hungLamps?.at(s) || 0; return o; }
  setDusk(v) { if (!this.duskU) return; this.duskU.value = .15 + .85 * v; this._lampK = v; this.cityBlocks?.signMaterial?.color.setScalar(.35 + .65 * v); }

  heightAt(x, z) { return this.landscape.heightAt(x, z); }
  setQuality(key) {
    this.quality = SCENERY_QUALITY[key] || SCENERY_QUALITY.balanced;
    this.qualityKey = SCENERY_QUALITY[key] ? key : 'balanced';
    this.city?.setQuality(this.qualityKey);
    if (this.forestTiles) { this.forestTiles.clear(); this.forestQueue = []; this._setCanopyStart(); if (this._te) { this._te.dispose(); this._te = undefined; } }
    this.scatter.clear(); this.cover.clear(); this.farTrees.clear();
    for (const pool of Object.values(this.pools || {})) pool.clear();
    // rebuild at once at the new detail (no budget), so the scenery doesn't vanish for a few frames
    const x = this._lastX, z = this._lastZ;
    this._lastX = Infinity;
    if (Number.isFinite(x)) this.update(x, z);
  }
  get loadingCount() { return this.stats.loading; }
  dispose() {
    this._fieldTex?.dispose(); this._fieldTex = null;
    this._te?.dispose(); this._te = null;
    this.disposed = true;
    if (!this.group) return;   // [F30] (a build released before it began)
    this.scene.remove(this.group);
    for (const mesh of this.patches.values()) mesh.geometry.dispose();
    this.groundPool?.dispose(); this.groundPoolFine?.dispose();
    for (const pool of Object.values(this.pools || {})) pool.dispose();
    this.farCards?.dispose();
    this.details?.dispose(); this.verge?.dispose(); this.paving?.dispose(); this.visitors?.dispose();
    this.farCity?.dispose(); this.andenes?.dispose?.(); this.roadWalls?.dispose(); this.smallBirds?.dispose(); this.straitBridges?.dispose(); this.petals?.dispose(); this.petalStorm?.dispose(); this.skyLanterns?.dispose(); this.leafStorm?.dispose(); this.aurora?.dispose();   // [ascenso polish]
    this.city?.dispose(); this.subway?.dispose();
    this.landmarkGeometries.forEach((g) => g.dispose()); this.landmarkGeometries.clear();
    this.surf?.geometry.dispose(); this.surf?.material.dispose(); this.landmarks?.dispose(); this.shoreTexture?.dispose(); this.bridges?.dispose(); this.traffic?.dispose(); this.life?.dispose(); this.herds?.dispose(); this.mapLife?.dispose();
    this.ocean?.geometry.dispose(); this.ocean?.material.dispose();   // ([F30] ?.: a build released half way)
    this.lakeMeshes?.forEach((m) => m.geometry.dispose()); this.riverMap?.dispose();
    this.lakeMaterial?.dispose(); this.mistMaterial?.dispose();
    this.segmentArches?.dispose(); this.segmentArches = null;
    for (const o of this._ownFx || []) o.dispose();
    for (const e of this.everyday || []) e.dispose(); this.everyday = null;
    this.redRock?.dispose(); this.afloat?.dispose(); this.settlement?.dispose(); this.oldTown?.dispose(); this.homes?.dispose(); this.crags?.dispose(); this.scrub?.dispose(); this.footprints?.dispose(); this.cityBlocks?.dispose(); for (const o of this._glassOwn || []) o.dispose?.(); this.festive?.dispose(); this.cityHaze?.dispose(); this.greatTrees?.dispose(); this.fireworks?.dispose(); this.skySleigh?.dispose(); this.flypast?.dispose(); this.balloons?.dispose(); this.hoists?.dispose(); this.zipLine?.dispose(); this.lineside?.forEach((q) => q.dispose()); this.eveningFlight?.dispose(); this.skyline?.dispose(); this.parkPaths?.dispose(); this.parkEdge?.dispose(); this.leafCarpet?.dispose(); this.avenue?.dispose(); this.streetKit?.dispose(); this.movers?.dispose(); this.drawbridge?.dispose(); this.trafficKit?.dispose(); this.grove?.dispose(); this.petalFall?.dispose(); this.streetLight?.dispose(); this.streetPeople?.dispose(); this.scenePeople?.dispose(); this.trains?.dispose(); this.frontRow?.dispose(); this.furniture?.dispose(); this.cables?.dispose(); this.dams?.dispose(); this.boards?.dispose(); this.raceDay?.dispose(); this.eventDay?.dispose(); this.hairpinWalls?.dispose();
    if (this.clouds) { this.clouds.material.uniforms.map.value.dispose(); this.clouds.material.dispose(); this.clouds.geometry.dispose(); }
    this.peakUniforms?.map.value?.dispose(); this.peakMaterial?.dispose(); this.peakClouds?.geometry.dispose();
    if (this.shadowAsset) { this.shadowAsset.geometry.dispose(); this.shadowAsset.material.map.dispose(); this.shadowAsset.material.dispose(); }
    this.roadside?.children.forEach((m) => { m.geometry.dispose(); m.dispose(); });
    this.roadside?.children[0]?.material.dispose();
    this._vines?.texture.dispose(); this._paint?.dispose(); this.groundMaterial?.dispose(); this.kit?.dispose();
    this.patches.clear(); this.scatter.clear(); this.cover.clear();
  }
}

/** Distance from (x, z) to the route polyline around point i (the segments either side). */
function segDist(index, i, x, z) {
  const { xs, zs } = index, n = xs.length;
  let best = Math.hypot(xs[i] - x, zs[i] - z);
  for (const j of [i - 1, i]) {
    if (j < 0 || j + 1 >= n) continue;
    const ax = xs[j], az = zs[j], bx = xs[j + 1] - ax, bz = zs[j + 1] - az, L = bx * bx + bz * bz;
    const t = L ? Math.max(0, Math.min(1, ((x - ax) * bx + (z - az) * bz) / L)) : 0;
    best = Math.min(best, Math.hypot(ax + bx * t - x, az + bz * t - z));
  }
  return best;
}
