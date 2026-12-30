// The 3D view of a free-ride road graph (PGH, js/graph.js): every street, trail and bridge of the graph, the
// ground round them, the rivers, the rider and the chase camera. No buildings, traffic, people or courses — the
// point is the road network. It answers the app the way js/world/world.js does (start, stop, setPath, setSource,
// readiness, …), so the ride screen, the turn prompt and the loading screen work unchanged.
//
// Streaming: the graph is cut into TILE-metre tiles (each edge in pieces of at most PIECE samples, each junction
// in the tile it sits in); the tiles within NEAR_M of the camera are built (roads, paint, bridge sides and the
// ground), nearest first within a per-frame budget, and the ones beyond FAR_M released.
//
// Ground: the graph's terrain grid (tools/build_pgh.py → <id>-ground.grid.bin.gz, 20 m) on a 12.8 m mesh, cut
// down beside the roads so a street on a hillside never disappears into it (the road's own height is the truth:
// the ground steps down to just under it and eases back up). Anything below the river level is river bed: one
// water plane at the pool level shows through there.
import { setClimate, setSheets } from './toolbox/life/figures/people.js'; import { climateOf } from './toolbox/life/figures/climate.js';
import * as THREE from '../../vendor/three.js';
import { celebrate } from './toolbox/core/win-swing.js';
import { rider as rideSpot } from './toolbox/core/ride-spot.js';
import { turnCadence } from './toolbox/core/pedal.js';
import { inView } from './toolbox/core/in-view.js';
import { dayAt, RIDE_DAY, rideFraction } from './toolbox/atmosphere/sun-curve.js';
import { corridorAlong } from './toolbox/vegetation/tree-engine.js';   // [test ride 28 Nov]
import { setWind } from './toolbox/atmosphere/wind.js';
import { makeProjection } from './geo.js';
import { decodeTerrain } from './toolbox/landscape/real-terrain.js';
import { CANAL, canalAt } from './toolbox/landmarks/cny-landmarks.js';
import { loadTerrainGrid } from '../terrain-grid.js';
import { lockedChase, CAMERAS, CHASE, DEFAULT_CAMERA, leanAlong, stepLean, PACER_LANE, ROAD_LIFT } from './pose.js';
import { loadRider, RIDER_RIM } from './rider.js';
import { wearPlayerKit } from '../kit/current.js';   // [rider kit] the player's kit
import { cyclists } from './toolbox/life/population.js';   // [27 Nov] half the cyclists
import { RoadLife } from './toolbox/life/road-life.js';
import { ParkLife } from './toolbox/life/park-life.js';   // [nyc-alive] the park's life round the drive (profile.parkLife)   // [nyc-detail] runners and pedicabs on Central Park's drives (profile.roadLife)
import { RoadRiders } from './toolbox/life/road-riders.js';   // [gap 15] other riders on the road
import { RaceRiders, RACE_NEAR, RACE_SHADOWS } from './toolbox/life/race-riders.js';   // [features, 12 Dec] a race's field
import { CourseArches } from './toolbox/roadside/course-arches.js';
import { GhostRider } from './toolbox/life/ghost-rider.js';   // [1.3.2] your best, beside you   // [1.3.1] the start and finish arches on a planned path (and the finish's crowd)
import { RoadsideCommerce } from './toolbox/city/roadside-commerce.js';   // [business pass] gas stations, fast food, strip malls
import { FarTerrain } from './toolbox/landscape/far-terrain.js';   // [evidence 27 Nov] the land beyond the ground, out to ~45 km
import { makeSkyDome } from './toolbox/atmosphere/sky-dome.js';
import { applyLean } from './toolbox/materials/lean-lit.js';
// ([shader plan P4, 9 Dec] opt-in only (globalThis.BF_LEAN): measured 0.1 ms saved on the M4, under the 1 ms bar for a visible change. What's lit the lighter way (lean-lit.js): the crowds, animals, street furniture, wires,
//  palms, buildings and their detail, the far cars and riders — not the rider, the road, the ground, water or the trees)
const LEAN_NAMES = /crowd|sheep|horse|cow|holstein|goat|pony|donkey|deer|animal|Street furniture|Wires|palm|Barge|Buildings|Homes|Home detail|Parked cars far|Road riders \(far\)|figures|spectators/i;
import { drawFrame, postFor, postTierFor, shadowFor, disposeFrame, farCascade, riderShadow } from './pipeline.js';   // [visual rework] the shared frame pipeline
import { createRenderer, pixelRatioFor, QualityGovernor, GpuTimer, snapShadowBox, teardownWorld, cutoutsLast, HORIZON_LEVEL } from './render-core.js';
import { PBR_HEX } from './toolbox/materials/pbr-sets.js';
import { litMaterial } from './toolbox/materials/lit.js';
import { AtmosphereModel, AP_MAX } from './toolbox/atmosphere/atmosphere-model.js';
import { buildValleyMap } from './toolbox/atmosphere/valley-mist.js';
import { anchor } from './toolbox/core/shader-patch.js';
import { GroundCover, tuftGeometry } from './toolbox/landscape/ground-cover.js';
import { bladeClumpGeometry, bladeMaterial, BLADE_REACH, BLADE_FADE, BLADES, BLADE_FAR_M } from './toolbox/landscape/grass-blades.js';
import { grassMaterial } from './toolbox/landscape/grass-cards.js';
import { loadPbrSets, ROAD_PBR, GROUND_PBR, ROCK_PBR, roadSetFor } from './toolbox/materials/pbr-sets.js';
import { SkyEnvironment } from './toolbox/atmosphere/environment.js';
import { resolveMapDefinition } from './toolbox/map-definition.js';
import { SURFACE_SUN, loadSurfaceDetail } from './toolbox/materials/surface-detail.js';
import { MOBILE, PHONE_UA } from './graph/device.js';
import { TileBatcher } from './graph/tile-batch.js';   // [perf wave B, #6]
import { inRing, inRingGrown, inPairs } from './graph/poly.js';
import { curvePoint, curve, deckSpans } from './graph/curves.js';
import { planJunctions } from './graph/junction-plan.js';
import { TILE, WATER_ABOVE, BANK_CAP, BANK_SLOPE } from './graph/constants.js';
import { installTileJobs, bankProfile } from './graph/tile-builder.js';
// [review 27 Nov] W13: the roads' and the ground's shaders live in the toolbox now (pure factories, cache keys as they were)
import { CLOUD_T, ROAD_SAND, roadSurfaceMaterial, wornPaintMaterial, sideMaterial } from './toolbox/materials/graph-road.js';
import { trimRoadMaterial, trimSideMaterial, trimGroundMaterial } from './toolbox/materials/lv-trim.js';   // (Long Valley's trim sheet on its ways: profile.trims)
import { groundMaterial } from './toolbox/materials/graph-ground.js';
/** The clouds' clock (their shadows drifting over the ground and the roads; puddles' glints): seconds. */
export { CLOUD_T };
import { PerfMonitor } from './perf.js';
import { BakedLighting } from './toolbox/atmosphere/baked-light.js';
import { ShaderWarmer } from './toolbox/core/shader-warm.js';
import { runSlice } from './toolbox/core/jobs.js';
import { installEffects } from './toolbox/effects/index.js';
import { mapProfile } from './toolbox/map-profile.js';
import { LEAF_NEAR } from './toolbox/vegetation/leaf-cards.js';   // [nyc-detail 5 Dec] profile.nearCardFade
import { makeParkMaterial } from './toolbox/materials/park-surfaces.js';
import { makeMasonryMaterial } from './toolbox/materials/stonework.js';

export { TILE };
export const PIECE = 32;            // samples: an edge is cut into pieces of at most this many (320 m) for the tiles
export const NEAR_M = 2400;         // tiles whose centre is within this of the camera are built…
export const FAR_M = 3200;          // …and released beyond this
const REACH_LOW = { near: 1700, far: 2300 };   // Low (phones): fewer tiles, the fog nearer
const BUDGET_MS = 6, PRELOAD_BUDGET_MS = 40;
// ([cdb polish 2, 12 Dec] High: the static meshes cast into the live map near the rider — the building kit's (baked-light.js nearCast))
const NEAR_CAST = /^Buildings /;
const RIDER_LANE = 0.22;
const BED_BELOW = 1.2;              // ground this close above the pool (or under it) is pushed down to river bed
// ([review 27 Nov] the drawing buffer's pixel ratio by quality — 1.5 on a 2× screen with 4× MSAA, the anti-aliasing
//  review of 23 Nov — lives in render-core.js pixelRatioFor; its constant left this file, its comment stayed)
// [test ride 28 Nov] "texture pop-in is happening too close to the rider": the grass tufts' reach (m), out from 38 / 48 /
// 64, their fade-in spread over the outer half (ground-cover.js fadeAt) — they grow in well away from the bike
const GRID_CELL = TILE / Math.round(TILE / 12.8);   // [test ride 28 Nov] the ground mesh's spacing (graph/tile-builder.js GROUND_CELL)
const GRASS_REACH = { low: 38, balanced: 80, high: 100, ultra: 120 };   // ([7 Dec] user: "grass fade in still too close to the rider": 50 / 66 → 80 / 100)
// ([7 Dec] the tufts thinned past 30 m to 45 % by the edge, as the blades are — the wider reach for about twice the tufts,
//  not three times — and fading over the last 45 %)
const GRASS_FADE = (R) => ({ from: R * .55, thin: [30, R] });
const WANT_STEP = 50;                // m the camera goes before the wanted tiles are sorted again ([review 27 Nov] _stream)
const SPILL_IN = 350, SPILL_OUT = 550;   // the ways' spill strips: built within, dropped past (m from a tile's edge)
const KERB = 0.35;                  // the ground's top this far under the road beside it…
const SHELF = 13;                   // …for this far beyond its edge (a ground cell: no triangle reaches over the road)…
const CUT_EASE = 0.75;              // …then back up at this slope (m per m)
const CLEAR = 7;                    // under a bridge deck the ground is at least this far down (the terrain tiles can hold the deck itself)
const CUT_REACH = 40;               // m from a road's edge: beyond this the ground is left as it is
const FILL_SLOPE = 0.66;            // an embankment's side: down 1 m per 1.5 m out (no skirt hanging over a hollow)
const FILL_REACH = 25;              // m from a road's edge the fill reaches
const ABUT_M = 12;                  // m of a deck from its end that stand on an abutment (the ground filled up to under it)
const BANK_RING_M = 9;              // m round a pool's outline its bank is shaped (pools with a ring: NYC)
// ([review 27 Nov] the comments above had run onto one line in a merge: each back beside its own constant)


const TIMES = {
  morning: { label: 'Morning', elev: 16, az: 105, sky: '#9cc0e6', fog: '#e8dccb', hemiSky: '#f6eedf', hemiGround: '#8e8a78', sun: '#ffe2b8', sunI: 1.5, hemiI: 1.25, exposure: 1.0 },
  midday: { label: 'Midday', elev: 55, az: 200, sky: '#7fb0e0', fog: '#cfdde8', hemiSky: '#ffffff', hemiGround: '#a39b88', sun: '#ffffff', sunI: 1.7, hemiI: 1.25, exposure: 1.0 },
  golden: { label: 'Golden hour', elev: 8, az: 258, sky: '#7d8fbf', fog: '#f0c290', hemiSky: '#ffe6c8', hemiGround: '#8a7a64', sun: '#ffc27a', sunI: 1.6, hemiI: 1.2, exposure: 1.05 },
  night: { label: 'Night', elev: 40, az: 150, sky: '#0d1730', fog: '#1c2440', hemiSky: '#7d8fbf', hemiGround: '#2b2b35', sun: '#b4c6ea', sunI: 0.35, hemiI: 0.55, exposure: 1.2, night: true },
};

// CNY, SKAN's golden hour (fixed, baked): the sun a little higher than the generic golden (16°, not 8°) so it still
// lights the fields and its baked shadows read, stronger and warmer against a softer sky light; long shadows to the ENE
const GOLDEN_UPSTATE = { label: 'Golden hour', elev: 16, az: 250, sky: '#a3b6d6', fog: '#cfd3d4', hemiSky: '#ffe8cf', hemiGround: '#7d725e', sun: '#ffcf92', sunI: 2.7, hemiI: 1.12, exposure: 1.14 };
// [photo look, 8 Dec] (user: move Long Valley toward their reference photos — a green valley on a clear day) ?look=photo:
// a higher sun (30°) with a weaker, warm sky fill — clearer light and shade on canopies and slopes — haze further out, and
// a grade with the game's own warmth and saturation. Stands in for the fixed golden hour (its shadows baked for this sun)
const PHOTO_DAY = { label: 'Daylight', elev: 30, az: 225, sky: '#9cb7d9', fog: '#c8cdcb', hemiSky: '#efe5cf', hemiGround: '#776a47', sun: '#ffe4c0', sunI: 3.4, hemiI: .84, exposure: 1.05 };
// ([8 Dec, round 3] user: "the same saturation / warmth levels as the original game image" — the golden grade's warmth and
//  saturation (measured: greens' hue ~71°, saturation ~.69, red over blue ~.23), with more contrast for the sunlight)
const PHOTO_GRADE = { temperature: .1, contrast: 1.16, saturation: 1.04, gamma: .99, gain: [1.02, 1, .97], lift: [.004, .002, 0], shadows: [.5, .49, .48], highlights: [.56, .51, .45], split: .32, bloom: .05, vignette: .35 };
const PHOTO_HAZE = { near: 650, far: 9000 };
// [sky and atmosphere, 8 Dec] the model's settings: the aerosols × Earth's (a hazy summer valley), the aerial
// perspective's strength, the valley mist's density at the floor of a deep valley (1/m), the clouds (user: "partly
// cloudy, more drama" — more cover, darker bellies)
/** [sky and atmosphere] the valley mist's colour: water droplets scatter every colour alike — the horizon's brightness, a
 *  pale grey-white a touch toward the sky and the sun, not the air's Rayleigh blue. */
function mistColour(out, A, k) {
  const h = A.horizon, l = .2126 * h.r + .7152 * h.g + .0722 * h.b;
  return out.setRGB(l, l, l).lerp(h, .18).multiply(new THREE.Color(1, 1, 1).lerp(A.sunColor, .25)).multiplyScalar(k * 1.1);
}
/** [10 Dec, desert pass 3] Long Valley's north shore desert in the photo look (user: "clear and hot", blended by where
 *  the rider is): almost no cloud, its shadows gone, a whiter haze, the shade less filled, a warmer harder grade. */
const DESERT_AIR = { cover: .12, dark: .2, apUp: .35, shadeFill: .82, grade: { temperature: .17, contrast: 1.22, saturation: .98, gain: [1.04, 1, .93], highlights: [.6, .53, .44] } };
const PHOTO_AIR = { haze: 1.2, skyK: .6, apK: .6, mist: 1 / 2600, cover: .74, dark: .42, cloudShadow: 1 };   // ([Long Valley visual pass, 9 Dec] cloudShadow: the post pass's cloud shadows' strength)
/** [road edges] a stone: a squashed, faceted lump ~0.2 m across, sat a little into the ground (a few kinds by the seed). */
// ([maps port, 11 Dec] urban.md: "flat-faceted grey boulders … read as paper shards", PGH's Schenley and every NYC path)
// a rounded stone — the once-subdivided icosahedron, smooth normals, sunk a little — not 20 flat facets
function stoneGeometry() {
  const g = new THREE.IcosahedronGeometry(.17, 1), p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), k = 1 + .18 * Math.sin(x * 41 + y * 17 + z * 29); p.setXYZ(i, x * k * 1.1, y * .55 * k, z * k * .9); }
  // (smooth: each corner's normal from the stone's centre, the squashed height undone — the duplicated corners agree)
  const nr = new Float32Array(p.count * 3);
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i) / .55, z = p.getZ(i), l = Math.hypot(x, y, z) || 1; nr.set([x / l, y / l, z / l], i * 3); }
  g.setAttribute('normal', new THREE.BufferAttribute(nr, 3)); g.translate(0, .015, 0);
  return g;
}
const stoneMaterial = () => litMaterial({ color: 0xffffff, roughness: .95 }, 'default');
const photoLook = () => typeof location !== 'undefined' && new URLSearchParams(location.search).get('look') === 'photo';

const _v = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0);

/** An object that never moves: its matrices set now, never recomputed per frame. */
export function freezeMatrix(o) {
  o.updateMatrixWorld(true);
  o.traverse((c) => { c.matrixAutoUpdate = false; c.matrixWorldAutoUpdate = false; });
  return o;
}
/** A grid cell's number (Map keys: numbers, not strings — these lookups run millions of times as tiles build). */
export const cellKey = (i, j) => (i + 0x8000) * 0x10000 + (j + 0x8000);
/** Spatial hash of road samples, for shaping the ground: cell → [x, z, top, halfWidth, fill, …] (top: the highest the ground may be at the
 *  road's edge; fill: the lowest — an embankment under a road above the ground, an abutment under a deck's end; NaN: none). */
/**
 * [nyc-alive, item 1] A map's ground raised in smooth bumps (profile.groundLift: [{ lat, lon, r, h }] — a raised cosine
 * of radius r m, h m at its centre) where its ways were lifted to the real profile (NYC: the top of Harlem Hill, ~7 m
 * over the z14 tiles): the lawns and woods round them rise too, not just the road's embankment. None: unchanged.
 */
export function liftGround(ground, lifts, proj) {
  if (!ground || !lifts?.length) return ground;
  const L = lifts.map((q) => { const p = proj.toLocal(q.lat, q.lon); return { x: p.x, z: p.z, r: q.r, h: q.h }; });
  const at = ground.at.bind(ground);
  ground.at = (x, z) => { let h = at(x, z); for (const q of L) { const d = Math.hypot(x - q.x, z - q.z); if (d < q.r) h += q.h * 0.5 * (1 + Math.cos(Math.PI * d / q.r)); } return h; };
  return ground;
}

// ([cdb polish, 11 Dec, bridges review item 1] opts.abutments — Côte des Brumes: under a deck's last metres the abutment's fill
//  stands (deck − 1.2 m), not the span's 7 m clearance: the cap had dug a ~7 m pit at every deck end, overriding the fill.
//  Only where the deck is long enough to have a span between its abutments (a short deck keeps its clearance end to end).)
export function roadHash(edges, widths, cell = 32, kerbM = KERB, opts = {}) {
  const grid = new Map(), wf = typeof widths === 'function' ? widths : (e) => widths[e.kind] || 7;
  for (const e of edges) {
    const half = wf(e) / 2 + (e._walk ? e._walk : 0);   // (a sidewalk: the ground keeps under it too)
    // a deck sample this near its deck's end (toEnd) stands on the abutment
    const { deck, toEnd } = deckSpans(e);
    // (a hero area's singletrack: the coarse ground kept well under it — the area's fine floor, old-growth.js, is drawn
    //  over the cut and meets the trail's tread)
    const kerb = e._cf ? 0.6 : kerbM;
    let abut = null;
    if (opts.abutments) { abut = new Uint8Array(e.n + 1); for (const [a, b] of e.bridges || []) { const lim = Math.min(ABUT_M, (b - a) * 5 - 8); for (let k = a + 1; k < b; k++) if (toEnd[k] <= lim) abut[k] = 1; } }
    const fillAt = (k) => (!deck[k] ? e.ele[k] - kerb : (abut ? abut[k] : toEnd[k] <= ABUT_M) ? e.ele[k] - 1.2 : NaN);
    for (let i = 0; i <= e.n; i++) {
      // the sample and, between samples, the midpoint (10 m samples: a 5 m cut-off would leave notches)
      const below = (k) => (deck[k] ? (abut?.[k] ? 1.2 : CLEAR) : kerb);
      const pts = [[e.x[i], e.z[i], e.ele[i] - below(i), fillAt(i)]];
      if (i < e.n) pts.push([(e.x[i] + e.x[i + 1]) / 2, (e.z[i] + e.z[i + 1]) / 2, (e.ele[i] + e.ele[i + 1]) / 2 - Math.max(below(i), below(i + 1)), (fillAt(i) + fillAt(i + 1)) / 2]);
      for (const [x, z, y, f] of pts) {
        const key = cellKey(Math.floor(x / cell), Math.floor(z / cell));
        let arr = grid.get(key);
        if (!arr) grid.set(key, (arr = []));
        arr.push(x, z, y, half, f);
      }
    }
  }
  for (const [k, a] of grid) grid.set(k, Float64Array.from(a));
  return {
    cell, grid,
    /** The samples in cell (i, j): [x, z, y, half, fill, …] or undefined. */
    cellAt: (i, j) => grid.get(cellKey(i, j)),
    /** The highest the ground may be at (x, z): under every road near it (Infinity: no road near). */
    cap(x, z, reach = CUT_REACH) {
      const r = Math.ceil(reach / cell), cx = Math.floor(x / cell), cz = Math.floor(z / cell);
      let cap = Infinity;
      for (let i = -r; i <= r; i++) for (let j = -r; j <= r; j++) {
        const arr = grid.get(cellKey(cx + i, cz + j));
        if (!arr) continue;
        for (let k = 0; k < arr.length; k += 5) {
          const dx = arr[k] - x, dz = arr[k + 1] - z, d = Math.sqrt(dx * dx + dz * dz) - arr[k + 3];
          if (d > reach) continue;
          const c = arr[k + 2] + Math.max(0, d - SHELF) * CUT_EASE;
          if (c < cap) cap = c;
        }
      }
      return cap;
    },
    /**
     * [maps port, 11 Dec] (profile.blockFlat) The highest a city block's ground may be at (x, z): level with the street for
     * `shelf` m past its edge, then up at `ease`, and up steeply (`rise`) over the last `fade` m before `reach` — so the
     * cut meets the ground again inside its reach (Infinity: no street near).
     */
    blockCap(x, z, o) {
      const r = Math.ceil(o.reach / cell), cx = Math.floor(x / cell), cz = Math.floor(z / cell);
      // (the block's own street — the near ones weighted by closeness, never a street on a deck or one far below — not
      //  the lowest street in reach: beside a hollow's bridges that cut terraces into the slopes)
      let sw = 0, sc = 0;
      for (let i = -r; i <= r; i++) for (let j = -r; j <= r; j++) {
        const arr = grid.get(cellKey(cx + i, cz + j));
        if (!arr) continue;
        for (let k = 0; k < arr.length; k += 5) {
          if (!(arr[k + 4] > -Infinity)) continue;   // (a deck: no fill under it)
          const dx = arr[k] - x, dz = arr[k + 1] - z, d = Math.max(0, Math.sqrt(dx * dx + dz * dz) - arr[k + 3]);
          if (d > o.reach) continue;
          const c = arr[k + 2] + Math.max(0, d - o.shelf) * o.ease + Math.max(0, d - (o.reach - o.fade)) * o.rise, wgt = 1 / ((d + 4) * (d + 4) * (d + 4));
          sw += wgt; sc += c * wgt;
        }
      }
      return sw ? sc / sw : Infinity;
    },
    /** The lowest the ground may be at (x, z): the embankments and abutments of the roads near it (-Infinity: none). */
    fill(x, z) {
      const r = Math.ceil(FILL_REACH / cell), cx = Math.floor(x / cell), cz = Math.floor(z / cell);
      let fill = -Infinity;
      for (let i = -r; i <= r; i++) for (let j = -r; j <= r; j++) {
        const arr = grid.get(cellKey(cx + i, cz + j));
        if (!arr) continue;
        for (let k = 0; k < arr.length; k += 5) {
          const f0 = arr[k + 4];
          if (!(f0 > -Infinity)) continue;
          const dx = arr[k] - x, dz = arr[k + 1] - z, d = Math.sqrt(dx * dx + dz * dz) - arr[k + 3];
          if (d > FILL_REACH) continue;
          const f = f0 - Math.max(0, d) * FILL_SLOPE;
          if (f > fill) fill = f;
        }
      }
      return fill;
    },
  };
}

// [plants phase 3, 27 Nov] the desert's ground cover, tuft by tuft (toolbox/landscape/ground-cover.js, one draw): which
// grass card, its colour and height by the cover under it (claude/desert-plant-life-plan.md) — bunchgrass on the flats
// and benches, cheatgrass thick on the disturbed strip beside the road and in town, fall forbs scattered, Indian
// ricegrass pale on the dunes, a few in the slickrock's cracks
const TUFT = Object.freeze({
  bunch: { cell: 5, h: 2, tint: [.95, .95, .92] }, cheat: { cell: 6, h: 1.25, tint: [1, .96, .95] },
  forb: { cell: 7, h: 2.3, tint: [1, 1, 1] }, rice: { cell: 5, h: 1.7, tint: [1.08, 1.04, .98] }, lawn: { cell: 0, h: 1, tint: [.8, .82, .62] },
  // (the shrubs near the rider, at the cover the ecology reports — big sagebrush 6–20%, Davies et al. 2006: the tree
  //  engine's 3D shrubs, one spot per 8 m, reach ~2%; these fill to the real cover inside the tufts' 48 m, as the
  //  verge's leafy scrub card in each shrub's own colours)
  sage: { cell: 4, h: 2.3, w: 2.2, tint: [.74, .78, .66] }, sageS: { cell: 4, h: 1.6, w: 1.6, tint: [.78, .8, .7] },
  snake: { cell: 4, h: 1.1, w: 1.1, tint: [.78, .74, .36] }, rabbit: { cell: 4, h: 2, w: 1.8, tint: [.8, .76, .42] },
  salt: { cell: 4, h: 2, w: 2, tint: [.82, .83, .74] }, sandsage: { cell: 4, h: 2, w: 2, tint: [.86, .89, .78] },   // (silvery: lighter than they're drawn — the first census shots had them charcoal in the low sun)
  black: { cell: 4, h: 1.4, w: 1.5, tint: [.42, .43, .39] },
});
for (const k of Object.values(TUFT)) Object.freeze(k);
const tuftHash = (x, z) => { const v = Math.sin(x * 12.9898 + z * 78.233) * 43758.5453; return v - Math.floor(v); };
// ([review 27 Nov] the answer written into `out` (one object a world, read at once by ground-cover.js) from the frozen
//  kinds: it had spread a new { d, ...kind } for every tuft planted — ~460 a cell, 7–9 cells a crossing)
export function desertTuft(c, x, z, GRASS, out = {}) {
  if (c.onRoad(x, z, 1.2) || c.inWater?.(x, z)) return 0;
  const k = c.landAt(x, z), r = tuftHash(x, z), verge = c.onRoad(x, z, 7);
  let d = GRASS[k] || 0;
  if (verge && k !== 5) d = Math.max(d, .45);   // (the road's disturbed strip: cheatgrass, whatever the cover)
  if (!d) return 0;
  d *= .25 + 1.3 * tuftHash(Math.floor(x / 9) + .31, Math.floor(z / 9) + .17);   // (in patches, not a sown field)
  // (a shrub's share: about a tenth of the spots on the sage flats — 3.2 spots/m² × d × share × ~1 m² a shrub ≈ the
  //  published cover; the plant census, tools/reference/plant_census.py, measures it)
  const s = tuftHash(x * 1.7 + 3.1, z * 1.3 + 7.7);
  const shrub = verge ? (s < .1 ? (s < .07 ? TUFT.snake : TUFT.rabbit) : null)
    : k === 41 ? (s < .13 ? (s < .06 ? TUFT.sage : s < .08 ? TUFT.sageS : s < .1 ? TUFT.rabbit : s < .115 ? TUFT.snake : TUFT.salt) : null)
      : k === 40 ? (s < .08 ? (s < .05 ? TUFT.sage : TUFT.snake) : null)
        : k === 5 ? (s < .35 ? (s < .28 ? TUFT.sandsage : TUFT.rabbit) : null)
          : k === 42 ? (s < .15 ? TUFT.black : null) : null;
  const kind = shrub || (verge ? (r < .7 ? TUFT.cheat : r < .85 ? TUFT.forb : TUFT.bunch)
    : k === 5 ? TUFT.rice : k === 43 ? (r < .5 ? TUFT.cheat : r < .8 ? TUFT.lawn : TUFT.forb)
      : k === 41 ? (r < .6 ? TUFT.bunch : r < .82 ? TUFT.cheat : TUFT.forb) : (r < .75 ? TUFT.bunch : TUFT.forb));
  out.d = d; out.cell = kind.cell; out.h = kind.h; out.w = kind.w; out.tint = kind.tint;
  return out;
}

/** [review 27 Nov] every mesh in `root`, now and as it's added (to root or to any group in it, however deep), takes
 *  the live shadow map — the baked maps' moving shadows (_frame had walked the tiles' and the city's trees every 30
 *  frames to find the new ones: thousands of objects). */
export function receiveOnAdd(root, thin = null) {
  const hook = (g) => { g.userData._rsAdd = 1; const add = g.add; g.add = function (...objs) { const r = add.apply(this, objs); for (const o of objs) mark(o); return r; }; };
  const mark = (o) => {
    // [lean light, 4 Dec] (a map's profile.lean.smallThings; layering review item 3) the small and thin things — wires,
    // lamps, mailboxes, fences, signs, birds, yard detail — neither take nor cast the live shadow: a few pixels each,
    // they paid its five taps near the rider and drew into its map. (Their meshes added later stay off: three's default.)
    if (thin && o.name && thin.test(o.name)) { o.traverse((c) => { c.userData.thin = 1; c.userData._rs = 1; c.userData._rsAdd = 1; if (c.isMesh) { c.receiveShadow = false; c.castShadow = false; } }); return; }
    o.traverse((c) => { if (c.isMesh) { if (!c.userData._rs) { c.userData._rs = 1; c.receiveShadow = true; } } else if (!c.userData._rsAdd) hook(c); });
  };
  mark(root);
}
/** [lean light] the small and thin things, by their groups' names (receiveOnAdd's `thin`). */
// (solid things only: the sun's beams, the lamps' glows, smoke and drifting leaves are effects with their own shaders — the
//  beams read the shadow map for their light and went dark in the first try)
export const THIN_THINGS = /^(Wires|Birds|Lamps(?! glows)|Mailbox|Fence|Park fence|Signs|Benches|Street furniture|Home detail|Weeds|Flowers)/i;

/** [review 27 Nov] the n lamp heads nearest (x, z) within r, from a city's tiles (graph-city.js t.lampHeads: x, y, z),
 *  written to out (x, y, z each), nearest first; the count found. No allocation: the 3 × 3 tiles round the point. */
export function nearestLampHeads(city, x, z, r, out, n) {
  const T = city?.tiles; if (!T) return 0;
  const D = nearestLampHeads.d ||= new Float64Array(16);
  let found = 0;
  const ci = Math.floor(x / TILE), cj = Math.floor(z / TILE), r2 = r * r;
  for (let i = ci - 1; i <= ci + 1; i++) for (let j = cj - 1; j <= cj + 1; j++) {
    const H = T.get(`${i},${j}`)?.lampHeads; if (!H) continue;
    for (let k = 0; k < H.length; k += 3) {
      const dx = H[k] - x, dz = H[k + 2] - z, d = dx * dx + dz * dz;
      if (d >= r2 || (found === n && d >= D[n - 1])) continue;
      let q = found < n ? found++ : n - 1;   // (insertion into the sorted few)
      while (q > 0 && D[q - 1] > d) { D[q] = D[q - 1]; out[q * 3] = out[q * 3 - 3]; out[q * 3 + 1] = out[q * 3 - 2]; out[q * 3 + 2] = out[q * 3 - 1]; q--; }
      D[q] = d; out[q * 3] = H[k]; out[q * 3 + 1] = H[k + 1]; out[q * 3 + 2] = H[k + 2];
    }
  }
  return found;
}

export class GraphWorld {
  /**
   * @param container  the ride view's element
   * @param base       the graph's base route (js/graph.js graphNetwork): `base.graph` is the decoded graph
   * @param opts       { log, quality, path (NetRide) }
   */
  constructor(container, base, opts = {}) {
    this.container = container;
    this.cloudTime = CLOUD_T;   // (seconds: the clouds, ripples)
    this.route = base;
    this.G = base.graph;
    this.json = this.G.json;
    // the map's rules, from its data (toolbox/map-profile.js: CNY's and SKAN's are the defaults; PGH pins "city")
    this.profile = mapProfile(this.json);
    LEAF_NEAR.value = this.profile.nearCardFade ? 1 : 0;   // (NYC: leaf clumps within ~6 m of the camera shrink away — no solid panes under a crown)
    this.def = resolveMapDefinition({ kind: 'graph', json: this.json });   // [map-definition] the one shape every map resolves to
    this.rural = this.profile.dressing === 'country';   // (countryside dressing: graph-city.js)
    this.log = opts.log || (() => {});
    this.path = opts.path || null;
    this.areaSet = null;
    this.graphWorld = true;
    this.p = 0;
    this.crank = 0;
    this.running = false;
    this.source = null;
    this.pacerSource = null;
    this.raceSource = null;   // [features, 12 Dec] the race's field (js/app/race-ui.js raceRidersFor), or null
    this.qualityKey = opts.quality || 'balanced';
    setClimate(climateOf(base?.scene || {})); setSheets({ half: this.qualityKey === 'low' });   // [people v2] what people wear here (not what the last map's did)
    this.weatherKey = 'clear';
    const o = this.json.origin;
    this.proj = makeProjection(o.lat, o.lon);
    this.widths = this.json.widths || {};
    // per edge (js/world/graph-city.js sets them once the city data is in: trail and riverwalk widths, sidewalks)
    this.wOf = (e) => e._w ?? (this.widths[e.kind] || 7);
    this.walkOf = (e) => e._walk || 0;
    this.isRiverwalk = (e) => !!e._rw;

    // the base line in the local frame (NetRide.pose places the rider on it: routePoint reads index.xs / zs)
    const n = base.lat.length, xs = new Float64Array(n), zs = new Float64Array(n);
    for (let i = 0; i < n; i++) { const q = this.proj.toLocal(base.lat[i], base.lon[i]); xs[i] = q.x; zs[i] = q.z; }
    this.index = { xs, zs, nearest: () => null };

    // every edge in the local frame, cut into pieces per tile; junctions per tile
    for (const e of this.G.edges) {
      e.x = new Float64Array(e.n + 1); e.z = new Float64Array(e.n + 1);
      for (let i = 0; i <= e.n; i++) { const q = this.proj.toLocal(e.lat[i], e.lon[i]); e.x[i] = q.x; e.z[i] = q.z; }
    }
    this.tiles = new Map();
    // [review 27 Nov] the tiles with work or meshes, kept as they change (_stream had scanned every tile in the map —
    // PGH: > 1000 — each frame for these): built, waiting for their spill, with a spill mesh
    this._built = new Set(); this._spillWait = new Set(); this._spilled = new Set();
    const tileOf = (x, z) => `${Math.floor(x / TILE)},${Math.floor(z / TILE)}`;
    const slot = (key) => { let t = this.tiles.get(key); if (!t) this.tiles.set(key, (t = { key, pieces: [], nodes: [], built: false })); return t; };
    for (const e of this.G.edges) {
      for (let a = 0; a < e.n; a += PIECE) {
        const b = Math.min(e.n, a + PIECE), m = (a + b) >> 1;
        slot(tileOf(e.x[m], e.z[m])).pieces.push({ e, a, b });
      }
    }
    this.nodeWidth = new Map();
    this._nodeWidths();
    // the ways into each junction (crosswalks)
    this.arms = new Map();
    for (const e of this.G.edges) for (const [id, end] of [[e.from, 0], [e.to, 1]]) { if (!this.arms.has(id)) this.arms.set(id, []); this.arms.get(id).push({ e, end }); }
    this._planJunctions();
    for (const nd of this.G.nodes.values()) {
      const q = this.proj.toLocal(nd.lat, nd.lon);
      slot(tileOf(q.x, q.z)).nodes.push({ id: nd.id, x: q.x, z: q.z, y: nd.ele });
    }
    for (const [key, t] of this.tiles) { const [i, j] = key.split(',').map(Number); t.cx = (i + 0.5) * TILE; t.cz = (j + 0.5) * TILE; t.i = i; t.j = j; }
    this._grainOn = !this.profile.softCover;   // (tools/qc-park.js)
    this.cut = roadHash(this.G.edges, this.widths, 32, this.profile.edgeFlush ? 0.05 : KERB, { abutments: !!this.profile.abutments });   // (NYC: the lawns flush with the paths' edges, no step down)
    this.waterY = (this.json.waterLevelM ?? 216.6) + WATER_ABOVE;
    // upper pools (above a dam: the Allegheny above Lock & Dam 2) — their own water level inside their box
    // (a pool may carry its outline — "ring": NYC's park lakes — and then it's water only inside it, drawn by its shape)
    this.pools = (this.json.pools || []).map((p) => { const a = this.proj.toLocal(p.box[0], p.box[1]), b = this.proj.toLocal(p.box[2], p.box[3]); const ring = p.ring ? p.ring.map(([la, lo]) => this.proj.toLocal(la, lo)) : null; return { level: p.level, x0: Math.min(a.x, b.x), x1: Math.max(a.x, b.x), z0: Math.min(a.z, b.z), z1: Math.max(a.z, b.z), west: a.x, dam: p.dam !== false, ring, name: p.name }; });
    // bridges a landmark model draws on a way's own deck (NYC's Bow Bridge, Gapstow): the deck's samples within r of
    // each [lat, lon, r] — no slab sides, parapets, underside or piers of the world's own there (bits 1|2|4)
    this.modelDecks = null;
    for (const [la, lo, r] of this.profile.modelBridges || []) {
      const c = this.proj.toLocal(la, lo);
      for (const e of this.G.edges) for (const [a, b] of e.bridges) {
        let hit = false; for (let i = a; i <= b; i++) if (Math.hypot(e.x[i] - c.x, e.z[i] - c.z) < r) hit = true;
        if (!hit) continue;
        const m = ((this.modelDecks ||= new Map()).get(e.id)) || new Uint8Array(e.n + 1); this.modelDecks.set(e.id, m);
        for (let i = a; i <= b; i++) m[i] |= 7;
      }
    }
    // ground pads (NYC: Bethesda's lower terrace): level ground inside each outline, easing back over blendM outside
    this.pads = (this.json.pads || []).map((q) => { const ring = q.ring.map(([la, lo]) => this.proj.toLocal(la, lo)); let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity; for (const p of ring) { x0 = Math.min(x0, p.x); x1 = Math.max(x1, p.x); z0 = Math.min(z0, p.z); z1 = Math.max(z1, p.z); } const m = q.blendM ?? 2; return { ring, y: q.y, m, x0: x0 - m, x1: x1 + m, z0: z0 - m, z1: z1 + m }; });
    // the pools drawn on their outlines (NYC): a grid of their shore segments, for the banks (_ringBank)
    this._bankGrid = null;
    if (this.pools.some((p) => p.ring)) {
      const g = this._bankGrid = new Map(), C = 16;
      for (const p of this.pools) if (p.ring) for (let k = 0; k < p.ring.length; k++) {
        const a = p.ring[k], b = p.ring[(k + 1) % p.ring.length];
        for (let x = Math.floor((Math.min(a.x, b.x) - BANK_RING_M) / C); x <= Math.floor((Math.max(a.x, b.x) + BANK_RING_M) / C); x++)
          for (let z = Math.floor((Math.min(a.z, b.z) - BANK_RING_M) / C); z <= Math.floor((Math.max(a.z, b.z) + BANK_RING_M) / C); z++) { const key = x * 100003 + z; if (!g.has(key)) g.set(key, []); g.get(key).push(p, k); }
      }
    }

    // renderer, scene, light
    // (no logarithmic depth: it writes gl_FragDepth, which turns off a phone GPU's early depth test and hidden-surface
    // removal — every layer of overdraw shaded in full; the near and far planes below keep plain depth precise enough.
    // No MSAA on Low: phones. Both are fixed for the renderer's life: a quality change applies from the next ride.)
    // [render wave 1, S1] the canvas has no MSAA of its own on a desktop: every frame there goes through a PostFX
    // target that is multisampled already ('full', 'lite', or 'aa' — plain, 4×), so a 4× canvas buffer only ever took
    // the post pass's one full-screen triangle (~70–125 MB of GPU memory and a resolve a frame). Phones (no post) keep it.
    this.renderer = createRenderer({ container, quality: this.qualityKey, antialias: MOBILE ? undefined : false });   // ([visual rework] no MSAA anywhere on a desktop: the post pass's TAA anti-aliases)
    // [render-core] adaptive resolution (then thinner new tiles, then a shorter shadow box) when frames run long
    this.governor = new QualityGovernor({ quality: this.qualityKey, onScale: () => this._pixelRatio(), onLevel: (l) => { this._govLevel = l; this._reach(); } });
    this.gpuTimer = new GpuTimer(this.renderer);
    this.scene = new THREE.Scene();
    this.camera = new THREE.PerspectiveCamera(60, 1, 0.6, 9000);   // (the fog ends at 2.6 km; the farthest tile 3.2 km)
    this.camTarget = new THREE.Vector3();
    this._camInit = false;
    this.hemi = new THREE.HemisphereLight(0xffffff, 0x444444, 1.2);
    this.sun = new THREE.DirectionalLight(0xffffff, 1.6);
    this.scene.add(this.hemi, this.sun, this.sun.target);
    this.scene.fog = new THREE.Fog(0xcfdde8, 900, NEAR_M + 200);
    // CNY, SKAN (user, 22 Nov: "set the time of day to golden hour and remove the option…; pre-baked shadows for the
    // one time of day"): the sun fixed low in the west-southwest, its shadows baked (toolbox/atmosphere/baked-light.js)
    // for the static scenery — ground, roads, houses, barns, trees (each tile's crown proxies) — in a window round the
    // rider that re-bakes as the ride moves on; the live shadow map keeps only the moving things near the rider
    const goldenUpstate = this.profile.light === 'golden-upstate';
    this.photo = goldenUpstate && photoLook(); this._golden = this.photo ? PHOTO_DAY : GOLDEN_UPSTATE;   // [photo look]
    this.fixedTime = goldenUpstate ? 'golden' : null;
    if (goldenUpstate) {
      // (a city's bake — PGH, user 26 Nov: "change the lighting style to match" — on a phone at 3 m cells: a third of
      //  the memory of the 2 m maps, for the map that has run phones out of memory before)
      const phoneCity = this.profile.preset === 'city' && PHONE_UA.test(globalThis.navigator?.userAgent || '');
      this.baked = BakedLighting.create(this._bakeView(), { lean: this.profile.lean?.light !== false, baked: 'golden', windowM: 3200, windowMoveM: 700, reachM: 900, cellM: phoneCity ? 3 : 2, marginM: 0, dynamicSpanM: 40,
        prepTimeoutS: 45, groundAt: (x, z) => (this.ground ? this._groundH(x, z) : 0) }, { golden: this._golden });
      if (this.baked) {
        // [user 7 Dec: "the bike's shadows full shadows"] the depth range tight round the sun's 2 km: over 1–12 000 m the
        // bias (-0.0006 of the range) was ~7 m — nothing under 7 m tall (the rider, cars, people) cast a live shadow
        const sh = this.sun.shadow; sh.mapSize.set(1024, 1024); sh.bias = -0.00015; sh.normalBias = 0.04; sh.camera.near = 1700; sh.camera.far = 2300;
      }
    }
    this._reach();
    { const sd = this._sandsCfg(); ROAD_SAND.on.value = sd || this.profile.roadSand ? 1 : 0; if (sd) ROAD_SAND.box.value.set(...sd.box); else if (this.profile.roadSand) ROAD_SAND.box.value.set(-1e7, -1e7, 1e7, 1e7); }   // ([9 Dec] the desert's gravel and dirt ways: packed sand; [11 Dec] profile.roadSand: map-wide (Out West))
    ROAD_SAND.noLeaves.value = this.profile.roadSand ? 1 : 0;   // ([11 Dec, map review] no fall leaf litter on a desert map's asphalt either)
    this.mats = {
      road: sideMaterial(this.qualityKey === 'low'),
      paint: this.profile.roads === 'worn' ? wornPaintMaterial() : litMaterial({ vertexColors: true, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }, 'paint'),
      ground: groundMaterial(this.qualityKey === 'low', this.profile.ground === 'upstate', !!this.profile.softCover, this.profile.ground === 'desert', this.profile.lean?.ground !== false, this._snowCfg(), this._volcCfg(), this._moorCfg(), this.photo, this._sandsCfg(), { cliffRock: !!this.profile.cliffRock }),   // ([10 Dec, audit] the default look's crags: profile.cliffRock)
      roadSurface: roadSurfaceMaterial(this.qualityKey === 'low', this.profile.roads === 'worn', false, this._snowCfg(), this.photo),   // ([road edges] ?look=photo)
      spill: roadSurfaceMaterial(this.qualityKey === 'low', this.profile.roads === 'worn', true, this._snowCfg()),
      water: litMaterial({ color: '#4f7f97', transparent: true, opacity: 0.92 }, 'water'),
      // the dressed places and the river walls: textured from world position (toolbox/materials)
      // [review 27 Nov] the dressed places' materials made two-sided here, before they compile (the dressing job had
      // flipped .side on them after, with no needsUpdate — and on the granite the promenade draws one-sided: its own)
      park: Object.fromEntries(['lawn', 'plaza', 'granite', 'walk', 'garden', 'wood', 'scrub', 'fairway', 'green', 'sand'].map((k) => [k, twoSided(makeParkMaterial(k))])),
      promenade: makeParkMaterial('granite'),
      // ([cdb polish 2, 12 Dec] two-sided: the bridges' stone — parapets, piers, abutments — is drawn in it too, wound as the road sides are)
      riverWall: Object.assign(makeMasonryMaterial({ stones: ['#8f897d', '#9b9487', '#857f74', '#a29b8e', '#8a8376', '#7f796f'], mortar: '#b3ada1', courseM: 0.45, moss: '#4f5a3c', mossM: 1.2, flagTops: this.profile.kit === 'breton' }), { side: THREE.DoubleSide }),
      // ([cdb polish 2] a deep deck's piers: big dressed blocks that still read as stone from across a gorge — tile-builder.js PS)
      pierStone: this.profile.deepDecks ? Object.assign(makeMasonryMaterial({ stones: ['#b3ab9c', '#857e72', '#a69f92', '#767065', '#9c9588', '#c0b8a8'], mortar: '#48443e', courseM: 1.05, mossM: 0 }), { side: THREE.DoubleSide }) : null,
      parkWall: twoSided(makeMasonryMaterial({ stones: ['#a39a8a', '#958c7c', '#ab9f8c', '#8f8576', '#9c9282', '#b0a693'], mortar: '#c2b9a8', courseM: 0.3, mossM: 0.4 })),
      fountainWater: litMaterial({ color: '#5d93ad', transparent: true, opacity: 0.88, side: THREE.DoubleSide }, 'water'),
      spray: litMaterial({ color: '#f4f8fb', transparent: true, opacity: 0.55, depthWrite: false }),
      trunk: litMaterial({ color: '#5b4636' }, 'wood'),
      crown: litMaterial({ color: '#ffffff', flatShading: true }, 'foliage'),
    };
    // ([10 Dec, look plan 2.1] the desert's ground tiles: their own variant of the ground material — the relief texture in,
    //  the turf set out — sharing the ground's uniforms; not on Light)
    if (this.profile.desertShore?.relief && this.qualityKey !== 'low') {
      this.mats.groundDesert = groundMaterial(false, this.profile.ground === 'upstate', !!this.profile.softCover, this.profile.ground === 'desert', this.profile.lean?.ground !== false, this._snowCfg(), this._volcCfg(), this._moorCfg(), this.photo, this._sandsCfg(), { relief: true, shareU: this.mats.ground.userData.land, cliffRock: !!this.profile.cliffRock });
      const V = this.profile.desertShore.relief, a = this.proj.toLocal(V.sw[0], V.sw[1]), b = this.proj.toLocal(V.ne[0], V.ne[1]);
      this._desertBox = [Math.min(a.x, b.x), Math.min(a.z, b.z), Math.max(a.x, b.x), Math.max(a.z, b.z)];
    }
    // ([4 Dec] Long Valley's trim sheet on its cobbles, setts, paving and shoulders: the cell's relief near the camera; not on Light)
    if (this.profile.trims && this.qualityKey !== 'low') { trimRoadMaterial(this.mats.roadSurface); trimSideMaterial(this.mats.road); trimGroundMaterial(this.mats.ground); if (this.mats.groundDesert) trimGroundMaterial(this.mats.groundDesert); }
    // [surfaces] the road's PBR set (KTX2: toolbox/materials/pbr-sets.js), near the camera; not on Phone
    if (this.qualityKey !== 'low') {
      const set = this.def.assets.textures.find((n) => n.startsWith('asphalt')) || roadSetFor(this.profile);
      loadPbrSets(this.renderer, [set, 'turf', 'rock']).then((t) => {
        if (this.disposed) return;
        if (t[set]) { ROAD_PBR.albedo.value = t[set].albedo; ROAD_PBR.nra.value = t[set].nra; ROAD_PBR.on.value = 1; if (t[set].mean) ROAD_PBR.mean.value.copy(t[set].mean); }
        if (t.rock) { ROCK_PBR.albedo.value = t.rock.albedo; ROCK_PBR.nra.value = t.rock.nra; ROCK_PBR.on.value = 1; if (t.rock.mean) ROCK_PBR.mean.value.copy(t.rock.mean); }   // [fidelity2] steep ground
        if (t.turf) { GROUND_PBR.albedo.value = t.turf.albedo; GROUND_PBR.nra.value = t.turf.nra; GROUND_PBR.on.value = 1; if (t.turf.mean) GROUND_PBR.mean.value.copy(t.turf.mean); }
      })
        .catch((e) => this.log('3d', `road textures: ${e.message}`, 'debug'));
    }
    // the graphics effects this map asks for (toolbox/effects: the JSON's "effects" block; none when absent)
    this.TILE = TILE;
    // where people stay put (fishing, benches, groups, farm stands: toolbox/city/graph-life.js): the landmarks' (fixed)
    // and the city tiles' (keyed by tile)
    this.lifeSpots = []; this.tileSpots = new Map();
    this.effects = installEffects(this, this.json.effects);
    // shader programs compiled behind the loader, then again as new things stream in (no first-draw hitches)
    // ([render wave 3, S9] compiled for the target the frame really draws into — the post's HDR target on High, its
    //  plain one on Balanced — not the canvas: the warm-up had built every program a second time, for a target no frame used)
    this.shaders = new ShaderWarmer(this.renderer, this.scene, this.camera, { target: () => this._warmTarget(), before: () => this.baked?.patchAll?.() });
    this.water = new THREE.Mesh(new THREE.PlaneGeometry(2 * FAR_M + 4000, 2 * FAR_M + 4000).rotateX(-Math.PI / 2), this.mats.water);
    this.water.position.y = this.waterY;
    this.scene.add(this.water);
    this._fixed = [];   // [review 27 Nov] the pools' water and the dams: their geometry freed in dispose()
    for (const p of this.pools) {
      if (p.ring) {   // its shape, grown 2 m (the ground rises from under it at the edge)
        const sh = new THREE.Shape(p.ring.map((q) => new THREE.Vector2(q.x, -q.z)));
        const g = new THREE.ShapeGeometry(sh).rotateX(-Math.PI / 2), cx = (p.x0 + p.x1) / 2, cz = (p.z0 + p.z1) / 2;
        const pos = g.attributes.position;
        for (let i = 0; i < pos.count; i++) { const dx = pos.getX(i) - cx, dz = pos.getZ(i) - cz, d = Math.hypot(dx, dz) || 1; pos.setXYZ(i, pos.getX(i) + dx / d * 2, 0, pos.getZ(i) + dz / d * 2); }
        g.computeVertexNormals();
        const w = new THREE.Mesh(g, this.mats.water); w.name = p.name || 'Pool'; w.position.y = p.level + WATER_ABOVE; this.scene.add(w); this._fixed.push(w);
        continue;
      }
      const w = new THREE.Mesh(new THREE.PlaneGeometry(p.x1 - p.x0, p.z1 - p.z0).rotateX(-Math.PI / 2), this.mats.water);
      w.position.set((p.x0 + p.x1) / 2, p.level + WATER_ABOVE, (p.z0 + p.z1) / 2);
      this.scene.add(w); this._fixed.push(w);
      if (!p.dam) continue;   // (a lake's pieces: SKAN's Skaneateles and Otisco lakes — no dam)
      // the dam: a concrete face across the box's downstream edge, from the lower pool's bed to the upper water
      const lowY = this.waterY - WATER_ABOVE - 3, topY = p.level + WATER_ABOVE + 0.6;
      const g = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(p.west, lowY, p.z0), new THREE.Vector3(p.west, lowY, p.z1), new THREE.Vector3(p.west, topY, p.z1), new THREE.Vector3(p.west, topY, p.z0)]);
      g.setIndex([0, 1, 2, 0, 2, 3]); g.computeVertexNormals();
      const dam = new THREE.Mesh(g, this.mats.dam ||= litMaterial({ color: '#a09c92', side: THREE.DoubleSide }, 'concrete'));   // [review 27 Nov] (one material for every dam, freed with the rest)
      this.scene.add(dam); this._fixed.push(dam);
    }
    this.group = new THREE.Group();
    this.scene.add(this.group);
    // the tiles' meshes never move: their matrices are set once, not recomputed every frame (850 objects: a few ms a
    // frame on a phone)
    { const add = this.group.add.bind(this.group); this.group.add = (...objs) => { for (const o of objs) freezeMatrix(o); return add(...objs); }; }
    if (this.baked) receiveOnAdd(this.group, this.profile.lean?.smallThings !== false ? THIN_THINGS : null);   // ([review 27 Nov] the live shadow on each mesh as it's added: _frame had walked both trees every 30 frames)
    // [perf wave B, #6] the tiles' ground, roads, paint and road sides as one batch per material (graph/tile-batch.js)
    this.tileBatch = new TileBatcher(this.group, { on: !MOBILE && !/[?&](qc|nobatch)=1/.test(globalThis.location?.search || '') });

    // the ground grid (fetched; the roads stream without it and the ground follows)
    this.ground = null;
    this.groundFailed = false;
    const url = new URL(`../../${this.json.ground}`, import.meta.url);
    const dressUrl = this.json.dressing ? new URL(`../../${this.json.dressing}`, import.meta.url) : null;
    const dressP = dressUrl ? fetch(dressUrl).then((r) => (r.ok ? r.json() : null)).catch(() => null) : Promise.resolve(null);
    const shoreUrl = this.json.shore ? new URL(`../../${this.json.shore}`, import.meta.url) : null;
    const shoreP = shoreUrl ? fetch(shoreUrl).then((r) => (r.ok ? r.json() : null)).catch(() => null) : Promise.resolve(null);
    fetch(url).then((r) => { if (!r.ok) throw new Error(`${r.status} for ${this.json.ground}`); return r.arrayBuffer(); })
      .then((buf) => Promise.all([loadTerrainGrid(buf), shoreP, dressP])).then(([grid, shore, dressing]) => {
        if (this.disposed) return;
        this.shore = shore ? decodeShore(shore, this.proj) : null;
        this.dressing = dressing ? decodeDressing(dressing, this.proj, TILE) : null;
        this.ground = liftGround(decodeTerrain(grid, this.proj), this.profile.groundLift, this.proj);
        // the landmarks, the bridges and the city, once the ground is there to stand on
        this._loadHeroes();
        this._loadBridges();
        for (const t of this.tiles.values()) if (t.built && !t.groundMesh) t.needsGround = true;
        this.log('3d', 'PGH ground loaded', 'debug');
      }).catch((err) => { this.groundFailed = true; this.log('3d', `PGH ground: ${err.message}`, 'error'); });

    // rider: a stand-in until the model loads
    this.rider = makeStandIn();
    this.scene.add(this.rider.group);
    this._riderModel = 'loading';
    loadRider().then((r) => {
      this._riderModel = 'ok';
      if (this.disposed) { r.dispose(); return; }
      this.scene.remove(this.rider.group); this.rider.dispose?.();   // [review 27 Nov] (the stand-in's box and material)
      this.rider = r;
      this._kitOff = wearPlayerKit(() => this.rider);   // [rider kit, 13 Dec]
      this.scene.add(r.group);
    }).catch((err) => { this._riderModel = 'failed'; this.log('3d', `Using the simple rider: ${err.message}`, 'debug'); });

    this._nightLights();
    this.setTimeOfDay('midday');
    this._resize = () => {
      const w = container.clientWidth || 1, h = container.clientHeight || 1;
      this.renderer.setPixelRatio(this._prNow());   // ([res, 14 Dec] 100 % depends on the window's size)
      this.renderer.setSize(w, h, false);
      this.post?.setSize(w * this.renderer.getPixelRatio(), h * this.renderer.getPixelRatio());
      this.camera.aspect = w / h;
      this.camera.updateProjectionMatrix();
      // [flash fix 27 Nov] resizing the canvas clears it: once frames are being drawn, draw this one again now, or the
      // page shows the cleared canvas for a frame (the governor's resolution steps come after the frame's draw; the
      // ResizeObserver fires between frames — a window resize, a phone's rotation or its address bar)
      if (this._drewOnce && !this.disposed) this._draw();
    };
    this._ro = new ResizeObserver(this._resize);
    this._ro.observe(container);
    this._resize();
    this._frame = this._frame.bind(this);
    this._last = performance.now();
  }

  // ---------- the app's World API ----------
  setSource(fn) { this.source = fn; }
  setPacerSource(fn) { this.pacerSource = fn; this._pacerInit = false; }
  /** [gap 15] the virtual pacer drawn on the graph maps too (as in the route scenes, world.js): the checker-jersey rider
   *  on its own path through the junctions, a bike-width further in so you can ride alongside or pass. */
  _updatePacer(dt) {
    const src = this.pacerSource ? this.pacerSource() : null;
    if (!src || !this.path) { if (this.pacer) this.pacer.group.visible = false; return; }
    if (!this.pacer) {
      if (!this._pacerLoading && !this._pacerFailed) this._pacerLoading = loadRider({ jersey: 'checker' }).then((r) => {
        if (this.disposed) { r.dispose(); return; } this.pacer = r; this.scene.add(r.group);
      }).catch((err) => { this._pacerFailed = true; this.log('3d', `Pacer model: ${err.message}`, 'debug'); });
      return;
    }
    if (!this._pacerInit) { this.ps = src.pos; this.pacerCrank = 0; this._pacerInit = true; }
    let x = this.ps + (src.speed || 0) * dt;
    const err = src.pos - x;
    this.ps = Math.max(0, Math.abs(err) > 60 ? src.pos : x + err * Math.min(1, dt * 1.5));
    const path = src.path || this.path;
    const lane = this.city ? PACER_LANE * this._laneScale(this.ps) : PACER_LANE;
    const pose = path.pose(this.ps, this.index, lane), P = this._pacerPose ||= { pos: new THREE.Vector3(), fwd: new THREE.Vector3() };
    P.pos.set(pose.pos.x, pose.pos.y, pose.pos.z); P.fwd.set(pose.fwd.x, pose.fwd.y, pose.fwd.z);
    this.pacerCrank += ((src.cadence || 0) / 60) * Math.PI * 2 * dt;
    this.pacer.group.visible = true;
    this.pacer.update(P.pos, P.fwd, this.pacerCrank, src.speed || 0, Math.min(dt, 0.1), src);
    { const q = this._pacerTmp ||= { pos: new THREE.Vector3(), fwd: new THREE.Vector3(), flat: new THREE.Vector3() }; this._pacerLean = stepLean(this._pacerLean || 0, leanAlong((s) => this._place(s, lane, q), this.ps, src.speed || 0, { minS: 0 }), Math.min(dt, .1)); this.pacer.setLean?.(this._pacerLean); }   // [fans and animation]
  }
  /** [features, 12 Dec] A race's field: a function returning [{ id, pos, x, speed, cadence, … }] or null (no race). */
  setRaceSource(fn) { this.raceSource = fn; }
  /** [features] The field drawn (js/world/toolbox/life/race-riders.js): made with the first race, gone with it. The road's
   *  company (RoadRiders) gives way to it — the field is the company. */
  _updateRace(dt) {
    const field = this.path ? this.raceSource?.() || null : null;
    if (!field?.length) { if (this.raceRiders) { this.raceRiders.dispose(); this.raceRiders = null; } return; }
    if (this.raceRiders && this.raceRiders.capacity < field.length) { this.raceRiders.dispose(); this.raceRiders = null; }
    if (!this.raceRiders) {
      this.raceRiders = new RaceRiders(this, { capacity: field.length, near: RACE_NEAR[this.qualityKey] ?? 3, shadows: !!RACE_SHADOWS[this.qualityKey], loadRider });
      this.roadRiders?.dispose(); this.roadRiders = null;
    }
    const follow = (cur, target, speed, t) => { const x = cur + speed * t, err = target - x; return Math.max(0, Math.abs(err) > 60 ? target : x + err * Math.min(1, t * 1.5)); };
    this.raceRiders.tick(dt, field, (p, lane, out) => this._place(p, lane, out), follow);
  }
  setPath(path) { this.path = path || null; }
  /** [1.3.2] The ghost: { pos (path metre), speed, cadence, kit } or null (a free ride: none). */
  setGhostSource(fn) { this.ghostSource = fn; }
  _updateGhost(dt) {
    const src = this.path ? this.ghostSource?.() || null : null;
    if (!src && !this.ghost) return;
    this.ghost ||= new GhostRider(this, { loadRider });
    this.ghost.tick(dt, src, (p, lane, out) => this._place(p, lane, out), (cur, target, speed, t) => { const x = cur + speed * t, err = target - x; return Math.max(0, Math.abs(err) > 60 ? target : x + err * Math.min(1, t * 1.5)); });
  }
  /** [1.3.1] An emote on the player's rider (js/world/rider.js EMOTES); false: no rider model (yet). */
  emote(name, { win = false } = {}) { const ok = win ? celebrate(this, name) : this.rider?.emote?.(name) || false; if (ok) rideSpot.emote = { name, win, at: performance.now() }; return ok; }
  /**
   * [1.3.1] (owner: "Finish arch on every route") The START and FINISH arches on a route ridden over the network (the
   * Côte des Brumes): the arches stand on a short stretch of the path round each mark, sampled every 10 m into a
   * route-like line of its own (the arches' toolbox reads a route and its index), the ground from this world's.
   * A free ride (no path, no marks): none.
   */
  setCourseMarks(marks) {
    const local = (m, before = 160, after = 50) => {
      if (!this.path || !m || !Number.isFinite(m.atM)) return null;
      const from = Math.max(0, m.atM - before), n = Math.ceil((m.atM + after - from) / 10) + 1;
      const xs = [], zs = [], ele = [], dist = [];
      for (let i = 0; i < n; i++) {
        const q = this.path.pose(from + i * 10, this.index, 0), c = q.centre || { x: q.pos.x, y: q.pos.y - ROAD_LIFT, z: q.pos.z };
        xs.push(c.x); zs.push(c.z); ele.push(c.y); dist.push(i * 10);
      }
      const route = { name: m.title || '', dist, ele, total: dist[n - 1], closed: false, scene: null };
      return { ...m, atM: m.atM - from, view: { route, index: { xs, zs }, terrain: { heightAt: (x, z) => this.heightAt(x, z) } } };
    };
    const mk = { start: local(marks?.start), finish: local(marks?.finish) };
    if (!mk.start && !mk.finish && !this.courseArches) return;
    (this.courseArches ||= new CourseArches(this)).set(mk);
  }
  setPreload(on) { this._preload = !!on; }
  /** [route-perf] One full frame — not the loader's thinned one — while the loading screen still covers the view
   *  (js/app/ride-screen.js, once the start reports ready): the first riding frame's extra work (the live shadows'
   *  depth shaders and map, everything drawn at full rate) happens there, not as a stall right after the loader closes. */
  warmUp() { const p = this._preload; this._preload = false; try { this.renderOnce(); } finally { this._preload = p; } }

  get waitingForArea() { return false; }
  weatherOptions() { return []; }
  setWeather(key) { this.weatherKey = key; }
  timeOptions() {
    const fixed = Object.entries(TIMES).filter(([key]) => !this.fixedTime || key === this.fixedTime).map(([key, t]) => ({ key, label: t.label }));
    // (Long Valley, user 1 Dec 2026: the sun follows the ride, dawn at the start to night at the finish)
    return this.profile.dayCycle === 'distance' ? [{ key: 'ride', label: 'Dawn to night (follows the ride)' }, ...fixed] : fixed;
  }
  setQuality(key) {
    this.qualityKey = key || 'balanced';
    this._nightLights();   // (off Light: the night's lights, if this map has night)
    this._reach();
    this.governor?.setQuality(this.qualityKey);
    this.heroes?.setQuality?.(this.qualityKey);   // [Long Valley pass 3] the trim sheet and the pillars' reach follow a mid-ride switch
    this._pixelRatio();
    if (this.city && this.gfx) this.city.setGfx(this.gfx);
  }
  _pixelRatio() {
    this.governor?.setTarget(this._saving ? 30 : (this.gfx?.fps || 0));
    this.renderer.setPixelRatio(this._prNow());
    this._resize();
  }
  _prNow() {   // ([res, 14 Dec] 100 %: 1920 × 1080's pixels at most, by the container's size)
    const C = this.renderer.domElement.parentElement;
    return pixelRatioFor(this.qualityKey, (this._saving ? .75 : 1) * (this.governor?.scale ?? 1), C?.clientWidth, C?.clientHeight);
  }
  /**
   * The graphics menu's finer settings (user, 23 Nov: "additional graphic settings specially for laptops"):
   *   fps       a frame-rate cap: 0 (none), 60 or 30
   *   battery   'off' | 'on' | 'auto' (on while unplugged, where the browser says): 30 fps and 75 % resolution
   *   distance  how far the scenery's built, × (0.7 near, 1 normal, 1.3 far)
   *   trees     how many trees new tiles plant, × (0.6, 1, 1.4)
   *   shadows   the live shadows of moving things (the scenery's are baked)
   *   atmosphere  sun beams, mist, leaves, motes;  verge  roadside grass and brush;  life  people, parked cars, animals
   */
  setGfx(g = {}) {
    this.gfx = { fps: 0, battery: 'off', distance: 1, trees: 1, shadows: true, atmosphere: true, verge: true, life: true, post: true, taa: false, motionBlur: true, autoRes: true, res: 1, ...g };
    this.governor?.setForced(this.gfx.autoRes === false ? this.gfx.res : null);   // ([res, 4 Dec] a fixed resolution: auto resolution off)
    this._reach();
    if (this.baked) this.sun.castShadow = this.gfx.shadows && !!this.baked.world.terrain.quality.shadows; else { this._sunCasts ??= this.sun.castShadow; this.sun.castShadow = this.gfx.shadows && this._sunCasts; }
    this.effects?.set?.('atmosphere', this.gfx.atmosphere);
    this._treeShadows();
    this.city?.setGfx(this.gfx);
    // ([user 7 Dec] Settings → Roadside grass: the ground cover's tufts and the near blades go with it, as the verges do)
    this._coverVisible();
    const apply = (saving) => { if (saving !== this._saving) { this._saving = saving; this._pixelRatio(); } };
    if (this.gfx.battery === 'auto' && globalThis.navigator?.getBattery) {
      // [review 27 Nov] the listener kept (battery, handler) so dispose() takes it off: it held `this` — every finished
      // world kept alive, and a plug-in after a ride called _pixelRatio on a disposed renderer
      navigator.getBattery().then((b) => {
        if (this.disposed) return;
        const f = () => { if (!this.disposed) apply(this.gfx.battery === 'auto' && !b.charging); }; f();
        if (!this._battery) { this._battery = { b, f }; b.addEventListener('chargingchange', f); }
      }).catch(() => apply(false));
    } else apply(this.gfx.battery === 'on');
  }
  _coverVisible() { const on = this.gfx?.verge !== false; for (const f of [this.groundCover, this.bladeField, this.roadStones]) if (f) { f.mesh.visible = on; if (f.farMesh) f.farMesh.visible = on; } }
  setCamera(key) { this.camKey = CAMERAS[key] ? key : DEFAULT_CAMERA; this._camInit = false; }
  /** [5 Dec, Kerbrume] the view shakes a little over cobbles, setts, brick and pavé (settings.cobbleShake; off by default). */
  setCobbleShake(on) { this.cobbleShake = !!on; }
  setTimeOfDay(key) {
    if (this.fixedTime) key = this.fixedTime;   // (CNY, SKAN: golden hour only, its shadows baked)
    // (a map whose day follows the ride — profile.dayCycle 'distance', Long Valley — opens in it; the rider's own time,
    //  picked on the ride screen, holds after that)
    if (this.profile.dayCycle === 'distance' && (!this._timeSet || key === 'ride')) {
      this._timeSet = true; this.rideDay = { f: null, applied: -1, envAt: -1, freeT0: performance.now() };
      this._tickRideDay(this.source ? this.source() : {}, performance.now(), 0, true);
      return;
    }
    this._timeSet = true; this.rideDay = null;
    if (!TIMES[key]) key = 'midday';
    let t = this.profile.light === 'golden-upstate' && key === 'golden' ? this._golden : TIMES[key];
    // [zwift-look] a map's key light (the grade effect: a stronger sun against a softer sky light)
    if (this.lightTune && !t.night) t = { ...t, sunI: t.sunI * this.lightTune.sun, hemiI: t.hemiI * this.lightTune.sky, exposure: t.exposure * this.lightTune.exposure };
    // (a map's own sun for its fixed time: NYC's early fall afternoon a little higher than upstate's golden hour)
    if (this.profile.sun && key === this.fixedTime) t = { ...t, ...this.profile.sun };
    // ([render wave 3, V9] the grade's exposure (its Neutral retune) on a map's own sun too: Out West's had replaced it)
    if (this.profile.sun?.exposure != null && key === this.fixedTime && this.lightTune && !t.night) t = { ...t, exposure: t.exposure * this.lightTune.exposure };
    this.timeKey = key;
    this._applyLight(t);
  }

  /** The ride's day (toolbox/atmosphere/sun-curve.js RIDE_DAY): where the rider is in the planned ride (distance ridden
   *  over the planned metres from the source — the route's finish or goal, else its length), or on a free ride 90
   *  minutes of riding from dawn to night. Eased (a shortcut that changes the plan moves the sun over about a minute,
   *  not at once); the light re-applied when it has moved a little, the sky's environment light less often. */
  _tickRideDay(src, now, dt, force = false) {
    const R = this.rideDay; if (!R) return;
    const planned = src.plannedM || 0;
    const target = rideFraction(src.ridden || 0, planned, (now - R.freeT0) / 1000);
    R.f = R.f == null || force || dt > 30 ? target : R.f + (target - R.f) * Math.min(1, dt / 60);
    if (!force && Math.abs(R.f - R.applied) < 0.0015) return;
    R.applied = R.f;
    const d = dayAt(R.f, RIDE_DAY);
    const t = { ...d, label: 'Ride', night: d.night > 0.5 };
    if (this.lightTune && !t.night) Object.assign(t, { sunI: t.sunI * this.lightTune.sun, hemiI: t.hemiI * this.lightTune.sky, exposure: t.exposure * this.lightTune.exposure });
    t.sunI *= Math.max(0.08, Math.min(1, (d.elev + 4) / 7));   // (the sun fades out as it sets: the night's moon-ish key takes over)
    // the time key the rest of the world reads (night lights, the golden warmth)
    this.timeKey = d.night > 0.5 ? 'night' : d.golden ? 'golden' : d.elev < 22 && R.f < 0.3 ? 'morning' : 'midday';
    const env = force || Math.abs(R.f - R.envAt) > 0.012;
    if (env) R.envAt = R.f;
    this._applyLight(t, { env, night: d.night });
  }

  _applyLight(t, { env = true, night = null } = {}) {
    const key = this.timeKey;
    const el = THREE.MathUtils.degToRad(t.elev), az = THREE.MathUtils.degToRad(t.az);
    this.sunDir = new THREE.Vector3(Math.sin(az) * Math.cos(el), Math.sin(el), -Math.cos(az) * Math.cos(el)).normalize();
    this.sun.color.set(t.sun); this.sun.intensity = t.sunI;
    this.hemi.color.set(t.hemiSky); this.hemi.groundColor.set(t.hemiGround); this.hemi.intensity = t.hemiI;
    this.renderer.toneMappingExposure = t.exposure;
    RIDER_RIM.value.set(t.sun).multiplyScalar(t.night ? .08 : 1);
    this.scene.background = new THREE.Color(t.sky);
    if (!this.sky) { this.sky = makeSkyDome({ radius: 8500, order: 1 }); this.scene.add(this.sky.mesh); }   // ([perf pass 2] after the solid scene, before the tufts (2): only the sky's own pixels shaded)
    this.sky.set(t, this.sunDir, this.profile.clouds);
    // [sky and atmosphere, 8 Dec] ?look=photo: one atmosphere model (atmosphere-model.js) — the sky from its table, the
    // sun's colour from its transmittance, the fog colour from its horizon; the environment below is captured from that
    // sky, and the post pass's haze is its aerial perspective (pipeline.js). A partly cloudy, more dramatic sky (user)
    if (this.photo && !t.night) {
      this.atmo ||= new AtmosphereModel({ sunDir: this.sunDir, haze: PHOTO_AIR.haze });
      this.atmo.update(this.camera?.position.y ?? 0);
      this._applyAtmo(t);
    }
    // [lighting] the sky as environment light (toolbox/atmosphere/environment.js): the PBR scenery's ambient and its
    // reflections come from the sky above and the ground below; the hemisphere light stays as a small fill
    this.env ||= new SkyEnvironment(this.renderer);
    if (env || !this.scene.environment) this.scene.environment = this.env.update(this.sky, t.hemiGround);
    this._envI0 = null; this._dskyQ = null;
    this.scene.environmentIntensity = t.hemiI * (t.night ? .4 : .75);   // (tuned against the Lambert look: the sun-to-shade contrast kept, the shade a little cooler)
    this.hemi.intensity = t.hemiI * .3;
    SURFACE_SUN.value.copy(this.sunDir);
    if (this.qualityKey !== 'low' && env) loadSurfaceDetail(this.renderer);
    this.scene.fog.color.set(t.fog);
    if (env) setWind(this.profile.wind || [.8, .6], (this.profile.windK ?? 1) * (t.night ? .5 : 1));   // (one wind for the trees and the grass: the map's own)
    this.heroes?.setNight(night ?? (t.night ? 1 : 0));
    this._nightV = night ?? (t.night ? 1 : 0);
    if (this.baked) { this.baked.setLight(t); this.sun.castShadow = (this.gfx?.shadows ?? true) && !!this.baked.world.terrain.quality.shadows; }
  }

  /** [sky and atmosphere] where the trees stand: a 512² cover map of the engine's trees over the land's box (each tree's
   *  crown splatted on its cell and the next), for the ground's far canopy (graph-ground.js, ?look=photo).
   *  ([Mac fix, 8 Dec] written into the G channel of a copy of the land map — R the land's codes as before — so the ground
   *  needs no texture unit of its own for it: Apple GPUs allow 16 and the photo ground had reached 19. Built a slice a
   *  frame, ~1 ms, so no hitch; redrawn at most every 8 s as the trees stream in.) */
  _forestMap() {
    if (this._fmJob) { const end = performance.now() + 1; let r; do r = this._fmJob.next(); while (!r.done && performance.now() < end); if (r.done) this._fmJob = null; return; }
    const F = this.city.forest, v = F.tileVersion || 0, now = performance.now();
    if (v === this._fmV || now - (this._fmT || 0) < 8000 || !this.city.land) return;
    this._fmV = v; this._fmT = now;
    this._fmJob = this._forestJob();
  }
  *_forestJob() {
    const F = this.city.forest, b = this.city.landBox, N = 512, sx = N / (b.x1 - b.x0), sz = N / (b.z1 - b.z0);
    const cell = Math.abs((b.x1 - b.x0) / N) * Math.abs((b.z1 - b.z0) / N), acc = this._fmAcc ||= new Float32Array(N * N); acc.fill(0);
    let n = 0;
    for (const list of [...F.tiles.values()]) {
      for (const t of list) {
        if (t.e?.nearOnly || !(t.h > 4)) continue;
        const i = Math.floor((t.x - b.x0) * sx), j = Math.floor((t.z - b.z0) * sz); if (i < 0 || j < 0 || i >= N || j >= N) continue;
        const a = Math.PI * Math.max(2, t.r || 3) ** 2 / cell;   // (the crown's share of its cell)
        acc[j * N + i] += a * .6; if (i + 1 < N) acc[j * N + i + 1] += a * .1; if (i > 0) acc[j * N + i - 1] += a * .1; if (j + 1 < N) acc[(j + 1) * N + i] += a * .1; if (j > 0) acc[(j - 1) * N + i] += a * .1;
      }
      if (++n % 8 === 0) yield;
    }
    const nx = b.nx, ny = b.ny, land = this.city.land;
    let tex = this._fmTex;
    if (!tex) {
      const d = new Uint8Array(nx * ny * 2);
      for (let k = 0; k < nx * ny; k++) d[k * 2] = land[k];
      tex = this._fmTex = new THREE.DataTexture(d, nx, ny, THREE.RGFormat, THREE.UnsignedByteType);
      tex.magFilter = tex.minFilter = THREE.NearestFilter; tex.generateMipmaps = false; tex.unpackAlignment = 1;
      yield;
    }
    const d = tex.image.data, ix = new Int32Array(nx);
    for (let i = 0; i < nx; i++) ix[i] = Math.min(N - 1, Math.floor((i + .5) / nx * N));
    for (let j = 0; j < ny; j++) {
      const row = Math.min(N - 1, Math.floor((j + .5) / ny * N)) * N, o = j * nx;
      for (let i = 0; i < nx; i++) d[(o + i) * 2 + 1] = Math.min(255, acc[row + ix[i]] * 255 * 3.5);   // (a stand reads closed at under a third of its ground under crowns, seen from km off)
      if ((j & 63) === 63) yield;
    }
    tex.needsUpdate = true;
    const U = this.mats.ground.userData.land;
    if (U) { U.uLand.value = tex; U.uLandBox.value.set(b.x0, b.z0, b.x1, b.z1); U.uLandOn.value = 1; }
  }

  /** [sky and atmosphere] the atmosphere model's results on the sky, the sun, the fog, the post pass's air. */
  _applyAtmo(t) {
    const A = this.atmo, k = this.sun.intensity;
    this.sun.color.copy(A.sunColor);
    // (the sky and the haze at one scale — the horizon seamless behind far hills — a little under the sunlit ground's:
    //  a deeper sky for the clouds to stand out on; the user's "more drama")
    const q = this._dskyQ || 0;   // ([10 Dec, desert pass 3] the desert's clear, hot sky: 0 away from it … 1 inside it)
    this.sky.setAtmo(A, k * PHOTO_AIR.skyK * (1 + .06 * q), { cover: PHOTO_AIR.cover + (DESERT_AIR.cover - PHOTO_AIR.cover) * q, dark: PHOTO_AIR.dark + (DESERT_AIR.dark - PHOTO_AIR.dark) * q });
    this.scene.fog.color.copy(A.horizon).multiplyScalar(k * PHOTO_AIR.skyK);   // (the linear fog where there's no post pass: the model's horizon)
    RIDER_RIM.value.copy(A.sunColor);
    const am = (this.airModel ||= { texture: null, k, reach: AP_MAX, mist: null });
    am.texture = A.apTexture; am.k = k * PHOTO_AIR.apK * (1 + DESERT_AIR.apUp * q); am.shimmer = q;
    if (am.mist) mistColour(am.mist.color, A, k * PHOTO_AIR.skyK);
    void t;
  }

  start() {
    if (this.running) return;
    this.running = true;
    this.baked?.prepare();   // the first bake behind the loader
    this._last = performance.now();
    this._raf = requestAnimationFrame(this._frame);
  }
  stop() { this.running = false; cancelAnimationFrame(this._raf); }
  renderOnce() { const r = this.running; this.running = true; this._frame(performance.now()); this.running = r; cancelAnimationFrame(this._raf); }

  togglePerf(on, place) {
    this.perf ||= new PerfMonitor(this.renderer, this.container, () => ({ route: this.json.name, quality: this.qualityKey, time: this.timeKey }), place);
    return this.perf.toggle(on);
  }

  /** What the baked lighting reads of a world (toolbox/atmosphere/baked-light.js), for this road graph: the tiles and
   *  the city (two roots), a window round the camera (the whole map's extent as the 'route'), the loading state. */
  _bakeView() {
    const self = this, big = 1e6;
    const terrain = {
      get group() { return self.group; },
      kit: true,
      city: { _pending: [] },
      stats: { get loading() { const c = self.city; return !self.ground || (self.json.cityData && (!c || !c.ready || c.pendingNear(self.camera.position.x, self.camera.position.z, 900))) ? 1 : 0; } },
      get quality() { return { shadows: self.qualityKey !== 'low' }; },
      heightAt: (x, z) => (self.ground ? self._groundH(x, z) : 0),
    };
    return {
      get renderer() { return self.renderer; }, get scene() { return self.scene; }, get camera() { return self.camera; },
      log: (...a) => self.log(...a), area: null, terrain,
      get road() { return self.heroes?.group || null; },
      // [render wave 1, S5] PGH's bridge models in the bake too: they had been left out (added to the scene, outside
      // the swept roots), so they cast only into the live map — ~72k triangles a frame at the Point — and threw no
      // shadow at all past its 60 m box. Now baked like the landmarks; the live map keeps only moving things.
      get shoulder() { return self.bridges?.group || null; },
      _warmTarget: () => self._warmTarget(),   // ([render wave 3, S9] the bake's scene compile: into the frame's own target)
      _render: () => self._draw(),   // ([fidelity 2, item 3] the loader's first frame drawn as a ride frame: it had drawn the scene straight to the screen, compiling every material a second time, tone-mapped, for a target the ride never uses)
      index: { xs: [-big, big], zs: [-big, big] }, route: { minEle: (self.json.waterLevelM ?? 100) - 5 },
      heroPost: false, post: null, get qualityKey() { return self.qualityKey; },
    };
  }

  /** The loading screen: ground, roads round the start, the rider. */
  readiness() {
    const steps = [], add = (key, label, p) => { p = Math.max(0, Math.min(1, p)); steps.push({ key, label, p, done: p >= 1 }); };
    const near = this._nearTiles || [];
    const roads = near.length ? near.filter((t) => t.built).length / near.length : 0;
    const ground = this.groundFailed ? 1 : !this.ground ? 0 : near.length ? near.filter((t) => t.groundMesh || !t.built).length / near.length * roads : 0;
    add('streets', 'Roads', (this._frames || 0) > 0 ? roads : 0);
    add('ground', 'Ground', ground);
    add('riders', 'Rider', this._riderModel !== 'loading' ? 1 : 0);
    // [review 27 Nov] the bridges and the city wait on the ground, not on the landmarks: a failed landmarks load is
    // reported (its step marked failed, and in `degraded`), the rest of the map still loads
    if (this.heroes?.host?.lvDesertBusy) add('desert', 'The desert', 0);   // ([10 Dec] built near the rider)
    if (this.json.heroes) { add('landmarks', this._heroesState === 'failed' ? 'Landmarks (failed to load)' : 'Landmarks', this._heroesState && this._heroesState !== 'loading' ? 1 : 0); if (this._heroesState === 'failed') steps.at(-1).failed = true; }
    if (this.json.bridges && (this.ground || this.groundFailed)) add('bridges', 'Bridges', this.groundFailed || this._bridgesState && this._bridgesState !== 'loading' ? 1 : 0);
    if (this.json.cityData && (this.ground || this.groundFailed)) {
      const c = this.city, p = this._cityState === 'failed' || this.groundFailed ? 1 : !c ? 0 : !c.ready ? 0.3 : c.pendingNear(this.camera.position.x, this.camera.position.z, 900) ? 0.7 : 1;
      add('city', 'Buildings and trees', p);
    }
    if (this.baked && this.running) add('light', 'Lighting', this.baked.preparing ? this.baked.progress : this.baked.ready || !this.baked.preparing ? 1 : 0);
    // last: the shader programs, once everything above is in the scene
    if (steps.every((s) => s.done)) this._warmStart = true;
    if (this.shaders && this.running) add('shaders', 'Shaders', this._warmStart ? this.shaders.progress : 0);
    const degraded = [['landmarks', this._heroesState], ['bridges', this._bridgesState], ['city', this._cityState]].filter(([, st]) => st === 'failed').map(([k]) => k);
    return { ready: steps.every((s) => s.done), failed: this.groundFailed, degraded, progress: steps.reduce((a, s) => a + s.p, 0) / steps.length, steps };
  }
  get loading() { return (this._queued || 0) > 6 || this.baked?.preparing ? 4 : 0; }

  dispose() {
    this._kitOff?.();
    if (this.disposed) return;
    this.raceRiders?.dispose(); this.raceRiders = null;   // [features]
    this.courseArches?.dispose(); this.courseArches = null;   // [1.3.1]
    this.ghost?.dispose(); this.ghost = null;   // [1.3.2]
    this.roadRiders?.dispose(); this.roadRiders = null; this.roadLife?.dispose(); this.roadLife = null; this.parkLife?.dispose(); this.parkLife = null;
    this.commerce?.dispose(); this.commerce = null;
    if (this.far) { this.scene.remove(this.far.mesh); this.far.dispose(); this.far = null; }
    disposeFrame(this); this.env?.dispose(); this.groundCover?.dispose(); this.bladeField?.dispose(); this.roadStones?.dispose(); this.sky?.dispose();
    this.effects?.dispose(); this._desertRelief?.dispose();
    this.tileBatch?.dispose();
    this.stop();
    this.disposed = true;
    this._ro?.disconnect();
    // [review 27 Nov] the battery listener held this world (and called _pixelRatio on its disposed renderer)
    if (this._battery) { this._battery.b.removeEventListener('chargingchange', this._battery.f); this._battery = null; }
    for (const t of this.tiles.values()) this._release(t);
    if (this.spillAll) { this.spillAll.geometry.dispose(); this.spillAll = null; }
    for (const m of Object.values(this.mats)) { if (m.dispose) m.dispose(); else for (const x of Object.values(m)) x.dispose?.(); }
    this.heroes?.dispose();
    this.bridges?.dispose();
    this.city?.dispose();
    this.water.geometry.dispose();
    // [review 27 Nov] what dispose() had left on the GPU: the pools and dams, the riders, the live shadow map
    for (const m of this._fixed) m.geometry.dispose();
    this.rider?.dispose?.(); this.pacer?.dispose?.(); this.pacer = null;
    for (const l of [this.sun, this.headlight]) if (l?.shadow?.map) { l.shadow.map.dispose(); l.shadow.map = null; }
    this.perf?.dispose?.();
    this.baked?.dispose();
    teardownWorld(this.renderer, this.scene);   // (the rest of the scene, the figures' caches, forceContextLoss)
  }

  // ---------- the frame ----------
  _frame(now) {
    if (!this.running) return;
    this._raf = requestAnimationFrame(this._frame);
    // a frame-rate cap (the graphics menu; battery saver: 30): skip the display's frames between ours
    const cap = this._preload ? 0 : this._saving ? 30 : this.gfx?.fps || 0;   // (not behind the loader)
    if (cap && now - (this._lastDraw || 0) < 1000 / cap - 2) return;
    this._lastDraw = now;
    this._frames = (this._frames || 0) + 1;
    this.perf?.begin(now);
    inView.frame(this.camera);   // [cull] the view the life pools test against (core/in-view.js)
    const dt = Math.min(1.0, (now - this._last) / 1000);
    this._last = now;
    const src = this.source ? this.source() : { pos: 0, speed: 0, cadence: 0, riding: false };
    const out = this._pose ||= { pos: new THREE.Vector3(), fwd: new THREE.Vector3(), flat: new THREE.Vector3() };
    if (this.path) {
      let x = this.p + (src.speed || 0) * dt;
      const err = src.pos - x;
      x = Math.abs(err) > 60 ? src.pos : x + err * Math.min(1, dt * 1.5);
      this.p = Math.max(0, x);
      this._place(this.p, RIDER_LANE, out);
    }
    this.crank += ((this._cad = turnCadence(this._cad, src.cadence, dt)) / 60) * Math.PI * 2 * dt;
    if (this.rideDay && (this._frames & 7) === 0) this._tickRideDay(src, now, dt * 8);
    CLOUD_T.value = now / 1000;
    this.sky?.tick(this.camera, now / 1000);
    // ([sky and atmosphere] the map's own sky effect — Long Valley's "sky" in its effects, a second dome drawn over this
    //  one — set aside: the model's sky is the one seen)
    if (this.atmo && !this._skyFxOff) { const fx = this.scene.getObjectByName('Sky dome'); if (fx) { fx.visible = false; this._skyFxOff = true; } }
    if (this.atmo && this.timeKey !== 'night' && this.atmo.update(this.camera.position.y)) {
      this._applyAtmo();
      // (the ambient light re-captured from the new sky, at most every ~150 m of climbing)
      if (this.env && Math.abs(this.camera.position.y - (this._atmoEnvY ?? -1e9)) > 150) { this._atmoEnvY = this.camera.position.y; this.scene.environment = this.env.update(this.sky, this.hemi.groundColor); }
    }
    // ([sky and atmosphere] the trees' cover for the far canopy, rebuilt when the engine's tiles change — at most every 2 s)
    if (this.photo && this.city?.forest && this.city.landBox && this.mats.ground.userData.land && (this._fmJob || (this._frames & 63) === 7)) this._forestMap();
    if (this.atmo && !this._valleyAsked && this.ground && this.city?.landBox && this.airModel) {
      this._valleyAsked = true;
      const b = this.city.landBox, V = buildValleyMap((x, z) => this._groundH(x, z), { x0: b.x0, z0: b.z0, x1: b.x1, z1: b.z1 });
      this.airModel.mist = { texture: V.texture, box: V.box, density: PHOTO_AIR.mist, reach: 3500, color: mistColour(new THREE.Color(), this.atmo, this.sun.intensity * PHOTO_AIR.skyK) };
    }
    this.heroes?.tick(now / 1000, dt);
    this.effects.tick(now / 1000, dt);
    if (this.airModel && !this._seaFogAsked && this.profile.desertShore?.seaFog) {   // ([10 Dec] Long Valley's desert coast: the post pass's sea fog)
      this._seaFogAsked = true;
      const F = this.profile.desertShore.seaFog, line = F.line.map(([a, o]) => { const q = this.proj.toLocal(a, o); return [q.x, q.z]; }), za = this.proj.toLocal(F.from[0], F.from[1]).z, zb = this.proj.toLocal(F.to[0], F.to[1]).z;
      this.airModel.seaFog = { line, z: [za, zb], density: F.density, height: F.height, t: 0, color: new THREE.Color() };
    }
    if (this.airModel?.seaFog) { const SF = this.airModel.seaFog; SF.t = now / 1000; if (this.atmo) { const h = this.atmo.horizon, l = (.2126 * h.r + .7152 * h.g + .0722 * h.b) * this.sun.intensity * PHOTO_AIR.skyK * 1.75; SF.color.setRGB(l * .96, l, l * 1.05); } }   // (a cool white: sea fog, not the dust's beige)
    if (this.profile.desertShore && (this.photo ? this.atmo : true) && (this._frames & 15) === 3) this._desertSky();
    if (this.photo && this.airModel && PHOTO_AIR.cloudShadow) { const q = this._dskyQ || 0; this.airModel.clouds = { k: PHOTO_AIR.cloudShadow * (1 - .9 * q), cover: (PHOTO_AIR.cover + (DESERT_AIR.cover - PHOTO_AIR.cover) * q) * .8, t: now / 1000 }; }   // [Long Valley visual pass] cloud shadows (post.js)
    // [test ride 28 Nov] the trees' near band: only along the road ridden (tree-engine.js setCorridor)
    if (this.city?.forest && (this._frames & 7) === 1) this.city.forest.setCorridor(this.path ? corridorAlong(this.city.forest, (s, o) => this._place(s, RIDER_LANE, o), this.p) : null);
    this.city?.tick(this.camera.position, now / 1000, this.path ? out : null, dt);
    this.commerce?.tick(this.camera);
    if (this.far) this.far.tick(this.camera, { sunDir: this.sunDir, sun: this.sun, fogColor: this.scene.fog?.color, ambient: this._farAmb ||= new THREE.Color() });
    if (this.far) this._farAmb.copy(this.hemi.color).multiplyScalar(this.hemi.intensity * .55);
    if ((this._frames & 15) === 0) this.bridges?.tick(this.camera.position, this.qualityKey === 'low' ? 3000 : 4500);
    this.rider.update(out.pos, out.fwd, this.crank, src.speed || 0, Math.min(dt, 0.1), src);
    this._rideSpeed = src.speed || 0;   // ([render wave 4] the motion blur's speed)
    this._updatePacer(dt);
    // [gap 15] company on the road: a few riders in other kits on the way you ride (none on Light, or where a map says so)
    this._updateRace(dt);   // [features, 12 Dec]
    this._updateGhost(dt);   // [1.3.2]
    if (this.path && !this.roadRiders && !this.raceRiders && this.qualityKey !== 'low' && this.profile.riders !== false && !this.gfx?.noRiders)
      this.roadRiders = new RoadRiders(this, { count: cyclists({ ultra: 8, high: 6, balanced: 4 }[this.qualityKey] ?? 4) });
    this.roadRiders?.tick(dt, this.p, src.speed || 0);
    if (this.path && !this.roadLife && this.profile.roadLife && this.qualityKey !== 'low' && !this.gfx?.noRiders) { const q = this.profile.roadLife, k = { ultra: 1, high: .75 }[this.qualityKey] ?? .6; this.roadLife = new RoadLife(this, { runners: Math.round(q.runners * k), pedicabs: Math.round((q.pedicabs || 0) * k), ...(q.kinds ? { kinds: q.kinds } : {}), ...(q.names ? { names: q.names } : {}) }); }
    // [nyc-alive] the park's life round the drive: carriages, pelotons, Citi Bikes, people on foot, vendors, wildlife (before
    // the runners and pedicabs: they keep behind its right-lane traffic)
    if (this.path && !this.parkLife && this.profile.parkLife && this.qualityKey !== 'low' && !this.gfx?.noRiders) this.parkLife = new ParkLife(this, { ...this.profile.parkLife, scale: { ultra: 1.3, high: 1 }[this.qualityKey] ?? .8 });
    this.parkLife?.tick(dt, this.p);
    this.roadLife?.tick(dt, this.p);
    if (this.path) {
      const tmp = this._leanTmp ||= { pos: new THREE.Vector3(), fwd: new THREE.Vector3(), flat: new THREE.Vector3() };
      this._lean = stepLean(this._lean, leanAlong((s) => this._place(s, RIDER_LANE, tmp), this.p, src.speed || 0, { minS: 0 }), Math.min(dt, 0.1));
      this.rider.setLean?.(this._lean);
    }
    this.winSwing?.before(this.camera); this._updateCamera(out.pos, out.flat, out.fwd, dt); this.winSwing?.after(this.camera, this.camTarget, out.pos, dt, (x, z) => this._groundH(x, z));
    // [night lights] the bike's headlight, as in the route scenes (world.js): lights the road and anyone ahead at night
    // ([review 27 Nov] made with the world, dark by day: _nightLights)
    if (this.headlight) {
      const on = this.timeKey === 'night' && this.qualityKey !== 'low';
      this.headlight.intensity = on ? 650 : 0;
      if (on) { this.headlight.position.copy(out.pos).addScaledVector(out.flat, .6).y += 1.1; this.headlight.target.position.copy(out.pos).addScaledVector(out.flat, 22); }
    }
    this._lampLights(out.pos);
    if ((this._frames & 63) === 21 && globalThis.BF_LEAN) applyLean(this.scene, (n) => LEAN_NAMES.test(n));
    // building as you ride: a few ms a frame (less on Light: phones, whose frames are tighter), all of it while loading
    const low = this.qualityKey === 'low';
    this._stream(this.camera.position.x, this.camera.position.z, this._preload ? PRELOAD_BUDGET_MS : low ? 3 : BUDGET_MS);
    this.city?.stream(this.camera.position.x, this.camera.position.z, this._preload ? 30 : low ? 2.5 : 4);
    if (this.gfx?.verge !== false) this.groundCover?.tick(this.camera.position, undefined, this.camera);   // ([culling] the camera: only the tufts in view)
    if (this.gfx?.verge !== false) this.bladeField?.tick(this.camera.position, undefined, this.camera);   // (fidelity 2: real blades within BLADE_REACH)
    if (this.gfx?.verge !== false) this.roadStones?.tick(this.camera.position, undefined, this.camera);   // ([road edges] ?look=photo)
    this.water.position.x = Math.round(this.camera.position.x / 100) * 100;
    this.water.position.z = Math.round(this.camera.position.z / 100) * 100;
    if (!this.baked) { this.sun.position.copy(this.camera.position).addScaledVector(this.sunDir, 5000); this.sun.target.position.copy(this.camera.position); }
    else {
      this.baked.tick(dt);
      // the live shadow map: the moving things in a small box round the rider (the bake has the rest)
      const c = this.sun.shadow.camera, span = this.baked.dynamicSpan;
      if (c.right !== span) { c.left = -span; c.right = span; c.top = span; c.bottom = -span; c.updateProjectionMatrix(); }
      // [review 27 Nov] the box moved in whole texels of the map (render-core.js snapShadowBox, as world.js
      // _placeShadows), not with the rider's every centimetre: the shadows' edges had shimmered as you rode
      const at = snapShadowBox(this.rider.group.position, this.sunDir, span, this.sun.shadow.mapSize.x, this._shadowAt ||= new THREE.Vector3());
      this.sun.position.copy(at).addScaledVector(this.sunDir, 2000); this.sun.target.position.copy(at);
      // ([cdb polish 2, 12 Dec] High: the near buildings in the live map and the bake eroded under them — baked-light.js bfBakeNear)
      this.baked.uniforms.bfBakeNear.value.set(at.x, at.z, this.baked.nearCast && this.renderer.shadowMap.enabled ? span : 0, 0);
      riderShadow(this);   // ([7 Dec] the rider's own sharp shadow: shadow light 1)
      farCascade(this, this.rider.group.position);   // ([fidelity 2, item 7] High: the movers' shadows out to 160 m)
      if ((this._frames % 120) === 7) this._treeShadows();
      if (this.baked.preparing) { this.perf?.end(performance.now()); return; }   // (nothing drawn behind the loader: the bake has the GPU)
    }
    // ([render wave 3, S9] while loading, every new material patched for the baked light before it's first drawn)
    if (this.baked && !this.shaders?.ready) this.baked.patchAll();
    this.shaders?.tick(dt, this._warmStart || this._frames > 600);
    if (this._preload && this._frames % 4) return;
    if ((this._frames % 60) === 31) cutoutsLast(this.scene);   // ([render wave 3, S7])
    this.gpuTimer?.begin('frame');
    this._draw();
    this.gpuTimer?.end();
    if ((this._frames & 7) === 0) this.gpuTimer?.poll();
    // the governor reads the GPU's own time where the timer exists, else the frame interval
    if (!this._preload) {
      const g = this.gpuTimer?.frameMs(dt * 1000) ?? null;
      // ([8 Dec] when the timer is set aside, the average it fed is dropped: the interval starts the governor's afresh)
      if (this.gpuTimer?.inflated && !this._timerAside) { this._timerAside = true; if (this.governor) { this.governor.frames = 0; this.governor.since = 0; } }
      this.governor?.sample(g ?? dt * 1000, dt, g == null);   // (null where the timer can't be believed: Apple's Metal)
    }   // ([8 Dec] null where the timer can't be believed: Apple's Metal)
    this.perf?.end(performance.now());
  }

  /**
   * Post-processing (user, 24 Nov — Zwift parity, item 3): on High, on a laptop or desktop, and unless switched off in
   * More graphics, the scene draws into an HDR target with 4× MSAA, then the final pass adds contact shading (a
   * depth-only SSAO), a soft bloom on the brightest light and a light grade, and tone-maps. Phones and the other
   * levels draw straight to the canvas as before.
   */
  /** Desktop High with live shadows on: the near trees' leafy shadows in the live map (2048 px, 60 m box). */
  _treeShadows() {
    const on = this.qualityKey === 'high' && !MOBILE && (this.gfx?.shadows ?? true) && !!this.baked;
    this.city?.forest?.castShadows(on);
    // ([cdb polish 2, 12 Dec] review item 12, owner: "sharper shadows on the High tier only") the buildings near the rider
    //  cast into the live 4096 map over ±60 m (2.9 cm texels), not only the bake's 2 m cells: the eaves' shadows crisp.
    //  Balanced and Light as before (their budgets); grass and shrubs never cast live
    if (this.baked) this.baked.nearCast = on ? NEAR_CAST : null;
    // [visual rework] the one live cascade round the rider (pipeline.js shadowFor): the bake has the rest
    if (this.baked) {
      const S = shadowFor(MOBILE ? 'low' : this.qualityKey);
      this.baked.dynamicSpan = S.span;
      this.sun.shadow.radius = S.radius;
      if (this.sun.shadow.mapSize.x !== S.size) { this.sun.shadow.mapSize.set(S.size, S.size); this.sun.shadow.map?.dispose(); this.sun.shadow.map = null; }
    }
  }
  /** [night lights] the six lamps nearest the rider as real lights (the pools on the ground are decals; these light the
   *  rider, the figures and the cars as they pass under them, as Zwift's lamps do since its 2025 lighting update). */
  _lampLights(at) {
    if (!this._lamps) return;
    const on = this.timeKey === 'night' && this.qualityKey !== 'low';
    if (!on) { if (this._lampT !== -2) { for (const l of this._lamps) l.intensity = 0; this._lampT = -2; } return; }
    if ((this._frames & 31) !== 0 && this._lampT >= 0) return;
    this._lampT = this._frames;
    // ([review 27 Nov] from the city's lamp heads by tile (graph-city.js t.lampHeads), not a walk of the scene for every
    //  lamp instance's matrix and a clone each: the old walk looked for 'Lamp glows', a name the graph city's glows
    //  ('Lamp glows <tile>') never had, so no lamp had ever lit)
    const P = this._lampAt ||= new Float32Array(this._lamps.length * 3), n = nearestLampHeads(this.city, at.x, at.z, 120, P, this._lamps.length);
    this._lamps.forEach((l, i) => { l.intensity = i < n ? 60 : 0; if (i < n) l.position.set(P[i * 3], P[i * 3 + 1], P[i * 3 + 2]); });
  }
  /** [review 27 Nov] the night's lights made with the world, at nothing by day: the headlight and the six lamps had been
   *  added on the first night frame, a change in the light count that recompiles every lit material then (the shader
   *  warm-up had only seen the day). On the maps whose time can't be night (a fixed golden hour) and on Light, none:
   *  seven lights at nothing still cost their loop in every lit pixel. (Visible always: a hidden light leaves the
   *  count too.) */
  _nightLights() {
    if (this.fixedTime || this.qualityKey === 'low' || this._lamps) return;
    this.headlight = new THREE.SpotLight('#fff1d6', 0, 85, .58, 1, 1.5); this.scene.add(this.headlight, this.headlight.target);
    this._lamps = Array.from({ length: 6 }, () => { const l = new THREE.PointLight('#ffd9a0', 0, 22, 2); this.scene.add(l); return l; });
    this._lampT = -1;
  }
  /** [visual rework] the frame through the shared pipeline (pipeline.js): the post tier, the air, the grade, the
   *  reflections — the same for every map and every world. */
  _postOn() { return postTierFor(this) === 'high'; }
  /** [render wave 3, S9] The render target the frame draws the scene into (the shader warm-up and the bake compile there). */
  _warmTarget() { return postFor(this)?._target() ?? null; }
  _draw() {
    this._drewOnce = true;
    PBR_HEX.value = this.qualityKey === 'high' ? 1 : 0;   // ([pixel reads, 4 Dec] hex-tiled surfaces on High only)
    const w = this.effects?.handle?.('water');
    drawFrame(this, { time: this.timeKey, sky: this.photo ? this._photoSky ||= { ...(this.def?.sky || {}), grade: { ...(this.def?.sky?.grade || {}), ...PHOTO_GRADE } } : this._defSky || this.def?.sky || {}, baseY: this.waterY ?? 0, water: !!w, skipReflect: this.rider?.group ? [this.rider.group] : [] });
  }

  /** The rider's lane on a narrow way (a hero area's singletrack, under ~2 m): the middle of the tread, eased in and out
   *  over ~12 m either side of where it starts and ends (user: "the bike trail is narrow throughout"). */
  _laneScale(p) {
    const P = this.path?.own || this.path; if (!P?.entries || !P.entryAt) return 1;   // (a follower's own path)
    const narrow = (q) => { const x = P.entries[P.entryAt(Math.max(0, q))]; const e = x && this.G.byId.get(x.t.e.id); return e && this.wOf(e) < 2 ? 0 : 1; };
    return (narrow(p - 12) + narrow(p - 6) + 2 * narrow(p) + narrow(p + 6) + narrow(p + 12)) / 6;
  }
  _place(p, lane, out) {
    if (lane && this.city) lane *= this._laneScale(p);
    const pose = this.path.pose(p, this.index, lane);
    out.pos.set(pose.pos.x, pose.pos.y, pose.pos.z);
    out.fwd.set(pose.fwd.x, pose.fwd.y, pose.fwd.z);
    out.flat.set(pose.flat.x, 0, pose.flat.z);
    return out;
  }

  /**
   * Ground height at (x, z) as drawn (the grid, cut under the roads, river bed under the water), or null before it loads.
   * [test ride 28 Nov] "cars, houses and driveways are sunk into the ground": everything stood on _groundH, the exact
   * height, but the ground is drawn as a 12.8 m grid of it — and across a road's cut, a pad or a bank the grid's
   * triangles run up to 1.8 m above the exact height between their corners (CNY: 1 house corner in 25 more than 15 cm
   * under). Things now stand on the ground as its mesh draws it (surfaceH), built or not yet built.
   */
  /** [5 Dec, Long Valley's Pic des Brumes] profile.snow { lineM, fullM, rockM, box: [s, w, n, e] } → the ground's snow (local box). */
  _snowCfg() {
    const S = this.profile.snow; if (!S) return null;
    const a = this.proj.toLocal(S.box[0], S.box[1]), b = this.proj.toLocal(S.box[2], S.box[3]);
    return { lineM: S.lineM, fullM: S.fullM, rockM: S.rockM ?? S.lineM - 150, box: [Math.min(a.x, b.x), Math.min(a.z, b.z), Math.max(a.x, b.x), Math.max(a.z, b.z)] };
  }

  /** [7 Dec, Long Valley's Île de Braise] profile.volcanic { c: [lat, lon], a, b (half axes, m), rot (rad, anticlockwise from
   *  east), cone: [lat, lon], rimM, footM } → the ground's volcanic option in local metres (its axes found by projecting
   *  points along them, so the frame's handedness takes care of itself). */
  _volcCfg() {
    const V = this.profile.volcanic; if (!V) return null;
    const kx = 111320 * Math.cos(V.c[0] * Math.PI / 180), ky = 110540;
    const at = (lat, lon) => this.proj.toLocal(lat, lon);
    const c = at(V.c[0], V.c[1]);
    const along = (ang, m) => at(V.c[0] + Math.sin(ang) * m / ky, V.c[1] + Math.cos(ang) * m / kx);
    const p1 = along(V.rot, 100), p2 = along(V.rot + Math.PI / 2, 100);
    const u1 = [(p1.x - c.x) / 100, (p1.z - c.z) / 100], u2 = [(p2.x - c.x) / 100, (p2.z - c.z) / 100];
    const k = at(V.cone[0], V.cone[1]);
    return { c: [c.x, c.z], ab: [V.a, V.b], ax: [...u1, ...u2], cone: [k.x, k.z, V.rimM, V.footM] };
  }

  /** [9 Dec, Long Valley's north shore desert] profile.desertShore { poly: [[lat, lon]…] (its sea side out over the water),
   *  feather (m), windDeg (the dunes' crests' bearing from north), coast: [lat, lon], oasis: { c: [lat, lon], a, b } } → the
   *  ground's sands option in local metres. */
  _sandsCfg() {
    const V = this.profile.desertShore; if (!V) return null;
    const at = (lat, lon) => this.proj.toLocal(lat, lon);
    const poly = V.poly.map(([a, o]) => { const q = at(a, o); return [q.x, q.z]; });
    const xs = poly.map((p) => p[0]), zs = poly.map((p) => p[1]);
    const c = at(V.coast[0], V.coast[1]), o = at(V.oasis.c[0], V.oasis.c[1]);
    // (the wind: a bearing from north in the map → an angle from +x toward −z, local's north)
    const n0 = at(V.coast[0], V.coast[1]), n1 = at(V.coast[0] + Math.cos(V.windDeg * Math.PI / 180) * 1e-3, V.coast[1] + Math.sin(V.windDeg * Math.PI / 180) * 1e-3 / Math.cos(V.coast[0] * Math.PI / 180));
    const wind = Math.atan2(-(n1.z - n0.z), n1.x - n0.x);
    return { poly, box: [Math.min(...xs), Math.min(...zs), Math.max(...xs), Math.max(...zs)], feather: V.feather ?? 300, wind, coast: [c.x, c.z], oasis: [o.x, o.z, V.oasis.a, V.oasis.b], poolLevel: V.oasis.level };
  }

  /** [10 Dec, desert pass 3] The desert's weight where the camera is (0 more than ~600 m outside the outline … 1 from
   *  ~400 m inside it), in steps of 0.1; on a step the sky, the haze, the shade's fill and the grade follow it. */
  _desertSky() {
    const V = this._sandsC ??= (this._sandsCfg() || false); if (!V) return;
    const c = this.camera.position, P = V.poly; let inP = false, d = 1e9;
    for (let i = 0, j = P.length - 1; i < P.length; j = i++) {
      const a = P[j], b = P[i];
      if ((a[1] > c.z) !== (b[1] > c.z) && c.x < a[0] + (c.z - a[1]) * (b[0] - a[0]) / (b[1] - a[1])) inP = !inP;
      const ex = b[0] - a[0], ez = b[1] - a[1], t = Math.max(0, Math.min(1, ((c.x - a[0]) * ex + (c.z - a[1]) * ez) / (ex * ex + ez * ez || 1)));
      d = Math.min(d, Math.hypot(c.x - a[0] - ex * t, c.z - a[1] - ez * t));
    }
    const sd = inP ? d : -d, w = Math.max(0, Math.min(1, (sd + 600) / 1000)), q = Math.round(w * w * (3 - 2 * w) * 10) / 10;
    if (q === (this._dskyQ || 0)) return;
    this._dskyQ = q;
    if (!this.photo) {
      // ([10 Dec, audit item 8] the default look: a thinner, less white haze over the desert and a cooler, less saturated
      //  grade — its sand had read flat orange under a white veil)
      const sk = this.def?.sky || {}, gr = sk.grade || {}, d0 = sk.airDensity ?? 4.5e-4;
      this._defSky = q > 0 ? { ...sk, airDensity: d0 * (1 - .55 * q), grade: { ...gr, saturation: +((gr.saturation ?? 1) + (.9 - (gr.saturation ?? 1)) * q).toFixed(3), temperature: +((gr.temperature ?? 0) + (-.06 - (gr.temperature ?? 0)) * q).toFixed(3), contrast: +((gr.contrast ?? 1) + (1.1 - (gr.contrast ?? 1)) * q).toFixed(3) } } : null;
      return;
    }
    const G = PHOTO_GRADE, D = DESERT_AIR.grade, lerp = (a, b) => (Array.isArray(a) ? a.map((v, i) => +(v + (b[i] - v) * q).toFixed(3)) : +(a + (b - a) * q).toFixed(3));
    const g = { ...G }; for (const k of Object.keys(D)) g[k] = lerp(G[k], D[k]);
    this._photoSky = { ...(this.def?.sky || {}), grade: { ...(this.def?.sky?.grade || {}), ...g } };
    if (this.timeKey !== 'night') { this._applyAtmo(); this.scene.environmentIntensity = (this._envI0 ??= this.scene.environmentIntensity) * (1 - (1 - DESERT_AIR.shadeFill) * q); }
  }

  /** [10 Dec] The ground material for a tile: the desert's own where the tile reaches into the relief texture's box. */
  groundMatFor(t) {
    const B = this._desertBox, h = TILE / 2 + 2;
    const inD = B && this.mats.groundDesert && t.cx + h > B[0] && t.cx - h < B[2] && t.cz + h > B[1] && t.cz - h < B[3];
    if (inD && !this._reliefAsked) { this._reliefAsked = true; this._loadDesertRelief(); }   // ([10 Dec, audit item 1] fetched with the first desert tile)
    return inD ? this.mats.groundDesert : this.mats.ground;
  }

  /** [10 Dec, look plan 1.4 / 2.1] The desert's relief texture (tools/longvalley/desert_relief.py: the dunes' fine slope,
   *  the outline as a signed distance, the crests) into the ground's SANDS uniforms, once it's loaded. */
  _loadDesertRelief() {
    const V = this.profile.desertShore?.relief, U = this.mats.ground?.userData?.land; if (!V || !U?.uDesRel) return;
    const a = this.proj.toLocal(V.sw[0], V.sw[1]), b = this.proj.toLocal(V.ne[0], V.ne[1]);
    new THREE.TextureLoader().load(new URL(`../../${V.url}`, import.meta.url).href, (t) => {
      if (this.disposed) { t.dispose(); return; }
      t.colorSpace = THREE.NoColorSpace; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = 4; t.needsUpdate = true;
      U.uDesRel.value = t; U.uDesRB.value.set(a.x, a.z, b.x, b.z); U.uDesRS.value = Math.sign(b.z - a.z) || 1; U.uDesRelOn.value = 1;
      this._desertRelief = t;
    }, undefined, (e) => this.log?.('3d', `desert relief: ${e?.message || e}`, 'debug'));
  }

  /** [9 Dec] In the north shore desert (well inside its outline): no grass tufts, verge grass, hedges or trees on the sand. */
  desertAt(x, z, inset = 60, oasisGreen = true) {
    const V = this._sandsC ??= (this._sandsCfg() || false); if (!V) return false;
    const [x0, z0, x1, z1] = V.box; if (x < x0 || x > x1 || z < z0 || z > z1) return false;
    const P = V.poly; let inP = false, d = 1e9;
    for (let i = 0, j = P.length - 1; i < P.length; j = i++) {
      const a = P[j], b = P[i];
      if ((a[1] > z) !== (b[1] > z) && x < a[0] + (z - a[1]) * (b[0] - a[0]) / (b[1] - a[1])) inP = !inP;
      const ex = b[0] - a[0], ez = b[1] - a[1], t = Math.max(0, Math.min(1, ((x - a[0]) * ex + (z - a[1]) * ez) / (ex * ex + ez * ez || 1)));
      d = Math.min(d, Math.hypot(x - a[0] - ex * t, z - a[1] - ez * t));
    }
    if (!inP || d < inset) return false;
    const o = V.oasis; return !oasisGreen || Math.hypot((x - o[0]) / o[2], (z - o[1]) / o[3]) > 1.05;   // (the oasis keeps its green — its grass, not trees: oasisGreen false for those)
  }

  /** [7 Dec, Long Valley's Landes des Brumes] profile.moor { c: [lat, lon], a, b, rot } → the ground's moor option (local). */
  _moorCfg() {
    const V = this.profile.moor; if (!V) return null;
    const kx = 111320 * Math.cos(V.c[0] * Math.PI / 180), ky = 110540, at = (lat, lon) => this.proj.toLocal(lat, lon), c = at(V.c[0], V.c[1]);
    const along = (ang, m) => at(V.c[0] + Math.sin(ang) * m / ky, V.c[1] + Math.cos(ang) * m / kx);
    const p1 = along(V.rot, 100), p2 = along(V.rot + Math.PI / 2, 100);
    return { c: [c.x, c.z], ab: [V.a, V.b], ax: [(p1.x - c.x) / 100, (p1.z - c.z) / 100, (p2.x - c.x) / 100, (p2.z - c.z) / 100] };
  }

  /** [7 Dec] On the Landes des Brumes (profile.moor's ellipse): open moor — no hedges, fences, bales, few trees. */
  moorAt(x, z) {
    const V = this._moorC ??= (this._moorCfg() || false); if (!V) return false;
    const dx = x - V.c[0], dz = z - V.c[1];
    const u = (dx * V.ax[0] + dz * V.ax[1]) / V.ab[0], v = (dx * V.ax[2] + dz * V.ax[3]) / V.ab[1];
    return u * u + v * v < .9;
  }

  /** [7 Dec] On Île de Braise (profile.volcanic's ellipse): no grass tufts or verge grass on the ash and the lava. */
  volcanicAt(x, z) {
    const V = this._volcC ??= (this._volcCfg() || false); if (!V) return false;
    const dx = x - V.c[0], dz = z - V.c[1];
    const u = (dx * V.ax[0] + dz * V.ax[1]) / V.ab[0], v = (dx * V.ax[2] + dz * V.ax[3]) / V.ab[1];
    return u * u + v * v < 1.02;
  }
  /** [8 Dec] Île de Braise and its near water (rho < 1.12): the shoreline effect leaves its shore to island.js (black sand, its own surf). */
  volcanicShoreAt(x, z) {
    const V = this._volcC ??= (this._volcCfg() || false); if (!V) return false;
    const dx = x - V.c[0], dz = z - V.c[1];
    const u = (dx * V.ax[0] + dz * V.ax[1]) / V.ab[0], v = (dx * V.ax[2] + dz * V.ax[3]) / V.ab[1];
    return u * u + v * v < 1.25;
  }

  /** [5 Dec] Under the snow (profile.snow's box, above its line less 20 m): no grass tufts, verge grass or ditch there. */
  snowedAt(x, z, h = null) {
    const S = this._snowC ??= (this._snowCfg() || false); if (!S) return false;
    const [x0, z0, x1, z1] = S.box; if (x < x0 || x > x1 || z < z0 || z > z1) return false;
    if (h == null) { if (!this.ground) return false; h = this.surfaceH(x, z); }   // ([6 Dec] not before the ground is up)
    return h > S.lineM - 20;
  }

  /** [6 Dec] Inside profile.snow's box at all (the massif): its verges below the snow are mountain grass, not the valley's. */
  inSnowBox(x, z) {
    const S = this._snowC ??= (this._snowCfg() || false); if (!S) return false;
    const [x0, z0, x1, z1] = S.box; return x > x0 && x < x1 && z > z0 && z < z1;
  }

  heightAt(x, z) {
    if (!this.ground) return null;
    return this.surfaceH(x, z);
  }
  /** The pool level at (x, z): an upper pool inside its box, else the main one. */
  poolAt(x, z) {
    for (const p of this.pools || []) if (x >= p.x0 && x <= p.x1 && z >= p.z0 && z <= p.z1 && (!p.ring || inRingGrown(p.ring, x, z, 3))) return p.level;
    return this.waterY - WATER_ABOVE;
  }
  /** The water's surface here (the pool level and the plane's lift above it). */
  waterTop(x, z) { return this.poolAt(x, z) + WATER_ABOVE; }
  /** The ground as its mesh draws it here (the 12.8 m grid's triangles), or the raw height where that tile isn't built. */
  surfaceH(x, z) {
    // ([review 27 Nov] the last tile looked up kept: the ground cover asks ~460 times a cell, all in one tile — a key
    //  string each time. Tiles stay in the map once made, released or not, so a kept one never goes stale)
    const ti = Math.floor(x / TILE), tj = Math.floor(z / TILE), L = this._shTile;
    let tt = L && L.i === ti && L.j === tj ? L : null;
    if (!tt && (tt = this.tiles.get(`${ti},${tj}`))) this._shTile = tt;
    if (!tt || !tt.gridH) return this._gridH(x, z);   // ([test ride 28 Nov] not built yet: the grid it will be built as)
    const c = tt.gridCell, n1 = Math.round(TILE / c) + 1, u = (x - tt.i * TILE) / c, v = (z - tt.j * TILE) / c;
    const i = Math.min(n1 - 2, Math.max(0, Math.floor(u))), j = Math.min(n1 - 2, Math.max(0, Math.floor(v))), fu = u - i, fv = v - j;
    const H = tt.gridH, a0 = H[j * n1 + i], b0 = H[j * n1 + i + 1], c0 = H[(j + 1) * n1 + i], d0 = H[(j + 1) * n1 + i + 1];
    return fu + fv <= 1 ? a0 + (b0 - a0) * fu + (c0 - a0) * fv : d0 + (c0 - d0) * (1 - fu) + (b0 - d0) * (1 - fv);
  }
  /** [test ride 28 Nov] The ground grid's height at (x, z) for a tile not built yet: its corners' _groundH (kept a while), its triangles. */
  _gridH(x, z) {
    const c = GRID_CELL, u = x / c, v = z / c, i = Math.floor(u), j = Math.floor(v), fu = u - i, fv = v - j;
    const C = this._gridHC ||= new Map();
    if (C.size > 4e5) C.clear();
    const at = (a, b) => { const k = a * 1048576 + b; let h = C.get(k); if (h === undefined) C.set(k, (h = this._groundH(a * c, b * c))); return h; };
    // (the tile's local cells: corner (i, j) of a tile at i·TILE; the diagonal from (i+1, j) to (i, j+1), as _groundJob indexes)
    const a0 = at(i, j), b0 = at(i + 1, j), c0 = at(i, j + 1), d0 = at(i + 1, j + 1);
    return fu + fv <= 1 ? a0 + (b0 - a0) * fu + (c0 - a0) * fv : d0 + (c0 - d0) * (1 - fu) + (b0 - d0) * (1 - fv);
  }
  /** In a ground pad's outline (or its blend)? */
  _inPad(x, z) { return this.pads.some((q) => x >= q.x0 && x <= q.x1 && z >= q.z0 && z <= q.z1 && inRingGrown(q.ring, x, z, q.m)); }
  /** The nearest pool outline within BANK_RING_M of (x, z): { p, s } with s the signed distance (m, < 0 in the water). */
  _ringBank(x, z) {
    const list = this._bankGrid?.get(Math.floor(x / 16) * 100003 + Math.floor(z / 16));
    if (!list) return null;
    let best = null;
    for (let q = 0; q < list.length; q += 2) {
      const p = list[q], k = list[q + 1], a = p.ring[k], b = p.ring[(k + 1) % p.ring.length];
      const dx = b.x - a.x, dz = b.z - a.z, l2 = dx * dx + dz * dz || 1, t = Math.max(0, Math.min(1, ((x - a.x) * dx + (z - a.z) * dz) / l2));
      const d = Math.hypot(a.x + dx * t - x, a.z + dz * t - z);
      if (d < BANK_RING_M && (!best || d < best.d)) best = { p, d };
    }
    if (!best) return null;
    return { p: best.p, s: inRing(best.p.ring, x, z) ? -best.d : best.d };
  }
  _groundH(x, z) {
    const raw = this.ground.at(x, z);
    let h = raw, rb = null;
    const pool = this.poolAt(x, z);
    const f = this.cut.fill(x, z);
    if (f > h) h = f;   // under a road above the ground: its embankment, a deck's abutment
    // (a pad after the roads' fill: a terrace is cut level right up to its wall, the road's bank stops there)
    for (const q of this.pads) {
      if (x < q.x0 || x > q.x1 || z < q.z0 || z > q.z1) continue;
      const r = q.ring; let d = Infinity; for (let i = 0; i < r.length; i++) { const a = r[i], b = r[(i + 1) % r.length], dx = b.x - a.x, dz = b.z - a.z, l2 = dx * dx + dz * dz || 1, t = Math.max(0, Math.min(1, ((x - a.x) * dx + (z - a.z) * dz) / l2)); d = Math.min(d, Math.hypot(a.x + dx * t - x, a.z + dz * t - z)); }
      if (inRing(r, x, z)) h = q.y; else if (d < q.m) h = q.y + (h - q.y) * (d / q.m);
    }
    const sh = this.shore ? this.shore.at(x, z) : null;
    if (sh && sh.s > -16 && sh.s < (sh.walled ? BANK_CAP + 12 : BANK_SLOPE)) {
      // the riverbank (tools/pgh_shore.mjs): drawn by the bank mesh; the ground keeps out of its way
      if (sh.walled) {
        if (sh.s < 2) h = pool - 20;                                              // in front of the wall: deep (no sliver of slope pokes out)
        else if (raw > sh.top && sh.s > 8) h = Math.max(h, raw);                  // a hill right behind the promenade stays
        else if (sh.s <= BANK_CAP) h = sh.top - 0.15;                             // the promenade (filled up or cut down to it)
        else { const t = (sh.s - BANK_CAP) / 12; h = (sh.top - 0.15) * (1 - t) + Math.max(h, pool + BED_BELOW) * t; }
      } else if (sh.s < 0) h = Math.min(h, pool - 2.5);
      else h = bankProfile(sh.s, sh.top, sh.pool + WATER_ABOVE, sh.pool) - 0.15;
    } else if (this._bankGrid && (rb = this._ringBank(x, z))) {
      // a pool drawn on its outline (NYC's lakes): its bank one smooth slope through the water's edge — under the water
      // inside (no ground poking up through it), up to the water 1 m out (the water plane reaches 2 m out: its rim
      // is never left standing over a drop), on up at 1 : 2.2, then the ground as it is
      const top = rb.p.level + WATER_ABOVE, want = Math.max(rb.p.level - 2.2, top + (rb.s - 1) * 0.45);
      if (rb.s < 1) h = Math.min(h, want);
      if (rb.s > -0.5) h = Math.max(h, Math.min(want, top + 0.5));   // (a low shore filled to just over the water, no more)
    } else if (h < pool + BED_BELOW && !(this._bankGrid && pool > -1e3 && this.pools.some((p) => p.ring && p.level === pool))) h = Math.min(h, pool - 2.5);
    // ([maps port, 11 Dec] urban.md: "the Reservoir … a darker, jagged-edged plane cuts across the surface": the raw
    //  ground standing over the water out in the middle of a pool drawn on its outline, past its banks — kept under it)
    else if (this._bankGrid && !rb) for (const p of this.pools) if (p.ring && x >= p.x0 && x <= p.x1 && z >= p.z0 && z <= p.z1 && inRing(p.ring, x, z)) { h = Math.min(h, p.level - 2.2); break; }
    // under the canal (CNY, once its water is built): the ground cut down below the water, so the coarse grid's
    // triangles — and the raised towpath's fill — never show through it as green streaks (user, 23 Nov)
    // (the grid's 12.8 m triangles span the water's edge: the ground rises from under the water gently — 12 cm a metre
    // out to 14 m past the edge — so no triangle from a bank vertex reaches up through the water)
    if (this._canalCut) {
      const c = canalAt(x, z, 14);
      if (c && !c.creek) { const o = (x - c.x) * c.nx + (z - c.z) * c.nz, s = Math.max(0, o > 0 ? o - c.w1 : -o - c.w2); h = Math.min(h, c.y - .45 + s * (c.fixed ? 4 : .12)); }   // ([2 Dec] a canal at given levels — Long Valley's pounds, the ground's own banks round them: only its edge cut, not the towpath ramping above it)
      // [test ride 28 Nov] a creek beside a road, running to its culvert: its channel cut through the road's bank
      else if (c?.cut) { const o = (x - c.x) * c.nx + (z - c.z) * c.nz, s = Math.max(0, o > 0 ? o - c.w1 : -o - c.w2); if (s < 4) h = Math.min(h, c.y - .3 + s * .6); }
    }
    h = Math.min(h, this.cut.cap(x, z));
    // [maps port, 11 Dec] (profile.blockFlat — PGH's review: "grassy mounds swell up to first-floor height between the
    //  sidewalk and the buildings" on Butler Street) the city blocks' ground brought down to their streets: where the land
    //  round (x, z) is buildings, paving or plazas, a mound over the street's level is cut by up to maxCut m (none where
    //  the ground stands more than twice that over it: a hillside stays a hillside)
    const BF = this._blockFlat;
    if (BF && h > -1e3) {
      // (the street level and the land's share per 4 m cell, kept: the ground asks for the same spots tile after tile)
      const ck = cellKey(Math.floor(x / 4), Math.floor(z / 4));
      let q = BF.cache.get(ck);
      if (q === undefined) {
        let n = 0; for (const [dx, dz] of BF.taps) if (BF.codes.has(this.city.landAt(x + dx, z + dz))) n++;
        q = n ? [this.streetCut.blockCap(x, z, BF), n / BF.taps.length] : null;
        if (BF.cache.size > 400000) BF.cache.clear();
        BF.cache.set(ck, q);
      }
      const ex = q ? h - q[0] : 0;
      if (ex > 0 && ex < 2 * BF.maxCut) h -= Math.min(ex, BF.maxCut) * Math.min(1, 2 - ex / BF.maxCut) * q[1];
    }
    // [ride test 29 Nov] a landmark's ground cut (Out West's tunnel bore: city.js addGroundCut)
    const gcs = this.heroes?.host?.groundCuts;
    if (gcs) for (const q of gcs) {
      if (x < q.x0 || x > q.x1 || z < q.z0 || z > q.z1) continue;
      const dx = q.bx - q.ax, dz = q.bz - q.az, t = Math.max(0, Math.min(1, ((x - q.ax) * dx + (z - q.az) * dz) / (dx * dx + dz * dz || 1)));
      const d = Math.hypot(q.ax + dx * t - x, q.az + dz * t - z);
      if (d < q.r + q.ease) h = Math.min(h, q.y + Math.max(0, d - q.r) * 1.5);
    }
    // (a bridge's ground cut beside a pool drawn on its outline: the bank still rises to the water's edge, so the water
    //  plane's rim never hangs over the cut — the deck stands well over the water anyway)
    if (rb && rb.s > -0.5 && rb.s < 2.5) h = Math.max(h, Math.min(rb.p.level + WATER_ABOVE + (rb.s - 1) * 0.45, rb.p.level + WATER_ABOVE + 0.2));
    return h;
  }
  /**
   * [maps port, 11 Dec] profile.blockFlat { reach, shelf, ease, fade, rise, maxCut, codes }: the city blocks' ground
   * levelled to their streets (_groundH), once the land cover is in — and again in the tiles already built (as _cutCanal).
   */
  _flattenBlocks() {
    const o = this.profile.blockFlat;
    if (!o || !this.city?.land || this._blockFlat) return;
    const STREETS = new Set(['primary', 'secondary', 'tertiary', 'residential']);
    this.streetCut = roadHash(this.G.edges.filter((e) => STREETS.has(e.kind)), this.wOf, 32, KERB);
    const r = 14;
    this._blockFlat = { reach: 50, shelf: 14, ease: .08, fade: 16, rise: .6, maxCut: 4, ...o, codes: new Set(o.codes || [0, 4, 6]),
      taps: [[0, 0], [r, 0], [-r, 0], [0, r], [0, -r]], cache: new Map() };
    this._gridHC?.clear();
    if (this._tjob?.t.groundRows) { this._tjob.t.groundRows = false; this._tjob = null; }
    for (const t of this.tiles.values()) {
      const m = t.groundMesh; if (!m || !t.gridH) continue;
      const P = m.geometry.attributes.position;
      for (let k = 0; k < P.count; k++) { const y = this._groundH(P.getX(k), P.getZ(k)); P.setY(k, y); t.gridH[k] = y; }
      P.needsUpdate = true; m.geometry.computeVertexNormals(); m.geometry.computeBoundingSphere();
      this.tileBatch?.update(m);
    }
  }
  /** The canal's built (the landmarks): cut the ground under it, and again in the tiles already built. */
  _cutCanal() {
    const cuts = (p) => !p.creek || p.cut;   // ([test ride 28 Nov] the creeks' cuts at their culverts too)
    if (!CANAL.samples.some(cuts)) return;
    this._canalCut = true;
    this._gridHC?.clear();   // ([test ride 28 Nov] the unbuilt tiles' grid heights, taken before the cut)
    // [review 27 Nov] a tile whose ground job is part-way through its grid (groundRows) started again: the rows it had
    // done were sampled uncut (CNY's green streaks in the canal). Nothing of its ground is in the scene before the
    // mesh, so dropping the job is enough; _stream starts it afresh (its roads, built, skipped)
    if (this._tjob?.t.groundRows) { this._tjob.t.groundRows = false; this._tjob = null; }
    for (const t of this.tiles.values()) {
      const m = t.groundMesh; if (!m || !t.gridH) continue;
      const near = CANAL.samples.some((p) => cuts(p) && p.x > t.i * TILE - 40 && p.x < (t.i + 1) * TILE + 40 && p.z > t.j * TILE - 40 && p.z < (t.j + 1) * TILE + 40);
      if (!near) continue;
      const P = m.geometry.attributes.position;
      for (let k = 0; k < P.count; k++) { const y = this._groundH(P.getX(k), P.getZ(k)); P.setY(k, y); t.gridH[k] = y; }
      P.needsUpdate = true; m.geometry.computeVertexNormals(); m.geometry.computeBoundingSphere();
      this.tileBatch?.update(m);   // ([perf wave B, #6] the batch's copy too)
    }
  }

  _updateCamera(riderPos, flat, fwd, dt) {
    if (this._shakeY) { this.camera.position.y -= this._shakeY; this._shakeY = 0; }   // (last frame's shake out first: the chase smooths from the true spot)
    const K = CAMERAS[this.camKey] || CHASE;
    const pos = _v.copy(riderPos).addScaledVector(flat, -K.back).addScaledVector(UP, K.up);
    const look = (this._look ||= new THREE.Vector3()).copy(riderPos).addScaledVector(fwd, K.ahead).addScaledVector(UP, K.lookUp);
    const g = this.heightAt(pos.x, pos.z);
    if (g != null && pos.y < g + K.ground) pos.y = g + K.ground;
    if (Math.abs(this.camera.fov - K.fov) > 0.01) { this.camera.fov = K.fov; this.camera.updateProjectionMatrix(); }
    if (!this._camInit) { this.camera.position.copy(pos); this.camTarget.copy(look); this._camInit = true; this._chaseOff = null; }
    else lockedChase(this, riderPos, pos, look, dt, K.back, (x, z) => { const h = this.heightAt(x, z); return h == null ? null : h + K.ground; });
    this.camera.lookAt(this.camTarget);
    if (this.cobbleShake) this._shake(riderPos, dt);
  }

  /** [5 Dec, Kerbrume] the shake: the surface under the rider (its way's sample), the speed, a few centimetres of jolt
   *  and a little roll at high frequency — rough pavé most, cobbles less, setts and brick a little. */
  _shake(riderPos, dt) {
    const prev = this._shakePos || (this._shakePos = riderPos.clone());
    const v = dt > 0 ? Math.min(25, Math.hypot(riderPos.x - prev.x, riderPos.z - prev.z) / dt) : 0;
    prev.copy(riderPos);
    const hit = this.city?.roadNear?.(riderPos.x, riderPos.z, 4);
    const surf = hit?.e?._surf?.[Math.round(hit.i ?? 0)];
    const amp = { pave: .055, sett: .03, brick: .02, paving: .008 }[surf] || 0;
    if (!amp || v < 1) return;
    const t = (this._shakeT = (this._shakeT || 0) + dt), k = amp * Math.min(1, v / 9);
    const n = Math.sin(t * 61.7) * .5 + Math.sin(t * 97.3 + 1.3) * .3 + Math.sin(t * 143.1 + 2.1) * .2;
    this._shakeY = n * k;
    this.camera.position.y += this._shakeY;
    this.camera.rotateZ((Math.sin(t * 53.1) * .6 + Math.sin(t * 89.9 + .7) * .4) * k * .35);
  }

  // ---------- streaming ----------
  _nodeWidths() {
    this.nodeWidth = new Map();
    for (const e of this.G.edges) for (const id of [e.from, e.to]) this.nodeWidth.set(id, Math.max(this.nodeWidth.get(id) || 0, this.wOf(e)));
    if (this.arms) this._planJunctions();
  }

  /** A point on edge e's drawn centre line at fractional sample f (graph/curves.js curvePoint; graph-life.js walks it). */
  _curvePoint(e, f) { return curvePoint(e, f); }

  /** The junctions' plan (graph/junction-plan.js): → this.jn (node id → { x, z, y, poly, corners, arms, J }), this.trim
   *  (edge id → [m cut at from, m cut at to]). [review 27 Nov] W14: a pure module now; re-run when the widths change. */
  _planJunctions() {
    const { jn, trim } = planJunctions(this.arms, { wOf: this.wOf, walkOf: this.walkOf, curbs: this.profile.junctionCurbs, joins: !!this.profile.twoArmJoins });
    this.jn = jn; this.trim = trim;
  }

  /** How far the tiles are built and the fog closes in, by quality (Low: phones). */
  _reach() {
    const low = this.qualityKey === 'low';
    const k = (this.gfx?.distance || 1) * ((this._govLevel || 0) >= HORIZON_LEVEL ? .85 : 1);   // (the governor's level 6+: a nearer horizon — after the resolution has gone down to 50 %)
    const lowReach = low || MOBILE;   // (phones and tablets: Light's reach at any quality — memory, user 23 Nov)
    this.nearM = (lowReach ? REACH_LOW.near : NEAR_M) * k; this.farM = (lowReach ? REACH_LOW.far : FAR_M) * k;
    if (this.scene?.fog) { this.scene.fog.near = lowReach ? 700 : 900; this.scene.fog.far = this.nearM + 200; }
    // [nyc-alive, item 13] a map's own haze (profile.haze { near, far }: NYC's soft morning — the skyline a pale backdrop
    // over the canopy, the park's far trees softened); never further than the tiles reach
    const hz = this.photo ? PHOTO_HAZE : this.profile.haze; if (hz && this.scene?.fog) { this.scene.fog.near = hz.near; this.scene.fog.far = Math.min(hz.far, this.nearM + 200); }
  }

  /**
   * The landmarks (the map's hero models: js/world/graph-heroes.js), then the city. [review 27 Nov] The landmarks are
   * optional: a 404 (now checked) or a failed build leaves a bare host (graph-heroes' stand-in for the city scene, with
   * no heroes in it) so the city still streams — before, the city and the bridges started only from the landmarks'
   * success, and a failure dropped every building while readiness() said ready. The failure shows in readiness().
   */
  _loadHeroes() {
    if (this._heroesState || !(this.json.heroes || this.json.cityData)) return;
    this._heroesState = 'loading';
    const build = (hj) => import('./graph-heroes.js').then(({ buildGraphHeroes }) => buildGraphHeroes(this, hj));
    const err3d = (what, err) => this.log('3d', `${what}: ${err.message} ${(err.stack || '').split('\n').slice(0, 4).join(' | ')}`, 'error');
    (this.json.heroes ? fetch(new URL(`../../${this.json.heroes}`, import.meta.url)).then((r) => { if (!r.ok) throw new Error(`${r.status} for ${this.json.heroes}`); return r.json(); }).then(build)
      : Promise.resolve(null))
      .then((h) => { this._heroesState = h ? 'ok' : 'none'; return h; }, (err) => { this._heroesState = 'failed'; err3d('PGH landmarks', err); return null; })
      .then((h) => h || (this.json.cityData && !this.disposed ? build({ heroes: [], buildings: [], landmarks: [] }) : null))
      .then((h) => {
        if (!h) return;
        if (this.disposed) { h.dispose(); return; }
        this.heroes = h; this.scene.add(h.group); h.setNight(this._nightV ?? (this.timeKey === 'night' ? 1 : 0));
        if (this.baked) receiveOnAdd(h.group, this.profile.lean?.smallThings !== false ? THIN_THINGS : null);   // ([review 27 Nov] the landmarks' and the city's meshes take the live shadows as they come)
        if (this.bridges?.glows) h.addGlows?.(this.bridges.glows, 'Bridge lamps');   // (the bridges in first)
        this._cutCanal(); this._loadCity();
      })
      .catch((err) => { if (this.json.cityData) this._cityState = 'failed'; err3d('PGH landmarks (bare host)', err); });
  }

  /** PGH's city (js/world/graph-city.js, tools/pgh_city.py): buildings, trees, furniture, the land cover and what each
   *  edge is made of. Once it's in, the edges take their widths and sidewalks and the tiles are rebuilt. */
  _loadCity() {
    if (!this.json.cityData || this._cityState || !this.heroes) return;
    this._cityState = 'loading';
    fetch(new URL(`../../${this.json.cityData}`, import.meta.url)).then((r) => { if (!r.ok) throw new Error(`${r.status} for ${this.json.cityData}`); return r.json(); })
      .then((cj) => import('./graph-city.js').then(({ GraphCity }) => {
        if (this.disposed) return;
        const c = new GraphCity(this, this.heroes, cj);
        this.city = c;
        if (this.gfx) c.setGfx(this.gfx);
        this._classify(c);
        this.cut = roadHash(this.G.edges, this.wOf, 32, this.profile.edgeFlush ? 0.05 : KERB, { abutments: !!this.profile.abutments });
        this._nodeWidths();
        return c.loadLand().then(() => {
          if (this.disposed) return;
          this._flattenBlocks();   // [maps port, 11 Dec] (profile.blockFlat: needs the land cover)
          // [business pass] the roadside businesses OpenStreetMap maps here (tools/fetch_commerce.py): gas stations, fast food,
          // strip malls — not on Light
          if (this.qualityKey !== 'low' && !this.profile.noCommerce) fetch(new URL(`../../routes/cities/${this.json.id}-commerce.json`, import.meta.url)).then((r) => (r.ok ? r.json() : null))
            .then((j) => { if (j && !this.disposed) this.commerce = new RoadsideCommerce(this, c, j); }).catch(() => {});
          // [evidence 27 Nov] the land beyond the ground (tools/far_terrain.py): the mesas and mountains the photos'
          // skylines are made of, 4–45 km off, one mesh (a map's profile asks for it: farTerrain)
          if (this.profile.farTerrain && !this.far) fetch(new URL(`../../routes/cities/${this.json.id}-far.json`, import.meta.url)).then((r) => (r.ok ? r.json() : null))
            .then((j) => { if (!j || this.disposed) return; this.far = new FarTerrain(j, this.proj, { desert: this.profile.ground === 'desert', farPlane: this.camera.far * .95, ...(this.profile.farTerrain?.visibilityM ? { visibilityM: this.profile.farTerrain.visibilityM } : {}) });   /* ([cdb polish 2] a map's own haze for it: profile.farTerrain { visibilityM }) */ this.scene.add(this.far.mesh); }).catch(() => {});
          const b = c.landBox, U = this.mats.ground.userData.land;
          if (U) { U.uLand.value = c.landTexture; U.uLandBox.value.set(b.x0, b.z0, b.x1, b.z1); U.uLandOn.value = 1; }
          // [vegetation] tufts on every lawn, yard and pasture near the rider (toolbox/landscape/ground-cover.js); not on Phone
          if (this.qualityKey !== 'low' && !this.groundCover) {
            const desert = this.profile.ground === 'desert';
            // [evidence 27 Nov] the desert's flats are bunchgrass between the sage (the photos), not bare sand: pinyon-juniper
            // benches thin, sage flats thick, the town's gravel lots sparse
            const GRASS = desert ? { 5: .1, 40: .22, 41: .42, 42: .05, 43: .2 } : { 1: 1, 8: .7, 11: .9 };   // LAND.grass, yards, pasture: how thick
            const PAVED = new Set(['plaza', 'sand', 'pool', 'fountain', 'walk', 'granite', 'green']);   // (dressed over the land grid's grass: no cover)
            const bare = (this.profile.bare || []).map((r) => r.map(([la, lo]) => this.proj.toLocal(la, lo)));   // [Long Valley visual pass] paved squares the land map calls yards (Kerbrume's Place du Marché): no grass
            const dressed = (x, z) => { if (this.pads.length && this._inPad(x, z)) return true; if (bare.length && bare.some((r) => inRing(r, x, z))) return true; if (c.host?.bareAt?.(x, z)) return true; const k = this.dressing?.kindAt?.(x, z); return !!k && PAVED.has(k); };   // (and the map's level pads: NYC's Bethesda Terrace)
            // (its own copy of the verge's material: no depth written — the tufts are sorted far to near instead, so the
            //  contact shading doesn't take a tuft's back card for a crease: ground-cover.js)
            const mat = grassMaterial(this.renderer, c.treeTime || { value: 0 }, this.qualityKey !== 'low'); mat.depthWrite = false; mat.side = THREE.FrontSide;
            // ([grass triangles, 8 Dec] ?look=photo: each tuft card drawn once, two-sided — the back face keeps the front's
            //  normal, as the duplicated faces had it (a flipped normal lit the backs as if facing down, 27 Nov): half the
            //  tufts' triangles, the same picture)
            if (this.photo) {
              mat.side = THREE.DoubleSide; const ob = mat.onBeforeCompile;
              mat.onBeforeCompile = (sh, r) => { ob?.(sh, r); sh.fragmentShader = sh.fragmentShader.replace(anchor('#include <normal_fragment_begin>'), '#include <normal_fragment_begin>\nnormal *= faceDirection;'); };
              const ck = mat.customProgramCacheKey?.bind(mat); mat.customProgramCacheKey = () => `${ck ? ck() : ''}-2s`;
            }
            // ([cdb polish, 11 Dec] the Breton kit, review item 31: no tufts against a house's walls or through a sidewalk)
            const bretT = this.profile.kit === 'breton', walkOf = this.walkOf?.bind(this);
            const offWalk = (x, z) => { if (c.host?.buildingNear?.(x, z, 1.2)) return true;   /* ([cdb polish 2] off the houses' aprons: graph-city t.aprons) */ const r = c.roadNear(x, z, 4); const wk = r && walkOf ? walkOf(r.e) : 0; return !!(r && wk && r.d < r.half + wk + .4); };
            this.groundCover = new GroundCover({ parent: this.scene, material: mat, geometry: this.photo ? tuftGeometry(true) : null, radius: GRASS_REACH[this.qualityKey] ?? GRASS_REACH.balanced, density: 3.2,
              fade: this.qualityKey === 'low' ? null : GRASS_FADE(GRASS_REACH[this.qualityKey] ?? GRASS_REACH.balanced),
              isGrass: desert ? ((o) => (x, z) => desertTuft(c, x, z, GRASS, o))({}) : (x, z) => { const g = GRASS[c.landAt(x, z)] || 0; return g && !c.onRoad(x, z, this.photo ? .85 : 1.2) && !c.waterNear(x, z) && !this.snowedAt(x, z) && !this.volcanicAt(x, z) && !this.desertAt(x, z, 0) && !dressed(x, z) && !(bretT && offWalk(x, z)) ? g : 0; },
              heightAt: (x, z) => this.surfaceH(x, z), tint: desert ? [1.45, 1.12, 1.05] : this.photo || this.profile.kit === 'breton' ? [.84, .88, .7] : null });   // ([cdb polish, 11 Dec] the Breton kit: the photo look's drier green, not neon)   // ([road edges] ?look=photo: the verge's tufts a deeper, drier green)
            // [fidelity 2, item 6] real blades on the lawns within BLADE_REACH (not the desert: its cover is bunchgrass and shrubs)
            if (!desert && BLADE_REACH[this.qualityKey]) {
              // (blade height by the land: a mown park or city lawn short, yards a little longer, pasture long — the Great Lawn
              //  had read as an unmown meadow, 6 Dec)
              const BLADE_H = this.photo ? { 1: 1.05, 8: .7, 11: 1.4 } : { 1: this.rural ? .8 : .5, 8: .65, 11: 1.15 }, bo = { d: 0, h: 1 };   // ([photo look] the reference's long, uncut grass)
              const bret = this.profile.kit === 'breton';   // ([cdb polish, 11 Dec] no lawn blades on the moor's heather)
              const isG = (x, z) => { const k = c.landAt(x, z), g = GRASS[k] || 0; if (!g || c.onRoad(x, z, this.photo ? .6 : .9) || c.waterNear(x, z) || this.snowedAt(x, z) || this.volcanicAt(x, z) || this.desertAt(x, z, 0) || dressed(x, z) || (bret && (this.moorAt(x, z) || c.host?.buildingNear?.(x, z, 1.2)))) return 0;   /* ([cdb polish 2] nor on the houses' aprons) */ bo.d = g; bo.h = BLADE_H[k] ?? 1; return bo; };
              // ([grass triangles, 8 Dec] ?look=photo: the mid-distance blades thinner and lighter — clumps of 3 blades, not 5,
              //  a little wider; the field thinned from 12 m and reaching 48 m, the tufts beyond)
              const bR = this.photo ? Math.min(48, BLADE_REACH[this.qualityKey]) : BLADE_REACH[this.qualityKey];
              this.bladeField = new GroundCover({ parent: this.scene, material: bladeMaterial(c.treeTime || { value: 0 }), geometry: bladeClumpGeometry(), farGeometry: this.photo ? bladeClumpGeometry(BLADES, 1, { every: 3, rings: 2, widen: 1.6 }) : bladeClumpGeometry(BLADES, 1, { every: 2, rings: 2, widen: 1.35 }), farFromM: BLADE_FAR_M, name: 'Grass blades',
                radius: bR, density: 12, depthSort: false, fade: this.photo ? { from: 32, thin: [12, bR] } : BLADE_FADE, isGrass: isG, heightAt: (x, z) => this.surfaceH(x, z) });
              this.bladeField.mesh.renderOrder = 0; if (this.bladeField.farMesh) this.bladeField.farMesh.renderOrder = 0;
              if (this.photo || this.profile.kit === 'breton') this.bladeField.mesh.material.color.set('#76984a');   // ([cdb polish] the Breton kit too)   // ([road edges] the blades too: less lime)
            }
            // [road edges, 8 Dec] ?look=photo (user: "stones … mostly vanish at riding distance"): real stones on the
            // shoulders near the rider, instanced like the tufts — a few on a main road's verge, more on a back lane's and a
            // mountain road's, now and then a big one — in the shoulder's band (0.1–1.6 m past the asphalt)
            if (this.photo && !desert) {
              const so = { d: 0, h: 1, w: 1, y: 0, tint: [0, 0, 0] }, rk = (x, z, k) => { const v = Math.sin(x * 12.9898 + z * 78.233 + k * 37.7) * 43758.5453; return v - Math.floor(v); };
              const isStone = (x, z) => {
                const r = c.roadNear(x, z, 1.6); if (!r || r.e._cf) return 0;
                const o = r.d - r.half; if (o < .08 || o > 1.6) return 0;
                so.y = r.y + ROAD_LIFT + (o < .2 ? -.01 - .25 * o : -.06 - (o - .2) * .6);   // (on the verge's own slope: tile-builder.js's shoulder, 0.2 m flat then down to -0.9 at 1.6 m)
                if (c.waterNear(x, z) || this.snowedAt(x, z) || this.volcanicAt(x, z) || dressed(x, z)) return 0;
                const mtn = r.y > 700, rough = mtn || !['primary', 'secondary'].includes(r.e.kind);
                so.d = (mtn ? .65 : rough ? .38 : .14) * (1 - .5 * Math.min(1, o / 1.6));
                // ([maps port] the big ones only on a country road's verge, and not as big: a park path's or a city street's
                //  edge keeps small stones — the half-metre slabs sat on NYC's and Schenley's path edges)
                const parky = r.e.kind === 'path' || this.profile.edgeFlush || this.profile.dressing === 'city';
                const big = !parky && rk(x, z, 1) > .92 ? 1.5 + rk(x, z, 2) * .9 : 1;
                if (parky && o < .35) return 0;
                so.h = big * (.7 + .5 * rk(x, z, 3)); so.w = big;
                const g = .2 + .14 * rk(x, z, 4), wm = (rk(x, z, 5) - .5) * .1; so.tint[0] = g * (1.04 + wm); so.tint[1] = g; so.tint[2] = g * (.88 - wm);   // (grey-brown, linear: lit by a strong sun)
                return so;
              };
              this.roadStones = new GroundCover({ parent: this.scene, material: stoneMaterial(), geometry: stoneGeometry(), radius: 75, density: 2.2, depthSort: false, fade: null, name: 'Road stones',
                isGrass: isStone, heightAt: (x, z) => Math.max(this.surfaceH(x, z), so.y) - .04 });   // (heightAt follows isGrass for the same spot: GroundCover._plant)
              this.roadStones.mesh.castShadow = true; this.roadStones.mesh.receiveShadow = true;
            }
            this._coverVisible();
          }
          for (const t of this.tiles.values()) if (t.built) this._release(t);
          this._cityState = 'ok';
          this.log('3d', `PGH city: ${Object.keys(cj.sectors.list).length} sectors, streamed`, 'debug');
        });
      }))
      .catch((err) => { this._cityState = 'failed'; this.log('3d', `PGH city: ${err.message} ${(err.stack || '').split('\n').slice(0, 3).join(' | ')}`, 'error'); });
  }

  /**
   * What each edge is (from the city data): a trail's width (a main trail 3.6 m, a park path 2.6 m), a riverwalk (a
   * paved walk along the water: 5.5 m of concrete or pavers), a street's sidewalks (in built-up places: 3.2 m on the
   * main streets among shops, 2.4 m elsewhere on them, 1.8 m on residential streets; none where OSM says none), and
   * its surface sample by sample (OSM's, plus the Pittsburgh map's rule: a residential street of 7 % or more,
   * 25 m or longer, among the houses, is red brick). Worked out once by tools/pgh_city.py; read from the index here.
   */
  _classify(c) {
    for (const e of this.G.edges) {
      const d = c.edgeData[e.id] || {}, info = c.edgeInfo(e);
      e._surf = new Array(e.n + 1);
      for (let i = 0; i <= e.n; i++) e._surf[i] = info.surf(i);
      // ([cdb polish, 11 Dec] profile.surfByName: a way's surface by name — Côte des Brumes' Jetée du Môle in setts, not an asphalt strip down the breakwater's paving)
      const sbn = this.profile.surfByName?.[e.name]; if (sbn) e._surf.fill(sbn);
      if (d.w) e._w = d.w;
      if (d.rw) e._rw = true;
      if (d.cf) e._cf = true;   // (an old-growth hero area's singletrack: tools/cny_forest.py — drawn narrow, on the area's own floor)
      if (d.walk > 0) e._walk = d.walk;
    }
    // the villages (SKAN: Skaneateles, Marcellus — user, 22 Nov: "full village"): a sidewalk along every street inside
    const V = this.heroes?.json?.villages;
    if (V?.length) {
      const C = V.map((v) => ({ ...this.proj.toLocal(v.center[0], v.center[1]), r: v.r }));
      for (const e of this.G.edges) {
        if (e._walk || !['primary', 'secondary', 'tertiary', 'residential'].includes(e.kind)) continue;
        const m = e.n >> 1, x = e.x[m], z = e.z[m];
        if (C.some((c) => Math.hypot(x - c.x, z - c.z) < c.r)) e._walk = e.kind === 'residential' ? 1.6 : 2.2;
      }
    }
  }

  /** PGH's bridge models (js/world/graph-bridges.js, tools/pgh_bridges.mjs): built once; the tiles they stand in are
   *  rebuilt without the world's plain piers (and a ridden roadway's parapets) where a model stands. */
  _loadBridges() {
    if (!this.json.bridges || this._bridgesState) return;
    this._bridgesState = 'loading';
    fetch(new URL(`../../${this.json.bridges}`, import.meta.url)).then((r) => { if (!r.ok) throw new Error(`${r.status} for ${this.json.bridges}`); return r.json(); })
      .then((bj) => import('./graph-bridges.js').then(({ buildGraphBridges }) => buildGraphBridges(this, bj)))
      .then((b) => {
        if (this.disposed) { b.dispose(); return; }
        this.bridges = b; this.bridgeMask = b.mask; this.scene.add(b.group); b.tick(this.camera.position, this.qualityKey === 'low' ? 3000 : 4500);
        this.heroes?.addGlows?.(b.glows, 'Bridge lamps');
        for (const t of this.tiles.values()) if (t.built) this._release(t);
        this._bridgesState = 'ok';
        this.log('3d', `PGH bridges: ${b.count} models`, 'debug');
      })
      .catch((err) => { this._bridgesState = 'failed'; this.log('3d', `PGH bridges: ${err.message} ${(err.stack || '').split('\n').slice(0, 3).join(' | ')}`, 'error'); });
  }

  _stream(cx, cz, budgetMs) {
    const t0 = performance.now();
    const NEAR = this.nearM || NEAR_M;
    // [review 27 Nov] the tiles wanted, nearest first, made again only when the camera has gone WANT_STEP from where
    // they were last sorted or the reach changed (it had made ~170 key strings, as many objects, a sort, a filter and
    // a map every frame); a tile's centre moves < WANT_STEP in the order, at 400 m tiles nothing a rider sees
    const W = this._want;
    if (!W || W.near !== NEAR || Math.abs(cx - W.x) > WANT_STEP || Math.abs(cz - W.z) > WANT_STEP) this._wantAt(cx, cz, NEAR);
    const want = this._want.list;
    // one tile at a time, as a job run in this frame's slice (a tile's roads, then its ground, banks and dressed
    // places), nearest first; it carries on next frame where it paused
    for (;;) {
      const left = budgetMs - (performance.now() - t0);
      if (left <= 0) break;
      if (!this._tjob) {
        let w = null;
        for (let k = 0; k < want.length; k++) if (this._todo(want[k])) { w = want[k]; break; }
        if (!w) break;
        this._tjob = { t: w, gen: this._tileWork(w) };
      }
      if (runSlice(this._tjob.gen, left).done) this._tjob = null; else break;
    }
    let q = 0; for (let k = 0; k < want.length; k++) if (this._todo(want[k])) q++;
    this._queued = q;
    // the ways' spill (_spillJob): only near the camera — within SPILL_IN of a tile's edge, dropped past SPILL_OUT
    // (it's a fine detail; built for every tile out to 2.3 km it was ~34 MB on High). [review 27 Nov] From the tiles
    // waiting for it (_spillWait), not a scan of every tile in the map (PGH: > 1000) every frame
    const SW = this._spillWait;
    while ((this._sjob || SW.size) && performance.now() - t0 < budgetMs) {
      if (!this._sjob) {
        let best = null, bd = SPILL_IN;
        for (const t of SW) if (t.groundMesh) { const d = Math.hypot(t.cx - cx, t.cz - cz) - TILE * .71; if (d < bd) { bd = d; best = t; } }
        if (!best) break;
        this._spillPending(best, false); this._sjob = { t: best, gen: this._spillJob(best) };
      }
      if (runSlice(this._sjob.gen, budgetMs - (performance.now() - t0)).done) this._sjob = null; else break;
    }
    if (this._frames % 30 === 15) for (const t of this._spilled) if (t !== this._sjob?.t && Math.hypot(t.cx - cx, t.cz - cz) - TILE * .71 > SPILL_OUT) {
      t.spillMesh.geometry.dispose(); t.spillMesh = null; this._spilled.delete(t); this._spillPending(t, true); this._spillDirty = true;
    }
    if (this._spillDirty && !this._sjob && this._frames % 20 === 0) this._mergeSpill();
    // release far tiles (a few a frame) — [review 27 Nov] of the built ones (_built), not every tile ever made
    if (this._frames % 30 === 0) for (const t of this._built) {
      if (t !== this._tjob?.t && Math.hypot(t.cx - cx, t.cz - cz) > (this.farM || FAR_M)) this._release(t);
    }
  }
  /** [review 27 Nov] The tiles within NEAR of (cx, cz), nearest first (made once a WANT_STEP: _stream), and the near
   *  ones the loading screen counts. */
  _wantAt(cx, cz, NEAR) {
    const ci = Math.floor(cx / TILE), cj = Math.floor(cz / TILE), r = Math.ceil(NEAR / TILE), W = this._want ||= { list: [], d: new Map() };
    W.x = cx; W.z = cz; W.near = NEAR; W.list.length = 0; W.d.clear();
    for (let i = ci - r; i <= ci + r; i++) for (let j = cj - r; j <= cj + r; j++) {
      const d = Math.hypot((i + 0.5) * TILE - cx, (j + 0.5) * TILE - cz);
      if (d > NEAR) continue;
      const key = `${i},${j}`;
      let t = this.tiles.get(key);
      if (!t) this.tiles.set(key, (t = { key, pieces: [], nodes: [], built: false, cx: (i + 0.5) * TILE, cz: (j + 0.5) * TILE, i, j }));
      W.list.push(t); W.d.set(t, d);
    }
    W.list.sort((a, b) => W.d.get(a) - W.d.get(b));
    this._nearTiles = W.list.filter((t) => W.d.get(t) < 700);
  }
  _todo(t) { return !t.built || (this.ground && !t.groundMesh); }
  /** A tile waiting for its spill (or not): the flag and the set _stream looks in. */
  _spillPending(t, on) { t.spillPending = on; if (on) this._spillWait.add(t); else this._spillWait.delete(t); }

  *_tileWork(t) {
    if (!t.built) yield* this._roadsJob(t);
    if (this.ground && !t.groundMesh) yield* this._groundJob(t);
  }

  _release(t) {
    if (this._tjob?.t === t) this._tjob = null;   // (a tile released while building: started again when it's wanted)
    if (this._sjob?.t === t) this._sjob = null;
    if (t.spillMesh) this._spillDirty = true;
    for (const m of [t.roadMesh, t.paintMesh, t.groundMesh, t.bankMesh, t.spillMesh, ...(t.extra || []), ...(t.extraRoad || [])]) if (m) { this.tileBatch?.remove(m); this.group.remove(m); m.geometry.dispose(); m.userData.onRelease?.(); }
    t.roadMesh = t.paintMesh = t.groundMesh = t.bankMesh = t.spillMesh = null; t.groundRows = false; t.extra = []; t.extraRoad = [];
    this._spillPending(t, false); this._spilled.delete(t); this._built.delete(t);
    t.built = false;
  }

  /** A way drawn smooth from sample a to b (graph/curves.js curve). */
  _curve(e, a, b) { return curve(e, a, b); }

}

// [review 27 Nov] W14: the tile jobs (roads, ground, spill, dressing, bank) live in graph/tile-builder.js
installTileJobs(GraphWorld);
export { bankProfile };

/** A material set two-sided (before its first compile). */
function twoSided(m) { m.side = THREE.DoubleSide; return m; }

/** A simple rider until the model loads. */
export function makeStandIn() {
  const group = new THREE.Group();
  const body = new THREE.Mesh(new THREE.BoxGeometry(0.4, 1.5, 1.6), litMaterial({ color: '#ff7a1a' }, 'paint'));
  body.position.y = 0.75;
  group.add(body);
  return {
    group,
    update(pos, fwd) { group.position.copy(pos); group.lookAt(_v.copy(pos).add(new THREE.Vector3(fwd.x, 0, fwd.z))); },
    dispose() { group.removeFromParent(); body.geometry.dispose(); body.material.dispose(); },   // [review 27 Nov]
  };
}


/** The shore lines (tools/pgh_shore.mjs → <id>-shore.json) in the local frame, and the nearest one to a spot. */
export function decodeShore(json, proj) {
  const kl = json.unit?.latlon ?? 1e-6, kt = json.unit?.top ?? 0.1, ks = json.unit?.side ?? 0.001;
  const und = (a, k) => { const o = new Float64Array(a.length); let acc = 0; for (let i = 0; i < a.length; i++) { acc += a[i]; o[i] = acc * k; } return o; };
  const lines = json.lines.map((l) => {
    const la = und(l.lat, kl), lo = und(l.lon, kl), top = und(l.top, kt), side = und(l.side, ks), n = la.length;
    const x = new Float64Array(n), z = new Float64Array(n), nx = new Float64Array(n), nz = new Float64Array(n), walled = new Uint8Array(n);
    for (let i = 0; i < n; i++) { const q = proj.toLocal(la[i], lo[i]); x[i] = q.x; z[i] = q.z; nx[i] = Math.cos(side[i]); nz[i] = Math.sin(side[i]); }
    for (const [a, b] of l.walled) for (let i = a; i <= b; i++) walled[i] = 1;
    return { n, x, z, nx, nz, top, walled, pool: l.pool ?? json.pool };
  });
  // NB: the builder's x/z come from the same projection (the graph's origin), so its sides hold here
  const C = 25, grid = new Map();
  lines.forEach((L, li) => { for (let i = 0; i + 1 < L.n; i++) { const k = cellKey(Math.floor((L.x[i] + L.x[i + 1]) / 2 / C), Math.floor((L.z[i] + L.z[i + 1]) / 2 / C)); (grid.get(k) || grid.set(k, []).get(k)).push(li, i); } });
  return {
    lines,
    /** { s (m: + land, − river), top, walled, d } of the nearest shore within 30 m, or null. */
    at(x, z) {
      const cx = Math.floor(x / C), cz = Math.floor(z / C);
      let best = null, bd = 30;
      for (let a = -2; a <= 2; a++) for (let b = -2; b <= 2; b++) {
        const arr = grid.get(cellKey(cx + a, cz + b));
        if (!arr) continue;
        for (let k = 0; k < arr.length; k += 2) {
          const L = lines[arr[k]], i = arr[k + 1];
          const ax = L.x[i], az = L.z[i], bx = L.x[i + 1], bz = L.z[i + 1], dx = bx - ax, dz = bz - az, l2 = dx * dx + dz * dz || 1;
          const t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / l2));
          const px = ax + dx * t, pz = az + dz * t, ex = x - px, ez = z - pz, d = Math.sqrt(ex * ex + ez * ez);
          if (d < bd) {
            bd = d;
            const nx = L.nx[i] * (1 - t) + L.nx[i + 1] * t, nz = L.nz[i] * (1 - t) + L.nz[i + 1] * t;
            best = { s: (x - px) * nx + (z - pz) * nz, top: L.top[i] * (1 - t) + L.top[i + 1] * t, walled: L.walled[i] && L.walled[i + 1], d, pool: L.pool };
          }
        }
      }
      return best;
    },
  };
}

/** The dressed places (tools/pgh_dressing.mjs → <id>-dressing.json) in the local frame, by tile: areas triangulated, lines,
 *  trees. An area goes to every tile its box touches (each tile draws its own copy of it, clipped by nothing: a big
 *  lawn is drawn once, in the tile of its centre). */
export function decodeDressing(json, proj, tile) {
  const P = (p) => { const q = proj.toLocal(p[0], p[1]); return [q.x, q.z]; };
  const put = (map, x, z, item) => { const k = `${Math.floor(x / tile)},${Math.floor(z / tile)}`; (map.get(k) || map.set(k, []).get(k)).push(item); };
  const ORDER = ['park', 'wood', 'scrub', 'lawn', 'fairway', 'green', 'sand', 'garden', 'plaza', 'pool', 'fountain'];
  const areas = new Map(), lines = new Map(), trees = new Map();
  for (const a of [...json.areas].sort((p, q) => ORDER.indexOf(p.kind) - ORDER.indexOf(q.kind))) {
    let pts = a.pts.map(P);
    if (pts.length > 1 && Math.hypot(pts[0][0] - pts[pts.length - 1][0], pts[0][1] - pts[pts.length - 1][1]) < 0.01) pts = pts.slice(0, -1);
    if (pts.length < 3) continue;
    const contour = pts.map(([x, z]) => new THREE.Vector2(x, z));
    const tris = THREE.ShapeUtils.triangulateShape(contour, []).map((t3) => t3.map((k) => pts[k]));
    const area2 = pts.reduce((s2, p, i) => { const q = pts[(i + 1) % pts.length]; return s2 + p[0] * q[1] - q[0] * p[1]; }, 0);
    const cx = pts.reduce((s2, p) => s2 + p[0], 0) / pts.length, cz = pts.reduce((s2, p) => s2 + p[1], 0) / pts.length;
    put(areas, cx, cz, { kind: a.kind, name: a.name, pts: [...pts, pts[0]], tris, centre: [cx, cz], wind: area2 > 0 ? 1 : -1 });
  }
  for (const l of json.lines) { const pts = l.pts.map(P), m = pts[Math.floor(pts.length / 2)]; put(lines, m[0], m[1], { ...l, pts }); }
  for (const p of json.trees) { const [x, z] = P(p); put(trees, x, z, [x, z]); }
  // the dressed places' extent (their 'park' areas): the bank's plain grass gives way to the dressing there
  const parks = json.areas.filter((a) => a.kind === 'park').map((a) => a.pts.map(P));
  const inside = (x, z) => parks.some((pts) => inPairs(pts, x, z));
  // [fidelity 2] what's dressed at a point (the topmost area's kind, or null): the ground cover keeps off the plazas,
  // sand, pools and walks the dressing paves over grass (the land grid calls Bethesda Terrace lawn). Each area is
  // indexed in every tile its box touches, unlike `areas` (drawn once, in its centre's tile).
  const hit = new Map();
  json.areas.forEach((a, n) => {
    if (a.kind === 'park') return;
    const pts = a.pts.map(P); let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
    for (const [x, z] of pts) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z); }
    const item = { kind: a.kind, pts, rank: ORDER.indexOf(a.kind), box: [x0, x1, z0, z1] };
    for (let i = Math.floor(x0 / tile); i <= Math.floor(x1 / tile); i++) for (let j = Math.floor(z0 / tile); j <= Math.floor(z1 / tile); j++) { const k = `${i},${j}`; (hit.get(k) || hit.set(k, []).get(k)).push(item); }
  });
  const kindAt = (x, z) => {
    const list = hit.get(`${Math.floor(x / tile)},${Math.floor(z / tile)}`); if (!list) return null;
    let best = null;
    for (const it of list) { const b = it.box; if (x < b[0] || x > b[1] || z < b[2] || z > b[3] || (best && it.rank <= best.rank) || !inPairs(it.pts, x, z)) continue; best = it; }
    return best ? best.kind : null;
  };
  return { areas, lines, trees, inside, kindAt };
}
