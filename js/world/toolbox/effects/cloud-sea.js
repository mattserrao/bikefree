// Toolbox effect: a sea of cloud below a mountain road. [iconic, 17 Dec 2026] (owner: Haleakalā "sunrise above the clouds", Wuling "late sun over a sea of cloud")
//
//   rideM: [from, to]: beside aboveM, it gathers only between these metres of the ride: a road that breaks out over it at one place [olympus treatment, 26 Dec 2026]
//   "cloudSea": { topM, reliefM, cover, windMps, lit, shade, rim, visibilityM, reachM }      aboveM: [from, to] (m above the sea): for a road that climbs out of it, the cloud gathers while the camera rises through these heights and is not drawn below them (off unless given); riseM: [height, height, top]: between these two heights of the camera its top lifts from topM to top, so the cloud stays near below a road that goes on climbing (off unless given); nearGround: true: its shore follows the ground near the road, not the coarse far land (a cloud close below a road)
//
// One mesh that stands still in the world: a disc of rings round the middle of the route, 160 m apart near it and wider and wider out to the
// horizon, heaped into billows in the vertex shader (so it costs no texture and has no seam as the camera moves) and drifting on the wind. Peaks
// higher than its top stand out of it as islands; where a slope dips under it the cloud thins first, from the ground's own height, so its shore is
// soft. Lit by the scene's sun: warm on the crowns, blue in the hollows, a bright rim looking toward a low sun. One draw call.
import { rider } from '../core/ride-spot.js';
import * as THREE from '../../../../vendor/three.js';
import { HASH_GLSL } from '../materials/glsl-noise.js';

const VERT = /* glsl */`
  uniform float uT, uTop, uRelief; uniform vec2 uWind; attribute float aRoom; varying vec3 vW, vN; varying float vH, vRoom;
  ${HASH_GLSL}
  float swell(vec2 p) { vec2 q = p + uWind * uT; float a = vn2(q * .00022) * .5 + vn2(q * .00061 + 7.) * .3, b = 1. - abs(vn2(q * .0016 + 3.) * 2. - 1.), c = 1. - abs(vn2(q * .0037 - uT * .004) * 2. - 1.); return a + b * .26 + c * .1; }
  void main() {
    vec3 w = (modelMatrix * vec4(position, 1.)).xyz; float e = 70.; float h = swell(w.xz), hx = swell(w.xz + vec2(e, 0.)), hz = swell(w.xz + vec2(0., e));
    vH = h; vRoom = aRoom; w.y = uTop + (h - .66) * uRelief * 1.8; vN = normalize(vec3(-(hx - h) * uRelief * 1.8 / e, 1., -(hz - h) * uRelief * 1.8 / e)); vW = w; gl_Position = projectionMatrix * viewMatrix * vec4(w, 1.);
  }`;
const FRAG = /* glsl */`
  uniform vec3 uCam, uSun, uLit, uShade, uRim, uHaze; uniform float uT, uVis, uCover, uPower; uniform vec2 uWind; varying vec3 vW, vN; varying float vH, vRoom;
  ${HASH_GLSL}
  void main() {
    vec3 v = vW - uCam; float d = length(v); v /= max(d, 1.); vec2 q = vW.xz + uWind * uT;
    // the small heaps: only as fine as the distance can show
    float f1 = exp(-d / 9000.), f2 = exp(-d / 2600.), e = 26.;
    float a = vn2(q * .0105) , b = vn2(q * .029 + uT * .012);
    vec2 g = vec2(vn2((q + vec2(e, 0.)) * .0105) - a, vn2((q + vec2(0., e)) * .0105) - a) * f1 * 3.2 + vec2(vn2((q + vec2(9., 0.)) * .029 + uT * .012) - b, vn2((q + vec2(0., 9.)) * .029 + uT * .012) - b) * f2 * 2.;
    vec3 n = normalize(vN + vec3(-g.x, 0., -g.y));
    float wrap = clamp(dot(n, normalize(uSun + vec3(0., .25, 0.))) * .8 + .2, 0., 1.), crown = smoothstep(.42, .92, vH + (a - .5) * .3 * f1 + (b - .5) * .12 * f2);
    vec3 c = mix(uShade, uLit, clamp(wrap * (.25 + .95 * crown), 0., 1.)); 
    float to = max(dot(v, uSun), 0.); c += uRim * (pow(to, 6.) * .5 + pow(to, 40.) * .8) * (.35 + .65 * crown) * (1. - uSun.y);
    float air = 1. - exp(-d / uVis); c = mix(c, uHaze + uRim * pow(to, 5.) * .45, air);
    float hole = uCover >= 1. ? 1. : smoothstep(1. - uCover - .1, 1. - uCover + .12, vn2(q * .00019 + 41.) * .7 + vH * .4);
    float al = hole * smoothstep(-10., 130., vRoom + (b - .5) * 70. + (a - .5) * 60.) * smoothstep(12., 160., d);
    if (al < .012) discard;
    gl_FragColor = vec4(c * uPower, al);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }`;

/** [deathroad treatment, 24 Dec 2026] "puff": 0–1: heaps like a cauliflower's, for a cloud seen from close above; "cool": 0–1: white and blue in the hollows where a low sun would paint it like sand. Off unless given: the plain sea's shader stays to the letter */
const PUFF = (s) => s.replace('uniform vec3 uCam,', 'uniform float uPuff, uCool, uThin; uniform vec3 uCam,').replace('void main() {', `float heap(vec2 q) { q += 34. * (vec2(vn2(q * .006), vn2(q * .006 + 9.)) - .5); float a = vn2(q * .0052), b = vn2(q * .0125 + 3.), c = vn2(q * .031 + uT * .008); return sqrt(1. - abs(a * 2. - 1.)) * .56 + sqrt(1. - abs(b * 2. - 1.)) * .29 + (1. - abs(c * 2. - 1.)) * .15; }
  void main() {`).replace('vec3 n = normalize(vN + vec3(-g.x, 0., -g.y));', 'float hp = heap(q), fp = exp(-d / 5200.) * uPuff; g += vec2(heap(q + vec2(14., 0.)) - hp, heap(q + vec2(0., 14.)) - hp) * fp * 9.; vec3 n = normalize(vN + vec3(-g.x, 0., -g.y));')
  .replace('vec3 c = mix(uShade, uLit, clamp(wrap * (.25 + .95 * crown), 0., 1.));', 'float hollow = smoothstep(.38, .86, hp); vec3 c = mix(uShade, uLit, mix(clamp(wrap * mix(.25 + .95 * crown, .10 + 1.05 * hollow, fp), 0., 1.), .72, .14)); { float l = dot(c, vec3(.3, .59, .11)); c = mix(c, l * mix(vec3(.80, .98, 1.32), vec3(1.03, 1., .95), clamp(wrap * hollow * 1.3, 0., 1.)), uCool); }')
  .replace('smoothstep(-10., 130., vRoom', 'smoothstep(-10. + 60. * (1. - uThin), 190. + 200. * (1. - uThin), vRoom + (hp - .6) * 90. * uPuff').replace('if (al < .012)', 'al *= uThin * mix(1., smoothstep(.45, .80, hp), 1. - uThin); if (al < .012)');

/** [fuji treatment, 26 Dec 2026] "shadow": { lat, lon (the peak; the world gives its x, z), topM, baseM, spreadM (its foot spreads as a volcano's does), sunDeg (how high the sun that throws it stands; else the scene's own), amount, color }: the
 *  mountain's own shadow laid out over the cloud, away from the sun, to a point at the horizon. Off unless given: the shader stays to the letter. The cloud itself is then lit by the whole sun, also while the road lies in the mountain's shade ("sunK" of rideLight) */
const PEAK = (s) => s.replace('uniform vec3 uCam,', 'uniform vec4 uPk, uPs; uniform vec3 uPc; uniform float uPb; uniform vec3 uCam,').replace('float air = 1. - exp(-d / uVis);', `{ vec2 a = uPk.xz - vW.xz; float t = dot(a, uPs.xy), off = abs(a.x * uPs.y - a.y * uPs.x), y = vW.y + max(t, 0.) * uPs.z, r = -uPk.w * log(clamp((y - uPb) / (uPk.y - uPb), .0005, 1.)), sh = smoothstep(-1., 1., (r - off) / (70. + .010 * max(t, 0.))) * smoothstep(-300., 500., t) * smoothstep(uPk.y + 20., uPk.y - 60., y); c = mix(c, c * uPc, sh * uPs.w); }
    float air = 1. - exp(-d / uVis);`);

/** [falls second round, 2 Jan 2027] "heaps": metres (60 or so): for a cloud seen from 50 to 150 m above across a valley, where the long swell reads as a flat sheet: round heads half a kilometre across stand out of it
 *  (the mesh itself is heaped, so they overlap against each other at a flat angle), white on their crowns and blue-grey in the hollows between them whatever the sun's side. Off unless given: the shaders stay to the letter */
const CELLS = 'float cells(vec2 c) { vec2 i = floor(c), f = fract(c); float m = 1.; for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 g = vec2(float(x), float(y)), r = g + .15 + .7 * hw22(i + g) - f; m = min(m, dot(r, r)); } return 1. - min(m * 2.2, 1.); }';      // (a round head over every cell, a crease between two)
const HEAPS_V = (s) => s.replace('uniform float uT, uTop, uRelief;', 'uniform float uT, uTop, uRelief, uHeaps; varying float vHp;')
  .replace('void main() {', `${CELLS}
  float heads(vec2 p) { vec2 q = p + uWind * uT; q += 90. * (vec2(vn2(q * .0016), vn2(q * .0016 + 5.)) - .5); return cells(q / 640.) * .58 + cells(q / 290. + 7.) * .42; }
  void main() {`)
  .replace('vH = h; vRoom = aRoom;', 'float hd = heads(w.xz), hdx = heads(w.xz + vec2(e, 0.)), hdz = heads(w.xz + vec2(0., e)); vHp = hd; h += (hd - .5) * uHeaps / (uRelief * 1.8); hx += (hdx - .5) * uHeaps / (uRelief * 1.8); hz += (hdz - .5) * uHeaps / (uRelief * 1.8); vH = h; vRoom = aRoom;');
const HEAPS_F = (s) => s.replace('uniform vec3 uCam,', 'uniform float uHeaps; varying float vHp; uniform vec3 uCam,')
  .replace('void main() {', `${CELLS}
  float headsF(vec2 q) { q += 30. * (vec2(vn2(q * .005), vn2(q * .005 + 5.)) - .5); return cells(q / 150.) * .6 + cells(q / 64. + 3.) * .4; }
  void main() {`)
  .replace('float to = max(dot(v, uSun), 0.);', `{ float on = clamp(uHeaps / 40., 0., 1.), k = smoothstep(.12, .7, vHp), lum = dot(c, vec3(.3, .59, .11)); c = mix(c, mix(uShade * .66, uLit * 1.04, k) * (.86 + .28 * clamp(lum / max(dot(uLit, vec3(.3, .59, .11)), .01), 0., 1.)), .8 * on); c *= mix(vec3(1.), mix(vec3(.56, .66, .86), vec3(1.05), smoothstep(.08, .6, headsF(q))), exp(-d / 6000.) * on); }
    float to = max(dot(v, uSun), 0.);`);

export class CloudSea {
  /** cfg: the scene's "cloudSea"; at: { x, z } the disc's middle; heightAt(x, z): the ground, where it is known (else the cloud has all the room it wants). */
  constructor(cfg, at, heightAt = null, quality = 'balanced') {
    const R = cfg.reachM ?? 95000, near = cfg.nearM ?? 11000, low = quality === 'low', sec = low ? 120 : 220, step = low ? 280 : 165, top = cfg.topM, rings = [0];
    if (cfg.fineM) { const [fr, fs] = cfg.fineM; for (let r = fs * (low ? 1.7 : 1); r <= fr; r += fs * (low ? 1.7 : 1)) rings.push(r); }      /* [falls second round] fineM: [radius, step]: closer rings round the middle, for "heaps" seen from near (with centreM the middle is a metre of the ride: js/engine/world.js) */
    for (let r = (cfg.fineM ? cfg.fineM[0] : 0) + step; r <= near; r += step) rings.push(r); for (let r = near * 1.07; r < R; r *= low ? 1.13 : 1.07) rings.push(r); rings.push(R);
    const pos = [], room = [], idx = [];
    rings.forEach((r, i) => { for (let k = 0; k <= sec; k++) { const a = k / sec * Math.PI * 2, x = at.x + Math.cos(a) * r, z = at.z + Math.sin(a) * r; pos.push(x, top, z); let h = null; if (heightAt && r < near) { try { h = heightAt(x, z); } catch { h = null; } } room.push(Number.isFinite(h) ? Math.min(900, (cfg.riseM ? Math.max(top, cfg.riseM[2]) : top) - h) : 900); if (i && k) { const o = i * (sec + 1) + k; idx.push(o, o - 1, o - sec - 1, o - 1, o - sec - 2, o - sec - 1); } } });
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('aRoom', new THREE.Float32BufferAttribute(room, 1)); g.setIndex(idx);
    const col = (c, d) => new THREE.Color(c || d), w = cfg.windMps ?? 5, b = (cfg.windDeg ?? 70) * Math.PI / 180;
    this.uniforms = { uT: { value: 0 }, uTop: { value: top }, uRelief: { value: cfg.reliefM ?? 190 }, uWind: { value: new THREE.Vector2(Math.sin(b) * w, -Math.cos(b) * w) }, uCam: { value: new THREE.Vector3() }, uSun: { value: new THREE.Vector3(0, 1, 0) },
      uLit: { value: col(cfg.lit, '#fff4e6') }, uShade: { value: col(cfg.shade, '#8f9fba') }, uRim: { value: col(cfg.rim, '#ffd2a0') }, uHaze: { value: new THREE.Color(.7, .75, .82) }, uVis: { value: cfg.visibilityM ?? 60000 }, uCover: { value: cfg.cover ?? 1 }, uPower: { value: cfg.power ?? 1 }, ...(cfg.puff ? { uPuff: { value: cfg.puff }, uCool: { value: cfg.cool ?? 0 }, uUp: { value: 0 }, uThin: { value: 1 } } : {}) , ...(cfg.heaps ? { uHeaps: { value: cfg.heaps } } : {}) };
    const P = cfg.shadow?.x != null ? cfg.shadow : null; this.peak = P; if (P) Object.assign(this.uniforms, { uPk: { value: new THREE.Vector4(P.x, P.topM, P.z, P.spreadM ?? 4000) }, uPs: { value: new THREE.Vector4(1, 0, .1, P.amount ?? .8) }, uPb: { value: P.baseM ?? 0 }, uPc: { value: col(P.color, '#6f86b4') } });
    const m = new THREE.ShaderMaterial({ uniforms: this.uniforms, vertexShader: ((f) => (cfg.heaps ? HEAPS_V(f) : f))(cfg.puff ? VERT.replace('uniform float uT,', 'uniform float uUp; uniform float uT,').replace('w.y = uTop +', 'w.y = uTop + uUp +') : VERT), fragmentShader: ((f) => (cfg.heaps ? HEAPS_F(f) : f))(((f) => (P ? PEAK(f) : f))(cfg.puff ? PUFF(FRAG) : FRAG)), transparent: true, depthWrite: true, side: THREE.DoubleSide, fog: false });
    this.above = cfg.aboveM || null; this.ride = cfg.rideM || null; this.power = cfg.power ?? 1; this.rise = cfg.riseM || null; this.top = top; this.cover = cfg.cover ?? 1; this.mesh = new THREE.Mesh(g, m); this.mesh.name = 'Sea of cloud'; this.mesh.frustumCulled = false; this.mesh.renderOrder = 6; this.mesh.castShadow = this.mesh.receiveShadow = false; this.mesh.raycast = () => {}; this.mesh.userData.bake = false;
    // three thin veils over the heaps: where the cloud meets a slope it ends in shreds, not in a waterline
    if (cfg.puff) for (const [up, thin] of [[14, .30], [30, .18], [48, .10]]) { const v = m.clone(); v.depthWrite = false; v.uniforms = { ...this.uniforms, uUp: { value: up }, uThin: { value: thin } }; const q = new THREE.Mesh(g, v); q.name = 'Sea of cloud veil'; q.frustumCulled = false; q.renderOrder = 6; q.raycast = () => {}; q.userData.bake = false; q.userData.engS = 1; this.mesh.add(q); }
  }

  /** Each frame: the camera, the wind's clock, the sun and the haze from the scene. */
  tick(dt, camera, { sunDir, fogColor } = {}) { const U = this.uniforms; U.uT.value += Math.min(.1, dt || 0); U.uCam.value.copy(camera.position); if (sunDir) U.uSun.value.copy(sunDir).normalize(); if (this.peak) { const d = U.uSun.value, n = Math.hypot(d.x, d.z) || 1; U.uPs.value.set(d.x / n, d.z / n, this.peak.sunDeg ? Math.tan(this.peak.sunDeg * Math.PI / 180) : Math.max(.02, d.y / n), U.uPs.value.w); } if (fogColor) U.uHaze.value.copy(fogColor); if (this.above) { const [a, b] = this.above, R = this.ride && rider.ride != null ? Math.max(0, Math.min(1, (rider.ride - this.ride[0]) / Math.max(1, this.ride[1] - this.ride[0]))) : 1, k = R * Math.max(0, Math.min(1, (camera.position.y - a) / Math.max(1, b - a))); this.mesh.visible = k > 0; if (U.uPower.value === 1) U.uPower.value = this.power; U.uCover.value = this.cover * k * k * (3 - 2 * k); } if (this.rise) { const [a, b, to] = this.rise; U.uTop.value = this.top + (to - this.top) * Math.max(0, Math.min(1, (camera.position.y - a) / Math.max(1, b - a))); } }

  setNight(on) { this.uniforms.uPower.value = on ? .12 : 1; }

  dispose() { this.mesh.children.forEach((q) => q.material.dispose()); this.mesh.removeFromParent(); this.mesh.geometry.dispose(); this.mesh.material.dispose(); }
}
