// The field's far riders: the rider's own model at about 3,000 and 1,000 triangles (models/rider-far.json, tools/build_rider_lod.mjs), every one of them in one instanced draw per level.
// [riders and fans, 1 Jan 2027] (owner: cyclists "do not look good at all"; the plan's fourth step, "one style for the field") Beyond the few full models a race's riders were the figures
// kit's cartoon cyclist: another body, another bike, another way of sitting, so a rider changed into somebody else as he came near. Now he is the same rider at any distance.
//
// How: the full model is posed once by its own rig (js/world/rider.js) through a turn of the cranks, seated and out of the saddle, and where each corner of the light models then is
// goes into one texture (a row a frame). The vertex shader reads a corner's place from the two frames either side of this rider's own crank angle: no bones, no per-rider work.
// The atlas is the near rider's; the jersey, shorts and skin are recoloured for each rider as rider.js does for the near ones (told apart by the atlas's own colours).
//
//   const F = new FarRiders(scene, { name, capacity, nearM, shadows, light })      light: the 3,000-triangle model only within 18 m (phones, the Light setting)
//   F.begin(camPos); F.add(look, x, y, z, yaw, standing, phase, roll); F.end();    look: { shirt, pants, skin, trim?: THREE.Color, h?: his size }; phase: 0 – 1 of a turn of the cranks
//   F.dispose()
import * as THREE from '../../vendor/three.js';
import { inView } from './toolbox/core/in-view.js';
import { loadRider } from './rider.js';

export const FAR_FRAMES = 16, FAR_URL = new URL('../../models/rider-far.json', import.meta.url);
const W = 1024;      // the texture's width: a frame takes as many rows as the corners need
const b64 = (s) => { if (typeof atob === 'function') { const b = atob(s), o = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) o[i] = b.charCodeAt(i); return o.buffer; } const b = Buffer.from(s, 'base64'); return b.buffer.slice(b.byteOffset, b.byteOffset + b.length); };

/** The corners the light models use, numbered anew: { used: Uint32Array (the model's own corner for each), hi, lo: Uint16Array index lists over them }.        pure */
export function farCorners(data) {
  const lists = { hi: new Uint16Array(b64(data.hi)), lo: new Uint16Array(b64(data.lo)) }, at = new Map(), used = [];
  const out = {}; for (const [k, L] of Object.entries(lists)) out[k] = Uint16Array.from(L, (v) => { let i = at.get(v); if (i == null) { i = used.length; at.set(v, i); used.push(v); } return i; });
  return { used: Uint32Array.from(used), ...out };
}

/** Corners moved by the bones, as the GPU does it (four bones each; the mesh is bound at the origin).        pure */
export function skinned(pos, nrm, skinIndex, skinWeight, bones, used, outP, outN, o) {
  for (let k = 0; k < used.length; k++) {
    const v = used[k], x = pos[v * 3], y = pos[v * 3 + 1], z = pos[v * 3 + 2], a = nrm[v * 3], b = nrm[v * 3 + 1], c = nrm[v * 3 + 2]; let px = 0, py = 0, pz = 0, nx = 0, ny = 0, nz = 0;
    for (let j = 0; j < 4; j++) { const w = skinWeight[v * 4 + j]; if (!w) continue; const m = skinIndex[v * 4 + j] * 16;
      px += w * (bones[m] * x + bones[m + 4] * y + bones[m + 8] * z + bones[m + 12]); py += w * (bones[m + 1] * x + bones[m + 5] * y + bones[m + 9] * z + bones[m + 13]); pz += w * (bones[m + 2] * x + bones[m + 6] * y + bones[m + 10] * z + bones[m + 14]);
      nx += w * (bones[m] * a + bones[m + 4] * b + bones[m + 8] * c); ny += w * (bones[m + 1] * a + bones[m + 5] * b + bones[m + 9] * c); nz += w * (bones[m + 2] * a + bones[m + 6] * b + bones[m + 10] * c); }
    const L = Math.hypot(nx, ny, nz) || 1, q = o + k * 4; outP[q] = px; outP[q + 1] = py; outP[q + 2] = pz; outP[q + 3] = 1; outN[q] = nx / L; outN[q + 1] = ny / L; outN[q + 2] = nz / L; outN[q + 3] = 0;
  }
}

const SPOKE = 40;      // (a part of its own: drawn in one dark metal, not from the atlas)
/** Eight strips across each wheel, in the wheel's plane: { pos, nrm, bone (one each), idx }. */
function spokes(skeleton, count = 8, half = .0035) {
  const pos = [], nrm = [], bone = [], idx = [];
  for (const name of ['wheelF', 'wheelR']) {
    const b = skeleton.bones.findIndex((q) => q.name === name); if (b < 0) continue; const e = skeleton.boneInverses[b].elements, hy = -e[13], hz = -e[14], r = hy - .040;
    for (let k = 0; k < count; k++) { const a = (k + .5) / count * Math.PI, c = Math.cos(a), s = Math.sin(a), o = pos.length / 3;
      for (const [t, w] of [[-r, -half], [-r, half], [r, half], [r, -half]]) { pos.push(0, hy + s * t + c * w, hz + c * t - s * w); nrm.push(1, 0, 0); bone.push(b); }
      idx.push(o, o + 1, o + 2, o, o + 2, o + 3, o, o + 2, o + 1, o, o + 3, o + 2); }
  }
  return { pos, nrm, bone, idx };
}
let baked = null;
/** The light models and their frames, made once for the whole app (a full model is loaded, turned through its frames and let go again). */
function bake() {
  return baked ||= (async () => {
    const [data, m] = await Promise.all([fetch(FAR_URL).then((r) => r.json()), loadRider({ kitHue: 0, kitLight: 1, lod: false })]);
    if (data.format !== 'bikefree-rider-far-1') throw new Error('Unknown far rider format');
    const g = m.mesh.geometry, A = g.attributes, C = farCorners(data), V = A.position.count;
    // the spokes: the thinning takes them all, and a wheel without any is a hoop. Eight flat strips across each wheel (seen from either side), corners of their own after the model's
    const S = spokes(m.mesh.skeleton), E = S.pos.length / 3; { const o = C.used.length, hi = new Uint16Array(C.hi.length + S.idx.length); hi.set(C.hi); S.idx.forEach((v, k) => { hi[C.hi.length + k] = o + v; }); C.hi = hi; const u = new Uint32Array(o + E); u.set(C.used); for (let k = 0; k < E; k++) u[o + k] = V + k; C.used = u; }
    const n = C.used.length, rows = Math.ceil(n / W), H = rows * FAR_FRAMES * 4, tex = new Float32Array(W * H * 4);
    const pos = new Float32Array((V + E) * 3), nrm = new Float32Array((V + E) * 3), si = new Uint16Array((V + E) * 4), sw = new Float32Array((V + E) * 4);
    for (let i = 0; i < V; i++) { pos.set([A.position.getX(i), A.position.getY(i), A.position.getZ(i)], i * 3); nrm.set([A.normal.getX(i), A.normal.getY(i), A.normal.getZ(i)], i * 3); for (let j = 0; j < 4; j++) { si[i * 4 + j] = A.skinIndex.getComponent(i, j); sw[i * 4 + j] = A.skinWeight.getComponent(i, j); } }
    pos.set(S.pos, V * 3); nrm.set(S.nrm, V * 3); for (let k = 0; k < E; k++) { si[(V + k) * 4] = S.bone[k]; sw[(V + k) * 4] = 1; }
    const P0 = new THREE.Vector3(), FWD = new THREE.Vector3(0, 0, 1), eff = { grade: 0, power: 180, ftp: 250, cadence: 88, push: false, rise: false }; let crank = 0;
    const P = new Float32Array(rows * W * 4), N = new Float32Array(rows * W * 4);
    for (const [k, posture] of [[0, 'seated'], [1, 'standing']]) {
      m.setPosture(posture); for (let i = 0; i < 80; i++) { crank += .35; m.update(P0, FWD, crank, 0, .05, eff); }      // (into the posture, and whatever eases has settled; at no speed, so the wheels stay as they are: a frame is mixed with the next, and a wheel turned between the two would shrink)
      for (let f = 0; f < FAR_FRAMES; f++) {
        m.update(P0, FWD, (f / FAR_FRAMES) * Math.PI * 2, 0, 1 / 60, eff); m.group.updateMatrixWorld(true); m.mesh.skeleton.update();
        skinned(pos, nrm, si, sw, m.mesh.skeleton.boneMatrices, C.used, P, N, 0);
        tex.set(P, (k * FAR_FRAMES + f) * rows * W * 4); tex.set(N, ((2 + k) * FAR_FRAMES + f) * rows * W * 4);
      }
    }
    const vat = new THREE.DataTexture(tex, W, H, THREE.RGBAFormat, THREE.FloatType); vat.minFilter = vat.magFilter = THREE.NearestFilter; vat.generateMipmaps = false; vat.needsUpdate = true;
    const geo = (idx) => { const G = new THREE.BufferGeometry(), p = new Float32Array(n * 3), uv = new Float32Array(n * 2), vp = new Float32Array(n * 4);
      for (let k = 0; k < n; k++) { const v = C.used[k], own = v < V; p.set([tex[k * 4], tex[k * 4 + 1], tex[k * 4 + 2]], k * 3); if (own) { uv[k * 2] = A.uv.getX(v); uv[k * 2 + 1] = A.uv.getY(v); } vp.set([k % W, Math.floor(k / W), own ? A.aPart.getX(v) % 64 : SPOKE, own ? A.aShade.getX(v) : 1], k * 4); }
      G.setAttribute('position', new THREE.BufferAttribute(p, 3)); G.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); G.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); G.setAttribute('aVP', new THREE.BufferAttribute(vp, 4)); G.setIndex(new THREE.BufferAttribute(idx, 1)); return G; };
    const out = { vat, size: new THREE.Vector4(W, H, rows, FAR_FRAMES), map: m.mesh.material.map, hi: geo(C.hi), lo: geo(C.lo), tris: { hi: C.hi.length / 3, lo: C.lo.length / 3 } };
    m.dispose(); return out;
  })().catch((err) => { baked = null; throw err; });
}

const PARS = `attribute vec4 aVP; attribute vec3 iA, iB, iC, iD; attribute vec2 iAnim; uniform sampler2D uVat; uniform vec4 uVatS; varying vec3 vA, vB, vC, vD; varying vec2 vPS;
vec3 bfVat(float fr) { return texture2D(uVat, vec2((aVP.x + .5) / uVatS.x, (fr * uVatS.z + aVP.y + .5) / uVatS.y)).xyz; }`;
const FRAME = `float bfF = fract(iAnim.y) * uVatS.w, bf0 = floor(bfF), bf1 = mod(bf0 + 1., uVatS.w), bfT = bfF - bf0, bfB = iAnim.x * uVatS.w;`;
function materials(B) {
  const U = { uVat: { value: B.vat }, uVatS: { value: B.size } };
  const m = new THREE.MeshStandardMaterial({ map: B.map, roughness: .7, metalness: 0 }); m.userData.keepShading = true;
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, U);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', `#include <common>\n${PARS}`)
      .replace('#include <beginnormal_vertex>', `${FRAME}\nvec3 objectNormal = normalize(mix(bfVat(2. * uVatS.w + bfB + bf0), bfVat(2. * uVatS.w + bfB + bf1), bfT));`)
      .replace('#include <begin_vertex>', `vec3 transformed = mix(bfVat(bfB + bf0), bfVat(bfB + bf1), bfT); vA = iA; vB = iB; vC = iC; vD = iD; vPS = aVP.zw;`);
    // the kit: the atlas's orange is his jersey, its navy the jersey's second colour, its black the shorts, its skin his own, its violet the hair (rider.js does the same for the near ones)
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vA, vB, vC, vD; varying vec2 vPS;')
      .replace('#include <map_fragment>', `#include <map_fragment>
      { vec3 c = diffuseColor.rgb; float p = floor(vPS.x + .5), mx = max(c.r, max(c.g, c.b)), l = dot(c, vec3(.2126, .7152, .0722)); bool body = p == 4. || (p > 6.5 && p < 10.5);
        if (p != 5. && c.r > .3 && c.b < c.r * .12 && c.g < c.r * .45) c = vA * clamp(l / .32, .5, 1.5);
        else if (body && c.b > c.r * 2.5 && mx < .15) c = vD * clamp(l / .026, .6, 1.6);
        else if (body && mx < .02) c = vB * clamp(l / .007, .6, 1.8);
        else if (p == 5. && c.b > .3 && c.g < .12) c = vec3(.043, .018, .008) * (.55 + .5 * clamp(l / .104, 0., 1.));
        else if ((body || p == 5.) && c.r > c.g * 1.2 && c.g > c.b * 1.2 && c.b > c.r * .15 && mx > .2) c = vC * clamp(l / .409, .5, 1.3);
        if (p == 40.) c = vec3(.045);
        diffuseColor.rgb = c * vPS.y; }`);
  };
  m.customProgramCacheKey = () => 'bf-rider-far-1';
  const d = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking });
  d.onBeforeCompile = (sh) => { Object.assign(sh.uniforms, U); sh.vertexShader = sh.vertexShader.replace('#include <common>', `#include <common>\n${PARS}`).replace('#include <begin_vertex>', `${FRAME}\nvec3 transformed = mix(bfVat(bfB + bf0), bfVat(bfB + bf1), bfT);`); };
  d.customProgramCacheKey = () => 'bf-rider-far-depth-1';
  return { m, d };
}

const NAVY = new THREE.Color('#1f2a44');      // (the atlas's own second colour: what a rider without a kit of his own wears)
const _m = new THREE.Matrix4(), _p = new THREE.Vector3(), _q = new THREE.Quaternion(), _qr = new THREE.Quaternion(), _s = new THREE.Vector3(1, 1, 1), _up = new THREE.Vector3(0, 1, 0), _fz = new THREE.Vector3(0, 0, 1);
export class FarRiders {
  constructor(parent, { name = 'Riders (far)', capacity = 40, nearM = 60, shadows = false, light = false } = {}) {
    // (light: the 3,000 only for the few close by; at 7 m the 1,000's helmet is a box)
    this.name = name; this.nearM = light ? Math.min(nearM, 18) : nearM; this.capacity = Math.max(1, capacity); this.bands = []; this.n = [0, 0]; this.cam = new THREE.Vector3(); this.disposed = false;
    this.ready = bake().then((B) => {
      if (this.disposed) return; const { m, d } = this.mats = materials(B);
      this.bands = ['hi', 'lo'].map((lv) => {
        const g = B[lv].clone(); for (const [k, s] of [['iA', 3], ['iB', 3], ['iC', 3], ['iD', 3], ['iAnim', 2]]) { const a = new THREE.InstancedBufferAttribute(new Float32Array(this.capacity * s), s); a.setUsage(THREE.DynamicDrawUsage); g.setAttribute(k, a); }
        const im = new THREE.InstancedMesh(g, m, this.capacity); im.instanceMatrix.setUsage(THREE.DynamicDrawUsage); im.frustumCulled = false; im.castShadow = shadows; im.receiveShadow = true; im.customDepthMaterial = d;
        im.name = `${name}${lv === 'lo' ? ' (light)' : ''}`; im.count = 0; im.visible = false; im.userData.dynamic = true; parent.add(im); return im; });
    });
    this.ready.catch(() => {});
  }
  begin(cam) { this.cam.copy(cam); this.n = this.bands.map(() => 0); return this; }
  /** One rider: where, which way (radians, 0 = +Z), out of the saddle or in it, where his cranks are (0 – 1), and his lean (radians, + to his right). → its place in the draw, or −1 */
  add(look, x, y, z, yaw, standing, phase = 0, roll = 0) {
    if (!this.bands.length || !inView.sees(x, y + .9, z, 1.5)) return -1;
    const d = Math.hypot(x - this.cam.x, y - this.cam.y, z - this.cam.z); let k = d < this.nearM || this.bands.length < 2 ? 0 : 1;
    while (k < this.bands.length && this.n[k] >= this.capacity) k++;
    if (k >= this.bands.length) return -1; const im = this.bands[k], i = this.n[k]++, at = im.geometry.attributes;
    _q.setFromAxisAngle(_up, yaw); if (roll) _q.multiply(_qr.setFromAxisAngle(_fz, roll));
    im.setMatrixAt(i, _m.compose(_p.set(x, y, z), _q, _s.setScalar(look.h > .5 && look.h < 1.3 ? look.h : 1)));
    at.iA.setXYZ(i, look.shirt.r, look.shirt.g, look.shirt.b); at.iB.setXYZ(i, look.pants.r, look.pants.g, look.pants.b); at.iC.setXYZ(i, look.skin.r, look.skin.g, look.skin.b); { const t = look.trim || NAVY; at.iD.setXYZ(i, t.r, t.g, t.b); } at.iAnim.setXY(i, standing ? 1 : 0, phase);
    return i;
  }
  end() {
    this.bands.forEach((m, k) => { const n = this.n[k], was = m.count; m.count = n; m.visible = n > 0; if (!n && !was) return;
      for (const a of [m.instanceMatrix, ...['iA', 'iB', 'iC', 'iD', 'iAnim'].map((q) => m.geometry.attributes[q])]) { a.clearUpdateRanges?.(); a.addUpdateRange?.(0, n * a.itemSize); a.needsUpdate = true; } });
  }
  get meshes() { return this.bands; }
  dispose() { this.disposed = true; for (const m of this.bands) { m.removeFromParent(); m.geometry.dispose(); m.dispose(); } this.bands = []; this.mats?.m.dispose(); this.mats?.d.dispose(); }
}
