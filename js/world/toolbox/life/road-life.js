// Company on Central Park's drives (NYC detail pass, user 5 Dec 2026, item 6): runners jogging along the right edge of the
// drive and pedicabs working it slowly, in the rider's own direction (the park's drives are one-way). Only on a map whose
// profile asks (profile.roadLife = { runners, pedicabs }); everywhere else nobody is on foot (population.js PEDESTRIANS).
// They keep to their lane — right of the rider's line (.22) and the other cyclists' (.07, .37) — pace themselves from the
// grade, and are put back in play out of sight (ahead past 450 m, or well behind) like road-riders.js.
//   const L = new RoadLife(world, { runners, pedicabs })   world: { scene, path, index, camera }
//   L.tick(dt, p)     p: the rider's path metre
import * as THREE from '../../../../vendor/three.js';
import { Crowd, CLIP, randomLook, clipRate } from './figures/people.js';

// ([nyc-alive] the runners in the drive's real runners' lane, on the LEFT with its stencils: −.44, they had run on the right)
const RUN_LANE = -.44, CAB_LANE = .405;
const CAB_COLOURS = ['#e8c23a', '#3f8fc4', '#58a05a', '#d8643a'];

/** One pedicab's body (vertex colours): a bench seat between two wheels, a canopy on posts, the colour of its hood. */
function cabGeometry(hood) {
  const parts = [], add = (g, x, y, z, c) => { g.translate(x, y, z); const n = g.toNonIndexed(), col = new THREE.Color(c), k = n.attributes.position.count, a = new Float32Array(k * 3); for (let i = 0; i < k; i++) { a[i * 3] = col.r; a[i * 3 + 1] = col.g; a[i * 3 + 2] = col.b; } n.setAttribute('color', new THREE.BufferAttribute(a, 3)); n.deleteAttribute('uv'); parts.push(n); };
  add(new THREE.BoxGeometry(1.15, .1, .9), 0, .5, -.5, '#2b2b2e');            // the floor
  add(new THREE.BoxGeometry(1.1, .45, .12), 0, .8, -.93, '#33343a');         // the seat back
  add(new THREE.BoxGeometry(1.1, .12, .55), 0, .62, -.65, '#33343a');        // the seat
  add(new THREE.BoxGeometry(1.3, .08, 1.5), 0, 1.78, -.5, hood);             // the canopy
  for (const sx of [-.58, .58]) for (const z of [-.05, -.95]) add(new THREE.BoxGeometry(.05, 1.25, .05), sx, 1.15, z, '#2a2a2c');   // the posts
  for (const sx of [-.66, .66]) { const w = new THREE.CylinderGeometry(.34, .34, .07, 12); w.rotateZ(Math.PI / 2); add(w, sx, .34, -.55, '#1b1b1d'); }
  let n = 0; for (const g of parts) n += g.attributes.position.count;
  const P = new Float32Array(n * 3), N = new Float32Array(n * 3), C = new Float32Array(n * 3); let o = 0;
  for (const g of parts) { P.set(g.attributes.position.array, o * 3); N.set(g.attributes.normal.array, o * 3); C.set(g.attributes.color.array, o * 3); o += g.attributes.position.count; }
  const out = new THREE.BufferGeometry(); out.setAttribute('position', new THREE.BufferAttribute(P, 3)); out.setAttribute('normal', new THREE.BufferAttribute(N, 3)); out.setAttribute('color', new THREE.BufferAttribute(C, 3));
  return out;
}

export class RoadLife {
  constructor(world, { runners = 6, pedicabs = 2, seed = 11, kinds = ['drive'], names = null } = {}) {
    this.world = world; this.disposed = false; let s = seed;
    this.kinds = new Set(kinds); this.names = names ? new RegExp(names, 'i') : null;   // (names: other ways by name too — NYC's Reservoir running track)   // ([11 Dec, the maps port] the ways they keep to: NYC's drives; PGH's trails, profile.roadLife.kinds ['path'])
    this.rand = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
    this.uTime = { value: 0 };
    this.runners = Array.from({ length: runners }, (_, i) => ({ p: null, lane: RUN_LANE + (i % 2) * .03, base: 2.7 + this.rand() * 1.1, speed: 0, phase: this.rand(), look: randomLook(this.rand, { sporty: true, kids: 0, helmet: false, caps: .3 }), fwd: new THREE.Vector3(), pos: new THREE.Vector3() }));
    this.cabs = Array.from({ length: pedicabs }, (_, i) => ({ p: null, lane: CAB_LANE, base: 4.2 + this.rand() * 1.2, speed: 0, phase: this.rand(), crank: 0, hood: CAB_COLOURS[i % CAB_COLOURS.length], look: Object.assign(randomLook(this.rand, { helmet: true, sporty: true, kids: 0 }), {}), fwd: new THREE.Vector3(), pos: new THREE.Vector3() }));
    for (const c of this.cabs) { c.look.shirt = new THREE.Color(c.hood); c.look.pants = new THREE.Color('#1b1b1b'); c.mesh = new THREE.Mesh(cabGeometry(c.hood), new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .7, metalness: .1 })); c.mesh.name = 'Pedicab'; c.mesh.castShadow = true; c.mesh.visible = false; world.scene.add(c.mesh); }
    this.run = runners ? new Crowd(world.scene, { uTime: this.uTime, name: 'Runners', kind: 'person', capacity: runners, nearM: 70 }) : null;
    this.cyc = pedicabs ? new Crowd(world.scene, { uTime: this.uTime, name: 'Pedicab drivers', kind: 'cyclist', capacity: pedicabs, nearM: 90 }) : null;
  }
  _place(u, p, ahead) { u.p = Math.max(0, p + (ahead ? 70 + this.rand() * 330 : -(60 + this.rand() * 120))); u.speed = u.base; u.last = null; u.chk = null; }
  _move(u, i, p, dt, shows) {
    const W = this.world;
    if (u.p == null) { u.p = Math.max(0, p + 22 + i * 38 + this.rand() * 25); u.speed = u.base; }   // ([review] the first of them in sight: some in a riding still)
    const gap = u.p - p; if (gap > 900 || gap < -260) this._place(u, p, true);
    const pose = W.path.pose(u.p, W.index, u.lane), slope = Math.max(-.12, Math.min(.12, pose.fwd.y || 0));
    // ([nyc-alive 2] on the drives only: where the ride leaves them for a path, whoever is there is put back in play
    //  further on — a pedicab had worked a 3.4 m path. The way under them looked up every 4 m of their own)
    if (u.chk == null || Math.abs(u.p - u.chk) > 4) { u.chk = u.p; const r = W.city?.roadNear?.(pose.pos.x, pose.pos.z, 1); u.off = !!r && !this.kinds.has(r.e.kind) && !(this.names && this.names.test(r.e.name || '')); }
    if (u.off) { this._place(u, p, true); return false; }
    let want = u.base * (1 - slope * 4);
    // ([nyc-alive] a pedicab keeps behind the right lane's carriages and park vehicles: no passing in a lane)
    if (u.crank != null && W.parkLife) { const L = W.parkLife.leadAhead('right', u.p, 12); if (L && L.gap < 8) want = Math.min(want, L.speed * (L.gap < 4 ? .7 : 1)); }
    u.speed += (want - u.speed) * Math.min(1, dt * (u.crank != null ? 1.2 : .6));
    u.p += u.speed * dt;
    if (u.last && Math.hypot(pose.pos.x - u.last.x, pose.pos.z - u.last.z) > 6 + u.speed * dt * 2) { this._place(u, p, true); return false; }
    (u.last ||= new THREE.Vector3()).copy(pose.pos);
    u.pos.copy(pose.pos); if (!u.f) u.f = new THREE.Vector3().copy(pose.fwd); else u.f.lerp(pose.fwd, Math.min(1, dt * 8)).normalize(); u.fwd.copy(u.f);
    return Math.abs(gap) < 700;
  }
  tick(dt, p) {
    const W = this.world; if (!W.path || p == null) return;
    const step = Math.min(dt, .1), cam = W.camera?.position || { x: 0, y: 0, z: 0 }; this.uTime.value += step;
    this.run?.begin(cam); this.cyc?.begin(cam);
    this.runners.forEach((u, i) => { if (this._move(u, i, p, step, true)) this.run.add(u.look, u.pos.x, u.pos.y, u.pos.z, Math.atan2(u.fwd.x, u.fwd.z), CLIP.jog, u.phase, clipRate(CLIP.jog, u.speed, u.look), 0); });
    this.cabs.forEach((u, i) => {
      const on = this._move(u, i + 3, p, step, true); u.mesh.visible = on; if (!on) return;
      u.crank += step; const yaw = Math.atan2(u.fwd.x, u.fwd.z);
      this.cyc.add(u.look, u.pos.x, u.pos.y, u.pos.z, yaw, CLIP.cycle, u.phase, clipRate(CLIP.cycle, u.speed), 0);
      // (the cab trails the driver by 1.5 m, on the same line)
      // ([nyc-alive, item 15] the Blender pedicab — its shell, bench, folding hood and wheels: models/nyc/alive.json — in
      //  place of the box once the kits are in)
      const kc = !u.kit && W.heroes?.host?.kits?.get('nyc_pedicab');
      if (kc) { u.mesh.geometry.dispose(); u.mesh.geometry = kc; u.mesh.material.color?.set('#ffffff'); u.kit = true; u.mesh.userData.shared = true; }
      const back = u.kit ? 1.45 : 1.7;
      u.mesh.position.set(u.pos.x - u.fwd.x * back, u.pos.y, u.pos.z - u.fwd.z * back); u.mesh.rotation.y = yaw;
    });
    this.run?.end(); this.cyc?.end();
  }
  dispose() {
    this.disposed = true; this.run?.dispose(); this.cyc?.dispose();
    for (const c of this.cabs) { this.world.scene.remove(c.mesh); if (!c.kit) c.mesh.geometry.dispose(); c.mesh.material.dispose(); }
    this.runners = []; this.cabs = [];
  }
}
