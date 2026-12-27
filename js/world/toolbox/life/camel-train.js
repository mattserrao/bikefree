// A train of working camels that walks beside the road in single file, a driver at its head, each animal with two people in the wooden seats that hang left and right of its hump. [timanfaya treatment, 25 Dec 2026]
//
//   scene "camelTrain": [{ "path": [[metre of the ride, metres right of the road (− left)], …] the way they walk, "count": 12, "gapM": 4.6, "atM": how far along its path (0–1) the leader is when the rider comes near, .3, "mps": .85, "riders": 0–1 how many carry people, .8, "scale": 1 }]
//     "line": [[lat, lon, metres over the sea], …] in place of "path": a way over open country, down the crest of a dune; "farM": how far off it is still drawn, 900; "kind": another animal, "camelLoad" with its bales (no seats then) [merzouga treatment, 26 Dec 2026]
//   const C = new CamelTrains(parent, list, { frameAt, heightAt, land, low })      C.tick(dt, camera) · C.dispose()
// They walk slowly enough never to reach the end of their way while anybody watches; far from the rider they stand at its beginning again. Three draws a train. Silent.
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';
import { animalGeometry, animalMaterial } from './figures/animals.js';

/** a point u metres along a walked line and the way it goes there        pure: { x, z, dx, dz } */
export function along(L, u) { u = Math.max(0, Math.min(L.at(-1).u, u)); let i = 1; while (i < L.length - 1 && L[i].u < u) i++; const a = L[i - 1], b = L[i], t = (u - a.u) / Math.max(.01, b.u - a.u), l = Math.hypot(b.x - a.x, b.z - a.z) || 1; return { x: a.x + (b.x - a.x) * t, z: a.z + (b.z - a.z) * t, dx: (b.x - a.x) / l, dz: (b.z - a.z) / l }; }
/** the height u metres along a line that has its own        pure */
export function level(L, u) { u = Math.max(0, Math.min(L.at(-1).u, u)); let i = 1; while (i < L.length - 1 && L[i].u < u) i++; const a = L[i - 1], b = L[i]; return a.y + (b.y - a.y) * (u - a.u) / Math.max(.01, b.u - a.u); }
/** two people in side seats, and a cloth over the hump; y 0 the ground, the head toward +z */
function load(seed, back) {
  const R = randomSequence(seed), parts = [], shirts = ['#c8443a', '#e8e0d0', '#3a6a9a', '#d8a03a', '#5a8a6a', '#8a4a7a'], skins = ['#d8a07c', '#c08a62', '#e0b090'], add = (g, c, x, y, z, rx = 0, rz = 0) => { const q = g.index ? g.toNonIndexed() : g; q.rotateX(rx).rotateZ(rz).translate(x, y, z); const n = q.attributes.position.count, C = new THREE.Color(c), a = new Float32Array(n * 3); for (let i = 0; i < n; i++) a.set([C.r, C.g, C.b], i * 3); q.setAttribute('color', new THREE.BufferAttribute(a, 3)); parts.push(q); }, box = (w, h, d) => new THREE.BoxGeometry(w, h, d), cap = (r, l) => new THREE.CapsuleGeometry(r, l, 3, 7);
  add(box(1.5, .07, .5), '#7a5236', 0, back + .10, 0); for (const s of [-1, 1]) { const x = s * .62, y = back - .22, shirt = shirts[Math.floor(R() * 6)], skin = skins[Math.floor(R() * 3)]; add(box(.52, .05, .62), '#7a5236', x, y, .02); add(box(.05, .42, .62), '#a5382c', x + s * .26, y + .22, .02); add(box(.52, .55, .05), '#7a5236', x, y + .28, -.30); add(box(.05, .5, .05), '#7a5236', s * .34, y + .2, .3);
    add(cap(.16, .34), shirt, x, y + .42, -.10); add(new THREE.SphereGeometry(.115, 9, 7), skin, x, y + .86, -.08); add(new THREE.SphereGeometry(.125, 8, 5, 0, 6.3, 0, 1.5), R() < .5 ? '#e8d8b0' : '#3a2a20', x, y + .885, -.085); if (R() < .6) add(new THREE.CylinderGeometry(.22, .22, .02, 10), '#e8d8b0', x, y + .90, -.08);
    for (const q of [-1, 1]) { add(cap(.065, .36), '#4a5a7a', x + q * .09, y + .12, .16, Math.PI / 2); add(cap(.055, .32), '#4a5a7a', x + q * .09, y - .16, .42); add(cap(.045, .34), shirt, x + q * .21, y + .42, .06, .9); } }
  let n = 0; for (const p of parts) n += p.attributes.position.count; const g = new THREE.BufferGeometry(); for (const k of ['position', 'normal', 'color']) { const a = new Float32Array(n * 3); let o = 0; for (const p of parts) { a.set(p.attributes[k].array, o); o += p.attributes[k].array.length; } g.setAttribute(k, new THREE.BufferAttribute(a, 3)); } return g;
}

export class CamelTrains {
  constructor(parent, list, { frameAt, heightAt, land = () => null, low = false, toLocal = null }) {
    this.group = new THREE.Group(); this.group.name = 'Camel train'; parent.add(this.group); this.heightAt = heightAt; this.land = land; this.o = { m: new THREE.Matrix4(), q: new THREE.Quaternion(), e: new THREE.Euler(0, 0, 0, 'YXZ'), v: new THREE.Vector3(), s: new THREE.Vector3(), c: new THREE.Color() }; this.mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .9 });
    this.sets = list.map((c, i) => { const kind = c.kind || 'dromedarySaddle', G = animalGeometry(kind); G.boundingBox || G.computeBoundingBox();
      const L = c.line ? c.line.map(([a, b, y]) => ({ ...toLocal(a, b), y })) : c.path.map(([s, r]) => { const f = frameAt(s); return { x: f.x - f.fz * r, z: f.z + f.fx * r }; }); let u = 0; L.forEach((q, k) => { if (k) u += Math.hypot(q.x - L[k - 1].x, q.z - L[k - 1].z); q.u = u; }); const n = Math.round((c.count ?? 12) * (low ? .7 : 1)), clock = { value: 0 }, m = animalMaterial(kind, clock), still = (o) => { const was = o.onBeforeCompile, key = o.customProgramCacheKey(); o.onBeforeCompile = (s, r) => { was.call(o, s, r); s.vertexShader = s.vertexShader.replace('if (walking > .5 && uWalk > 0.) {', 'if (false) {'); }; o.customProgramCacheKey = () => `${key}-straight`; }; still(m); still(m.userData.depth);
      const g = new THREE.InstancedMesh(G, m, n); g.customDepthMaterial = m.userData.depth; g.name = 'Camel train'; const R = randomSequence(77 + i), A = Array.from({ length: n }, () => ({ ph: R(), rides: R() < (c.riders ?? .8), v: R() < .5 ? 0 : 1, gap: (R() - .5) * .8 })); A.forEach((a, k) => g.setColorAt(k, this.o.c.setRGB(a.ph, 1, 0)));
      if (kind !== 'dromedarySaddle') for (const a of A) a.rides = false;
      const back = (c.backM ?? 1.62), rid = [0, 1].map((v) => { const q = new THREE.InstancedMesh(load(31 + i * 7 + v, back), this.mat, Math.max(1, A.filter((a) => a.rides && a.v === v).length)); q.name = 'Camel riders'; return q; }); for (const q of [g, ...rid]) { q.instanceMatrix.setUsage(THREE.DynamicDrawUsage); q.castShadow = q.receiveShadow = true; q.frustumCulled = false; q.userData.bake = false; this.group.add(q); }
      g.boundingSphere = new THREE.Sphere(new THREE.Vector3(L[0].x, 0, L[0].z), 12);      // (where the train is, kept true in tick: whoever gives near animals a finer body reads it)
      return { c, L, A, g, rid, clock, u: null, len: u, mid: along(L, u / 2) };
    });
  }
  tick(dt, camera) {
    const e = camera?.position || camera; if (!e) return; const D = this.land(), high = (x, z) => (D?.has?.(x, z) ? D.linAt(x, z) : this.heightAt(x, z)), o = this.o;
    for (const S of this.sets) {
      const d = Math.hypot(S.mid.x - e.x, S.mid.z - e.z), on = d < S.len / 2 + (S.c.farM ?? 900), sc = S.c.scale || 1; for (const q of [S.g, ...S.rid]) q.visible = on; if (!on) { S.u = null; continue; } if (S.u == null) S.u = S.len * (S.c.atM ?? .3); const v = S.c.mps ?? .85; S.u = Math.min(S.len, S.u + v * Math.min(dt, .2)); S.clock.value += dt * 1.05; const n = [0, 0], long = (S.A.length * (S.c.gapM ?? 4.6) * sc) / 2, mid = along(S.L, S.u - long); S.g.boundingSphere.center.set(mid.x, e.y ?? 0, mid.z); S.g.boundingSphere.radius = long + 6;
      S.A.forEach((a, k) => { const w = S.u - k * (S.c.gapM ?? 4.6) * sc - a.gap, p = along(S.L, w), y = S.c.line ? level(S.L, w) : high(p.x, p.z), y2 = S.c.line ? level(S.L, w + 1.2) : high(p.x + p.dx * 1.2, p.z + p.dz * 1.2), sway = Math.sin(S.clock.value * 3.0 + a.ph * 6.28); o.e.set(-Math.atan2(y2 - y, 1.2), Math.atan2(p.dx, p.dz), 0); o.q.setFromEuler(o.e); o.s.setScalar(sc); S.g.setMatrixAt(k, o.m.compose(o.v.set(p.x, y - .03, p.z), o.q, o.s)); if (a.rides) { o.e.x += .025 * sway; o.e.z = .030 * Math.cos(S.clock.value * 1.5 + a.ph * 6.28); o.q.setFromEuler(o.e); S.rid[a.v].setMatrixAt(n[a.v]++, o.m.compose(o.v.set(p.x, y - .03 + .02 * sway, p.z), o.q, o.s)); } });
      S.g.instanceMatrix.needsUpdate = true; S.rid.forEach((q, i) => { q.count = n[i]; q.instanceMatrix.needsUpdate = true; });
    }
  }
  dispose() { for (const S of this.sets) { S.g.material.userData.depth?.dispose(); S.g.material.dispose(); S.g.dispose(); for (const q of S.rid) { q.geometry.dispose(); q.dispose(); } } this.mat.dispose(); this.group.removeFromParent(); }
}
