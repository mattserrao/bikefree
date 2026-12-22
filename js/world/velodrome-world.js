// [1.4.0] The velodrome's world (owner: "FTP course: figure 8 with banked tracks. Stadium?" — an indoor
// velodrome-style arena, a lap of about 1 km, one straight over the other on a bridge "flat in game with no grade",
// wooden floors, the ramps down and up gradual). The track is js/velodrome/track.js; this draws it in its hall — the
// wooden boards (banked in both bends), the bridge, the infield's floor, the stands and their crowd, the roof's
// trusses and lights — and rides the rider (and the pacer and the ghost) round it. The ride's route is flat: the
// bridge's rise is drawn, never felt.
//
// The app's World API, as js/world/endless-world.js has it.
import * as THREE from '../../vendor/three.js';
import { createRenderer, pixelRatioFor, QualityGovernor, teardownWorld, snapShadowBox } from './render-core.js';
import { lockedChase, CAMERAS, CHASE, DEFAULT_CAMERA } from './pose.js';
import { loadRider, RIDER_RIM } from './rider.js';
import { wearPlayerKit } from '../kit/current.js';
import { drawFrame, shadowFor, disposeFrame } from './pipeline.js';
import { GhostRider } from './toolbox/life/ghost-rider.js';
import { RaceRiders, RACE_NEAR } from './toolbox/life/race-riders.js';   // [1.6.1] a race on the boards (a tour's velodrome stage)
import { litMaterial } from './toolbox/materials/lit.js';
import { leanAlong, stepLean } from './toolbox/core/road-frame.js';
import { PerfMonitor } from './perf.js';
import { MOBILE } from './graph/device.js';
import { trackAt, surfaceAt, bankAt, TRACK, LAP_M, FINISH_S, BRIDGE_S } from '../velodrome/track.js';
import { bigScreen, lapBoard, markings, pacerLights, powerTrail, dressing, adColors, ARENA_KIT } from './velodrome-arena.js';   // [1.5.0]

export const ARENA = {
  hall: { x: 232, z: 100, h: 24 },   // the hall's half length, half width and height (m)
  stands: { rows: 14, rise: .42, depth: .8, from: 82, ends: 214 },   // the stands: rows up from the hall's floor, from z = ±82 and x = ±214
  crowd: .38,                          // the share of seats taken
  laneM: 7,                            // a lane of 1 is 7 m (the road worlds' road width: the ghost's and the pacer's lanes)
  span: 14,                            // the bridge's clear span: ±14 m of the crossing (the lower straight's way under)
  deck: .7,                            // the bridge deck's depth
};
const RIDER_LANE = 0, PACER_LANE = .2;

export class VelodromeWorld {
  constructor(container, base, opts = {}) {
    this.container = container; this.route = base; this.velodromeWorld = true;
    this.log = opts.log || (() => {});
    this.path = null; this.areaSet = null;
    this.qualityKey = ['low', 'balanced', 'high'].includes(opts.quality) ? opts.quality : MOBILE ? 'low' : 'balanced';
    this.startQuality = this.qualityKey;
    this.weatherKey = 'clear'; this.timeKey = 'indoor';
    this.p = 0; this.crank = 0; this.running = false; this.source = null; this.pacerSource = null; this.ghostSource = null;
    this.gfx = {}; this.k = base.trackScale || 1;

    this.renderer = createRenderer({ container, quality: this.qualityKey, antialias: MOBILE ? undefined : false });
    this.renderer.shadowMap.enabled = this.qualityKey !== 'low';
    this.renderer.shadowMap.type = THREE.PCFShadowMap;
    this.governor = new QualityGovernor({ quality: this.qualityKey, onScale: () => this.setQuality() });
    this.scene = new THREE.Scene();
    this.scene.background = new THREE.Color('#1b1f27');
    this.camera = new THREE.PerspectiveCamera(60, 1, 0.3, 900);
    this.camTarget = new THREE.Vector3(); this._camInit = false; this.camKey = DEFAULT_CAMERA;
    // the hall's light: the roof's rows of lamps (a high key straight down, the hemisphere's fill warm off the wood)
    this.hemi = new THREE.HemisphereLight('#f4f1ea', '#8a6234', 1.15);
    this.sun = new THREE.DirectionalLight('#fff6e8', 1.9);
    this.sunDir = new THREE.Vector3(.22, 1, .16).normalize();
    this.fill = new THREE.DirectionalLight('#cfe0ff', .35); this.fill.position.set(-.4, .6, -.7);
    if (this.renderer.shadowMap.enabled) {
      this.sun.castShadow = true;
      const S = shadowFor(MOBILE ? 'low' : this.qualityKey), sh = this.sun.shadow;
      const ms = MOBILE ? 1024 : Math.min(S.size, 2048);   // ([1.5.0] lighter on a phone)
      sh.mapSize.set(ms, ms); sh.radius = S.radius; sh.bias = -0.0002; sh.normalBias = 0.03;
      Object.assign(sh.camera, { near: 20, far: 100, left: -24, right: 24, top: 24, bottom: -24 }); sh.camera.updateProjectionMatrix();
    }
    this.scene.add(this.hemi, this.sun, this.sun.target, this.fill);
    this.renderer.toneMappingExposure = 1;
    RIDER_RIM.value.set('#fff1dc');

    this.group = new THREE.Group(); this.group.name = 'Velodrome'; this.scene.add(this.group);
    this._built = false;
    try { this._build(); this._built = true; } catch (err) { this.log('3d', `Velodrome: ${err.message}`, 'error'); }

    this.rider = standIn(); this.scene.add(this.rider.group); this._riderModel = 'loading';
    loadRider().then((r) => { this._riderModel = 'ok'; if (this.disposed) { r.dispose(); return; } this.scene.remove(this.rider.group); this.rider.dispose?.(); this.rider = r; this._kitOff = wearPlayerKit(() => this.rider); this.scene.add(r.group); })
      .catch((err) => { this._riderModel = 'failed'; this.log('3d', `Using the simple rider: ${err.message}`, 'debug'); });

    this._resize = () => {
      const w = container.clientWidth || 1, h = container.clientHeight || 1;
      this.renderer.setPixelRatio(pixelRatioFor(this.qualityKey, this.governor?.scale ?? 1, w, h));
      this.renderer.setSize(w, h, false);
      this.post?.setSize(w * this.renderer.getPixelRatio(), h * this.renderer.getPixelRatio());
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
   *  pacer() → { pos (route metres) } | null, trail() → the power's colour | null }. */
  setArena(src = {}) { this.arenaSrc = src; }
  /** [1.5.0] The flags under the roof (SVGs) and your team (its name and colours) on the banners and the barrier's ads. */
  setDress(d = {}) {
    if (!this.kit) return;
    this.kit.dress.set(d);
    if (this._barrier) { const old = this._barrier.geometry; this._barrier.geometry = barrierGeometry(adColors(d.team)); old.dispose(); }
  }
  /** [1.5.0] 'spot': the FTP test's hall — the lights down, a spotlight on you; 'normal': the arena lit. */
  setMood(m) {
    if (m === this._mood || !this._built) return;
    this._mood = m;
    const spot = m === 'spot';
    this.hemi.intensity = spot ? .38 : 1.15; this.sun.intensity = spot ? .7 : 1.9; this.fill.intensity = spot ? .1 : .35;
    this.mats.lamp.color.set('#fff4de').multiplyScalar(spot ? .6 : 3);
    this.spot.visible = spot;
  }
  /** [1.5.0] The crowd on its feet for a few seconds. */
  cheer() { this._cheerT = 6; }
  /** [1.5.0] The bell over the lap board (the last lap). */
  ringBell() { this.kit?.lapBoard.ring(); }
  setPath() {}
  setCourseMarks() {}
  emote(name) { return this.rider?.emote?.(name) || false; }
  setPreload(on) { this._preload = !!on; }
  warmUp() { const p = this._preload; this._preload = false; try { this.renderOnce(); } finally { this._preload = p; } }
  get waitingForArea() { return false; }
  get loading() { return 0; }
  weatherOptions() { return [{ key: 'clear', label: 'Indoors' }]; }
  setWeather(key) { this.weatherKey = key; }
  timeOptions() { return [{ key: 'indoor', label: 'Arena lights' }]; }
  setTimeOfDay() { this.timeKey = 'indoor'; }
  setQuality(key) { this.qualityKey = key || this.qualityKey; this.governor?.setQuality(this.qualityKey); this.renderer.setPixelRatio(pixelRatioFor(this.qualityKey, this.governor?.scale ?? 1)); this._resize(); }
  setGfx(g = {}) { this.gfx = { ...g }; this.governor?.setTarget(this.gfx.fps || 0); this.governor?.setForced(this.gfx.autoRes === false ? this.gfx.res : null); }
  setCamera(key) { this.camKey = CAMERAS[key] ? key : DEFAULT_CAMERA; this._camInit = false; }
  start() { if (this.running || this.disposed) return; this.running = true; this._last = performance.now(); this._raf = requestAnimationFrame(this._frame); }
  stop() { this.running = false; cancelAnimationFrame(this._raf); }
  renderOnce() { const r = this.running; this.running = true; this._frame(performance.now()); this.running = r; cancelAnimationFrame(this._raf); }
  readiness() {
    const steps = [{ key: 'arena', label: 'Arena', p: this._built ? 1 : 0 }, { key: 'riders', label: 'Rider', p: this._riderModel !== 'loading' ? 1 : 0 }].map((s) => ({ ...s, done: s.p >= 1 }));
    return { ready: steps.every((s) => s.done), failed: !this._built, progress: steps.reduce((a, s) => a + s.p, 0) / steps.length, steps };
  }
  togglePerf(on, place) {
    this.perf ||= new PerfMonitor(this.renderer, this.container, () => ({ route: 'Velodrome', quality: this.qualityKey }), place);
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
    this.governor?.sample(dt * 1000, dt, true);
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
    this.crank += ((src.cadence || 0) / 60) * Math.PI * 2 * dt;
    this.rider.update(out.pos, out.fwd, this.crank, src.speed || 0, Math.min(dt, .1), src);
    this._rideSpeed = src.speed || 0;
    this._lean = stepLean(this._lean || 0, this._leanAt(this.p, src.speed || 0), Math.min(dt, .1));
    this.rider.setLean?.(this._lean);
    this._updatePacer(dt);
    this._updateGhost(dt);
    this._updateRace(dt);
    this._updateArena(dt, src);
    this._updateCamera(out.pos, out.flat, out.fwd, dt);
    const rp = this.rider.group.position;
    const at = snapShadowBox(rp, this.sunDir, this.sun.shadow.camera.right, this.sun.shadow.mapSize.x, this._shadowAt ||= new THREE.Vector3());
    this.sun.position.copy(at).addScaledVector(this.sunDir, 60); this.sun.target.position.copy(at); this.sun.target.updateMatrixWorld();
    if (this._preload && this._frames % 4) return;
    this._draw();
    this.perf?.end(performance.now());
  }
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
      loadRider().then((m) => { if (this.disposed) { m.dispose(); return; } m.group.name = 'pacer'; this.pacer = m; this.scene.add(m.group); }).catch(() => {});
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
    const total = this.route.total || LAP_M, wrap = (x) => ((x % total) + total) % total;
    this.raceRiders.tick(dt, field.map((f) => ({ ...f, pos: wrap(f.pos) })), (p, lane, out) => this._place(wrap(p), lane, out), (cur, target, speed, t) => {
      let x = cur + speed * t, err = target - wrap(x);
      if (err > total / 2) err -= total; if (err < -total / 2) err += total;
      return wrap(Math.abs(err) > 60 ? target : x + err * Math.min(1, t * 1.5));
    });
  }
  _updateGhost(dt) {
    const src = this.ghostSource?.() || null;
    if (!src && !this.ghost) return;
    this.ghost ||= new GhostRider(this, { loadRider });
    const total = this.route.total || LAP_M;
    this.ghost.tick(dt, src && { ...src, pos: ((src.pos % total) + total) % total }, (p, lane, out) => this._place(p, lane, out),
      (cur, target, speed, t) => { const x = cur + speed * t, err = target - x; return Math.abs(err) > 60 ? target : x + err * Math.min(1, t * 1.5); });
  }
  /** [1.5.0] The arena's live parts: the big screen and the lap board (redrawn every few frames), the pacer lights, the trail, the spotlight, the crowd. */
  _updateArena(dt, src) {
    const A = this.arenaSrc, K = this.kit;
    if (!K) return;
    K.lapBoard.tick(dt);
    if (A && (this._frames % ARENA_KIT.screen.every) === 1) { try { K.screen.draw(A.board?.() || {}); K.lapBoard.draw(A.lapBoard?.() || {}); } catch (err) { this.log('3d', `Velodrome board: ${err.message}`, 'debug'); A.board = null; } }
    const pc = A?.pacer?.();
    K.pacer.set(pc ? pc.pos * this.k : null);
    this._ridden = (this._ridden || 0) + Math.max(0, (src.speed || 0) * dt);
    K.trail.update(this.p * this.k, this._ridden, A?.trail?.() ?? null);
    if (this.spot?.visible) { const r = this.rider.group.position; this.spot.position.set(r.x, r.y + 18, r.z); this.spot.target.position.copy(r); this.spot.target.updateMatrixWorld(); }
    this._cheerT = Math.max(0, (this._cheerT || 0) - dt);
    if (this.crowdU) { this.crowdU.uJump.value = Math.min(1, this._cheerT / 1.5); this.crowdU.uTime.value += dt; }
  }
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
    if (Math.abs(this.camera.fov - K.fov) > .01) { this.camera.fov = K.fov; this.camera.updateProjectionMatrix(); }
    if (!this._camInit) { this.camera.position.copy(pos); this.camTarget.copy(look); this._camInit = true; this._chaseOff = null; }
    else lockedChase(this, riderPos, pos, look, dt, K.back, () => floor);
    this.camera.lookAt(this.camTarget);
  }
  _draw() {
    this._drewOnce = true;
    drawFrame(this, { time: 'midday', sky: { air: 0, shafts: 0, flare: 0 }, baseY: -10, water: false, skipReflect: this.rider?.group ? [this.rider.group] : [] });
  }

  // ---------- the arena ----------
  _build() {
    const low = this.qualityKey === 'low';
    this.mats = {
      boards: litMaterial({ map: boardsTexture(), roughness: .42 }, 'paint'),
      floor: litMaterial({ map: floorTexture(), roughness: .5 }, 'paint'),
      body: litMaterial({ color: '#5d4630', roughness: .8, side: THREE.DoubleSide }),
      barrier: litMaterial({ vertexColors: true, roughness: .55, side: THREE.DoubleSide }),
      concrete: litMaterial({ color: '#8b8f96', roughness: .9, side: THREE.DoubleSide }),
      seat: litMaterial({ roughness: .6 }),
      crowd: litMaterial({ roughness: .8 }),
      wall: litMaterial({ color: '#2c3240', roughness: .9 }),
      steel: litMaterial({ color: '#4b5260', roughness: .5, metalness: .4 }),
      lamp: new THREE.MeshBasicMaterial({ color: new THREE.Color('#fff4de').multiplyScalar(3) }),
      line: litMaterial({ color: '#f6f6f2', roughness: .5, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }),
    };
    const add = (geo, mat, name, { cast = false, receive = true } = {}) => { const m = new THREE.Mesh(geo, mat); m.name = name; m.castShadow = cast; m.receiveShadow = receive; m.matrixAutoUpdate = false; m.updateMatrix(); this.group.add(m); return m; };
    add(trackGeometry(), this.mats.boards, 'velodrome-track');
    add(skirtGeometry(), this.mats.body, 'velodrome-track-body');
    this._barrier = add(barrierGeometry(adColors(null)), this.mats.barrier, 'velodrome-barriers');
    add(bridgeGeometry(), this.mats.concrete, 'velodrome-bridge');
    add(finishLine(), this.mats.line, 'velodrome-finish-line');
    const H = ARENA.hall;
    add(new THREE.PlaneGeometry(2 * H.x, 2 * H.z).rotateX(-Math.PI / 2).translate(0, -.02, 0), this.mats.floor, 'velodrome-floor');
    add(hallGeometry(), this.mats.wall, 'velodrome-hall', { receive: false });
    const seats = stands(low || MOBILE), s = new THREE.InstancedMesh(seats.geo, this.mats.seat, seats.n);
    s.name = 'velodrome-seats'; seats.fill(s); this.group.add(s);
    add(seats.steps, this.mats.concrete, 'velodrome-terraces');
    const crowd = people(seats.spots, low || MOBILE), c = new THREE.InstancedMesh(crowd.geo, this.mats.crowd, crowd.n);
    c.name = 'velodrome-crowd'; crowd.fill(c); this.group.add(c);
    // ([1.5.0] the roar: the crowd up on its feet, each at its own beat)
    this.crowdU = { uJump: { value: 0 }, uTime: { value: 0 } };
    this.mats.crowd.onBeforeCompile = (sh) => {
      Object.assign(sh.uniforms, this.crowdU);
      sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nuniform float uJump, uTime;')
        .replace('#include <begin_vertex>', '#include <begin_vertex>\n#ifdef USE_INSTANCING\n  float ph = fract(sin(instanceMatrix[3].x * 12.9898 + instanceMatrix[3].z * 78.233) * 43758.5453);\n  transformed.y += uJump * max(0., sin(uTime * 9. + ph * 6.28)) * .35;\n#endif');
    };
    this.mats.crowd.customProgramCacheKey = () => 'velodrome-crowd-1';
    const roof = roofKit(low || MOBILE), tr = new THREE.InstancedMesh(roof.truss, this.mats.steel, roof.trusses.length);
    tr.name = 'velodrome-trusses'; roof.trusses.forEach((m, i) => tr.setMatrixAt(i, m)); this.group.add(tr);
    const lp = new THREE.InstancedMesh(roof.lamp, this.mats.lamp, roof.lamps.length);
    lp.name = 'velodrome-lamps'; roof.lamps.forEach((m, i) => lp.setMatrixAt(i, m)); this.group.add(lp);
    for (const g of [s, c, tr, lp]) { g.matrixAutoUpdate = false; g.updateMatrix(); g.frustumCulled = false; }
    // [1.5.0] the arena's kit: markings, the big screen, the lap board, the pacer lights, the power trail, flags and banners
    const scr = bigScreen(), lb = lapBoard(), pl = pacerLights(), trail = powerTrail(), dress = dressing(H);
    this.kit = { screen: scr, lapBoard: lb, pacer: pl, trail, dress };
    this.group.add(markings(), scr.group, lb.group, pl.mesh, trail.mesh, dress.group);
    // the FTP test's spotlight (off until then)
    this.spot = new THREE.SpotLight('#fff3dc', 380, 40, .34, .55, 1.2); this.spot.visible = false; this.scene.add(this.spot, this.spot.target);
  }

  dispose() {
    this._kitOff?.();
    this.stop(); this.disposed = true;
    this._ro?.disconnect();
    disposeFrame(this);
    for (const m of Object.values(this.mats || {})) { m.map?.dispose(); m.dispose?.(); }
    this.rider?.dispose?.(); this.pacer?.dispose?.(); this.ghost?.dispose(); this.raceRiders?.dispose();
    for (const k of Object.values(this.kit || {})) k.dispose?.();
    this.sun?.shadow?.map?.dispose();
    teardownWorld(this.renderer, this.scene);
  }
}
const _a = {}, _b = {}, _c = {}, _t = {};

/** A box rider until the model loads. */
function standIn() {
  const group = new THREE.Group(); group.name = 'rider';
  const m = new THREE.Mesh(new THREE.BoxGeometry(.4, 1.5, 1.6), litMaterial({ color: '#ff7a1a' })); m.position.y = .75; m.castShadow = true; group.add(m);
  const t = new THREE.Vector3();
  return { group, update(pos, fwd) { group.position.copy(pos); group.lookAt(t.copy(pos).add(fwd)); }, setLean(r) { m.rotation.z = r || 0; }, dispose() { m.geometry.dispose(); m.material.dispose(); } };
}

// ---------- the geometry (built once) ----------
const STEP = 1;   // the track's rows (m)
const ACROSS = [-1, -.75, -.5, -.25, 0, .25, .5, .75, 1];   // the track's columns (× half its width)
/** Where the bridge's clear span is (u: metres from the crossing along the upper straight). */
const spanU = (s) => { let u = s - BRIDGE_S; if (u > LAP_M / 2) u -= LAP_M; else if (u < -LAP_M / 2) u += LAP_M; return u; };

export function trackGeometry() {
  const n = Math.ceil(LAP_M / STEP), W = TRACK.width / 2, cols = ACROSS.length;
  const pos = new Float32Array((n + 1) * cols * 3), uv = new Float32Array((n + 1) * cols * 2), idx = [];
  const p = {};
  for (let i = 0; i <= n; i++) {
    const s = Math.min(LAP_M, i * STEP);
    for (let j = 0; j < cols; j++) {
      surfaceAt(s, ACROSS[j] * W, p); const k = i * cols + j;
      pos.set([p.x, p.y, p.z], k * 3); uv.set([(ACROSS[j] + 1) / 2, s / 8], k * 2);
      if (i < n && j < cols - 1) { const a = k, b = k + cols; idx.push(a, a + 1, b, a + 1, b + 1, b); }   // (wound to face up)
    }
  }
  return indexed(pos, idx, uv);
}

/** The track's body: from each edge down to the floor (the bridge's span: the deck's depth only). */
export function skirtGeometry() {
  const n = Math.ceil(LAP_M / STEP), W = TRACK.width / 2, pos = [], idx = [], p = {};
  for (const side of [-1, 1]) {
    const base = pos.length / 3;
    for (let i = 0; i <= n; i++) {
      const s = Math.min(LAP_M, i * STEP);
      surfaceAt(s, side * W, p);
      const inSpan = Math.abs(spanU(s)) < ARENA.span + 2;
      pos.push(p.x, p.y, p.z, p.x, inSpan ? p.y - ARENA.deck : -.05, p.z);
      if (i < n) { const a = base + i * 2; idx.push(...(side > 0 ? [a, a + 1, a + 2, a + 2, a + 1, a + 3] : [a, a + 2, a + 1, a + 1, a + 2, a + 3])); }
    }
  }
  return indexed(new Float32Array(pos), idx);
}

/** The bridge: the deck's underside over the span, the abutments at its ends, and its railings' posts. */
export function bridgeGeometry() {
  const W = TRACK.width / 2, pos = [], idx = [], p = {}, q = {};
  const quad = (a, b, c, d) => { const k = pos.length / 3; pos.push(...a, ...b, ...c, ...d); idx.push(k, k + 1, k + 2, k + 2, k + 1, k + 3); };
  const u0 = BRIDGE_S - ARENA.span - 2, u1 = BRIDGE_S + ARENA.span + 2;
  for (let s = u0; s < u1; s += 1) {   // the underside (facing down)
    surfaceAt(s, -W, p); surfaceAt(s, W, q); const a = [p.x, p.y - ARENA.deck, p.z], b = [q.x, q.y - ARENA.deck, q.z];
    surfaceAt(s + 1, -W, p); surfaceAt(s + 1, W, q); quad(a, [p.x, p.y - ARENA.deck, p.z], b, [q.x, q.y - ARENA.deck, q.z]);
  }
  for (const s of [BRIDGE_S - ARENA.span, BRIDGE_S + ARENA.span]) {   // the abutments: a wall across the track's width, the deck down to the floor
    surfaceAt(s, -W - .3, p); surfaceAt(s, W + .3, q);
    quad([p.x, p.y - ARENA.deck, p.z], [q.x, q.y - ARENA.deck, q.z], [p.x, -.05, p.z], [q.x, -.05, q.z]);
    quad([q.x, q.y - ARENA.deck, q.z], [p.x, p.y - ARENA.deck, p.z], [q.x, -.05, q.z], [p.x, -.05, p.z]);
  }
  const g = indexed(new Float32Array(pos), idx); g.computeVertexNormals();
  return g;
}

/** The barriers along both edges (the bends' outsides higher): boards in the advertisers' colours, a top rail. */
export function barrierGeometry(ADS = adColors(null)) {
  const n = Math.ceil(LAP_M / STEP), W = TRACK.width / 2 + .05, pos = [], col = [], idx = [], p = {};
  for (const side of [-1, 1]) {
    for (let i = 0; i <= n; i++) {
      const s = Math.min(LAP_M, i * STEP), b = bankAt(s);
      surfaceAt(s, side * W, p);
      // (higher where the boards bank up to it: the outside of a bend)
      const up = (b.turn * side < 0 ? .8 + .6 * Math.sin(b.bank) : .7) + (trackAt(s, _t).y > .4 ? .2 : 0);   // (the bridge's a little higher)
      const c = ADS[Math.floor(s / 6) % ADS.length], k = pos.length / 3;
      pos.push(p.x, p.y, p.z, p.x, p.y + up, p.z);
      col.push(c.r, c.g, c.b, c.r * .85, c.g * .85, c.b * .85);
      if (i < n) idx.push(...(side > 0 ? [k, k + 2, k + 1, k + 1, k + 2, k + 3] : [k, k + 1, k + 2, k + 2, k + 1, k + 3]));
    }
  }
  const g = indexed(new Float32Array(pos), idx); g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(col), 3)); g.computeVertexNormals();
  g.userData.doubleSided = true;
  return g;
}

/** The start/finish line across the boards. */
function finishLine() {
  const W = TRACK.width / 2, pos = [], idx = [], p = {};
  for (const s of [FINISH_S - .12, FINISH_S + .12]) for (const d of [-W, W]) { surfaceAt(s, d, p); pos.push(p.x, p.y + .01, p.z); }
  return indexed(new Float32Array(pos), [0, 1, 2, 1, 3, 2]);
}

/** The hall: its walls and its roof (dark, facing in). */
function hallGeometry() {
  const { x, z, h } = ARENA.hall, g = new THREE.BoxGeometry(2 * x, h, 2 * z); g.translate(0, h / 2 - .05, 0);
  // (faces inward: the index wound the other way)
  const ix = g.index.array; for (let i = 0; i < ix.length; i += 3) { const t = ix[i]; ix[i] = ix[i + 1]; ix[i + 1] = t; }
  g.computeVertexNormals();
  return g;
}

/** The stands: terraces along the long sides and the ends, a seat on each step, and where the crowd sits. */
function stands(low) {
  const S = ARENA.stands, H = ARENA.hall, pitch = low ? .9 : .6, mats = [], spots = [], steps = [];
  const seatColors = ['#c8202a', '#1f3b73', '#e9e4d8'].map((c) => new THREE.Color(c));
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0);
  // a run of terraces: from (x0, z0) to (x1, z1) along, facing `face` (the direction of the track), rows going away
  const run = (x0, z0, x1, z1, fx, fz) => {
    const len = Math.hypot(x1 - x0, z1 - z0), ax = (x1 - x0) / len, az = (z1 - z0) / len, yaw = Math.atan2(fx, fz);
    q.setFromAxisAngle(up, yaw);
    for (let r = 0; r < S.rows; r++) {
      const back = r * S.depth, y = r * S.rise;
      const cx = (x0 + x1) / 2 - fx * back, cz = (z0 + z1) / 2 - fz * back;
      const step = new THREE.BoxGeometry(len, y + S.rise, S.depth); step.rotateY(Math.atan2(ax, az) - Math.PI / 2); step.translate(cx, (y + S.rise) / 2 - .05, cz);
      steps.push(step);
      for (let t = pitch / 2; t < len; t += pitch) {
        const px = x0 + ax * t - fx * back, pz = z0 + az * t - fz * back;
        m.compose(new THREE.Vector3(px, y + S.rise + .2, pz), q, new THREE.Vector3(1, 1, 1));
        mats.push({ m: m.clone(), c: seatColors[(r >> 2) % 3] });
        spots.push({ x: px, y: y + S.rise + .2, z: pz, yaw, r, t });
      }
    }
  };
  run(-S.ends, S.from, S.ends, S.from, 0, -1); run(S.ends, -S.from, -S.ends, -S.from, 0, 1);   // the long sides
  run(S.ends, -S.from + 8, S.ends, S.from - 8, -1, 0); run(-S.ends, S.from - 8, -S.ends, -S.from + 8, 1, 0);   // the ends
  const geo = new THREE.BoxGeometry(.46, .42, .42);
  const merged = mergeBoxes(steps);
  return { geo, n: mats.length, spots, steps: merged, fill(mesh) { mats.forEach((x, i) => { mesh.setMatrixAt(i, x.m); mesh.setColorAt(i, x.c); }); mesh.instanceMatrix.needsUpdate = true; if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true; } };
}

/** The crowd: a figure (shoulders and head) on a share of the seats, in shirts of every colour. */
function people(spots, low) {
  const shirts = ['#e04848', '#3a6fd8', '#f2c230', '#2fa36b', '#f4f4f2', '#202020', '#ff7a1a', '#8e5bd1', '#1fb3c8'].map((c) => new THREE.Color(c));
  const skins = ['#f1c7a5', '#d6a07a', '#a8704a', '#6e452a'].map((c) => new THREE.Color(c));
  const rnd = (i, k) => { const x = Math.sin(i * 12.9898 + k * 78.233) * 43758.5453; return x - Math.floor(x); };
  const body = new THREE.BoxGeometry(.42, .62, .26); body.translate(0, .31, 0);
  const head = new THREE.BoxGeometry(.22, .24, .22); head.translate(0, .76, 0);
  const geo = mergeBoxes([body, head]);
  // (the head's own colour: a second colour per instance is too much — the head drawn in the skin's tone by its vertex
  //  colour, the shirt from the instance's)
  const vc = new Float32Array(geo.attributes.position.count * 3).fill(1);
  for (let i = body.attributes.position.count; i < geo.attributes.position.count; i++) vc.set([1.6, 1.25, 1], i * 3);
  geo.setAttribute('color', new THREE.BufferAttribute(vc, 3));
  const chosen = spots.filter((s, i) => rnd(i, 1) < ARENA.crowd * (low ? .5 : 1) * (s.r < 6 ? 1.3 : .8));
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0);
  return { geo, n: chosen.length, fill(mesh) {
    mesh.material.vertexColors = true;
    chosen.forEach((s, i) => {
      q.setFromAxisAngle(up, s.yaw + (rnd(i, 3) - .5) * .6);
      const k = .9 + rnd(i, 4) * .2;
      m.compose(new THREE.Vector3(s.x, s.y + .05, s.z - 0), q, new THREE.Vector3(k, k, k)); mesh.setMatrixAt(i, m);
      mesh.setColorAt(i, rnd(i, 5) < .8 ? shirts[Math.floor(rnd(i, 2) * shirts.length)] : skins[Math.floor(rnd(i, 6) * skins.length)].clone().multiplyScalar(.7));
    });
    mesh.instanceMatrix.needsUpdate = true; if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  } };
}

/** The roof: trusses across the hall, and rows of lamps hung under them. */
function roofKit(light = false) {
  const { x, z, h } = ARENA.hall, trusses = [], lamps = [], m = new THREE.Matrix4();
  for (let px = -x + 10; px <= x - 10; px += 14) trusses.push(new THREE.Matrix4().makeTranslation(px, h - 2.2, 0));
  for (let px = -x + 17; px <= x - 17; px += 14) for (let pz = -z + 18; pz <= z - 18; pz += light ? 32 : 16) lamps.push(m.clone().makeTranslation(px, h - 4.2, pz));
  const truss = mergeBoxes([new THREE.BoxGeometry(.6, .5, 2 * z), new THREE.BoxGeometry(.4, .4, 2 * z).translate(0, -2.2, 0),
    ...Array.from({ length: 18 }, (_, i) => new THREE.BoxGeometry(.18, 2.2, .18).translate(0, -1.1, -z + (i + .5) * (2 * z / 18)))]);
  return { truss, trusses, lamp: new THREE.BoxGeometry(5, .25, 1.4), lamps };
}

// ---------- the textures ----------
const hash = (a, b = 0) => { const x = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return x - Math.floor(x); };
/** The boards: planks along the track (5 cm, ~140 across), board ends staggered, the blue bands and the black and red lines. */
export function boardsTexture(w = 1024, h = 1024) {
  const data = new Uint8Array(w * h * 4), planks = 140, lenPx = h / 2;   // (the texture covers 8 m of track: boards of 4 m)
  const W = TRACK.width;
  for (let x = 0; x < w; x++) {
    const plank = Math.floor((x / w) * planks), seamX = ((x / w) * planks) % 1 < .07;
    const m = x / w * W, edge = Math.min(m, W - m);   // metres from the nearer edge
    const tone = .86 + hash(plank) * .22, off = Math.floor(hash(plank, 3) * lenPx);
    let paint = null;
    if (edge < .5) paint = [96, 160, 214];                      // the blue bands (the côte d'azur)
    else if (edge > .72 && edge < .77) paint = [20, 20, 22];     // the black (measuring) lines
    else if (Math.abs(m - W / 2) < .025) paint = [196, 34, 40];   // the red line down the middle
    for (let y = 0; y < h; y++) {
      const k = (y * w + x) * 4, endSeam = ((y + off) % lenPx) < 2;
      if (paint) { data[k] = paint[0]; data[k + 1] = paint[1]; data[k + 2] = paint[2]; data[k + 3] = 255; continue; }
      const grain = .94 + .06 * Math.sin(y * .21 + hash(plank, 7) * 40 + Math.sin(y * .037 + plank) * 3);
      const d = (seamX || endSeam ? .72 : 1) * tone * grain;
      data[k] = Math.min(255, 214 * d); data[k + 1] = Math.min(255, 160 * d); data[k + 2] = Math.min(255, 102 * d); data[k + 3] = 255;
    }
  }
  return dataTexture(data, w, h);
}
/** The infield's floor: wide light planks (a sports hall's). */
export function floorTexture(w = 512, h = 512) {
  const data = new Uint8Array(w * h * 4), planks = 24, lenPx = h / 1.5;
  for (let x = 0; x < w; x++) {
    const plank = Math.floor((x / w) * planks), seam = ((x / w) * planks) % 1 < .05, tone = .9 + hash(plank, 9) * .16, off = hash(plank, 4) * lenPx;
    for (let y = 0; y < h; y++) {
      const k = (y * w + x) * 4, end = ((y + off) % lenPx) < 1.5, d = (seam || end ? .8 : 1) * tone * (.96 + .04 * Math.sin(y * .13 + plank * 5));
      data[k] = Math.min(255, 222 * d); data[k + 1] = Math.min(255, 186 * d); data[k + 2] = Math.min(255, 136 * d); data[k + 3] = 255;
    }
  }
  const t = dataTexture(data, w, h); t.repeat.set(ARENA.hall.x * 2 / 6, ARENA.hall.z * 2 / 6);
  return t;
}
function dataTexture(data, w, h) {
  const t = new THREE.DataTexture(data, w, h, THREE.RGBAFormat);
  t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8;
  t.needsUpdate = true;
  return t;
}

// ---------- helpers ----------
function indexed(pos, idx, uv = null) {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  if (uv) g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  g.setIndex(idx); g.computeVertexNormals(); g.computeBoundingSphere();
  return g;
}
/** Boxes (and any non-indexed-compatible geometry) merged into one: positions, normals, uvs. */
function mergeBoxes(list) {
  let n = 0, ni = 0; for (const g of list) { n += g.attributes.position.count; ni += g.index ? g.index.count : g.attributes.position.count; }
  const pos = new Float32Array(n * 3), nor = new Float32Array(n * 3), uv = new Float32Array(n * 2), idx = new Uint32Array(ni);
  let o = 0, oi = 0;
  for (const g of list) {
    pos.set(g.attributes.position.array, o * 3); nor.set(g.attributes.normal.array, o * 3); if (g.attributes.uv) uv.set(g.attributes.uv.array, o * 2);
    const ix = g.index ? g.index.array : Array.from({ length: g.attributes.position.count }, (_, i) => i);
    for (let i = 0; i < ix.length; i++) idx[oi + i] = ix[i] + o;
    o += g.attributes.position.count; oi += ix.length; g.dispose();
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  g.setIndex(new THREE.BufferAttribute(idx, 1)); g.computeBoundingSphere();
  return g;
}
