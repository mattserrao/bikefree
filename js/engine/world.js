// A route in the new engine. It is the route's own world (js/world/world.js: the ride, the camera, the houses, walls, bridges,
// signs, segments and finish, all where they were) with the land, the road, everything that grows, the sea, the sky, the
// light, the crowd and the picture drawn by js/engine instead.
import * as THREE from '../../vendor/three.js';
import { SunLight } from '../../vendor/addons/lights/SunLight.js';
import { World } from '../world/world.js';
import { CloudSea } from '../world/toolbox/effects/cloud-sea.js';
import { FarTerrain } from '../world/toolbox/landscape/far-terrain.js';
import { RIDER_RIM } from '../world/rider.js';
import { riderPose } from '../world/pose.js';
import { G, SUN, flecks, lit } from './lit.js';
import { makeTextures } from './textures.js';
import { makeSky, lightSky, amber } from './sky.js';
import { RideLight } from './ride-light.js';
import { LandWindow, laidFaces } from './land.js';
import { cloudMap } from './cloud-map.js';
import { ShaderGate, buildAhead } from '../world/toolbox/core/shader-gate.js';
import { drawOrder } from './order.js';
import { Thinner } from './thin.js';
import { steadySunShadow, lessShade } from './sun-shadow.js';
import { makeGround, makeRoad, groundUniforms, TINT } from './ground.js';
import { vineUniforms } from './vine-terraces.js';
import { makeOcean } from './ocean.js';
import { Picture } from './post.js';
import { planBraids } from '../world/toolbox/landscape/braid-plan.js';
import { looksFor, groundFor, underFor } from './place.js';
import { ENGINE_ROUTES } from './routes.js';
import { adopt } from './adopt.js';
import { MOBILE } from '../world/graph/device.js';
import { avenueShade } from './avenue-shade.js';
import { nearOnly } from './split.js';
import { makeUnder, pavedFor } from './under.js';
import { makeMore } from './land-kinds.js';
import { under as beside, townStretches, kerbStretches } from './shoulder.js';
import { routeRace } from './route-race.js';
import { EngineTrees } from './trees.js';
import { Props } from './props.js';
import { Beasts } from './beasts.js';
import { fogSky, bankAt } from './fog-sky.js';
import { SaltPan } from './salt-pan.js';
import { Moon } from './moon.js';
import { rowsIn, rowAt } from './row-fields.js';
import { makeWallFalls } from './wall-falls.js';
import { CloudShreds } from './cloud-shreds.js';
import { SummitCloud } from './summit-cloud.js';
import { LeafGust } from './leaf-gust.js';
import { SummitLight } from './summit-light.js';
import { CloudVeil } from './cloud-veil.js';
import { boreLight } from './bore-light.js';
import * as stormDeck from './storm-deck.js';

/** dens: plants and people; far: the shadows' reach (m); every: the far shadows drawn every so many frames; reach: how far off a street's small things stand, of High's; px: pixels at 100 % at the most (else tiers.js). */
export const LEVEL = { low: { samples: 0, shadow: 1024, dens: .3, far: 120, every: 4, reach: MOBILE ? .8 : 1, ...(MOBILE ? { px: .9e6 } : {}) }, balanced: { samples: 4, shadow: 2048, dens: .7, far: 140, every: 4, reach: .8, px: 1.6e6 }, high: { samples: 4, shadow: 3072, dens: 1, far: 210, every: 2, reach: 1 } };
/** What a computer still too slow gives up, a step at a time (_ease): the costliest first. Each step holds what the ones before it did. */
const EASE = [{}, { every: 4, far: .62, shadow: 2048 }, { every: 6, far: .5, shadow: 1536, reach: .62, dens: .7 }, { every: 6, far: .45, shadow: 1024, reach: .5, dens: .35, noAO: true }];
/** The classic parts the engine draws itself (a mesh or a group whose name starts so is not shown). */
const REPLACED = /^(Sky dome|Ground( |$)|Ground cover|Far terrain|Trees|Forest|Verge cards|Verge$|Meadow tufts|Scrub|Crags|Race day|Sea$|Lake mist|Weather|Clouds?\b|Peak clouds|Grass|Tufts|Route mesh|Road stub|Drifting|Sun beams|Mist|Dust|Contact shadow|Canopy|Leaf|Surf|Coast rocks|Sea stacks)/i;
const _sky = new THREE.Color(), _glow = new THREE.Color(), _c3 = new THREE.Color();
const drop = ['effects', 'grade', 'rocks', 'scrub', 'raceDay', 'farLand', 'coastRocks', 'shaderWarm', 'snowfield', 'look'];

function trimmed(route) {
  const s = route.scene, lean = { ...s, engine2: { trees: (t) => new EngineTrees(t, { dens: 1, swap: own.swap, topM: own.treeTopM, tops: own.treeTops, as: ENGINE_ROUTES[route.id]?.trees, cardsM: own.cardsM, one: own.oneShape, near: own.treesNear }) }, realHorizon: false, lighting: { ...(s.lighting || {}), baked: false, tune: undefined }, weather: { presets: ['clear'], labels: { clear: 'Clear' } } }; if (Array.isArray(lean.place)) lean.place = lean.place.filter((q) => q.asset !== 'sn_flagm');   // (the Isle of Man's emblem: small, it reads as something else — visual review, 21 Dec)
  const own = ENGINE_ROUTES[route.id] || {}; if (own.trees && lean.suite) lean.suite = { ...lean.suite, trees: { ...lean.suite.trees, ...own.trees } }; if (own.stubM && lean.roadStub) lean.roadStub = { ...lean.roadStub, lengthM: own.stubM, path: undefined }; if (own.falls && lean.place) lean.place = lean.place.filter((q) => !/^(il_(skogafoss|dynjandi)|te_falls)$/.test(q.asset)); if (own.noPlace && lean.place) lean.place = lean.place.filter((q) => !own.noPlace(q));
  for (const k of ['oldTown', 'homes']) if (lean[k]) lean[k] = { ...lean[k], wear: (lean[k].wear ?? .2) * .4, weeds: false };   // (mixed for a flatter light)
  for (const k of drop) if (!own.keep?.includes(k)) delete lean[k];  if (lean.braids) lean.braidSheet = false;      // (the ground draws them: braid.js)     // ([tokyo treatment] keep: what a route's own scene says of these stands: "coastRocks": false, an inland city without sea rocks)
  // the park's 1930s walls with their openings are Glacier's: elsewhere a parapet runs unbroken
  if (route.id !== 'goingtothesun' && lean.mountainRoad?.guardwalls) lean.mountainRoad = { ...lean.mountainRoad, guardwalls: [].concat(lean.mountainRoad.guardwalls).map((g) => (g.style ? g : { segmentM: 2.6, openingM: .015, ...g })) };
  if (own.bore && lean.mountainRoad?.tunnels) lean.mountainRoad = { ...lean.mountainRoad, tunnels: lean.mountainRoad.tunnels.map((t) => (t.hewn ? { ...t, hewn: { ...(typeof t.hewn === 'object' ? t.hewn : {}), groundBack: true } } : t)) };
  return Object.create(route, { scene: { value: lean, writable: true, enumerable: true, configurable: true } });
}

/** [central park, second round, 24 Dec 2026] A route's own lakes (routes.js `lake.glitter`): the sun's broken path towards the rider and scattered sparks wherever a breeze ruffles the water. */
function sparkle(m, k) {
  const at = 'color += vec3(1., .93, .78) * sun * (.15 + gust * .45);'; if (!m.fragmentShader?.includes(at)) return;
  m.fragmentShader = m.fragmentShader.replace(at, `${at}
        { vec3 L = normalize(uSunDir); vec2 c = p / (.55 + dist * .010); vec2 i = floor(c), f = fract(c) - .5; vec3 h3 = fract(vec3(i.xyx) * .1031); h3 += dot(h3, h3.yzx + 33.33); float h = fract((h3.x + h3.y) * h3.z), tw = pow(max(0., sin(uTime * (1.6 + 2.6 * h) + h * 40.)), 12.);
          float way = pow(max(dot(normalize(vec2(-V.x, -V.z)), normalize(L.xz)), 0.), 7.), dot0 = smoothstep(.34, .12, length(f * vec2(1., 1.6))); color += vec3(1., .90, .70) * dot0 * tw * step(.52, h) * (way * 1.5 + .16 * gust) * ${(+k).toFixed(2)} * smoothstep(900., 200., dist); }`); m.needsUpdate = true;
}

export class EngineWorld extends World {
  /** The files a scenery needs that it does not name itself (js/app/route-ahead.js fetches them early). */
  static filesFor(scene, id) { const l = looksFor(scene, ENGINE_ROUTES[id] || {}); return [`js/engine/skies/${l.own.sky}.webp`, ...(scene.trimSheet || scene.buildingKit ? ['textures/ktx2/os-trim-albedo.ktx2', 'textures/ktx2/os-trim-nra.ktx2'] : [])]; }
  constructor(container, route, opts = {}) {
    super(container, trimmed(route), opts);
    this.full = route.scene; this.rid = route.id; this.own = ENGINE_ROUTES[route.id] || {}; this.engine = true; flecks.k = this.own.flecks || 0; this.t = 0; this.steps2 = { land: 0, sky: 0, dress: 0 };
    const R = this.renderer, L = LEVEL[this.qualityKey]; R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap; this.scene.fog = null;
    this.sun.castShadow = false; this.sun.intensity = 0; this.hemi.intensity = 0; this.scene.remove(this.sky, this.sun, this.sun.target, this.hemi);
    this.camera.near = .35; this.camera.far = 45000; this.camera.updateProjectionMatrix();
    this.looks = looksFor(this.full, this.own); const g = this.place = groundFor(this.full, this.own); if (this.full.rowFields?.length) g.rows = rowsIn(this.full.rowFields, this.proj); if (this.full.braids?.length) { g.braids = planBraids(this.full.braids, (la, lo) => this.proj.toLocal(la, lo)); g.braids.colors = this.full.braids[0].colors; } this.U = { ...groundUniforms(g), ...vineUniforms(this.full.vineTerraces, this.proj) }; this.U3 = { ...this.U };
    this.pic = new Picture(R, { samples: L.samples }); this.tex = makeTextures(R, 1024, { kind: g.rockTex, layers: 10, later: true }); G.uAlb.value = this.tex.alb; G.uNrm.value = this.tex.nrm; G.uNoise.value = this.tex.noise;
    this.sun2 = new SunLight(0xffffff, 1); this.sun2.castShadow = true; const sh = this.sun2.shadow; sh.mapSize.set(L.shadow, L.shadow); sh.camera.far = L.far; sh.every = L.every; sh.bias = -.0004; sh.normalBias = .06; sh.radius = 1.6; this.scene.add(this.sun2);
    G.uClouds.value = new THREE.DataTexture(new Uint8Array(4), 1, 1); G.uClouds.value.needsUpdate = true;
    const ask = new URLSearchParams(globalThis.location?.search || '').get('look'); this._setLook(this.looks[ask] ? ask : 'own'); this.skyMesh = makeSky(R, this.own.deck ? stormDeck : null, this.own.earth); if (this.own.fogSky) fogSky(this.skyMesh, this.own.fogSky); this.scene.add(this.skyMesh.mesh); this._light();
    steadySunShadow(R, this.sun2, () => G.uCam.value, () => this._cd); this.gate = new ShaderGate(R, this.scene, { target: () => this.pic.main || null, before: () => { this._hide(); this._streetLamps(); adopt(this); this.thin.scan(); avenueShade(this, (this.view || this.camera).position); drawOrder(this.scene); } }); this.thin = new Thinner(this.scene, { atLeast: this.own.pieces }); this.picReady = this.pic.ahead();
    this.ready2 = this._buildEngine().catch((err) => { this.failed2 = err.message; this.log('3d', `Engine: ${err.message}`, 'error'); console.error(err); });
  }
  _setLook(key) { const l = this.look2 = this.looks[key]; this.lookKey2 = this.timeKey = key; if (this.own.deck) stormDeck.setDeck(key === 'own' ? l.deck : this.own.deck.looks?.[key]); const el = (l.sun[0] * Math.PI) / 180, az = (l.sun[1] * Math.PI) / 180; SUN.set(Math.sin(az) * Math.cos(el), Math.sin(el), -Math.cos(az) * Math.cos(el)); this.sunDir = SUN.clone();
    G.uSkyTurn.value = -Math.atan2(SUN.z, SUN.x) / (Math.PI * 2); G.uVeg.value.fromArray(l.veg); G.uNight.value = l.night || 0; this._aur = l.aurora || [1, 0]; if (!l.aurora) G.uAurora.value.set(1, 0); G.uDusk.value = l.dusk || 0; amber.k = l.amber || 0; G.uShade.value = l.shade ?? .6; G.uLook.value.set(l.clean, l.wet, l.haze, l.storm); if (this.U?.uMirror) this.U.uMirror.value = l.mirror || 0; if (this.pic) { const U = this.pic.m.final.uniforms; U.uSat.value = l.sat; U.uCon.value = l.con; U.uLo.value.fromArray(l.lo); U.uHi.value.fromArray(l.hi); U.uExp.value = l.exp; U.uAuto.value = .66; U.uKey.value = l.key; } }
  /** The sun kept off the mountains: when most of the road would lie in their shade, the look's sun is turned (and lifted a little) until it reaches it. */
  _clearSun(l) {
    if (l.cleared || l.night || l.dusk || !this.terrain?.heightAt) return; l.cleared = true; const R = this.route, end = R.turnS || R.dist.at(-1), P = []; for (let k = 0; k < 70; k++) { const q = this.at(end * (k + .5) / 70, 0); P.push([q.x, q.y + 2, q.z, q.f.x, q.f.z]); }
    const h = (x, z) => this.terrain.heightAt(x, z), score = (el, az) => { const e = Math.tan(el * Math.PI / 180), a = az * Math.PI / 180, x = Math.sin(a), z = -Math.cos(a); let n = 0; for (const [px, py, pz, fx, fz] of P) { let dark = 0; for (let t = 60; t < 5200; t *= 1.24) if (h(px + x * t, pz + z * t) > py + t * e) { dark = 1; break; } n += dark || .18 * Math.max(0, fx * x + fz * z - .8) * 5; } return n / P.length; };
    const [e0, a0] = l.sun; let best = null; for (const de of l.sun[0] < 13 ? [0, 3] : [0, 7, 13]) for (const da of [0, 20, -20, 40, -40, 65, -65, 95, -95]) { const s = score(e0 + de, a0 + da) + Math.abs(da) * .0016 + de * .007; if (!best || s < best[0]) best = [s, e0 + de, a0 + da]; } l.sun = [best[1], best[2]]; this.sunNote = [e0, a0, ...best];
  }
  _sunLight() { this.sun2.color.copy(G.uSunCol.value); this.sun2.position.copy(SUN); RIDER_RIM.value.setRGB(...G.uSunCol.value.toArray().map((v) => v * .05)); }
  _light() { const ride = this.lookKey2 === 'own' && this.rideL?.ready; if (ride) this.rideL.sky(); else lightSky(); this.skyMesh.sunset(!!ride); this._sunLight(); const old = this.env2, au = G.uAurora.value.toArray(); if (this._aur) G.uAurora.value.fromArray(this._aur); this.env2 = this.skyMesh.environment(!!ride); G.uAurora.value.fromArray(au); this.scene.add(this.skyMesh.mesh); this.scene.environment = this.env2.texture; this.scene.environmentIntensity = this.look2.fill ?? 1.3; this._lightOld(); old?.dispose(); }
  /** The classic pieces with shaders of their own (cloud sea, petals), lit as this sky lights a cloud. */
  _lightOld() { const S = G.uSunCol.value, A = G.uSkyAmb.value, U = this.cloudSea?.uniforms, P = this.terrain?.petals?.uniforms, Q = this.terrain?.leafStorm?.uniforms; if (Q) Q.uLight.value = S.g * .20 + A.g; if (U) { U.uLit.value.copy(S).multiplyScalar(.23).add(A); U.uShade.value.copy(A).multiplyScalar(.85); U.uShade.value.r += S.r * .035; U.uShade.value.g += S.g * .035; U.uShade.value.b += S.b * .035; U.uRim.value.copy(S).multiplyScalar(.12); U.uHaze.value.copy(A).multiplyScalar(1.25); U.uVis.value = 38000; } if (P) P.uLight.value = S.g * .16 + A.g; for (const q of this.terrain?.lineside || []) q.light?.(S, A); }
  async _clouds(name) { const t = await cloudMap(this.renderer, new URL(`./skies/${name}.webp`, import.meta.url)); if (this.disposed) { t.dispose(); return; } G.uClouds.value?.dispose(); G.uClouds.value = t; }
  async _buildEngine() {
    const S = this.full, r = this.route, sea = S.sea || S.terrain === 'real-coast' ? .05 : -1e4, clouds = this._clouds(this.look2.sky), farAsked = S.farLand?.file ? fetch(new URL(`../../${S.farLand.file}`, import.meta.url)).then((q) => (q.ok ? q.json() : null)).catch(() => null) : null; clouds.catch(() => {}); await this.terrain.ready; if (this.disposed) return; this._clearSun(this.look2); this._setLook(this.lookKey2); await Promise.all([clouds, this.tex.ready]); if (this.disposed) return; this._light(); if (this.own.rideLight) { this.rideL = new RideLight(this, this.own.rideLight); await this.rideL.prepare(); if (this.disposed) return; } this.steps2.sky = 1;
    const F = this.terrain.footprintPlan?.buildings || [], P0 = (S.place || []).filter((q) => q.asset && (q.lat != null || (q.atM != null && Math.abs(q.lateralM ?? 0) > 9))).map((q) => { if (q.lat != null) { const v = this.proj.toLocal(q.lat, q.lon); return { x: v.x, z: v.z, r: 9 }; } const v = this.at(q.atM, (q.side === 'left' ? -1 : 1) * q.lateralM); return { x: v.x, z: v.z, r: 7 }; }), F1 = [...F, ...P0], houses = new Float32Array(F1.length * 3); F1.forEach((b, i) => houses.set([b.x, b.z, b.r || 8], i * 3));
    const farLand = await farAsked, scene = JSON.parse(JSON.stringify({ ...S, terrainGrid: undefined, places: undefined, city: undefined })); scene.terrainGrid = { ...S.terrainGrid }; scene.places = S.places ? { ...S.places, buildings: undefined } : undefined; if (!this.full.places?.landcover) delete scene.places;
    this.land = new LandWindow(this.renderer, { scene, route: { dist: r.dist, ele: r.ele, lat: r.lat, lon: r.lon, turnS: r.turnS, turnIdx: r.turnIdx, closed: r.closed, retrace: r.retrace, total: r.total }, origin: [this.proj.lat0, this.proj.lon0], houses, faces: laidFaces(this.terrain), sun: SUN.toArray(), sea, farLand, fallow: this.own.fallow, opts: { snow: this.place.snow[0], wear: this.place.wear, rough: this.place.rough, ledge: this.place.ledge, ledgeM: this.place.ledgeM, tea: this.place.kind?.tea, farWoods: !!this.place.crowns, clear0: 13, clear1: this.place.clearM || 40, seat: !!this.own.seat, on: this.own.roadPast && this.terrain.roadOn ? Float64Array.from(this.terrain.roadOn.flatMap((q) => [q.x, q.y, q.z])) : null, towns: kerbStretches(S) } }, (e) => { this.log('3d', `Land: ${e}`, 'error'); console.warn('land:', e); });

    this.terrain.drawnLand = this.land;   // (whoever stands beside the road asks it for the ground as it is drawn: street-people.js, tokyo-street.js settle)
    // (no reeds of the park's ponds on the drive)
    for (const q of this.terrain.streetKit?.items || []) if (q.asset === 'reeds' && this.index.nearest(q.x, q.z, 14)?.d < 8.5) q.hidden = true;
    // far trees were stood on the map's own height until the fine land came
    this.land.onTile = (x, z, n) => { for (const m of this.terrain._te?.cards?.values() || []) { const b = m.geometry.boundingBox, A = m.geometry.attributes.aP; if (!A || b.max.x < x || b.min.x > x + n || b.max.z < z || b.min.z > z + n) continue; const P = A.array; for (let i = 0; i < P.length; i += 4) if (P[i] >= x && P[i] < x + n && P[i + 2] >= z && P[i + 2] < z + n) P[i + 1] = this.land.linAt(P[i], P[i + 2]); A.needsUpdate = true; } };
    if (this.own.bore) { const B = this.own.bore, v = (s) => { const q = this.at(s, 0); return { value: new THREE.Vector3(q.x, q.y, q.z) }; }; this.U.uBoreA = v(B.fromM); this.U.uBoreB = v(B.toM); } this.scene.add(this.ground2 = makeGround(this.U)); this.road2 = makeRoad(this.route, this.index, S, this.U, this.own.softVerge ? { ...this._roadStyle(), softVerge: this.own.softVerge } : this._roadStyle()); this.scene.add(this.road2); if (S.road?.oneFromM) this._countryRoad(S); this._roadPast(S); if (this.terrain.landscape.hasOcean) { this.ocean = makeOcean(this.renderer, this.own.deck ? { ...this.own.sea, deck: stormDeck } : this.own.sea); this.ocean.mesh.name = 'Engine sea'; this.scene.add(this.ocean.mesh); }
    this.U._sea = this.terrain.landscape.hasOcean ? .05 : -1e4; { const L = this.terrain.landscape; this.land.verge = (d, x, z) => beside(d); const town = this._town = new Set(); for (const [a0, a1] of townStretches(S)) for (let s = a0; s <= a1; s += 6) { const q = this.at(s, 0); for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) town.add(`${Math.floor(q.x / 9) + a},${Math.floor(q.z / 9) + b}`); } const pipe = new Set(); for (const t of S.mountainRoad?.tunnels || []) for (let s = t.fromM; s <= t.toM; s += 6) { const q = this.at(s, 0); for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) pipe.add(`${Math.floor(q.x / 9) + a},${Math.floor(q.z / 9) + b}`); } this.land.pipe = (x, z) => pipe.has(`${Math.floor(x / 9)},${Math.floor(z / 9)}`); const kerbs = new Set(); for (const [a0, a1] of kerbStretches(S)) for (let s = a0; s <= a1; s += 6) { const q = this.at(s, 0); for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) kerbs.add(`${Math.floor(q.x / 9) + a},${Math.floor(q.z / 9) + b}`); } this.land.kerb = (x, z) => kerbs.has(`${Math.floor(x / 9)},${Math.floor(z / 9)}`); if (this.own.road?.mossy) for (const b of S.bridges || []) for (let s = b.fromM - 2; s <= b.toM + 2; s += 3) { const q = this.at(s, 0); for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) town.add(`${Math.floor(q.x / 9) + i},${Math.floor(q.z / 9) + j}`); } this.land.town = (x, z) => town.has(`${Math.floor(x / 9)},${Math.floor(z / 9)}`); this.land.paved = pavedFor(this.terrain); if (this.own.tarPads && L.padTopAt) { const P = this.land.paved; this.land.paved = (x, z) => P(x, z) || L.padTopAt(x, z) != null; } if (this.place.rows) { const P = this.land.paved0 = this.land.paved, R = this.place.rows; this.land.paved = (x, z) => !!rowAt(R, x, z) || P(x, z); } if (this.own.gravelPads) { const P = this.land.paved, L = this.terrain.landscape; this.land.paved = (x, z) => L.padTopAt?.(x, z) != null || P(x, z); } if (this.place.braids) { const P = this.land.paved, B = this.place.braids; this.land.paved = (x, z) => B.at(x, z) > .5 || P(x, z); if (this.own.gravelPads) { const Q = this.land.paved, pads = new Set(), key = (x, z) => `${Math.round(x / 1.5)},${Math.round(z / 1.5)}`; for (const l of this.full.lookouts || []) for (let a = l.atM - l.lengthM / 2 - .5; a <= l.atM + l.lengthM / 2 + .5; a += 1) for (let d = 3; d <= 4 + l.widthM; d += 1) { const q = this.at(Math.max(0, a), l.side === 'inland' ? -d : d); pads.add(key(q.x, q.z)); } this.land.paved = (x, z) => pads.has(key(x, z)) || Q(x, z); }      /* (the lay-bys, laid along the road's own bend) */ } }
    if (this.own.saltPan) { this.salt = new SaltPan(this, this.own.saltPan); this.scene.add(this.salt.group); const was = this.land.paved; this.land.paved = (x, z) => this.salt.past(x, z) > -60 || was(x, z); const cv = this.land.coverAt.bind(this.land); this.land.coverAt = (x, z, o) => { const r = cv(x, z, o), k = r || o; if (k[3] > .8 && this.salt.past(x, z) > -3950) k[3] = .3; return r; }; }      // (nothing grows on the salt; the bare plain before it is no town, whatever the satellite took it for)
    if (this.own.moon) { this.moon = new Moon(this, this.own.moon); this.scene.add(this.moon.mesh); }
    this.under = makeUnder(this.land, this._noise(), this.U, underFor(S, this.own), this.place); this.under.density(LEVEL[this.qualityKey].dens); this.scene.add(this.under.group); if (this.own.towers || this.own.ice || this.own.falls || this.own.steam) this.scene.add(makeMore(this, this.U, TINT));
    if (this.own.wallFalls) { const m = this.wallFalls = makeWallFalls(S.mountainRoad?.waterfalls, (x, z) => this.terrain.heightAt(x, z), (la, lo) => this.proj.toLocal(la, lo), this.own.wallFalls); if (m) this.scene.add(m); }      // [milford] (wall-falls.js; the older ribbons are hidden in _hide)
    this.race2 = routeRace(this, S); if (this.race2) { this.race2.group.name = 'Engine race day'; this.race2.share(LEVEL[this.qualityKey].dens); this.scene.add(this.race2.group); if (this.race2.close) this.scene.add(this.race2.close.group); }
    await this._dressRoute?.(); if (S.cloudSea) { let F2 = null; try { F2 = farLand && new FarTerrain(farLand, this.proj, { nearM: 8000, compress: false }); } catch { /* without the far land's heights the cloud keeps its full depth */ } const q = this.at((r.turnS || r.dist.at(-1)) / 2, 0); this.cloudSea = new CloudSea(S.cloudSea, q, S.cloudSea.nearGround ? (x, z) => { const h = this.terrain.landscape.heightAt(x, z); return Number.isFinite(h) ? h : F2 ? F2.heightAt(x, z) : NaN; } : F2 ? (x, z) => F2.heightAt(x, z) : null, this.qualityKey); this.scene.add(this.cloudSea.mesh); F2?.dispose?.(); }
    if (S.summitCloud) { this.summitCloud = new SummitCloud(S.summitCloud, this.proj.toLocal(S.summitCloud.lat, S.summitCloud.lon), this.qualityKey === 'low'); this.scene.add(this.summitCloud.mesh); }
    if (S.cloudShreds) { this.shreds = new CloudShreds(S.cloudShreds, (s) => this.at(s, 0), this.qualityKey === 'low'); this.scene.add(this.shreds.mesh); }
    if (S.leafGust && this.qualityKey !== 'low') { this.gust = new LeafGust(S.leafGust); this.scene.add(this.gust.mesh); } if (S.cloudVeil) { this.veil = new CloudVeil(S.cloudVeil, (la, lo) => this.proj.toLocal(la, lo)); this.scene.add(this.veil.mesh); }      // [castillo treatment]
    if (S.summitLight) this.summit = new SummitLight(S.summitLight);      // [chalten treatment]
    this.beasts = new Beasts(this); this.props = new Props(this); this.scene.add(this.props.group);
    this._lightOld(); this.steps2.dress = 1;
  }
  /** The light that changes along the ride (routes.js rideLook: [{ fromM, toM, look }]): a clear day that ends in gold on the flooded salt. Eased in steps, a new light every few hundred metres. */
  _rideLook() {
    if (this.look2?.aurora) { const v = G.uAurora.value, j = (this._aurN = Math.abs((this.s || 0) - (this._aurS ?? -1e9)) > 40 || this.frozen ? 30 : (this._aurN || 0) - 1) > 0 ? 1 : .025; this._aurS = this.s || 0; v.x += (this._aur[0] - v.x) * j; v.y += (this._aur[1] - v.y) * j; }   // (the northern lights grow and calm without a step)
    if (this.rideL) { this.rideL.frame(); return; } const R = this.own.rideLook; if (!R || !this.looks || this.lookKey2 !== 'own') return; const base = this._own0 ||= { ...this.looks.own }, s = this.s || 0, K = R.map((q) => { const k = Math.max(0, Math.min(1, (s - q.fromM) / Math.max(1, q.toM - q.fromM))); return Math.round(k * k * (3 - 2 * k) * 14) / 14; }), key = K.join(); if (key === (this._rk ?? R.map(() => 0).join())) return; this._rk = key;
    const mixed = (a, b, k) => (typeof b === 'number' ? (a ?? 0) + (b - (a ?? 0)) * k : Array.isArray(b) ? b.map((v, i) => mixed(a?.[i], v, k)) : k > .5 ? b : a); let l = { ...base }; R.forEach((q, i) => { if (K[i] > 0) for (const f in q.look) l[f] = mixed(l[f], q.look[f], K[i]); }); l.cleared = true; const sky = this.look2.sky !== l.sky; this.looks.own = l;
    this._relook = (this._relook || Promise.resolve()).then(async () => { if (this.disposed || this.lookKey2 !== 'own') return; this._setLook('own'); if (sky) await this._clouds(l.sky); if (this.disposed) return; this._light(); this.land?.setSun(SUN.toArray()); });
  }
  /** Mist: a layer on the valley floors by morning, and the banks a route's weather has on some stretches. */
  _mist(p, dt) {
    const L = this.land, W = this.full.weather?.mist, l = this.look2; if (!(this._mt > 0)) { this._mt = 1; let lo = 1e9; for (let r = 300; r < 1700; r += 200) for (let a = 0; a < 12; a++) { const x = p.x + Math.cos(a * .5236 + r) * r, z = p.z + Math.sin(a * .5236 + r) * r; if (L.has(x, z)) lo = Math.min(lo, L.linAt(x, z)); } this._floor = lo < 1e8 ? lo : p.y - 200; }
    this._mt -= dt; const s = this.s, bank = W && s > W.fromM ? Math.min(1, (s - W.fromM) / (W.rampM || 1200)) * (W.toM && s > W.toM ? Math.max(0, 1 - (s - W.toM) / (W.fadeM || 1200)) : 1) * W.amount * (this.own.fogSky ? bankAt(s, this.own.fogSky) : 1) : 0, V = G.uMist.value, k = this._mv && !this.frozen ? Math.min(1, dt * .25) : 1, deep = Math.max(0, Math.min(1, (p.y - this._floor - 25) / 120)); this._mv = 1;
    V.x += (bank * (l.night ? .3 : 1) * .0021 - V.x) * k; V.y += ((l.mist ?? 0) * deep * .0011 - V.y) * k; V.z += (this._floor + 12 - V.z) * k; V.w = l.mistH ?? 34;
  }
  /** The noise the shaders read, for the planting: (u, v, out) → four channels 0–1. */
  _noise() { const px = this.tex.noisePx, N = Math.round(Math.sqrt(px.length / 4)); return (u, v, o) => { const x = (((u % 1) + 1) % 1) * N - .5, y = (((v % 1) + 1) % 1) * N - .5, i = Math.floor(x), j = Math.floor(y), a = x - i, b = y - j, I = (i + N) % N, J = (j + N) % N, I1 = (I + 1) % N, J1 = (J + 1) % N; for (let c = 0; c < 4; c++) o[c] = ((px[(J * N + I) * 4 + c] * (1 - a) + px[(J * N + I1) * 4 + c] * a) * (1 - b) + (px[(J1 * N + I) * 4 + c] * (1 - a) + px[(J1 * N + I1) * 4 + c] * a) * b) / 255; return o; }; }
  /** [chapmans treatment, 24 Dec 2026] scene road.oneFromM: a road that is one surface from kerb to kerb only from that metre on; before it, the country road with its own edges and dashes. */
  _countryRoad(S) {
    const F = S.road.oneFromM, own = this._roadStyle(), { kerb, line, ...plain } = own, soft = this.own.softVerge ? { softVerge: this.own.softVerge } : {}, k = own.skip; this.scene.remove(this.road2); this.road2.traverse((o) => o.geometry?.dispose());
    this.road2 = makeRoad(this.route, this.index, S, this.U, { ...own, ...soft, skip: (s) => s < F || !!k?.(s) }); this.road2.add(...makeRoad(this.route, this.index, { ...S, road: { ...S.road, one: 0 } }, this.U, { ...plain, ...soft, skip: (s) => s >= F || !!k?.(s) }).children); for (const o of [...this.road2.children]) if (!o.geometry.index?.count) { this.road2.remove(o); o.geometry.dispose(); } this.scene.add(this.road2);
  }
  /** [denali treatment, 24 Dec 2026] The way on past the end in the ridden road's own surface (routes.js roadPast; the way itself: toolbox/roadside/road-on.js). */
  _roadPast(S) { const P = this.own.roadPast && this.terrain.roadOn; if (!P) return; let s = this.route.turnS || this.route.dist.at(-1); const dist = P.map((q, i) => (s += i ? Math.hypot(q.x - P[i - 1].x, q.z - P[i - 1].z) : 0)); const o = this._roadStyle(); this.roadPast2 = makeRoad({ dist, ele: P.map((q) => q.y) }, { xs: P.map((q) => q.x), zs: P.map((q) => q.z) }, S, this.U, { ...o, hard: () => false, softVerge: this.own.softVerge }); this.roadPast2.name = 'Engine road past the end'; this.scene.add(this.roadPast2); }
  _roadStyle() { const c = (this.full.region || '').split(',').pop().trim(), yellow = /USA|United States|california|sierra-nevada|glacier-alpine|Canada|Colombia|Peru|Bolivia|Chile|Argentina|Norway/.test(c), towns = (this.full.paving || []).filter((p) => (p.reachM || 0) >= 9 && p.town !== false); const T = townStretches({ ...this.full, paving: (this.full.paving || []).filter((q) => q.mesh !== false) }), K = kerbStretches(this.full); const Lb = this.terrain.landscape, Bz = this.full.bridges || []; return { hard: (s) => { if (T.some(([a, b]) => s >= a && s <= b) || Bz.some((b) => s >= b.fromM && s <= b.toM) || (this.own.bore && s > this.own.bore.fromM - 3 && s < this.own.bore.toM + 3)) return true; if (!Lb.bridgeAt) return false; const q = this.at(s, 0); return !!Lb.bridgeAt(q.x, q.z, 1); }, town: (s) => K.some(([a, b]) => s >= a && s <= b), centre: yellow ? '#c98f1c' : '#a8a69c', dash: /USA|United States|california|sierra-nevada|glacier-alpine/.test(c) ? null : [3, 9], double: /USA|United States|california|sierra-nevada|glacier-alpine/.test(c), edges: (s) => (towns.some((p) => s >= p.fromM && s <= p.toM) ? .9 : 0), ...(this.own.road || {}), ...(this.own.road?.grassy && this.terrain.andenes ? { softSide: (s, sd) => (this.full.andenes?.zones || []).some(([a, b]) => s >= a && s <= b) && !Bz.some((b) => s >= b.fromM && s <= b.toM) && [-4, 0, 4].every((d) => this.terrain.andenes.topAt(s + d, Math.sign(sd) * 4.4) == null) } : {}), ...(this.own.bore ? { bore: [this.own.bore.fromM, this.own.bore.toM] } : {}), ...(this.full.road?.one && (this.terrain.avenue?.side || this.terrain.avenue?.skin) ? { kerb: (s, sd) => (this.terrain.avenue.side || this.terrain.avenue.skin).kerbAt(s, sd < 0 ? -1 : 1), line: (s) => (this.terrain.avenue.side || this.terrain.avenue.skin).lineAt(s) } : {}), ...(this.full.glasshouses?.some((g) => g.look === 'winter' && g.pathM) ? { skip: (s) => this.full.glasshouses.some((g) => g.pathM && s > g.pathM[0] + .4 && s < g.pathM[1] - .4) } : {}) }; }

  // ---------- the look, as the pause menu's time of day ----------
  weatherOptions() { return []; }
  setWeather() {}
  timeOptions() { return Object.entries(this.looks || {}).map(([key, l]) => ({ key, label: l.label })); }
  setTimeOfDay(key) { if (!this.engine) { this._time = {}; this.timeKey = 'midday'; this.sunDir ||= SUN.clone(); this._skyBase ||= { top: new THREE.Color(), horizon: new THREE.Color(), sun: new THREE.Color() }; this._weatherLight ||= null; return; } if (key === 'auto' || !key) key = 'own'; if (!this.looks[key] || key === (this._wantLook ?? this.lookKey2)) return; this._wantLook = key; this._relook = (this._relook || Promise.resolve()).then(async () => { if (this.disposed) return; this._clearSun(this.looks[key]); this._setLook(key); await this._clouds(this.look2.sky); if (this.disposed) return; this._light(); this.land?.setSun(SUN.toArray()); }); }
  _applyLight() {}
  _placeShadows() {}
  setQuality(key) { super.setQuality(key); if (!this.engine) return; this.renderer.shadowMap.enabled = true; this.eased = 0; this._slow = 0; const L = LEVEL[this.qualityKey]; if (this.pic.samples !== L.samples) { this.pic.samples = L.samples; this.pic.free(); } this._easeTo(0, true); }
  /** Balanced has a cap of its own on its pixels at 100 % (tiers.js gives it High's on a laptop's screen). */
  _pixelRatio(scale = this.governor?.scale ?? 1) { const pr = super._pixelRatio(scale), px = LEVEL[this.qualityKey]?.px, C = this.renderer?.domElement?.parentElement; if (!px || !C?.clientWidth) return pr; const own = Math.sqrt(px / (C.clientWidth * Math.max(1, C.clientHeight))) * scale; return scale > 1 ? pr : Math.min(pr, own); }

  /** A computer still too slow at a lower resolution gives up detail, one step at a time, the costliest first: how often and how far the far shadows are drawn, then how far off a street's
   *  small things and people stand, then plants and the hollows' shade. The ladder's last two rungs (render-core.js, where the resolution goes no lower) ask for the second and third. */
  _ease(dt) { const G2 = this.governor; if (!G2?.enabled || this.forcedEase === false || !(G2.avg > 0)) return; const n = this.eased || 0, slow = G2.scale <= (n ? .72 : .82) && G2.avg > G2.budget * 1.25; this._slow = slow ? (this._slow || 0) + dt : 0; if (this._slow < 5 || n > 2) return; this._slow = 0; this._easeTo(n + 1); }
  _govLevel(level) { if (this.engine && this.forcedEase !== false && level > 5) this._easeTo(level - 4); }
  _easeTo(n, again = false) {
    if (!again && n <= (this.eased || 0)) return; const was = this.eased || 0; this.eased = Math.min(EASE.length - 1, n); const L = LEVEL[this.qualityKey], E = EASE[this.eased], S = this.sun2.shadow, size = Math.min(L.shadow, E.shadow || 1e9);
    S.every = Math.max(L.every, E.every || 0); S.camera.far = Math.round(L.far * (E.far || 1)); if (S.mapSize.x !== size) { S.mapSize.set(size, size); S.map?.dispose(); S.map = null; }
    this.under?.density(L.dens * (E.dens || 1)); this.race2?.share(L.dens * (E.dens || 1)); this.pic.noAO = !!E.noAO; this._reach(L.reach * (E.reach || 1)); if (this.eased > was) this.log('3d', `Scenery detail eased (step ${this.eased}) to keep the ride smooth`);
  }
  /** The riders close by are left out of the far shadow map (sun-shadow.js). Well inside a glasshouse after sunset the city's own shadows fall on its roof: only the riders' are drawn there. */
  _underRoof() {
    const s = this.s || 0, under = !!this.look2.dusk && !this.view && (this.full.glasshouses || []).some((g) => g.pathM && s > g.pathM[0] + 45 && s < g.pathM[1] - 60), S = this.sun2.shadow, riders = this.scene.children.filter((o) => /^(rider|pacer|ghost|Race rider)/i.test(o.name) || o === this.rider.group);
    S.near = riders; S.only = under ? riders : null;
  }
  /** How far off a street's small things stand (1: as High has them). */
  _reach(k) { this._reachK = k; const T = this.terrain; for (const kit of [T?.streetKit, T?.trafficKit, T?.movers?.kit]) if (kit && (kit.reachK ?? 1) !== k) kit.setReach?.(k); }

  /** A city after dark: its lamps' and shop fronts' light (toolbox/city/street-light.js) on the engine's own road, ground, plants and people too; by day it is put out. */
  _streetLamps() {
    const L = this.terrain.streetLight; if (!L || !this.terrain._streetLit) return; this._slK ??= L.u.uSlK.value; const live = this.terrain.duskU, lamps = live ? Math.max(this.look2.storm > .6 ? .5 : 0, this.look2.lamps ?? (this.look2.dusk || this.look2.night ? 1 : .1)) : 0; if (live) { this.terrain.setDusk(lamps); if (this.terrain.flypast) { const d = this.look2.dusk || 0, A = G.uSkyAmb.value, S = G.uSunCol.value; this.terrain.flypast.light(_sky.copy(A).multiplyScalar(3.2), _glow.setRGB(.62, .34, .22).multiplyScalar(d).add(_c3.copy(S).multiplyScalar(.2 * (1 - d)))); } } L.u.uSlK.value = this._slK * (live ? .04 + .96 * lamps ** 1.4 : this.look2.dusk || this.look2.night ? this.look2.lamps ?? 1 : .12);
    if (!this._lampsOn && this.road2) { this._lampsOn = true; const mats = new Set(); this.road2?.traverse((o) => { if (o.material?.isMeshStandardMaterial) mats.add(o.material); }); for (const m of mats) L.surface(m, this.terrain.uniforms.bfWet, { damp: !!this.full.road?.one }); this.scene.traverse((o) => { if (/^Engine (ground|land)/i.test(o.name)) L.light(o, { k: .8, up: .12 }); }); L.light(this.rider.group, { k: .8, up: .05, wrap: .2 }); }
    const TL = this.terrain.duskU && this.full.cityBlocks?.treeLight, tg = TL && this.terrain._te?.group; if (tg) L.light(tg, { k: TL, up: .045, wrap: .22, under: 1 });      // (a live evening: the avenues' crowns take the lamps' light from below)
    for (const o of [this.race2?.group, this.race2?.close?.group, this.under?.group, this.props?.group, this.company?.group]) if (o) L.light(o, { k: .7, up: .14, wrap: .1 });
    for (const q of this.raceRiders?.pool || []) if (!q.lamps) { q.lamps = true; L.light(q.model.group, { k: .8, up: .05, wrap: .2 }); }      // (the riders round you stand in the same light as you: they were black against the market)
  }
  // ---------- the frame ----------
  _hide() { const walk = (o, d) => { for (const c of o.children) { if (REPLACED.test(c.name || '') && !c.name.startsWith('Engine')) { c.visible = false; c.userData.replaced = true; } else if (d < 3 && c.children.length) walk(c, d + 1); } }; walk(this.scene, 0); if (this.wallFalls) this.scene.traverse((o) => { if (/^Waterfalls( wet rock)?$/.test(o.name)) { o.visible = false; o.userData.replaced = true; } }); for (const o of [this.road, this.shoulder, ENGINE_ROUTES[this.route?.id]?.roadOn ? null : this.roadOn, this.sky, this.farLand?.mesh]) if (o) o.visible = false; for (const m of this.terrain.lakeMeshes || []) if (m.name !== 'Lake') m.visible = false; else if (this.own.lake && m.material.uniforms?.bfWater && !m.userData.own) { const L = this.own.lake, u = m.material.uniforms; m.userData.own = true; u.bfWater.value.set(L.water).multiplyScalar(L.gain ?? 1); u.bfShallow.value.set(L.shallow).multiplyScalar(L.gain ?? 1); u.bfMirror.value = L.mirror ?? 1; if (L.trees) u.bfTrees.value.set(L.trees).multiplyScalar(L.gain ?? 1); if (L.glitter) sparkle(m.material, L.glitter); } }
  _draw() {
    if (!this.engine) return; if (!this.pic.w) this._size(); this.gate.frame(this.camera, !this.land?.settled); if (!this.land) return; const c = this.view || this.camera, dt = Math.min(.1, (performance.now() - (this._lastDraw || performance.now())) / 1000); this._lastDraw = performance.now(); this.t += this.frozen ? 0 : dt; c.updateMatrixWorld(); const p = c.position, d = this._cd ||= new THREE.Vector3(); c.getWorldDirection(d);
    if (this.terrain.streetLight?.src && this._lampsOn) { const A = this.terrain.avenue; this.terrain.streetLight.follow(p, d, dt, (e, q) => { for (const t of [.35, .6, .82]) { const r = A.road(e.x + (q.x - e.x) * t, e.z + (q.z - e.z) * t); if (!r || Math.abs(r.lat) > 17) return false; } return true; }); }
    this.land.update(p.x, p.z, dt, this._preload || !this.land.settled ? 8 : 1, (m) => { const R = this.route, end = R.dist.at(-1), s = (this.s || 0) + m; return s < end || R.closed ? this.at(R.closed ? s % end : s, 0) : null; }); if (dt > 0 && !this.frozen && !this._preload) this._ease(dt); this._dn = (this._dn || 0) + 1; if (this._dn % (this._arriving ? 5 : 15) === 1) { this._underRoof(); this._hide(); this._streetLamps(); adopt(this); avenueShade(this, p); this._reach(this._reachK ?? LEVEL[this.qualityKey].reach); }
    if (!this.land.ready || !this.steps2.dress || !this._shadersIn()) return; if (!this.land.settled) { this.land.settled = true; this.pic.adapt = 1; } else this.pic.adapt = this._arriving ? 1 : .05;
    const f = Math.hypot(d.x, d.z) || 1; G.uCam.value.copy(p); G.uTime.value = this.t; G.uCentre.value.set(p.x + (d.x / f) * 11, p.z + (d.z / f) * 11); G.uRider.value.copy(this.rider.group.position); if (this.look2.night) { const q = this.at(this.s || 0, 0).f, n = Math.hypot(q.x, q.z) || 1; G.uLamp.value.set(q.x / n, q.z / n, 3.4, 0); } else G.uLamp.value.z = 0; this._rideLook(); this._mist(p, dt); this.shreds?.tick(this.s || 0); this.gust?.tick(this.s || 0); this.veil?.tick(this.s || 0); this.summit?.tick(this.lookKey2 === 'own' ? this.s || 0 : 1e9, this.scene); this.summitCloud?.tick(this.s || 0); if (this.own.bore) boreLight(this, G); if (this.under) { const f2 = Math.hypot(d.x, d.z) || 1, tan = Math.tan((c.fov * Math.PI) / 360) * c.aspect; this.race2?.update(p, d, tan * 1.15); if (this.road2) nearOnly(this.road2.children, p, 2300); this.under.update(p.x + (d.x / f2) * 11, p.z + (d.z / f2) * 11, p, d, tan * 1.15); this.props?.update(p, d, tan * 1.15, LEVEL[this.qualityKey].dens); this.beasts?.update(p); } this._tickRoute?.(c, d, dt); if (this.ocean && this.own.seaToM) this.ocean.mesh.visible = (this.s || 0) < this.own.seaToM;   // (seaToM: beyond this metre no sea is in sight, and none is drawn)
    this.ocean?.update(this.t + 200); const te = this.terrain._te; if (te?.frame) { te.land = this.land; te.frame(c, d, this._preload || this._drawn2 < 3 ? 40 : 2); }
    this.ground2?.userData.look(c); this.ocean?.mesh.userData.look?.(c); this.thin.update(c, this.sun2.shadow.camera.far); if (this.own.shade && (this._shadeN = (this._shadeN || 0) + 1) % 45 === 1) lessShade(this.sun2.shadow, this.scene, this.own.shade);
    this._size(); this.moon?.frame(); this.salt?.frame(c); this.pic.render(this.scene, c, this.t); this._drewOnce = true; this.steps2.land = 1; this._drawn2 = (this._drawn2 || 0) + 1;
  }
  _size() { const w = this.container.clientWidth || 1, h = this.container.clientHeight || 1, pr = this.renderer.getPixelRatio(); this.pic.setSize(w * pr, h * pr); }
  /** Before the first picture: every shader it needs built (js/world/toolbox/core/shader-gate.js), with the route's own models among them. Half a minute at the most. */
  _shadersIn() { if (this.land.settled) return true; this._sh0 ||= performance.now(); return performance.now() - this._sh0 > 30000 || (this.gate.idle && this.picReady.ready && (this.failed2 || super.readiness().steps.every((s) => s.done || !/^(scenery|streets|riders)$/.test(s.key)))); }
  readiness() { const r = super.readiness(); if (!this.engine) return r; const add = (key, label, p) => ({ key, label, p, done: p >= 1 }), steps = [...r.steps.filter((s) => s.key !== 'light' && s.key !== 'ground'), add('land', 'Shaping the land', this.steps2.land ? 1 : Math.min(.95, this.land?.progress || 0)), add('shaders', 'Shaders', this.land?.settled ? 1 : this.gate ? Math.min(.9, this.gate.idle ? .9 : .3) : 0), add('light', 'Light', this.steps2.sky)]; return { ready: steps.every((s) => s.done), failed: r.failed || !!this.failed2, progress: steps.reduce((a, s) => a + s.p, 0) / steps.length, steps }; }
  /** The land round a metre of the route the rider will jump to, worked out ahead. */
  prefetch(s) { if (!this.land?.settled) return; const q = this.at(s, 0); this.land.prefetch(q.x, q.z); }
  get arrived() { return !this.engine || (super.arrived && !this.land?.leap && (this.land?.ring ?? 9) >= 3 && this.gate.idle && this.gate.wait.size === 0); }
  /** A place on the road: d metres right of the middle at s. */
  at(s, d) { const q = riderPose(this.route, this.index, s, 0, { uturns: false }), f = q.flat; return { x: q.pos.x - f.z * d, y: q.pos.y, z: q.pos.z + f.x * d, a: Math.atan2(f.x, f.z), grade: 0, curve: 0, f }; }
  dispose() { this.engine = false; this.disposed = true; this.gate?.dispose(); this.thin?.dispose(); this.land?.dispose(); this.ocean?.dispose(); this.skyMesh?.dispose(); this.tex?.dispose(); this.env2?.dispose(); this.pic?.dispose(); this.sun2?.dispose(); this.under?.dispose(); this.props?.dispose(); this.beasts?.dispose(); this.race2?.dispose(); this.salt?.dispose(); this.moon?.dispose(); this._disposeRoute?.(); G.uClouds.value?.dispose(); G.uClouds.value = null; G.uSkyTurn.value = 0; G.uShade.value = 0; G.uNight.value = 0; G.uAurora.value.set(1, 0); G.uMist.value.set(0, 0, 0, 34); G.uLamp.value.z = 0; G.uSea.value = 0; super.dispose(); }
}
