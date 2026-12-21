// The shared vehicles as the game draws them: tools/blender/vehicles/shared.py's meshes (vehicle-data.js) unpacked into BufferGeometry, three levels each.
// [vehicles and people plan, V2, 21 Dec 2026] (owner: "cars, vehicles tend to be blocky and not well defined"; the approved style sheet)
//
//   vehicleModel(kind, level, 'aVeh' | 'aCar', wear)  → an indexed BufferGeometry (+Z the front, the ground y = 0) or null where the kind isn't modelled
//   level 0 near (~3,000 triangles), 1 mid (~1,400), 2 far (~250). Attributes: position, normal, color (linear; the paint white: part 0 takes the
//   instance's paint), and either aVeh (part, wheel, axle height, axle z: vehicles.js turns the wheels) or aCar (part, wear class: cars.js's dirt and rust).
import * as THREE from '../../../../../vendor/three.js';
import { VEHICLE_DATA } from './vehicle-data.js';

const bytes = (t) => (typeof atob === 'function' ? Uint8Array.from(atob(t), (c) => c.charCodeAt(0)) : new Uint8Array(Buffer.from(t, 'base64')));
const as = (t, T) => { const b = bytes(t); return new T(b.buffer, b.byteOffset, b.byteLength / T.BYTES_PER_ELEMENT); };
export const MODELLED = Object.keys(VEHICLE_DATA);

export function vehicleModel(kind, level = 0, attr = 'aVeh', wear = 0) {
  const L = VEHICLE_DATA[kind]?.[Math.max(0, Math.min(2, level))]; if (!L) return null;
  const p = as(L.p, Int16Array), n = as(L.n, Int8Array), c = as(L.c, Uint8Array), a = as(L.a, Int16Array), nv = p.length / 3;
  const P = new Float32Array(nv * 3), N = new Float32Array(nv * 3), C = new Float32Array(nv * 3), col = new THREE.Color();
  for (let k = 0; k < nv * 3; k++) P[k] = p[k] / 1000;
  for (let k = 0; k < nv; k++) { const x = n[k * 3], y = n[k * 3 + 1], z = n[k * 3 + 2], l = Math.hypot(x, y, z) || 1; N[k * 3] = x / l; N[k * 3 + 1] = y / l; N[k * 3 + 2] = z / l; }   // (8-bit normals made unit again)
  for (let k = 0; k < nv; k++) { col.setRGB(c[k * 3] / 255, c[k * 3 + 1] / 255, c[k * 3 + 2] / 255, THREE.SRGBColorSpace); C[k * 3] = col.r; C[k * 3 + 1] = col.g; C[k * 3 + 2] = col.b; }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); g.setAttribute('color', new THREE.BufferAttribute(C, 3));
  if (attr === 'aCar') { const A = new Float32Array(nv * 2); for (let k = 0; k < nv; k++) { A[k * 2] = a[k * 4]; A[k * 2 + 1] = wear; } g.setAttribute('aCar', new THREE.BufferAttribute(A, 2)); }
  else { const A = new Float32Array(nv * 4); for (let k = 0; k < nv; k++) { A[k * 4] = a[k * 4]; A[k * 4 + 1] = a[k * 4 + 1]; A[k * 4 + 2] = a[k * 4 + 2] / 1000; A[k * 4 + 3] = a[k * 4 + 3] / 1000; } g.setAttribute('aVeh', new THREE.BufferAttribute(A, 4)); }
  g.setIndex(new THREE.BufferAttribute(as(L.i, Uint16Array).slice(), 1)); g.computeBoundingSphere(); g.computeBoundingBox();
  return g;
}
