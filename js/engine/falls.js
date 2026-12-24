// Moving water and steam for the engine: waterfalls that stand before a rock model, and steam from the ground (22 Dec 2026).
// A route's ENGINE_ROUTES entry: falls: [{ kind: 'skogafoss' | 'dynjandi' | 'ramboda', atM, side (metres off the road, − left), scale, faceM (the metre of the road it looks towards: its own), y (its foot, m above the sea: the ground's), spray (1; less for a small one close to the road) }], steam: [{ atM, side, h, w }].
// The Classic world has its own piece for each (models/nextregions/island.json: il_skogafoss, il_dynjandi; tea.json: te_falls for ramboda; rock and still white water in one): place it in the scene
// at the same atM and lateralM, facing the road. A route with falls leaves those pieces out here (world.js) and draws the rock from the engine's own stone and moss.
import * as THREE from '../../vendor/three.js';
import { G as LIT, lit, SURF } from './lit.js';

// The water's outline, foot to lip: [height, how far it stands out toward the road, half its width], metres. tools/blender/nextregions/nextregions2.py reads this line.
export const FALLS = {"skogafoss": [[0, 3.6, 13.2], [12, 3.1, 12.9], [30, 2.3, 12.6], [46, 1.4, 12.3], [57, 0.3, 12.1], [60, -2.2, 12.0], [60.3, -9, 11.5]], "dynjandi": [[0, 19, 30], [9, 17, 30.5], [10.5, 14, 30], [24, 11.5, 29], [25.5, 8.5, 28], [40, 6, 26.5], [41.5, 3, 25.5], [56, 0.5, 23.5], [57.5, -2.5, 22.5], [71, -5, 20.5], [72.5, -7.5, 19.5], [85, -10, 17.5], [86.5, -12, 16.5], [97, -14.5, 15.2], [99, -18, 14.6], [99.4, -26, 14]], "ramboda": [[0, 9, 13], [17, 7.6, 12], [18.5, 5, 11], [40, 3.4, 9.6], [41.5, 0.6, 9], [66, -1.2, 7.6], [68, -4.5, 7], [82, -6.5, 6.2], [83.4, -9, 5.8], [84, -17, 5.6]]};

const NOISE = /* glsl */`
float h2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float n2(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h2(i), h2(i + vec2(1., 0.)), f.x), mix(h2(i + vec2(0., 1.)), h2(i + vec2(1., 1.)), f.x), f.y); }
float f2(vec2 p) { return n2(p) * .55 + n2(p * 2.1 + 7.) * .3 + n2(p * 4.3 + 3.) * .15; }`;
const VERT = /* glsl */`#include <common>
#include <logdepthbuf_pars_vertex>
#include <fog_pars_vertex>
attribute vec3 aF; varying vec3 vF; varying vec2 vQ;
void main() { vF = aF; vQ = uv; vec4 mvPosition = modelViewMatrix * vec4(position, 1.); gl_Position = projectionMatrix * mvPosition;
#include <logdepthbuf_vertex>
#include <fog_vertex>
}`;
const PUFF = /* glsl */`#include <common>
#include <logdepthbuf_pars_vertex>
#include <fog_pars_vertex>
attribute vec3 aF; attribute float aS; uniform float uTime; varying vec3 vF; varying vec2 vQ; varying float vL;
void main() { vQ = uv; vF = aF; float t = fract(aF.x + uTime * aF.y); vL = t; vec3 p = position; float g = aS * mix(.35, 1.5, t); p.y += aF.z * t; p.x += aF.z * .32 * t * t; vec4 mvPosition = modelViewMatrix * vec4(p, 1.); mvPosition.xy += (uv - .5) * g * 2.; gl_Position = projectionMatrix * mvPosition;
#include <logdepthbuf_vertex>
#include <fog_vertex>
}`;
const wrap = (body) => `#include <common>
#include <logdepthbuf_pars_fragment>
#include <fog_pars_fragment>
uniform float uTime; uniform vec3 uSunCol, uSkyAmb; varying vec3 vF; varying vec2 vQ; ${body.includes('vL') ? 'varying float vL;' : ''} ${NOISE}
void main() {
#include <logdepthbuf_fragment>
float a; vec3 col; ${body} gl_FragColor = vec4(col * (uSunCol * .15 + uSkyAmb * .95), a);
#include <tonemapping_fragment>
#include <colorspace_fragment>
#include <fog_fragment>
}`;
// vF: across (0–1), down from the lip (m), across (m)
const WATER = wrap(`float fall = vF.y / 7. - uTime * 1.9, w = vF.z; float long_ = f2(vec2(w * .55 + n2(vec2(w * .2, vF.y * .05)) * 1.5, fall)), fine = n2(vec2(w * 2.6, fall * 3.4)), veil = n2(vec2(w * .33 + 4., vF.y * .018));
  float edge = smoothstep(0., .07, vF.x + (fine - .5) * .08) * smoothstep(1., .93, vF.x + (long_ - .5) * .08); a = edge * clamp(.34 + .85 * smoothstep(.28, .66, long_) + (fine - .5) * .4 + (veil - .5) * .5, 0., 1.); col = mix(vec3(.50, .60, .64), vec3(.93, .96, .98), smoothstep(.30, .70, long_ * .7 + fine * .3));`);
const MIST = (c, k) => wrap(`vec2 d = vQ * 2. - 1.; float n = f2(vQ * 2.2 + vec2(vF.x * 31., vF.x * 17. - uTime * .25)); a = smoothstep(1., .05, length(d)) * smoothstep(0., .18, vL) * smoothstep(1., .35, vL) * (.25 + .9 * n) * ${k.toFixed(2)}; col = vec3(${c});`);
const shader = (vertexShader, fragmentShader) => new THREE.ShaderMaterial({ vertexShader, fragmentShader, uniforms: { ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog), uTime: LIT.uTime, uSunCol: LIT.uSunCol, uSkyAmb: LIT.uSkyAmb }, transparent: true, depthWrite: false, side: THREE.DoubleSide, fog: true });
const geo = (P, UV, F, S, I) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(UV, 2)); g.setAttribute('aF', new THREE.Float32BufferAttribute(F, 3)); if (S) g.setAttribute('aS', new THREE.Float32BufferAttribute(S, 1)); g.setIndex(I); g.computeBoundingSphere(); return g; };
/** puffs: [{ x, y, z, r (its size), rise (m), rate (a second), n }] in one draw */
function puffs(list, rnd) {
  const P = [], UV = [], F = [], S = [], I = [];
  for (const o of list) for (let k = 0; k < o.n; k++) { const b = P.length / 3, x = o.x + (rnd() - .5) * (o.w || 0), z = o.z + (rnd() - .5) * (o.d || 0), ph = rnd(), sp = o.rate * (.8 + .4 * rnd()), sz = o.r * (.7 + .6 * rnd()); for (const [u, v] of [[0, 0], [1, 0], [1, 1], [0, 1]]) { P.push(x, o.y, z); UV.push(u, v); F.push(ph, sp, o.rise); S.push(sz); } I.push(b, b + 1, b + 2, b, b + 2, b + 3); }
  const g = geo(P, UV, F, S, I); g.boundingSphere.radius += Math.max(...list.map((o) => o.rise + o.r * 3)); return g;
}
/** The rock a fall comes over: a rounded headland, its face broken into ledges and columns, open where the water runs. aT: height (0–1), wet, ledge. */
const ROCKS = { skogafoss: { X: 92, bowl: 15, cheek: .22, back: 90 }, dynjandi: { X: 118, bowl: 8, cheek: .55, back: 110 }, ramboda: { X: 84, bowl: 9, cheek: .5, back: 95 } };
function headland(kind, rnd) {
  const O = FALLS[kind], { X, bowl, cheek, back } = ROCKS[kind], H = O.at(-1)[0], nx = 170, nz = 72, nb = 14, ph = Array.from({ length: 8 }, () => rnd() * 6.283), P = [], T = [], I = [], S = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
  const prof = (h) => { for (let i = 1; i < O.length; i++) if (h <= O[i][0]) { const [a, p, w] = O[i - 1], [b, q, v] = O[i], t = (h - a) / (b - a); return [p + (q - p) * t, w + (v - w) * t]; } return O.at(-1).slice(1); };
  const wob = (x, k) => .5 * Math.sin(x * .21 + ph[k]) + .3 * Math.sin(x * .53 + ph[k + 1]) + .2 * Math.sin(x * 1.31 + ph[k + 2]), col = (x) => Math.abs(((x * .42 + wob(x, 0) * .5) % 1 + 1) % 1 - .5) * 2;
  for (let j = 0; j <= nz + nb; j++) for (let i = 0; i <= nx; i++) {
    const u = i / nx * 2 - 1, x = Math.sign(u) * Math.abs(u) ** 1.25 * X, ax = Math.abs(x), t = Math.min(1, j / nz), z = H * t, [out, half] = prof(z), e = Math.max(0, (ax - half - .6) / (X - half - .6)), off = S(0, .06, e), end = S(.62, 1, e);
    const top = (1 - cheek * e ** 1.5 + .05 * wob(x, 3) * off) * (1 - .93 * end), lay = z / 7.5 + .9 * Math.sin(z * .09 + ph[7]) + 1.5 * wob(x * .3, 4) + .35 * wob(x, 2), led = Math.floor(lay), f = lay - led, ledge = S(.70, .98, f) * S(-.45, .55, Math.sin(led * 2.7 + x * .055 + ph[6]) + .5 * wob(x, 0));
    let y = out - .6 + bowl * S(0, .5, e) * (1 - .4 * t) - 58 * end * end + off * (2.2 * wob(x * 1.4 + z * .1, 1) * (1 - t * .3) + 1.1 * (1 - col(x)) * S(.05, .3, f) * (1 - ledge) - 1.1 * Math.sin(led * 1.9) - 2.2 * ledge), h = z * top; if (j === 0) h = -7;
    const b = Math.max(0, j - nz) / nb; if (b) { y -= back * b ** 1.4; h = h + 1.2 * Math.sin(b * 3.14) - (h + 5) * S(.35, 1, b); }
    P.push(x, h, -y); T.push(b ? 1 : t, (1 - off) * (b ? S(.25, 0, b) : 1), b ? 1 : ledge * off);
    if (i && j) { const a = j * (nx + 1) + i, q = a - nx - 1; I.push(q - 1, a, q, q - 1, a - 1, a); }
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('aT', new THREE.Float32BufferAttribute(T, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(P.length / 3 * 2), 2)); g.setIndex(I); g.computeVertexNormals(); return g;
}
const rockMat = (U, TINT) => lit(new THREE.MeshStandardMaterial({ roughness: 1, side: THREE.DoubleSide }), { key: 'fall-rock', uniforms: U, vpars: 'attribute vec3 aT; varying vec3 vT;', vertex: 'vT = aT;', vnormal: '', pars: `varying vec3 vT; ${SURF}${TINT}`, surface: `{ float fr = distance(vW, uCam); Surf q = stone(vW, nW, fr); vec4 z = texture2D(uNoise, vec2(vW.x + vW.z, vW.y * .35) / 27.), y = texture2D(uNoise, vW.xz / 13. + vW.y / 17.); q.a *= mix(.50, .92, smoothstep(.30, .70, z.g)); float g = smoothstep(.22, .62, nW.y * .95 + vT.z * .55 + (y.r - .5) * .75 + (z.b - .5) * .7 + vT.x * .22 - .04) * (1. - smoothstep(.15, .7, vT.y)); vec3 moss = mix(vec3(.105, .145, .030), vec3(.215, .250, .060), y.g) * (.75 + .5 * y.b); alb = mix(q.a, moss, g); nW = normalize(mix(q.n, normalize(nW + (y.rgb - .5) * .8), g * .7)); float wet = smoothstep(.1, .8, vT.y); alb *= 1. - .55 * wet; rough = mix(mix(q.r, .9, g), .35, wet); ao = q.o * mix(.6, 1., smoothstep(0., .1, vT.x)); }` });
/** falls: [{ kind, x, y, z, turn, scale }], steam: [{ x, y, z, h, w }]; rnd: a seeded random. Local −z of a fall is the road's side, as its kit piece. */
export function makeFalls(falls, steam, rnd, U, TINT) {
  const G = new THREE.Group(); G.name = 'Engine falls'; if (!falls?.length && !steam?.length) return G; let water, mist, rock;
  for (const f of falls || []) {
    const O = FALLS[f.kind]; if (!O) continue; const N = 14, top = O.at(-1)[0], P = [], UV = [], F = [], I = [];
    O.forEach(([h, out, half], j) => { for (let i = 0; i <= N; i++) { const u = i / N; P.push((u - .5) * 2 * half, h, -(out + .55)); UV.push(u, h / top); F.push(u, top - h + (top - h) * .001 * i, (u - .5) * 2 * half); if (i && j) { const a = j * (N + 1) + i; I.push(a - N - 2, a - N - 1, a, a - N - 2, a, a - 1); } } });
    const g = new THREE.Group(); g.position.set(f.x, f.y, f.z); g.rotation.y = f.turn; g.scale.setScalar(f.scale || 1); rock ||= rockMat(U, TINT); { const c = new THREE.Mesh(headland(f.kind, rnd), rock); c.name = 'Engine falls rock'; c.castShadow = c.receiveShadow = true; g.add(c); } water ||= shader(VERT, WATER); mist ||= shader(PUFF, MIST('.90, .94, .96', .30));
    const m = new THREE.Mesh(geo(P, UV, F, null, I), water); m.name = 'Engine falls water'; m.renderOrder = 3; g.add(m); const [, out, half] = O[0], s = new THREE.Mesh(puffs([{ x: 0, y: 1, z: -(out + 3), w: half * 2, d: 7, r: top * .13, rise: top * .26, rate: .10, n: Math.round(34 * (f.spray ?? 1)) }], rnd), mist); s.name = 'Engine falls spray'; s.renderOrder = 4; g.add(s); G.add(g);
  }
  if (steam?.length) { const m = new THREE.Mesh(puffs(steam.map((o) => ({ x: o.x, y: o.y + .3, z: o.z, w: o.w || 1, d: o.w || 1, r: (o.h || 14) * .16, rise: o.h || 14, rate: .13, n: 14 })), rnd), shader(PUFF, MIST('.93, .94, .95', .62))); m.name = 'Engine steam'; m.renderOrder = 4; m.frustumCulled = true; G.add(m); }
  return G;
}
