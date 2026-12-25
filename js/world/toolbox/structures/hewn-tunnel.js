// A tunnel cut through bare rock (23 Dec 2026, Milford Road's Homer Tunnel): walls left as the drills left them, wet, with a lamp now and then and the day falling in at both ends.
// Scene field: mountainRoad.tunnels[].hewn: { lampM (metres between lamps, 70), rock ('#5c5f5b'), lamp ('#ffd9a0'), glow (1: how white the far mouth is from inside), calm (true: the rock over the mouths ends in one even curve under the grass, not in broken points), frame ('#8f918b': the concrete round the mouths), groundBack (set by js/engine/world.js), hood (true: an uneven hood of rough rock over each mouth, in the engine's own stone [hetch hetchy treatment]) }. Off unless a tunnel asks for it.
// The lining lights itself (it needs no sun and works in both renderers): uDay is the day's light at its mouths, uGain how bright the picture around it is.
import * as THREE from '../../../../vendor/three.js';
import { HASH_GLSL } from '../materials/glsl-noise.js';

const smooth = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
/** how far the rock stands back from the drawn arch at metre s, corner k (0–.8 m, never into the road)        pure */
export const hewnBack = (s, k) => .40 + .22 * Math.sin(s * .83 + k * 2.1) + .16 * Math.sin(s * 2.17 - k * 1.3 + 1.7) + .10 * Math.sin(s * .19 + k * 4.4);

/** road: MountainRoad (its F(s): { x, y, z, fx, fz }); t: the tunnel; section: [[lateral, up]] → { meshes, dispose, material } */
export function hewnTunnel(road, t, section) {
  const H = { lampM: 70, rock: '#5c5f5b', lamp: '#ffd9a0', glow: 1, frame: '#8f918b', ...(typeof t.hewn === 'object' ? t.hewn : {}) }, P = [], N = [], T = [], I = [], len = t.toM - t.fromM, step = 1.6, n = Math.ceil(len / step), K = section.length, V = (x, y, z) => new THREE.Vector3(x, y, z);
  const at = (s, l, y) => { const p = road.F(s); return V(p.x - p.fz * l, p.y + y, p.z + p.fx * l); };
  const lamps = []; for (let m = H.lampM * .5; m < len; m += H.lampM) lamps.push(m);
  for (let i = 0; i <= n; i++) { const m = Math.min(len, i * step), s = t.fromM + m, mouth = Math.min(1, Math.min(m, len - m) / 3); for (let k = 0; k < K; k++) { const [l, y] = section[k], b = hewnBack(s, k) * mouth * (y < 0 ? .3 : 1), up = Math.max(0, y - 2.6), q = Math.hypot(l, up) || 1, p = at(s, l + l / q * b, y + up / q * b); P.push(p.x, p.y, p.z); T.push(m, l, y); } if (i) for (let k = 0; k < K - 1; k++) { const b = i * K + k, a = b - K; I.push(a, a + 1, b, a + 1, b + 1, b); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('aT', new THREE.Float32BufferAttribute(T, 3)); g.setIndex(I); g.computeVertexNormals(); void N;
  const rock = new THREE.Color(H.rock), lamp = new THREE.Color(H.lamp), uniforms = { uRock: { value: rock }, uLampC: { value: lamp }, uDay: { value: new THREE.Color(.62, .68, .72) }, uGain: { value: 1 }, uLen: { value: len }, uEvery: { value: H.lampM } };
  const DAY = `float dayAt(float m){ float a = m, b = uLen - m; return exp(-a / 15.) + exp(-b / 15.) + .30 * (exp(-a / 80.) + exp(-b / 80.)); }`;
  const wall = new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms, vertexShader: `#include <common>\n#include <logdepthbuf_pars_vertex>\nattribute vec3 aT; varying vec3 vT, vP, vN; void main(){ vT = aT; vP = position; vN = normal; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.);\n#include <logdepthbuf_vertex>\n}`,
    fragmentShader: `#include <common>\n#include <logdepthbuf_pars_fragment>\nuniform vec3 uRock, uLampC, uDay; uniform float uGain, uLen, uEvery; varying vec3 vT, vP, vN; ${HASH_GLSL} ${DAY}
    float relief(vec3 p){ vec3 q = p * vec3(1., 1.35, 1.); float a = vn3(q * .55), b = vn3(q * 1.7 + 9.), c = vn3(q * 5.1 + 3.); return a * .5 + abs(b - .5) * .55 + c * .16; }
    void main(){
    #include <logdepthbuf_fragment>
    vec3 nW = normalize(vN); if (dot(nW, cameraPosition - vP) < 0.) nW = -nW; float h = relief(vP), e = .07, near = smoothstep(60., 6., distance(cameraPosition, vP)); vec3 g = vec3(relief(vP + vec3(e, 0., 0.)), relief(vP + vec3(0., e, 0.)), relief(vP + vec3(0., 0., e))) - h; nW = normalize(nW - (g - nW * dot(g, nW)) / e * .55 * near);
      float wet = smoothstep(.45, .7, vn2(vec2(vT.x / 5.3, vT.y * .35 + step(0., vT.y) * 9.))) , drip = smoothstep(.62, .80, vn2(vec2(vT.x * 1.4, vT.z * .10 + 5.))); vec3 c = uRock * (.42 + .95 * h) * mix(1., .52, wet); c = mix(c, uRock * vec3(1.35, 1.38, 1.30), drip * .30);
      float m = vT.x - uEvery * .5, j = clamp(floor(m / uEvery + .5), 0., floor((uLen - uEvery * .5) / uEvery)), dx = m - j * uEvery; vec3 to = vec3(-dx, 5.4 - vT.z, -1.7 - vT.y); float d2 = dot(to, to), up = .45 + .55 * clamp(nW.y * (to.y / sqrt(d2)) + .5, 0., 1.);
      vec3 light = uDay * dayAt(vT.x) * (.55 + .45 * smoothstep(-.3, .8, abs(nW.y))) + uLampC * 26. / (d2 + 12.) * up + vec3(.115, .122, .135); float sh = wet * pow(max(0., dot(reflect(normalize(vP - cameraPosition), nW), normalize(vec3(to.x * .0, 1., 0.) + nW * .4))), 14.) * .5;
      gl_FragColor = vec4((c + sh * .35) * light * uGain * (.55 + .45 * smoothstep(-.4, 1.2, vT.z)), 1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }` });
  const m0 = new THREE.Mesh(g, wall); m0.name = `${t.name} lining`; m0.receiveShadow = false;
  // the lamps: a small bright bar on the left of the crown, under a plain bracket
  const bar = new THREE.BoxGeometry(.16, .10, 1.1), lm = new THREE.InstancedMesh(bar, new THREE.ShaderMaterial({ uniforms: { uLampC: uniforms.uLampC, uGain: uniforms.uGain }, vertexShader: '#include <common>\n#include <logdepthbuf_pars_vertex>\nvoid main(){ gl_Position = projectionMatrix * modelViewMatrix * instanceMatrix * vec4(position, 1.);\n#include <logdepthbuf_vertex>\n}', fragmentShader: '#include <common>\n#include <logdepthbuf_pars_fragment>\nuniform vec3 uLampC; uniform float uGain; void main(){\n#include <logdepthbuf_fragment>\ngl_FragColor = vec4(mix(uLampC, vec3(1.), .5) * 3.2 * uGain, 1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' }), Math.max(1, lamps.length)), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), UP = V(0, 1, 0);
  lamps.forEach((m, i) => { const s = t.fromM + m, f = road.F(s), p = at(s, -1.7, 5.75); Q.setFromAxisAngle(UP, Math.atan2(f.fx, f.fz)); M.compose(p, Q, V(1, 1, 1)); lm.setMatrixAt(i, M); }); lm.count = lamps.length; lm.name = `${t.name} lamps`; lm.computeBoundingSphere();
  // the day at the far mouth, seen from the dark: a white opening that gives way to the view as the rider nears it
  const gp = [], gu = [], gi = []; for (const [s, sg] of [[t.fromM + .5, 0], [t.toM - .5, 1]]) { const o = gp.length / 3, c = at(s, 0, 2.6); gp.push(c.x, c.y, c.z); gu.push(0, sg); section.forEach(([l, y]) => { const p = at(s, l * 1.12, Math.max(-.2, y) + (y > 3 ? .5 : 0)); gp.push(p.x, p.y, p.z); gu.push(1, sg); }); for (let k = 0; k < K; k++) gi.push(o, o + 1 + k, o + 1 + ((k + 1) % K)); }
  const gg = new THREE.BufferGeometry(); gg.setAttribute('position', new THREE.Float32BufferAttribute(gp, 3)); gg.setAttribute('aU', new THREE.Float32BufferAttribute(gu, 2)); gg.setIndex(gi); gg.computeBoundingSphere(); const A = at(t.fromM, 0, 2), B = at(t.toM, 0, 2);
  const glow = new THREE.Mesh(gg, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { ...uniforms, uA: { value: A }, uB: { value: B }, uGlow: { value: H.glow } }, vertexShader: '#include <common>\n#include <logdepthbuf_pars_vertex>\nattribute vec2 aU; varying vec2 vU; varying float vK; uniform vec3 uA, uB; void main(){ vU = aU; vec3 ax = normalize(uB - uA), end = mix(uA, uB, aU.y); float d = dot(cameraPosition - end, ax) * (aU.y > .5 ? -1. : 1.), L = distance(uA, uB); vK = smoothstep(2., 34., d) * step(d, L) * step(distance(cameraPosition, uA + ax * dot(cameraPosition - uA, ax)), 9.); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.);\n#include <logdepthbuf_vertex>\n}',
    fragmentShader: '#include <common>\n#include <logdepthbuf_pars_fragment>\nuniform vec3 uDay; uniform float uGain, uGlow; varying vec2 vU; varying float vK; void main(){\n#include <logdepthbuf_fragment>\nfloat a = vK * uGlow; if (a < .004) discard; gl_FragColor = vec4(mix(uDay, vec3(1.), .55) * 2.6 * uGain, a);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' })); glow.name = `${t.name} daylight`; glow.renderOrder = 6;
  return { meshes: [m0, lm, glow], uniforms, disposables: [g, wall, bar, lm.material, gg, glow.material], frame: H.frame };
}

/** The mountain's face round a mouth: a grid of broken rock leaning back, with the opening left out; capY(l): how high it reaches at lateral l above the road. push(a, b, c, d, i): one four-sided piece. */
export function hewnFace(at, s, dir, capY, left, right, HW, WALL, push, rough = 1) {
  const arch = (l) => (Math.abs(l) < HW + .5 ? WALL + .8 * Math.sqrt(Math.max(0, (HW + .5) ** 2 - l * l)) + .2 : -1.6), X = []; for (let l = left; l < right; l += 1.5) X.push(l); X.push(right); for (const e of [-HW - .5, HW + .5]) if (!X.some((l) => Math.abs(l - e) < .02)) X.push(e); X.sort((a, b) => a - b);
  const rows = 14, bump = (l, y) => rough * (1.5 * Math.sin(l * .37 + y * .23) + 1.3 * Math.sin(l * .9 - y * .6 + 2) + .9 * Math.sin(y * 1.15 + l * .3) + .6 * Math.sin(l * 2.3 + y * 1.7)) * smooth(HW + .4, HW + 3, Math.hypot(l, Math.max(0, y - WALL) * 1.1)) + .5, pt = (l, k, lo) => { const hi = Math.max(lo + .3, capY(l)), y = lo + (hi - lo) * k / rows; return at(s - dir * (.05 + Math.max(-1.2, bump(l, y)) * -.55 + y * .30), l, y); };
  for (let i = 0; i < X.length - 1; i++) { const a = X[i], b = X[i + 1], mid = (a + b) / 2, open = Math.abs(mid) < HW + .5, la = open ? arch(Math.max(-HW - .49, Math.min(HW + .49, a))) : -1.6, lb = open ? arch(Math.max(-HW - .49, Math.min(HW + .49, b))) : -1.6; for (let k = 0; k < rows; k++) push(pt(a, k, la), pt(b, k, lb), pt(b, k + 1, lb), pt(a, k + 1, la), i + k); }
}
/** The concrete round a mouth: [[quad corners…]] of a band `wide` across, standing `out` m proud of the rock. */
export function hewnFrame(at, s, dir, HW, WALL, push, wide = .75, out = 1.1) {
  const n = 18, P = []; for (let i = 0; i <= n; i++) { const a = Math.PI - (i / n) * Math.PI; P.push([Math.cos(a), Math.sin(a)]); } const ring = (w) => [[-(HW + w), -1.2], ...P.map(([c, q]) => [(HW + w) * c, WALL + (HW * .8 + w) * q]), [HW + w, -1.2]], A = ring(.0), B = ring(wide), f = s + dir * out, b = s - dir * 1.2;
  for (let i = 0; i < A.length - 1; i++) { const [a, c, d, e] = [A[i], A[i + 1], B[i + 1], B[i]]; push(at(f, ...a), at(f, ...c), at(f, ...d), at(f, ...e)); push(at(f, ...e), at(f, ...d), at(b, ...d), at(b, ...e)); push(at(b, ...a), at(b, ...c), at(f, ...c), at(f, ...a)); }
}
