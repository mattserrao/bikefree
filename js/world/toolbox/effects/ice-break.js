// A tower of ice that breaks off a glacier's wall as the ride comes by: it stirs, leans out, goes over, bursts on the ground into blocks that roll and lie still, in a cloud of powder. [furka treatment, 26 Dec 2026]
//
//   scene "iceBreaks": [{ "at": [lat, lon]: the middle of its foot, "footM": the ground there, height above the sea, "highM": 26, "wideM": 11, "headDeg": the compass way it falls, "fromM": it stirs when the ride passes this metre, "toM": from here on it is over (a ride that starts later finds the blocks lying), "blocks": 26, "spreadM": 26, "seed": 3 }]
//   const B = new IceBreaks(parent, list, { toLocal, heightAt, whereAt, uTime, low, engine })      B.tick(dt, camera) · B.dispose()
// It happens once a ride, and again if the ride goes back before "fromM". Two draws and its powder (effects/swell-bursts.js). Give the fall room: nothing of it goes further than highM + spreadM from its foot.
import * as THREE from '../../../../vendor/three.js';
import { iceMaterial, glowFor } from '../materials/ice.js';
import { bergGeometry } from './icebergs.js';
import { SwellBursts } from './swell-bursts.js';
import { randomSequence } from '../core/random.js';

const ss = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
export const BURST = 4.1, LAST = 11;      // seconds after it stirs: when it strikes the ground; when all lies still
/** how far over the tower leans t seconds after it stirs (radians), and how far it has slid down        pure */
export function leanAt(t) { const s = Math.max(0, t - 1.2); return { lean: .035 * ss(0, 1.2, t) + Math.min(1.42, .165 * s * s), slip: .6 * ss(.2, 1.2, t) + .9 * ss(1.2, 3.4, t) }; }
/** a block's way after the burst: thrown out at (v out, v up) from height h, it falls, bounces twice and rolls to rest → [metres out, height over the ground, how far round it has turned]        pure */
export function blockAt(t, h, out, up) {
  const g = 9; let y = h, v = up, x = 0, left = Math.max(0, t), u = out, turn = 0;
  for (let k = 0; k < 3; k++) { const land = (v + Math.sqrt(v * v + 2 * g * y)) / g, d = Math.min(left, land); x += u * d; turn += u * d * .35; if (left <= land) return [x, Math.max(0, y + v * d - g / 2 * d * d), turn]; left -= land; y = 0; v = Math.min(5, (g * land - v) * .26); u *= .55; }
  const roll = u * .8 * (1 - Math.exp(-left / .8)); return [x + roll, 0, turn + roll * .35];
}

/** A tower of ice as it splits from a wall: columns side by side, each with its own flat faces and its own broken top, thinner upwards; W × H × D m, its foot at 0. aIce as materials/ice.js wants it */
export function towerGeometry(seed, W, H, D, low = false) {
  const R = randomSequence(seed * 911 + 5), pos = [], ice = [], n = low ? 5 : 7, put = (a, b, c, s) => { for (const p of [a, b, c]) { pos.push(...p); const y = p[1] / H; ice.push(Math.min(1, Math.max(0, .80 - .55 * ss(.80, 1.02, y) + s)), .06 + .14 * ss(.12, 0, y), .55 + .25 * y, 0); } };
  for (let k = 0; k < n; k++) {
    const u = n > 1 ? k / (n - 1) - .5 : 0, mid = 1 - Math.abs(u) * 1.1, cx = u * W * .74, cz = (R() - .5) * D * .34, r = W * (.17 + .07 * R()) * (.8 + .4 * mid), top = H * (.56 + .44 * mid * (.8 + .2 * R())) , sides = 6, a0 = R() * 6, lean = [(R() - .5) * .9, (R() - .5) * .7], tone = (R() - .5) * .22, rows = low ? 4 : 7, ring = [];
    const cut = Array.from({ length: sides }, () => .82 + .32 * R()), broke = Array.from({ length: sides }, () => 1 - .15 * R());
    for (let j = 0; j <= rows; j++) { const q = j / rows, thin = 1.1 - .34 * q ** 1.6, row = []; for (let i = 0; i < sides; i++) { const a = a0 + (i + (R() - .5) * .16) / sides * 6.28319, rr = r * cut[i] * thin * (1 + (R() - .5) * .10); row.push([cx + lean[0] * q + Math.cos(a) * rr, top * q * (j === rows ? broke[i] : 1), cz + lean[1] * q + Math.sin(a) * rr * (D / W) * 1.5]); } ring.push(row); }
    for (let j = 0; j < rows; j++) for (let i = 0; i < sides; i++) { const m = (i + 1) % sides, a = ring[j][i], b = ring[j][m], c = ring[j + 1][m], d = ring[j + 1][i], s = tone + (i % 2 ? .07 : -.05); put(a, d, b, s); put(b, d, c, s); }
    const cap = [cx + lean[0], top * (.93 + .1 * R()), cz + lean[1]]; for (let i = 0; i < sides; i++) put(ring[rows][i], cap, ring[rows][(i + 1) % sides], -.4);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('aIce', new THREE.Float32BufferAttribute(ice, 4)); g.computeVertexNormals(); return g;
}

export class IceBreaks {
  constructor(parent, list, { toLocal, heightAt, whereAt, uTime, low = false, engine = true }) {
    this.group = new THREE.Group(); this.group.name = 'Ice that breaks'; parent.add(this.group); this.whereAt = whereAt; this.mat = iceMaterial({ kind: 'berg', gain: engine ? .72 : 1.05, glow: glowFor(engine) * 1.1, uTime }); this.pale = iceMaterial({ kind: 'berg', gain: engine ? 1.15 : 1.5, glow: glowFor(engine) * .7, uTime }); this.v = { M: new THREE.Matrix4(), Q: new THREE.Quaternion(), P: new THREE.Vector3(), S: new THREE.Vector3(), E: new THREE.Euler() };
    this.all = list.map((q) => {
      const p = toLocal(...q.at), a = (q.headDeg || 0) * Math.PI / 180, dx = Math.sin(a), dz = -Math.cos(a), H = q.highM ?? 26, W = q.wideM ?? 11, R = randomSequence((q.seed ?? 3) * 977), many = Math.round((q.blocks ?? 26) * (low ? .6 : 1)), spread = q.spreadM ?? 26, foot = q.footM ?? heightAt(p.x, p.z);
      const tower = new THREE.Mesh(towerGeometry(q.seed ?? 3, W, H, W * .8, low), this.pale); tower.name = 'Ice tower'; tower.castShadow = tower.receiveShadow = true; tower.userData.bake = false; this.group.add(tower);
      const blocks = new THREE.InstancedMesh(bergGeometry(6, 23, low ? 2 : 3), this.mat, many); blocks.name = 'Ice blocks'; blocks.castShadow = blocks.receiveShadow = true; blocks.userData.bake = false; blocks.frustumCulled = false; this.group.add(blocks);
      const B = Array.from({ length: many }, () => { const k = R(), up = R(), side = (R() - .5) * 2, size = 1.1 + 3.6 * R() ** 2.2, along = H * (.25 + .7 * k), end = blockAt(60, 2, 2 + 8 * R(), 1 + 4 * up); return { along, side: side * W * .45, vs: side * 2.6, h: 1 + 3 * up, out: Math.min(9, 1.2 + (spread / 26) * 7.5 * R() * k), up: 1 + 5 * up, size, e: [R() * 6, R() * 6, R() * 6], end }; });
      for (const s of B) { const [o] = blockAt(60, s.h, s.out, s.up), l = s.side + s.vs * 2.4, x = p.x + dx * (s.along + o) - dz * l, z = p.z + dz * (s.along + o) + dx * l; s.y = heightAt(x, z); }
      const far = 400, up = (s) => 1 - s / far, puff = (s, o, highM, wideM, puffs, sizeM, k) => ({ atM: o, right: 0, y: heightAt(p.x + dx * o, p.z + dz * o) - .5, everyS: far, phase: up(s), highM, wideM, puffs, sizeM, gust: [dx * k, dz * k] });
      const jets = [puff(.4, 1, H * .5, 5, 40, 2.4, .4), puff(2.2, 2, H * .35, 8, 34, 2.8, 1), puff(BURST - .15, H * .35, H * .55, 15, 150, 5.2, 2.6), puff(BURST, H * .75, H * .62, 20, 220, 6.4, 4), puff(BURST + .25, H * 1.0, H * .40, 24, 190, 6.2, 5.2), puff(BURST + .9, H * .6, H * .3, 24, 90, 7, 2)], powder = new SwellBursts(this.group, jets, { frameAt: (m) => ({ x: p.x + dx * m, z: p.z + dz * m, fx: dx, fz: dz }), low });
      const o = { q, p, dx, dz, H, W, foot, tower, blocks, B, powder, t: -1, axis: new THREE.Vector3(-dz, 0, dx).normalize(), yaw: Math.atan2(dx, dz) }; this._pose(o); return o;
    });
  }
  _pose(o) {
    const { M, Q, P, S, E } = this.v, t = o.t, { lean, slip } = leanAt(t), burst = t >= BURST; o.tower.visible = !burst; if (!burst) { Q.setFromAxisAngle(this.v.S.set(o.dz, 0, -o.dx).normalize(), lean); o.tower.quaternion.copy(Q).multiply(new THREE.Quaternion().setFromAxisAngle(P.set(0, 1, 0), o.yaw)); o.tower.position.set(o.p.x + o.dx * slip * .5, o.foot - slip, o.p.z + o.dz * slip * .5); }
    o.blocks.visible = burst; if (burst) o.B.forEach((s, i) => { const u = t - BURST, [out, y, turn] = blockAt(u, s.h, s.out, s.up), l = s.side + s.vs * Math.min(u, 2.4), a = s.along + out; E.set(s.e[0] + turn, s.e[1], s.e[2] + turn * .4); M.compose(P.set(o.p.x + o.dx * a - o.dz * l, s.y + y - s.size * .06, o.p.z + o.dz * a + o.dx * l), Q.setFromEuler(E), S.setScalar(s.size)); o.blocks.setMatrixAt(i, M); }); if (burst) o.blocks.instanceMatrix.needsUpdate = true;
    o.powder.mesh.visible = t > .3 && t < 24; o.powder.t.value = Math.max(0, t);
  }
  tick(dt, camera) {
    const c = camera?.position; for (const o of this.all) {
      if (c && Math.hypot(c.x - o.p.x, c.z - o.p.z) > 1500) { o.tower.visible = o.t < BURST; continue; }
      const s = c ? this.whereAt(c) : null; if (s != null) { if (s < o.q.fromM - 25) { if (o.t !== -1) { o.t = -1; this._pose(o); } continue; } if (o.t < 0 && s >= o.q.fromM) o.t = s > o.q.toM ? 99 : 0; }
      if (o.t >= 0 && o.t < 30) { o.t += Math.min(.1, dt || 0); this._pose(o); }
    }
  }
  dispose() { for (const o of this.all) { o.tower.geometry.dispose(); o.blocks.geometry.dispose(); o.blocks.dispose(); o.powder.dispose(); } this.mat.dispose(); this.pale.dispose(); this.group.removeFromParent(); }
}
