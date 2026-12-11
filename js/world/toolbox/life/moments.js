// Moments (lifted from Long Valley's, 11 Dec 2026 — landmarks/longvalley/moments.js is now a wrapper): set pieces that move
// while you ride by, for any graph map or route scene. Their pieces are Blender kit assets (each with LOD0/LOD1/LOD2, one
// shown at a time, picked here by distance each frame: they move, so no fixed distance bands); the herds are the animals
// kit's (instanced, their legs walking in the shader).
//
//   ferry     { berth: [lat, lon], kit, triggerM 2000, waitS 20, speed 6, returnS 360, minRun 900, maxRun 2800, course? (deg), path? }
//             (path: [[lat, lon], …] — on a river, its course along the water from the berth's water on)
//             waits at its berth; casts off once you come within triggerM, heads out along the most open water (or its
//             course), is gone past its run, and back at the berth (unseen) some minutes later
//   boats     { path: [[lat, lon], …], kit | kits, scale 1, count 1, speed 2.5 m/s, mode 'pingpong' | 'loop', when 'always' | 'day' }
//             boats working a river or a lake along a line (barges, tour boats, sailboats, kayaks, shells): the same
//             line both ways (pingpong) or round a ring (loop), spaced along it; a boat on land (bad data) is hidden
//   gliders   { center: [lat, lon], kit, count 2, alt [150, 210] (m over the ground there), r [140, 190], speed 9, bank .28,
//             when 'day' } — paragliders circling in a thermal, condors and eagles soaring (kit: the bird)
//   balloons  { center, items: [[kit, ox, oz, alt], …], drift 1400, when 'morning' | 'day' } — drifting downwind and round again
//   flock     { path: [[lat, lon], …], animal 'sheep', n 24, dog 'collie' | null, speed .5, oval [8, 4.5], drawM 700, wander 1 }
//             a flock or a herd moving along its path and back, the dog working round behind it
//   spouts    { center, r 900, count 2, kit (a whale's back) } — whales surfacing offshore: a back and a blow, now and then
//
//   (ferry, boats, flock: wetFn / waterYFn, a spec's own water — CNY's canal, ducks on it — in place of the map's)
//   const M = new Moments({ group, kits, material, heightAt, wet, waterY, local, uTime, timeKey, own, name })
//   M.add(spec) → true if built;  M.tick(time, cameraPosition);  M.stats();  M.dispose()
import * as THREE from '../../../../vendor/three.js';
import { animalGeometry, animalMaterial } from './figures/animals.js';
import { WIND } from '../atmosphere/wind.js';

/** LOD switch distances (m) for the moving pieces: [LOD0 to, LOD1 to, LOD2 to]. */
export const BANDS = { ferry: [300, 1200, 3500], glider: [250, 900, 4000], balloon: [400, 1500, 6000], boat: [250, 1000, 3200], small: [90, 350, 1300], bird: [120, 500, 2500], whale: [150, 600, 2200] };

/** The LOD shown at distance d for bands [a, b, c]: 0, 1, 2, or -1 (none). */
export const lodAt = (d, bands) => (d < bands[0] ? 0 : d < bands[1] ? 1 : d < bands[2] ? 2 : -1);

/** A polyline of {x, z} with its running length: at(s) → { x, z, tx, tz } (clamped to its ends). */
export function polyline(P) {
  const cum = [0];
  for (let i = 1; i < P.length; i++) cum.push(cum[i - 1] + Math.hypot(P[i].x - P[i - 1].x, P[i].z - P[i - 1].z));
  const at = (s) => {
    let i = 1; while (i < P.length - 1 && cum[i] < s) i++;
    const f = Math.max(0, Math.min(1, (s - cum[i - 1]) / Math.max(1e-3, cum[i] - cum[i - 1]))), dx = P[i].x - P[i - 1].x, dz = P[i].z - P[i - 1].z, dl = Math.hypot(dx, dz) || 1;
    return { x: P[i - 1].x + dx * f, z: P[i - 1].z + dz * f, tx: dx / dl, tz: dz / dl };
  };
  return { P, cum, length: cum[cum.length - 1], at };
}

/** Where a boat is along a line of length Lp at travel distance u: { s, dir } — back and forth, or round a closed ring. */
export function along(u, Lp, mode = 'pingpong') {
  if (!(Lp > 0)) return { s: 0, dir: 1 };
  if (mode === 'loop') return { s: ((u % Lp) + Lp) % Lp, dir: 1 };
  const c = ((u % (2 * Lp)) + 2 * Lp) % (2 * Lp);
  return c < Lp ? { s: c, dir: 1 } : { s: 2 * Lp - c, dir: -1 };
}

/** The most open water from a start: the bearing with the longest clear run (each step wet, and 25 m either side). */
export function openCourse(wet, start, { maxM = 3200, step = 20, side = 25, da = .131 } = {}) {
  let best = null;
  for (let a = 0; a < 6.283; a += da) {
    const dx = Math.cos(a), dz = Math.sin(a); let run = 0;
    for (let s = step; s < maxM; s += step) { if (!wet(start.x + dx * s, start.z + dz * s) || !wet(start.x + dx * s - dz * side, start.z + dz * s + dx * side) || !wet(start.x + dx * s + dz * side, start.z + dz * s - dx * side)) break; run = s; }
    if (!best || run > best.run) best = { run, dx, dz };
  }
  return best;
}

/** The when rule: is a piece out at this time of day? */
export const outAt = (when, key) => (when === 'morning' ? key === 'morning' : when === 'day' ? key !== 'night' : when === 'night' ? key === 'night' : true);

export class Moments {
  constructor({ group, kits, material, heightAt, wet = () => false, waterY = () => 0, local, uTime = { value: 0 }, timeKey = () => 'midday', own = null, name = 'Moments', meshOf = null }) {
    this.group = group; this.kits = kits; this.material = material; this.H = heightAt; this.wet = wet; this.waterY = waterY; this.local = local;
    this.uTime = uTime; this.timeKey = timeKey; this.owned = []; this.own = own; this.name = name; this.meshOf = meshOf;
    this.movers = []; this.ferries = []; this.boats = []; this.gliders = []; this.balloons = []; this.flocks = []; this.spouts = [];
    this.lastT = null; this.m4 = new THREE.Matrix4();
  }
  kitGeo(name, lv = 0) { return (lv ? this.kits?.get(`${name}-lod${lv}`) : null) || this.kits?.get(name) || null; }
  /** A kit piece as a group of its three LOD meshes (one shown at a time). */
  mover(kit, bands, kind, scale = 1) {
    if (!this.kitGeo(kit)) return null;
    const group = new THREE.Group(); group.name = `${this.name} ${kind}`;
    const lods = [0, 1, 2].map((lv) => {
      const m = this.meshOf ? this.meshOf(kit, lv) : new THREE.Mesh(this.kitGeo(kit, lv), this.material);
      m.castShadow = lv === 0; m.visible = false; m.name = `${this.name} ${kind}${lv ? ` lod${lv}` : ''}`; group.add(m); return m;
    });
    this.group.add(group);
    const o = { group, lods, bands, kind, on: true, lv: -1 };
    if (scale !== 1) group.scale.setScalar(scale);   // (a model sailboat: the sloop at a tenth)
    this.movers.push(o); return o;
  }
  showLod(o, cam) {
    const p = o.group.position, d = o.on ? Math.hypot(p.x - cam.x, p.y - cam.y, p.z - cam.z) : Infinity;
    const lv = lodAt(d, o.bands); o.lv = lv;
    for (let i = 0; i < o.lods.length; i++) o.lods[i].visible = i === lv;
  }
  _pt(a) { return this.local(a[0], a[1]); }

  add(spec) {
    try { return !!this[`_${spec.kind}`]?.(spec); } catch (err) { console.warn(`${this.name} ${spec.kind}: ${err.message}`); return false; }
  }
  _ferry(l) {
    const wet = l.wetFn || this.wet, b = this._pt(l.berth);
    let start = null;
    for (let r = 0; r < 400 && !start; r += 10) for (let a = 0; a < 6.283 && !start; a += .26) { const x = b.x + Math.cos(a) * r, z = b.z + Math.sin(a) * r; if (wet(x, z) && wet(x + 12, z) && wet(x - 12, z) && wet(x, z + 12) && wet(x, z - 12)) start = { x, z }; }
    if (!start) return false;
    let best;
    if (l.path?.length) {   // (a river: it casts off and follows its course along the water, from the start on)
      const line = polyline([start, ...l.path.map((a) => this._pt(a))]);
      const o = this.mover(l.kit, l.bands || BANDS.ferry, l.label || 'ferry'); if (!o) return false;
      this.ferries.push({ o, start, line, wy: l.waterYFn || this.waterY, dx: 1, dz: 0, run: line.length, s: 0, v: 0, state: 'berth', wait: 0, gone: 0, y: (l.waterYFn || this.waterY)(start.x, start.z) + (l.yOff || 0),
        trig: l.triggerM ?? 2000, waitS: l.waitS ?? 20, vmax: l.speed ?? 6, back: l.returnS ?? 360, when: l.when || 'always' });
      return true;
    }
    if (l.course != null) {   // (a set course, as a bearing: 0 north, 90 east; −Z is north in the local frame)
      const a = l.course * Math.PI / 180, dx = Math.sin(a), dz = -Math.cos(a); let run = 0;
      for (let s = 20; s < (l.maxRun ?? 2800) + 20; s += 20) { if (!wet(start.x + dx * s, start.z + dz * s)) break; run = s; }
      best = { run, dx, dz };
    } else best = openCourse(wet, start, { side: l.side ?? 25 });
    const o = best && best.run > (l.minRun ?? 900) ? this.mover(l.kit, l.bands || BANDS.ferry, l.label || 'ferry') : null;
    if (!o) return false;
    this.ferries.push({ o, start, wy: l.waterYFn || this.waterY, dx: best.dx, dz: best.dz, run: Math.min(best.run, l.maxRun ?? 2800), s: 0, v: 0, state: 'berth', wait: 0, gone: 0, y: (l.waterYFn || this.waterY)(start.x, start.z) + (l.yOff || 0),
      trig: l.triggerM ?? 2000, waitS: l.waitS ?? 20, vmax: l.speed ?? 6, back: l.returnS ?? 360, when: l.when || 'always' });
    return true;
  }
  _boats(l) {
    const P = (l.path || []).map((a) => this._pt(a)); if (P.length < 2) return false;
    if (l.mode === 'loop' && Math.hypot(P[0].x - P[P.length - 1].x, P[0].z - P[P.length - 1].z) > 1) P.push({ ...P[0] });
    const line = polyline(P), kits = l.kits || [l.kit], n = l.count ?? 1;
    let made = 0;
    for (let k = 0; k < n; k++) {
      const kit = kits[k % kits.length], o = this.mover(kit, l.bands || BANDS[l.band || 'boat'], l.label || 'boat', l.scale ?? 1); if (!o) continue;
      this.boats.push({ o, line, wet: l.wetFn || this.wet, wy: l.waterYFn || this.waterY, mode: l.mode || 'pingpong', v: (l.speed ?? 2.5) * (1 + ((k * .37) % 1 - .5) * (l.speedVar ?? .2)), u0: line.length * (l.mode === 'loop' ? k / n : 2 * k / n) + (l.offset || 0) * line.length,
        yOff: l.yOff || 0, when: l.when || 'always', heel: l.heel || 0, bob: l.bob ?? 1, ph: k * 1.7, lane: (l.lane || 0) * (k % 2 ? 1 : -1) });
      made++;
    }
    return made > 0;
  }
  _gliders(l) {
    const c = this._pt(l.center), top = this.H(c.x, c.z), n = l.count ?? 2, [a0, a1] = l.alt || [150, 210], [r0, r1] = l.r || [140, 190], v = l.speed ?? 9;
    let made = 0;
    for (let k = 0; k < n; k++) {
      const o = this.mover(l.kit, l.bands || BANDS[l.band || 'glider'], l.label || 'glider', l.scale ?? 1); if (!o) break;
      const f = n > 1 ? k / (n - 1) : 0, r = r0 + (r1 - r0) * f, dir = l.dir ?? (k % 2 ? -1 : 1);
      const off = l.offsets?.[k] || [Math.cos(k * 2.4) * (l.spread ?? 150), Math.sin(k * 2.4) * (l.spread ?? 150)];
      this.gliders.push({ o, cx: c.x + off[0], cz: c.z + off[1], r, w: dir * v / r, y0: (l.altAbs ?? top) + a0 + (a1 - a0) * f, ph: k * 2.1, bank: l.bank ?? .28, bob: l.bob ?? 35, when: l.when || 'day', follow: !!l.followGround });
      made++;
    }
    return made > 0;
  }
  _balloons(l) {
    const c = this._pt(l.center); let made = 0;
    (l.items || []).forEach(([kit, ox, oz, alt], k) => {
      const o = this.mover(kit, l.bands || BANDS.balloon, 'balloon'); if (o) { this.balloons.push({ o, x0: c.x + ox, z0: c.z + oz, alt, ph: k * 1.7, drift: l.drift ?? 1400, when: l.when || 'morning' }); made++; }
    });
    return made > 0;
  }
  _flock(l) {
    if (!(l.path?.length > 3)) return false;
    const line = polyline(l.path.map((a) => this._pt(a))), uT = this.uTime, N = l.n ?? 24, kind = l.animal || 'sheep';
    const herd = new THREE.InstancedMesh(animalGeometry(kind), animalMaterial(kind, uT), N);
    const dog = l.dog === null ? null : new THREE.InstancedMesh(animalGeometry(l.dog || 'collie'), animalMaterial(l.dog || 'collie', uT), 1);
    const col = new THREE.Color();
    for (let i = 0; i < N; i++) herd.setColorAt(i, col.setRGB((i * .37) % 1, 1, 0));
    dog?.setColorAt(0, col.setRGB(.3, 1, 0));
    for (const m of [herd, dog]) { if (!m) continue; m.customDepthMaterial = m.material.userData.depth; m.castShadow = true; m.frustumCulled = false; m.name = l.label || `${this.name} flock`; this.group.add(m); this.owned.push(m); }
    const [ou, ov] = l.oval || [8, 4.5];
    // each animal's place in the flock (an oval, its long axis along the way they go) and its own wander
    const slots = Array.from({ length: N }, (_, i) => { const a = i * 2.39996, r = Math.sqrt((i + .5) / N); return { u: Math.cos(a) * r * ou, v: Math.sin(a) * r * ov, ph: i * 1.31 }; });
    this.flocks.push({ line, herd, dog, slots, speed: l.speed ?? .5, drawM: l.drawM ?? 700, dogR: l.dogR ?? 15, yOf: l.waterYFn || null, wander: l.wander ?? 1 });
    return true;
  }
  _spouts(l) {
    const c = this._pt(l.center), n = l.count ?? 2; let made = 0;
    const mat = new THREE.MeshBasicMaterial({ color: '#f4f6f8', transparent: true, opacity: 0, depthWrite: false });
    const geo = new THREE.ConeGeometry(1.6, 7, 10, 1, true); geo.translate(0, 3.5, 0); geo.rotateX(Math.PI);  geo.translate(0, 7, 0);
    this.owned.push(mat, geo);
    for (let k = 0; k < n; k++) {
      const o = l.kit ? this.mover(l.kit, l.bands || BANDS.whale, 'whale') : null;
      const blow = new THREE.Mesh(geo, mat.clone()); blow.name = `${this.name} whale blow`; blow.visible = false; this.group.add(blow); this.owned.push(blow.material);
      this.spouts.push({ o, blow, cx: c.x, cz: c.z, R: l.r ?? 900, t0: k * 23, cyc: l.cycleS ?? 45, x: c.x, z: c.z, a: 0, n: -1 });
      made++;
    }
    return made > 0;
  }

  stats() { return { ferries: this.ferries.length, boats: this.boats.length, gliders: this.gliders.length, balloons: this.balloons.length, flocks: this.flocks.length, spouts: this.spouts.length, movers: this.movers.length }; }

  tick(time, cam) {
    const dt = this.lastT == null ? 0 : Math.min(.25, Math.max(0, time - this.lastT)); this.lastT = time;
    if (!cam) return;
    const key = this.timeKey() || 'midday', H = this.H;
    // the ferries: wait at the berth; cast off waitS after you come within triggerM; out at up to their speed; gone past
    // their run, and back at the berth (unseen: you're over 700 m off) after returnS
    for (const F of this.ferries) {
      const dB = Math.hypot(cam.x - F.start.x, cam.z - F.start.z);
      if (F.state === 'berth') { F.wait = dB < F.trig ? F.wait + dt : 0; if (F.wait > F.waitS) F.state = 'out'; }
      else if (F.state === 'out') { F.v = Math.min(F.vmax, F.v + dt * .25); F.s += F.v * dt; if (F.s >= F.run) { F.state = 'gone'; F.gone = 0; } }
      else { F.gone += dt; if (F.gone > F.back && dB > 700) { F.state = 'berth'; F.s = 0; F.v = 0; F.wait = 0; } }
      const g = F.o.group; F.o.on = F.state !== 'gone' && outAt(F.when, key);
      if (F.line) { const p = F.line.at(F.s); F.dx = p.tx; F.dz = p.tz; g.position.set(p.x, F.y + Math.sin(time * .9) * .12, p.z); }
      else g.position.set(F.start.x + F.dx * F.s, F.y + Math.sin(time * .9) * .12, F.start.z + F.dz * F.s);
      g.rotation.set(0, 0, 0); g.rotation.y = Math.atan2(-F.dz, F.dx);   // (the kit's bow, +X, along the course)
      g.rotateX(Math.sin(time * .7) * .02); g.rotateZ(Math.sin(time * .53 + 1) * .012);
      this.showLod(F.o, cam);
    }
    // the boats along their lines
    for (const B of this.boats) {
      const { s, dir } = along(B.u0 + time * B.v, B.line.length, B.mode), p = B.line.at(s), hx = p.tx * dir, hz = p.tz * dir;
      const x = p.x - hz * B.lane, z = p.z + hx * B.lane, g = B.o.group;
      B.o.on = outAt(B.when, key) && B.wet(x, z);
      g.position.set(x, B.wy(x, z) + B.yOff + Math.sin(time * .9 + B.ph) * .08 * B.bob, z);
      g.rotation.set(0, Math.atan2(-hz, hx), 0);
      g.rotateX(Math.sin(time * .7 + B.ph) * .015 * B.bob + B.heel); g.rotateZ(Math.sin(time * .5 + B.ph) * .01 * B.bob);
      this.showLod(B.o, cam);
    }
    // the gliders: circling, banked into the turn, rising and sinking with the thermal
    for (const G of this.gliders) {
      const a = G.ph + time * G.w, g = G.o.group; G.o.on = outAt(G.when, key);
      const x = G.cx + Math.cos(a) * G.r, z = G.cz + Math.sin(a) * G.r;
      g.position.set(x, (G.follow ? Math.max(G.y0, H(x, z) + 40) : G.y0) + Math.sin(time * .05 + G.ph) * G.bob, z);
      const tx = -Math.sin(a) * Math.sign(G.w), tz = Math.cos(a) * Math.sign(G.w);
      g.rotation.set(0, Math.atan2(tx, tz), 0); g.rotateZ(-Math.sign(G.w) * G.bank);   // (its front, the kit's −Y = the scene's +Z, along its path)
      this.showLod(G.o, cam);
    }
    // the balloons: drifting downwind a few hundred metres and round again, rising and settling
    const wd = WIND.uWindDir.value;
    for (const B of this.balloons) {
      const s = ((time * .9 + B.ph * 300) % B.drift) - B.drift / 2, g = B.o.group; B.o.on = outAt(B.when, key);
      const x = B.x0 + wd.x * s, z = B.z0 + wd.y * s;
      g.position.set(x, H(x, z) + B.alt + Math.sin(time * .03 + B.ph) * 25, z); g.rotation.y = time * .01 + B.ph;
      this.showLod(B.o, cam);
    }
    // the flocks: along their path and back, each animal at its place with its own wander; the dog sweeping round behind
    for (const F of this.flocks) {
      const Lp = F.line.length, P0 = F.line.P[0], near = Math.hypot(cam.x - P0.x, cam.z - P0.z) < Lp + F.drawM;
      F.herd.visible = near; if (F.dog) F.dog.visible = near;
      if (!near) continue;
      const { s, dir } = along(time * F.speed, Lp), p = F.line.at(s), hx = p.tx * dir, hz = p.tz * dir, yaw = Math.atan2(hx, hz), m4 = this.m4;
      F.slots.forEach((q, i) => {
        const u = q.u + Math.sin(time * .3 + q.ph) * 1.2 * F.wander, v = q.v + Math.cos(time * .23 + q.ph) * .9 * F.wander;
        const x = p.x + hx * u - hz * v, z = p.z + hz * u + hx * v;
        m4.makeRotationY(yaw + Math.sin(time * .4 + q.ph) * .4).setPosition(x, F.yOf ? F.yOf(x, z) : H(x, z), z); F.herd.setMatrixAt(i, m4);
      });
      if (F.dog) {   // (an arc behind and round the flock's sides, dogR ± 2 m out)
        const a = Math.PI + Math.sin(time * .35) * 1.9, r = F.dogR + Math.sin(time * .9) * 2;
        const du = Math.cos(a) * r, dv = Math.sin(a) * r, x = p.x + hx * du - hz * dv, z = p.z + hz * du + hx * dv;
        const da = Math.cos(time * .35) * 1.9 * .35, tu = -Math.sin(a) * da, tv = Math.cos(a) * da;
        m4.makeRotationY(Math.atan2(hx * tu - hz * tv, hz * tu + hx * tv)).setPosition(x, H(x, z), z); F.dog.setMatrixAt(0, m4);
        F.dog.instanceMatrix.needsUpdate = true;
      }
      F.herd.instanceMatrix.needsUpdate = true;
    }
    // the whales: each cycle a new spot in the ring; the back rolls up and under over ~8 s, the blow at its top
    for (const W of this.spouts) {
      const c = (time + W.t0) / W.cyc, n = Math.floor(c), f = (c - n) * W.cyc;
      if (n !== W.n) {
        W.n = n; const h = Math.sin(n * 91.7 + W.t0) * 43758.5, r = Math.sqrt(h - Math.floor(h)) * W.R, a = (h * 7.13) % 6.283;
        W.x = W.cx + Math.cos(a) * r; W.z = W.cz + Math.sin(a) * r; W.a = a * 3.1;
        if (!this.wet(W.x, W.z)) { W.x = W.cx; W.z = W.cz; }
      }
      const y0 = this.waterY(W.x, W.z), up = f < 8 ? Math.sin(Math.PI * f / 8) : 0;
      if (W.o) { const g = W.o.group; W.o.on = up > 0; g.position.set(W.x, y0 - 1.6 + up * 1.7, W.z); g.rotation.set(0, W.a, 0); g.rotateZ(-.25 + f / 8 * .5); this.showLod(W.o, cam); }
      const bf = f < 4 ? f / 4 : 0, d = Math.hypot(W.x - cam.x, W.z - cam.z);
      W.blow.visible = bf > 0 && d < 3000; W.blow.position.set(W.x, y0 + .5, W.z);
      W.blow.scale.set(.5 + bf * 1.2, .4 + bf * 1.1, .5 + bf * 1.2); W.blow.material.opacity = .75 * Math.sin(Math.PI * bf);
    }
  }
  dispose() {
    this.group.remove(...this.movers.map((o) => o.group));
    for (const x of this.owned) { x.removeFromParent?.(); x.dispose?.(); }
    this.owned = [];
  }
}
