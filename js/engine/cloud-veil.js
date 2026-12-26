// Cloud that hangs round a peak, closes in and tears open again as the ride goes by. A scene asks: "cloudVeil": { lat, lon (the peak), reachM ([from, to]: how far round it), highM ([from, to] above the sea), sizeM ([260, 620]),
// count (46), windDeg (the compass way it blows to), mps (9), keys: [[metre, how much 0–1], …], liftM (0: as it clears it rises so far, its foot first) }. Soft puffs in one draw, each drifting on its way past the peak and forming anew upwind.
// The engine only (the phones' older world goes without). Silent. [castillo treatment, 24 Dec 2026]
import * as THREE from '../../vendor/three.js';
import { G, COMMON } from './lit.js';

const rng = (s) => () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646;
/** How much of it hangs there at s metres: between the keys, eased        pure */
export function veilAt(keys, s) { if (!keys?.length) return 0; if (s <= keys[0][0]) return keys[0][1]; for (let i = 1; i < keys.length; i++) if (s < keys[i][0]) { const [a, u] = keys[i - 1], [b, v] = keys[i], t = (s - a) / Math.max(1, b - a); return u + (v - u) * t * t * (3 - 2 * t); } return keys.at(-1)[1]; }
export class CloudVeil {
  constructor(q, toLocal) {
    this.q = q; const N = q.count || 46, r = rng(2675), o = toLocal(q.lat, q.lon), [r0, r1] = q.reachM || [500, 1700], [h0, h1] = q.highM || [1900, 2700], [s0, s1] = q.sizeM || [260, 620], a = (q.windDeg ?? 135) * Math.PI / 180, A = new Float32Array(N * 4), B = new Float32Array(N * 4);
    for (let i = 0; i < N; i++) { const t = r() * 6.283, d = r0 + (r1 - r0) * Math.sqrt(r()); const L = q.along ? [(r() - .5) * q.along[0], (r() - .5) * q.along[1]] : null;      // (along: [long, deep, bearing]: a bank that lies before a ridge, not a ring round a peak)
      const wa = q.along ? q.along[2] * Math.PI / 180 : 0; A.set([L ? o.x + Math.sin(wa) * L[0] + Math.cos(wa) * L[1] : o.x + Math.cos(t) * d, L ? o.z - Math.cos(wa) * L[0] + Math.sin(wa) * L[1] : o.z + Math.sin(t) * d, r(), h0 + (h1 - h0) * r() ** 1.3], i * 4); B.set([s0 + (s1 - s0) * r(), r(), r(), i / N], i * 4); }
    if (q.liftM) [...Array(N).keys()].sort((a, b) => A[b * 4 + 3] - A[a * 4 + 3]).forEach((i, k) => { B[i * 4 + 3] = k / N; });      // [transfagarasan treatment] (its foot goes first)
    const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.setAttribute('aA', new THREE.InstancedBufferAttribute(A, 4)); g.setAttribute('aB', new THREE.InstancedBufferAttribute(B, 4)); g.instanceCount = N;
    this.u = { uWay: { value: new THREE.Vector4(Math.sin(a), -Math.cos(a), q.acrossM || 1500, q.mps || 9) }, uAmt: { value: 0 }, uDense: { value: q.dense ?? .56 }, uLift: { value: q.liftM || 0 } };
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { ...G, ...this.u }, vertexShader: /* glsl */`${COMMON}
      attribute vec4 aA, aB; uniform vec4 uWay; uniform float uAmt, uLift; varying vec3 vP; varying vec2 vQ; varying vec4 vK;
      void main(){ float t = fract(aA.z + uTime * uWay.w / uWay.z); vec2 c = aA.xy + uWay.xy * (t - .5) * uWay.z; float size = aB.x * (.7 + .6 * t); vec3 C = vec3(c.x, aA.w + 90. * sin(t * 3.14159) + uLift * (1. - uAmt), c.y), to = uCam - C; float d = length(to); to /= max(d, 1.); vec3 X = normalize(cross(vec3(0., 1., 0.), to)), Y = cross(to, X); float side = sign(dot(X.xz, uWay.xy)) + .001;
        vP = C + X * position.x * size * 1.5 + Y * position.y * size * .60; vP.y += position.x * side * size * .12; vQ = position.xy; float own = smoothstep(aB.w, aB.w + .22, uAmt * 1.22); vK = vec4(smoothstep(0., .25, t) * smoothstep(1., .6, t) * own, aB.y, aB.z, side); gl_Position = vK.x > .003 ? projectionMatrix * viewMatrix * vec4(vP, 1.) : vec4(2., 2., 2., 1.); }`,
      fragmentShader: /* glsl */`${COMMON}
      uniform float uDense; varying vec3 vP; varying vec2 vQ; varying vec4 vK;
      void main(){ vec2 q = vec2(vQ.x * vK.w, vQ.y); float n = texture2D(uNoise, q * vec2(.13, .15) + vK.yz * 7. - vec2(uTime * .006, 0.)).r * .62 + texture2D(uNoise, q * vec2(.37, .43) + vK.zy * 5. - vec2(uTime * .013, 0.)).g * .38, body = smoothstep(1., .10, length(q)), a = smoothstep(.46, .86, n * .80 + body * .42) * body * vK.x; if (a < .006) discard;
        vec3 v = normalize(vP - uCam); float through = pow(max(dot(v, uSunDir), 0.), 4.), up = .5 + .5 * q.y; vec3 c = uSunCol * (.035 + .075 * up * n * 1.6 + .03 * through) + uSkyAmb * (.62 + .24 * up); gl_FragColor = vec4(air(c, vP), a * uDense); }` });
    this.mesh = new THREE.Mesh(g, m); this.mesh.name = 'Cloud veil'; this.mesh.frustumCulled = false; this.mesh.renderOrder = 5; this.mesh.castShadow = this.mesh.receiveShadow = false; this.mesh.visible = false; this.mesh.raycast = () => {};
  }
  tick(s) { const k = veilAt(this.q.keys, s); this.u.uAmt.value = k; this.mesh.visible = k > .004; }
  dispose() { this.mesh.geometry.dispose(); this.mesh.material.dispose(); this.mesh.removeFromParent(); }
}
