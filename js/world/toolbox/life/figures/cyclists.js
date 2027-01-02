// The cyclists who are not near enough for the rider's own model (js/world/rider-look.js): the same people on the same bike, every corner's place at each moment of a turn of the pedals worked out
// beforehand (tools/people-look/cyclists.mjs, cyclists.py → models/look/cyclists.bin), so that a whole field is two draws a level. [new riders, 2 Jan 2027] It stands where people.js's Crowd of
// kind 'cyclist' stood (the same begin · add · end · dispose), which it makes of itself: race riders far up the road, cyclists in the traffic, in the cities and the parks.
import * as THREE from '../../../../../vendor/three.js';
import { inView } from '../../core/in-view.js';
import { anchor } from '../../core/shader-patch.js';

let data = null, tex = {};
const load = () => (data ||= fetch(new URL('../../../../../models/look/cyclists.bin', import.meta.url)).then((r) => r.arrayBuffer()).then((b) => {
  const n = new DataView(b).getUint32(4, true), h = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 8, n))), T = { int16: Int16Array, uint16: Uint16Array, uint8: Uint8Array }, A = {}; for (const [k, [t, s, o]] of Object.entries(h.arrays)) A[k] = new T[t](b, 8 + n + o, s.reduce((x, y) => x * y, 1)); return { ...h, A };
}).catch((e) => { data = null; throw e; }));
/** A corner's places, one row a moment: x, y, z in 1/8000 m and its normal in two bytes. */
function moments(h, key) { if (tex[key]) return tex[key]; const [nv] = h.levels[key], F = h.frames * 2, P = h.A[`pos-${key}`], N = h.A[`nrm-${key}`], a = new Float32Array(nv * F * 4); for (let v = 0; v < nv; v++) for (let f = 0; f < F; f++) { const i = (v * F + f) * 3, o = (f * nv + v) * 4; a[o] = P[i] / 8000; a[o + 1] = P[i + 1] / 8000; a[o + 2] = P[i + 2] / 8000; a[o + 3] = N[v * F + f]; } const t = tex[key] = new THREE.DataTexture(a, nv, F, THREE.RGBAFormat, THREE.FloatType); t.needsUpdate = true; return t; }

const PARS = (F) => /* glsl */`attribute float aV; attribute vec4 aMat, cA, cB, cC, cD, cE; uniform sampler2D uRide; uniform float uTime; varying vec4 vCy; vec3 cyP, cyN;
  vec3 cyOct(float q){ vec2 e = vec2(floor(q / 256.), mod(q, 256.)) / 255. * 2. - 1.; vec3 n = vec3(e.x, 1. - abs(e.x) - abs(e.y), e.y); float t = max(-n.y, 0.); n.x += n.x >= 0. ? -t : t; n.z += n.z >= 0. ? -t : t; return normalize(n); }
  void cyRide(){ float fr = fract(cA.w + uTime * cB.w) * ${F}., f0 = floor(fr), a = fr - f0; int st = cD.w > .5 ? ${F} : 0, v = int(aV + .5); vec4 p = texelFetch(uRide, ivec2(v, st + int(f0)), 0), q = texelFetch(uRide, ivec2(v, st + int(mod(f0 + 1., ${F}.))), 0); cyP = mix(p.xyz, q.xyz, a); cyN = normalize(mix(cyOct(p.w), cyOct(q.w), a));
    float code = floor(aMat.w * 255. + .5), z = floor(code / 4.), w = code - z * 4.; bool hel = cC.w > 1.5; float fl = mod(cC.w, 2.); if ((w > .5 && w < 1.5 && !hel) || (w > 1.5 && hel)) cyP = vec3(0.);
    bool arm = cE.w > .5 && cE.w < 1.5 || cE.w > 2.5, leg = cE.w > 1.5; vec3 s = aMat.rgb * aMat.rgb, c = z < .5 ? s : (z < 1.5 ? cA.rgb : z < 2.5 ? cB.rgb : z < 3.5 ? cD.rgb : z < 4.5 ? cC.rgb : z < 5.5 ? cE.rgb : z < 6.5 ? mix(cE.rgb, vec3(.03, .04, .06), .55) : z < 7.5 ? (arm ? cA.rgb : cC.rgb) : z < 8.5 ? (leg ? cD.rgb : cC.rgb) : z < 9.5 ? (leg ? cD.rgb : vec3(.75)) : cE.rgb * (hel ? .0 : 1.) + (hel ? vec3(.05, .03, .02) : vec3(0.))) * s * 2.; vCy = vec4(c, z > 4.5 && z < 6.5 ? .32 : .78); }`;
function patch(s, u, depth, F) {
  Object.assign(s.uniforms, u); s.vertexShader = s.vertexShader.replace(anchor('#include <common>'), `#include <common>\n${PARS(F)}`); if (depth) { s.vertexShader = s.vertexShader.replace(anchor('#include <begin_vertex>'), 'cyRide(); vec3 transformed = cyP;'); return; }
  s.vertexShader = s.vertexShader.replace(anchor('#include <beginnormal_vertex>'), 'cyRide(); vec3 objectNormal = cyN;').replace(anchor('#include <begin_vertex>'), 'vec3 transformed = cyP;');
  s.fragmentShader = s.fragmentShader.replace(anchor('#include <common>'), '#include <common>\nvarying vec4 vCy;').replace(anchor('#include <color_fragment>'), '#include <color_fragment>\ndiffuseColor.rgb = vCy.rgb;').replace(anchor('#include <roughnessmap_fragment>'), '#include <roughnessmap_fragment>\nroughnessFactor = vCy.a;');
}
const _q = new THREE.Quaternion(), _r = new THREE.Quaternion(), _m = new THREE.Matrix4(), _p = new THREE.Vector3(), _s = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0), FZ = new THREE.Vector3(0, 0, 1), HAIR = ['#2a1c14', '#17120f', '#4a2c18', '#6f4526', '#b98d4c', '#8a3a1c', '#8f8c86', '#3a2417'].map((c) => new THREE.Color(c)), HELMETS = ['#e9e9e4', '#1b1c20', '#c8302a', '#2460b8', '#e9e9e4', '#d8a92c'].map((c) => new THREE.Color(c));

export class CyclistCrowd {
  /** stand: the clip that means out of the saddle; bits: people.js's { HELMET, SLEEVES, LONG_PANTS, LONG_HAIR, SKIRT } */
  constructor(parent, { uTime, name = 'Cyclists', capacity = 64, nearM = 40, shadows = true } = {}, { stand, bits }) {
    Object.assign(this, { parent, name, capacity: Math.max(1, capacity), nearM: Math.min(nearM, 45), stand, bits, sets: null, cam: new THREE.Vector3(), gone: false, n: [0, 0, 0, 0], uTime: uTime || { value: 0 } }); load().then((h) => { if (!this.gone) this._make(h, shadows); }).catch(() => {});
  }
  _make(h, shadows) {
    this.mats = []; this.sets = ['m0', 'm1', 'f0', 'f1'].map((key) => {
      const [nv] = h.levels[key], u = { uRide: { value: moments(h, key) }, uTime: this.uTime }, g = new THREE.BufferGeometry(), F = h.frames, pos = new Float32Array(nv * 3); for (let v = 0; v < nv; v++) for (let k = 0; k < 3; k++) pos[v * 3 + k] = h.A[`pos-${key}`][(v * F * 2) * 3 + k] / 8000;
      g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(nv * 3).fill(64), 3, true)); g.setAttribute('aV', new THREE.BufferAttribute(Float32Array.from({ length: nv }, (_, i) => i), 1)); g.setAttribute('aMat', new THREE.BufferAttribute(h.A[`mat-${key}`], 4, true)); g.setIndex(new THREE.BufferAttribute(h.A[`idx-${key}`], 1));
      for (const k of ['cA', 'cB', 'cC', 'cD', 'cE']) { const a = new THREE.InstancedBufferAttribute(new Float32Array(this.capacity * 4), 4); a.setUsage(THREE.DynamicDrawUsage); g.setAttribute(k, a); }
      const m = new THREE.MeshStandardMaterial({ roughness: .7 }), d = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking }); m.onBeforeCompile = (s) => patch(s, u, false, F); m.customProgramCacheKey = () => 'bf-cyclists-1'; d.onBeforeCompile = (s) => patch(s, u, true, F); d.customProgramCacheKey = () => 'bf-cyclists-depth-1'; this.mats.push(m, d);
      const im = new THREE.InstancedMesh(g, m, this.capacity); im.instanceMatrix.setUsage(THREE.DynamicDrawUsage); im.frustumCulled = false; im.castShadow = shadows && key[1] === '0'; im.receiveShadow = true; im.name = `${this.name}${key[1] === '0' ? '' : ' (far)'}`; im.count = 0; im.visible = false; im.customDepthMaterial = d; im.userData.dynamic = true; this.parent.add(im); return im;
    });
  }
  begin(cam) { this.cam.copy(cam); this.n.fill(0); return this; }
  add(look, x, y, z, yaw, clip, phase = 0, rate = 0, roll = 0) {
    if (!this.sets || !inView.sees(x, y + .9, z, 1.5)) return -1; const B = this.bits, b = look.bits, d = Math.hypot(x - this.cam.x, y - this.cam.y, z - this.cam.z), woman = look.woman ?? !!(b & (B.LONG_HAIR | B.SKIRT)), k = (woman ? 2 : 0) + (d < this.nearM ? 0 : 1), i = this.n[k]; if (i >= this.capacity) return -1; this.n[k]++; const im = this.sets[k], A = im.geometry.attributes;
    _q.setFromAxisAngle(UP, yaw); if (roll) _q.multiply(_r.setFromAxisAngle(FZ, roll)); im.setMatrixAt(i, _m.compose(_p.set(x, y, z), _q, _s.setScalar(Math.max(.86, Math.min(1.1, look.h || 1)))));
    const hel = !!(b & B.HELMET), own = Math.abs(Math.floor((look.g || 1) * 977 + (look.h || 1) * 331)), hat = hel ? look.helmet || HELMETS[own % HELMETS.length] : HAIR[Math.min(7, look.hair | 0)], P = look.second || look.shirt;
    A.cA.setXYZW(i, look.shirt.r, look.shirt.g, look.shirt.b, phase); A.cB.setXYZW(i, P.r, P.g, P.b, rate || 0); A.cC.setXYZW(i, look.skin.r, look.skin.g, look.skin.b, hel ? 2 : 0); A.cD.setXYZW(i, look.pants.r, look.pants.g, look.pants.b, clip === this.stand ? 1 : 0); A.cE.setXYZW(i, hat.r, hat.g, hat.b, (b & B.SLEEVES ? 1 : 0) + (b & B.LONG_PANTS ? 2 : 0)); return i;
  }
  end() { this.sets?.forEach((m, k) => { const n = this.n[k]; m.count = n; m.visible = n > 0; if (!n) return; m.instanceMatrix.clearUpdateRanges(); m.instanceMatrix.addUpdateRange(0, n * 16); m.instanceMatrix.needsUpdate = true; for (const q of ['cA', 'cB', 'cC', 'cD', 'cE']) { const a = m.geometry.attributes[q]; a.clearUpdateRanges(); a.addUpdateRange(0, n * 4); a.needsUpdate = true; } }); }
  get meshes() { return this.sets || []; }
  get bands() { return this.sets || []; }
  dispose() { this.gone = true; for (const m of this.sets || []) { m.removeFromParent(); m.geometry.dispose(); m.dispose(); } for (const m of this.mats || []) m.dispose(); this.sets = null; for (const t of Object.values(tex)) t.dispose(); }
}
