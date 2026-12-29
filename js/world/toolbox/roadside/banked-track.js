// A banked concrete track, as the old ovals were built and as they stand today: great slabs with dark joints, higher and steeper towards the top, moss where the wet stays, leaves blown to its foot, the ghosts of painted lines,
// a rusted rail along the crest; behind it the frames that carry it, creeper over them. The rider rides on it: core/road-bank.js has the sums, road-frame.js puts every wheel on it. [monza, 28 Dec 2026]
//
//   scene "bankedTrack": [{ "fromM", "toM", "easeM", "high", "lowM", "wideM", "slope", "curve": core/road-bank.js; "leanK": how much of the lean the camera takes (.7; the first one's counts), "slabM": [along, up] a slab's size ([7.5, 4.25]),
//     "frameM": a carrying frame behind every so many metres (6), "rail": false without the steel on the crest, "walkM": how broad the crest behind the rail is (.5; 1.3 and people can stand there), "moss": 0-1 (.6), "creeper": 0-1 of the back under red and green leaves (.5), "color": the concrete ("#a59c8c"),
//     "openings": [{ "atM": where another road passes under it, "halfM": half the opening's width along the track (6.5), "headM": the lintel's foot over the ridden line, at the back (1.2) }] }]
//   B.crest(n, s): a place on the crest of the n-th; B.lamp(n, front, k): the light of lanterns on the crest (life/lantern-walk.js) runs down the slab as far as metre front of the lap
//   const B = new BankedTrack(parent, list, { frameAt: (s) => { x, z, y (the ridden surface), rx, rz (to the right) }, heightAt, low, gain })      B.group · B.dispose()
// The ground has to lie below the slab beforehand (tools/monza/ground.py for one). Both renderers; pieces of 150 m, two draws each.
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';
import { anchor } from '../core/shader-patch.js';
import { HASH_GLSL } from '../materials/glsl-noise.js';
import { bankK, riseAt, leanAt } from '../core/road-bank.js';

const PIECE = 150, ROW = 2.5, TOP = .42;
/** a slab's width at metre s: the road's own where it leaves the level, all of it before it has risen far        pure */
export const wideAt = (z, s) => { const k = Math.min(1, bankK(z, s) * 2.4), w0 = (z.lowM ?? 3.6) * 2; return w0 + ((z.wideM ?? 17) - w0) * k; };

const PARS = /* glsl */`${HASH_GLSL}
varying vec3 vBk; uniform vec4 uSlab; uniform vec3 uBkC; uniform float uBkGain; uniform vec4 uBkLamp; uniform vec2 uBkEnds; uniform vec2 uBkWave;
// how the skin of the slab stands (cm, roughly): boards it was cast against, gravel where the skin has gone, pits, sunk joints
float bankedRelief(vec2 p) {
  vec2 q = p / uSlab.xy; float row = floor(q.y); q.x += row * .5; vec2 e = uSlab.xy * .5 - abs(fract(q) - .5) * uSlab.xy; float bd = floor(p.y / .27), b = hw21(vec2(bd, floor(q.x) + row * 7.)), be = abs(fract(p.y / .27) - .5) * .27;
  float worn = smoothstep(.56, .70, vn2(p * 1.15 + 31.) * .6 + vn2(p * 2.7) * .4), pit = smoothstep(.70, .92, vn2(p * 6.1 + 5.) * .5 + vn2(p * 15.) * .5);
  vec2 r = mat2(.80, .60, -.60, .80) * p; return .34 * b + .16 * smoothstep(.105, .135, be) + 1.1 * vn2(r * 1.9) + .55 * vn2(r * 5.3 + 3.) + (.10 + .42 * worn) * (vn2(r * 17.) + .5 * vn2(p * 39.)) - .7 * worn - .9 * pit - 3.4 * (1. - smoothstep(.02, .11, min(e.x, e.y)));
}
// s along the track, u metres up from the foot, kind: 0 the slab, 1 the back and its frames, 2 edges, soffits, piers
vec3 bankedAt(float s, float u, float kind, out float rough) {
  vec3 c = uBkC; float px = max(fwidth(s), fwidth(u)), nearK = 1. - smoothstep(.05, .35, px); vec2 p = vec2(s, u);
  float big = vn2(p * vec2(.045, .11)), mid = vn2(p * vec2(.31, .55) + 7.), fine = vn2(p * 2.7), grit = vn2(p * 17.);
  if (kind < .5) {
    vec2 q = p / uSlab.xy; float row = floor(q.y); q.x += row * .5; vec2 id = vec2(floor(q.x), row), f = abs(fract(q) - .5) * uSlab.xy, e = uSlab.xy * .5 - f; float h = hw21(id + 3.1), h2 = hw21(id * 1.7 + 11.);
    c *= .70 + .50 * h; c = mix(c, c * vec3(1.10, 1., .86), h2 * .8); c *= .84 + .30 * big; c *= .93 + .14 * mid * nearK; c *= 1. + (grit - .5) * .22 * nearK;
    float tyre = smoothstep(4.2, 6.4, u) * smoothstep(13.5, 9.5, u); c *= 1. - .30 * tyre * (.45 + .75 * vn2(vec2(s * .012, u * 1.35)));                         // (seventy years of rubber, still there in long faint bands)
    float run = smoothstep(.54, .78, vn2(vec2(s * .62, u * .07)) * .72 + big * .30); c = mix(c, c * vec3(.55, .54, .50), run * (.50 + .28 * smoothstep(6., 16., u)));                               // rain has run down it
    float line = 0., aa = max(fwidth(u), .01); for (int i = 0; i < 2; i++) { float at = i == 0 ? 6.2 : 11.4; line = max(line, (1. - smoothstep(.09, .09 + aa, abs(u - at))) * step(fract(s / 12.), .5) * min(1., .18 / aa)); }
    c = mix(c, vec3(.56, .55, .50), line * smoothstep(.36, .62, mid * .5 + fine * .5) * .72);
    float jw = max(px * .9, .012), wob = (fine - .5) * .03, joint = max(1. - smoothstep(.018 + wob, .03 + wob + jw, e.x), 1. - smoothstep(.018 + wob, .03 + wob + jw, e.y)) * min(1., .055 / jw + .28);
    float cx = (fract(q.x) - .5) * uSlab.x, cw = (h - .5) * uSlab.x * .55 + (vn2(vec2(u * .75, h * 61.)) - .5) * 1.5 + (vn2(vec2(u * 3.1, h * 17.)) - .5) * .34, crack = (1. - smoothstep(.006, .024 + px, abs(cx - cw))) * min(1., .03 / max(px, .001)) * step(.60, h2); c *= 1. - .46 * crack;      // one crack across a slab here and there
    float worn = smoothstep(.56, .70, vn2(p * 1.15 + 31.) * .6 + fine * .4), stone = vn2(p * 34.); c = mix(c, c * (.70 + .62 * stone), worn * nearK * .55); c *= 1. - .20 * smoothstep(.55, .75, vn2(p * vec2(.23, .30) + 13.)); { float bd = hw21(vec2(floor(u / .27), floor(q.x) + row * 7.)); c *= 1. + (bd - .5) * .13 * (1. - smoothstep(.03, .16, px)); }
    { vec2 pm = vec2(floor(s / 11.), floor(u / 3.1)); float pr = hw21(pm + 41.); vec2 pf = vec2(fract(s / 11.) * 11., fract(u / 3.1) * 3.1), ps = vec2(1.4 + 4.6 * hw21(pm + 5.), .8 + 1.6 * hw21(pm + 9.)); vec2 pd = smoothstep(vec2(0.), vec2(.05 + px), pf - .35 - .06 * (fine - .5)) * smoothstep(vec2(0.), vec2(.05 + px), .35 + ps - pf + .06 * (mid - .5)); c = mix(c, uBkC * (hw21(pm + 71.) < .5 ? .60 : 1.02) * vec3(1.02, .98, .90) * (.86 + .22 * fine), pd.x * pd.y * step(.88, pr) * .7); }      // here and there a square mended with greyer cement
                     // where the skin has gone the gravel in it shows
    float tuft = smoothstep(.0, .5, .30 + .10 * uSlab.z - min(e.x, e.y)) * smoothstep(.50, .72, vn2(p * .9 + 3.) * .6 + mid * .4 + .10 * uSlab.z);
    c *= 1. - .80 * joint; vec3 mossC = mix(vec3(.060, .080, .022), vec3(.120, .130, .038), fine);
    float foot = smoothstep(2.6, .0, u + (mid - .5) * 2.4) * .9, moss = clamp(tuft + foot * smoothstep(.34, .62, mid * .6 + fine * .4) + smoothstep(.62, .80, big * .7 + mid * .3) * .45, 0., 1.) * uSlab.z * 1.35; c = mix(c, mossC, min(moss, .92));
    float lf = smoothstep(1.5, .15, u + (big - .5) * 1.3); float leaf = 0.; vec3 lcC = vec3(0.); for (int i = 0; i < 2; i++) { vec2 lp = p * (i == 0 ? 6.5 : 8.7) + float(i) * 13.7, li = floor(lp), lo = fract(lp) - .5; vec2 r = hw22(li); float an = r.x * 6.283; lo -= (r - .5) * .5; lo = mat2(cos(an), sin(an), -sin(an), cos(an)) * lo; float on = step(r.y, .16 + .84 * lf) * step(.02, lf) * (1. - smoothstep(.17, .17 + px * 7., length(lo * vec2(1., 1.75)))); if (on > leaf) { leaf = on; lcC = mix(vec3(.300, .130, .032), vec3(.430, .280, .050), hw21(li + 5.)) * (.75 + .5 * r.x); } }
    vec3 lcM = mix(vec3(.30, .15, .035), vec3(.40, .245, .045), mid); c = mix(c, mix(lcM * .8, lcC, nearK), mix(lf * .60, leaf, nearK));      // the wood's leaves, blown to the foot
    rough = .93 - .10 * tyre;
  } else if (kind < 1.5) {
    c *= .62 + .30 * big; c *= .88 + .24 * mid; float lift = 1. - smoothstep(.02, .05 + px, abs(fract(u / 1.2) - .5) * 1.2); c *= 1. - .30 * lift * nearK; float run = smoothstep(.5, .75, vn2(vec2(s * .8, u * .09)) * .75 + big * .25); c = mix(c, c * vec3(.42, .43, .40), run * .75);
    float ivy = smoothstep(.60 - .30 * uSlab.w, .72 - .26 * uSlab.w, vn2(vec2(s * .085, u * .10) + 2.) * .62 + mid * .24 + fine * .16); float lv = vn2(p * 4.6), lit = .55 + .85 * vn2(p * 6.3 + 9.); vec3 iv = mix(vec3(.074, .098, .026), vec3(.165, .036, .022), smoothstep(.50, .74, vn2(vec2(s * .035, u * .16) + 5.)) * .85); iv = mix(iv, vec3(.25, .135, .032), smoothstep(.66, .78, lv) * .6); ivy *= mix(1., smoothstep(.24, .40, lv + .25 * smoothstep(.0, .6, ivy)), nearK); c = mix(c, iv * mix(1., lit, nearK), ivy); rough = .95;
  } else { c *= .66 + .30 * big; c *= .90 + .2 * mid; c = mix(c, c * vec3(.45, .46, .42), smoothstep(.5, .74, vn2(vec2(s * .9, u * .12)) * .7 + big * .3) * .6); rough = .94; }
  return c * uBkGain;
}`;
/** where the old concrete begins: broken off in tongues, today's tarmac lapping over it in patches */
const ENDS = /* glsl */`float bkE = min(vBk.x - uBkEnds.x, uBkEnds.y - vBk.x), bkTar = 0.;
if (vBk.z < .5 || vBk.z > 1.5) { float eu = vBk.z < .5 ? vBk.y : 0., tongue = 6.4 * vn2(vec2(eu * .62, 5.)) + 1.7 * vn2(vec2(eu * 2.4, 9.)) + .5 * vn2(vBk.xy * 5.); if (bkE < tongue) discard;
  if (vBk.z < .5) { float pt = vn2(vBk.xy * vec2(.38, .75) + 17.) * .62 + vn2(vBk.xy * 2.3 + 3.) * .30 + vn2(vBk.xy * 9.) * .08; bkTar = smoothstep(.0, .035, pt - .40 - .034 * max(0., bkE - tongue)) * .93; } }`;
/** lanterns on the crest: their light runs down the slab, strongest under the rail, in a broken row; and a little way down the back */
const LAMP = /* glsl */`#include <emissivemap_fragment>
if (uBkLamp.y > .001) { float on = smoothstep(uBkLamp.x + 14., uBkLamp.x - 14., vBk.x) * uBkLamp.y * smoothstep(uBkEnds.x, uBkEnds.x + 130., vBk.x) * smoothstep(uBkEnds.y, uBkEnds.y - 130., vBk.x), dn = vBk.z < .5 ? max(0., uBkLamp.z - vBk.y) : vBk.z < 1.5 ? 3. : 1.; float one = .55 + .75 * smoothstep(.25, .8, vn2(vec2(vBk.x * .42, 3.))) * (.6 + .4 * vn2(vec2(vBk.x * 1.3, vBk.y * .2)));
  float wd = vBk.x - uBkWave.x, wv = uBkWave.y * (wd > 0. ? exp(-wd * wd / 90.) : exp(wd / 15.)), rk = vBk.z < .5 ? clamp(1. - bkG.y * .040 * bkNear, .30, 1.7) : 1.;      // (a wave: the lanterns go up one after the other; the light from the crest rakes the skin of the slab)
  totalEmissiveRadiance += diffuseColor.rgb / uBkGain * vec3(1., .56, .22) * on * rk * ((1.15 * one * exp(-dn / 2.6) + .42 * exp(-dn / 8.5) + .045) * (1. + 1.5 * wv - .22 * uBkWave.y) + 1.3 * wv * exp(-dn / 13.)); }`;
const RELIEF = /* glsl */`#include <normal_fragment_maps>
vec2 bkG = vec2(0.); float bkNear = 1. - smoothstep(.012, .07, max(fwidth(vBk.x), fwidth(vBk.y)));
if (vBk.z < .5 && bkNear > .01) { const float E = .012; float h0 = bankedRelief(vBk.xy); bkG = vec2(bankedRelief(vBk.xy + vec2(E, 0.)) - h0, bankedRelief(vBk.xy + vec2(0., E)) - h0) / E * (1. - bkTar);
  vec2 dh = vec2(dot(bkG, dFdx(vBk.xy)), dot(bkG, dFdy(vBk.xy))) * .021 * bkNear; vec3 sx = -dFdx(vViewPosition), sy = -dFdy(vViewPosition), r1 = cross(sy, normal), r2 = cross(normal, sx); float dt = dot(sx, r1); normal = normalize(abs(dt) * normal - sign(dt) * (dh.x * r1 + dh.y * r2)); }`;
function concrete(z, gain) {
  const m = new THREE.MeshStandardMaterial({ roughness: .93, side: THREE.DoubleSide }), c = new THREE.Color(z.color || '#a59c8c'), S = z.slabM || [7.5, 4.25];
  const U = { uSlab: { value: new THREE.Vector4(S[0], S[1], z.moss ?? .6, z.creeper ?? .5) }, uBkC: { value: new THREE.Vector3(c.r, c.g, c.b) }, uBkGain: { value: gain }, uBkEnds: { value: new THREE.Vector2(z.fromM, z.toM) }, uBkLamp: { value: new THREE.Vector4(-1, 0, z.wideM ?? 17, 0) }, uBkWave: { value: new THREE.Vector2(-1e4, 0) } };
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, U); sh.vertexShader = sh.vertexShader.replace(anchor('#include <common>'), '#include <common>\nattribute vec3 aBk; varying vec3 vBk;').replace(anchor('#include <begin_vertex>'), '#include <begin_vertex>\nvBk = aBk;');
    sh.fragmentShader = sh.fragmentShader.replace(anchor('#include <common>'), `#include <common>\n${PARS}`).replace(anchor('#include <color_fragment>'), `#include <color_fragment>
${ENDS}
float bkRough = .93; diffuseColor.rgb = bankedAt(vBk.x, vBk.y, vBk.z, bkRough); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.052, .050, .049) * uBkGain, bkTar);`).replace(anchor('#include <roughnessmap_fragment>'), '#include <roughnessmap_fragment>\nroughnessFactor = bkRough;').replace(anchor('#include <normal_fragment_maps>'), RELIEF).replace(anchor('#include <emissivemap_fragment>'), LAMP);
  }; m.customProgramCacheKey = () => 'bf-banked-3'; m.userData.lamp = U.uBkLamp; m.userData.wave = U.uBkWave; return m;
}

class Shape {
  constructor() { this.p = []; this.n = []; this.a = []; this.i = []; }
  v(x, y, z, nx, ny, nz, s, u, k) { this.p.push(x, y, z); this.n.push(nx, ny, nz); this.a.push(s, u, k); return this.p.length / 3 - 1; }
  tri(a, b, c) { this.i.push(a, b, c); }
  /** four corners in turn, one face; st: their (s, u) */
  quad(P, st, k) { const [a, b, , d] = P, ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = d[0] - a[0], vy = d[1] - a[1], vz = d[2] - a[2]; let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx; const l = Math.hypot(nx, ny, nz) || 1; nx /= l; ny /= l; nz /= l; const q = P.map((p, i) => this.v(p[0], p[1], p[2], nx, ny, nz, st[i][0], st[i][1], k)); this.tri(q[0], q[1], q[2]); this.tri(q[0], q[2], q[3]); }
  mesh(mat, name) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3)); g.setAttribute('aBk', new THREE.Float32BufferAttribute(this.a, 3)); g.setIndex(this.i); g.computeBoundingSphere(); const m = new THREE.Mesh(g, mat); m.name = name; m.castShadow = m.receiveShadow = true; m.matrixAutoUpdate = false; return m; }
}

export class BankedTrack {
  constructor(parent, list, { frameAt, heightAt, low = false, gain = 1 } = {}) {
    this.group = new THREE.Group(); this.group.name = 'Banked track'; parent.add(this.group); this.mats = []; this.slabs = [];
    const steel = new THREE.MeshStandardMaterial({ color: new THREE.Color('#7a5a44').multiplyScalar(Math.min(1.6, gain)), roughness: .8, metalness: .1, side: THREE.DoubleSide }); this.mats.push(steel);
    for (const z of list) {
      const mat = concrete(z, gain); this.mats.push(mat); const cw = z.walkM ?? .5; const sg = z.high === 'right' ? 1 : -1, low0 = z.lowM ?? 3.6, cols = low ? 8 : 14;
      // a place on the slab: s, u up from the foot; out: metres off its face
      const at = (s, u, out = 0) => { const f = frameAt(s), d = (u - low0) * sg, y = f.y + .014 + riseAt(z, s, d), L = out ? leanAt(z, s, d) : 0; return [f.x + f.rx * (d + out * Math.sin(L)), y + out * Math.cos(L), f.z + f.rz * (d + out * Math.sin(L))]; };
      const open = (s) => (z.openings || []).find((o) => Math.abs(s - o.atM) < (o.halfM ?? 6.5));
      this.slabs.push({ z, mat, crest: (s) => { if (bankK(z, s) < .3) return null; const w = wideAt(z, s), p = at(s, w), f = frameAt(s); return { x: p[0] + f.rx * sg * .9, y: p[1] + TOP, z: p[2] + f.rz * sg * .9, rx: -f.rx * sg, rz: -f.rz * sg }; } });
      const cuts = new Set(); for (let s = z.fromM; s < z.toM; s += low ? ROW * 2 : ROW) cuts.add(+s.toFixed(2)); cuts.add(z.toM); for (const o of z.openings || []) for (const q of [-1, 1]) cuts.add(+(o.atM + q * (o.halfM ?? 6.5)).toFixed(2));
      const S = [...cuts].sort((a, b) => a - b).filter((s, i, a) => !i || s - a[i - 1] > .3); let i0 = 0;
      while (i0 < S.length - 1) {
        let i1 = i0 + 1; while (i1 < S.length - 1 && S[i1] - S[i0] < PIECE) i1++;
        const C = new Shape(), R = new Shape(), first = C.p.length / 3;
        for (let i = i0; i <= i1; i++) { const s = S[i], w = wideAt(z, s), f = frameAt(s); for (let j = 0; j <= cols; j++) { const u = w * j / cols, L = leanAt(z, s, (u - low0) * sg), P = at(s, u); C.v(...P, f.rx * Math.sin(L), Math.cos(L), f.rz * Math.sin(L), s, u, 0); } }
        for (let i = 0; i < i1 - i0; i++) for (let j = 0; j < cols; j++) { const a = first + i * (cols + 1) + j, b = a + cols + 1; if (z.high === 'right') { C.tri(a, a + 1, b); C.tri(b, a + 1, b + 1); } else { C.tri(a, b, a + 1); C.tri(b, b + 1, a + 1); } }
        for (let i = i0; i < i1; i++) {
          const a = S[i], b = S[i + 1], o = open((a + b) / 2), wa = wideAt(z, a), wb = wideAt(z, b), ka = bankK(z, a), kb = bankK(z, b), fA = frameAt(a), fB = frameAt(b);
          // the foot: a low kerb and its face down to the grass
          const A = at(a, 0), B = at(b, 0), ga = Math.min(A[1] - .3, heightAt(A[0], A[2]) - .5), gb = Math.min(B[1] - .3, heightAt(B[0], B[2]) - .5); if (o) C.quad([A, B, [B[0], B[1] - .9, B[2]], [A[0], A[1] - .9, A[2]]], [[a, 0], [b, 0], [b, .9], [a, .9]], 2); else C.quad([A, B, [B[0], gb, B[2]], [A[0], ga, A[2]]], [[a, 0], [b, 0], [b, B[1] - gb], [a, A[1] - ga]], 2);
          // the crest: a coping, then the back wall down to the ground
          const side = sg, T = (s, f, w, out, y) => { const p = at(s, w); return [p[0] + f.rx * side * out, y ?? p[1], p[2] + f.rz * side * out]; }, ca = TOP * Math.min(1, ka * 3), cb = TOP * Math.min(1, kb * 3);
          const a0 = T(a, fA, wa, 0), b0 = T(b, fB, wb, 0), a1 = T(a, fA, wa, .3 + (cw - .3) * Math.min(1, ka * 3)), b1 = T(b, fB, wb, .3 + (cw - .3) * Math.min(1, kb * 3)), up = (p, h) => [p[0], p[1] + h, p[2]]; C.quad([a0, b0, up(b0, cb), up(a0, ca)], [[a, 0], [b, 0], [b, .4], [a, .4]], 2); C.quad([up(a0, ca), up(b0, cb), up(b1, cb), up(a1, ca)], [[a, 0], [b, 0], [b, .5], [a, .5]], 2);
          const y0 = (p) => Math.min(p[1] - .4, heightAt(p[0], p[2]) - .5), head = o ? (o.headM ?? 1.2) : null, ya = head == null ? y0(a1) : Math.min(fA.y + head, a1[1] - .6), yb = head == null ? y0(b1) : Math.min(fB.y + head, b1[1] - .6); C.quad([up(a1, ca), up(b1, cb), [b1[0], yb, b1[2]], [a1[0], ya, a1[2]]], [[a, a1[1] + ca - ya], [b, b1[1] + cb - yb], [b, 0], [a, 0]], 1);
          if (o) for (let j = 0; j < 6; j++) { const u0 = j / 6, u1 = (j + 1) / 6, t = -.62; C.quad([at(a, wa * u0, t), at(b, wb * u0, t), at(b, wb * u1, t), at(a, wa * u1, t)], [[a, wa * u0], [b, wb * u0], [b, wb * u1], [a, wa * u1]], 2); }      // the soffit over the road below
          if (z.rail !== false && ka > .35 && kb > .35) for (const [h, t] of [[.42, .30], [.92, .30]]) { const e = .22, q = (p, f) => [p[0] + f.rx * side * e, p[1] + TOP + h, p[2] + f.rz * side * e], P = q(a0, fA), Q = q(b0, fB); R.quad([P, Q, up(Q, t), up(P, t)], [[a, 0], [b, 0], [b, t], [a, t]], 0); }
        }
        // the carrying frames behind, and the steel posts on the crest
        const step = z.frameM ?? 6, side = sg;
        for (let s = Math.ceil(S[i0] / step) * step; s < S[i1]; s += step) {
          const k = bankK(z, s); if (k < .16) continue; const f = frameAt(s), w = wideAt(z, s), t = at(s, w), fx = -f.rz * side, fz = f.rx * side, P = (al, out, y) => [t[0] + fx * al + f.rx * side * out, y, t[2] + fz * al + f.rz * side * out], g = heightAt(...((q) => [q[0], q[2]])(P(0, 2, 0))) - .6, y1 = t[1] - .1, reach = cw + (y1 - g) * .30;
          if (!open(s) && !(z.openings || []).some((o) => Math.abs(Math.abs(s - o.atM) - (o.halfM ?? 6.5)) < .6)) { for (const q of [-.28, .28]) C.quad([P(q, cw - .05, y1), P(q, cw + .5, y1), P(q, reach, g), P(q, cw - .05, g)], [[s, y1 - g], [s + .6, y1 - g], [s + reach, 0], [s, 0]], 1); C.quad([P(-.28, cw + .5, y1), P(.28, cw + .5, y1), P(.28, reach, g), P(-.28, reach, g)], [[s, y1 - g], [s + .56, y1 - g], [s + .56, 0], [s, 0]], 1); C.quad([P(-.28, cw - .05, y1), P(.28, cw - .05, y1), P(.28, cw + .5, y1), P(-.28, cw + .5, y1)], [[s, 0], [s + .5, 0], [s + .5, .5], [s, .5]], 2); }
          if (z.rail !== false && k > .35 && !low) for (const h of [0, step / 2]) { const p = at(s + h, w), y = p[1] + TOP, X = p[0] + f.rx * side * .27, Z = p[2] + f.rz * side * .27; for (const [ax, az] of [[fx, fz], [f.rx, f.rz]]) R.quad([[X - ax * .06, y - .3, Z - az * .06], [X + ax * .06, y - .3, Z + az * .06], [X + ax * .06, y + 1.28, Z + az * .06], [X - ax * .06, y + 1.28, Z - az * .06]], [[0, 0], [0, 0], [0, 0], [0, 0]], 0); }
        }
        // the piers the opening stands on
        for (const o of z.openings || []) for (const q of [-1, 1]) { const s = o.atM + q * (o.halfM ?? 6.5); if (s < S[i0] || s >= S[i1]) continue; const w = wideAt(z, s), n = 7; for (let j = 0; j < n; j++) { const A = at(s, w * j / n, -.05), B = at(s, w * (j + 1) / n, -.05), ga = heightAt(A[0], A[2]) - 1.2, gb = heightAt(B[0], B[2]) - 1.2; C.quad([A, B, [B[0], gb, B[2]], [A[0], ga, A[2]]], [[w * j / n, A[1] - ga], [w * (j + 1) / n, B[1] - gb], [w * (j + 1) / n, 0], [w * j / n, 0]], 2); } }
        this.group.add(C.mesh(mat, 'Banked track slab')); if (R.i.length) { const r = R.mesh(steel, 'Banked track rail'); r.geometry.deleteAttribute('aBk'); this.group.add(r); } if (!low) this._tufts(z, S[i0], S[i1], at, sg); i0 = i1;
      }
    }
  }
  /** grass and small weeds that have taken root in the joints, most of them low down where the wet stays; the ridden lines are kept free */
  _tufts(z, a, b, at, sg) {
    const mat = this.tuft ||= (() => { const m = new THREE.MeshStandardMaterial({ color: '#ffffff', vertexColors: true, roughness: .95, side: THREE.DoubleSide }); this.mats.push(m); return m; })(), R = randomSequence(Math.round(a) + 77), [L, H] = z.slabM || [7.5, 4.25], W = z.wideM ?? 17, up = (z.lowM ?? 3.6) - 1.54, lines = [up, up + (z.line?.upM ?? 0)], C = new THREE.Color(), P = [], N = [], K = [];
    for (let i = 0, n = Math.round((b - a) * 1.5); i < n; i++) {
      let s = a + (b - a) * R(), u; if (R() < .62) u = H * (1 + Math.floor(R() * (W / H - .01))) + (R() - .5) * .10; else { u = W * R() ** 1.7; s = (Math.round(s / L) + (Math.floor(u / H) % 2 ? .5 : 0)) * L + (R() - .5) * .10; }
      if (u > W - .15 || u < .2 || bankK(z, s) < .35 || lines.some((q) => Math.abs(u - q) < .75) || (z.openings || []).some((o) => Math.abs(s - o.atM) < (o.halfM ?? 6.5) + 1)) continue; if (R() < u / W * .45) continue;
      const c = at(s, u, -.02), h = .10 + .26 * R() ** 2, blades = 5 + Math.floor(R() * 5); C.set(['#5c6b2a', '#75752f', '#9a8848', '#4c5c26'][Math.floor(R() * 4)]);
      for (let j = 0; j < blades; j++) { const an = R() * 6.283, l = h * (.6 + .6 * R()), out = l * (.25 + .55 * R()), w = .012 + .014 * R(), dx = Math.cos(an), dz = Math.sin(an), k = .7 + .5 * R(), ox = (R() - .5) * .16, oz = (R() - .5) * .16; P.push(c[0] + ox - dz * w, c[1], c[2] + oz + dx * w, c[0] + ox + dz * w, c[1], c[2] + oz - dx * w, c[0] + ox + dx * out, c[1] + l, c[2] + oz + dz * out); for (let q = 0; q < 3; q++) { N.push(dx * .3, .95, dz * .3); const f = q === 2 ? 1.15 * k : .55 * k; K.push(C.r * f, C.g * f, C.b * f); } }
    }
    if (!P.length) return; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(K, 3)); g.computeBoundingSphere(); const m = new THREE.Mesh(g, mat); m.name = 'Banked track weeds'; m.castShadow = false; m.receiveShadow = true; m.matrixAutoUpdate = false; this.group.add(m);
  }
  crest(n, s) { return this.slabs[n]?.crest(s) || null; }
  lamp(n, front, k) { const u = this.slabs[n]?.mat.userData.lamp; if (u) { u.value.x = front; u.value.y = k; } }
  /** how much of the crest's light there is at metre s of the lap (0–1) */
  lampK(n, s) { const m = this.slabs[n]?.mat, z = this.slabs[n]?.z; if (!m) return 0; const v = m.userData.lamp.value, e = (a) => Math.max(0, Math.min(1, a)); return v.y * e((v.x + 14 - s) / 28) * e((s - z.fromM) / 130) * e((z.toM - s) / 130); }
  /** a wave of lifted lanterns at metre s of the lap, k strong (0: none) */
  wave(n, s, k) { const u = this.slabs[n]?.mat.userData.wave; if (u) u.value.set(s, k); }
  tick() {}
  dispose() { this.group.removeFromParent(); this.group.traverse((o) => o.geometry?.dispose()); for (const m of this.mats) m.dispose(); }
}
