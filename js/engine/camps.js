// The fans' campers at a lay-by: a van in one of four colours, two folding chairs, a table with a flask, a cool box, a parasol. [fans and animation, 30 Dec 2026] Where: fan-spots.js.
import * as THREE from '../../vendor/three.js';
import { lit } from './lit.js';
import { splitInstances } from './split.js';
import { staticVehicle } from '../world/toolbox/life/figures/vehicles.js';

const PAINT = ['#d9642c', '#3f7d8c', '#e0b23a', '#7f9a55'], CLOTH = ['#d2303a', '#2563eb', '#f2c230', '#12806f'];
/** Parts with their colours in one geometry. */
function merged(list) { const P = [], N = [], K = [], I = [], c = new THREE.Color(); for (const [g, col] of list) { const p = g.attributes.position, n = g.attributes.normal, k = g.attributes.color, o = P.length / 3; if (col) c.set(col); for (let i = 0; i < p.count; i++) { P.push(p.getX(i), p.getY(i), p.getZ(i)); N.push(n.getX(i), n.getY(i), n.getZ(i)); K.push(...(k ? [k.getX(i), k.getY(i), k.getZ(i)] : [c.r, c.g, c.b])); } for (const i of g.index.array) I.push(o + i); g.dispose(); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(K, 3)); g.setIndex(I); return g; }
/** One camp, x towards the road, z along it: → the colours' parts. The van's middle is the origin. */
export function campParts(i) {
  const A = CLOTH[i % 4], B = CLOTH[(i + 1) % 4], out = [[staticVehicle('camper', PAINT[i % 4], 'hi')]], put = (g, col, x, y, z, ry = 0) => out.push([g.rotateY(ry).translate(x, y, z), col]), box = (x, y, z, r = 0) => { const g = new THREE.BoxGeometry(x, y, z); return r ? g.rotateZ(r) : g; }, rod = (x0, y0, z0, x1, y1, z1, r, col) => { const a = new THREE.Vector3(x0, y0, z0), d = new THREE.Vector3(x1, y1, z1).sub(a), g = new THREE.CylinderGeometry(r, r, d.length(), 7); g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.clone().normalize())); const m = a.addScaledVector(d, .5); out.push([g.translate(m.x, m.y, m.z), col]); };
  for (const [z, col] of [[-.95, A], [.85, B]]) {      // (folding chairs: a seat, a back, crossed legs)
    const x = 2.05; put(box(.46, .035, .50), col, x, .42, z); put(box(.035, .50, .50, .22), col, x - .27, .68, z); for (const e of [-1, 1]) { rod(x - .22, 0, z + e * .25, x + .22, .62, z + e * .25, .012, '#c9ccd0'); rod(x + .22, 0, z + e * .25, x - .20, .44, z + e * .25, .012, '#c9ccd0'); rod(x - .20, .44, z + e * .25, x - .33, .92, z + e * .25, .012, '#c9ccd0'); put(box(.40, .03, .045), '#2b2d30', x + .02, .635, z + e * .25); } }
  put(box(.52, .03, .62), '#e9e6dc', 2.0, .60, -.05); for (const a of [-1, 1]) for (const b of [-1, 1]) rod(2.0 + a * .22, 0, -.05 + b * .27, 2.0 + a * .22, .60, -.05 + b * .27, .012, '#c9ccd0'); put(new THREE.CylinderGeometry(.045, .045, .24, 12), '#8d2f2a', 2.05, .735, -.18); put(new THREE.CylinderGeometry(.036, .030, .09, 10), '#f3f1ea', 1.92, .66, .08);
  put(box(.36, .30, .52), '#2f6fb5', 1.45, .15, 1.62, .3); put(box(.38, .06, .54), '#f3f1ea', 1.45, .33, 1.62, .3);
  rod(2.0, 0, -.05, 2.0, 2.24, -.05, .02, '#e9e6dc'); { const n = 8, P = [], N = [], K = [], I = [], c = [new THREE.Color(A), new THREE.Color('#f3f1ea')], R = 1.25; for (let k = 0; k < n; k++) { const a = k / n * 6.28318, b = (k + 1) / n * 6.28318, m = (a + b) / 2, o = P.length / 3; P.push(0, .46, 0, Math.cos(a) * R, 0, Math.sin(a) * R, Math.cos(b) * R, 0, Math.sin(b) * R); for (let j = 0; j < 3; j++) { N.push(Math.cos(m) * .34, .94, Math.sin(m) * .34); K.push(...c[k % 2].toArray()); } I.push(o, o + 2, o + 1); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(K, 3)); g.setIndex(I); out.push([g.translate(2.0, 1.86, -.05)]); }
  return out;
}
/** list: [[s, side]] → meshes, cut into cells. */
export function campers(list, place, land) {
  const material = lit(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .55, side: THREE.DoubleSide }), { key: 'plain' }), out = [], M = new THREE.Matrix4(), used = [0, 1, 2, 3].map((i) => list.filter((_, k) => k % 4 === i));
  used.forEach((L, i) => { if (!L.length) return; const m = new THREE.InstancedMesh(merged(campParts(i)), material, L.length); L.forEach(([s, side], n) => { const p = place(s, side * 10), q = place(s, 0), y = Math.max(...[-1.5, 1.5].flatMap((u) => [9.2, 10.8].map((d) => { const e = place(s + u, side * d); return land.heightAt(e.x, e.z); }))) - .04, a = Math.atan2(-(q.z - p.z), q.x - p.x); m.setMatrixAt(n, M.makeRotationY(a).setPosition(p.x, y, p.z)); }); m.name = 'Fans, their campers'; m.castShadow = m.receiveShadow = true; const parts = splitInstances(m, 300); m.dispose(); out.push(...parts); });
  return out;
}
