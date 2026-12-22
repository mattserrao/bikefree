// A route in the new engine. It is the route's own world (js/world/world.js: the ride, the camera, the houses, walls, bridges,
// signs, segments and finish, all where they were) with the land, the road, everything that grows, the sea, the sky, the
// light, the crowd and the picture drawn by js/engine instead.
import * as THREE from '../../vendor/three.js';
import { SunLight } from '../../vendor/addons/lights/SunLight.js';
import { World } from '../world/world.js';
import { RIDER_RIM } from '../world/rider.js';
import { riderPose } from '../world/pose.js';
import { G, SUN, lit } from './lit.js';
import { makeTextures } from './textures.js';
import { makeSky, lightSky } from './sky.js';
import { LandWindow } from './land.js';
import { grey } from './grey.js';
import { makeGround, makeRoad, groundUniforms } from './ground.js';
import { makeOcean } from './ocean.js';
import { Picture } from './post.js';
import { looksFor, groundFor, underFor } from './place.js';
import { ENGINE_ROUTES } from './routes.js';
import { adopt } from './adopt.js';
import { nearOnly } from './split.js';
import { makeUnder } from './under.js';
import { under as beside, kerb, townStretches } from './shoulder.js';
import { routeRace } from './route-race.js';
import { EngineTrees } from './trees.js';

export const LEVEL = { low: { samples: 0, shadow: 1024, dens: .3, far: 120 }, balanced: { samples: 4, shadow: 2048, dens: .7, far: 170 }, high: { samples: 4, shadow: 3072, dens: 1, far: 210 } };
/** The classic parts the engine draws itself (a mesh or a group whose name starts so is not shown). */
const REPLACED = /^(Sky dome|Ground( |$)|Ground cover|Far terrain|Trees|Forest|Verge cards|Verge$|Meadow tufts|Scrub|Crags|Race day|Sea$|Lake mist|Weather|Clouds?\b|Peak clouds|Grass|Tufts|Route mesh|Road stub|Drifting|Sun beams|Mist|Dust|Contact shadow|Canopy|Leaf|Surf|Company|Coast rocks|Sea stacks)/i;
const drop = ['effects', 'grade', 'rocks', 'scrub', 'raceDay', 'farLand', 'cloudSea', 'coastRocks', 'petals', 'company', 'shaderWarm', 'snowfield', 'look'];

function trimmed(route) {
  const s = route.scene, lean = { ...s, engine2: { trees: (t) => new EngineTrees(t, { dens: 1 }) }, realHorizon: false, lighting: { ...(s.lighting || {}), baked: false, tune: undefined }, weather: { presets: ['clear'], labels: { clear: 'Clear' } } }; if (Array.isArray(lean.place)) lean.place = lean.place.filter((q) => q.asset !== 'sn_flagm');   // (the Isle of Man's emblem: small, it reads as something else — visual review, 21 Dec)
  for (const k of drop) delete lean[k];
  return Object.create(route, { scene: { value: lean, writable: true, enumerable: true, configurable: true } });
}

export class EngineWorld extends World {
  constructor(container, route, opts = {}) {
    super(container, trimmed(route), opts);
    this.full = route.scene; this.rid = route.id; this.own = ENGINE_ROUTES[route.id] || {}; this.engine = true; this.t = 0; this.steps2 = { land: 0, sky: 0, dress: 0 };
    const R = this.renderer, L = LEVEL[this.qualityKey]; R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap; this.scene.fog = null;
    this.sun.castShadow = false; this.sun.intensity = 0; this.hemi.intensity = 0; this.scene.remove(this.sky, this.sun, this.sun.target, this.hemi);
    this.camera.near = .35; this.camera.far = 45000; this.camera.updateProjectionMatrix();
    this.looks = looksFor(this.full, this.own); const g = this.place = groundFor(this.full, this.own); this.U = groundUniforms(g); this.U3 = { ...this.U };
    this.pic = new Picture(R, { samples: L.samples }); this.tex = makeTextures(R, 1024, { kind: g.rockTex, layers: 10 }); G.uAlb.value = this.tex.alb; G.uNrm.value = this.tex.nrm; G.uNoise.value = this.tex.noise;
    this.sun2 = new SunLight(0xffffff, 1); this.sun2.castShadow = true; const sh = this.sun2.shadow; sh.mapSize.set(L.shadow, L.shadow); sh.camera.far = L.far; sh.bias = -.0004; sh.normalBias = .06; sh.radius = 1.6; this.scene.add(this.sun2);
    G.uClouds.value = new THREE.DataTexture(new Uint8Array(4), 1, 1); G.uClouds.value.needsUpdate = true;
    const ask = new URLSearchParams(globalThis.location?.search || '').get('look'); this._setLook(this.looks[ask] ? ask : 'own'); this.skyMesh = makeSky(R); this.scene.add(this.skyMesh.mesh); this._light();
    this.ready2 = this._buildEngine().catch((err) => { this.failed2 = err.message; this.log('3d', `Engine: ${err.message}`, 'error'); console.error(err); });
  }
  _setLook(key) { const l = this.look2 = this.looks[key]; this.lookKey2 = this.timeKey = key; const el = (l.sun[0] * Math.PI) / 180, az = (l.sun[1] * Math.PI) / 180; SUN.set(Math.sin(az) * Math.cos(el), Math.sin(el), -Math.cos(az) * Math.cos(el)); this.sunDir = SUN.clone();
    G.uSkyTurn.value = -Math.atan2(SUN.z, SUN.x) / (Math.PI * 2); G.uVeg.value.fromArray(l.veg); G.uNight.value = l.night || 0; G.uShade.value = l.shade ?? .6; G.uLook.value.set(l.clean, l.wet, l.haze, l.storm); if (this.pic) { const U = this.pic.m.final.uniforms; U.uSat.value = l.sat; U.uCon.value = l.con; U.uLo.value.fromArray(l.lo); U.uHi.value.fromArray(l.hi); U.uExp.value = l.exp; U.uAuto.value = .66; U.uKey.value = l.key; } }
  /** The sun kept off the mountains: when most of the road would lie in their shade, the look's sun is turned (and lifted a little) until it reaches it. */
  _clearSun(l) {
    if (l.cleared || l.night || !this.terrain?.heightAt) return; l.cleared = true; const R = this.route, end = R.turnS || R.dist.at(-1), P = []; for (let k = 0; k < 70; k++) { const q = this.at(end * (k + .5) / 70, 0); P.push([q.x, q.y + 2, q.z, q.f.x, q.f.z]); }
    const h = (x, z) => this.terrain.heightAt(x, z), score = (el, az) => { const e = Math.tan(el * Math.PI / 180), a = az * Math.PI / 180, x = Math.sin(a), z = -Math.cos(a); let n = 0; for (const [px, py, pz, fx, fz] of P) { let dark = 0; for (let t = 60; t < 5200; t *= 1.24) if (h(px + x * t, pz + z * t) > py + t * e) { dark = 1; break; } n += dark || .18 * Math.max(0, fx * x + fz * z - .8) * 5; } return n / P.length; };
    const [e0, a0] = l.sun; let best = null; for (const de of l.sun[0] < 13 ? [0, 3] : [0, 7, 13]) for (const da of [0, 20, -20, 40, -40, 65, -65, 95, -95]) { const s = score(e0 + de, a0 + da) + Math.abs(da) * .0016 + de * .007; if (!best || s < best[0]) best = [s, e0 + de, a0 + da]; } l.sun = [best[1], best[2]]; this.sunNote = [e0, a0, ...best];
  }
  _light() { lightSky(); this.sun2.color.copy(G.uSunCol.value); this.sun2.position.copy(SUN); RIDER_RIM.value.setRGB(...G.uSunCol.value.toArray().map((v) => v * .05)); const old = this.env2; this.env2 = this.skyMesh.environment(); this.scene.add(this.skyMesh.mesh); this.scene.environment = this.env2.texture; this.scene.environmentIntensity = this.look2.fill ?? 1.3; old?.dispose(); }
  async _clouds(name) { const W = 4096, H = 1024, d = await grey(new URL(`./skies/${name}.webp`, import.meta.url), W, H * 3), a = new Uint8Array(W * H * 4); for (let c = 0; c < 3; c++) for (let i = 0, o = c * W * H * 4; i < W * H; i++) a[i * 4 + c] = d[o + i * 4]; const t = new THREE.DataTexture(a, W, H, THREE.RGBAFormat, THREE.UnsignedByteType); Object.assign(t, { minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: true, anisotropy: 4, wrapS: THREE.RepeatWrapping }); t.needsUpdate = true; if (this.disposed) return; G.uClouds.value?.dispose(); G.uClouds.value = t; }
  async _buildEngine() {
    const S = this.full, r = this.route, sea = S.sea || S.terrain === 'real-coast' ? .05 : -1e4; await this.terrain.ready; if (this.disposed) return; this._clearSun(this.look2); this._setLook(this.lookKey2); await this._clouds(this.look2.sky); if (this.disposed) return; this._light(); this.steps2.sky = 1;
    const F = this.terrain.footprintPlan?.buildings || [], houses = new Float32Array(F.length * 3); F.forEach((b, i) => houses.set([b.x, b.z, b.r || 8], i * 3));
    const farLand = S.farLand?.file ? await fetch(new URL(`../../${S.farLand.file}`, import.meta.url)).then((q) => (q.ok ? q.json() : null)).catch(() => null) : null, scene = JSON.parse(JSON.stringify({ ...S, terrainGrid: undefined, places: undefined, city: undefined })); scene.terrainGrid = { ...S.terrainGrid }; scene.places = S.places ? { ...S.places, buildings: undefined } : undefined; if (!this.full.places?.landcover) delete scene.places;
    this.land = new LandWindow(this.renderer, { scene, route: { dist: r.dist, ele: r.ele, lat: r.lat, lon: r.lon, turnS: r.turnS, turnIdx: r.turnIdx, closed: r.closed, retrace: r.retrace, total: r.total }, origin: [this.proj.lat0, this.proj.lon0], houses, sun: SUN.toArray(), sea, farLand, opts: { snow: this.place.snow[0], wear: this.place.wear, rough: this.place.rough, ledge: this.place.ledge, ledgeM: this.place.ledgeM, clear0: 13, clear1: this.place.clearM || 40, towns: townStretches(S) } }, (e) => { this.log('3d', `Land: ${e}`, 'error'); console.warn('land:', e); });

    this.scene.add(makeGround(this.U)); this.road2 = makeRoad(this.route, this.index, S, this.U, this._roadStyle()); this.scene.add(this.road2); if (this.terrain.landscape.hasOcean) { this.ocean = makeOcean(this.renderer); this.ocean.mesh.name = 'Engine sea'; this.scene.add(this.ocean.mesh); }
    this.U._sea = this.terrain.landscape.hasOcean ? .05 : -1e4; { const L = this.terrain.landscape; this.land.verge = (d, x, z) => (this.land.town(x, z) ? .77 - kerb(d) : beside(d)); const town = this._town = new Set(); for (const [a0, a1] of townStretches(S)) for (let s = a0; s <= a1; s += 6) { const q = this.at(s, 0); for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) town.add(`${Math.floor(q.x / 9) + a},${Math.floor(q.z / 9) + b}`); } const pipe = new Set(); for (const t of S.mountainRoad?.tunnels || []) for (let s = t.fromM; s <= t.toM; s += 6) { const q = this.at(s, 0); for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) pipe.add(`${Math.floor(q.x / 9) + a},${Math.floor(q.z / 9) + b}`); } this.land.pipe = (x, z) => pipe.has(`${Math.floor(x / 9)},${Math.floor(z / 9)}`); this.land.town = (x, z) => town.has(`${Math.floor(x / 9)},${Math.floor(z / 9)}`); this.land.paved = L.pavedAt ? (x, z) => !!L.pavedAt(x, z) : null; } this.under = makeUnder(this.land, this._noise(), this.U, underFor(S, this.own), this.place); this.under.density(LEVEL[this.qualityKey].dens); this.scene.add(this.under.group);
    this.race2 = routeRace(this, S); if (this.race2) { this.race2.group.name = 'Engine race day'; this.race2.share(LEVEL[this.qualityKey].dens); this.scene.add(this.race2.group); }
    await this._dressRoute?.(); this.steps2.dress = 1;
  }
  /** The noise the shaders read, for the planting: (u, v, out) → four channels 0–1. */
  _noise() { const px = this.tex.noisePx, N = Math.round(Math.sqrt(px.length / 4)); return (u, v, o) => { const x = (((u % 1) + 1) % 1) * N - .5, y = (((v % 1) + 1) % 1) * N - .5, i = Math.floor(x), j = Math.floor(y), a = x - i, b = y - j, I = (i + N) % N, J = (j + N) % N, I1 = (I + 1) % N, J1 = (J + 1) % N; for (let c = 0; c < 4; c++) o[c] = ((px[(J * N + I) * 4 + c] * (1 - a) + px[(J * N + I1) * 4 + c] * a) * (1 - b) + (px[(J1 * N + I) * 4 + c] * (1 - a) + px[(J1 * N + I1) * 4 + c] * a) * b) / 255; return o; }; }
  _roadStyle() { const c = (this.full.region || '').split(',').pop().trim(), yellow = /USA|United States|california|sierra-nevada|glacier-alpine|Canada|Colombia|Peru|Bolivia|Chile|Argentina|Norway/.test(c), towns = (this.full.paving || []).filter((p) => (p.reachM || 0) >= 9); const T = townStretches(this.full); const Lb = this.terrain.landscape, Bz = this.full.bridges || []; return { hard: (s) => { if (T.some(([a, b]) => s >= a && s <= b) || Bz.some((b) => s >= b.fromM && s <= b.toM)) return true; if (!Lb.bridgeAt) return false; const q = this.at(s, 0); return !!Lb.bridgeAt(q.x, q.z, 1); }, town: (s) => T.some(([a, b]) => s >= a && s <= b), centre: yellow ? '#c98f1c' : '#a8a69c', dash: /USA|United States|california|sierra-nevada|glacier-alpine/.test(c) ? null : [3, 9], double: /USA|United States|california|sierra-nevada|glacier-alpine/.test(c), edges: (s) => (towns.some((p) => s >= p.fromM && s <= p.toM) ? .9 : 0), ...(this.own.road || {}) }; }

  // ---------- the look, as the pause menu's time of day ----------
  weatherOptions() { return []; }
  setWeather() {}
  timeOptions() { return Object.entries(this.looks || {}).map(([key, l]) => ({ key, label: l.label })); }
  setTimeOfDay(key) { if (!this.engine) { this._time = {}; this.timeKey = 'midday'; this.sunDir ||= SUN.clone(); this._skyBase ||= { top: new THREE.Color(), horizon: new THREE.Color(), sun: new THREE.Color() }; this._weatherLight ||= null; return; } if (!this.looks[key] || key === this.lookKey2) return; this._relook = (this._relook || Promise.resolve()).then(async () => { if (this.disposed) return; this._clearSun(this.looks[key]); this._setLook(key); await this._clouds(this.look2.sky); if (this.disposed) return; this._light(); this.land?.setSun(SUN.toArray()); }); }
  _applyLight() {}
  _placeShadows() {}
  setQuality(key) { super.setQuality(key); if (!this.engine) return; const L = LEVEL[this.qualityKey]; this.renderer.shadowMap.enabled = true; if (this.sun2.shadow.mapSize.x !== L.shadow) { this.sun2.shadow.mapSize.set(L.shadow, L.shadow); this.sun2.shadow.map?.dispose(); this.sun2.shadow.map = null; } this.sun2.shadow.camera.far = L.far; if (this.pic.samples !== L.samples) { this.pic.samples = L.samples; this.pic.free(); } this.under?.density(L.dens); this.race2?.share(L.dens); }

  /** A computer still too slow at the lowest resolution step gives up detail, one step at a time: half the plants and people and no contact shade, then smaller shadows and fewer near trees. */
  _ease(dt) {
    const G2 = this.governor; if (!G2?.enabled || this.forcedEase === false || !(G2.avg > 0)) return; const slow = G2.scale <= .72 && G2.avg > G2.budget * 1.25; this._slow = slow ? (this._slow || 0) + dt : 0; if (this._slow < 5 || (this.eased || 0) > 1) return; this._slow = 0; this.eased = (this.eased || 0) + 1;
    const L = LEVEL[this.qualityKey], k = this.eased === 1 ? .55 : .3; this.under?.density(L.dens * k); this.race2?.share(L.dens * k); this.pic.noAO = true; if (this.eased === 2) { this.sun2.shadow.mapSize.set(1024, 1024); this.sun2.shadow.map?.dispose(); this.sun2.shadow.map = null; this.sun2.shadow.camera.far = 110; } this.log('3d', `Scenery detail eased (step ${this.eased}) to keep the ride smooth`);
  }

  // ---------- the frame ----------
  _hide() { const walk = (o, d) => { for (const c of o.children) { if (REPLACED.test(c.name || '') && !c.name.startsWith('Engine')) { c.visible = false; c.userData.replaced = true; } else if (d < 3 && c.children.length) walk(c, d + 1); } }; walk(this.scene, 0); for (const o of [this.road, this.shoulder, this.roadOn, this.sky, this.farLand?.mesh]) if (o) o.visible = false; for (const m of this.terrain.lakeMeshes || []) if (m.name !== 'Lake') m.visible = false; }
  _draw() {
    if (!this.engine || !this.land) return; const c = this.view || this.camera, dt = Math.min(.1, (performance.now() - (this._lastDraw || performance.now())) / 1000); this._lastDraw = performance.now(); this.t += this.frozen ? 0 : dt; c.updateMatrixWorld(); const p = c.position, d = this._cd ||= new THREE.Vector3(); c.getWorldDirection(d);
    this.land.update(p.x, p.z, dt, this._preload || !this.land.settled ? 8 : 1); if (dt > 0 && !this.frozen && !this._preload) this._ease(dt); this._dn = (this._dn || 0) + 1; if (this._dn % 5 === 1 || !this.land.settled) { this._hide(); adopt(this); }
    if (!this.land.ready || !this.steps2.dress) return; if (!this.land.settled) { this.land.settled = true; this.pic.adapt = 1; } else this.pic.adapt = .05;
    const f = Math.hypot(d.x, d.z) || 1; G.uCam.value.copy(p); G.uTime.value = this.t; G.uCentre.value.set(p.x + (d.x / f) * 11, p.z + (d.z / f) * 11); G.uRider.value.copy(this.rider.group.position); if (this.look2.night) { const q = this.at(this.s || 0, 0).f, n = Math.hypot(q.x, q.z) || 1; G.uLamp.value.set(q.x / n, q.z / n, 3.4, 0); } else G.uLamp.value.z = 0; if (this.under) { const f2 = Math.hypot(d.x, d.z) || 1, tan = Math.tan((c.fov * Math.PI) / 360) * c.aspect; this.race2?.update(p, d, tan * 1.15); if (this.road2) nearOnly(this.road2.children, p, 2300); this.under.update(p.x + (d.x / f2) * 11, p.z + (d.z / f2) * 11, p, d, tan * 1.15); } this._tickRoute?.(c, d, dt); this.ocean?.update(this.t + 200); const te = this.terrain._te; if (te?.frame) { te.land = this.land; te.frame(c, d, this._preload || this._drawn2 < 3 ? 40 : 2); }
    const w = this.container.clientWidth || 1, h = this.container.clientHeight || 1, pr = this.renderer.getPixelRatio(); this.pic.setSize(w * pr, h * pr); this.pic.render(this.scene, c, this.t); this._drewOnce = true; this.steps2.land = 1; this._drawn2 = (this._drawn2 || 0) + 1;
  }
  readiness() { const r = super.readiness(); if (!this.engine) return r; const add = (key, label, p) => ({ key, label, p, done: p >= 1 }), steps = [...r.steps.filter((s) => s.key !== 'light' && s.key !== 'ground'), add('land', 'Shaping the land', this.steps2.land ? 1 : Math.min(.95, this.land?.progress || 0)), add('light', 'Light', this.steps2.sky)]; return { ready: steps.every((s) => s.done), failed: r.failed || !!this.failed2, progress: steps.reduce((a, s) => a + s.p, 0) / steps.length, steps }; }
  /** A place on the road: d metres right of the middle at s. */
  at(s, d) { const q = riderPose(this.route, this.index, s, 0, { uturns: false }), f = q.flat; return { x: q.pos.x - f.z * d, y: q.pos.y, z: q.pos.z + f.x * d, a: Math.atan2(f.x, f.z), grade: 0, curve: 0, f }; }
  dispose() { this.engine = false; this.disposed = true; this.land?.dispose(); this.ocean?.dispose(); this.skyMesh?.dispose(); this.tex?.dispose(); this.env2?.dispose(); this.pic?.dispose(); this.sun2?.dispose(); this.under?.dispose(); this.race2?.dispose(); this._disposeRoute?.(); G.uClouds.value?.dispose(); G.uClouds.value = null; G.uSkyTurn.value = 0; G.uShade.value = 0; G.uNight.value = 0; G.uLamp.value.z = 0; G.uSea.value = 0; super.dispose(); }
}
