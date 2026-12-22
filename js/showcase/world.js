// The showcase's world: Isla Ceniza, a volcanic island drawn by its own renderer (nothing from js/world/toolbox). It keeps the
// app's World API, as js/world/velodrome-world.js does, so the ride screen, the trainer, the HUD and the camera are the same.
import * as THREE from '../../vendor/three.js';
import { SunLight } from '../../vendor/addons/lights/SunLight.js';
import { createRenderer, pixelRatioFor, QualityGovernor, teardownWorld } from '../world/render-core.js';
import { lockedChase, CAMERAS, CHASE, DEFAULT_CAMERA } from '../world/pose.js';
import { loadRider, RIDER_RIM } from '../world/rider.js';
import { wearPlayerKit } from '../kit/current.js';
import { GhostRider } from '../world/toolbox/life/ghost-rider.js';
import { RaceRiders, RACE_NEAR } from '../world/toolbox/life/race-riders.js';
import { leanAlong, stepLean } from '../world/toolbox/core/road-frame.js';
import { PerfMonitor } from '../world/perf.js';
import { roadAt, LINE, CHAPTERS } from './course.js';
import { G, SUN, lit } from '../engine/lit.js';
import { makeTextures } from '../engine/textures.js';
import { makeSky, lightSky } from '../engine/sky.js';
import { LOOKS, DEFAULT_LOOK } from './looks.js';
import { loadLand, makeGround, makeRoad } from './land.js';
import { makeOcean } from '../engine/ocean.js';
import { makePlants, makePalms } from '../engine/plants.js';
import { makeRocks, makeTunnels, makeGulls } from './rocks.js';
import { makeRace } from '../engine/race.js';
import { COURSE, RACE } from './race-day.js';
import { Picture } from '../engine/post.js';

/** Where Isla Ceniza's palms stand. */
function palmSpots(land) {
  let k = 77; const r = () => { k |= 0; k = (k + 0x6D2B79F5) | 0; let t = Math.imul(k ^ (k >>> 15), 1 | k); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }, q = {}, spots = [];
  const groups = [[60, -11, 5], [150, -13, 6], [215, 15, 3], [262, -10, 4], [335, 17, 4], [400, -14, 7], [470, 14, 2], [520, -11, 4], [610, -13, 6], [690, 15, 3], [760, -12, 6], [840, -11, 4], [1590, -11, 6], [1680, 14, 4], [1790, -13, 6], [1900, 16, 4], [2010, -12, 5], [2130, 14, 3], [11600, -11, 5], [11500, 14, 4], [11380, -13, 6], [11200, -12, 4]];
  for (const [s, d, n] of groups) for (let k = 0; k < n; k++) { roadAt(s + (r() - .5) * 34, q); const e = d + Math.sign(d) * (r() * 13 - 3), x = q.x - q.hz * e, z = q.z + q.hx * e; if (Math.abs(e) < 7.5 || land.heightAt(x, z) < 2.6 || land.slopeAt(x, z) > .8) continue; spots.push([x, land.heightAt(x, z) - .15, z, r() * 6.283, .85 + r() * .4, Math.min(6, Math.floor((s > 6000 ? 0 : s / 340)))]); }
  return spots;
}
const LANE_M = 7, RIDER_LANE = .17, PACER_LANE = .36;
export const LEVEL = { low: { samples: 0, shadow: 1024, dens: .35 }, balanced: { samples: 4, shadow: 2048, dens: .75 }, high: { samples: 4, shadow: 3072, dens: 1 } };
const pose = () => ({ pos: new THREE.Vector3(), fwd: new THREE.Vector3(), flat: new THREE.Vector3() });

export class ShowcaseWorld {
  constructor(container, base, opts = {}) {
    this.container = container; this.route = base; this.log = opts.log || (() => {}); this.path = null; this.areaSet = null;
    this.qualityKey = LEVEL[opts.quality] ? opts.quality : 'high'; this.startQuality = this.qualityKey; this.weatherKey = 'clear'; this.timeKey = DEFAULT_LOOK;
    this.p = 0; this.crank = 0; this.t = 0; this.running = false; this.gfx = {}; this.k = base.trackScale || 1; this.camKey = DEFAULT_CAMERA;
    this.renderer = createRenderer({ container, quality: this.qualityKey, antialias: false }); this.renderer.info.autoReset = true;
    const L = LEVEL[this.qualityKey], R = this.renderer; R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap;
    this.governor = new QualityGovernor({ quality: this.qualityKey, onScale: () => this._resize() });
    this.scene = new THREE.Scene(); this.camera = new THREE.PerspectiveCamera(58, 1, .35, 40000); this.camTarget = new THREE.Vector3(); this._camInit = false;
    this.pic = new Picture(R, { samples: L.samples });
    this.sky = makeSky(R); this.tex = makeTextures(R); G.uAlb.value = this.tex.alb; G.uNrm.value = this.tex.nrm; G.uNoise.value = this.tex.noise;
    this.sun = new SunLight(0xffffff, 1); this.sun.color.copy(G.uSunCol.value); this.sun.position.copy(SUN); this.sun.castShadow = true; const sh = this.sun.shadow; sh.mapSize.set(L.shadow, L.shadow); sh.camera.far = 190; sh.bias = -.0004; sh.normalBias = .035; sh.radius = 1.6; this.scene.add(this.sun);
    RIDER_RIM.value.setRGB(...G.uSunCol.value.toArray().map((v) => v * .05));
    this.steps = { land: 0, sky: 0, rider: 0, first: 0 }; this.dens = L.dens;
    this.rider = { group: new THREE.Group(), update(p) { this.group.position.copy(p); }, dispose() {} };
    this.ready = this._build().catch((err) => { this.failed = true; this.log('3d', `Showcase: ${err.message}`, 'error'); console.error(err); });
    loadRider().then((r) => { if (this.disposed) { r.dispose(); return; } this.rider = r; this._kitOff = wearPlayerKit(() => this.rider); this.scene.add(r.group); this.steps.rider = 1; }).catch((err) => { this.steps.rider = 1; this.log('3d', `Rider: ${err.message}`, 'warn'); });
    this._resize = this._resize.bind(this); this._ro = new ResizeObserver(this._resize); this._ro.observe(container); this._resize();
    this._frame = this._frame.bind(this); this._last = performance.now();
  }
  async _build() {
    this.land = await loadLand(); if (this.disposed) return; this.steps.land = 1;
    const ask = new URLSearchParams(globalThis.location?.search || '').get('look'), first = LOOKS[ask] ? ask : this._want || DEFAULT_LOOK; await this._relight(first); if (this.disposed) return;
    this.scene.add(this.sky.mesh); this.steps.sky = 1;
    this.ocean = makeOcean(this.renderer); const px = this.tex.noisePx, W = (v) => ((Math.floor(v * 512) % 512) + 512) % 512; this.plants = makePlants(this.land, (x, z, o) => { const q = (W(z) * 512 + W(x)) * 4; for (let c = 0; c < 4; c++) o[c] = px[q + c] / 255; }); this.plants.density(this.dens);
    this.scene.add(makeGround(), makeRoad(), this.ocean.mesh, this.plants.group, makePalms(palmSpots(this.land)), makeRocks(this.land), makeGulls(), makeTunnels());
    if (new URLSearchParams(globalThis.location?.search || '').get('race') !== '0') { this.race = makeRace(this.land, COURSE, RACE); this.race.share(this.dens); this.scene.add(this.race.group); }
    this.built = true;
  }

  // ---------- the app's World API ----------
  setSource(fn) { this.source = fn; }
  setPacerSource(fn) { this.pacerSource = fn; }
  setGhostSource(fn) { this.ghostSource = fn; }
  setRaceSource(fn) { this.raceSource = fn; }
  setPath() {} setCourseMarks() {}
  emote(name) { return this.rider?.emote?.(name) || false; }
  setPreload(on) { this._preload = !!on; }
  warmUp() { const p = this._preload; this._preload = false; try { this.renderOnce(); } finally { this._preload = p; } }
  get waitingForArea() { return false; }
  get loading() { return this.built ? 0 : 1; }
  weatherOptions() { return [{ key: 'clear', label: 'Trade winds' }]; }
  setWeather() { this.weatherKey = 'clear'; }
  timeOptions() { return Object.entries(LOOKS).map(([key, l]) => ({ key, label: l.label })); }
  /** The look (looks.js): the pause menu's time of day, or ?look= in the address. */
  setTimeOfDay(key) { if (!LOOKS[key]) return; this._want = key; if (this.built && key !== this.timeKey) this._relight(key).catch((err) => this.log('3d', `Look: ${err.message}`, 'error')); }
  async _relight(key) {
    const l = LOOKS[key], el = (l.sun[2] * Math.PI) / 180; if (key !== DEFAULT_LOOK || this.built) await this.land.relight(key); if (this.disposed) return; this.timeKey = key;
    SUN.set(l.sun[0], 0, l.sun[1]).normalize().multiplyScalar(Math.cos(el)).setY(Math.sin(el)); G.uVeg.value.fromArray(l.veg); G.uLook.value.set(l.clean, l.wet, l.haze, l.storm); lightSky(); this.sun.color.copy(G.uSunCol.value); this.sun.position.copy(SUN); RIDER_RIM.value.setRGB(...G.uSunCol.value.toArray().map((v) => v * .05));
    const U = this.pic.m.final.uniforms; U.uSat.value = l.sat; U.uCon.value = l.con; U.uLo.value.fromArray(l.lo); U.uHi.value.fromArray(l.hi); this.look = l;
    const home = this.sky.mesh.parent, old = this.env; this.env = this.sky.environment(); home?.add(this.sky.mesh); this.scene.environment = this.env.texture; old?.dispose();
  }
  setQuality(key) {
    this.qualityKey = LEVEL[key] ? key : this.qualityKey; const L = LEVEL[this.qualityKey]; this.governor.setQuality(this.qualityKey); this.dens = L.dens; this.plants?.density(L.dens); this.race?.share(L.dens);
    if (this.sun.shadow.mapSize.x !== L.shadow) { this.sun.shadow.mapSize.set(L.shadow, L.shadow); this.sun.shadow.map?.dispose(); this.sun.shadow.map = null; } if (this.pic.samples !== L.samples) { this.pic.samples = L.samples; this.pic.free(); } this._resize();
  }
  setGfx(g = {}) { this.gfx = { ...g }; this.governor.setTarget(this.gfx.fps || 0); this.governor.setForced(this.gfx.autoRes === false ? this.gfx.res : null); }
  setCamera(key) { this.camKey = CAMERAS[key] ? key : DEFAULT_CAMERA; this._camInit = false; }
  start() { if (this.running || this.disposed) return; this.running = true; this._last = performance.now(); this._raf = requestAnimationFrame(this._frame); }
  stop() { this.running = false; cancelAnimationFrame(this._raf); }
  renderOnce() { const r = this.running; this.running = true; this._frame(performance.now()); this.running = r; cancelAnimationFrame(this._raf); if (r) this._raf = requestAnimationFrame(this._frame); }
  readiness() {
    const S = this.steps, steps = [['land', 'The island'], ['sky', 'Sky and sea'], ['rider', 'Rider'], ['first', 'First light']].map(([key, label]) => ({ key, label, p: S[key], done: S[key] >= 1 }));
    return { ready: steps.every((s) => s.done), failed: !!this.failed, progress: steps.reduce((a, s) => a + s.p, 0) / 4, steps };
  }
  togglePerf(on, place) { this.perf ||= new PerfMonitor(this.renderer, this.container, () => ({ route: this.route.name, quality: this.qualityKey, ...this.pic.info }), place); return this.perf.toggle(on); }
  heightAt(x, z) { return this.land ? this.land.heightAt(x, z) : 0; }

  // ---------- where things are ----------
  _place(p, lane, out) {
    const r = roadAt(p * this.k, this._r ||= {}), d = lane * LANE_M, bank = Math.max(-.045, Math.min(.045, r.curve * 5));
    out.pos.set(r.x - r.hz * d, r.y + .05 - .012 * Math.abs(d) - d * bank, r.z + r.hx * d); out.flat.set(r.hx, 0, r.hz); out.fwd.set(r.hx, r.grade, r.hz).normalize(); return out;
  }
  _wrap(x) { const T = this.route.total; return ((x % T) + T) % T; }
  _follow(cur, target, speed, dt) { const T = this.route.total; let x = cur + speed * dt, e = target - this._wrap(x); if (e > T / 2) e -= T; if (e < -T / 2) e += T; return this._wrap(Math.abs(e) > 60 ? target : x + e * Math.min(1, dt * 1.5)); }
  _dress(group) { group?.traverse((o) => { if (!o.isMesh || !o.material?.isMeshStandardMaterial || o.material.userData.sc) return; o.material.userData.sc = 1; lit(o.material, { key: 'rider' }); o.material.needsUpdate = true; o.castShadow = o.receiveShadow = true; }); }

  // ---------- the frame ----------
  _frame(now) {
    if (!this.running) return; this._raf = requestAnimationFrame(this._frame); const cap = this.gfx.fps || 0; if (cap && now - (this._lastDraw || 0) < 1000 / cap - 2) return; this._lastDraw = now; this._n = (this._n || 0) + 1;
    this.perf?.begin(now); const dt = Math.min(1, Math.max(0, (now - this._last) / 1000)); this._last = now; this.t += Math.min(dt, .1); if (this.steps.first) this.governor.sample(dt * 1000, dt, true);
    const src = this.source?.() || { pos: 0, speed: 0, cadence: 0 }, sdt = Math.min(dt, .1), out = this._pose ||= pose();
    this.p = this._follow(this.p, this._wrap(src.pos || 0), src.speed || 0, dt); this._place(this.p, RIDER_LANE, out); this.crank += ((src.cadence || 0) / 60) * Math.PI * 2 * dt;
    this.rider.update(out.pos, out.fwd, this.crank, src.speed || 0, sdt, src); this._lean = stepLean(this._lean || 0, leanAlong((q) => this._place(q, RIDER_LANE, this._lp ||= pose()), this.p, src.speed || 0), sdt); this.rider.setLean?.(this._lean); if (this._n % 30 === 1 || !this.steps.first) this._dress(this.rider.group);
    this._others(dt); this._place(this.p, RIDER_LANE, out); this._updateCamera(out, dt);
    if ((this._preload && this.steps.first && this._n % 4) || !this.built) { this.perf?.end(performance.now()); return; }
    this._draw(); this.perf?.end(performance.now());
  }
  _others(dt) {
    const p = this.pacerSource?.() || null, sdt = Math.min(dt, .1);
    if (p && !this.pacer && !this._pl) { this._pl = true; loadRider().then((m) => { if (this.disposed) { m.dispose(); return; } m.group.name = 'pacer'; this.pacer = m; this.scene.add(m.group); this._dress(m.group); }).catch(() => {}); }
    if (this.pacer) { this.pacer.group.visible = !!p; if (p) { const o = this._pp ||= pose(); this._place(this._wrap(p.pos || 0), PACER_LANE, o); this._pc = (this._pc || 0) + ((p.cadence || 0) / 60) * Math.PI * 2 * dt; this.pacer.update(o.pos, o.fwd, this._pc, p.speed || 0, sdt, p); } }
    const g = this.ghostSource?.() || null; if (g || this.ghost) { this.ghost ||= new GhostRider(this, { loadRider }); this.ghost.tick(dt, g && { ...g, pos: this._wrap(g.pos) }, (q, l, o) => this._place(q, l, o), (c, t, s, d) => this._follow(c, t, s, d)); }
    const f = this.raceSource?.() || null; if (!f?.length) { this.raceRiders?.dispose(); this.raceRiders = null; return; }
    if (this.raceRiders && this.raceRiders.capacity < f.length) { this.raceRiders.dispose(); this.raceRiders = null; }
    this.raceRiders ||= new RaceRiders(this, { capacity: f.length, near: RACE_NEAR[this.qualityKey] ?? 8, shadows: true, loadRider }); this.raceRiders.tick(dt, f.map((x) => ({ ...x, pos: this._wrap(x.pos) })), (q, l, o) => this._place(this._wrap(q), l, o), (c, t, s, d) => this._follow(c, t, s, d));
  }
  _updateCamera(o, dt) {
    let K = CAMERAS[this.camKey] || CHASE; if (this.camera.aspect < 1) K = { ...K, up: K.up + .6, back: K.back + 1.4, fov: Math.max(K.fov, 62) }; const U = this._u ||= new THREE.Vector3(0, 1, 0), pos = (this._cv ||= new THREE.Vector3()).copy(o.pos).addScaledVector(o.flat, -K.back).addScaledVector(U, K.up), look = (this._lk ||= new THREE.Vector3()).copy(o.pos).addScaledVector(o.fwd, K.ahead).addScaledVector(U, K.lookUp);
    const floor = roadAt((this.p - K.back) * this.k, this._r2 ||= {}).y + K.ground; if (pos.y < floor) pos.y = floor; if (Math.abs(this.camera.fov - K.fov) > .01) { this.camera.fov = K.fov; this.camera.updateProjectionMatrix(); }
    if (!this._camInit) { this.camera.position.copy(pos); this.camTarget.copy(look); this._camInit = true; this._chaseOff = null; } else lockedChase(this, o.pos, pos, look, dt, K.back, () => floor); this.camera.lookAt(this.camTarget);
  }
  _draw() {
    const c = this.view || this.camera; c.updateMatrixWorld(); G.uCam.value.copy(c.position); G.uTime.value = this.t; const d = this._cd ||= new THREE.Vector3(); c.getWorldDirection(d); G.uCentre.value.set(c.position.x + d.x * 11, c.position.z + d.z * 11); G.uRider.value.copy(this.rider.group.position);
    this.plants.update(G.uCentre.value.x, G.uCentre.value.y, c.position, d, Math.tan((c.fov * Math.PI) / 360) * c.aspect); this.race?.update(c.position, d, Math.tan((c.fov * Math.PI) / 360) * c.aspect); this.ocean.update(this.t + 200); this.pic.m.final.uniforms.uExp.value = this.exposure ?? this.look?.exp ?? .30; this.pic.render(this.scene, c, this.t); this.steps.first = this.steps.rider;
  }
  _resize() { const w = this.container.clientWidth || 1, h = this.container.clientHeight || 1, r = this.renderer; r.setPixelRatio(pixelRatioFor(this.qualityKey, this.governor?.scale ?? 1, w, h)); r.setSize(w, h, false); this.pic.setSize(w * r.getPixelRatio(), h * r.getPixelRatio()); this.camera.aspect = w / h; this.camera.updateProjectionMatrix(); if (this.steps?.first && !this.disposed) this._draw(); }
  dispose() {
    this.stop(); this.disposed = true; this._kitOff?.(); this._ro?.disconnect(); this.ghost?.dispose(); this.raceRiders?.dispose(); this.rider?.dispose?.(); this.pacer?.dispose?.(); this.ocean?.dispose(); this.race?.dispose(); this.sky?.dispose(); this.tex?.dispose(); this.env?.dispose(); this.pic?.dispose(); this.land?.dispose(); this.perf?.dispose?.(); this.sun?.dispose(); teardownWorld(this.renderer, this.scene);
  }
}
export { CHAPTERS, LINE };
