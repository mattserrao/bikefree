// Waterfalls down a whole valley's walls (23 Dec 2026, Milford Road): the falls a scene lists in mountainRoad.waterfalls, drawn as white water that leaps from ledge to ledge,
// tears into threads, lights with the sky and lies in the drawn rock at any distance (the older ribbons were thin, of one width, and sank into the far ground).
// A route's ENGINE_ROUTES entry: wallFalls: { widthK (1: how much wider than the scene says), wet (.5: how dark the rock beside them) }. Off unless given; the older ribbons are hidden there. All of them in one draw.
import * as THREE from '../../vendor/three.js';
import { G, COMMON } from './lit.js';

/** How wide a fall is a share t of the way down, of its full width: narrow at the lip, wide where it has torn apart        pure */
export const spread = (t) => .34 + .66 * Math.min(1, Math.max(0, t)) ** .62;
/** The way the water takes: from the top of the climb above (x, z) down the steepest ground, a point every `step` m → [[x, y, z]]        pure */
export function course(h, x, z, up, down, step = 6) {
  const go = (x, z, dir, rise, far) => { const P = [[x, h(x, z), z]]; for (let d = 0; d < far; d += step) { const [px, py, pz] = P.at(-1); let b = null; for (let k = 0; k < 16; k++) { const a = k * Math.PI / 8, u = px + Math.cos(a) * step, w = pz + Math.sin(a) * step, y = h(u, w); if (!b || (y - b[1]) * dir > 0) b = [u, y, w]; } if ((b[1] - py) * dir < step * .22) break; P.push(b); if ((b[1] - P[0][1]) * dir > rise) break; } return P; };
  const [tx, , tz] = go(x, z, 1, up, 420).at(-1); return go(tx, tz, -1, up + down, 950);
}
const VERT = /* glsl */`${COMMON}
attribute vec4 aW; attribute vec2 aC, aO; varying vec4 vF; varying vec3 vW; varying float vL;   // aW: across −1…1, m from the lip, the whole length, chance; aC: the middle's x, z; aO: outward
void main() { vF = aW; vec3 p = position; p.y = clamp(max(land(aC), landLin(aC)), p.y - 30., p.y + 30.); float L = distance(p, uCam); p.xz += aO * 1.4; p += normalize(uCam - p) * min(L * .3, 2.5 + L * .016); vW = p; vL = position.y; gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.); }`;
const FRAG = /* glsl */`${COMMON}
uniform float uWet; varying vec4 vF; varying vec3 vW; varying float vL;
void main() {
  float u = vF.x, v = vF.y, t = v / vF.z, id = vF.w * 37., far = smoothstep(300., 1800., distance(vW, uCam)), fall = v / 34. - uTime * .42;
  float wob = (texture2D(uNoise, vec2(v / 190., id)).r - .5) * .9 + (texture2D(uNoise, vec2(v / 37., id + .6)).g - .5) * .35, x = u * 1.55 + wob, bodyW = .26 + .92 * texture2D(uNoise, vec2(v / 83., id + .3)).g * (.55 + .45 * smoothstep(0., .5, t)), rag = texture2D(uNoise, vec2(u * .22 + id, v / 60.)).b - .5;
  float body = smoothstep(bodyW, bodyW - mix(.60, .95, t), abs(x) + rag * .7 * (1. - .55 * far));
  float s1 = texture2D(uNoise, vec2(u * .35 + id, fall * .5)).r, s2 = texture2D(uNoise, vec2(u * .95 + id * 1.7, fall * .9)).g, thread = smoothstep(.34, .64, s1 * .6 + s2 * .4 + .12 * (1. - t));
  float leap = .72 + .28 * smoothstep(.35, .6, texture2D(uNoise, vec2(id * .7, v / 260.)).a), top = smoothstep(0., .03, t), foot = smoothstep(1., .70, t);
  float a = body * mix(mix(.34, 1., thread), .80, far * .4) * leap * top * foot, veil = smoothstep(1., .1, abs(u)) * (smoothstep(.25, 1., t) * .20 + smoothstep(.80, .97, t) * .42) * smoothstep(1., .95, t);
  float dark = uWet * smoothstep(1., .45, abs(u) + rag * .8) * top * foot * (1. - a);
  vec4 L = lightAt(vW.xz); float sun = L.r * cloudShade(vW.xz); vec3 lightC = uSunCol * .17 * (.25 + .75 * sun) + uSkyAmb * .95, water = mix(vec3(.66, .73, .77), vec3(.97, .98, 1.), clamp(thread * .8 + far * .4, 0., 1.)) * lightC, wetC = vec3(.030, .032, .031) * lightC;
  float A = 1. - (1. - a) * (1. - veil) * (1. - dark); if (A < .01) discard; vec3 c = (water * (1. - (1. - a) * (1. - veil)) + wetC * dark) / A;
  gl_FragColor = vec4(air(c, vW), A);
}`;
/** list: the scene's own falls [{ lat, lon, upM, downM, widthM, footK (1: it thins out over its last third; 1.3: white down to its foot) [dynjandi treatment] }]; h(x, z): the ground; local(lat, lon) → { x, z } */
export function makeWallFalls(list, h, local, { widthK = 1, wet = .5 } = {}) {
  const P = [], W = [], C = [], O = [], I = []; let q = 11; const r = () => ((q = (q * 16807) % 2147483647) - 1) / 2147483646, K = [-1, -.5, 0, .5, 1];
  for (const f of list || []) {
    if (f.fromM != null || f.veil) continue; const o = local(f.lat, f.lon), R = course(h, o.x, o.z, f.upM ?? 120, f.downM ?? 40); if (R.length < 4) continue;
    const S = [0]; for (let i = 1; i < R.length; i++) S.push(S[i - 1] + Math.hypot(R[i][0] - R[i - 1][0], R[i][1] - R[i - 1][1], R[i][2] - R[i - 1][2])); const len = S.at(-1), half = (f.widthM || 10) * widthK * .8, id = r(), n0 = P.length / 3, gx = R.at(-1)[0] - R[0][0], gz = R.at(-1)[2] - R[0][2], gl = Math.hypot(gx, gz) || 1, ox = gx / gl, oz = gz / gl;
    // its line drawn smooth: the steepest way zigzags from step to step
    const M = R.map((_, i) => { let x = 0, z = 0, n = 0; for (let k = -3; k <= 3; k++) { const p = R[Math.max(0, Math.min(R.length - 1, i + k))]; x += p[0]; z += p[2]; n++; } return [x / n, z / n]; });
    M.forEach(([x, z], i) => { const w = half * spread(S[i] / len); for (const k of K) { P.push(x - oz * k * w, h(x, z), z + ox * k * w); W.push(k, S[i], len * (f.footK ?? 1), id); C.push(x, z); O.push(ox, oz); } if (i) for (let k = 0; k < K.length - 1; k++) { const b = n0 + i * K.length + k, a = b - K.length; I.push(a, b, a + 1, a + 1, b, b + 1); } });
  }
  if (!I.length) return null; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('aW', new THREE.Float32BufferAttribute(W, 4)); g.setAttribute('aC', new THREE.Float32BufferAttribute(C, 2)); g.setAttribute('aO', new THREE.Float32BufferAttribute(O, 2)); g.setIndex(I); g.computeBoundingSphere();
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: FRAG, uniforms: { ...G, uWet: { value: wet } }, transparent: true, depthWrite: false, side: THREE.DoubleSide })); m.name = 'Engine wall falls'; m.renderOrder = 3; m.frustumCulled = false; return m;
}
