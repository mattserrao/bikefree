// Evening light from the street itself: shop windows, lamps and signs light the pavement, the road, the walls, the cars and the people. [tokyo, second pass, 19 Dec 2026]
// (the second review: "Evening light doesn't light anything: lamps and signs cast no glow, and towers look beige as if by day")
//
//   const sl = new StreetLight({ x0, z0, x1, z1 }, { cellM })     one small picture of the city from above: how much coloured light falls on each 2.5 m of ground, and the ground's height
//   sl.spot(x, z, r, colour, power) · sl.wall(ax, az, bx, bz, nx, nz, reach, colour, power) · sl.ground(heightAt) · sl.bake()
//   sl.light(object3D, { k, up })      every lit material under it takes the light (up: how fast it falls off with height, per m) · sl.surface(material, wet)   a road or pavement: the light, and
//                                      in the rain the lights' long reflections · sl.dispose()
//
// One texture read a pixel, no lights in the scene, no shadows to draw; the same on every quality.
import * as THREE from '../../../../vendor/three.js';
import { anchor } from '../core/shader-patch.js';
import { HASH_GLSL } from '../materials/glsl-noise.js';

const MAX = 5;   // the brightest the picture holds; stored by its square root
const GLSL = `
  uniform sampler2D uSlMap; uniform vec4 uSlBox; uniform float uSlK; uniform float uSlY; uniform float uSlH;
  vec4 slTex(vec2 w) { vec2 u = (w - uSlBox.xy) * uSlBox.zw; vec4 t = texture2D(uSlMap, u); vec2 e = smoothstep(vec2(0.), vec2(.02), u) * smoothstep(vec2(0.), vec2(.02), 1. - u); return vec4(t.rgb * t.rgb * ${MAX.toFixed(1)} * uSlK * e.x * e.y, t.a * uSlH + uSlY); }`;
const WORLD = `(vec4(-vViewPosition - viewMatrix[3].xyz, 0.) * viewMatrix).xyz`;

export class StreetLight {
  constructor({ x0, z0, x1, z1 }, { cellM = 2.5, k = 1, y0 = 0, highM = 64 } = {}) {   // highM: how far above y0 the picture reaches
      // y0: the lowest ground (the picture holds 64 m above it)
    this.x0 = x0; this.z0 = z0; this.c = cellM; this.w = Math.min(2048, Math.ceil((x1 - x0) / cellM)); this.h = Math.min(2048, Math.ceil((z1 - z0) / cellM));
    this.buf = new Float32Array(this.w * this.h * 3); this.y = new Uint8Array(this.w * this.h); this.done = new WeakSet(); this.mats = [];
    this.u = { uSlMap: { value: null }, uSlBox: { value: new THREE.Vector4(x0, z0, 1 / (this.w * cellM), 1 / (this.h * cellM)) }, uSlK: { value: k }, uSlY: { value: y0 }, uSlH: { value: highM } }; this.high = highM; this.y0 = y0; this._c = new THREE.Color(); this.count = 0;
  }
  _rgb(col) { return typeof col === 'string' ? this._c.set(col) : col; }
  /** a pool of light: full in the middle, gone at r */
  spot(x, z, r, col, p = 1) {
    const { c, w, h, buf } = this, q = this._rgb(col), cx = (x - this.x0) / c, cz = (z - this.z0) / c, R = r / c; this.count++;
    for (let j = Math.max(0, Math.floor(cz - R)); j <= Math.min(h - 1, Math.ceil(cz + R)); j++) for (let i = Math.max(0, Math.floor(cx - R)); i <= Math.min(w - 1, Math.ceil(cx + R)); i++) { const d = Math.hypot(i + .5 - cx, j + .5 - cz) / R; if (d >= 1) continue; const f = (1 - d * d) ** 2 * p, o = (j * w + i) * 3; buf[o] += q.r * f; buf[o + 1] += q.g * f; buf[o + 2] += q.b * f; }
  }
  /** a lit front from a to b, shining out along n: strong at its foot, gone at reach */
  wall(ax, az, bx, bz, nx, nz, reach, col, p = 1) {
    const { c, w, h, buf } = this, q = this._rgb(col), L = Math.hypot(bx - ax, bz - az) || 1, ux = (bx - ax) / L, uz = (bz - az) / L, P = [[ax, az], [bx, bz], [ax + nx * reach, az + nz * reach], [bx + nx * reach, bz + nz * reach]]; this.count++;
    const i0 = Math.max(0, Math.floor((Math.min(...P.map((v) => v[0])) - this.x0) / c) - 2), i1 = Math.min(w - 1, Math.ceil((Math.max(...P.map((v) => v[0])) - this.x0) / c) + 2), j0 = Math.max(0, Math.floor((Math.min(...P.map((v) => v[1])) - this.z0) / c) - 2), j1 = Math.min(h - 1, Math.ceil((Math.max(...P.map((v) => v[1])) - this.z0) / c) + 2);
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const x = this.x0 + (i + .5) * c - ax, z = this.z0 + (j + .5) * c - az, u = x * ux + z * uz, v = x * nx + z * nz; if (v < -c || v > reach) continue; const side = Math.max(0, -u, u - L), f = (1 - Math.max(0, v) / reach) ** 1.6 * Math.max(0, 1 - side / (2 + Math.max(0, v) * .6)) * p; if (f <= 0) continue; const o = (j * w + i) * 3; buf[o] += q.r * f; buf[o + 1] += q.g * f; buf[o + 2] += q.b * f; }
  }
  /** the ground's height, so light stays at the foot of things */
  ground(heightAt) { const { w, h, c } = this, S = 4; for (let j = 0; j < h; j += S) for (let i = 0; i < w; i += S) { let lit = false; for (let b = 0; b < S && !lit; b++) for (let a = 0; a < S; a++) if (this.buf[(Math.min(h - 1, j + b) * w + Math.min(w - 1, i + a)) * 3] > .004) { lit = true; break; } const y = lit ? heightAt(this.x0 + (i + S / 2) * c, this.z0 + (j + S / 2) * c) : 0, v = Math.max(0, Math.min(255, Math.round((Number.isFinite(y) ? y - this.y0 : 0) * 255 / this.high))); for (let b = 0; b < S; b++) for (let a = 0; a < S; a++) if (j + b < h && i + a < w) this.y[(j + b) * w + i + a] = v; } }
  bake() {
    const { w, h, buf } = this, d = new Uint8Array(w * h * 4); for (let i = 0; i < w * h; i++) { for (let k = 0; k < 3; k++) d[i * 4 + k] = Math.round(Math.sqrt(Math.min(1, buf[i * 3 + k] / MAX)) * 255); d[i * 4 + 3] = this.y[i]; }
    const t = this.tex = new THREE.DataTexture(d, w, h, THREE.RGBAFormat); t.magFilter = t.minFilter = THREE.LinearFilter; t.generateMipmaps = false; t.needsUpdate = true; this.u.uSlMap.value = t; this.buf = null; return this;
  }
  /** how much light falls at a spot (for a check): its brightest channel */
  at(x, z) { const i = Math.floor((x - this.x0) / this.c), j = Math.floor((z - this.z0) / this.c); if (!this.tex || i < 0 || j < 0 || i >= this.w || j >= this.h) return 0; const d = this.tex.image.data, o = (j * this.w + i) * 4; return (Math.max(d[o], d[o + 1], d[o + 2]) / 255) ** 2 * MAX; }

  _patch(m, key, body) {
    if (!m || this.done.has(m) || !(m.isMeshStandardMaterial || m.isMeshLambertMaterial || m.isMeshPhongMaterial)) return; this.done.add(m); this.mats.push(m);
    const prev = m.onBeforeCompile, pk = m.customProgramCacheKey;
    m.onBeforeCompile = (s, r) => { prev?.call(m, s, r); Object.assign(s.uniforms, this.u); s.fragmentShader = s.fragmentShader.replace(anchor('#include <common>'), `#include <common>\n${GLSL}`).replace(anchor('#include <opaque_fragment>'), `${body}\n#include <opaque_fragment>`); };
    m.customProgramCacheKey = () => `${pk.call(m)}|sl-${key}`; m.needsUpdate = true;
  }
  /** Everything lit under an object: walls, cars, people, trees. */
  light(o, { k = 1, up = .16, wrap = 0, pale = 0 } = {}) {
    const flat = pale > 0, make = (k) => `{ vec3 slP = ${WORLD}; vec3 slN = (vec4(normal, 0.) * viewMatrix).xyz; vec4 slT = slTex(slP.xz${flat ? '' : ' + slN.xz * 1.6'}); float slH = max(0., slP.y - slT.a); slT.rgb = mix(slT.rgb, vec3(dot(slT.rgb, vec3(.3, .5, .2))), ${pale.toFixed(2)}); outgoingLight += diffuseColor.rgb * slT.rgb * ${k.toFixed(3)} * exp(-slH * ${up.toFixed(3)}) * ${flat ? (.8 + wrap).toFixed(2) : `(${(.72 + wrap).toFixed(2)} + .28 * slN.y)`}; }`;
    const one = (m) => { const f = flat && m?.isMeshPhysicalMaterial ? k * .68 : k; this._patch(m, `o${f.toFixed(3)}-${up}-${wrap}-${pale}`, make(f)); };   // (a 3D figure's cloth is a little paler than its card's picture: the same light on both)
    if (o.isMaterial) return one(o); o.traverse?.((q) => { if (q.isMesh || q.isSkinnedMesh || q.isInstancedMesh) (Array.isArray(q.material) ? q.material : [q.material]).forEach(one); });
  }
  /** A road or a pavement: the light on it; wet, the lights drawn out toward the eye, broken by the puddles. */
  surface(m, wet) {
    if (wet) this.u.uSlWet = wet; else this.u.uSlWet ||= { value: 0 };
    this._patch(m, 'surface', `{ vec3 slP = ${WORLD}, slV = normalize(slP - cameraPosition); vec4 slT = slTex(slP.xz); outgoingLight += diffuseColor.rgb * slT.rgb * .9 * (1. - .45 * clamp(uSlWet, 0., 1.));
      float slF = pow(1. - clamp(-slV.y, 0., 1.), 3.); vec2 slD = normalize(slV.xz + 1e-5); if (uSlWet > .02) { vec3 s = vec3(0.); float n = vn2(slP.xz * 1.3) - .5; vec2 j = vec2(-slD.y, slD.x) * n * 1.6;
        for (int i = 1; i < 6; i++) { float a = float(i); s += slTex(slP.xz + slD * a * (2.2 + a * .9) + j * a * .5).rgb * (1.15 - a * .17); } float pud = smoothstep(.5, .66, vn2(slP.xz * .23) * .65 + vn2(slP.xz * .9) * .35); s = max(s - 1.1, 0.) * .55;
        outgoingLight += s * uSlWet * (.02 + .17 * slF) * (.25 + 1.15 * pud); } }`);
    const prev = m.onBeforeCompile; m.onBeforeCompile = (s, r) => { prev.call(m, s, r); s.fragmentShader = s.fragmentShader.replace('uniform float uSlK;', 'uniform float uSlK; uniform float uSlWet;\n' + HASH_GLSL); };
  }
  dispose() { this.tex?.dispose(); }
}
