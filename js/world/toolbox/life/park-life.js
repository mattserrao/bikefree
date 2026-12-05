// Central Park's life round the drive (NYC alive pass, user 5 Dec 2026: items 6–12), on a map whose profile asks
// (profile.parkLife); the runners and pedicabs are RoadLife's (road-life.js). Everything keeps to its lane on the one-way
// drive — the real car-free lanes, × road width (7 m), + right of the centre line: walkers, dog walkers and families
// with strollers on the far left (−.51), the runners (RoadLife, −.44), skaters (−.36, the south end), tourists on Citi
// Bikes in the slow lane (−.27), pelotons in two files (−.14, −.05); the rider at +.22 (other riders .07, .37); on the
// right the pedicabs (.405), the horse carriages (.43, the south end, at a walk) and now and then a Parks Department cart
// or an NYPD scooter (.42). Nobody crosses the rider's line, nobody passes in a lane: a figure closing on a slower one in
// its own lane slows to its pace (leadAhead: RoadLife's pedicabs too). Off the road: a park worker with a leaf blower on
// the verge, people on the benches (world.parkSpots), the carts' vendors, tourists taking photos at the viewpoints,
// skaters on Wollman Rink; squirrels darting along the verges (never toward the road), pigeons by the carts and benches
// that flush as you pass, red-tailed hawks circling high. Instanced throughout; a horse's walk turns its four legs.
//   const L = new ParkLife(world, { carriages, peloton, citi, walkers, skaters, vehicles, worker, wildlife, scale })
//   L.tick(dt, p)     p: the rider's path metre
import * as THREE from '../../../../vendor/three.js';
import { Crowd, CLIP, randomLook, dogLook, clipRate } from './figures/people.js';
import { litMaterial } from '../materials/lit.js';

const LANE = { walk: -.51, run: -.44, skate: -.36, citi: -.27, pelA: -.14, pelB: -.05, right: .43, cab: .405, veh: .42 };
const BAND = { walk: 'walk', skate: 'skate', citi: 'citi', pel: 'pel', carriage: 'right', veh: 'right', cop: 'right' };
const SOUTH_LAT = 40.7745;   // (the carriages and the skaters: the south end, below 72nd Street)
const TEAM = ['#d32f2f', '#1565c0', '#f9a825', '#2e7d32', '#111111', '#6a1b9a', '#ef6c00'];
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion(), _p = new THREE.Vector3(), _s = new THREE.Vector3(1, 1, 1), _v = new THREE.Vector3();
const UP = new THREE.Vector3(0, 1, 0), AX = new THREE.Vector3(1, 0, 0), AZ = new THREE.Vector3(0, 0, 1);

export class ParkLife {
  constructor(world, opts = {}) {
    this.world = world; this.disposed = false; let s = opts.seed ?? 4242;
    const r = this.rand = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
    const k = opts.scale ?? 1, n = (v) => Math.max(0, Math.round((v || 0) * k));
    this.uTime = { value: 0 }; this.t = 0; this.agents = []; this.lastP = null; this.riderV = 8;
    this.group = new THREE.Group(); this.group.name = 'Park life'; world.scene.add(this.group);
    this.people = new Crowd(this.group, { uTime: this.uTime, name: 'Park people', capacity: 70, nearM: 60, dogs: 8, strollers: 6 });
    this.bikes = new Crowd(this.group, { uTime: this.uTime, name: 'Park cyclists', kind: 'cyclist', capacity: 18, nearM: 80 });
    const add = (kind, look, o = {}) => { const a = { kind, look, p: null, lane: LANE[o.laneKey || kind] ?? 0, base: o.speed, speed: o.speed, phase: r(), pos: new THREE.Vector3(), fwd: new THREE.Vector3(0, 0, 1), on: false, ...o }; this.agents.push(a); return a; };
    // the people on foot
    for (let i = 0; i < n(opts.walkers ?? 6); i++) {
      const q = r(), look = randomLook(r, { kids: .08, jackets: .3, hoodies: .15, caps: .2 });
      if (q < .35) { look.dog = dogLook(r); add('walk', look, { clip: CLIP.leash, speed: 1.15 + r() * .3 }); }
      else if (q < .55 && !look.kid) { look.stroller = new THREE.Color(['#2c3e50', '#7f8c8d', '#3b5ba5', '#1b1b1b', '#8e44ad'][i % 5]); add('walk', look, { clip: CLIP.push, speed: 1.0 + r() * .2 }); }
      else add('walk', look, { clip: CLIP.walk, speed: 1.1 + r() * .35 });
    }
    for (let i = 0; i < n(opts.skaters ?? 3); i++) add('skate', randomLook(r, { sporty: true, kids: .2, caps: .3 }), { clip: CLIP.stroll, speed: 3.2 + r() * .9, south: true });
    for (let i = 0; i < n(opts.citi ?? 3); i++) add('citi', randomLook(r, { kids: .05, shirt: '#2a74b8', caps: .3, packs: .3 }), { clip: CLIP.cycle, speed: 3.6 + r() * 1.2, bike: true });
    // the pelotons: a team in its kit, two files
    for (let g = 0; g < n(opts.peloton ?? 1); g++) {
      const team = TEAM[(g * 3 + 1) % TEAM.length], size = 5 + (g % 2), lead = add('pel', null, { speed: 9.6 + r() * 1.4, lead: true, size });
      lead.members = Array.from({ length: size }, (_, j) => ({ look: randomLook(r, { helmet: true, sporty: true, kids: 0, shirt: team }), row: Math.floor(j / 2), file: j % 2, phase: r(), pos: new THREE.Vector3(), fwd: new THREE.Vector3() }));
    }
    // the right lane: carriages at a walk (the south end), the odd Parks cart and NYPD scooter
    for (let i = 0; i < n(opts.carriages ?? 2); i++) add('carriage', null, { laneKey: 'right', speed: 1.35 + r() * .2, south: true, horse: i % 3, pass: Math.floor(r() * 3),
      driver: Object.assign(randomLook(r, { kids: 0, jackets: 1, caps: .6 }), { shirt: new THREE.Color('#2a2a2a') }), riders: [randomLook(r, { kids: .1 }), randomLook(r, { kids: .1 })] });
    if ((opts.vehicles ?? 1) > 0) {
      add('veh', Object.assign(randomLook(r, { kids: 0, caps: 1 }), { shirt: new THREE.Color('#3f6b3a'), pants: new THREE.Color('#8a7a5a') }), { laneKey: 'veh', speed: 3.2, rare: .5 });
      add('cop', Object.assign(randomLook(r, { kids: 0, caps: 1, sporty: true }), { shirt: new THREE.Color('#1c2a4a'), pants: new THREE.Color('#1c2a4a') }), { laneKey: 'veh', speed: 3.6, rare: .5 });
    }
    // the park worker with the leaf blower, on the verge
    if ((opts.worker ?? 1) > 0) add('worker', Object.assign(randomLook(r, { kids: 0, caps: 1, jackets: 0 }), { shirt: new THREE.Color('#4a7a3a'), pants: new THREE.Color('#7d6e52') }), { clip: CLIP.walk, speed: .55, verge: true, rare: .35 });
    this.wild = opts.wildlife !== false;
    this.squirrels = Array.from({ length: this.wild ? n(5) : 0 }, (_, i) => ({ p: null, side: i % 2 ? 1 : -1, off: 0, ph: r() * 9, x: 0, y: 0, z: 0, yaw: 0 }));
    this.hawks = this.wild ? [0, 1].map((i) => ({ a: r() * 6.28, R: 45 + r() * 25, h: 70 + r() * 25, w: (.1 + r() * .05) * (i ? -1 : 1) })) : [];
    this.flocks = new Map();
    this.meshes = null;   // (the instanced kit pieces: made once the landmarks' kits are in)
  }

  /** The nearest figure ahead of path metre p in a band (within reach m), for the lane's no-passing rule: { gap, speed } or null. */
  leadAhead(band, p, reach = 10) {
    let best = null;
    for (const a of this.agents) {
      if (!a.on || BAND[a.kind] !== band) continue;
      const g = a.p - p - (a.kind === 'carriage' ? 4.5 : 1.5);
      if (g > -.5 && g < reach && (!best || g < best.gap)) best = { gap: g, speed: a.speed };
    }
    return best;
  }

  /** For a still (snapshots, QC): everyone along the next stretch ahead in their lanes, 12–110 m out, and ticked once
   *  so the shot shows them (a ride starts them anywhere along the next 250 m). Not used while riding. */
  stage(p, { south = null } = {}) {
    let k = 0;
    for (const a of this.agents) { a.p = p + 12 + (k++ * 37) % 98 + this.rand() * 6; a.speed = a.base; a.last = null; a.hide = false; if (a.south && south === false) a.hide = true; }
    this.tick(.05, p);
  }

  _kits() {
    if (this.meshes) return this.meshes;
    const kits = this.world.heroes?.host?.kits; if (!kits?.get('nyc_carriage')) return null;
    const mat = this.mat = litMaterial({ vertexColors: true });
    const mk = (name, count) => { const g = kits.get(name); if (!g) return null; const m = new THREE.InstancedMesh(g, mat, count); m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); m.frustumCulled = false; m.castShadow = true; m.count = 0; m.name = `Park life ${name}`; this.group.add(m); return m; };
    const sq = new THREE.SphereGeometry(.11, 6, 4); sq.scale(1, .9, 1.7); sq.translate(0, .12, 0);
    const tail = new THREE.SphereGeometry(.09, 5, 4); tail.scale(.8, 1.9, .8); tail.translate(0, .25, -.2);
    const sqG = new THREE.BufferGeometry(); sqG.setAttribute('position', new THREE.Float32BufferAttribute([...sq.toNonIndexed().attributes.position.array, ...tail.toNonIndexed().attributes.position.array], 3)); sqG.computeVertexNormals();
    this.sqGeo = sqG; this.sqMat = litMaterial({ color: '#7f7b74' });
    const sqm = new THREE.InstancedMesh(sqG, this.sqMat, 8); sqm.instanceMatrix.setUsage(THREE.DynamicDrawUsage); sqm.frustumCulled = false; sqm.count = 0; sqm.name = 'Park life squirrels'; this.group.add(sqm);
    this.meshes = {
      carriage: mk('nyc_carriage', 4), horses: ['nyc_horse', 'nyc_horse_b', 'nyc_horse_c'].map((h) => mk(h, 4)), legs: ['nyc_horse_leg', 'nyc_horse_leg_b', 'nyc_horse_leg_c'].map((h) => mk(h, 16)),
      cart: mk('nyc_parkscart', 1), scooter: mk('nyc_scooter', 1), blower: mk('nyc_blower', 1), pigeon: mk('nyc_pigeon', 48), hawk: mk('nyc_hawk', 2), squirrel: sqm,
    };
    return this.meshes;
  }

  _latOf(pos) { return this.world.proj ? this.world.proj.toLatLon(pos.x, pos.z).lat : 0; }

  _place(a, p, ahead, first = false) {
    // ahead (beyond sight) or behind; a pack faster than the rider comes from behind, so it passes (the first time,
    // everyone somewhere along the next 250 m: the drive is busy from the start, never on the rider's line — their lanes)
    a.p = Math.max(0, p + (first ? 18 + this.rand() * 240 : ahead ? 90 + this.rand() * 380 : -(80 + this.rand() * 140)));
    a.speed = a.base; a.last = null; a.hide = a.rare ? this.rand() > a.rare : false;
    if (a.south) { const P = this.world.path.pose(a.p, this.world.index, a.lane); if (this._latOf(P.pos) > SOUTH_LAT) a.hide = true; }
  }

  _move(a, p, dt) {
    const W = this.world;
    if (a.p == null) this._place(a, p, true, true);
    const gap = a.p - p;
    if (gap > 900 || gap < -300) this._place(a, p, a.kind === 'pel' ? this.riderV > a.base : true);
    const P = W.path.pose(a.p, W.index, a.verge ? (a.side ??= this.rand() < .5 ? -1 : 1) * .9 : a.lane), slope = Math.max(-.1, Math.min(.1, P.fwd.y || 0));
    let want = a.base * (1 - slope * (a.kind === 'pel' || a.kind === 'citi' ? 5 : 3));
    // no passing in a lane: close up to the one ahead and keep its pace
    const band = BAND[a.kind]; if (band) { const L = this.leadAhead(band, a.p + .01, a.kind === 'carriage' || band === 'right' ? 9 : 4); if (L && L.gap < (band === 'right' ? 6 : 2.5)) want = Math.min(want, L.speed * (L.gap < 3 ? .8 : 1)); }
    if (a.kind === 'worker') want *= (Math.sin(this.t * .25 + a.phase * 9) > .3 ? 0 : 1);   // (he stops to work a patch)
    a.speed += (want - a.speed) * Math.min(1, dt * .8);
    a.p += a.speed * dt;
    if (a.last && Math.hypot(P.pos.x - a.last.x, P.pos.z - a.last.z) > 6 + a.speed * dt * 2) { this._place(a, p, true); return false; }
    (a.last ||= new THREE.Vector3()).copy(P.pos);
    a.pos.copy(P.pos); if (a.verge) a.pos.y = W.surfaceH ? W.surfaceH(a.pos.x, a.pos.z) : a.pos.y;
    a.fwd.lerp(P.fwd, Math.min(1, dt * 8)).setY(0).normalize();
    if (a.south && this._latOf(a.pos) > SOUTH_LAT) a.hide = true;
    return !a.hide && Math.abs(gap) < 650;
  }

  tick(dt, p) {
    const W = this.world; if (!W.path || p == null || this.disposed || !W.ground) return;
    const step = Math.min(Math.max(dt || 0, 0), .1); this.uTime.value += step; this.t += step;
    if (this.lastP != null && step > 0) this.riderV += ((p - this.lastP) / step - this.riderV) * Math.min(1, step * .5);
    this.lastP = p;
    const M = this._kits(), cam = W.camera?.position || _v.set(0, 0, 0);
    this.people.begin(cam); this.bikes.begin(cam);
    const cnt = M ? { carriage: 0, horse: [0, 0, 0], leg: [0, 0, 0], cart: 0, scooter: 0, blower: 0 } : null;
    for (const a of this.agents) {
      a.on = this._move(a, p, step);
      if (!a.on) continue;
      const yaw = Math.atan2(a.fwd.x, a.fwd.z), x = a.pos.x, y = a.pos.y, z = a.pos.z;
      const fx = a.fwd.x, fz = a.fwd.z, rx = fz, rz = -fx;   // (forward and right of travel, flat)
      if (a.kind === 'walk' || a.kind === 'worker') this.people.add(a.look, x, y, z, yaw, a.kind === 'worker' && a.speed < .1 ? CLIP.idle : a.clip, a.phase, clipRate(a.clip, Math.max(.3, a.speed), a.look));
      else if (a.kind === 'skate') this.people.add(a.look, x, y, z, yaw, CLIP.stroll, a.phase, clipRate(CLIP.stroll, a.speed * .42, a.look));   // (long gliding strides)
      else if (a.kind === 'citi') this.bikes.add(a.look, x, y, z, yaw, CLIP.cycle, a.phase, clipRate(CLIP.cycle, a.speed));
      else if (a.kind === 'pel') {
        for (const m of a.members) {
          const P = W.path.pose(a.p - m.row * 1.9 - m.file * .5, W.index, m.file ? LANE.pelA : LANE.pelB);
          this.bikes.add(m.look, P.pos.x, P.pos.y, P.pos.z, Math.atan2(P.fwd.x, P.fwd.z), CLIP.cycle, m.phase, clipRate(CLIP.cycle, a.speed));
        }
      } else if (a.kind === 'carriage' && M) {
        // the carriage, its horse 2.4 m ahead on the shafts walking (clip-clop: a four-beat walk, the legs a quarter
        // apart), the driver up on the box, a passenger or two facing each other
        put(M.carriage, cnt.carriage++, x, y, z, yaw);
        const H = W.path.pose(a.p + 2.4, W.index, a.lane), hy = Math.atan2(H.fwd.x, H.fwd.z), ph = (this.t * a.speed / 1.65 + a.phase) % 1, bob = Math.abs(Math.sin(ph * Math.PI * 4)) * .025;
        put(M.horses[a.horse], cnt.horse[a.horse]++, H.pos.x, H.pos.y - .13 + bob, H.pos.z, hy);
        const legs = [[-.18, .6, .25], [.18, .6, .75], [-.18, -.55, 0], [.18, -.55, .5]];
        for (const [lx, lz, off] of legs) {
          const th = Math.sin((ph + off) * Math.PI * 2) * .34;
          _q.setFromAxisAngle(UP, hy); _v.set(lx, 1.15, lz).applyQuaternion(_q);
          _q2.setFromAxisAngle(AX, -th); _q.multiply(_q2);
          M.legs[a.horse].setMatrixAt(cnt.leg[a.horse]++, _m.compose(_p.set(H.pos.x + _v.x, H.pos.y - .13 + bob + _v.y, H.pos.z + _v.z), _q, _s));
        }
        this.people.add(a.driver, x + fx * .75, y + 2.05, z + fz * .75, yaw, CLIP.sit, a.phase, null);
        if (a.pass > 0) this.people.add(a.riders[0], x - fx * .95, y + 1.65, z - fz * .95, yaw, CLIP.sit, a.phase * .7, null);
        if (a.pass > 1) this.people.add(a.riders[1], x + fx * .15, y + 1.57, z + fz * .15, yaw + Math.PI, CLIP.sit, a.phase * .3, null);
      } else if (a.kind === 'veh' && M) {
        put(M.cart, cnt.cart++, x, y, z, yaw);
        this.people.add(a.look, x - rx * .3, y + 1.05, z - rz * .3, yaw, CLIP.sit, a.phase, null);
      } else if (a.kind === 'cop' && M) {
        put(M.scooter, cnt.scooter++, x, y, z, yaw);
        this.people.add(a.look, x - fx * .05, y + .34, z - fz * .05, yaw, CLIP.idle, a.phase, null);
      }
      if (a.kind === 'worker' && M) put(M.blower, cnt.blower++, x - fx * .18, y + 1.3, z - fz * .18, yaw);
    }
    if (M) {
      for (const [k, m] of [['carriage', M.carriage], ['cart', M.cart], ['scooter', M.scooter], ['blower', M.blower]]) if (m) { m.count = cnt[k]; m.instanceMatrix.needsUpdate = true; }
      M.horses.forEach((m, i) => { if (m) { m.count = cnt.horse[i]; m.instanceMatrix.needsUpdate = true; } });
      M.legs.forEach((m, i) => { if (m) { m.count = cnt.leg[i]; m.instanceMatrix.needsUpdate = true; } });
    }
    this._spots(cam);
    if (M && this.wild) this._wildlife(p, cam, step, M);
    this.people.end(); this.bikes.end();
  }

  /** The people staying put near the camera: on the benches, at the carts, taking photos at the viewpoints, skating on Wollman. */
  _spots(cam) {
    const W = this.world, near = [];
    for (const sp of W.parkSpots || []) { const d = Math.hypot(sp.x - cam.x, sp.z - cam.z); if (d < 110) near.push([d, sp]); }
    for (const sp of this._viewSpots()) { const d = Math.hypot(sp.x - cam.x, sp.z - cam.z); if (d < 140) near.push([d, sp]); }
    near.sort((a, b) => a[0] - b[0]);
    for (const [, sp] of near.slice(0, 26)) {
      if (!sp.look) { const r = this.rand; sp.look = randomLook(r, sp.kind === 'vend' ? { kids: 0, caps: .7, aprons: 1 } : { kids: .06, jackets: .3, packs: sp.kind === 'photo' ? .5 : .1 }); if (sp.kind === 'vend') sp.look.shirt = new THREE.Color('#ececec'); sp.phase = r(); }
      const clip = sp.kind === 'sit' ? CLIP.sit : sp.kind === 'photo' ? CLIP.photo : sp.kind === 'look' ? CLIP.look : CLIP.idle;
      this.people.add(sp.look, sp.x, sp.y, sp.z, sp.yaw, clip, sp.phase, null);
    }
    // Wollman Rink's skaters, round the ice
    const R = this._rink ||= W.proj ? { ...W.proj.toLocal(40.7677946, -73.9744962), skaters: Array.from({ length: 9 }, (_, i) => ({ a: i / 9 * 6.28, r: .7 + this.rand() * .3, w: .14 + this.rand() * .05, look: randomLook(this.rand, { kids: .25, jackets: .6, beanies: .4 }), ph: this.rand() })) } : null;
    if (R && Math.hypot(R.x - cam.x, R.z - cam.z) < 320) {
      R.y ??= W.surfaceH ? W.surfaceH(R.x, R.z) + .16 : 0;
      const c = Math.cos(.5), s = Math.sin(.5);
      for (const k of R.skaters) {
        const a = k.a + this.t * k.w, ex = Math.cos(a) * 17 * k.r, ez = Math.sin(a) * 9 * k.r;
        const x = R.x + ex * c - ez * s, z = R.z + ex * s + ez * c, tx = -Math.sin(a) * 17 * c - Math.cos(a) * 9 * s, tz = -Math.sin(a) * 17 * s + Math.cos(a) * 9 * c;
        this.people.add(k.look, x, R.y, z, Math.atan2(tx, tz), CLIP.stroll, k.ph, .55);
      }
    }
  }

  /** The viewpoints where tourists stop for a photo: by the drive, on its verge toward each landmark (made once). */
  _viewSpots() {
    if (this._views) return this._views;
    const W = this.world; if (!W.G || !W.proj || !W.surfaceH) return [];
    const out = this._views = [];
    const targets = [[40.7743, -73.9708], [40.77578, -73.97178], [40.7793, -73.96887], [40.7795, -73.9637], [40.7722, -73.9776], [40.76825, -73.9810], [40.7860, -73.9620], [40.76693, -73.97381], [40.7677946, -73.9744962]];
    for (const [la, lo] of targets) {
      const t = W.proj.toLocal(la, lo); let best = null;
      for (const e of W.G.edges) { if (e.kind !== 'drive') continue; for (let i = 1; i < e.n; i++) { const d = Math.hypot(e.x[i] - t.x, e.z[i] - t.z); if (d < 170 && (!best || d < best.d)) best = { d, e, i }; } }
      if (!best) continue;
      const { e, i } = best, dx = e.x[i + 1] - e.x[i - 1], dz = e.z[i + 1] - e.z[i - 1], l = Math.hypot(dx, dz) || 1, nx = -dz / l, nz = dx / l;
      const side = (t.x - e.x[i]) * nx + (t.z - e.z[i]) * nz > 0 ? 1 : -1, half = (W.wOf ? W.wOf(e) : 8) / 2;
      for (let k = 0; k < 3; k++) {
        const along = (k - 1) * 1.3, o = half + 1.4 + (k % 2) * .5, x = e.x[i] + nx * side * o + dx / l * along, z = e.z[i] + nz * side * o + dz / l * along;
        out.push({ x, z, y: W.surfaceH(x, z), yaw: Math.atan2(t.x - x, t.z - z), kind: k === 1 ? 'look' : 'photo' });
      }
    }
    return out;
  }

  _wildlife(p, cam, dt, M) {
    const W = this.world;
    // squirrels on the verges: dash and stop along the drive, and away from it — never toward the road
    let n = 0;
    for (const q of this.squirrels) {
      if (q.p == null || q.p < p - 15 || q.p > p + 160) { q.p = p + 25 + this.rand() * 110; q.off = 1.2 + this.rand() * 5; q.ph = this.rand() * 9; }
      const P = W.path.pose(q.p, W.index, 0), half = 4, rx = P.fwd.z, rz = -P.fwd.x, cyc = (this.t * .3 + q.ph) % 1, leg = Math.floor(this.t * .3 + q.ph);
      const dash = Math.min(1, cyc * 4), dir = (leg % 2 ? 1 : -1), dist = 1.5 + (leg * 7.1 % 1) * 2;
      const lat = (half + q.off + dash * .6) * q.side, al = dir * dist * dash;
      const x = P.pos.x + rx * lat + P.fwd.x * al, z = P.pos.z + rz * lat + P.fwd.z * al, y = W.surfaceH ? W.surfaceH(x, z) : P.pos.y;
      if (W.poolAt && W.poolAt(x, z) > y - .3) continue;
      const hop = cyc < .25 ? Math.abs(Math.sin(cyc * 4 * Math.PI * 3)) * .1 : 0;
      put(M.squirrel, n++, x, y + hop, z, Math.atan2(P.fwd.x * dir + rx * q.side * .3, P.fwd.z * dir + rz * q.side * .3));
    }
    M.squirrel.count = n; M.squirrel.instanceMatrix.needsUpdate = true;
    // pigeons: a flock at each cart and at some benches near you, pecking; they flush when you come within 9 m
    let pg = 0;
    if (M.pigeon) {
      for (const sp of W.parkSpots || []) {
        if (sp.kind !== 'vend' && !(sp.kind === 'sit' && (Math.abs(sp.x * 3 + sp.z) % 4) < 1)) continue;
        const d = Math.hypot(sp.x - cam.x, sp.z - cam.z); if (d > 90) continue;
        const F = this.flocks.get(sp) || this.flocks.set(sp, { up: -1, seed: this.rand() * 100 }).get(sp);
        if (F.up < 0 && d < 9) F.up = this.t;
        if (F.up >= 0 && d > 60) F.up = -1;
        const fly = F.up >= 0 ? this.t - F.up : 0; if (fly > 4) continue;
        const bx = sp.x - Math.sin(sp.yaw) * 1.6, bz = sp.z - Math.cos(sp.yaw) * 1.6;
        for (let k = 0; k < 7 && pg < M.pigeon.instanceMatrix.count; k++) {
          const a = (F.seed + k * 2.1) % 6.28, r = .4 + ((F.seed * 7 + k * 3.3) % 1) * 1.4;
          let x = bx + Math.cos(a) * r, z = bz + Math.sin(a) * r, y = (sp.kind === 'sit' ? sp.y - .45 : sp.y);
          const peck = Math.max(0, Math.sin(this.t * 3 + k * 1.7)) * .35;
          if (fly > 0) { x -= Math.sin(sp.yaw) * fly * 2.5 + Math.cos(a) * fly; z -= Math.cos(sp.yaw) * fly * 2.5 + Math.sin(a) * fly; y += fly * 2.2 + Math.sin(this.t * 25 + k) * .05; }
          _q.setFromAxisAngle(UP, a + this.t * .1 * (k % 2 ? 1 : -1)); if (!fly) _q.multiply(_q2.setFromAxisAngle(AX, peck));
          M.pigeon.setMatrixAt(pg++, _m.compose(_p.set(x, y, z), _q, _s));
        }
      }
      M.pigeon.count = pg; M.pigeon.instanceMatrix.needsUpdate = true;
    }
    // red-tailed hawks circling high over the park ahead of you
    if (M.hawk) {
      const C = W.path.pose(p + 160, W.index, 0);
      this.hawks.forEach((h, i) => {
        h.a += h.w * dt; const x = C.pos.x + Math.cos(h.a) * h.R, z = C.pos.z + Math.sin(h.a) * h.R, tx = -Math.sin(h.a) * Math.sign(h.w), tz = Math.cos(h.a) * Math.sign(h.w);
        _q.setFromAxisAngle(UP, Math.atan2(tx, tz)); _q.multiply(_q2.setFromAxisAngle(AZ, -.35 * Math.sign(h.w)));
        M.hawk.setMatrixAt(i, _m.compose(_p.set(x, C.pos.y + h.h + Math.sin(this.t * .2 + i) * 4, z), _q, _s));
      });
      M.hawk.count = this.hawks.length; M.hawk.instanceMatrix.needsUpdate = true;
    }
  }

  dispose() {
    this.disposed = true; this.people.dispose(); this.bikes.dispose();
    if (this.meshes) for (const m of [this.meshes.carriage, this.meshes.cart, this.meshes.scooter, this.meshes.blower, this.meshes.pigeon, this.meshes.hawk, this.meshes.squirrel, ...this.meshes.horses, ...this.meshes.legs]) m?.dispose?.();
    this.mat?.dispose(); this.sqMat?.dispose(); this.sqGeo?.dispose();
    this.world.scene.remove(this.group); this.agents = [];
  }
}

function put(m, i, x, y, z, yaw) {
  if (!m || i >= m.instanceMatrix.count) return;
  _q.setFromAxisAngle(UP, yaw);
  m.setMatrixAt(i, _m.compose(_p.set(x, y, z), _q, _s));
}
