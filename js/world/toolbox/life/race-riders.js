// A race's field in the 3D world ([features, 12 Dec 2026], owner: "bots must be cheap (instanced/LOD figures; physics at
// a lower rate for far bots)"). The race (js/race/race.js) moves the riders; this draws them, as RoadRiders does the
// company on the road (road-riders.js): the few nearest the camera as the full rider model (rider.js: pedalling, posture
// on the climbs, its kit turned to the rider's colours in the shader — a small pool, reassigned as the field moves), every
// other one as the figures kit's cyclist in one instanced draw (people.js Crowd: its own near / far LOD), culled off screen.
//
//   const R = new RaceRiders(world, { capacity, near, shadows, loadRider })   world: { scene, camera, log?, disposed? }; loadRider:
//     the app's rider model loader (js/world/rider.js, passed in: the toolbox imports nothing from the app's world)
//   R.tick(dt, riders, place, follow)
//     riders: [{ id, pos (route / path metre), x (m across, + right of the rider's own line), speed, cadence, grade, power, ftp, hue, light; in a race also push (he attacks or sprints), done, place, close, mate, team }]
//     place(pos, lane, out) → out { pos, fwd } at `lane` × road width right of the centre line (the world's own)
//     follow(cur, target, speed, dt) → the shown metre, eased toward the race's (the world's own wrap rule)
//   R.dispose()
import * as THREE from '../../../../vendor/three.js';
import { Crowd, CLIP, randomLook } from './figures/people.js';
import { ROAD_WIDTH, leanAlong, stepLean } from '../core/road-frame.js';
import { styleOf } from '../core/pedal.js';
import { bodyFor } from '../../../kit/body.js';   // [rider body]
import { rider as rideSpot } from '../core/ride-spot.js';

const RIDER_LANE_FRAC = 0.22;   // the rider's own line (× road width right of the centre: graph-world.js / world.js RIDER_LANE)

/** Full rider models for the nearest riders, by quality (the rest are the instanced figure); live shadows from High up
 *  (Light and Balanced: the models' soft contact shadow only — the budget check, tools/race_app_check.mjs). */
// ([1.4.0] owner: "half the riders are the “modern” rider model, half are the older model. They need to be on the modern
//  model" — 3 on Balanced left most of a bunch in view as the figure: every rider in the bunch on the model now, the figure
//  only for the ones far up or down the road)
// ([mobile quality, 21 Dec] Light: 12 of the light model, 15 k triangles each, for less than three of the full one)
export const RACE_NEAR = { low: 12, balanced: 16, high: 20, ultra: 24 };
export const RACE_SHADOWS = { low: false, balanced: false, high: true, ultra: true };
const NEAR_M = 140, HYST = 10, LEAN_M = 260;
/** [central park, third round, 24 Dec 2026] Is a rider in the way: between the camera and one's own (behindM: how far behind him, acrossM: how far beside)? Then he fades out in a quarter of a second, and in again once he is level. was: he was already.        pure */
export const inTheWay = (behindM, acrossM, was = false) => behindM > (was ? .75 : 1.1) || (behindM > (was ? .15 : .4) && Math.abs(acrossM) < (was ? 1.1 : .9));
/** [fans and animation] The camera on a win looks at one's own rider from the front (core/win-swing.js): is somebody between them, or right at the lens?        pure */
export const between = (cam, me, p) => { if (!cam || !me) return false; const x = me.x - cam.x, z = me.z - cam.z, L = x * x + z * z || 1, k = Math.max(0, Math.min(.9, ((p.x - cam.x) * x + (p.z - cam.z) * z) / L)); return Math.hypot(p.x - cam.x - x * k, p.z - cam.z - z * k) < 1.05; };
/** [1.3.2] Name plates over the nearest riders: how many, how far, how big (m) and how high over the road. */
export const PLATES = { count: 8, farM: 60, w: 1.3, h: .26, y: 2.05 };   // full model within this of the camera (with hysteresis: no flicker at the edge)
const _o = { pos: new THREE.Vector3(), fwd: new THREE.Vector3(), flat: new THREE.Vector3() };
const _f = new THREE.Vector3(), _l = { pos: new THREE.Vector3(), fwd: new THREE.Vector3(), flat: new THREE.Vector3() };
import { glide, habitFor, HABIT, finishAct, passing, toward, NEAR } from './rider-manners.js';
export { habitFor, HABIT };
const _g = new THREE.Vector3(), _q = new THREE.Vector3();

export class RaceRiders {
  constructor(world, { capacity = 40, near = 3, shadows = false, seed = 11, loadRider = null } = {}) {
    this.world = world; this.capacity = capacity; this.disposed = false;
    let s = seed;
    this.rand = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
    this.uTime = { value: 0 };
    this.far = new Crowd(world.scene, { uTime: this.uTime, name: 'Race riders (far)', kind: 'cyclist', capacity, nearM: 60, shadows });
    this.pool = [];          // [{ model, id }] the full models
    this.plates = [];        // [1.3.2] [{ sprite, id }] the name plates (their textures per rider: this.plateTex)
    this.plateTex = new Map();
    for (let i = 0; i < PLATES.count; i++) {
      const sp = new THREE.Sprite(new THREE.SpriteMaterial({ transparent: true, depthWrite: false, sizeAttenuation: true }));
      sp.scale.set(PLATES.w, PLATES.h, 1); sp.visible = false; sp.renderOrder = 6; sp.name = `Race plate ${i + 1}`;
      world.scene.add(sp); this.plates.push({ sprite: sp, id: null });
    }
    this.state = new Map();  // rider id → { ps, crank, phase, look, pos, fwd, sf, near }
    for (let i = 0; i < (loadRider ? Math.min(near, capacity) : 0); i++) {   // ([1.4.0] no more models than riders)
      loadRider({ lod: true })      // ([new riders, 2 Jan 2027] the light model of the same people, about 14 k triangles: js/world/rider-look.js)
      .then((m) => {
        if (this.disposed) { m.dispose(); return; }
        m.group.name = `Race rider ${i + 1}`; m.group.visible = false; world.scene.add(m.group);
        if (!shadows) m.mesh.castShadow = false;   // (its contact shadow stays: rider.js makeShadow)
        this.pool.push({ model: m, id: null });
      }).catch((err) => world.log?.('3d', `Race rider model: ${err.message}`, 'debug'));
    }
  }

  _stateOf(r) {
    let st = this.state.get(r.id);
    if (!st) {
      const look = randomLook(this.rand, { helmet: true, sporty: true, kids: 0 });
      look.shirt = r.kit ? new THREE.Color(r.kit.jersey.a) : new THREE.Color('#f07a1e').offsetHSL((r.hue || 0) / 360, 0, 0).multiplyScalar(r.light ?? 1); look.pants = new THREE.Color(r.kit?.shorts || '#1b1b1b');
      st = { ps: r.pos, crank: this.rand() * 6, phase: this.rand(), look, body: bodyFor(r.name || r.id, !!r.name), pos: new THREE.Vector3(), fwd: new THREE.Vector3(0, 0, 1), sf: null, near: false, d: Infinity };
      // (each his own skin; who has no kit of his own rides in his colour)
      const css = `#${look.shirt.getHexString()}`; st.kit = { ...(r.kit || { jersey: { a: css, b: '#1b1d22', p: '#ffffff', q: '#1b1d22', pattern: ['plain', 'panel', 'hoops', 'sash'][Math.floor(this.rand() * 4)] }, shorts: '#1b1b1b', frame: { a: css, b: '#1b1d22' }, wheels: '#16171a' }), skin: null, body: st.body };
      look.woman = st.body.shape === 'woman'; look.helmet = new THREE.Color(st.kit.helmet || '#e9e9e4'); look.second = new THREE.Color(st.kit.jersey.p || st.kit.jersey.b); look.h = st.body.scale; this.state.set(r.id, st);
    }
    return st;
  }

  tick(dt, riders, place, follow) {
    if (this.disposed || !riders) return;
    const step = Math.min(dt, 0.1), cam = this.world.camera?.position;
    this.uTime.value += step; this.n = (this.n || 0) + 1;
    // where each one is drawn: eased along (as the pacer), placed in its lane
    for (const r of riders) {
      const st = this._stateOf(r);
      st.ps = follow(st.ps, r.pos, r.speed || 0, dt);
      // [fans and animation] a new line taken as a bike takes it: eased across, turned the way he goes, leaning in and out (he had slid over sideways)
      const G = st.glide = glide(st.glide, r.x || 0, r.speed || 0, step), lane = RIDER_LANE_FRAC + G.x / ROAD_WIDTH;
      const p = place(st.ps, lane, _o);
      st.pos.copy(p.pos);
      // (the heading eased: no twitch from one path sample's direction to the next)
      if (!st.sf) st.sf = p.fwd.clone(); else st.sf.lerp(_f.copy(p.fwd), Math.min(1, step * 8)).normalize();
      st.fwd.copy(st.sf); if (G.yaw) { const c = Math.cos(G.yaw), n = Math.sin(G.yaw), x = st.fwd.x, z = st.fwd.z; st.fwd.x = x * c - z * n; st.fwd.z = z * c + x * n; }
      st.crank += ((r.cadence || 0) / 60) * Math.PI * 2 * step;
      st.d = cam ? st.pos.distanceTo(cam) : 0;
      st.r = r;
      // [fans and animation] into the bends as you do (the lean he should have worked out every fourth frame, each in his turn)
      if (st.d < LEAN_M) { if (st.lt == null || (this.n + (st.i ??= this.state.size)) % 4 === 0) st.lt = this._leanAt(st, lane, r.speed || 0, place); st.lean = stepLean(st.lean ?? st.lt, st.lt, step); } else st.lean = st.lt = null;
    }
    rideSpot.pack = riders.map((r) => this.state.get(r.id).pos);      // (the fans cheer them too: js/engine/fans.js)
    this._you(step, riders);
    // the nearest few get the full models (those already near keep theirs a little longer)
    const want = riders.map((r) => this.state.get(r.id)).filter((st) => st.d < NEAR_M + (st.near ? HYST : 0)).sort((a, b) => a.d - b.d).slice(0, this.pool.length);
    const back = this.world.camBackM || 0, keep = new Set(want.map((st) => st.r.id));
    for (const slot of this.pool) if (slot.id != null && !keep.has(slot.id)) { slot.id = null; slot.model.group.visible = false; }
    for (const st of this.state.values()) st.near = false;
    for (const st of want) {
      let slot = this.pool.find((x) => x.id === st.r.id) || this.pool.find((x) => x.id == null);
      if (!slot) continue;
      if (slot.id !== st.r.id) {
        slot.id = st.r.id;
        slot.model.setKit?.(st.kit);   // ([rider kit, 13 Dec] a free-for-all bot's own outfit; a team's: the hue turn)
      }
      st.near = true;
      slot.model.group.visible = true;
const behind = cam && back ? back - Math.hypot(st.pos.x - cam.x, st.pos.z - cam.z) : 0; st.hid = this.world.winSwing?.on ? between(cam, this.world.rider?.group.position, st.pos) : inTheWay(behind, st.glide.x, st.hid); st.gone = Math.max(0, Math.min(1, (st.gone ?? (st.hid ? 1 : 0)) + (st.hid ? 4 : -4) * step)); const ug = slot.model.mesh?.material?.userData?.uGone; if (ug) ug.value = st.gone; slot.model.group.visible = st.gone < 1;
      if (this.world.route?.scene?.bankedTrack) { const b = this.world._bankAt(st.ps, (RIDER_LANE_FRAC * ROAD_WIDTH) + (st.r.x || 0)); this.world.riderLamp?.on(slot.model.group); slot.model.setSlope?.(b); }   // ([monza] on a banked curve: square to the slab)
      slot.model.setLean?.((st.lean || 0) + st.glide.lean); this._habit(st, slot.model, step, riders);
      slot.model.update(st.pos, st.fwd, st.crank, st.r.speed || 0, step, { grade: st.r.grade || 0, power: st.r.power || 0, ftp: st.r.ftp || 250, cadence: st.r.cadence || 0, push: !!st.r.push, rise: st.rise > 0, bout: st.bout ??= .5 + .8 * this.rand(), rest: st.rests ??= .8 + 2.2 * this.rand() });
    }
    // the rest: one instanced draw
    this.far.begin(cam || { x: 0, y: 0, z: 0 });
    for (const r of riders) {
      const st = this.state.get(r.id);
      if (st.near) continue;
      this.far.add(st.look, st.pos.x, st.pos.y, st.pos.z, Math.atan2(st.fwd.x, st.fwd.z), (r.grade >= 7 && r.power >= .9 * (r.ftp || 250) && (this.uTime.value * .017 + st.phase) % 1 < .3) || (r.push && r.power >= 1.3 * (r.ftp || 250)) || st.rise > 0 ? CLIP['cycle-stand'] : CLIP.cycle, (((st.crank / (Math.PI * 2)) % 1) + 1) % 1, 0, -((st.lean || 0) + st.glide.lean));   // (his own legs, not the road's speed: clip rate 0, the place in the loop from his pedals)
    }
    this.far.end();
    this._plates(riders);
  }

  /** The lean he should hold where he is: the world's own (a banking and all), or from the line he rides. */
  _leanAt(st, lane, v, place) { const w = this.world; return w._leanAt ? w._leanAt(st.ps, v) : w._leanTarget ? w._leanTarget(st.ps, lane, v, w.path) : leanAlong((s) => place(s, lane, _l), st.ps, v, { minS: 0 }); }
  /** What passes between you and them: one of you goes by, you wave, you attack; they look over, and answer. Each only now and then. */
  _you(dt, riders) {
    const me = this.world.rider?.group; if (!me) return; const f = _g.set(0, 0, 1).applyQuaternion(me.quaternion), L = Math.hypot(f.x, f.z) || 1, fx = f.x / L, fz = f.z / L, e = rideSpot.effort || {}, hot = e.ftp > 0 && e.power > 1.3 * e.ftp;
    this.hotS = hot ? (this.hotS || 0) + dt : 0; this.hotWait = Math.max(0, (this.hotWait || 0) - dt); const push = this.hotS > 1.2 && !this.hotWait; if (push) this.hotWait = 40;
    const em = rideSpot.emote, wave = em && em.at !== this.seenAt && performance.now() - em.at < 1500; if (em) this.seenAt = em.at; const by = [];
    for (const r of riders) { const st = this.state.get(r.id); st.cool = Math.max(0, (st.cool || 0) - dt); if (st.d > 60) { st.side = 0; continue; } const p = _q.subVectors(st.pos, me.position), along = p.x * fx + p.z * fz, across = -p.x * fz + p.z * fx; st.across = across; if (passing(st, along, across) && !st.cool && !r.done && this.rand() < .6) this._plan(st, toward(across, 'look'), .1 + .4 * this.rand()); if (Math.abs(along) < NEAR.seeM && Math.abs(across) < 6) by.push([Math.hypot(along, across) + (along < -2 ? 12 : 0), st, along]); }
    if (!wave && !push) return; by.sort((a, b) => a[0] - b[0]); let n = 0;
    for (const [, st, along] of by) { if (n >= NEAR.answers || (push && !wave && Math.abs(along) > NEAR.pushM)) break; this._plan(st, wave ? toward(st.across, 'hello') : along > 4 ? 'lookBack' : toward(st.across, 'look'), .35 + .55 * n + .5 * this.rand()); n++; }      // (the nearest first, one after the other)
  }
  _plan(st, name, inS, force = false) { st.due = { name, t: inS, force }; st.cool = NEAR.coolS * (.7 + .6 * this.rand()); }
  /** What he does: over the line, what is due to you, and now and then a habit of his own; both arms up for who wins the race. */
  _habit(st, model, dt, riders) {
    const r = st.r; st.rise = Math.max(0, (st.rise || 0) - dt); if (r.won && !st.won) { st.won = true; st.due = null; model.emote?.('salute', { force: true }); }
    if (!r.done) st.over = null; else if (st.over == null) { st.over = 0; if (!r.won) { const a = finishAct(r, this.rand()); if (a) this._plan(st, a, .2 + .8 * this.rand(), true); } } else st.over += dt;
    if (st.due) { if ((st.due.t -= dt) > 0) return; if (model.emoting) { if (st.due.t < -4) st.due = null; return; } const q = st.due; st.due = null; model.emote?.(q.name, { force: q.force }); return; }
    if (st.over > 3 && !st.pat && !model.emoting) for (const q of riders) {      // (a hand on the shoulder of a mate who rolls beside him)
      if (q === r || !q.done || (r.team != null && q.team !== r.team)) continue; const o = this.state.get(q.id), dx = o.glide.x - st.glide.x, ds = q.pos - r.pos; if (o.pat || Math.abs(ds) > .9 || Math.abs(dx) < .45 || Math.abs(dx) > 1.25) continue; st.pat = o.pat = true; model.emote?.(dx > 0 ? 'patRight' : 'patLeft', { force: true }); return; }
    if (r.done) return; const S = st.style ||= styleOf(r.id), span = (q) => q[0] + (q[1] - q[0]) * this.rand() * (1.3 - .6 * S.habit);
    st.wait = (st.wait ?? span(HABIT.firstS)) - dt; if (st.wait > 0 || model.emoting || r.push) return;
    st.wait = span(HABIT.everyS); const h = habitFor(r, this.rand(), riders.some((q) => q !== r && r.pos - q.pos > 1.5 && r.pos - q.pos < 5 && Math.abs((q.x || 0) - (r.x || 0)) < .8)); if (!h || st.d > 45) return; if (h === 'rise') st.rise = 6 + 7 * this.rand(); else model.emote?.(h);
  }

  /** [1.3.2] A rider's plate: the team's code on its colour, then the name (a canvas texture, made once per rider). */
  _plateTexture(r) {
    let t = this.plateTex.get(r.id);
    if (t || typeof document === 'undefined') return t || null;
    const c = document.createElement('canvas'); c.width = 320; c.height = 64;
    const g = c.getContext('2d');
    const name = String(r.name || '').slice(0, 22), code = String(r.code || '');
    g.font = '600 30px system-ui, sans-serif';
    const codeW = code ? 70 : 0, w = Math.min(320, codeW + g.measureText(name).width + 28), x0 = (320 - w) / 2;
    g.fillStyle = 'rgba(16,20,28,.72)'; g.beginPath(); g.roundRect?.(x0, 8, w, 48, 14); g.fill();
    if (code) { g.fillStyle = r.css || '#ff7a1a'; g.beginPath(); g.roundRect?.(x0 + 6, 14, codeW - 8, 36, 9); g.fill(); const col = new THREE.Color(r.css || '#ff7a1a'), lum = .2126 * col.r + .7152 * col.g + .0722 * col.b; g.fillStyle = lum > .55 ? '#141518' : '#fff'; g.font = '800 22px system-ui, sans-serif'; g.textAlign = 'center'; g.fillText(code, x0 + 6 + (codeW - 8) / 2, 40); }   // (dark letters on a pale team colour)
    g.fillStyle = '#fff'; g.font = '600 30px system-ui, sans-serif'; g.textAlign = 'left'; g.fillText(name, x0 + codeW + 10, 43);
    t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
    this.plateTex.set(r.id, t);
    return t;
  }
  _plates(riders) {
    if (!this.plates.length) return;
    const cand = riders.filter((r) => r.name).map((r) => this.state.get(r.id)).filter((st) => st && st.d < PLATES.farM).sort((a, b) => a.d - b.d);
    // ([1.4.0] a bunch: no plate over a nearer one's — each plate's box on screen, the nearest first)
    const cam = this.world.camera, near = [], boxes = [];
    for (const st of cand) {
      if (near.length >= this.plates.length) break;
      if (cam) {
        _f.set(st.pos.x, st.pos.y + PLATES.y, st.pos.z).project(cam);
        if (_f.z > 1) continue;
        const hw = (PLATES.w / 2) / Math.max(1, st.d) * 1.6, hh = (PLATES.h / 2) / Math.max(1, st.d) * 1.6;
        if (boxes.some((b) => Math.abs(b.x - _f.x) < b.hw + hw && Math.abs(b.y - _f.y) < b.hh + hh)) continue;
        boxes.push({ x: _f.x, y: _f.y, hw, hh });
      }
      near.push(st);
    }
    const keep = new Set(near.map((st) => st.r.id));
    for (const p of this.plates) if (p.id != null && !keep.has(p.id)) { p.id = null; p.sprite.visible = false; }
    for (const st of near) {
      let p = this.plates.find((x) => x.id === st.r.id) || this.plates.find((x) => x.id == null);
      if (!p) continue;
      if (p.id !== st.r.id) { p.id = st.r.id; p.sprite.material.map = this._plateTexture(st.r); p.sprite.material.needsUpdate = true; }
      p.sprite.position.set(st.pos.x, st.pos.y + PLATES.y, st.pos.z);
      p.sprite.material.opacity = Math.max(0, Math.min(1, (PLATES.farM - st.d) / 15));
      p.sprite.visible = !!p.sprite.material.map;
    }
  }

  /** How it's drawn now (the budget check): full models shown, figures written. */
  get stats() { return { near: this.pool.filter((x) => x.id != null).length, pool: this.pool.length, far: this.state.size - this.pool.filter((x) => x.id != null).length }; }

  dispose() {
    this.disposed = true; rideSpot.pack = null;
    for (const { model } of this.pool) model.dispose();
    this.pool = [];
    this.far.dispose();
    this.state.clear();
    for (const p of this.plates) { p.sprite.removeFromParent(); p.sprite.material.dispose(); }
    this.plates = [];
    for (const t of this.plateTex.values()) t.dispose();
    this.plateTex.clear();
  }
}
