// A race's field in the 3D world ([features, 12 Dec 2026], owner: "bots must be cheap (instanced/LOD figures; physics at
// a lower rate for far bots)"). The race (js/race/race.js) moves the riders; this draws them, as RoadRiders does the
// company on the road (road-riders.js): the few nearest the camera as the full rider model (rider.js: pedalling, posture
// on the climbs, its kit turned to the rider's colours in the shader — a small pool, reassigned as the field moves), every
// other one as the figures kit's cyclist in one instanced draw (people.js Crowd: its own near / far LOD), culled off screen.
//
//   const R = new RaceRiders(world, { capacity, near, shadows, loadRider })   world: { scene, camera, log?, disposed? }; loadRider:
//     the app's rider model loader (js/world/rider.js, passed in: the toolbox imports nothing from the app's world)
//   R.tick(dt, riders, place, follow)
//     riders: [{ id, pos (route / path metre), x (m across, + right of the rider's own line), speed, cadence, grade, power, ftp, hue, light }]
//     place(pos, lane, out) → out { pos, fwd } at `lane` × road width right of the centre line (the world's own)
//     follow(cur, target, speed, dt) → the shown metre, eased toward the race's (the world's own wrap rule)
//   R.dispose()
import * as THREE from '../../../../vendor/three.js';
import { Crowd, CLIP, randomLook, clipRate } from './figures/people.js';
import { ROAD_WIDTH } from '../core/road-frame.js';

const RIDER_LANE_FRAC = 0.22;   // the rider's own line (× road width right of the centre: graph-world.js / world.js RIDER_LANE)

/** Full rider models for the nearest riders, by quality (the rest are the instanced figure); live shadows from High up
 *  (Light and Balanced: the models' soft contact shadow only — the budget check, tools/race_app_check.mjs). */
// ([1.4.0] owner: "half the riders are the “modern” rider model, half are the older model. They need to be on the modern
//  model" — 3 on Balanced left most of a bunch in view as the figure: every rider in the bunch on the model now, the figure
//  only for the ones far up or down the road)
// ([mobile quality, 21 Dec] Light: 12 of the light model, 15 k triangles each, for less than three of the full one)
export const RACE_NEAR = { low: 12, balanced: 16, high: 20, ultra: 24 };
export const RACE_SHADOWS = { low: false, balanced: false, high: true, ultra: true };
const NEAR_M = 140, HYST = 10;
/** [central park, third round, 24 Dec 2026] Is a rider in the way: between the camera and one's own (behindM: how far behind him, acrossM: how far beside)? Then he fades out in a quarter of a second, and in again once he is level. was: he was already.        pure */
export const inTheWay = (behindM, acrossM, was = false) => behindM > (was ? .75 : 1.1) || (behindM > (was ? .15 : .4) && Math.abs(acrossM) < (was ? 1.1 : .9));
/** [1.3.2] Name plates over the nearest riders: how many, how far, how big (m) and how high over the road. */
export const PLATES = { count: 8, farM: 60, w: 1.3, h: .26, y: 2.05 };   // full model within this of the camera (with hysteresis: no flicker at the edge)
const _o = { pos: new THREE.Vector3(), fwd: new THREE.Vector3(), flat: new THREE.Vector3() };
const _f = new THREE.Vector3();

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
      loadRider({ kitHue: 0, kitLight: 1, ...(world.qualityKey === 'low' ? { lod: true } : {}) }).then((m) => {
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
      st = { ps: r.pos, crank: this.rand() * 6, phase: this.rand(), look, pos: new THREE.Vector3(), fwd: new THREE.Vector3(0, 0, 1), sf: null, near: false, d: Infinity };
      this.state.set(r.id, st);
    }
    return st;
  }

  tick(dt, riders, place, follow) {
    if (this.disposed || !riders) return;
    const step = Math.min(dt, 0.1), cam = this.world.camera?.position;
    this.uTime.value += step;
    // where each one is drawn: eased along (as the pacer), placed in its lane
    for (const r of riders) {
      const st = this._stateOf(r);
      st.ps = follow(st.ps, r.pos, r.speed || 0, dt);
      const lane = RIDER_LANE_FRAC + (r.x || 0) / ROAD_WIDTH;
      const p = place(st.ps, lane, _o);
      st.pos.copy(p.pos);
      // (the heading eased: no twitch from one path sample's direction to the next)
      if (!st.sf) st.sf = p.fwd.clone(); else st.sf.lerp(_f.copy(p.fwd), Math.min(1, step * 8)).normalize();
      st.fwd.copy(st.sf);
      st.crank += ((r.cadence || 0) / 60) * Math.PI * 2 * step;
      st.d = cam ? st.pos.distanceTo(cam) : 0;
      st.r = r;
    }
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
        const u = slot.model.mesh.material.userData.uKit?.value;
        if (u) u.set((((st.r.hue || 0) / 360) % 1 + 1) % 1, st.r.light ?? 1, st.r.kit ? 0 : 1);
        slot.model.setKit?.(st.r.kit || null);   // ([rider kit, 13 Dec] a free-for-all bot's own outfit; a team's: the hue turn)
      }
      st.near = true;
      slot.model.group.visible = true;
const behind = cam && back ? back - Math.hypot(st.pos.x - cam.x, st.pos.z - cam.z) : 0; st.hid = inTheWay(behind, st.r.x || 0, st.hid); st.gone = Math.max(0, Math.min(1, (st.gone ?? (st.hid ? 1 : 0)) + (st.hid ? 4 : -4) * step)); const ug = slot.model.mesh?.material?.userData?.uGone; if (ug) ug.value = st.gone; slot.model.group.visible = st.gone < 1;
      if (this.world.route?.scene?.bankedTrack) { const b = this.world._bankAt(st.ps, (RIDER_LANE_FRAC * ROAD_WIDTH) + (st.r.x || 0)); this.world.riderLamp?.on(slot.model.group); slot.model.setLean?.(b); slot.model.setSlope?.(b); }   // ([monza] on a banked curve: square to the slab)
      slot.model.update(st.pos, st.fwd, st.crank, st.r.speed || 0, step, { grade: st.r.grade || 0, power: st.r.power || 0, ftp: st.r.ftp || 250, cadence: st.r.cadence || 0 });
    }
    // the rest: one instanced draw
    this.far.begin(cam || { x: 0, y: 0, z: 0 });
    for (const r of riders) {
      const st = this.state.get(r.id);
      if (st.near) continue;
      this.far.add(st.look, st.pos.x, st.pos.y, st.pos.z, Math.atan2(st.fwd.x, st.fwd.z), CLIP.cycle, st.phase, clipRate(CLIP.cycle, r.speed || 0), this.world.route?.scene?.bankedTrack ? -this.world._bankAt(st.ps, RIDER_LANE_FRAC * ROAD_WIDTH + (r.x || 0)) : 0);
    }
    this.far.end();
    this._plates(riders);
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
    this.disposed = true;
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
