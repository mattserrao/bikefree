// Pyramids as they were when new: smooth pale casing in fine courses of great blocks, a gilded tip; or in steps; and, by night, a show of light that climbs their stone. [cairo, 25 Dec 2026]
//
//   scene "casedPyramids": { "list": [{ "lat", "lon", "halfM": half its base, "highM", "footM": its base, m above the sea, "steps": 6 (a stepped one; without it smooth), "color", "tip": 0–1 how much of it is gilded (.085), "show": true (takes part in the light show), "rider": true (a rider of light on the face that looks south) }],
//     "show": { "fromM", "fullM": metres of the ride over which the lights come up, "colors": [five], "k": 1 how strong }, "beams": [{ "lat", "lon", "y", "highM", "leanDeg", "azDeg", "color" }], "far": [plain silhouettes on the horizon, as in list] }
//   const P = new CasedPyramids(parent, cfg, { toLocal, where: (camera position) → the rider's metre or null, low })      P.tick(dt, camera) · P.dispose()
//   lightAt(show, s)      how far the show is up for a rider at metre s, 0–1        pure
// No model to download: every course and joint is worked out in the shader and fades before it can shimmer. One draw for all pyramids, one for the beams. Off unless a scene asks.
import * as THREE from '../../../../vendor/three.js';
import { anchor } from '../core/shader-patch.js';
import { HASH_GLSL } from '../materials/glsl-noise.js';

const smooth = (t) => { const k = Math.max(0, Math.min(1, t)); return k * k * (3 - 2 * k); };
export const lightAt = (c, s) => (c && s != null ? smooth((s - c.fromM) / Math.max(1, c.fullM - c.fromM)) : 0);
/** One pyramid's corners: positions, normals, its own metres (aP: east, up, south from the middle of its base), half its base, height, what it is (gilded share, in the show, bears the rider)        pure */
export function pyramidMesh(q) {
  const P = [], N = [], I = [], a = q.halfM, h = q.highM, face = (pts) => { const [A, B, C] = pts, u = [B[0] - A[0], B[1] - A[1], B[2] - A[2]], v = [C[0] - A[0], C[1] - A[1], C[2] - A[2]], n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], l = Math.hypot(...n), i = P.length / 3; for (const p of pts) { P.push(...p); N.push(n[0] / l, n[1] / l, n[2] / l); } for (let k = 1; k < pts.length - 1; k++) I.push(i, i + k, i + k + 1); };
  const ring = (r, y) => [[r, y, r], [r, y, -r], [-r, y, -r], [-r, y, r]];      // (seen from above against the clock: a face looks outward)
  const wall = (r0, y0, r1, y1) => { const A = ring(r0, y0), B = ring(r1, y1); for (let i = 0; i < 4; i++) { const j = (i + 1) % 4; face(r1 > .01 ? [A[i], A[j], B[j], B[i]] : [A[i], A[j], B[i]]); } };
  if (q.steps) { const n = q.steps; for (let k = 0; k < n; k++) { const r = a * (1 - k / (n + .7)), y0 = h * k / n, y1 = h * (k + 1) / n, b = r - (y1 - y0) * .26; wall(r, k ? y0 : -14, b, y1); face(ring(b, y1)); } } else { wall(a * (1 + 14 / h), -14, a, 0); const cut = 5; for (let k = 0; k < cut; k++) wall(a * (1 - k / cut), h * k / cut, a * (1 - (k + 1) / cut), h * (k + 1) / cut); }
  return { P, N, I };
}

const VERT = 'attribute vec3 aP; attribute vec4 aQ; attribute vec3 aCol; varying vec3 vP; varying vec4 vQ; varying vec3 vCol; varying vec3 vNw;';
const STONE = /* glsl */`
  float pyHigh = vP.y / vQ.y; vec3 pn = normalize(vNw); float along = abs(pn.x) > abs(pn.z) ? vP.z : vP.x, side = abs(pn.x) > abs(pn.z) ? sign(pn.x) * 2. : sign(pn.z);
  float stepped = step(5., vQ.w), ch = mix(2.15, 1.7, stepped), row = floor(vP.y / ch), fr = fract(vP.y / ch), bw = 3.4 + 1.8 * hw21(vec2(row, side)), bx = along / bw + hw21(vec2(row * 1.7, side + 9.)), col = floor(bx), fc = fract(bx);
  float px = max(fwidth(vP.y), fwidth(along)), nearK = smoothstep(1.3, .25, px), rowK = smoothstep(2.6, .5, px); float hb = hw21(vec2(col * 1.3 + side * 7., row));
  float line = max(smoothstep(.055, .0, min(fr, 1. - fr)), smoothstep(.030, .0, min(fc, 1. - fc)) * .8);
  vec3 stone = vCol * (1. + (hb - .5) * .17 * rowK) * (1. - line * .34 * nearK);
  float big = vn2(vec2(along * .021 + side * 3., vP.y * .027)), mid = vn2(vec2(along * .09, vP.y * .035 + side)), run = vn2(vec2(along * .34 + side * 5., vP.y * .018));
  stone *= .84 + .20 * big + .08 * mid + .06 * run; stone = mix(stone, stone * vec3(.86, .74, .58), .55 * smoothstep(.62, .85, run * .6 + big * .5) * (1. - pyHigh)); stone = mix(stone * vec3(.80, .72, .60), stone, smoothstep(-2., 16., vP.y + 5. * mid));
  stone = mix(stone, stone * (.80 + .4 * hb) * (1. - .5 * smoothstep(.75, 1., hw21(vec2(col, row * 3.1)))), stepped * .8 * rowK);
  float gilt = smoothstep(1. - vQ.z - .004, 1. - vQ.z + .004, pyHigh) * step(.001, vQ.z); stone = mix(stone, vec3(.86, .56, .14) * (.92 + .16 * hb * rowK), gilt);
  diffuseColor.rgb = stone;`;
const SHOW = /* glsl */`
  if (uShow > .002 && mod(vQ.w, 5.) > .5) {
    float T = uTime / 8.5, y = pyHigh * .85 + .05 * sin(along * .03 + uTime * .3), q = T - y, a = floor(q), f = smoothstep(.86, 1., fract(q)); vec3 A = uC[int(mod(a, 5.))], B = uC[int(mod(a + 1., 5.))], c = mix(A, B, f);
    float edge = exp(-pow((fract(q) - .93) / .035, 2.)), lines = pow(.5 + .5 * cos(vP.y * 6.2832 / 12.9), 24.), pulse = .5 + .5 * sin(along * .05 - uTime * 1.4 + row * .4);
    float flood = .34 + .66 * exp(-max(0., vP.y) / (vQ.y * .42)); float wash = smoothstep(.30, .85, fract(q)) * .62 + .16; vec3 L = mix(vec3(1., .80, .54) * .62, c, wash) * flood * (.62 + .22 * big) + mix(c, vec3(1., .92, .75), .5) * edge * .8 + c * lines * pulse * .55; L += vec3(1., .70, .34) * .30 * exp(-max(0., vP.y) / 16.);
    if (mod(vQ.w, 5.) > 1.5 && side == 1.) {      // the rider of light, on the face that looks south
      vec2 p = vec2(along, vP.y - vQ.y * .20) / (vQ.y * .150); float w = .035 + fwidth(p.x) * .6, d = 9., spin = uTime * 2.6; vec2 r = p - vec2(-1.05, 0.), g = p - vec2(1.05, 0.);
      d = min(d, min(abs(length(r) - .72), abs(length(g) - .72))); for (int i = 0; i < 4; i++) { float s_ = spin + float(i) * .7854; vec2 n2 = vec2(-sin(s_), cos(s_)); d = min(d, max(abs(dot(r, n2)) + .02, length(r) - .70)); d = min(d, max(abs(dot(g, n2)) + .02, length(g) - .70)); }
      vec2 bb = vec2(-.08, -.05), st = vec2(-.42, 1.05), hd = vec2(.72, 1.12), hp = vec2(-.40, 1.28), sh = vec2(.36, 2.16), hn = vec2(1.06, 1.42); vec2 fa = bb + .30 * vec2(cos(spin), -sin(spin)), fb = bb - .30 * vec2(cos(spin), -sin(spin)); vec2 ka = mix(hp, fa, .5) + vec2(.34, .22), kb = mix(hp, fb, .5) + vec2(.34, .22);
      d = min(d, min(min(pySeg(p, vec2(-1.05, 0.), bb), pySeg(p, bb, st)), min(min(pySeg(p, st, hd), pySeg(p, bb, hd)), min(pySeg(p, vec2(-1.05, 0.), st), pySeg(p, hd, vec2(1.05, 0.)))))); float body = min(min(pySeg(p, hp, sh) - .13, pySeg(p, sh, hn) - .035), min(min(pySeg(p, hp, ka) - .08, pySeg(p, ka, fa) - .05), min(pySeg(p, hp, kb) - .08, pySeg(p, kb, fb) - .05))); body = min(body, length(p - vec2(.62, 2.52)) - .22); d = min(d, max(body, 0.));
      L = mix(L, vec3(1.35, 1.08, .62), smoothstep(w, w * .35, d)); }
    L = mix(L, vec3(1., .74, .30) * (1.0 + .5 * sin(uTime * 1.1)), gilt); totalEmissiveRadiance += L * mix(vec3(1.), stone * 1.25, .72) * uShow * uK;
  }`;

export class CasedPyramids {
  constructor(parent, cfg, { toLocal, where = null, low = false }) {
    this.cfg = cfg; this.where = where; this.group = new THREE.Group(); this.group.name = 'Cased pyramids'; this.group.userData.bake = false; parent.add(this.group); const P = [], N = [], I = [], O = [], Q = [], C = [], c = new THREE.Color(); this.U = { uShow: { value: 0 }, uTime: { value: 0 }, uK: { value: cfg.show?.k ?? 1 }, uC: { value: (cfg.show?.colors || ['#ffae42', '#f2683c', '#d8406a', '#2f9fc0', '#ffd27a']).map((h) => new THREE.Color(h)) } };
    for (const q of [...cfg.list, ...(cfg.far || [])]) { const m = pyramidMesh(q), at = toLocal(q.lat, q.lon), n0 = P.length / 3; c.set(q.color || '#efe0c0'); for (let i = 0; i < m.P.length; i += 3) { P.push(m.P[i] + at.x, m.P[i + 1] + q.footM, m.P[i + 2] + at.z); O.push(m.P[i], m.P[i + 1], m.P[i + 2]); Q.push(q.halfM, q.highM, q.tip ?? (q.steps ? 0 : .085), (q.show ? (q.rider ? 2 : 1) : 0) + (q.steps ? 5 : 0)); C.push(c.r, c.g, c.b); } N.push(...m.N); for (const i of m.I) I.push(i + n0); }
    const g = new THREE.BufferGeometry(), put = (n, a, k) => g.setAttribute(n, new THREE.Float32BufferAttribute(a, k)); put('position', P, 3); put('normal', N, 3); put('aP', O, 3); put('aQ', Q, 4); put('aCol', C, 3); g.setIndex(I); g.computeBoundingSphere();
    const m = this.material = new THREE.MeshStandardMaterial({ roughness: .82, metalness: 0 }); m.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, this.U); s.vertexShader = s.vertexShader.replace(anchor('#include <common>'), `#include <common>\n${VERT}`).replace(anchor('#include <begin_vertex>'), '#include <begin_vertex>\nvP = aP; vQ = aQ; vCol = aCol; vNw = normal;');
      s.fragmentShader = s.fragmentShader.replace(anchor('#include <common>'), `#include <common>\nvarying vec3 vP; varying vec4 vQ; varying vec3 vCol; varying vec3 vNw; uniform float uShow, uTime, uK; uniform vec3 uC[5];\n${HASH_GLSL}\nfloat pySeg(vec2 p, vec2 a, vec2 b) { vec2 q = p - a, e = b - a; return length(q - e * clamp(dot(q, e) / dot(e, e), 0., 1.)); }`)
        .replace(anchor('#include <color_fragment>'), `#include <color_fragment>\n${STONE}`).replace(anchor('#include <roughnessmap_fragment>'), '#include <roughnessmap_fragment>\nroughnessFactor = mix(roughnessFactor, .34, gilt);').replace(anchor('#include <emissivemap_fragment>'), `#include <emissivemap_fragment>\n${SHOW}`); };
    m.customProgramCacheKey = () => 'bf-cased-pyramids-1'; const mesh = this.mesh = new THREE.Mesh(g, m); mesh.name = 'Cased pyramids'; mesh.castShadow = false; mesh.receiveShadow = false; mesh.userData.bake = false; this.group.add(mesh);
    if (cfg.beams?.length) this._beams(cfg.beams, toLocal, low);
  }
  /** searchlights: thin cones of lit air, additive, each swaying slowly */
  _beams(list, toLocal, low) {
    const S = low ? 7 : 12, P = [], K = [], D = [], O = [], C = [], I = [], c = new THREE.Color(); list.forEach((b, i) => { const at = toLocal(b.lat, b.lon), n0 = P.length / 3; c.set(b.color || '#ffdca0'); for (let k = 0; k <= S; k++) for (const v of [0, 1]) { const a = k / S * Math.PI * 2, r = v ? 13 : 1.1; P.push(Math.cos(a) * r, v * (b.highM || 420), Math.sin(a) * r); K.push(v, Math.cos(a), Math.sin(a)); D.push((b.leanDeg || 0) * Math.PI / 180, (b.azDeg || 0) * Math.PI / 180, i * 1.7); O.push(at.x, b.y, at.z); C.push(c.r, c.g, c.b); } for (let k = 0; k < S; k++) { const a = n0 + k * 2; I.push(a, a + 1, a + 2, a + 2, a + 1, a + 3); } });
    const g = new THREE.BufferGeometry(), put = (n, a, k) => g.setAttribute(n, new THREE.Float32BufferAttribute(a, k)); put('position', P, 3); put('aK', K, 3); put('aD', D, 3); put('aO', O, 3); put('aCol', C, 3); g.setIndex(I);
    const m = new THREE.ShaderMaterial({ uniforms: this.U, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, vertexShader: `attribute vec3 aK, aD, aO, aCol; uniform float uTime; varying vec3 vC; varying float vH, vF;
      void main() { float l = aD.x + .07 * sin(uTime * .23 + aD.z), z = aD.y + .22 * sin(uTime * .17 + aD.z * 2.); vec3 p = position, n = vec3(aK.y, 0., aK.z); float c = cos(l), s = sin(l), ca = cos(z), sa = sin(z); p = vec3(p.x, p.y * c - p.z * s, p.y * s + p.z * c); n = vec3(n.x, -n.z * s, n.z * c); p = vec3(p.x * ca + p.z * sa, p.y, -p.x * sa + p.z * ca); n = vec3(n.x * ca + n.z * sa, n.y, -n.x * sa + n.z * ca);
        vec4 w = modelMatrix * vec4(p + aO, 1.); vF = abs(dot(normalize(n), normalize(cameraPosition - w.xyz))); vH = aK.x; vC = aCol; gl_Position = projectionMatrix * viewMatrix * w; }`,
      fragmentShader: 'uniform float uShow; varying vec3 vC; varying float vH, vF; void main() { float a = pow(clamp(vF, 0., 1.), 2.2) * pow(clamp(1. - vH, 0., 1.), 1.5) * .48 * uShow; gl_FragColor = vec4(vC * a, a); }' });
    m.forceSinglePass = true; const mesh = this.beams = new THREE.Mesh(g, m); mesh.name = 'Light beams'; mesh.frustumCulled = false; mesh.userData.bake = false; mesh.visible = false; mesh.renderOrder = 6; this.group.add(mesh);
  }
  tick(dt, camera) { this.U.uTime.value += Math.min(.1, dt || 0); const c = camera?.position, s = c && this.where ? this.where(c) : null; if (s != null) this.U.uShow.value = lightAt(this.cfg.show, s); if (this.beams) this.beams.visible = this.U.uShow.value > .01; }
  dispose() { this.group.traverse((o) => { o.geometry?.dispose(); o.material?.dispose(); }); this.group.removeFromParent(); }
}
