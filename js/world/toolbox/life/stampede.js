// A great herd at full gallop beside the rider: it stands and grazes until he is close, breaks into a run, keeps his pace along the road in a cloud of dust, then draws ahead, crosses the road well in front of him and is gone over the plain. [hellsgate treatment, 25 Dec 2026]
//
//   scene "stampede": [{ "fromM", "toM": the rider's metres it lasts for, "side": "left" | "right" where it runs, "kind": a name in figures/animals.js ANIMALS, or a list (the first the commonest), "count": 40, "lat": m from the road's middle to the nearest of them, 9; "wideM": how broad the herd is, 13; "longM": and how long, 46; "awayM": how far off it ends on the other side, 120; "dust": its colour, "#b98a63", false: none; "scale": 1.1, "onM": they run on top of a wall beside the road, so high over it, and jump down where they turn off, "smooth": true: near ones in their smooth bodies (js/engine/beasts.js) [capepoint treatment] }]
//   const S = new Stampede(parent, list, { frameAt, heightAt, where: (camera position) → the rider's metre or null, low, land })      S.tick(dt, camera) · S.light(sun, sky) · S.dispose()
// Where it is follows from where the rider is alone, so it keeps any pace and nobody is in his lane: it crosses at least 40 m ahead of him. One draw a kind and one for the dust.
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';
import { animalGeometry, animalMaterial } from './figures/animals.js';
import { SoftPuffs } from '../effects/soft-puffs.js';

const ss = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); }, mix = (a, b, t) => a + (b - a) * t;
/** The herd's middle for a rider at metre s: { m: the road's metre it is beside, lat: metres from the road's middle, + its own side, run: 0–1 }        pure */
export function herdPath(c, s) {
  if (c.stays) {      // [cairo] horsemen, a caravan: they come up beside him, ride along a little ahead and turn off on their own side
    const p = (s - c.fromM) / (c.toM - c.fromM), L = (c.longM ?? 46) / 2, own = (c.lat ?? 9) + (c.wideM ?? 13) / 2, start = c.fromM + 40 + L, k = ss(.02, .16, p); return { m: p < .02 ? start : Math.max(start, s + mix(40 + L, (c.leadM ?? 16) + L * .5, k)), lat: mix(own + 7, own, ss(.03, .2, p)) + (c.awayM ?? 120) * ss(.84, 1.06, p), run: ss(.015, .06, p) * (1 - ss(1.04, 1.1, p)) };
  }
  const long = c.toM - c.fromM, p = (s - c.fromM) / long, w = (c.wideM ?? 13) / 2, own = (c.lat ?? 9) + w, L = (c.longM ?? 46) / 2, start = c.fromM + 40 + L, lead = mix(mix(40 + L, 10, ss(.03, .16, p)), 58 + L, ss(.56, .74, p)) + 60 * ss(.86, 1, p), run = ss(.015, .06, p) * (1 - ss(1.02, 1.08, p)), over = ss(.74, .87, p), away = ss(.85, 1.04, p);
  return { m: p < .02 ? start : Math.max(start, s + lead), lat: mix(mix(own + 5, own, ss(.05, .2, p)), -(own + 6), over) - (c.awayM ?? 120) * away, run };
}

export class Stampede {
  constructor(parent, list, { frameAt, heightAt, where, low = false, land = () => null }) {
    Object.assign(this, { frameAt, heightAt, where, land }); this.group = new THREE.Group(); this.group.name = 'Stampede'; parent.add(this.group); this._m = new THREE.Matrix4(); this._q = new THREE.Quaternion(); this._e = new THREE.Euler(0, 0, 0, 'YXZ'); this._v = new THREE.Vector3(); this._s = new THREE.Vector3(); const col = new THREE.Color();
    this.sets = list.map((c, i) => {
      const R = randomSequence(5209 + i * 17), n = Math.ceil((c.count || 40) * (low ? .5 : 1)), kinds = [].concat(c.kind || 'zebra'), L = (c.longM ?? 46) / 2, W = (c.wideM ?? 13) / 2, A = [], clock = { value: 0 }; if (c.fileM) for (let q = 0; q < n; q++) A.push({ a: ((n - 1) / 2 - q) * c.fileM + (R() - .5) * (c.looseM ?? .5), b: (R() - .5) * W * .5, kind: kinds[q % kinds.length], turn: R() * 6.283, ph: R(), k: .95 + .1 * R() }); for (let q = 0; !c.fileM && A.length < n && q < n * 60; q++) { const a = (R() * 2 - 1), b = (R() * 2 - 1); if (a * a + b * b * .7 > 1.15) continue; const p = { a: a * L, b: b * W, kind: kinds[A.length === 0 || R() < .7 ? 0 : Math.floor(R() * kinds.length)], turn: R() * 6.283, ph: R(), k: .92 + .16 * R() }; if (!A.some((o) => Math.abs(o.a - p.a) < 2.3 && Math.abs(o.b - p.b) < 1.15)) A.push(p); }
      const by = new Map(); for (const p of A) (by.get(p.kind) || by.set(p.kind, []).get(p.kind)).push(p);
      const meshes = [...by].map(([kind, P]) => { const mat = animalMaterial(kind, clock); mat.userData.runs = true; const w = (mat.userData.uniforms || {}).uWalk; if (w) w.value = -Math.abs(w.value || .8); const g = new THREE.InstancedMesh(animalGeometry(kind), mat, P.length); g.customDepthMaterial = mat.userData.depth; g.instanceMatrix.setUsage(THREE.DynamicDrawUsage); P.forEach((p, k) => g.setColorAt(k, col.setRGB(p.ph, 1, 0))); g.castShadow = g.receiveShadow = true; g.frustumCulled = false; g.name = `Stampede ${kind}`; g.userData.list = P; g.visible = false; this.group.add(g); return g; });
      const N = low ? 110 : 320, dust = new SoftPuffs({ max: N, color: c.dust || '#b98a63', life: 5.5, wind: [2.4, -1.2], alpha: .72, farM: 620, name: 'Stampede dust' }); dust.commit(N); for (let k = 0; k < N; k++) dust.set(k, 0, -999, 0, -99, 0, 1, 0); this.group.add(dust.mesh); dust.mesh.visible = false; return { c, A, R, meshes, clock, dust, N, next: 0, owe: 0, m: null, lat: 0 };
    });
  }
  _place(S, m, lat, p, run) { const sg = S.c.side === 'left' ? -1 : 1, f = this.frameAt(Math.max(0, m + p.a)), l = (lat + p.b) * sg, x = f.x - f.fz * l, z = f.z + f.fx * l, L = this.land(); let y = L?.has?.(x, z) ? L.linAt(x, z) : this.heightAt(x, z); if (Math.abs(l) < 5) y = Math.max(y, f.y - (Math.abs(l) < 3.6 ? 0 : .2)); if (S.c.onM != null && Math.abs(lat - (S.c.lat ?? 9) - (S.c.wideM ?? 13) / 2) < 1.2) y = f.y + S.c.onM; return { x, y, z, f }; }
  _puff(S, q, age) { const k = S.next++ % S.N, r = S.R(); S.dust.set(k, q.x + (r - .5) * 2, q.y + .15, q.z + (S.R() - .5) * 2, S.dust.time - age, 2.4 + 4.2 * S.R(), 3.2 + 4.2 * S.R(), .5 + .5 * S.R()); }
  tick(dt, camera) {
    const c = camera?.position; if (!c) return; const s0 = this.where?.(c), s = s0 == null ? null : s0 + 5;
    for (const S of this.sets) {
      const on = s != null && s > S.c.fromM - 420 && s < S.c.toM + 160; for (const g of S.meshes) g.visible = on; S.dust.mesh.visible = on && S.c.dust !== false; if (!on) { S.m = null; continue; }
      const h = herdPath(S.c, s), jump = S.m == null || Math.abs(h.m - S.m) > 70, k = jump ? 1 : 1 - Math.exp(-dt * 2), was = jump ? h.m : S.m, wasL = jump ? h.lat : S.lat; S.m = was + (h.m - was) * k; S.lat = wasL + (h.lat - wasL) * k; const went = Math.abs(S.m - was), side = S.lat - wasL, v = went / Math.max(dt, .001); S.clock.value += went * .30 + (jump ? .3 : 0); const moving = jump ? h.run : Math.min(1, v / 1.5) * Math.min(1, h.run * 3), ease = S.gal = jump ? h.run : (S.gal || 0) + (moving - (S.gal || 0)) * Math.min(1, dt * (moving > (S.gal || 0) ? 3 : .35)), sg = S.c.side === 'left' ? -1 : 1, size = S.c.scale ?? 1.1;
      // (which way they head: along the road, turned by how fast they leave it)
      const e = herdPath(S.c, s + 2), slip = jump ? Math.atan2(e.lat - h.lat, Math.max(.5, e.m - h.m)) : v > .3 ? Math.atan2(side, Math.max(went, 1e-3)) : S.slip || 0; S.slip = jump ? slip : (S.slip || 0) + (slip - (S.slip || 0)) * Math.min(1, dt * 3); let n = 0;
      S.dust.time += dt * Math.max(jump ? 1 : .10, moving);      // (when he stops to look the dust hangs in the air)
      if (S.c.smooth) { const f = this.frameAt(Math.max(0, S.m)), l = S.lat * sg; for (const g of S.meshes) (g.boundingSphere ||= new THREE.Sphere(new THREE.Vector3(), (S.c.longM ?? 46) / 2 + 4)).center.set(f.x - f.fz * l, f.y + 1, f.z + f.fx * l); }      // (where they are, so that near ones get their smooth bodies: js/engine/beasts.js)
      for (const g of S.meshes) { const U = g.material.userData.uniforms, fast = Math.abs(U.uWalk.value) * 8.976; U.uGallop.value = ease * (S.c.gait ?? 1); g.userData.list.forEach((p, i) => {
        const q = this._place(S, S.m, S.lat, p, h.run), road = Math.atan2(q.f.fx, q.f.fz), go = road - S.slip * sg, d = Math.atan2(Math.sin(go - p.turn), Math.cos(go - p.turn)), beat = (S.clock.value + p.ph * 97) * fast; this._e.set(Math.sin(beat + .4) * .09 * ease, p.turn + d * Math.min(1, h.run * 1.6), 0); this._q.setFromEuler(this._e); g.setMatrixAt(i, this._m.compose(this._v.set(q.x, q.y - .02 + (.5 + .5 * Math.sin(beat + 1.9)) * .20 * ease, q.z), this._q, this._s.setScalar(size * p.k)));
        if (jump && h.run > .5 && n < S.N) for (let j = 0; j < 4 && n < S.N; j++, n++) { const age = 5.2 * S.R(), w = herdPath(S.c, s - age * 6); this._puff(S, this._place(S, w.m, w.lat, p, 1), age); }
      }); g.instanceMatrix.needsUpdate = true; }
      if (!jump && moving > .1) { S.owe += dt * 40 * moving; while (S.owe > 1) { S.owe--; const p = S.A[Math.floor(S.R() * S.A.length)]; this._puff(S, this._place(S, S.m, S.lat, p, 1), 0); } } S.dust.commit(S.N);
    }
  }
  light(sun, sky) { for (const S of this.sets) S.dust.light(sun, sky); }
  dispose() { for (const S of this.sets) { for (const g of S.meshes) { g.material.userData.depth?.dispose(); g.material.dispose(); g.dispose(); } S.dust.dispose(); } this.group.removeFromParent(); }
}
