// Reading an old kit model: the separate pieces it was put together from (a blob of leaves, a stone, a sheep), so that new
// shapes can stand in their very places, and what is left of it can stay.
import * as THREE from '../../vendor/three.js';

const PARTS = new WeakMap();
/** The joined-up pieces of a geometry: [{ min, max, c: middle, col: mean colour (linear), tris: [first corner of each face] }]. */
export function piecesOf(g) {
  let out = PARTS.get(g); if (out) return out; const P = g.attributes.position, K = g.attributes.color, n = P.count / 3, up = new Int32Array(n).map((_, i) => i), top = (i) => { while (up[i] !== i) i = up[i] = up[up[i]]; return i; }, at = new Map();
  for (let i = 0; i < P.count; i++) { const k = `${Math.round(P.getX(i) * 40)},${Math.round(P.getY(i) * 40)},${Math.round(P.getZ(i) * 40)}`, t = (i / 3) | 0, o = at.get(k); if (o == null) at.set(k, t); else { const a = top(o), b = top(t); if (a !== b) up[b] = a; } }
  const by = new Map(); for (let t = 0; t < n; t++) { const k = top(t); let q = by.get(k); if (!q) by.set(k, q = { min: [1e9, 1e9, 1e9], max: [-1e9, -1e9, -1e9], col: [0, 0, 0], tris: [] }); q.tris.push(t * 3); for (let j = 0; j < 3; j++) { const i = t * 3 + j, v = [P.getX(i), P.getY(i), P.getZ(i)]; for (let c = 0; c < 3; c++) { q.min[c] = Math.min(q.min[c], v[c]); q.max[c] = Math.max(q.max[c], v[c]); } if (K) { q.col[0] += K.getX(i); q.col[1] += K.getY(i); q.col[2] += K.getZ(i); } } }
  out = [...by.values()]; for (const q of out) { q.col = q.col.map((v) => v / (q.tris.length * 3)); q.c = q.min.map((v, i) => (v + q.max[i]) / 2); q.s = q.min.map((v, i) => q.max[i] - v); } PARTS.set(g, out); return out;
}
/** Pieces that stand within `gap` metres of each other, as one (the legs, body and head of a beast). */
export function gather(list, gap) {
  const up = list.map((_, i) => i), top = (i) => { while (up[i] !== i) i = up[i]; return i; }; for (let i = 0; i < list.length; i++) for (let j = i + 1; j < list.length; j++) { const a = list[i], b = list[j]; if ([0, 1, 2].every((c) => a.min[c] - gap < b.max[c] && b.min[c] - gap < a.max[c])) up[top(j)] = top(i); }
  const by = new Map(); list.forEach((q, i) => { const k = top(i), o = by.get(k); if (!o) by.set(k, { min: [...q.min], max: [...q.max], tris: [...q.tris], n: 1 }); else { for (let c = 0; c < 3; c++) { o.min[c] = Math.min(o.min[c], q.min[c]); o.max[c] = Math.max(o.max[c], q.max[c]); } o.tris.push(...q.tris); o.n++; } });
  return [...by.values()].map((o) => ({ ...o, c: o.min.map((v, i) => (v + o.max[i]) / 2), s: o.min.map((v, i) => o.max[i] - v) }));
}
/** Which way a long thing lies on the ground (radians, its +z), from its corners. */
export function lie(g, tris) { const P = g.attributes.position; let mx = 0, mz = 0, n = 0; for (const t of tris) for (let j = 0; j < 3; j++) { mx += P.getX(t + j); mz += P.getZ(t + j); n++; } mx /= n; mz /= n; let a = 0, b = 0, c = 0; for (const t of tris) for (let j = 0; j < 3; j++) { const x = P.getX(t + j) - mx, z = P.getZ(t + j) - mz; a += x * x; b += x * z; c += z * z; } const w = .5 * Math.atan2(2 * b, a - c), u = [Math.cos(w), Math.sin(w)]; let L = 0; for (const t of tris) for (let j = 0; j < 3; j++) L = Math.max(L, Math.abs((P.getX(t + j) - mx) * u[0] + (P.getZ(t + j) - mz) * u[1])); return { yaw: Math.atan2(u[0], u[1]), len: L * 2, x: mx, z: mz }; }
/** The faces whose first corner is in `ids`, as a geometry of their own. */
export function facesOf(g, ids) { const o = new THREE.BufferGeometry(); for (const [k, a] of Object.entries(g.attributes)) { const w = a.itemSize, A = new a.array.constructor(ids.length * 3 * w); ids.forEach((q, n) => { for (let c = 0; c < w * 3; c++) A[n * w * 3 + c] = a.array[q * w + c]; }); o.setAttribute(k, new THREE.BufferAttribute(A, w, a.normalized)); } o.computeBoundingSphere(); return o; }
/** The faces whose middle passes test(x, y, z, r, g, b). */
export function keepParts(g, test) { const P = g.attributes.position, K = g.attributes.color, ids = []; for (let i = 0; i < P.count; i += 3) { const m = [0, 0, 0, 0, 0, 0]; for (let j = 0; j < 3; j++) [P.getX(i + j), P.getY(i + j), P.getZ(i + j), K?.getX(i + j) || 0, K?.getY(i + j) || 0, K?.getZ(i + j) || 0].forEach((v, c) => { m[c] += v / 3; }); if (test(...m)) ids.push(i); } return facesOf(g, ids); }

// ---------- cars: the crude ones wear the shared fleet's body (models/vehicles/style.json), in their own paint ----------
export const CARS = { al_bil: 'vx_sedan', al_bilb: 'vx_hatch', jp_kuruma: 'vx_sedan', jp_kei: 'vx_van' };
const main = (g, skip) => { const K = g.attributes.color, P = g.attributes.position, by = new Map(), a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(); for (let i = 0; i < P.count; i += 3) { a.fromBufferAttribute(P, i); b.fromBufferAttribute(P, i + 1).sub(a); c.fromBufferAttribute(P, i + 2).sub(a); const k = [K.getX(i), K.getY(i), K.getZ(i)], l = Math.max(...k); if (skip && l < .02) continue; const key = k.map((v) => v.toFixed(3)).join(), q = by.get(key) || by.set(key, [0, k]).get(key); q[0] += b.cross(c).length(); } return [...by.values()].sort((x, y) => y[0] - x[0])[0]?.[1]; };
export async function swapCars(sets, loadKits) {
  const mine = sets.filter((s) => CARS[s.asset]); if (!mine.length) return; const kit = await loadKits(['models/vehicles/style.json']); if (!kit.get('vx_sedan')) return;
  for (const s of mine) { const old = s.meshes.find(Boolean).geometry, paint = main(old, true); old.computeBoundingBox(); const L = old.boundingBox.max.z - old.boundingBox.min.z; s.meshes.forEach((m, k) => { const g0 = m && (kit.get(CARS[s.asset] + ['', '-lod1', '-lod2'][k])); if (!g0) return; const g = g0.clone(), from = main(g0, true), K = g.attributes.color, w = [.3, .59, .11], lum = (v) => v[0] * w[0] + v[1] * w[1] + v[2] * w[2], l0 = Math.max(lum(from), .01), n0 = from.map((v) => v / l0); for (let i = 0; i < K.count; i++) { const v = [K.getX(i), K.getY(i), K.getZ(i)], l = lum(v), t = l / l0; if (t > .55 && t < 1.7 && v.every((q, c) => Math.abs(q / l - n0[c]) < .25)) K.setXYZ(i, ...paint.map((q) => q * t)); } g.computeBoundingBox(); const f = Math.max(.86, Math.min(1.05, L * 1.06 / (g.boundingBox.max.z - g.boundingBox.min.z))); g.scale(f, f, f); if (m.geometry.attributes.aTS) g.setAttribute('aTS', new THREE.BufferAttribute(new Float32Array(K.count * 2), 2)); g.computeBoundingSphere(); m.geometry = g; m.computeBoundingSphere(); }); }
}
