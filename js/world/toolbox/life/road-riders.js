// Other riders on the road (gap 15 of the Zwift Ultra report, user 26 Nov: "Zwift always has company on the road"):
// a handful of cyclists in kits of other colours riding the rider's own way at their own pace, some ahead to catch,
// some behind that come past. Each is the full rider model (rider.js: pedalling, posture on the climbs), placed on the
// path in its own lane; one that drifts out of range is moved back into play out of sight (ahead past the haze, or
// behind the camera), so the road never empties and nobody pops in on screen.
//
//   const R = new RoadRiders(world, { count })   world: { scene, path, index, log?, disposed? }
//   R.tick(dt, p, speed)     p: the rider's path metre, speed (m/s)
//   R.dispose()
import * as THREE from '../../../../vendor/three.js';
import { loadRider } from '../../rider.js';
import { leanAlong, stepLean } from '../core/road-frame.js';
import { turnCadence, cadenceFor, styleOf } from '../core/pedal.js';
import { randomLook } from './figures/people.js'; import { FarRiders } from '../../rider-far.js';      // ([riders and fans, 1 Jan 2027] the far ones: the rider's own model, light)   // [triangle audit, 27 Nov] the far stand-in

// past NEAR_M from the camera a rider is the figures kit's cyclist in its kit colour (1,352 / 685 tris in one draw)
// instead of the full rider model (~65k tris, skinned, casting shadows)
// ([test ride 28 Nov] "other bikers are glitchy": the swap from the full model to the far figure — a different look —
//  happened 35 m ahead, in plain view; now further out, with a few metres of hysteresis so it doesn't flicker)
const NEAR_M = 70, NEAR_HYST = 6;
// [test ride 28 Nov] a rider whose place on the path jumps further than this in a frame (the plan ahead changed at a
// junction, so its path metre now lies on another road) is put back in play out of sight instead of popping across
const JUMP_M = 6;

// kit colours: the atlas's orange turned by these hues (blue, green, red, purple, teal, yellow) and lightness
const KITS = [[205, 1], [115, .9], [-28, .95], [255, 1], [160, .95], [30, 1.1], [190, .7], [300, .9]];
const LANES = [.07, .37];
const _f = new THREE.Vector3(), _l = { pos: new THREE.Vector3(), fwd: new THREE.Vector3(), flat: new THREE.Vector3() };   // (either side of the rider's own line, .22)

import { bodyFor } from '../../../kit/body.js'; import { botKit } from '../../../kit/catalog.js';   // [rider kit]
export class RoadRiders {
  constructor(world, { count = 6, seed = 7 } = {}) {
    this.world = world; this.count = count; this.riders = []; this.disposed = false;
    let s = seed;
    this.rand = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
    this.uTime = { value: 0 };
    this.far = count ? new FarRiders(world.scene, { name: 'Road riders (far)', capacity: count, nearM: 120, light: world.qualityKey === 'low' }) : null;
    for (let i = 0; i < count; i++) {
      const [hue, light] = KITS[i % KITS.length];
      // the far figure's kit: the rider atlas's orange turned as the model's is
      const look = randomLook(this.rand, { helmet: true, sporty: true, kids: 0 });
      look.shirt = new THREE.Color('#f07a1e').offsetHSL(hue / 360, 0, 0).multiplyScalar(light); look.pants = new THREE.Color('#1b1b1b');
      const r = { look, phase: this.rand(), model: null, p: null, lane: LANES[i % LANES.length], base: 7.2 + this.rand() * 3.6, speed: 0, crank: this.rand() * 6, cadence: 82 + this.rand() * 14,
        pose: { pos: new THREE.Vector3(), fwd: new THREE.Vector3() } };
      this.riders.push(r);
      const kit = botKit(this.rand);   // ([rider kit, 13 Dec] the riders on the road wear the catalog's kits, earned or not)
      look.shirt = new THREE.Color(kit.jersey.a); look.pants = new THREE.Color(kit.shorts); look.skin = new THREE.Color(kit.skin || '#d6a07c'); if (kit.jersey.b) look.trim = new THREE.Color(kit.jersey.b);
      loadRider({ kitHue: hue, kitLight: light }).then((m) => {
        if (this.disposed) return;
        m.setKit?.(kit); m.setBody?.(bodyFor(`road-${i}`, false));
        m.group.name = `Road rider ${i + 1}`; m.group.visible = false; r.model = m; world.scene.add(m.group);
      }).catch((err) => world.log?.('3d', `Road rider model: ${err.message}`, 'debug'));
    }
  }

  /** Put a rider back in play: ahead past ~220 m, or behind out of the camera's view (it then comes past). */
  _place(r, p, ahead) {
    // ([test ride 28 Nov] ahead: past ~450 m, beyond where a rider appearing reads as a pop; behind: behind the camera)
    const d = ahead ? 450 + this.rand() * 250 : -(45 + this.rand() * 120);
    r.p = Math.max(0, p + d);
    r.speed = r.base;
    r.last = null; r.sf = null;
  }

  tick(dt, p, speed) {
    const W = this.world;
    if (!W.path || p == null) return;
    const step = Math.min(dt, .1), cam = W.camera?.position;
    this.uTime.value += step;
    this.far?.begin(cam || { x: 0, y: 0, z: 0 });
    this.riders.forEach((r, i) => {
      if (!r.model) return;
      if (r.p == null) { r.p = Math.max(0, p + (i % 3 !== 2 ? 22 + i * 30 : -(30 + i * 8))); r.speed = r.base; }   // (two in three start ahead, spread along the road)
      // out of range: ahead of a slower rider by 600 m, or dropped 300 m behind → back into play
      const gap = r.p - p;
      if (gap > 900 || gap < -300) this._place(r, p, gap < 0 || speed > r.base);
      // pace: their own speed, slower up a grade and quicker down (from the path's slope where they are)
      const pose = W.path.pose(r.p, W.index, r.lane);
      const slope = Math.max(-.12, Math.min(.12, pose.fwd.y || 0));
      const target = r.base * (1 - slope * 5.5);
      r.speed += (target - r.speed) * Math.min(1, step * .6);
      // keep a wheel's length off the rider in the same lane (no riding through them): ease off behind them
      if (Math.abs(r.lane - .22) < .1 && gap > -3 && gap < 2.5) r.speed = Math.min(r.speed, speed);
      r.p += r.speed * step;
      // ([test ride 28 Nov] a jump: back in play out of sight, drawn from the next frame)
      if (r.last && Math.hypot(pose.pos.x - r.last.x, pose.pos.z - r.last.z) > JUMP_M + r.speed * step * 2) { r.model.group.visible = false; this._place(r, p, gap > 0); return; }
      (r.last ||= new THREE.Vector3()).set(pose.pos.x, pose.pos.y, pose.pos.z);
      r.pose.pos.set(pose.pos.x, pose.pos.y, pose.pos.z);
      // (the heading eased, not snapped from one path sample's direction to the next: no twitching through a bend)
      if (!r.sf) r.sf = new THREE.Vector3(pose.fwd.x, pose.fwd.y, pose.fwd.z);
      else r.sf.lerp(_f.set(pose.fwd.x, pose.fwd.y, pose.fwd.z), Math.min(1, step * 8)).normalize();
      r.pose.fwd.copy(r.sf);
      r.turn = turnCadence(r.turn, slope < -.035 ? 0 : cadenceFor(r.style ||= styleOf(`road${i}`), { v: r.speed, grade: slope * 100, share: .7 + slope * 4 }), step); r.crank += (r.turn / 60) * Math.PI * 2 * step;
      const dCam = cam ? r.pose.pos.distanceTo(cam) : 0;
      r.near = !cam || !this.far || dCam < NEAR_M + (r.near ? NEAR_HYST : -NEAR_HYST);
      const shown = Math.abs(gap) < 900, near = r.near;
      if (shown && dCam < 260) { if (r.lt == null || (this.n = (this.n || 0) + 1) % 5 === 0) r.lt = leanAlong((s) => W._place(s, r.lane, _l), r.p, r.speed, { minS: 0 }); r.lean = stepLean(r.lean || 0, r.lt, step); } else r.lean = 0;   // [fans and animation]
      r.model.group.visible = shown && near;
      if (shown && near) r.model.setLean?.(r.lean);
      if (shown && near) r.model.update(r.pose.pos, r.pose.fwd, r.crank, r.speed, step, { grade: slope * 100, power: slope < -.035 ? 0 : 180 + slope * 1200, ftp: 250, cadence: r.cadence });
      else if (shown) this.far.add(r.look, r.pose.pos.x, r.pose.pos.y, r.pose.pos.z, Math.atan2(r.pose.fwd.x, r.pose.fwd.z), false, (((r.crank / (Math.PI * 2)) % 1) + 1) % 1, r.lean);
    });
    this.far?.end();
  }

  dispose() {
    this.disposed = true;
    for (const r of this.riders) if (r.model) this.world.scene.remove(r.model.group);
    this.far?.dispose();
    this.riders = [];
  }
}
