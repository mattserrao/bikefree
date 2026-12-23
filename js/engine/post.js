// The showcase's picture: drawn in high range with hardware edges, then hollows darkened (ambient occlusion), glare, and one
// last pass for exposure, tone, colour and sharpness. No temporal smoothing, so nothing smears behind the rider.
import * as THREE from '../../vendor/three.js';
import { buildAhead } from '../world/toolbox/core/shader-gate.js';
const V = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }';
// (AO is drawn at half size: its pixels' centres lie exactly between four of the depth's, so a plain lookup took a point and its neighbour from the same one
// on some rows, the ground there seemed to stand upright and a dark band lay across the foot of the screen; every point is read at a depth pixel's own centre)
const AO = `precision highp float; varying vec2 vUv; uniform highp sampler2D uDepth; uniform vec2 uPx, uTan; uniform float uN, uF, uRev;
  float lin(float d){ if (uRev > .5) d = 1. - d; return uN * uF / (uF - d * (uF - uN)); } vec3 P(vec2 u){ u = (floor(u / uPx) + .5) * uPx; float z = lin(textureLod(uDepth, u, 0.).r); return vec3((u * 2. - 1.) * uTan * z, -z); }
  void main(){ vec2 v = vUv + uPx * .25; vec3 p = P(v); float z = -p.z; if (z > 160.) { gl_FragColor = vec4(1., z, 0., 1.); return; } vec3 r = P(v + vec2(uPx.x, 0.)) - p, l = p - P(v - vec2(uPx.x, 0.)), t = P(v + vec2(0., uPx.y)) - p, b = p - P(v - vec2(0., uPx.y)); vec3 n = normalize(cross(abs(r.z) < abs(l.z) ? r : l, abs(t.z) < abs(b.z) ? t : b));
    float ph = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) * 6.2831, R = clamp(z * .06, .55, 2.6), o = 0.; for (int i = 0; i < 12; i++) { float f = (float(i) + .5) / 12., a = float(i) * 2.39996 + ph; vec2 u = v + vec2(cos(a), sin(a)) * f * R / (uTan * z) * .5; vec3 q = P(u) - p; float d = length(q); o += max(0., dot(q / max(d, 1e-4), n) - .08) * smoothstep(R * 1.6, R * .3, d); }
    gl_FragColor = vec4(mix(clamp(1. - o / 12. * 2.3, 0., 1.), 1., smoothstep(90., 160., z)), z, 0., 1.); }`;
const BLUR = `precision highp float; varying vec2 vUv; uniform sampler2D uT; uniform vec2 uD; void main(){ vec4 c = textureLod(uT, vUv, 0.); float s = c.r, w = 1.; for (int i = -3; i < 4; i++) { if (i == 0) continue; vec4 q = textureLod(uT, vUv + uD * float(i), 0.); float k = exp(-abs(q.g - c.g) * 14. / c.g) * (1. - abs(float(i)) * .2); s += q.r * k; w += k; } gl_FragColor = vec4(s / w, c.g, 0., 1.); }`;
const DOWN = `precision highp float; varying vec2 vUv; uniform sampler2D uT; uniform vec2 uD; uniform float uFirst; vec3 S(float x, float y){ vec3 c = textureLod(uT, vUv + vec2(x, y) * uD, 0.).rgb; return uFirst > .5 ? min(c, vec3(160.)) / (1. + dot(min(c, vec3(160.)), vec3(.02))) : c; }
  void main(){ vec3 c = S(0., 0.) * .125 + (S(-1., -1.) + S(1., -1.) + S(-1., 1.) + S(1., 1.)) * .125 + (S(-2., 0.) + S(2., 0.) + S(0., -2.) + S(0., 2.)) * .0625 + (S(-2., -2.) + S(2., -2.) + S(-2., 2.) + S(2., 2.)) * .03125; gl_FragColor = vec4(max(c, 0.), 1.); }`;
const UP = `precision highp float; varying vec2 vUv; uniform sampler2D uT, uB; uniform vec2 uD; vec3 S(float x, float y){ return textureLod(uT, vUv + vec2(x, y) * uD, 0.).rgb; } void main(){ vec3 c = S(0., 0.) * .25 + (S(-1., 0.) + S(1., 0.) + S(0., -1.) + S(0., 1.)) * .125 + (S(-1., -1.) + S(1., -1.) + S(-1., 1.) + S(1., 1.)) * .0625; gl_FragColor = vec4(mix(textureLod(uB, vUv, 0.).rgb, c, .62), 1.); }`;
const FINAL = `precision highp float; varying vec2 vUv; uniform sampler2D uT, uAO, uBloom, uLum; uniform vec2 uPx; uniform float uExp, uTime, uSat, uCon; uniform vec3 uLo, uHi; uniform float uAuto, uKey;
  vec3 tone(vec3 x){ const float P = 1., a = 1.02, m = .22, l = .36, c = 1.32, b = 0.; float l0 = (P - m) * l / a, S0 = m + l0, S1 = m + a * l0, C2 = a * P / (P - S1); vec3 w0 = 1. - smoothstep(0., m, x), w2 = step(m + l0, x), w1 = 1. - w0 - w2; return (m * pow(x / m, vec3(c)) + b) * w0 + (m + a * (x - m)) * w1 + (P - (P - S1) * exp(-C2 / P * (x - S0))) * w2; }
  void main(){ vec3 c = textureLod(uT, vUv, 0.).rgb; vec3 n = textureLod(uT, vUv + vec2(0., uPx.y), 0.).rgb, s = textureLod(uT, vUv - vec2(0., uPx.y), 0.).rgb, e = textureLod(uT, vUv + vec2(uPx.x, 0.), 0.).rgb, w = textureLod(uT, vUv - vec2(uPx.x, 0.), 0.).rgb;
    vec3 q = c / (1. + c), av = (n / (1. + n) + s / (1. + s) + e / (1. + e) + w / (1. + w)) * .25; q = clamp(q + clamp((q - av) * .38, -.035, .035), 0., .9999); c = q / (1. - q);
    float ao = textureLod(uAO, vUv, 0.).r, lum = dot(c, vec3(.2126, .7152, .0722)); c *= mix(vec3(1.), pow(vec3(ao), vec3(1.0, .98, .94)), .88); vec3 bl = textureLod(uBloom, vUv, 0.).rgb; c = mix(c, bl, .055); c *= uExp * (uAuto > 0. ? clamp(pow(uKey / max(texelFetch(uLum, ivec2(0), 0).r * uExp, 1e-3), uAuto), .55, 2.6) : 1.);
    // warm light, cool shade; a little of a highlight's colour spills to white
    float L = dot(c, vec3(.2126, .7152, .0722)); c = mix(c * uLo, c * uHi, smoothstep(.04, .55, L)); c = max(vec3(0.), mix(vec3(L), c, uSat)); float pk = max(c.r, max(c.g, c.b)); c = mix(c, vec3(pk), smoothstep(1.2, 9., pk) * .55);
    c = tone(c); c = mix(c, c * c * (3. - 2. * c), (uCon - 1.) * 4.); vec2 v = vUv - .5; c *= 1. - dot(v, v) * .34; c = mix(c * 12.92, 1.055 * pow(max(c, vec3(.0031308)), vec3(1. / 2.4)) - .055, step(.0031308, c));
    c += (fract(52.9829189 * fract(dot(gl_FragCoord.xy + uTime * 60., vec2(.06711056, .00583715)))) - .5) / 200.; gl_FragColor = vec4(c, 1.); }`;

const LUM = `precision highp float; varying vec2 vUv; uniform sampler2D uT, uPrev; uniform float uK; void main(){ float s = 0., w = 0.; for (int j = 0; j < 9; j++) for (int i = 0; i < 9; i++) { vec2 u = (vec2(i, j) + .5) / 9.; float k = u.y < .72 ? 1. : .35; s += k * log(1e-4 + dot(textureLod(uT, u, 0.).rgb, vec3(.2126, .7152, .0722))); w += k; } float n = exp(s / w); float p = texelFetch(uPrev, ivec2(0), 0).r; gl_FragColor = vec4(p > 0. ? mix(p, n, uK) : n, 0., 0., 1.); }`;
export class Picture {
  constructor(renderer, { samples = 4 } = {}) {
    this.r = renderer; this.samples = samples; this.scene = new THREE.Scene(); this.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); this.quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); this.quad.frustumCulled = false; this.scene.add(this.quad);
    const m = (fragmentShader, u) => new THREE.ShaderMaterial({ vertexShader: V, fragmentShader, uniforms: Object.fromEntries(Object.entries(u).map(([k, v]) => [k, { value: v }])), depthTest: false, depthWrite: false }), v2 = () => new THREE.Vector2();
    this.m = { lum: m(LUM, { uT: null, uPrev: null, uK: 1 }), ao: m(AO, { uDepth: null, uPx: v2(), uTan: v2(), uN: 1, uF: 1, uRev: 0 }), blur: m(BLUR, { uT: null, uD: v2() }), down: m(DOWN, { uT: null, uD: v2(), uFirst: 0 }), up: m(UP, { uT: null, uB: null, uD: v2() }), final: m(FINAL, { uT: null, uAO: null, uBloom: null, uPx: v2(), uExp: .4, uTime: 0, uLum: null, uAuto: 0, uKey: .17, uSat: 1.1, uCon: 1, uLo: new THREE.Vector3(1, 1, 1), uHi: new THREE.Vector3(1, 1, 1) }) };
  }
  /** The passes' shaders started ahead, as they will be drawn: → { ready }. */
  ahead() { const r = this.r, { final, ...m } = this.m, t = new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, depthBuffer: false }); r.toneMapping = THREE.NoToneMapping; const a = buildAhead(r, this.scene, this.cam, this.quad, Object.values(m), t), b = buildAhead(r, this.scene, this.cam, this.quad, [final]); t.dispose(); return { get ready() { return a.ready && b.ready; } }; }
  setSize(w, h) {
    w = Math.max(4, Math.round(w)); h = Math.max(4, Math.round(h)); if (this.w === w && this.h === h) return; this.free(); this.w = w; this.h = h;
    const o = { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }, t = (d, x = {}) => new THREE.WebGLRenderTarget(Math.max(1, w >> d), Math.max(1, h >> d), { ...o, ...x });
    this.main = t(0, { samples: this.samples, depthBuffer: true, depthTexture: new THREE.DepthTexture(w, h, this.r.capabilities.reversedDepthBuffer ? THREE.FloatType : THREE.UnsignedIntType) }); this.a = [t(1), t(1)]; this.d = [1, 2, 3, 4, 5, 6].map((k) => t(k)); this.u = [1, 2, 3, 4, 5].map((k) => t(k));
  }
  _q(m, t) { this.quad.material = m; this.r.setRenderTarget(t); this.r.render(this.scene, this.cam); }
  render(scene, camera, time) {
    const { r, m, w, h } = this, auto = r.autoClear; r.toneMapping = THREE.NoToneMapping; r.setRenderTarget(this.main); r.render(scene, camera); this.info = { calls: r.info.render.calls, tris: r.info.render.triangles };
    const sh = r.shadowMap.autoUpdate; r.shadowMap.autoUpdate = false;
    let U = m.ao.uniforms; U.uDepth.value = this.main.depthTexture; U.uPx.value.set(1 / w, 1 / h); const ty = Math.tan((camera.fov * Math.PI) / 360); U.uTan.value.set(ty * camera.aspect, ty); U.uN.value = camera.near; U.uF.value = camera.far; U.uRev.value = r.capabilities.reversedDepthBuffer ? 1 : 0; if (this.noAO) { r.setRenderTarget(this.a[0]); const c0 = r.getClearColor(this._cc ||= new THREE.Color()).clone(), a0 = r.getClearAlpha(); r.setClearColor(0xffffff, 1); r.clear(); r.setClearColor(c0, a0); } else { this._q(m.ao, this.a[0]);
    U = m.blur.uniforms; U.uT.value = this.a[0].texture; U.uD.value.set(2 / w, 0); this._q(m.blur, this.a[1]); U.uT.value = this.a[1].texture; U.uD.value.set(0, 2 / h); this._q(m.blur, this.a[0]); }
    U = m.down.uniforms; let src = this.main; for (let i = 0; i < 6; i++) { U.uT.value = src.texture; U.uD.value.set(1 / src.width, 1 / src.height); U.uFirst.value = i ? 0 : 1; this._q(m.down, this.d[i]); src = this.d[i]; }
    U = m.up.uniforms; for (let i = 4; i >= 0; i--) { U.uT.value = src.texture; U.uB.value = this.d[i].texture; U.uD.value.set(1 / src.width, 1 / src.height); this._q(m.up, this.u[i]); src = this.u[i]; }
    if (m.final.uniforms.uAuto.value > 0) { this.l ||= [0, 1].map(() => new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter })); U = m.lum.uniforms; U.uT.value = this.d[4].texture; U.uPrev.value = this.l[0].texture; U.uK.value = this.adapt ?? .06; this._q(m.lum, this.l[1]); this.l.reverse(); m.final.uniforms.uLum.value = this.l[0].texture; }
    U = m.final.uniforms; U.uT.value = this.main.texture; U.uAO.value = this.a[0].texture; U.uBloom.value = src.texture; U.uPx.value.set(1 / w, 1 / h); U.uTime.value = time % 10; this._q(m.final, null);
    r.shadowMap.autoUpdate = sh; r.autoClear = auto;
  }
  free() { this.main?.depthTexture?.dispose(); for (const t of [this.main, ...(this.a || []), ...(this.d || []), ...(this.u || [])]) t?.dispose(); this.w = 0; }
  dispose() { this.free(); this.l?.forEach((t) => t.dispose()); for (const x of Object.values(this.m)) x.dispose(); this.quad.geometry.dispose(); }
}
