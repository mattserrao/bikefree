// The engine's surface textures, drawn on the graphics card as the ride loads (nothing to download): basalt, black sand,
// turf, gravel, asphalt and forest from above, each a height field first, its colour, normals, roughness and hollows after.
import * as THREE from '../../vendor/three.js';
import { buildAhead } from '../world/toolbox/core/shader-gate.js';

const LIB = /* glsl */`
precision highp float; varying vec2 vUv;
uint ih(uvec3 v){ v = v * 1664525u + 1013904223u; v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y; v ^= v >> 16u; v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y; return v.x ^ v.z; }
float H(ivec2 i, int p, int s){ i = ((i % p) + p) % p; return float(ih(uvec3(i, s)) >> 8u) / 16777215.; }
float vn(vec2 u, int p, int s){ u *= float(p); ivec2 i = ivec2(floor(u)); vec2 f = fract(u); f = f * f * f * (f * (f * 6. - 15.) + 10.); return mix(mix(H(i, p, s), H(i + ivec2(1, 0), p, s), f.x), mix(H(i + ivec2(0, 1), p, s), H(i + ivec2(1), p, s), f.x), f.y); }
float fbm(vec2 u, int p, int o, int s){ float a = .5, r = 0., t = 0.; for (int k = 0; k < o; k++) { r += a * vn(u, p, s + k); t += a; a *= .5; p *= 2; } return r / t; }
// nearest cell: x F1, y F2 - F1, z cell value, w tilt plane
vec4 cell(vec2 u, int p, int s, float jit){ u *= float(p); ivec2 i = ivec2(floor(u)); vec2 f = fract(u); float a = 9., b = 9., id = 0., pl = 0.;
  for (int y = -1; y < 2; y++) for (int x = -1; x < 2; x++) { ivec2 c = i + ivec2(x, y); vec2 q = vec2(x, y) + .5 + jit * (vec2(H(c, p, s), H(c, p, s + 1)) - .5) - f; float d = length(q); if (d < a) { b = a; a = d; id = H(c, p, s + 2); float t = H(c, p, s + 3) * 6.283; pl = dot(q, vec2(cos(t), sin(t))); } else if (d < b) b = d; }
  return vec4(a, b - a, id, pl); }
vec2 warp(vec2 u, int p, float k, int s){ return u + k * (vec2(fbm(u, p, 3, s), fbm(u, p, 3, s + 9)) - .5); }
`;
const HEIGHT = /* glsl */`${LIB} uniform int uLayer, uKind;
float stones(vec2 u, int p, int s, float r, out float id){ vec4 c = cell(warp(u, p, .25 / float(p), s + 40), p, s, .8); id = c.z; float e = smoothstep(0., .34, c.y); return sqrt(e) * (.45 + .55 * c.z) * step(1. - r, H(ivec2(int(c.z * 9999.), 3), 100000, s)); }
void main(){ vec2 u = vUv; float h = 0., m = 0., id;
  if (uLayer == 0 && uKind == 1) { // bedded: courses of stone, broken along the bed
    vec2 q = warp(u, 3, .05, 1); float b = q.y * 7. + (fbm(u, 4, 3, 2) - .5) * 1.3, fb = fract(b), id2 = floor(b); float jnt = cell(vec2(q.x + H(ivec2(int(id2), 1), 7, 3) , id2 / 7.) , 7, 40, .9).y; float n = H(ivec2(int(id2), 3), 7, 8); h = .30 + .38 * n * smoothstep(0., .10, fb) * smoothstep(1., .86, fb) + (fbm(u, 7, 7, 50) - .5) * .55; h -= .16 * (1. - smoothstep(0., .05, jnt)) * step(.35, n); h += .045 * sin(fb * 18.85) * smoothstep(.5, .75, fbm(u, 5, 3, 77)); m = n * .6 + fbm(u, 9, 4, 12) * .4; }
  else if (uLayer == 0 && uKind == 2) { // granite: big smooth blocks, few joints
    vec2 q = warp(u, 3, .10, 1); vec4 a = cell(q, 3, 10, .95), b = cell(warp(u, 7, .03, 4), 8, 16, .95); h = .5 + a.w * .34 + b.w * .10 + (fbm(u, 6, 7, 50) - .5) * .42 + (fbm(u, 90, 3, 55) - .5) * .12; h -= .20 * (1. - smoothstep(0., .03, a.y)) + .07 * (1. - smoothstep(0., .03, b.y)) * smoothstep(.45, .6, fbm(u, 4, 3, 91)); m = a.z * .4 + fbm(u, 60, 3, 9) * .6; }
  else if (uLayer == 0 && uKind == 3) { // schist and gneiss: tilted slabs that break off in blocks, each its own way; the leaves show here and there only (even bands all over read as combed cloth)
    vec2 q = warp(u, 3, .10, 1); vec4 a = cell(vec2(q.x, q.y), 4, 10, .95), c = cell(warp(u, 9, .035, 4), 10, 16, .95); float b = q.y * 16. + q.x * 5. + (fbm(u, 3, 4, 2) - .5) * 3. + a.z * 5., leaf = smoothstep(.52, .70, fbm(u, 5, 3, 9));
    h = .50 + a.w * .34 + c.w * .15 + (fbm(u, 6, 7, 50) - .5) * .60 + (fbm(u, 70, 3, 55) - .5) * .12; h += .055 * sin(b * 6.283) * leaf; h -= .16 * (1. - smoothstep(0., .035, a.y)) + .06 * (1. - smoothstep(0., .04, c.y)) * smoothstep(.42, .6, fbm(u, 4, 3, 91)); m = a.z * .45 + c.z * .15 + fbm(u, 9, 4, 12) * .4; }
  else if (uLayer == 0 && uKind == 4) { // limestone: pale, pitted, runnelled
    vec2 q = warp(u, 4, .08, 1); vec4 a = cell(q, 4, 10, .95); float run = fbm(vec2(u.x, u.y * .0) + (fbm(u, 5, 3, 3) - .5) * .06, 30, 3, 8); h = .5 + a.w * .20 + (fbm(u, 6, 7, 50) - .5) * .74 + (run - .5) * .26 + .06 * sin(u.y * 44. + fbm(u, 4, 3, 5) * 9.); h -= .05 * (1. - smoothstep(0., .04, a.y)); float p = cell(u, 24, 60, .95).x; h -= .06 * (1. - smoothstep(.10, .34, p)) * smoothstep(.45, .62, fbm(u, 5, 3, 70)); m = a.z * .4 + run * .6; }
  else if (uLayer == 0) { vec2 q = warp(u, 4, .09, 1); vec4 a = cell(q, 4, 10, .95), b = cell(warp(u, 9, .035, 2), 11, 20, .95), c = cell(u, 31, 30, .95);
    h = .52 + a.w * .30 + b.w * .16 + c.w * .05; float br = smoothstep(.42, .62, fbm(u, 5, 3, 90)); h -= .17 * (1. - smoothstep(0., .035, a.y)) * br + .06 * (1. - smoothstep(0., .05, b.y)) * (1. - br); h += (fbm(u, 8, 7, 50) - .5) * .62 + (fbm(u, 64, 4, 55) - .5) * .16; float v = cell(u, 90, 60, .9).x; h -= .05 * (1. - smoothstep(.12, .3, v)) * smoothstep(.45, .6, fbm(u, 6, 3, 70)); m = a.z * .5 + b.z * .5; }
  else if (uLayer == 1) { vec2 q = warp(u, 3, .10, 1); float r = sin((q.y * 11. + .35 * sin(q.x * 6.283 * 2.)) * 6.283); r = r * .5 + .5; h = .4 + .20 * pow(r, 1.6) * smoothstep(.35, .6, fbm(u, 3, 3, 8)) + (fbm(u, 5, 4, 3) - .5) * .35 + (vn(u, 512, 5) - .5) * .06 + (vn(u, 256, 6) - .5) * .05; float p = stones(u, 34, 90, .05, id); h += p * .28; m = p; }
  else if (uLayer == 2) { h = fbm(u, 7, 6, 1) * .55; for (int k = 0; k < 5; k++) { float t = float(k) * 1.31 + .4; int P = 46 + k * 9; vec2 q = u * float(P); vec2 g = vec2(cos(t), sin(t)); vec2 w = u + .006 * vec2(vn(u, 23, k + 60), vn(u, 23, k + 70)); vec4 c = cell(w, P, 80 + k * 5, .95); h = max(h, (.20 + .5 * c.z) * smoothstep(.55, .0, c.x)); } h += (fbm(u, 60, 5, 12) - .5) * .7; m = fbm(u, 5, 4, 30); }
  else if (uLayer == 3) { float a, b, c; float A = stones(u, 19, 10, .16, a), B = stones(u + .13, 44, 20, .5, b), C = stones(u + .41, 96, 30, .95, c); h = .12 + C * .28; m = c; if (B * .5 + .08 > h) { h = B * .5 + .08; m = b; } if (A * .85 > h) { h = A * .85; m = a; } h += (fbm(u, 40, 3, 5) - .5) * .06; }
  else if (uLayer == 4) { vec4 a = cell(u, 110, 10, .95), b = cell(u + .3, 190, 20, .95); float A = smoothstep(.02, .45, a.y) * step(.45, a.z), B = smoothstep(.02, .45, b.y); h = .38 + .34 * A * (.6 + .4 * a.z) + .16 * B * (1. - A) + (fbm(u, 5, 5, 4) - .5) * .22; m = A * a.z; }
  else if (uLayer == 6) { vec2 g = u * vec2(14., 14.); float row = floor(g.y); g.x += .5 * mod(row, 2.); vec2 c = floor(g), f = fract(g) - .5; f += .10 * (vec2(H(ivec2(c), 14, 3), H(ivec2(c), 14, 4)) - .5); float e = pow(pow(abs(f.x) * 2.05, 5.) + pow(abs(f.y) * 2.05, 5.), .2); id = H(ivec2(c), 14, 5); h = .18 + (.42 + .2 * id) * smoothstep(1.02, .62, e) + (fbm(u, 40, 4, 5) - .5) * .16; m = id * smoothstep(1.0, .9, e); }
  else if (uLayer == 7) { float a, b; float A = stones(u, 26, 10, .30, a), B = stones(u + .2, 60, 20, .55, b); h = .3 + (fbm(u, 6, 7, 1) - .5) * .5; m = 0.; if (B * .22 + .30 > h) { h = B * .22 + .30; m = .3 + b * .3; } if (A * .5 + .1 > h) { h = A * .5 + .1; m = .5 + .5 * a; } }
  else if (uLayer == 8) { h = .5 + (fbm(u, 5, 6, 1) - .5) * .35 + (fbm(u, 70, 3, 2) - .5) * .12; float ck = cell(warp(u, 6, .08, 3), 5, 30, .95).y; h -= .10 * (1. - smoothstep(0., .02, ck)) * smoothstep(.55, .7, fbm(u, 4, 3, 9)); m = fbm(u, 3, 5, 20); }
  else if (uLayer == 9) { vec2 q = warp(u, 10, .010, 1); float y = q.y * 12., r0 = floor(y); float w = 5. + floor(H(ivec2(int(r0), 1), 12, 2) * 3.); float x = q.x * w + H(ivec2(int(r0), 2), 12, 3); vec2 c = vec2(mod(floor(x), w), r0), f = vec2(fract(x), fract(y)); float ex = min(f.x, 1. - f.x) / w * 12., ey = min(f.y, 1. - f.y); id = H(ivec2(c), 97, 5); h = .22 + (.34 + .22 * id) * smoothstep(.03, .16, min(ex, ey)) + (fbm(u, 24, 5, 5) - .5) * .30; m = id * smoothstep(.02, .10, min(ex, ey)); }
  else { vec2 q = warp(u, 9, .05, 1); vec4 a = cell(q, 9, 10, .9), b = cell(warp(u, 17, .03, 3), 19, 20, .9); float A = sqrt(max(0., 1. - a.x * a.x * 1.7)), B = sqrt(max(0., 1. - b.x * b.x * 1.9)); h = max(A * (.55 + .45 * a.z), B * (.35 + .4 * b.z)) + (fbm(u, 40, 4, 5) - .5) * .34; m = A > B ? a.z : b.z; }
  gl_FragColor = vec4(h, m, fbm(u, 3, 5, 200), fbm(u, 24, 4, 210)); }`;
const ALBEDO = /* glsl */`${LIB} uniform int uLayer, uKind; uniform sampler2D uH;
void main(){ vec4 s = texture2D(uH, vUv); float h = s.r, m = s.g, n = s.b, f = s.a; vec3 c;
  float av = textureLod(uH, vUv, 5.).r, cav = clamp((h - av) * 2.2 + .5, 0., 1.);
  if (uLayer == 0 && uKind > 0) { c = mix(vec3(.20), vec3(.52), clamp(m * .55 + cav * .6, 0., 1.)); c *= mix(vec3(1.), vec3(1.12, .96, .78), smoothstep(.5, .72, n) * .8); c *= mix(vec3(1.), vec3(.62, .62, .60), smoothstep(.55, .72, f) * .6); c *= .50 + .75 * cav; }
  else if (uLayer == 0) { c = mix(vec3(.062, .062, .068), vec3(.150, .142, .136), clamp(m * .6 + cav * .6, 0., 1.)); c = mix(c, vec3(.17, .095, .058), smoothstep(.52, .75, n) * .55); c = mix(c, vec3(.30, .30, .25), smoothstep(.60, .70, f) * smoothstep(.5, .7, cav) * .55); c *= .55 + .7 * cav; }
  else if (uLayer == 1) { c = mix(vec3(.013, .0125, .0135), vec3(.030, .028, .028), cav); c += .055 * step(.955, vn(vUv, 512, 77)) + vec3(.030, .034, .010) * step(.96, vn(vUv, 400, 78)); c = mix(c, vec3(.055, .052, .050), step(.05, m) * m); }
  else if (uLayer == 2) { c = mix(vec3(.052, .070, .018), vec3(.135, .175, .040), cav); c = mix(c, vec3(.20, .175, .070), smoothstep(.52, .72, n) * .6 * cav); c = mix(c, vec3(.060, .042, .026), smoothstep(.42, .2, h)); c *= .75 + .5 * f; }
  else if (uLayer == 3) { c = mix(vec3(.060, .058, .060), vec3(.19, .175, .165), m); c = mix(c, vec3(.15, .10, .075), step(.90, m) * .7); c *= .42 + .75 * smoothstep(.05, .5, h); }
  else if (uLayer == 4) { c = mix(vec3(.040, .040, .042), vec3(.096, .094, .092), m * smoothstep(.4, .7, h)); c *= .8 + .45 * n; }
  else if (uLayer == 6) { c = mix(vec3(.10, .098, .094), vec3(.27, .255, .24), m) * (.45 + .75 * smoothstep(.2, .6, h)); }
  else if (uLayer == 7) { c = mix(vec3(.17, .125, .085), vec3(.30, .235, .165), cav); c = mix(c, vec3(.34, .31, .27), step(.05, m) * m); c *= .8 + .4 * f; }
  else if (uLayer == 8) { c = vec3(.5) * (.80 + .34 * m + .10 * (f - .5)); }
  else if (uLayer == 9) { c = mix(vec3(.34, .33, .31), mix(vec3(.38), vec3(.56, .54, .50), m), smoothstep(.02, .1, m)) * (.55 + .7 * cav); }
  else { c = mix(vec3(.026, .052, .012), vec3(.075, .122, .026), m * .7 + f * .4); c = mix(c, vec3(.115, .130, .030), step(.88, m) * .6); c *= .25 + 1.05 * smoothstep(.15, .95, h); }
  gl_FragColor = vec4(sqrt(clamp(c, 0., 1.)), clamp(h, 0., 1.)); }`;
const NORMAL = /* glsl */`${LIB} uniform int uLayer; uniform sampler2D uH; uniform float uK;
void main(){ vec2 e = vec2(1. / 1024., 0.); float a = texture2D(uH, vUv - e.xy).r, b = texture2D(uH, vUv + e.xy).r, c = texture2D(uH, vUv - e.yx).r, d = texture2D(uH, vUv + e.yx).r, h = texture2D(uH, vUv).r;
  vec3 n = normalize(vec3((a - b) * uK, (c - d) * uK, 1.)); float ao = 1.; for (int k = 2; k < 7; k++) ao -= max(0., textureLod(uH, vUv, float(k)).r - h) * .62;
  float r = uLayer == 0 ? .74 + .2 * h : uLayer == 1 ? .82 : uLayer == 2 ? .88 : uLayer == 3 ? .72 + .2 * h : uLayer == 4 ? .92 - .22 * h : uLayer == 6 ? .78 - .25 * h : uLayer == 8 ? .84 : .9;
  gl_FragColor = vec4(n.xy * .5 + .5, r, clamp(ao, .12, 1.)); }`;
const NOISE = /* glsl */`${LIB} void main(){ vec4 c = cell(warp(vUv, 8, .06, 4), 14, 5, .95), d = cell(warp(vUv, 16, .03, 7), 37, 9, .95); float lace = (1. - smoothstep(.0, .16, c.y)) * .7 + (1. - smoothstep(0., .2, d.y)) * .55; gl_FragColor = vec4(fbm(vUv, 4, 6, 1), fbm(vUv, 8, 6, 31), clamp(lace * (.5 + fbm(vUv, 20, 4, 3)), 0., 1.), fbm(vUv, 32, 5, 61)); }`;

/** Draws them all. → { alb, nrm (texture arrays), noise, noisePx, dispose() }. later: the textures are there at once but drawn when their shaders
 *  are built, and the noise read back without waiting on the graphics card: noisePx and the pictures are there once `ready` (a promise) is kept. */
export function makeTextures(renderer, S = 1024, { kind = 0, layers = 6, later = false, aniso = 8 } = {}) {
  const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), scene = new THREE.Scene(), quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); quad.frustumCulled = false; scene.add(quad);
  const mat = (fragmentShader, uniforms = {}) => new THREE.ShaderMaterial({ vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader, uniforms, depthTest: false, depthWrite: false });
  const opt = { depthBuffer: false, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter };
  const hrt = new THREE.WebGLRenderTarget(S, S, { ...opt, type: THREE.HalfFloatType }), arr = () => { const t = new THREE.WebGLArrayRenderTarget(S, S, layers, opt); t.texture.anisotropy = aniso; return t; };
  const A = arr(), N = arr(), noise = new THREE.WebGLRenderTarget(512, 512, opt);
  const L = { value: 0 }, Kd = { value: kind }, H = { value: hrt.texture }, K = { value: 1 }, mh = mat(HEIGHT, { uLayer: L, uKind: Kd }), ma = mat(ALBEDO, { uLayer: L, uH: H, uKind: Kd }), mn = mat(NORMAL, { uLayer: L, uH: H, uK: K }), mo = mat(NOISE);
  const draw = (m, t, l) => { quad.material = m; renderer.setRenderTarget(t, l); renderer.render(scene, cam); };
  const paint = () => { const keep = renderer.getRenderTarget(); [24, 12, 9, 14, 3.2, 30, 16, 13, 6, 18].slice(0, layers).forEach((k, i) => { L.value = i; K.value = (k * S) / 1024; draw(mh, hrt); draw(ma, A, i); draw(mn, N, i); }); draw(mo, noise); renderer.setRenderTarget(keep); };
  const tidy = () => { for (const m of [mh, ma, mn, mo]) m.dispose(); hrt.dispose(); quad.geometry.dispose(); }, px = new Uint8Array(512 * 512 * 4), out = { alb: A.texture, nrm: N.texture, noise: noise.texture, noisePx: px, ready: Promise.resolve(), dispose() { this.gone = true; A.dispose(); N.dispose(); noise.dispose(); } };
  /** Each layer's mean colour as the ground's shader wants it (squared: light, not paint; never quite black) → [[r, g, b] …], read from the smallest level. */
  const means = async () => { const t = new THREE.WebGLRenderTarget(layers, 1, { depthBuffer: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }), m = mat('precision highp float; uniform highp sampler2DArray uA; void main(){ gl_FragColor = vec4(textureLod(uA, vec3(.5, .5, floor(gl_FragCoord.x)), 12.).rgb, 1.); }', { uA: { value: A.texture } }), q = new Uint8Array(layers * 4), keep = renderer.getRenderTarget(); draw(m, t); renderer.setRenderTarget(keep); await renderer.readRenderTargetPixelsAsync(t, 0, 0, layers, 1, q); t.dispose(); m.dispose(); return Array.from({ length: layers }, (_, i) => [0, 1, 2].map((c) => Math.max(.004, (q[i * 4 + c] / 255) ** 2))); };
  if (!later) { paint(); tidy(); renderer.readRenderTargetPixels(noise, 0, 0, 512, 512, px); return out; }
  for (const t of [A, N, noise]) renderer.initRenderTarget(t); out.ready = (async () => { await buildAhead(renderer, scene, cam, quad, [mh, ma, mn, mo], hrt).wait(); if (out.gone) return; paint(); out.means = await means(); if (out.gone) return; tidy(); await renderer.readRenderTargetPixelsAsync(noise, 0, 0, 512, 512, px); })(); return out;
}
