// Evening light from the street itself: shop windows, lamps and signs light the pavement, the road, the walls, the cars and the people. [tokyo, second pass, 19 Dec 2026]
// (the second review: "Evening light doesn't light anything: lamps and signs cast no glow, and towers look beige as if by day")
//
//   const sl = new StreetLight({ x0, z0, x1, z1 }, { cellM })     one small picture of the city from above: how much coloured light falls on each 2.5 m of ground, and the ground's height
//   sl.spot(x, z, r, colour, power) · sl.wall(ax, az, bx, bz, nx, nz, reach, colour, power) · sl.ground(heightAt) · sl.bake()
//   sl.light(object3D, { k, up })      every lit material under it takes the light (up: how fast it falls off with height, per m) · sl.surface(material, wet)   a road or pavement: the light, and
//                                      in the rain the lights' long reflections · sl.dispose()
//   sl.surface(material, wet, { damp: true })      a road that is always damp (js/engine/one-road.js says how damp, where: bfDampK, bfDampN): the lights mirrored in it the way a rough wet road does, drawn out toward
//                                      the eye: the picture's soft glow along the mirrored ray, and the nearest lamps one by one (sl.source(x, y, z, colour, power); sl.follow(eye, forward, dt, seen) picks them)
//
// One texture read a pixel, no lights in the scene, no shadows to draw; the same on every quality.
import * as THREE from '../../../../vendor/three.js';
import { anchor } from '../core/shader-patch.js';
import { HASH_GLSL } from '../materials/glsl-noise.js';

const NEAR = 18;   // the lamps mirrored one by one
const MAX = 5;   // the brightest the picture holds; stored by its square root
const GLSL = `
  uniform sampler2D uSlMap; uniform vec4 uSlBox; uniform float uSlK; uniform float uSlY; uniform float uSlH;
  vec4 slTex(vec2 w) { vec2 u = (w - uSlBox.xy) * uSlBox.zw; vec4 t = texture2D(uSlMap, u); vec2 e = smoothstep(vec2(0.), vec2(.02), u) * smoothstep(vec2(0.), vec2(.02), 1. - u); return vec4(t.rgb * t.rgb * ${MAX.toFixed(1)} * uSlK * e.x * e.y, t.a * uSlH + uSlY); }`;
const WORLD = `(vec4(-vViewPosition - viewMatrix[3].xyz, 0.) * viewMatrix).xyz`;

/** What stands over a wet road, upside down in it: drawn out toward the eye and soft where the asphalt is rough, clear in the puddles; stronger the flatter one looks. */
/** [lasvegas] cityBlocks.mirror.view.soft: read from the picture's smaller copies */
const softly = (s) => s.replace('i < 7; i++) { float f = float(i) - 2.5 + mj', 'i < 13; i++) { float f = (float(i) - 5. + mj) * .5').replace('texture2D(uRmT, ', 'textureLod(uRmT, ').replace('.002, .998))', '.002, .998), mix(2.0, .7, pk))');
const MIRROR = /* glsl */`
          if (uRmK > 0.) { vec4 rq = uRmM * vec4(slP, 1.); vec2 ru = rq.xy / rq.w; float pk = smoothstep(.35, .85, bfPoolK), fr = uRmK * smoothstep(.05, .6, bfDampK) * (.07 + .78 * pow(1. - up, 2.4)) * mix(.62, 1., pk), sp = mix(.0150, .0030, pk); vec2 jr = vec2(dot(bfDampN, side), dot(bfDampN, d)) * mix(vec2(.055, .20), vec2(.012, .03), pk); vec4 mc = vec4(0.); float ws = 0.;
            float mj = fract(52.9829189 * fract(dot(floor(gl_FragCoord.xy), vec2(.06711056, .00583715)))); for (int i = 0; i < 7; i++) { float f = float(i) - 2.5 + mj, g = exp(-f * f * .09); mc += min(texture2D(uRmT, clamp(ru + jr * (1. + .25 * f) + vec2(sin(f * 2.4) * sp * .42, -f * sp), .002, .998)), vec4(3.)) * g; ws += g; } mc /= ws; mc.rgb = min(mc.rgb, vec3(3.)); outgoingLight = outgoingLight * (1. - clamp(mc.a, 0., 1.) * fr) + mc.rgb * fr; }`;
export class StreetLight {
  constructor({ x0, z0, x1, z1 }, { cellM = 2.5, k = 1, y0 = 0, highM = 64, fx = false } = {}) {   // highM: how far above y0 the picture reaches
      // y0: the lowest ground (the picture holds 64 m above it)
    this.x0 = x0; this.z0 = z0; this.c = cellM; this.w = Math.min(2048, Math.ceil((x1 - x0) / cellM)); this.h = Math.min(2048, Math.ceil((z1 - z0) / cellM));
    this.buf = new Float32Array(this.w * this.h * 3); this.y = new Uint8Array(this.w * this.h); this.done = new WeakSet(); this.mats = [];
    this.u = { uSlMap: { value: null }, uSlBox: { value: new THREE.Vector4(x0, z0, 1 / (this.w * cellM), 1 / (this.h * cellM)) }, uSlK: { value: k }, uSlY: { value: y0 }, uSlH: { value: highM } }; this.high = highM; this.y0 = y0; if (fx) Object.assign(this.u, { uSlFx: { value: new THREE.Vector4(0, 0, 0, 0) }, uSlSky: { value: new THREE.Vector3() } }); this.fx = fx; this._c = new THREE.Color(); this.count = 0;
  }
  _rgb(col) { return typeof col === 'string' ? this._c.set(col) : col; }
  // (fx, a scene with "greatTrees" or "fireworks": one pool of warm light that comes and goes, k 0–1, and light from the sky on all there is)
  pool(x, z, r, k) { this.u.uSlFx?.value.set(x, z, 1 / r, k); }
  flash(r, g, b) { this.u.uSlSky?.value.set(r, g, b); }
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
  /** [pittsburgh, third polish] no black holes in the road between two lamps: where less than `min` falls on its middle line, what is missing is laid there. list: [{ fromM, toM, min, color, r, lat }], at(s) → { x, z, fx, fz } */
  even(list, at) {
    for (const q of list) for (let s = q.fromM; s <= q.toM; s += 6) { const f = at(s), l = q.lat || 0, p = l ? { x: f.x - f.fz * l, z: f.z + f.fx * l } : f, i = Math.floor((p.x - this.x0) / this.c), j = Math.floor((p.z - this.z0) / this.c), o = (j * this.w + i) * 3; if (i < 0 || j < 0 || i >= this.w || j >= this.h) continue; const v = q.min - Math.max(this.buf[o], this.buf[o + 1], this.buf[o + 2]); if (v > .02) this.spot(p.x, p.z, q.r || 16, q.color || '#ffd6a0', v); }
  }
  /** the ground's height, so light stays at the foot of things */
  ground(heightAt) { const { w, h, c } = this, S = 4; for (let j = 0; j < h; j += S) for (let i = 0; i < w; i += S) { let lit = false; for (let b = 0; b < S && !lit; b++) for (let a = 0; a < S; a++) if (this.buf[(Math.min(h - 1, j + b) * w + Math.min(w - 1, i + a)) * 3] > .004) { lit = true; break; } const y = lit ? heightAt(this.x0 + (i + S / 2) * c, this.z0 + (j + S / 2) * c) : 0, v = Math.max(0, Math.min(255, Math.round((Number.isFinite(y) ? y - this.y0 : 0) * 255 / this.high))); for (let b = 0; b < S; b++) for (let a = 0; a < S; a++) if (j + b < h && i + a < w) this.y[(j + b) * w + i + a] = v; } }
  bake() {
    const { w, h, buf } = this, d = new Uint8Array(w * h * 4); for (let i = 0; i < w * h; i++) { for (let k = 0; k < 3; k++) d[i * 4 + k] = Math.round(Math.sqrt(Math.min(1, buf[i * 3 + k] / MAX)) * 255); d[i * 4 + 3] = this.y[i]; }
    const t = this.tex = new THREE.DataTexture(d, w, h, THREE.RGBAFormat); t.magFilter = t.minFilter = THREE.LinearFilter; t.generateMipmaps = false; t.needsUpdate = true; this.u.uSlMap.value = t; this.buf = null; if (this.roofD) this._two(); return this;
  }
  /** how much light falls at a spot (for a check): its brightest channel */
  at(x, z) { const i = Math.floor((x - this.x0) / this.c), j = Math.floor((z - this.z0) / this.c); if (!this.tex || i < 0 || j < 0 || i >= this.w || j >= this.h) return 0; const d = this.tex.image.data, o = (j * this.w + i) * 4; return (Math.max(d[o], d[o + 1], d[o + 2]) / 255) ** 2 * MAX; }

  /** [chicago polish, 29 Dec 2026] What hangs over a street and keeps the sky from it (scene cityBlocks.roof: [{ path: [[lat, lon, y of its underside], …], halfM: 5, softM: 6, dark: .5 (what it takes from everything beneath) }], a railway on posts): the road, the walls, the people under it stand in its
   *  shade, what glows does not. One small picture from above, read where the lamps' light is. (list: its paths in the world's x, z) */
  roof(list) {
    const { w, h, c } = this, d = new Uint8Array(w * h * 2); for (const q of list) { const half = q.halfM ?? 5, soft = q.softM ?? 6, R = half + soft, P = q.path; for (let n = 0; n + 1 < P.length; n++) { const [ax, az, ay] = P[n], [bx, bz, by] = P[n + 1], L2 = (bx - ax) ** 2 + (bz - az) ** 2 || 1; for (let j = Math.max(0, Math.floor((Math.min(az, bz) - R - this.z0) / c)); j <= Math.min(h - 1, (Math.max(az, bz) + R - this.z0) / c); j++) for (let i = Math.max(0, Math.floor((Math.min(ax, bx) - R - this.x0) / c)); i <= Math.min(w - 1, (Math.max(ax, bx) + R - this.x0) / c); i++) { const x = this.x0 + (i + .5) * c, z = this.z0 + (j + .5) * c, t = Math.max(0, Math.min(1, ((x - ax) * (bx - ax) + (z - az) * (bz - az)) / L2)), e = Math.hypot(x - ax - (bx - ax) * t, z - az - (bz - az) * t), k = Math.max(0, Math.min(1, (R - e) / soft)), v = k * k * (3 - 2 * k) * (q.dark ?? .5), o = (j * w + i) * 2; if (v * 255 > d[o]) d[o] = v * 255; if (e < R) d[o + 1] = Math.max(d[o + 1], Math.min(255, (ay + (by - ay) * t - this.y0) * 255 / this.high)); } } }
    this.roofD = d; this.u.uSlTwo = { value: null }; if (this.tex) this._two();
  }
  /** The lamps' light and the roof's shade in one picture, one above the other: a street's shader already reads as many pictures as an Apple GPU gives it (16), and one more leaves the whole road undrawn there. */
  _two() {
    const { w, h } = this, L = this.tex.image.data, d = new Uint8Array(w * h * 8); d.set(L); for (let i = 0, o = w * h * 4; i < w * h; i++, o += 4) { d[o] = this.roofD[i * 2]; d[o + 1] = this.roofD[i * 2 + 1]; }
    const t = this.twoT = new THREE.DataTexture(d, w, h * 2, THREE.RGBAFormat); t.magFilter = t.minFilter = THREE.LinearFilter; t.generateMipmaps = false; t.needsUpdate = true; this.u.uSlTwo.value = t;
  }
  _patch(m, key, body) {
    if (this.roofD) { key += '-roof'; body = `{ vec3 rfP = ${WORLD}, rfN = (vec4(normal, 0.) * viewMatrix).xyz; vec2 rf = texture2D(uSlMap, vec2(0., .5) + vec2(1., .5) * clamp((rfP.xz + rfN.xz * 1.5 - uSlBox.xy) * uSlBox.zw, .001, .999)).rg; float rfK = rf.x * smoothstep(1.2, -1.6, rfP.y - (rf.y * uSlH + uSlY)); outgoingLight = totalEmissiveRadiance + (outgoingLight - totalEmissiveRadiance) * (1. - rfK); }\n${body}`; }
    if (!m || this.done.has(m) || !(m.isMeshStandardMaterial || m.isMeshLambertMaterial || m.isMeshPhongMaterial)) return; this.done.add(m); this.mats.push(m);
    const prev = m.onBeforeCompile, pk = m.customProgramCacheKey;
    const glsl = this.roofD ? GLSL.replace('texture2D(uSlMap, u)', 'texture2D(uSlMap, vec2(u.x, clamp(u.y, .0005, .9995) * .5))') : GLSL;
    m.onBeforeCompile = (s, r) => { prev?.call(m, s, r); Object.assign(s.uniforms, this.u, this.roofD ? { uSlMap: this.u.uSlTwo } : null); s.fragmentShader = s.fragmentShader.replace(anchor('#include <common>'), `#include <common>\n${this.fx ? glsl.replace('return vec4(t.rgb * t.rgb', 'vec2 fq = (w - uSlFx.xy) * uSlFx.z; float fp = max(0., 1. - dot(fq, fq)); return vec4(vec3(1.9, 1.32, .72) * fp * fp * uSlFx.w * uSlK + t.rgb * t.rgb').replace('uniform float uSlK;', 'uniform float uSlK; uniform vec4 uSlFx; uniform vec3 uSlSky;') : glsl}`).replace(anchor('#include <opaque_fragment>'), `${body}${this.fx ? '\noutgoingLight += diffuseColor.rgb * uSlSky * .55;' : ''}\n#include <opaque_fragment>`); };
    m.customProgramCacheKey = () => `${pk.call(m)}|sl-${key}${this.fx ? '-fx' : ''}`; m.needsUpdate = true;
  }
  /** Everything lit under an object: walls, cars, people, trees. */
  light(o, { k = 1, up = .16, wrap = 0, pale = 0, under = 0 } = {}) {      // (under: what hangs over the lamps takes their light on its lower side, and through its leaves)
    const flat = pale > 0, make = (k) => `{ vec3 slP = ${WORLD}; vec3 slN = (vec4(normal, 0.) * viewMatrix).xyz; vec4 slT = slTex(slP.xz${flat ? '' : ' + slN.xz * 1.6'}); float slH = max(0., slP.y - slT.a); slT.rgb = mix(slT.rgb, vec3(dot(slT.rgb, vec3(.3, .5, .2))), ${pale.toFixed(2)}); outgoingLight += diffuseColor.rgb * slT.rgb * ${k.toFixed(3)} * exp(-slH * ${up.toFixed(3)}) * ${flat ? (.8 + wrap).toFixed(2) : under ? `(${(.72 + wrap).toFixed(2)} - .34 * slN.y) * smoothstep(-2., 2.5, slH)` : `(${(.72 + wrap).toFixed(2)} + .28 * slN.y)`}; }`;
    const one = (m) => { const f = flat && m?.isMeshPhysicalMaterial ? k * .68 : k; this._patch(m, `o${f.toFixed(3)}-${up}-${wrap}-${pale}${under ? '-u' : ''}`, make(f)); };   // (a 3D figure's cloth is a little paler than its card's picture: the same light on both)
    if (o.isMaterial) return one(o); o.traverse?.((q) => { if (q.isMesh || q.isSkinnedMesh || q.isInstancedMesh) (Array.isArray(q.material) ? q.material : [q.material]).forEach(one); });
  }
  /** A lamp to be mirrored in a damp road, by its own place and height. */
  source(x, y, z, col, p = 1) { const q = this._rgb(col); (this.src ||= []).push({ x, y, z, r: q.r * p, g: q.g * p, b: q.b * p, p, k: 0 }); this._sg = null; }
  /** Once a frame: the nearest lamps ahead that the eye can see along the street (seen(from, lamp) → boolean), each let in and out softly. */
  follow(eye, fwd, dt, seen = null) {
    if (!this.src?.length || !this.u.uSlAt) return; if (!this._sg) { const g = this._sg = new Map(); for (const q of this.src) { const k = `${Math.floor(q.x / 50)},${Math.floor(q.z / 50)}`; (g.get(k) || g.set(k, []).get(k)).push(q); } this._on = []; }
    const L = Math.hypot(fwd.x, fwd.z) || 1, fx = fwd.x / L, fz = fwd.z / L; this._ft = (this._ft ?? 0) - Math.max(dt, .001); const jump = Math.hypot(eye.x - (this._ex ?? 1e9), eye.z - (this._ez ?? 1e9)) > 12;
    if (this._ft <= 0 || jump) { this._ft = .2; this._ex = eye.x; this._ez = eye.z; const C = []; for (let i = -3; i <= 3; i++) for (let j = -3; j <= 3; j++) for (const q of this._sg.get(`${Math.floor(eye.x / 50) + i},${Math.floor(eye.z / 50) + j}`) || []) { const dx = q.x - eye.x, dz = q.z - eye.z, a = dx * fx + dz * fz, l = Math.abs(dx * fz - dz * fx); if (a < 1 || a > 125 || l > 9 + a * .9) continue; q.d = Math.hypot(dx, dz); q.score = q.d / (.35 + q.p) + l * 1.2; C.push(q); }
      C.sort((a, b) => a.score - b.score); const pick = new Set(); for (const q of C) { if (pick.size >= NEAR - 3) break; if (!seen || seen(eye, q)) pick.add(q); } for (const q of this._on) q.want = pick.has(q) ? 1 : 0; for (const q of pick) if (!this._on.includes(q)) { q.want = 1; q.k = jump ? 1 : 0; this._on.push(q); } if (jump) for (const q of this._on) q.k = q.want; }
    const s = Math.min(1, dt * 3.2); this._on = this._on.filter((q) => { q.k += (q.want - q.k) * s; return q.k > .01 || q.want; }); this._on.sort((a, b) => b.k * b.p - a.k * a.p);
    const A = this.u.uSlAt.value, B = this.u.uSlCo.value; for (let i = 0; i < NEAR; i++) { const q = this._on[i]; if (!q) { B[i].set(0, 0, 0); A[i].set(0, -999, 0); continue; } const d = Math.hypot(q.x - eye.x, q.z - eye.z), f = q.k * Math.max(0, Math.min(1, (125 - d) / 35)); A[i].set(q.x, q.y, q.z); B[i].set(q.r * f, q.g * f, q.b * f); }
  }
  /** A road or a pavement: the light on it; wet, the lights drawn out toward the eye, broken by the puddles. */
  surface(m, wet, { damp = false } = {}) {
    if (wet) this.u.uSlWet = wet; else this.u.uSlWet ||= { value: 0 };
    if (damp) { this.u.uSlAt ||= { value: Array.from({ length: NEAR }, () => new THREE.Vector3(0, -999, 0)) }; this.u.uSlCo ||= { value: Array.from({ length: NEAR }, () => new THREE.Vector3()) };
      if (this.mirrorView) Object.assign(this.u, this.u.uRmT ? {} : { uRmT: { value: null }, uRmM: { value: new THREE.Matrix4() }, uRmK: { value: 0 } });      // ([monaco polish] cityBlocks.mirror.view: a true mirror, its picture drawn by js/engine/road-mirror.js)
      this._patch(m, this.mirrorView ? (this.mirrorSoft ? 'damp-view-soft' : 'damp-view') : 'damp', `{ vec3 slP = ${WORLD}, slV = slP - cameraPosition; float slL = length(slV); slV /= max(slL, 1e-3); vec4 slT = slTex(slP.xz); outgoingLight += diffuseColor.rgb * slT.rgb * .9 * (1. - .30 * bfDampK);
        if (bfDampK > .02) { float up = clamp(-slV.y, .008, 1.), F = .028 + .62 * pow(1. - up, 5.), flat_ = length(slV.xz) + 1e-4; vec2 d = slV.xz / flat_, side = vec2(-d.y, d.x), n = bfDampN * mix(1., .45, smoothstep(12., 60., slL));
          // the glow of shop fronts and trees, read along the ray the road sends back: at each height a window or a lamp may hang, as far on as the ray needs to climb there
          vec3 s = vec3(0.); float t = flat_ / up; vec2 j = side * (n.x * d.y + n.y * d.x) * 5.; s += slTex(slP.xz + d * min(1.3 * t, 26.) + j).rgb * .34; s += slTex(slP.xz + d * min(2.8 * t, 40.) + j * 1.6).rgb * .30; s += slTex(slP.xz + d * min(4.8 * t, 58.) - j).rgb * .22; s += slTex(slP.xz + d * min(8. * t, 80.) + j * 2.).rgb * .14;
          outgoingLight += s * F * bfDampK * .8;
          // the lamps themselves: a long soft streak each, from under the lamp to the eye (a rough mirror's lobe)
          vec3 k = vec3(0.); for (int i = 0; i < ${NEAR}; i++) { vec3 l = uSlAt[i] - slP; float q = dot(l, l); vec3 h = l * inversesqrt(q) - slV; vec2 e = h.xz / max(h.y, .02) - n * .5; float c = dot(e, e); k += uSlCo[i] * (exp(-c * 110.) * 1.5 + exp(-c * 24.) * .22) * (h.y > 0. ? 1. : 0.) / (1. + q * .0009); }
          outgoingLight += k * uSlK * F * bfDampK * 2.${this.mirrorView ? ' * (1. - .45 * uRmK)' : ''}; outgoingLight -= reflectedLight.directSpecular * .85;${this.mirrorView ? (this.mirrorSoft ? softly(MIRROR) : MIRROR) : ''} } }`);      // (the low sun's own glint was a white hole in the road)
      const prev = m.onBeforeCompile; m.onBeforeCompile = (s, r) => { prev.call(m, s, r); s.fragmentShader = s.fragmentShader.replace('uniform float uSlK;', `uniform float uSlK; uniform vec3 uSlAt[${NEAR}], uSlCo[${NEAR}];\n#ifndef BF_DAMP\n#define BF_DAMP\nfloat bfDampK = 0., bfPoolK = 0.; vec2 bfDampN = vec2(0.);\n#endif\n${this.mirrorView ? 'uniform sampler2D uRmT; uniform mat4 uRmM; uniform float uRmK;\n' : ''}`); }; return; }
    this._patch(m, 'surface', `{ vec3 slP = ${WORLD}, slV = normalize(slP - cameraPosition); vec4 slT = slTex(slP.xz); outgoingLight += diffuseColor.rgb * slT.rgb * .9 * (1. - .45 * clamp(uSlWet, 0., 1.));
      float slF = pow(1. - clamp(-slV.y, 0., 1.), 3.); vec2 slD = normalize(slV.xz + 1e-5); if (uSlWet > .02) { vec3 s = vec3(0.); float n = vn2(slP.xz * 1.3) - .5; vec2 j = vec2(-slD.y, slD.x) * n * 1.6;
        for (int i = 1; i < 6; i++) { float a = float(i); s += slTex(slP.xz + slD * a * (2.2 + a * .9) + j * a * .5).rgb * (1.15 - a * .17); } float pud = smoothstep(.5, .66, vn2(slP.xz * .23) * .65 + vn2(slP.xz * .9) * .35); s = max(s - 1.1, 0.) * .55;
        outgoingLight += s * uSlWet * (.02 + .17 * slF) * (.25 + 1.15 * pud); } }`);
    const prev = m.onBeforeCompile; m.onBeforeCompile = (s, r) => { prev.call(m, s, r); s.fragmentShader = s.fragmentShader.replace('uniform float uSlK;', 'uniform float uSlK; uniform float uSlWet;\n' + HASH_GLSL); };
  }
  dispose() { this.tex?.dispose(); this.twoT?.dispose(); }
}
