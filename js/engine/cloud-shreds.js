// Shreds of cloud torn over a ridge and across the road by a hard wind. A scene asks: "cloudShreds": { fromM, toM (where the road lies in it), windDeg (the compass way it blows to), mps (14), count (90), sizeM ([14, 40]),
// highM ([1, 34]: above the ground), acrossM (260: how long its way is), amount (1) }. Soft puffs in one draw, each on its own way over the ground, thinner where it comes near the eye, the ground or the end of its way;
// outside its stretch it fades out and is not drawn. The engine only (the phones' older world goes without). Silent. [ventoux treatment, 23 Dec 2026]
import * as THREE from '../../vendor/three.js';
import { G, COMMON } from './lit.js';

const rng = (s) => () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646, ease = (k) => { const t = Math.max(0, Math.min(1, k)); return t * t * (3 - 2 * t); };
/** How much of it there is at s metres        pure */
export const shredsAt = (q, s, soft = 170) => Math.min(ease((s - (q.fromM - soft)) / soft), ease((q.toM + soft - s) / soft));
export class CloudShreds {
  constructor(q, frameAt, low = false) {
    this.q = q; const N = Math.round((q.count || 90) * (low ? .45 : 1)), r = rng(1909), [s0, s1] = q.sizeM || [14, 40], [h0, h1] = q.highM || [1, 34], a = (q.windDeg ?? 160) * Math.PI / 180, A = new Float32Array(N * 4), B = new Float32Array(N * 4);
    for (let i = 0; i < N; i++) { const p = frameAt(q.fromM + (q.toM - q.fromM) * (i + r()) / N), k = r(); A.set([p.x + (r() - .5) * 40, p.z + (r() - .5) * 40, r(), h0 + (h1 - h0) * k * k], i * 4); B.set([s0 + (s1 - s0) * r(), r(), .75 + .5 * r(), r()], i * 4); }
    const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.setAttribute('aA', new THREE.InstancedBufferAttribute(A, 4)); g.setAttribute('aB', new THREE.InstancedBufferAttribute(B, 4)); g.instanceCount = N;
    this.u = { uWay: { value: new THREE.Vector4(Math.sin(a), -Math.cos(a), q.acrossM || 260, q.mps || 14) }, uAmt: { value: 0 } };
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { ...G, ...this.u }, vertexShader: /* glsl */`${COMMON}
      attribute vec4 aA, aB; uniform vec4 uWay; varying vec3 vP; varying vec2 vQ; varying vec4 vK;
      void main(){ float t = fract(aA.z + uTime * uWay.w * aB.z / uWay.z), run = (t - .5) * uWay.z; vec2 c = aA.xy + uWay.xy * run + vec2(-uWay.y, uWay.x) * sin(t * 5. + aB.w * 6.) * 7.; float gr = land(c), size = aB.x * (.65 + .7 * t); vec3 C = vec3(c.x, gr + aA.w + size * .28, c.y);
        vec3 to = uCam - C; float d = length(to); to /= max(d, .01); vec3 X = normalize(cross(vec3(0., 1., 0.), to)), Y = cross(to, X); float side = sign(dot(X.xz, uWay.xy)) + .001; vec3 P = C + X * position.x * size * 1.55 + Y * position.y * size * .62; P.y += position.x * side * size * .16;
        vP = P; vQ = position.xy; vK = vec4(smoothstep(0., .22, t) * smoothstep(1., .62, t) * smoothstep(7., 30., d) * smoothstep(900., 500., d), aB.y, aB.w, side); gl_Position = projectionMatrix * viewMatrix * vec4(P, 1.); }`,
      fragmentShader: /* glsl */`${COMMON}
      uniform float uAmt; varying vec3 vP; varying vec2 vQ; varying vec4 vK;
      void main(){ vec2 q = vec2(vQ.x * vK.w, vQ.y); float n = texture2D(uNoise, q * vec2(.11, .17) + vK.yz * 7. - vec2(uTime * .021, 0.)).r * .6 + texture2D(uNoise, q * vec2(.31, .47) + vK.zy * 5. - vec2(uTime * .06, 0.)).g * .4, body = smoothstep(1., .15, length(q * vec2(.95, 1.))), a = smoothstep(.40, .78, body * .62 + n * .72 - .16) * vK.x * uAmt * smoothstep(0., 5., vP.y - land(vP.xz)); if (a < .004) discard;
        vec3 v = normalize(vP - uCam); float through = pow(max(dot(v, uSunDir), 0.), 5.), up = .5 + .5 * q.y; vec3 c = uSunCol * (.17 + .10 * up + .26 * through) + uSkyAmb * (.80 + .25 * up); gl_FragColor = vec4(air(c, vP), a * .82); }` });
    this.mesh = new THREE.Mesh(g, m); this.mesh.name = 'Cloud shreds'; this.mesh.frustumCulled = false; this.mesh.renderOrder = 7; this.mesh.castShadow = this.mesh.receiveShadow = false; this.mesh.visible = false; this.mesh.raycast = () => {};
  }
  tick(s) { const k = shredsAt(this.q, s) * (this.q.amount ?? 1); this.u.uAmt.value = k; this.mesh.visible = k > .004; }
  dispose() { this.mesh.geometry.dispose(); this.mesh.material.dispose(); this.mesh.removeFromParent(); }
}
