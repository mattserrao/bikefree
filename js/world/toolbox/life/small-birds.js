// Toolbox life: small birds near the rider — little flocks hopping across the road between the treetops and
// hummingbirds hovering at the verge flowers. [13 Dec 2026] (Ascenso: the cloud forest near the top of KM 18, famous
// for its birds; the polish plan's tanagers and hummingbirds.)
//
//   "life": { "smallBirds": { "fromM", "toM", "flocks": 3, "perFlock": 5, "hummers": 4,
//             "flock": "tangara", "hummer": "colibri", "scale": 1.4 } }
//
// They live only around the rider: each flock or hummingbird keeps an anchor 15–140 m up the road and is moved ahead
// again once the rider passes it. A few dozen instances, two draw calls; wings flap in the vertex shader (coast-life's
// bird material). Birds of 10–15 cm are drawn a little larger (scale) so they read at riding distance.
import * as THREE from '../../../../vendor/three.js';
import { birdGeometry, birdMaterial } from './coast-life.js';
import { randomSequence } from '../core/random.js';
import { roadFrame } from '../roadside/details.js';

const HIDE = new THREE.Matrix4().makeScale(0, 0, 0);

export class SmallBirds {
  constructor(parent, landscape, route, index, uniforms, cfg = {}) {
    this.L = landscape; this.route = route; this.index = index; this.u = uniforms; this.cfg = cfg;
    this.from = cfg.fromM ?? 0; this.to = cfg.toM ?? Infinity; this.k = cfg.scale ?? 1.4;
    this.group = new THREE.Group(); this.group.name = 'Small birds'; parent.add(this.group);
    this.rand = randomSequence(7177);
    const nF = cfg.flocks ?? 3, per = cfg.perFlock ?? 5, nH = cfg.hummers ?? 4;
    this.owned = [];
    const mesh = (kind, flap, n, name) => {
      const g = birdGeometry(kind), m = birdMaterial(this.u, flap); this.owned.push(g, m);
      const im = new THREE.InstancedMesh(g, m, Math.max(1, n)); im.name = name; im.frustumCulled = false;
      im.castShadow = im.receiveShadow = false; im.userData.bake = false;
      for (let i = 0; i < n; i++) im.setMatrixAt(i, HIDE);
      this.group.add(im); return im;
    };
    this.flockMesh = mesh(cfg.flock || 'tangara', 26, nF * per, 'Tanagers');
    this.hummerMesh = mesh(cfg.hummer || 'colibri', 60, nH, 'Hummingbirds');
    this.flocks = Array.from({ length: nF }, () => ({ s: -1e9, birds: Array.from({ length: per }, () => ({ dx: 0, dy: 0, dz: 0, ph: this.rand() * 6.28 })) }));
    this.hummers = Array.from({ length: nH }, () => ({ s: -1e9 }));
    this.m = new THREE.Matrix4(); this.q = new THREE.Quaternion(); this.e = new THREE.Euler(0, 0, 0, 'YXZ');
    this.p = new THREE.Vector3(); this.sc = new THREE.Vector3(this.k, this.k, this.k);
  }

  _spawnFlock(f, s) {
    const r = this.rand;
    f.s = s + 22 + r() * 60; f.t = r() * 6; f.speed = .35 + r() * .2; f.h = 3.5 + r() * 3; f.half = 8 + r() * 4;
    for (const b of f.birds) { b.dx = (r() - .5) * 3; b.dy = (r() - .5) * 1.2; b.dz = (r() - .5) * 3; b.ph = r() * 6.28; }
  }

  _spawnHummer(h, s) {
    const r = this.rand;
    h.s = s + 8 + r() * 30; h.side = r() < .5 ? -1 : 1; h.lat = 4.4 + r() * 1.6; h.h = 1.1 + r() * 1.1;
    h.ox = 0; h.oy = 0; h.oz = 0; h.tx = 0; h.ty = 0; h.tz = 0; h.wait = r() * 2; h.yaw = r() * 6.28;
  }

  tick(dt, camera) {
    const cam = camera.position || camera, hit = this.index.nearest(cam.x, cam.z, 80);
    const s = hit ? this.route.dist[hit.i] : -1e9, on = hit && s > this.from - 150 && s < this.to;
    const t = this.u.uTime.value;
    // the flocks: across the road and back between the treetops, a pause on each side
    this.flocks.forEach((f, fi) => {
      if (on && (f.s < s - 20 || f.s > s + 260)) this._spawnFlock(f, s);
      const live = on && f.s > this.from && f.s < this.to;
      f.t += dt * f.speed;
      const sweep = Math.sin(f.t), pause = Math.abs(sweep) > .93;   // the perch at either end
      const fr = live ? roadFrame(this.route, this.index, f.s, sweep * f.half) : null;
      f.birds.forEach((b, bi) => {
        const i = fi * f.birds.length + bi;
        if (!fr) { this.flockMesh.setMatrixAt(i, HIDE); return; }
        const pos = fr.position, dir = Math.cos(f.t) >= 0 ? 1 : -1;
        const hop = pause ? 0 : Math.abs(Math.sin(t * 5 + b.ph)) * .6;   // the undulating flight of small birds
        this.p.set(pos.x + b.dx, Math.max(pos.y, this.L.heightAt(pos.x + b.dx, pos.z + b.dz)) + f.h + b.dy + hop, pos.z + b.dz);
        const vx = fr.right.x * dir, vz = fr.right.z * dir;   // flying along the road's right (across it)
        this.e.set(0, Math.atan2(vx, vz), 0); this.q.setFromEuler(this.e);
        this.flockMesh.setMatrixAt(i, pause ? HIDE : this.m.compose(this.p, this.q, this.sc));
      });
    });
    this.flockMesh.instanceMatrix.needsUpdate = true;
    // hummingbirds: hovering at the verge, a dart to the next flower every second or two
    this.hummers.forEach((h, i) => {
      if (on && (h.s < s - 6 || h.s > s + 120)) this._spawnHummer(h, s);
      if (!on || h.s < this.from || h.s > this.to) { this.hummerMesh.setMatrixAt(i, HIDE); return; }
      h.wait -= dt;
      if (h.wait < 0) { h.tx = (this.rand() - .5) * 3; h.ty = (this.rand() - .5) * .8; h.tz = (this.rand() - .5) * 3; h.wait = .8 + this.rand() * 1.8; }
      const a = Math.min(1, dt * 6); h.ox += (h.tx - h.ox) * a; h.oy += (h.ty - h.oy) * a; h.oz += (h.tz - h.oz) * a;
      const fr = roadFrame(this.route, this.index, h.s, h.side * h.lat), pos = fr.position;
      const x = pos.x + h.ox + Math.sin(t * 9 + i) * .04, z = pos.z + h.oz;
      this.p.set(x, Math.max(pos.y, this.L.heightAt(x, z)) + h.h + h.oy + Math.sin(t * 7 + i * 2) * .05, z);
      // facing the flower it hovers at (toward the verge), turning a little as it feeds
      this.e.set(-.5, Math.atan2(fr.right.x * h.side, fr.right.z * h.side) + Math.sin(t * .8 + i) * .5, 0); this.q.setFromEuler(this.e);
      this.hummerMesh.setMatrixAt(i, this.m.compose(this.p, this.q, this.sc));
    });
    this.hummerMesh.instanceMatrix.needsUpdate = true;
  }

  dispose() {
    for (const o of this.owned) o.dispose();
    this.group.removeFromParent();
  }
}
