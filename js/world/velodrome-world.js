// [1.4.0] The velodrome's world (owner: "FTP course: figure 8 with banked tracks. Stadium?" — an indoor
// velodrome-style arena, a lap of about 1 km, one straight over the other on a bridge "flat in game with no grade",
// wooden floors, the ramps down and up gradual). The track is js/velodrome/track.js; this draws it in its hall and rides
// the rider (and the pacer, the ghost and a race's field) round it. The ride's route is flat: the bridge's rise is drawn, never felt.
// [velodrome treatment, 26 Dec 2026] (the owner: "Full move") It runs on the new engine throughout, as Isla Ceniza does (js/showcase/world.js): the engine's
// picture stage (js/engine/post.js) and its light for a hall (js/engine/indoor.js). The hall is js/world/velodrome/: boards, hall, crowd, infield. The light follows the
// session (js/velodrome/show.js), eased over some five seconds: nothing flashes.
//
// The app's World API, as js/world/endless-world.js has it.
import * as THREE from '../../vendor/three.js';
import { celebrate } from './toolbox/core/win-swing.js';
import { rider as rideSpot } from './toolbox/core/ride-spot.js';
import { turnCadence } from './toolbox/core/pedal.js';
import { SharpGuard, sharpRatio } from '../engine/sharp.js';
import { createRenderer, pixelRatioFor, QualityGovernor, teardownWorld, snapShadowBox } from './render-core.js';
import { lockedChase, CAMERAS, CHASE, DEFAULT_CAMERA } from './pose.js';
import { loadRider as roadRider, RIDER_RIM } from './rider.js';
import { TrackKit } from './rider-track.js';
import { wearPlayerKit } from '../kit/current.js';
import { Picture } from '../engine/post.js';
import { HALL, setHall, setGrid, loadGrid, dressFor, hallEnvironment, indoor } from '../engine/indoor.js';
import { GhostRider } from './toolbox/life/ghost-rider.js';
import { RaceRiders, RACE_NEAR } from './toolbox/life/race-riders.js';   // [1.6.1] a race on the boards (a tour's velodrome stage)
import { inView } from './toolbox/core/in-view.js';
import { setClimate } from './toolbox/life/figures/people.js';
import { climateOf } from './toolbox/life/figures/climate.js';
import { leanAlong, stepLean } from './toolbox/core/road-frame.js';
import { PerfMonitor } from './perf.js';
import { MOBILE } from './graph/device.js';
import { trackAt, surfaceAt, bankAt, TRACK, LAP_M } from '../velodrome/track.js';
import { LOWER, TUNNEL } from '../velodrome/ring.js';
import { showFor, easeShow, nextFlash, SHOW } from '../velodrome/show.js';
import { bigScreen, lapBoard, markings, pacerLights, powerTrail, dressing, lightShow, ARENA_KIT } from './velodrome-arena.js';   // [1.5.0]
import { boards, barriers, bridge, portal, adSheet, SELF } from './velodrome/boards.js';
import { band } from './velodrome/band.js';
import { Director } from './velodrome/director.js';
import { stands, shell, floor, banners, SIDE, SCREENS } from './velodrome/hall.js';
import { HallCrowd } from './velodrome/crowd.js';
import { Infield } from './velodrome/infield.js';
import { Build, buildMaterial } from './velodrome/build.js';

export const ARENA = { laneM: 7 };   // a lane of 1 is 7 m (the road worlds' road width: the ghost's and the pacer's lanes)
const RIDER_LANE = 0, PACER_LANE = .2;
/** samples: the picture's own smoothing; ao: the shade in corners; px: the most pixels a picture has. */
export const LEVEL = { low: { samples: MOBILE ? 4 : 2, ao: false, px: MOBILE ? 1.0e6 : 1.4e6 }, balanced: { samples: 4, ao: true, px: 1.8e6 }, high: { samples: 4, ao: true, px: 1e9 } };
/** The picture's own setting: light held still (no eye that adapts), a little warmth in the lights and blue in the shade. */
const LOOK = { exp: 1.02, sat: 1.12, con: 1.045, lo: [.96, .99, 1.05], hi: [1.01, 1.0, .985] };

/** Whoever rides here rides a track bike. */
const loadRider = (o) => roadRider(o).then((r) => { r.setTrackBike(TrackKit); return r; });

export class VelodromeWorld {
  constructor(container, base, opts = {}) {
    this.container = container; this.route = base; this.velodromeWorld = true;
    this.log = opts.log || (() => {});
    this.path = null; this.areaSet = null;
    this.qualityKey = ['low', 'balanced', 'high'].includes(opts.quality) ? opts.quality : MOBILE ? 'low' : 'balanced';
    this.startQuality = this.qualityKey;
    // [velodrome broadcast, 28 Dec 2026] the broadcast picture, a setting of its own for strong computers (js/app/pause-graphics.js): true reflections, a second spotlight with its shadow
    this.asked = !!opts.broadcast; this.slow = false; this.tv = this.asked && this.qualityKey === 'high' && !MOBILE; this.sharp = new SharpGuard(this.tv ? 1 : 1.35);      // (more pixels where the broadcast picture does not already use the time)
    this.weatherKey = 'clear'; this.timeKey = 'indoor';
    this.p = 0; this.crank = 0; this.running = false; this.source = null; this.pacerSource = null; this.ghostSource = null;
    this.gfx = {}; this.k = base.trackScale || 1; this.show = { ...SHOW.calm }; this.roar = 0; this.pics = 0;

    const Q = LEVEL[this.qualityKey], R = this.renderer = createRenderer({ container, quality: this.qualityKey, antialias: false });
    R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap;
    this.governor = new QualityGovernor({ quality: this.qualityKey, onScale: () => this._resize() });
    this.pic = new Picture(R, { samples: Q.samples }); this.pic.noAO = !Q.ao;
    { const U = this.pic.m.final.uniforms; U.uAuto.value = 0; U.uExp.value = LOOK.exp; U.uSat.value = LOOK.sat; U.uCon.value = LOOK.con; U.uLo.value.fromArray(LOOK.lo); U.uHi.value.fromArray(LOOK.hi); }
    this.scene = new THREE.Scene(); this.scene.background = new THREE.Color('#05060a');
    this.camera = new THREE.PerspectiveCamera(60, 1, 0.3, 620);
    this.director = new Director(this); this.pic.lens = this.qualityKey === 'high' && !MOBILE ? { streak: 0, focus: 5, aper: 0, rider: new THREE.Vector4() } : null;
    this.camTarget = new THREE.Vector3(); this._camInit = false; this.camKey = DEFAULT_CAMERA;
    // the hall's light: one high key for all the lamps (its shadow follows you), the hall itself mirrored into the shade
    setHall({ tints: [SIDE.finish.tint, SIDE.east.tint, SIDE.back.tint, SIDE.west.tint], tunnel: { ...LOWER, halfM: TUNNEL.halfM, halfW: TUNNEL.halfW, top: TUNNEL.top } }); setClimate(climateOf({}));
    this.env = hallEnvironment(R); this.scene.environment = this.env.texture; this.scene.environmentIntensity = .62;
    this.sun = new THREE.DirectionalLight('#fff7ec', 2.5); this.sunDir = new THREE.Vector3(.20, 1, .15).normalize();
    if (R.shadowMap.enabled) { this.sun.castShadow = true; const sh = this.sun.shadow, ms = this.qualityKey === 'high' ? 2048 : this.qualityKey === 'low' || MOBILE ? 1024 : 1536; sh.mapSize.set(ms, ms); sh.radius = 2.4; sh.bias = -.0003; sh.normalBias = .03; Object.assign(sh.camera, { near: 20, far: 100, left: -13, right: 13, top: 13, bottom: -13 }); sh.camera.updateProjectionMatrix(); }
    // (the broadcast picture's follow spot: a light of its own, whose shadow leans across the boards)
    HALL.uSpotOwn.value = this.tv ? 1 : 0; HALL.uTunRun.value.set(0, 0); if (this.tv) { const S = this.spot = new THREE.SpotLight('#fff3e0', 0, 60, .15, .7, 2); S.castShadow = true; S.shadow.mapSize.set(1024, 1024); S.shadow.radius = 3; S.shadow.bias = -.0004; S.shadow.normalBias = .02; S.shadow.camera.near = 9; S.shadow.camera.far = 34; this.scene.add(S, S.target); }
    this.scene.add(this.sun, this.sun.target); RIDER_RIM.value.set('#fff1dc').multiplyScalar(.10);

    // the light that has gone round the hall (not on Light and phones: four more lookups for every pixel)
    const own = this.qualityKey !== 'low' && !MOBILE; setGrid(own); this._light = own ? 'loading' : 'none'; if (own) loadGrid(new URL('../../models/velodrome/light.gz.bin', import.meta.url)).then(() => { this._light = 'ok'; }).catch((err) => { this._light = 'failed'; this.log('3d', `Velodrome light: ${err.message}`, 'debug'); });
    this.group = new THREE.Group(); this.group.name = 'Velodrome'; this.scene.add(this.group);
    this._built = false;
    try { this._build(); this._built = true; } catch (err) { this.log('3d', `Velodrome: ${err.message}`, 'error'); }

    this.rider = standIn(); this.scene.add(this.rider.group); this._riderModel = 'loading';
    loadRider().then((r) => { this._riderModel = 'ok'; if (this.disposed) { r.dispose(); return; } this.scene.remove(this.rider.group); this.rider.dispose?.(); this.rider = r; this._kitOff = wearPlayerKit(() => this.rider); dressFor(r.group, { cast: true }); this.scene.add(r.group); })
      .catch((err) => { this._riderModel = 'failed'; this.log('3d', `Using the simple rider: ${err.message}`, 'debug'); });

    this._resize = () => {
      const w = container.clientWidth || 1, h = container.clientHeight || 1;
      const sharp = this.sharp?.k > 1 && this.qualityKey === 'high' && !MOBILE && (this.governor?.scale ?? 1) === 1; this._sharpOn = sharp;
      this.renderer.setPixelRatio(sharp ? sharpRatio(pixelRatioFor('high', 1, w, h), globalThis.window?.devicePixelRatio, this.sharp.k) : Math.min(pixelRatioFor(this.qualityKey, this.governor?.scale ?? 1, w, h), Math.sqrt((LEVEL[this.qualityKey].px * Math.max(1, this.governor?.scale ?? 1)) / (w * h))));
      this.renderer.setSize(w, h, false); this.pic.setSize(w * this.renderer.getPixelRatio(), h * this.renderer.getPixelRatio());
      this.camera.aspect = w / h; this.camera.updateProjectionMatrix();
      if (this._drewOnce && !this.disposed) this._draw();
    };
    this._ro = new ResizeObserver(this._resize); this._ro.observe(container);
    this._resize();
    this._frame = this._frame.bind(this);
    this._last = performance.now();
  }

  // ---------- the app's World API ----------
  setSource(fn) { this.source = fn; }
  setPacerSource(fn) { this.pacerSource = fn; }
  setGhostSource(fn) { this.ghostSource = fn; }
  /** [1.6.1] A race's field (js/app/race-ui.js raceRidersFor): a bunch race over so many laps. */
  setRaceSource(fn) { this.raceSource = fn; }
  /** [1.5.0] What the arena shows (js/app/velodrome-ui.js): { board() → the big screen's lines, lapBoard() → { big, sub, bell },
   *  pacer() → { pos (route metres) } | null, trail() → the power's colour | null, session() → what the light follows (js/velodrome/show.js) }. */
  setArena(src = {}) { this.arenaSrc = src; }
  /** [1.5.0] The flags under the roof (SVGs) and your team (its name and colours) on the banners and the barrier's ads. */
  setDress(d = {}) { if (!this.kit) return; this.kit.dress.set(d); this.ads?.draw(d.team); }
  /** [1.5.0] 'spot': the FTP test's hall — the lights down, a spotlight on you; 'normal': the arena lit. */
  setMood(m) { this._mood = m; }
  /** [1.5.0] The crowd on its feet for a few seconds. */
  cheer() { this._cheerT = 6; }
  /** [1.5.0] The bell over the lap board (the last lap). */
  ringBell() { this.kit?.lapBoard.ring(); }
  setPath() {}
  setCourseMarks() {}
  emote(name, { win = false } = {}) { const ok = win ? celebrate(this, name) : this.rider?.emote?.(name) || false; if (ok) rideSpot.emote = { name, win, at: performance.now() }; return ok; }
  setPreload(on) { this._preload = !!on; }
  warmUp() { const p = this._preload; this._preload = false; try { this.renderOnce(); } finally { this._preload = p; } }
  get waitingForArea() { return false; }
  get loading() { return 0; }
  weatherOptions() { return [{ key: 'clear', label: 'Indoors' }]; }
  setWeather(key) { this.weatherKey = key; }
  timeOptions() { return [{ key: 'indoor', label: 'Arena lights' }]; }
  setTimeOfDay() { this.timeKey = 'indoor'; }
  setQuality(key) { this.qualityKey = LEVEL[key] ? key : this.qualityKey; this.governor?.setQuality(this.qualityKey); const Q = LEVEL[this.qualityKey]; this.pic.noAO = !Q.ao; if (this.pic.samples !== Q.samples) { this.pic.samples = Q.samples; this.pic.free(); } this._resize(); }
  setGfx(g = {}) { this.gfx = { ...g }; this.governor?.setTarget(this.gfx.fps || 0); this.governor?.setForced(this.gfx.autoRes === false ? this.gfx.res : null); }
  setCamera(key) { this.camKey = CAMERAS[key] ? key : DEFAULT_CAMERA; this._camInit = false; this.tvView = key === 'tv'; this.director.set(this.tvView); }
  /** After a finish: the television's cameras for some seconds before the summary. → how many (0: none; js/app/offline-ui.js) */
  finishShots() { if (this.director.mode === 'tv') return 4; this.director.finish(); return this.director.left; }
  start() { if (this.running || this.disposed) return; this.running = true; this._last = performance.now(); this._raf = requestAnimationFrame(this._frame); }
  stop() { this.running = false; cancelAnimationFrame(this._raf); }
  renderOnce() { const r = this.running; this.running = true; this._frame(performance.now()); this.running = r; cancelAnimationFrame(this._raf); }
  readiness() {
    const steps = [{ key: 'arena', label: 'Arena', p: !this._built ? 0 : this._light === 'loading' || this._cars === 'loading' ? .6 : 1 }, { key: 'riders', label: 'Rider', p: this._riderModel !== 'loading' ? 1 : 0 }].map((s) => ({ ...s, done: s.p >= 1 }));
    return { ready: steps.every((s) => s.done), failed: !this._built, progress: steps.reduce((a, s) => a + s.p, 0) / steps.length, steps };
  }
  togglePerf(on, place) {
    this.perf ||= new PerfMonitor(this.renderer, this.container, () => ({ route: 'Velodrome', quality: this.qualityKey, ...this.pic.info }), place);
    return this.perf.toggle(on);
  }
  /** The ground under (x, z): the floor (the camera's floor — the track's own is surfaceAt). */
  heightAt() { return 0; }

  // ---------- where things are ----------
  /** A route metre p (the ride's: flat), lane (× 7 m, + right) → the pose on the boards. */
  _place(p, lane, out) {
    const s = p * this.k, d = lane * ARENA.laneM;
    const a = surfaceAt(s - 1, d, _a), b = surfaceAt(s + 1, d, _b), c = surfaceAt(s, d, _c), t = trackAt(s, _t);
    out.pos.set(c.x, c.y + .02, c.z);
    out.fwd.set(b.x - a.x, b.y - a.y, b.z - a.z).normalize();
    out.flat.set(t.hx, 0, t.hz);
    return out;
  }

  // ---------- the frame ----------
  _frame(now) {
    if (!this.running) return;
    this._raf = requestAnimationFrame(this._frame);
    const cap = this._preload ? 0 : this.gfx?.fps || 0;   // (not behind the loader)
    if (cap && now - (this._lastDraw || 0) < 1000 / cap - 2) return;
    this._lastDraw = now; this._frames = (this._frames || 0) + 1;
    this.perf?.begin(now);
    const dt = Math.min(1, (now - this._last) / 1000); this._last = now;
    if (!this._preload && !(typeof document !== 'undefined' && document.hidden) && this.sharp.step(dt, this._sharpOn, 1 / (this.gfx?.fps || 60))) this._resize(); this.governor?.sample(dt * 1000, dt, true); if (this.tv && !this.slow) this._watch(dt);
    const src = this.source ? this.source() : { pos: 0, speed: 0, cadence: 0 };
    const total = this.route.total || LAP_M;
    // (the lap wraps: the follow works on the unwrapped distance, then wraps)
    let x = this.p + (src.speed || 0) * dt, target = src.pos || 0;
    while (target - x > total / 2) target -= total; while (x - target > total / 2) target += total;
    const err = target - x;
    x = Math.abs(err) > 60 ? target : x + err * Math.min(1, dt * 1.5);
    this.p = ((x % total) + total) % total;
    const out = this._pose ||= { pos: new THREE.Vector3(), fwd: new THREE.Vector3(), flat: new THREE.Vector3() };
    this._place(this.p, RIDER_LANE, out);
    this.crank += ((this._cad = turnCadence(this._cad, src.cadence, dt)) / 60) * Math.PI * 2 * dt;
    this.rider.update(out.pos, out.fwd, this.crank, src.speed || 0, Math.min(dt, .1), src);
    this._rideSpeed = src.speed || 0;
    this._lean = stepLean(this._lean || 0, this._leanAt(this.p, src.speed || 0), Math.min(dt, .1));
    this.rider.setLean?.(this._lean);
    this._updatePacer(dt);
    this._updateGhost(dt);
    this._updateRace(dt);
    this._updateArena(dt, src);
    { const D = this.director, A = D.mode ? D.aim(this.p * this.k, out.pos, src.speed || 0, Math.min(dt, .1)) : null; if (A) this.winSwing = null; else { this.winSwing?.before(this.camera); this._updateCamera(out.pos, out.flat, out.fwd, dt); this.winSwing?.after(this.camera, this.camTarget, out.pos, dt); } this._lens(A, src.speed || 0, dt, out); } this._updateLife();
    const rp = this.rider.group.position;
    const at = snapShadowBox(rp, this.sunDir, this.sun.shadow.camera.right, this.sun.shadow.mapSize.x, this._shadowAt ||= new THREE.Vector3());
    this._caveShade(rp); this.sun.position.copy(at).addScaledVector(this.sunDir, 60); this.sun.target.position.copy(at); this.sun.target.updateMatrixWorld();
    if (this._preload && this._frames % 4) return;
    this._draw();
    this.perf?.end(performance.now());
  }
  /** The lens: from some 38 km/h what stands still begins to streak past, fully at 60 (the setting "Motion blur"; the same at any frame rate: a shutter of a fortieth of a second); on the
   *  television's cameras the rest goes soft (js/engine/post.js). A: the director's focus, or null on the usual camera. */
  _lens(A, v, dt, out) {
    const Z = this.pic.lens; if (!Z) return; const k = Math.max(0, Math.min(1, (v - 10.5) / 6.2)), fast = k * k * (3 - 2 * k), off = this.gfx.motionBlur === false || this.slow || still(), jump = this.director.cut || this._wasTv !== !!A; this._wasTv = !!A;
    Z.streak = off || jump || this.winSwing?.on || dt <= 0 || dt > .2 ? 0 : Math.min(2.2, .025 / dt) * (A ? Math.max(fast, .5 * Math.min(1, v / 6)) : fast); Z.aper = A && !this.slow ? A.aper : 0; Z.focus = A?.focus ?? 5; Z.rider.set(out.pos.x, out.pos.y, out.pos.z, 1.15); this.fast = off ? 0 : fast;
  }
  /** The broadcast picture: who rides near you, drawn from under the boards, for the varnish to mirror (boards.js SELF). The boards are taken as flat where you are, square to the banking. */
  _reflect() {
    const w = this.pic.w >> 1, h = this.pic.h >> 1; if (!this.tv || this.slow || this.pic.noAO || w < 8) { SELF.uSelfOn.value = 0; return; }
    if (!this._me || this._me.width !== w || this._me.height !== h) { this._me?.dispose(); this._me = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, samples: 2, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter }); this._mc = new THREE.PerspectiveCamera(); this._mc.layers.set(MIRRORED); this.scene.traverse((o) => { if (o.isLight) o.layers.enable(MIRRORED); }); }
    if (this._frames % 15 === 1 || !this._mirrored) { this._mirrored = true; for (const q of [this.rider, this.pacer, ...(this.raceRiders?.pool || []).map((x) => x.model)]) q?.group?.traverse((o) => { if (o.isMesh && o.name !== 'rider-ground-shadow') o.layers.enable(MIRRORED); }); }
    const s = this.p * this.k, a = surfaceAt(s - .6, -.5, {}), b = surfaceAt(s + .6, -.5, {}), d = surfaceAt(s, .7, {}), P = this._mp ||= { n: new THREE.Vector3(), o: new THREE.Vector3(), x: new THREE.Vector3(), y: new THREE.Vector3(), t: new THREE.Vector3(), up: new THREE.Vector3() }; P.x.set(b.x - a.x, b.y - a.y, b.z - a.z); P.y.set(d.x - a.x, d.y - a.y, d.z - a.z); P.n.crossVectors(P.y, P.x).normalize(); if (P.n.y < 0) P.n.negate(); P.o.set(d.x, d.y, d.z).addScaledVector(P.n, .012);
    const c = this.camera, m = this._mc, side = P.t.copy(c.position).sub(P.o).dot(P.n); if (side < .1) { SELF.uSelfOn.value = 0; return; } c.updateMatrixWorld(); const flip = (v, dir) => v.addScaledVector(P.n, -2 * (dir ? v.dot(P.n) : v.dot(P.n) - P.o.dot(P.n)));
    m.fov = c.fov; m.aspect = c.aspect; m.near = c.near; m.far = 60; m.position.copy(flip(P.x.copy(c.position))); P.up.set(0, 1, 0).applyQuaternion(c.quaternion); flip(P.up, true); m.up.copy(P.up); c.getWorldDirection(P.t); flip(P.t, true); m.lookAt(P.t.add(m.position)); m.updateProjectionMatrix(); m.updateMatrixWorld(); SELF.uSelfVP.value.multiplyMatrices(m.projectionMatrix, m.matrixWorldInverse);
    const r = this.renderer, was = r.getRenderTarget(), sh = r.shadowMap.autoUpdate, bg = this.scene.background, cc = r.getClearColor(_col).clone(), ca = r.getClearAlpha(), tm = r.toneMapping; r.shadowMap.autoUpdate = false; r.toneMapping = THREE.NoToneMapping; this.scene.background = null; r.setClearColor(0x000000, 0); r.setRenderTarget(this._me); r.clear(); r.render(this.scene, m); r.setRenderTarget(was); r.setClearColor(cc, ca); this.scene.background = bg; r.shadowMap.autoUpdate = sh; r.toneMapping = tm; SELF.uSelf.value = this._me.texture; SELF.uSelfOn.value = 1;
  }
  /** Under the bridge only what is in the tunnel throws a shadow there (the barriers of the way overhead drew a stripe across it). */
  _caveShade(p) { const c = this.sun.shadow.camera, inside = Math.abs(p.x * LOWER.x + p.z * LOWER.z) < TUNNEL.halfM + 3 && Math.abs(p.x * LOWER.rx + p.z * LOWER.rz) < TUNNEL.halfW, near = inside ? 60 - (TUNNEL.ceiling - p.y) * this.sunDir.y : 20; if (Math.abs(c.near - near) > .5) { c.near = near; c.updateProjectionMatrix(); } }
  /** The lean: the turn's (from the speed) or, on the banking, square to the boards — whichever is more. */
  _leanAt(p, speed) {
    const tmp = this._leanTmp ||= { pos: new THREE.Vector3(), fwd: new THREE.Vector3(), flat: new THREE.Vector3() };
    const L = leanAlong((q) => this._place(q, RIDER_LANE, tmp), p, speed);
    const b = bankAt(p * this.k);
    return Math.abs(L) > b.bank ? L : b.turn * b.bank;
  }
  _updatePacer(dt) {
    const src = this.pacerSource?.() || null;
    if (!src) { if (this.pacer) this.pacer.group.visible = false; return; }
    if (!this.pacer && !this._pacerLoading) {
      this._pacerLoading = true;
      loadRider().then((m) => { if (this.disposed) { m.dispose(); return; } m.group.name = 'pacer'; this.pacer = m; dressFor(m.group, { cast: true }); this.scene.add(m.group); }).catch(() => {});
      return;
    }
    if (!this.pacer) return;
    const total = this.route.total || LAP_M, o = this._pacerPose ||= { pos: new THREE.Vector3(), fwd: new THREE.Vector3(), flat: new THREE.Vector3() };
    this._place((((src.pos || 0) % total) + total) % total, PACER_LANE, o);
    this._pacerCrank = (this._pacerCrank || 0) + ((src.cadence || 0) / 60) * Math.PI * 2 * dt;
    this.pacer.group.visible = true;
    this.pacer.update(o.pos, o.fwd, this._pacerCrank, src.speed || 0, Math.min(dt, .1), src);
    this.pacer.setLean?.(this._leanAt(src.pos || 0, src.speed || 0));
  }
  /** [1.6.1] The field drawn round the track (the road worlds' RaceRiders; the lanes: laneM). */
  _updateRace(dt) {
    const field = this.raceSource?.() || null;
    if (!field?.length) { if (this.raceRiders) { this.raceRiders.dispose(); this.raceRiders = null; } return; }
    if (this.raceRiders && this.raceRiders.capacity < field.length) { this.raceRiders.dispose(); this.raceRiders = null; }
    this.raceRiders ||= new RaceRiders(this, { capacity: field.length, near: RACE_NEAR[this.qualityKey] ?? 8, shadows: false, loadRider });
    this._dressRace();
    const total = this.route.total || LAP_M, wrap = (x) => ((x % total) + total) % total;
    this.raceRiders.tick(dt, field.map((f) => ({ ...f, pos: wrap(f.pos) })), (p, lane, out) => this._place(wrap(p), lane, out), (cur, target, speed, t) => {
      let x = cur + speed * t, err = target - wrap(x);
      if (err > total / 2) err -= total; if (err < -total / 2) err += total;
      return wrap(Math.abs(err) > 60 ? target : x + err * Math.min(1, t * 1.5));
    });
  }
  /** The bunch's models and figures come in one by one: each dressed for the hall as it arrives. */
  _dressRace() { const R = this.raceRiders; for (const q of R.pool) dressFor(q.model.group); for (const m of new Set((R.far?.bands || []).map((b) => b.material))) if (!m.userData.hall) { m.userData.hall = 1; indoor(m, { key: 'bunch' }); m.needsUpdate = true; } }
  _updateGhost(dt) {
    const src = this.ghostSource?.() || null;
    if (!src && !this.ghost) return;
    this.ghost ||= new GhostRider(this, { loadRider });
    const total = this.route.total || LAP_M;
    this.ghost.tick(dt, src && { ...src, pos: ((src.pos % total) + total) % total }, (p, lane, out) => this._place(p, lane, out),
      (cur, target, speed, t) => { const x = cur + speed * t, err = target - x; return Math.abs(err) > 60 ? target : x + err * Math.min(1, t * 1.5); });
  }
  /** [1.5.0] The arena's live parts: the screens and the lap board (redrawn every few frames), the pacer lights, the trail; the light, the crowd, the infield. */
  _updateArena(dt, src) {
    const A = this.arenaSrc, K = this.kit; if (!K) return; const step = Math.min(dt, .1), r = this.rider.group.position;
    K.lapBoard.tick(dt);
    // (the boards take turns, two frames apart: never two sheets sent to the graphics card in one frame)
    if (A && this._frames % 2 === 1) { const turn = (this._frames % ARENA_KIT.screen.every) >> 1; try { if (!turn || !this._board) this._board = A.board?.() || {}; const b = this._board; if (turn === 0) K.screen.draw(b); else if (turn === 1) K.band.draw(b); else { K.lapBoard.draw(A.lapBoard?.() || {}); K.portal.draw(b.big || 'BIKEFREE', b.gate || 'VELODROME', this.show.gala > .5); } } catch (err) { this.log('3d', `Velodrome board: ${err.message}`, 'debug'); A.board = null; } }
    const pc = A?.pacer?.(); K.pacer.set(pc ? pc.pos * this.k : null);
    this._ridden = (this._ridden || 0) + Math.max(0, (src.speed || 0) * dt); K.trail.update(this.p * this.k, this._ridden, A?.trail?.() ?? null);
    // the light eases to what the session asks for
    let want, now = {}; try { now = A?.session?.() || {}; want = showFor({ ...now, ...(this._mood === 'spot' ? { test: true } : {}) }); } catch { want = SHOW.calm; } this.want = want.mood; easeShow(this.show, want, step);
    HALL.uHouse.value = this.show.house; HALL.uSpotK.value = this.show.spot; HALL.uGala.value = this.show.gala; HALL.uHallT.value = (HALL.uHallT.value + step) % 1000; HALL.uHallRider.value.copy(r);
    this.lamp.color.set('#fff0d8').multiplyScalar(.35 + 3.4 * this.show.house); this.boards.uniforms.uLampOn.value = 1;
    this._cheerT = Math.max(0, (this._cheerT || 0) - dt); const roar = this._roarTo = this._cheerT > 0 ? 1 : want.mood === 'last' ? .72 : want.mood === 'test' ? 0 : .05 + .5 * (want.heat || 0); this.roar += Math.max(-step * .35, Math.min(step * .8, roar - this.roar));
    this._tunnel(step, r); this._follow(r, step); K.show.flash(step, () => nextFlash(want, { cheer: this._cheerT > 0, workout: !!now.workout || this._mood === 'spot', off: this.gfx.flashes === false || still() }), this.camera);
    K.show.tick(step, this.show, this._cheerT > 0 ? 1 : 0); K.dress.tick(step); K.band.tick(step); this._life = step;
  }
  /** The broadcast picture on a computer it is too much for: fewer than some 45 frames a second for most of eight seconds and the costly parts stand still, for this ride: the mirror. */
  _watch(dt) { if (document.hidden || dt > .25 || this._preload || this.gfx?.fps === 30 || this._frames < 240) { this._late = 0; return; } this._late = Math.max(0, (this._late || 0) + (dt > .0222 ? dt : -dt * 1.5)); if (this._late < 8) return; this.slow = true; this.boards.still = true; this.log('3d', 'Velodrome: frames run slow, the broadcast picture eased', 'info'); }
  /** In the tunnel a light runs ahead of you to its far end, and the picture opens a little to the dark: so the finish straight comes up bright as you come out. */
  _tunnel(dt, r) {
    const a = r.x * LOWER.x + r.z * LOWER.z, low = Math.abs(r.x * LOWER.rx + r.z * LOWER.rz) < TUNNEL.halfW && r.y < 1.5, dir = Math.sign(trackAt(this.p * this.k).hx * LOWER.x + trackAt(this.p * this.k).hz * LOWER.z) || 1, q = a * dir, L = TUNNEL.halfM, ease = (x, y, v) => { const t = Math.max(0, Math.min(1, (v - x) / (y - x))); return t * t * (3 - 2 * t); };
    HALL.uTunRun.value.set(a + dir * (5 + 13 * ease(-L - 12, L, q)), low ? dir * ease(-L - 16, -L - 2, q) * (1 - ease(L - 4, L + 6, q)) : 0);
    const c = this.camera.position, ca = Math.abs(c.x * LOWER.x + c.z * LOWER.z), inside = low && ca < L ? 1 : 0; this.eye = (this.eye || 0) + (inside - (this.eye || 0)) * (1 - Math.exp(-dt / (inside ? .7 : 1.0))); this.pic.m.final.uniforms.uExp.value = LOOK.exp * (1 + .30 * this.eye);
  }
  /** The follow spots: two beams from under the roof that meet at you; in the broadcast picture the first is a true light with its shadow. */
  _follow(r, dt) {
    const F = this._spots ||= [new THREE.Vector3(), new THREE.Vector3()], to = this._spotAt ||= new THREE.Vector3().copy(r), t = trackAt(this.p * this.k), k = this.show.spot * (1 - (this.eye || 0)); to.lerp(r, to.distanceTo(r) > 12 ? 1 : 1 - Math.exp(-dt * 14));
    // (ahead on the one side, behind on the other: the bars, the wheels and he himself lie long on the boards)
    F[0].set(r.x + t.hx * 7 - t.hz * 8, 18.6, r.z + t.hz * 7 + t.hx * 8); F[1].set(r.x + t.hx * 10 + t.hz * 9, 18.6, r.z + t.hz * 10 - t.hx * 9); this.kit.show.follow(to, F, .42 * k * (1 + .5 * this.show.gala));
    if (this.spot) { this.spot.position.copy(F[0]); this.spot.target.position.set(to.x, to.y + .6, to.z); this.spot.target.updateMatrixWorld(); this.spot.intensity = 1500 * k * (F[0].distanceTo(to) / 21) ** 2; this.spot.shadow.autoUpdate = k > .01; }
  }
  /** The people, once the camera is where it will be. */
  _updateLife() { inView.frame(this.camera); if (this._frames % 20 === 0) for (const r of [this.rider, this.pacer]) dressFor(r?.group, { cast: true });   // (his track bike's parts come in after him)
    if (this.crowd) this.crowd.busy = !!this.raceRiders;   // (a bunch on the boards costs a lot by itself: the stands go down a level sooner)
    this.crowd?.tick(this._life || 0, this.camera, this.rider.group.position, this._roarTo ?? 0, this.want === 'test' ? .35 : 1, reachAt(this.p * this.k)); this.infield?.tick(this._life || 0, this.camera); }
  _updateCamera(riderPos, flat, fwd, dt) {
    let K = CAMERAS[this.camKey] || CHASE;
    // ([1.5.0] a phone held upright: higher and a little further back, so the banking reads)
    if (this.camera.aspect < 1) K = { ...K, up: K.up + 1.3, back: K.back + 1.8, lookUp: K.lookUp - .3, fov: Math.max(K.fov, 62) };
    const _v = this._cv ||= new THREE.Vector3(), UP = this._up ||= new THREE.Vector3(0, 1, 0);
    const pos = _v.copy(riderPos).addScaledVector(flat, -K.back).addScaledVector(UP, K.up);
    const look = (this._look ||= new THREE.Vector3()).copy(riderPos).addScaledVector(fwd, K.ahead).addScaledVector(UP, K.lookUp);
    // (the camera's floor: the boards behind the rider — up the bridge's ramps, and the banking's)
    const floor = surfaceAt(this.p * this.k - K.back, RIDER_LANE, _a).y + K.ground;
    if (pos.y < floor) pos.y = floor;
    // (faster: the view a little wider, for the cameras that do so on the road too)
    const fov = K.fov + (K.speedFov || 0) * .5 * (this.fast || 0); this._fov = this._camInit ? this._fov + (fov - this._fov) * (1 - Math.exp(-Math.min(dt, .1) * 2.5)) : fov; if (Math.abs(this.camera.fov - this._fov) > .01) { this.camera.fov = this._fov; this.camera.updateProjectionMatrix(); }
    if (!this._camInit) { this.camera.position.copy(pos); this.camTarget.copy(look); this._camInit = true; this._chaseOff = null; }
    else lockedChase(this, riderPos, pos, look, dt, K.back, () => floor);
    // (and the boards' hum in it: a few millimetres)
    if (K.buzz && this.fast) { const q = this._buzz = (this._buzz || 0) + Math.min(dt, .05), e = K.buzz * .45 * this.fast; this.camera.position.y += e * (Math.sin(q * 71) * .6 + Math.sin(q * 113 + 1) * .4); this.camera.position.x += e * .5 * Math.sin(q * 89 + 2); }
    this.camera.lookAt(this.camTarget);
  }
  _draw() { this._drewOnce = true; this._reflect(); this.pic.render(this.scene, this.camera, this._frames / 60); this.boards?.seen(this.pic, this.camera); }

  // ---------- the arena ----------
  _build() {
    const low = this.qualityKey === 'low' || MOBILE, g = this.group, ads = this.ads = adSheet(), scr = bigScreen(), solid = buildMaterial({ rough: .8, wash: .8, key: 'stand', house: .78 }), body = buildMaterial({ rough: .62, wash: .45, key: 'body' });
    stands(g, solid); this.sheets = banners(g, { low }); this.lamp = shell(g, { low }).lamp; g.add(floor(ads, { tv: this.tv }));
    const T = this.boards = boards({ low, ads, tv: this.tv, screens: SCREENS.map((q) => ({ ...q, map: scr.map })) }); g.add(T.mesh, this._barrier = barriers(ads)); if (low) this._barrier.castShadow = false;   // (Light and phones: the riders' shadows alone)
    const B = new Build(); bridge(B); g.add(B.mesh(body, 'velodrome-bridge'));
    this.crowd = new HallCrowd(g, { quality: low ? 'low' : this.qualityKey, renderer: this.renderer }); this.infield = new Infield(g, ads, { quality: low ? 'low' : this.qualityKey, loadRider }); if (this.infield.ready) { this._cars = 'loading'; this.infield.ready.then(() => { this._cars = 'ok'; }); }
    // [1.5.0] the arena's kit: markings, the screens, the lap board, the pacer lights, the power trail, flags and banners; the show's light
    const lb = lapBoard(), pl = pacerLights(), trail = powerTrail(), dress = dressing(), show = lightShow({ low }), gate = portal(), strip = band(SIDE.finish.tint); this.kit = { screen: scr, band: strip, lapBoard: lb, pacer: pl, trail, dress, show, portal: gate };
    g.add(markings(), scr.group, lb.group, pl.mesh, trail.mesh, dress.group, show.group, gate.mesh, strip.mesh); dress.set({}); this._solid = [solid, body];
  }

  dispose() {
    this._kitOff?.(); this._me?.dispose(); SELF.uSelfOn.value = 0;
    this.stop(); this.disposed = true;
    this._ro?.disconnect();
    this.pic?.dispose(); this.env?.dispose(); this.crowd?.dispose(); this.infield?.dispose(); this.boards?.dispose(); this.ads?.dispose(); this.sheets?.dispose(); inView.frame(null);
    this.rider?.dispose?.(); this.pacer?.dispose?.(); this.ghost?.dispose(); this.raceRiders?.dispose();
    for (const k of Object.values(this.kit || {})) k.dispose?.();
    this.sun?.shadow?.map?.dispose(); this.spot?.shadow?.map?.dispose(); HALL.uSpotOwn.value = 0; HALL.uTunRun.value.set(0, 0);
    teardownWorld(this.renderer, this.scene);
  }
}
const still = () => typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches;
const MIRRORED = 5, _col = new THREE.Color();   // (the layer of whoever the varnish mirrors)
const _a = {}, _b = {}, _c = {}, _t = {};

/** Out of the tunnel and up to the line the wave runs far ahead of you: the roar of the finish straight. */
const reachAt = (s) => { const u = ((s - (LAP_M - 24)) % LAP_M + LAP_M) % LAP_M; return u < 112 ? 2.3 : 1; };
/** A box rider until the model loads. */
function standIn() {
  const group = new THREE.Group(); group.name = 'rider';
  const m = new THREE.Mesh(new THREE.BoxGeometry(.4, 1.5, 1.6), indoor(new THREE.MeshStandardMaterial({ color: '#ff7a1a' }), { key: 'model' })); m.position.y = .75; m.castShadow = true; group.add(m);
  const t = new THREE.Vector3();
  return { group, update(pos, fwd) { group.position.copy(pos); group.lookAt(t.copy(pos).add(fwd)); }, setLean(r) { m.rotation.z = r || 0; }, dispose() { m.geometry.dispose(); m.material.dispose(); } };
}
export { TRACK };
