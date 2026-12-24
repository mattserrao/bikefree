// Fewer triangles for the route's own models, whichever route it is, without a change to be seen.
//   herds, fences, lamps (one model, many copies): only the copies in view are drawn, those far off with fewer triangles — each level leaves out only
//     what is smaller than about half a pixel from where it takes over — and only those near enough to throw a shadow into view are in the shadow maps.
//   long merged models (a line of pylons, a street's lights): cut into pieces that are drawn when they are in view.
// Nothing is asked of the models: what holds still and is big enough is taken, and given back if its owner ever moves it.
import * as THREE from '../../vendor/three.js';
import { MeshoptSimplifier } from '../../vendor/meshopt_simplifier.module.js';
import { lodDistance } from '../world/toolbox/core/geo-lod.js';

const ERR = [.025, .08, .25], MIN = 12000, LONG = 500, CELL = 260, WHOLE = 25000, PIECE = 4000;   // (a model is cut from WHOLE triangles up, into pieces of PIECE at the least on the average: each piece is a draw call)
const NOT = /^Engine(?! tower)|LOD|Sky|moving|birds|rider|pacer|ghost|spectator|crowd|traffic|street kit|cloud|weather|mist|water|lake/i;
let ready = false; MeshoptSimplifier.ready?.then(() => { ready = true; }, () => {});
const FLAGS = ['engK', 'engS', 'eng3', 'engR', 'stone', 'cut'];
const triangles = (g) => (g.index?.count ?? g.attributes.position?.count ?? 0) / 3;
const loose = (g) => { const a = g.attributes.position; if (!a?.array?.length || a.isInterleavedBufferAttribute || Object.values(g.attributes).some((q) => q.isInstancedBufferAttribute) || Object.keys(g.morphAttributes || {}).length || g.groups.length || g.drawRange.count !== Infinity) return null; return a; };
const indexOf = (g) => (g.index ? Uint32Array.from(g.index.array) : Uint32Array.from({ length: g.attributes.position.count }, (_, i) => i));
const withIndex = (g, idx) => { const q = new THREE.BufferGeometry(); for (const k in g.attributes) q.setAttribute(k, g.attributes[k]); q.setIndex(new THREE.BufferAttribute(g.attributes.position.count > 65535 ? idx : new Uint16Array(idx), 1)); q.boundingBox = g.boundingBox; q.boundingSphere = g.boundingSphere; return q; };
/** Fewer triangles over the same corners: [{ geometry, from (m a metre of scale) }], the whole one first. */
function levels(g) {
  const out = [{ g, from: 0 }], a = g.attributes.position; if (!ready || triangles(g) < 120) return out; const pos = a.array instanceof Float32Array && a.itemSize === 3 && !a.normalized ? a.array : Float32Array.from({ length: a.count * 3 }, (_, i) => a.getComponent((i / 3) | 0, i % 3)); let idx = indexOf(g), n = idx.length;
  MeshoptSimplifier.useExperimentalFeatures = true; for (const e of ERR) { let s; try { [s] = MeshoptSimplifier.simplify(idx, pos, 3, 0, e, ['ErrorAbsolute', 'Prune']); } catch { return out; } if (s.length < 12 || s.length > n * .75) continue; out.push({ g: withIndex(g, s), from: lodDistance(e) }); idx = s; n = s.length; } return out;
}
/** [km18 treatment] Cells of under `min` corners go in with the smallest cell beside them (a route's own, routes.js `pieces`: the least triangles a piece has): fewer, fuller draws. cells: 'x,z' → [corner …] */
export function gather(cells, min) {
  for (let again = true; again;) { again = false; for (const [k, c] of [...cells].sort((a, b) => a[1].length - b[1].length)) { if (c.length >= min) break; const [x, z] = k.split(',').map(Number); let best = null; for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) { const q = `${x + a},${z + b}`; if ((a || b) && cells.has(q) && (!best || cells.get(q).length < cells.get(best).length)) best = q; } if (!best) continue; cells.set(best, cells.get(best).concat(c)); cells.delete(k); again = true; break; } }
  return cells;
}
const _s = new THREE.Sphere(), _m = new THREE.Matrix4(), _f = new THREE.Frustum(), _p = new THREE.Vector3(), _d = new THREE.Vector3();

export class Thinner {
  constructor(scene, { atLeast = 0 } = {}) { this.atLeast = atLeast; this.scene = scene; this.herds = []; this.seen = new WeakSet(); this.at = new THREE.Vector3(1e9, 0, 0); this.dir = new THREE.Vector3(); this.n = 0; this.stats = { herds: 0, cut: 0 }; }
  /** Looks over what has come into the scene. Before its first drawing: some models let their corners go once the graphics card has them. */
  scan() {
    if (!ready) return; const walk = (o) => { if (o.userData.replaced || o.isLOD) return; if (o.isMesh && !this.seen.has(o)) { this.seen.add(o); try { this._take(o); } catch (e) { console.warn('thin:', o.name, e.message); } } for (const c of [...o.children]) if (!c.userData.thin) walk(c); }; walk(this.scene);
  }
  _take(o) {
    if (o.isSkinnedMesh || o.isBatchedMesh || !o.frustumCulled || !o.name || NOT.test(o.name) || Array.isArray(o.material) || o.material?.transparent || o.layers.mask !== 1 || o.children.length || !loose(o.geometry)) return; for (let q = o.parent; q; q = q.parent) if (/rider|Engine (trees|under)|LOD/.test(q.name)) return;
    const n = triangles(o.geometry); if (o.isInstancedMesh) { if (o.count > 2 && n * o.count >= MIN && o.instanceMatrix.usage !== THREE.DynamicDrawUsage && !o.morphTexture) this._herd(o, n); return; }
    if (n >= WHOLE) this._cut(o);
  }
  _child(o, m) { m.name = o.name; m.castShadow = o.castShadow; m.receiveShadow = o.receiveShadow; m.renderOrder = o.renderOrder; m.customDepthMaterial = o.customDepthMaterial; m.matrixAutoUpdate = false; for (const k of FLAGS) if (o.userData[k] !== undefined) m.userData[k] = o.userData[k]; m.userData.bake = o.userData.bake; m.userData.thin = true; this.seen.add(m); o.add(m); return m; }
  _herd(o, tris) {
    if (!o.geometry.boundingSphere) o.geometry.computeBoundingSphere(); if (!o.geometry.boundingBox) o.geometry.computeBoundingBox(); o.updateWorldMatrix(true, false); const n = o.count, M = o.instanceMatrix.array, B = o.geometry.boundingSphere, L = levels(o.geometry), at = new Float32Array(n * 5), tall = o.geometry.boundingBox.max.y;
    for (let i = 0; i < n; i++) { _s.copy(B).applyMatrix4(_m.fromArray(M, i * 16).premultiply(o.matrixWorld)); at.set([_s.center.x, _s.center.y, _s.center.z, _s.radius, B.radius ? _s.radius / B.radius : 1], i * 5); }
    const meshes = L.map(({ g }) => { const m = new THREE.InstancedMesh(g, o.material, n); m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); if (o.instanceColor) { m.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(n * o.instanceColor.itemSize), o.instanceColor.itemSize); m.instanceColor.setUsage(THREE.DynamicDrawUsage); } m.frustumCulled = false; m.count = 0; m.visible = false; const h = { m, shade: 0, all: 0 }; m.onBeforeShadow = () => { m.count = h.shade; }; m.onAfterShadow = () => { m.count = h.all; }; this._child(o, m); return h; });
    o.layers.disableAll(); this.herds.push({ o, n, at, L, meshes, tall, world: o.matrixWorld.clone(), v: o.instanceMatrix.version, cv: o.instanceColor?.version ?? 0, mat: o.material, sum: -1 }); this.stats.herds++; void tris;
  }
  /** The owner has moved, recoloured or dressed it anew: its own again. */
  _giveBack(h) { for (const { m } of h.meshes) { m.removeFromParent(); m.dispose(); } h.o.layers.set(0); this.herds.splice(this.herds.indexOf(h), 1); }
  _cut(o) {
    if (!o.geometry.boundingBox) o.geometry.computeBoundingBox(); const b = o.geometry.boundingBox, w = Math.max(b.max.x - b.min.x, b.max.z - b.min.z); if (w < LONG) return; const g = o.geometry, a = g.attributes.position, idx = indexOf(g), size = Math.max(CELL, w / 4), cells = new Map();
    for (let t = 0; t < idx.length; t += 3) { const k = `${Math.floor((a.getX(idx[t]) - b.min.x) / size)},${Math.floor((a.getZ(idx[t]) - b.min.z) / size)}`; let c = cells.get(k); if (!c) cells.set(k, c = []); c.push(idx[t], idx[t + 1], idx[t + 2]); } if (cells.size < 2 || idx.length / 3 / cells.size < PIECE) return;
    if (this.atLeast) gather(cells, this.atLeast * 3);
    const v = new THREE.Vector3(); for (const c of cells.values()) { const q = withIndex(g, Uint32Array.from(c)), box = q.boundingBox = new THREE.Box3(); for (const i of c) box.expandByPoint(v.fromBufferAttribute(a, i)); q.boundingSphere = box.getBoundingSphere(new THREE.Sphere()); this._child(o, new THREE.Mesh(q, o.material)); } o.layers.disableAll(); this.stats.cut++;
  }
  /** Each frame: who is in view, and how fine. shadowM: how far the shadows go. */
  update(camera, shadowM = 210) {
    if (!this.herds.length) return; camera.getWorldPosition(_p); camera.getWorldDirection(_d); for (const h of [...this.herds]) if (h.o.instanceMatrix.version !== h.v || (h.o.instanceColor?.version ?? 0) !== h.cv || h.o.count !== h.n || h.o.material !== h.mat || !h.o.matrixWorld.equals(h.world)) this._giveBack(h);
    if (++this.n % 15 && _p.distanceToSquared(this.at) < 1 && _d.dot(this.dir) > .9998) return; this.at.copy(_p); this.dir.copy(_d); _f.setFromProjectionMatrix(_m.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse.copy(camera.matrixWorld).invert()), camera.coordinateSystem, camera.reversedDepth);
    for (const h of this.herds) {
      const { at, meshes, L, n } = h, pick = h.pick ||= new Int32Array(n), reach = Math.min(shadowM + 10, h.tall * 9 + 30); let sum = 0; for (let i = 0; i < n; i++) { const o = i * 5, r = at[o + 3], d = Math.hypot(at[o] - _p.x, at[o + 1] - _p.y, at[o + 2] - _p.z) - r; let l = 0; for (let k = L.length - 1; k > 0; k--) if (d > L[k].from * at[o + 4]) { l = k; break; }
        _s.center.set(at[o], at[o + 1], at[o + 2]); _s.radius = r + 3; const sun = h.o.castShadow && d < shadowM + 10, seen = _f.intersectsSphere(_s); pick[i] = seen ? (sun ? 1 : 2) + l * 4 : sun && d < reach ? 1 + l * 4 : 0; sum = (Math.imul(sum, 31) + pick[i]) | 0; }
      if (sum === h.sum) continue; h.sum = sum; const M = h.o.instanceMatrix.array, C = h.o.instanceColor?.array, w = h.o.instanceColor?.itemSize || 0;
      meshes.forEach((e, l) => { const m = e.m; let c = 0; for (let pass = 1; pass < 3; pass++) { for (let i = 0; i < n; i++) if (pick[i] === pass + l * 4) { m.instanceMatrix.array.set(M.subarray(i * 16, i * 16 + 16), c * 16); if (C) m.instanceColor.array.set(C.subarray(i * w, i * w + w), c * w); c++; } if (pass === 1) e.shade = c; } e.all = m.count = c; m.visible = c > 0; for (const [b, s] of [[m.instanceMatrix, 16], [m.instanceColor, w]]) if (b && c) { b.clearUpdateRanges(); b.addUpdateRange(0, c * s); b.needsUpdate = true; } });
    }
  }
  dispose() { for (const h of [...this.herds]) this._giveBack(h); }
}
