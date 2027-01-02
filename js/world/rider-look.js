// [people look test, 1 Jan 2027] Another body for the rider, on the same bones, pedals and kit (tools/people-look/rider_build.py → models/look/<name>.bin with its colour, folds and kit areas).
// The old model keeps the bike and the shoes; its trunk, head, helmet, legs and hands are left out of its index.
import * as THREE from '../../vendor/three.js';

const at = (f) => new URL(`../../models/look/${f}`, import.meta.url), TYPES = { int16: Int16Array, int8: Int8Array, uint16: Uint16Array, uint8: Uint8Array, uint32: Uint32Array, float32: Float32Array };
/** A .bin of tools/people-look/lib.py pack(): { ...header, arrays: { name: typed array } } */
export async function unpack(file) {
  const b = await (await fetch(at(file))).arrayBuffer(), n = new DataView(b).getUint32(4, true), h = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 8, n))), A = {};
  for (const [k, [t, shape, o]] of Object.entries(h.arrays)) A[k] = new TYPES[t](b, 8 + n + o, shape.reduce((x, y) => x * y, 1)); return { ...h, bytes: b.byteLength, arrays: A };
}
export function sheet(file, srgb) { return new Promise((ok, no) => new THREE.TextureLoader().load(at(file).href, (t) => { t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.flipY = false; t.anisotropy = 8; ok(t); }, undefined, no)); }
/** The file's header alone: his shoulders, elbows and neck at rest. */
export const header = (name) => load(name).then((l) => l.head);
/** How far each posture turns him from the saddle's (radians, + down). up: sat up for a win. */
export const POSE = { neck: { standing: -.26, sprint: .17, tuck: .38, up: -1.15 }, head: { standing: -.04, sprint: .04, tuck: .10, up: -.34 }, chest: { tuck: -.24, sprint: 0 }, pelvis: { tuck: -.08 } };
/** Where his fists close on the drops' bend (the left; x mirrored). */
export const DROP = [.245, .865, .689];
const BODY = ['trunk', 'head', 'helmet', 'legR', 'legL', 'handR', 'handL'], cache = {};
function load(name) {
  return cache[name] ||= Promise.all([unpack(`${name}.bin`), sheet(`${name}-color.webp`, true), sheet(`${name}-normal.webp`), sheet(`${name}-mask.webp`)]).then(([d, map, normal, mask]) => {
    const a = d.arrays, g = new THREE.BufferGeometry(), P = new Float32Array(a.pos.length); for (let i = 0; i < P.length; i++) P[i] = a.pos[i] / 8000;
    g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(a.nrm, 4, true)); g.setAttribute('uv', new THREE.BufferAttribute(a.uv, 2, true)); g.setAttribute('skinIndex', new THREE.BufferAttribute(a.si, 4)); g.setAttribute('skinWeight', new THREE.BufferAttribute(a.sw, 4, true)); g.setAttribute('aShade', new THREE.BufferAttribute(a.shade, 2, true)); g.setAttribute('aPart', new THREE.BufferAttribute(a.part, 1)); g.setIndex(new THREE.BufferAttribute(a.idx, 1)); return { g, map, normal, mask, head: { neck: d.neck, skull: d.skull, shoulder: d.shoulder, elbow: d.elbow, drop: DROP } };
  });
}
/** Puts the body on a loaded rider: its mesh is the old one's child, skinned by the same skeleton. */
export async function wear({ name, mesh, rider, parts, material }) {
  const L = await load(name), keep = []; let t = 0; for (const [k, n] of Object.entries(parts)) { if (!BODY.includes(k)) for (let i = t * 3; i < (t + n) * 3; i++) keep.push(rider.index.array[i]); t += n; }
  const bike = new THREE.BufferGeometry(); for (const [k, a] of Object.entries(rider.attributes)) bike.setAttribute(k, a); bike.setIndex(keep); bike.boundingSphere = rider.boundingSphere; bike.userData = rider.userData; mesh.geometry = bike;
  const m = new THREE.SkinnedMesh(L.g, material(L)); m.name = `rider-${name}`; m.boundingSphere = mesh.boundingSphere; m.castShadow = m.receiveShadow = true; 
  // the neck: two bones more, between the chest and the skull; the skull turns on a bone of its own. The old head bone goes where the old head would sit on this skull (OLD: its centre), so hats, hair and wings keep their fit
  const N = L.head.neck.map((a) => new THREE.Vector3(...a)), two = ['neckA', 'neckB', 'skull'].map((n) => { const b = new THREE.Bone(); b.name = n; b.matrixAutoUpdate = false; mesh.add(b); return b; }), S = mesh.skeleton, inv = two.map((b, i) => new THREE.Matrix4().makeTranslation(-N[i].x, -N[i].y, -N[i].z));
  m.bind(new THREE.Skeleton([...S.bones.map((b) => (b.name === 'head' ? two[2] : b)), two[0], two[1]], [...S.boneInverses.map((m4, i) => (S.bones[i].name === 'head' ? inv[2] : m4)), inv[0], inv[1]]), new THREE.Matrix4()); mesh.add(m); const p = [0, 1].map(() => new THREE.Vector3()), r = [0, 1].map(() => new THREE.Matrix4()), e = new THREE.Euler(), top = new THREE.Vector3();
  const OLD = new THREE.Vector3(0, 1.4193, .4273), C1 = new THREE.Vector3(...L.head.skull.slice(0, 3)), tip = new THREE.Matrix4().makeRotationX(L.head.skull[3]), hang = new THREE.Vector3();
  const neck = ({ rotC, lb, LB, NB, nb, rotH, chest, neck, yaw, roll, place }) => { const a = chest + (neck - chest) * .7; p[0].copy(N[0]).sub(LB).applyMatrix4(rotC).add(lb); r[0].makeRotationFromEuler(e.set(a, yaw * .25, roll * .25, 'YXZ')); p[1].copy(N[1]).sub(N[0]).applyMatrix4(r[0]).add(p[0]); r[1].makeRotationFromEuler(e.set(neck * 2 - a, yaw * .6, roll * .6, 'YXZ')); place(two[0], p[0], r[0]); place(two[1], p[1], r[1]); top.copy(N[2]).sub(N[1]).applyMatrix4(r[1]).add(p[1]); place(two[2], top, rotH); hang.copy(NB).sub(OLD).applyMatrix4(tip).add(C1).sub(N[2]); nb.copy(hang).applyMatrix4(rotH).add(top); rotH.multiply(tip); };
  return { mesh: m, bike, neck, pose: POSE, triangles: L.g.index.count / 3 + keep.length / 3 };
}
