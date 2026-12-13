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
export const RACE_NEAR = { low: 1, balanced: 3, high: 5, ultra: 8 };
export const RACE_SHADOWS = { low: false, balanced: false, high: true, ultra: true };
const NEAR_M = 45, HYST = 6;   // full model within this of the camera (with hysteresis: no flicker at the edge)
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
    this.state = new Map();  // rider id → { ps, crank, phase, look, pos, fwd, sf, near }
    for (let i = 0; i < (loadRider ? near : 0); i++) {
      loadRider({ kitHue: 0, kitLight: 1 }).then((m) => {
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
    const keep = new Set(want.map((st) => st.r.id));
    for (const slot of this.pool) if (slot.id != null && !keep.has(slot.id)) { slot.id = null; slot.model.group.visible = false; }
    for (const st of this.state.values()) st.near = false;
    for (const st of want) {
      let slot = this.pool.find((x) => x.id === st.r.id) || this.pool.find((x) => x.id == null);
      if (!slot) continue;
      if (slot.id !== st.r.id) {
        slot.id = st.r.id;
        const u = slot.model.mesh.material.userData.uKit?.value;
        if (u) u.set((((st.r.hue || 0) / 360) % 1 + 1) % 1, st.r.light ?? 1, 1);
        slot.model.setKit?.(st.r.kit || null);   // ([rider kit, 13 Dec] a free-for-all bot's own outfit; a team's: the hue turn)
      }
      st.near = true;
      slot.model.group.visible = true;
      slot.model.update(st.pos, st.fwd, st.crank, st.r.speed || 0, step, { grade: st.r.grade || 0, power: st.r.power || 0, ftp: st.r.ftp || 250, cadence: st.r.cadence || 0 });
    }
    // the rest: one instanced draw
    this.far.begin(cam || { x: 0, y: 0, z: 0 });
    for (const r of riders) {
      const st = this.state.get(r.id);
      if (st.near) continue;
      this.far.add(st.look, st.pos.x, st.pos.y, st.pos.z, Math.atan2(st.fwd.x, st.fwd.z), CLIP.cycle, st.phase, clipRate(CLIP.cycle, r.speed || 0), 0);
    }
    this.far.end();
  }

  /** How it's drawn now (the budget check): full models shown, figures written. */
  get stats() { return { near: this.pool.filter((x) => x.id != null).length, pool: this.pool.length, far: this.state.size - this.pool.filter((x) => x.id != null).length }; }

  dispose() {
    this.disposed = true;
    for (const { model } of this.pool) model.dispose();
    this.pool = [];
    this.far.dispose();
    this.state.clear();
  }
}
