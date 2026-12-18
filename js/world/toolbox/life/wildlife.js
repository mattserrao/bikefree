// Toolbox: wildlife kit, the default "life" on real-mountain scenes (or "life": { "kit": "wildlife" }).
// Animals appear where the scene's life.moments put them; first built for Going-to-the-Sun:
//
// Wildlife along Going-to-the-Sun Road: mountain goats on the ledges and in the Logan Pass meadows, bighorn
// sheep on the east-side slopes, hoary marmots and Columbian ground squirrels by the road at the pass, a
// grizzly working a meadow far below the road, ducks on Lake McDonald and St. Mary Lake, ravens wheeling
// over the pass and a golden eagle soaring above the Garden Wall. Instanced; only the birds, the bear and
// the ducks move.
import * as THREE from '../../../../vendor/three.js';
import { MeshBuilder } from '../core/mesh-builder.js';
import { randomSequence } from '../core/random.js';
import { birdGeometry, birdMaterial } from './coast-life.js';
import { animalGeometry, animalMaterial } from './figures/animals.js';   // ([11 Dec] mule deer)

const V = (x, y, z) => new THREE.Vector3(x, y, z);
const _P = new THREE.Vector3(), ONE = new THREE.Vector3(1, 1, 1);   // (tick's scratch)
const HIDE = new THREE.Matrix4().makeScale(0, 0, 0);

function legs(M, color, w, l, h, t = .12) { M.color(color); for (const [x, z] of [[-w, -l], [w, -l], [-w, l], [w, l]]) M.box(x, 0, z, t, h, t); }

function goat() {
  // shaggy white coat, a beard, short black horns
  const M = new MeshBuilder();
  M.color('#f2efe6'); M.box(0, .55, 0, .5, .6, 1.15); M.box(0, .62, .1, .56, .38, .6);
  M.box(0, .95, .62, .26, .3, .34); M.box(0, .7, .7, .14, .25, .1);
  legs(M, '#e6e2d6', .16, .4, .58, .13);
  M.color('#151515'); for (const x of [-.07, .07]) M.box(x, 1.22, .62, .04, .2, .05);
  return M.geometry();
}
function bighorn() {
  const M = new MeshBuilder();
  M.color('#8a7258'); M.box(0, .6, 0, .48, .55, 1.15); M.box(0, .98, .62, .24, .26, .36);
  M.color('#efe8da'); M.box(0, .6, -.58, .44, .42, .08); M.box(0, .9, .82, .14, .12, .06);
  legs(M, '#6e5a45', .15, .4, .62, .1);
  // heavy curled horns
  M.color('#b9a585'); for (const x of [-1, 1]) { M.box(x * .17, 1.05, .52, .12, .14, .26); M.box(x * .24, .92, .4, .1, .16, .12); M.box(x * .22, .82, .52, .09, .1, .14); }
  return M.geometry();
}
function bear() {
  // a grizzly: shoulder hump, dished face, grizzled brown
  const M = new MeshBuilder();
  M.color('#6b4f36'); M.box(0, .55, 0, .95, .85, 1.85); M.box(0, 1.15, .35, .8, .3, .6);
  M.box(0, .85, 1.1, .5, .45, .5); M.color('#4a3726'); M.box(0, .78, 1.42, .26, .22, .2);
  M.color('#a08566'); M.box(0, 1.35, .3, .6, .08, .45);
  legs(M, '#4e3a28', .32, .62, .6, .26);
  return M.geometry();
}
function marmot() {
  // a hoary marmot sitting up on a rock
  const M = new MeshBuilder();
  M.color('#8f877b'); M.box(0, 0, 0, .3, .42, .28); M.box(0, .38, .03, .2, .16, .18);
  M.color('#2a2723'); M.box(0, .42, .12, .14, .08, .04);
  M.color('#6a5c4a'); M.box(0, 0, -.18, .1, .08, .2);
  return M.geometry();
}
function squirrel() {
  const M = new MeshBuilder();
  M.color('#a3875f'); M.box(0, 0, 0, .1, .2, .1); M.box(0, .18, .01, .08, .07, .08);
  M.color('#8a6f4e'); M.box(0, 0, -.08, .05, .04, .1);
  return M.geometry();
}
function alpineCow() {
  // a fawn Tarentaise-style cow: dark muzzle, lyre horns, a bell on a leather collar
  const M = new MeshBuilder();
  M.color('#b98a5a'); M.box(0, .75, 0, .6, .62, 1.45); M.box(0, .82, .82, .3, .32, .42);
  M.color('#3a2a20'); M.box(0, .74, 1.05, .22, .18, .1);
  M.color('#d9cdb4'); for (const x of [-1, 1]) M.box(x * .15, 1.02, .8, .22, .05, .05);
  M.color('#2a2522'); M.box(0, .58, .66, .34, .08, .08); M.color('#c9a43a'); M.box(0, .44, .7, .12, .16, .1);
  legs(M, '#9c7448', .2, .52, .78, .13);
  M.color('#7a5a3a'); M.box(0, .8, -.74, .05, .5, .05);
  return M.geometry();
}
function sheep() {
  // a woolly ewe from the summer flocks: cream fleece, dark face and legs
  const M = new MeshBuilder();
  M.color('#e8e1d0'); M.box(0, .48, 0, .44, .42, .8); M.box(0, .52, .05, .5, .32, .6);
  M.color('#3b342e'); M.box(0, .62, .48, .18, .2, .22);
  legs(M, '#3b342e', .13, .28, .42, .07);
  return M.geometry();
}
function duck() {
  const M = new MeshBuilder();
  M.color('#5a5148'); M.box(0, 0, 0, .22, .14, .42); M.color('#2b3b33'); M.box(0, .12, .17, .1, .14, .12);
  M.color('#c9b48a'); M.box(0, .14, .25, .05, .03, .08);
  return M.geometry();
}

export class Wildlife {
  constructor(parent, landscape, route, index, uniforms, config = {}) {
    this.L = landscape; this.route = route; this.index = index; this.u = uniforms; this.cfg = config;
    this.group = new THREE.Group(); this.group.name = config.name || 'Glacier wildlife'; parent.add(this.group);
    this.rand = randomSequence(5521); this.disposables = [];
    this.material = this._own(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .95 }));
    this.m = new THREE.Matrix4(); this.q = new THREE.Quaternion(); this.e = new THREE.Euler(0, 0, 0, 'YXZ');
    // set pieces at fixed spots, placed so the chase camera sees them (life.moments)
    const moments = {};
    for (const mo of config.moments || []) (moments[mo.kind] ||= []).push(...this._moment(mo));
    const herds = (list, geometry, name, opts, kind) => {
      const matrices = [...(moments[kind] || [])];
      for (const h of list || []) matrices.push(...this._herd(h, opts));
      if (!matrices.length) return null;
      const soft = config.soft?.[kind];   // [route polish 5] country routes: the animals kit's soft, grazing ones for the boxes
      if (soft) {
        const m = animalMaterial(soft, uniforms.uTime), mesh = new THREE.InstancedMesh(animalGeometry(soft), this._own(m), matrices.length), c = new THREE.Color();
        matrices.forEach((mm, i) => { mesh.setMatrixAt(i, mm); mesh.setColorAt(i, c.setRGB(this.rand(), 0, 0)); });
        mesh.castShadow = mesh.receiveShadow = true; mesh.customDepthMaterial = m.userData.depth; mesh.name = name; mesh.computeBoundingSphere(); this.group.add(mesh); return mesh;
      }
      const mesh = new THREE.InstancedMesh(this._own(geometry), this.material, matrices.length);
      matrices.forEach((mm, i) => mesh.setMatrixAt(i, mm)); mesh.castShadow = mesh.receiveShadow = true;
      mesh.name = name; mesh.computeBoundingSphere(); this.group.add(mesh); return mesh;
    };
    herds(config.goats, goat(), 'Mountain goats', { maxSlope: 1.25, minRoad: 14 }, 'goat');
    herds(config.bighorn, bighorn(), 'Bighorn sheep', { maxSlope: .8, minRoad: 18 }, 'bighorn');
    herds(config.marmots, marmot(), 'Hoary marmots', { maxSlope: .9, minRoad: 9 }, 'marmot');
    herds(config.squirrels, squirrel(), 'Ground squirrels', { maxSlope: .5, minRoad: 7 });
    herds(config.cows, alpineCow(), 'Cows', { maxSlope: .55, minRoad: 12 }, 'cow');
    herds(config.sheep, sheep(), 'Sheep', { maxSlope: .7, minRoad: 14 }, 'sheep');
    // ([11 Dec, the maps port] mule deer grazing — Hetch Hetchy: the animals kit's, standing; its own material reads the
    //  instance colour as data)
    const deer = []; for (const h of config.deer || []) deer.push(...this._herd(h, { maxSlope: .75, minRoad: h.minRoadM ?? 16 }));
    if (deer.length) {
      const mesh = new THREE.InstancedMesh(animalGeometry('muleDeer'), this._own(animalMaterial('muleDeer', uniforms.uTime)), deer.length), c = new THREE.Color();
      deer.forEach((mm, i) => { mesh.setMatrixAt(i, mm); mesh.setColorAt(i, c.setRGB(this.rand(), 0, 0)); });
      mesh.castShadow = mesh.receiveShadow = true; mesh.customDepthMaterial = mesh.material.userData.depth; mesh.name = 'Mule deer'; mesh.computeBoundingSphere(); this.group.add(mesh);
    }
    // the bear walks slowly back and forth across its meadow
    this.bears = (config.bears || []).map((b) => this._herd({ ...b, count: 1 }, { maxSlope: .6, minRoad: b.lateralM || 150 })[0]).filter(Boolean)
      .map((m) => { const p = V().setFromMatrixPosition(m); return { x: p.x, z: p.z, a: this.rand() * 6.28, t: this.rand() * 100 }; });
    if (this.bears.length) {
      this.bearMesh = new THREE.InstancedMesh(this._own(bear()), this.material, this.bears.length);
      this.bearMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage); this.bearMesh.castShadow = true; this.bearMesh.name = 'Grizzly'; this.bearMesh.frustumCulled = false;
      this.group.add(this.bearMesh);
    }
    // ducks paddling slowly near the shore
    this.ducks = [];
    for (const d of config.ducks || []) {
      const base = this._frame(d.atM), rand = randomSequence(Math.floor(d.atM));
      for (let k = 0, tries = 0; k < (d.count || 6) && tries < 400; tries++) {
        const x = base.x + (rand() - .5) * 600, z = base.z + (rand() - .5) * 600, shore = this.L.shoreAt?.(x, z) ?? Infinity;
        if (!(shore < -12 && shore > -90)) continue;
        this.ducks.push({ x, z, y: this.L.waterLevelAt(x, z) + .05, a: rand() * 6.28, w: (rand() - .5) * .1, r: 3 + rand() * 6 }); k++;
      }
    }
    if (this.ducks.length) {
      this.duckMesh = new THREE.InstancedMesh(this._own(duck()), this.material, this.ducks.length);
      this.duckMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage); this.duckMesh.name = 'Ducks'; this.duckMesh.frustumCulled = false;
      this.group.add(this.duckMesh);
    }
    const birds = (kind, n, flap) => {
      const mesh = new THREE.InstancedMesh(this._own(birdGeometry(kind)), this._own(birdMaterial(uniforms, flap)), n);
      mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage); mesh.frustumCulled = false; mesh.castShadow = true; mesh.name = `Birds · ${kind}`;
      this.group.add(mesh); return { mesh, agents: Array.from({ length: n }, () => ({ alive: false })) };
    };
    // ([ascenso polish, 12 Dec] birds: { low, high } — the kinds wheeling low and soaring high; Ascenso: gallinazos in both,
    //  no Glacier ravens or golden eagle over Cali)
    const B = config.birds || {};
    this.ravens = birds(B.low || 'raven', config.ravens ?? 4, B.low === 'gallinazo' ? 2.2 : 7);
    this.eagles = birds(B.high || 'eagle', config.eagles ?? 1, 2.6);
  }

  _own(x) { this.disposables.push(x); return x; }
  _frame(s) { return this.L.frameAt(Math.max(0, Math.min((this.route.turnS || this.route.total) - 1, s))); }

  /**
   * A set piece: animals at fixed places beside the road.
   *   { kind, atM, count, where: "uphill" | "valley" | "shoulder" | "wall", lateralM: [min, max], spacingM }
   * "wall" sits them on top of the guardwall (the first stretch of wall from atM on), "shoulder" just off the
   * travelled lane, facing across the road.
   */
  _moment(mo) {
    const out = [], rand = randomSequence(Math.floor(mo.atM * 3) + 11), up = V(0, 1, 0);
    const F = (s) => this._frame(s);
    const valleySide = (p) => (this.L.baseHeight(p.x - p.fz * 16, p.z + p.fx * 16) < this.L.baseHeight(p.x + p.fz * 16, p.z - p.fx * 16) ? 1 : -1);
    for (let k = 0; k < (mo.count || 1); k++) {
      let s = mo.atM + k * (mo.spacingM ?? 4) + (rand() - .5) * 2, p = F(s), vs = valleySide(p), side, off, y, yaw;
      if (mo.where === 'wall') {
        // walk on to where the ground falls away under the wall
        for (let t = 0; t < 400 && p.y - this.L.heightAt(p.x - p.fz * vs * 18, p.z + p.fx * vs * 18) < 4; t += 3) { s += 3; p = F(s); vs = valleySide(p); }
        side = vs; off = 3.5 + 1.1; y = p.y + .66;
        yaw = Math.atan2(p.fz * side, -p.fx * side);   // facing the road
      } else if (mo.where === 'shoulder') {
        side = mo.side ?? -vs; off = 3.5 + .7 + rand() * .8;
        yaw = Math.atan2(p.fz * side, -p.fx * side) + (rand() - .5) * .8;   // looking across the road
      } else {
        side = mo.where === 'valley' ? vs : -vs;
        const [a, b] = mo.lateralM || [14, 30]; off = a + rand() * (b - a);
        yaw = Math.atan2(p.fz * side, -p.fx * side) + (rand() - .5) * 1.4;   // roughly toward the road
      }
      const x = p.x - p.fz * side * off, z = p.z + p.fx * side * off;
      y ??= this.L.heightAt(x, z) - .04;
      this.q.setFromAxisAngle(up, yaw);
      const sc = (mo.scale ?? 1) * (.92 + rand() * .16);
      out.push(this.m.compose(V(x, y, z), this.q, V(sc, sc, sc)).clone());
    }
    return out;
  }

  /** Matrices for a group of animals around a point on the road (or beside it). */
  _herd(h, { maxSlope, minRoad }) {
    const out = [], base = this._frame(h.atM), rand = randomSequence(Math.floor(h.atM * 7) + 3);
    const side = h.side || (rand() < .5 ? 1 : -1), lat = h.lateralM || 0;
    const cx = base.x - base.fz * side * lat, cz = base.z + base.fx * side * lat;
    for (let k = 0, tries = 0; k < (h.count || 5) && tries < 800; tries++) {
      const r = Math.sqrt(rand()) * (h.radiusM || 300), a = rand() * Math.PI * 2;
      const x = cx + Math.cos(a) * r, z = cz + Math.sin(a) * r, y = this.L.heightAt(x, z);
      const slope = Math.hypot(this.L.heightAt(x + 3, z) - y, this.L.heightAt(x, z + 3) - y) / 3;
      if (slope > maxSlope || this.index.nearest(x, z, minRoad) || this.L.isWater?.(x, z, y) || this.L.bridgeAt(x, z, 8)) continue;
      if (this.L.sites?.some((t) => Math.hypot(x - t.x, z - t.z) < Math.hypot(t.hw, t.hl))) continue;
      this.q.setFromAxisAngle(V(0, 1, 0), rand() * Math.PI * 2);
      const s = .9 + rand() * .25;
      out.push(this.m.compose(V(x, y - .04, z), this.q, V(s, s, s)).clone()); k++;
    }
    return out;
  }

  tick(dt, camera) {
    const cam = camera.position || camera, t = this.u.uTime.value;   // [review 27 Nov] scratch _P / ONE (was a new Vector3 per animal per frame)
    // the grizzly: a slow amble with a rolling gait, turning at the ends of its beat
    this.bears.forEach((b, i) => {
      b.t += dt;
      const along = Math.sin(b.t * .02) * 30, x = b.x + Math.cos(b.a) * along, z = b.z + Math.sin(b.a) * along;
      const dir = Math.cos(b.t * .02) >= 0 ? 1 : -1;
      this.e.set(0, Math.atan2(Math.cos(b.a) * dir, Math.sin(b.a) * dir), Math.sin(b.t * 2.4) * .03); this.q.setFromEuler(this.e);
      this.bearMesh.setMatrixAt(i, this.m.compose(_P.set(x, this.L.heightAt(x, z) - .05 + Math.abs(Math.sin(b.t * 2.4)) * .05, z), this.q, ONE));
    });
    if (this.bearMesh) this.bearMesh.instanceMatrix.needsUpdate = true;
    this.ducks.forEach((d, i) => {
      d.a += d.w * dt;
      const x = d.x + Math.cos(d.a) * d.r, z = d.z + Math.sin(d.a) * d.r;
      this.e.set(0, Math.atan2(-Math.sin(d.a) * Math.sign(d.w || 1), Math.cos(d.a) * Math.sign(d.w || 1)), 0); this.q.setFromEuler(this.e);
      this.duckMesh.setMatrixAt(i, Math.hypot(x - cam.x, z - cam.z) > 700 ? HIDE : this.m.compose(_P.set(x, d.y + Math.sin(t * 1.3 + i) * .02, z), this.q, ONE));
    });
    if (this.duckMesh) this.duckMesh.instanceMatrix.needsUpdate = true;
    // ravens circle low over the ground near you; the eagle soars high over the ridges
    const circle = ({ mesh, agents }, minR, maxR, above, speed, far) => {
      agents.forEach((a, i) => {
        if (!a.alive || Math.hypot(a.cx - cam.x, a.cz - cam.z) > far) {
          const ang = this.rand() * Math.PI * 2, d = 150 + this.rand() * (far * .5);
          const cx = cam.x + Math.cos(ang) * d, cz = cam.z + Math.sin(ang) * d;
          Object.assign(a, { alive: true, cx, cz, r: minR + this.rand() * (maxR - minR), h: this.L.heightAt(cx, cz) + above[0] + this.rand() * (above[1] - above[0]), w: speed * (.8 + this.rand() * .4) * (this.rand() < .5 ? 1 : -1), a: this.rand() * 6.28 });
        }
        a.a += a.w * dt;
        const x = a.cx + Math.cos(a.a) * a.r, z = a.cz + Math.sin(a.a) * a.r;
        this.e.set(0, Math.atan2(-Math.sin(a.a) * Math.sign(a.w), Math.cos(a.a) * Math.sign(a.w)), -Math.sign(a.w) * .3); this.q.setFromEuler(this.e);
        mesh.setMatrixAt(i, this.m.compose(_P.set(x, Math.max(a.h, this.L.heightAt(x, z) + 25) + Math.sin(t * .7 + i) * 2, z), this.q, ONE));
      });
      mesh.instanceMatrix.needsUpdate = true;
    };
    circle(this.ravens, 25, 70, [35, 90], .3, 900);
    circle(this.eagles, 120, 220, [180, 320], .09, 2600);
  }

  setNight(v) { this.group.visible = v < .5; }

  dispose() {
    this.group.removeFromParent();
    this.group.children.forEach((m) => m.isInstancedMesh && m.dispose());
    this.disposables.forEach((d) => d.dispose());
  }
}
