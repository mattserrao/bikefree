// A cloud that hides a far mountain and draws away from it as the rider comes on. A scene asks: "summitCloud": { lat, lon (the summit), fromM (the ride's metre where it begins to open), toM (where the mountain stands clear), baseM, topM (how high it lies, m above the sea), wideM (how far it reaches to each side), count (46), sizeM ([1500, 3600]), left (0–1: how much stays, a collar under the summit) }.
// Soft banks in one draw, lit by the ride's own sun. The engine only. [denali treatment, 24 Dec 2026]
import * as THREE from '../../vendor/three.js';
import { G, COMMON } from './lit.js';

const rng = (s) => () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646;
/** 1 closed … 0 open, s metres into the ride        pure */
export const closedAt = (q, s) => { const t = Math.max(0, Math.min(1, (s - q.fromM) / Math.max(1, q.toM - q.fromM))); return 1 - t * t * (3 - 2 * t); };
export class SummitCloud {
  constructor(q, at, low = false) {
    this.q = q; this.at = at; const N = Math.round((q.count || 46) * (low ? .5 : 1)), r = rng(733), A = new Float32Array(N * 4), B = new Float32Array(N * 4), [s0, s1] = q.sizeM || [1500, 3600];
    for (let i = 0; i < N; i++) { const h = r(), a = (i + r()) / N * 2 - 1; A.set([a * q.wideM * (1 - .35 * h), q.baseM + (q.topM - q.baseM) * h, (r() - .5) * 1800 - 2200, r()], i * 4); B.set([s0 + (s1 - s0) * r() * (1 - .3 * h), r(), r(), h], i * 4); }
    const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.setAttribute('aA', new THREE.InstancedBufferAttribute(A, 4)); g.setAttribute('aB', new THREE.InstancedBufferAttribute(B, 4)); g.instanceCount = N;
    this.u = { uPeak: { value: new THREE.Vector2(at.x, at.z) }, uShut: { value: 1 }, uLeft: { value: q.left ?? .25 } };
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { ...G, ...this.u }, vertexShader: /* glsl */`${COMMON}
      attribute vec4 aA, aB; uniform vec2 uPeak; uniform float uShut, uLeft; varying vec3 vP; varying vec2 vQ; varying vec4 vK;
      void main(){ vec2 f = normalize(uPeak - uCam.xz), s = vec2(-f.y, f.x); float open = 1. - uShut, x = aA.x + sign(aA.x + .001) * open * (1800. + 5200. * aB.z) + sin(uTime * .010 + aA.w * 6.3) * 260., y = aA.y - open * aB.w * 900.; vec2 c = uPeak + s * x + f * aA.z; float size = aB.x;
        vec3 C = vec3(c.x, y, c.y), P = C + vec3(s.x, 0., s.y) * position.x * size * 1.5 + vec3(0., 1., 0.) * position.y * size * .52; vP = P; vQ = position.xy; float keep = mix(1., aB.w < .42 ? uLeft * 1.6 : 0., smoothstep(.15 + .5 * aA.w, .5 + .5 * aA.w, open)); vK = vec4(keep, aB.y, aA.w, aB.w); gl_Position = projectionMatrix * viewMatrix * vec4(P, 1.); }`,
      fragmentShader: /* glsl */`${COMMON}
      varying vec3 vP; varying vec2 vQ; varying vec4 vK;
      void main(){ vec2 q = vQ; float n = texture2D(uNoise, q * vec2(.13, .09) + vK.yz * 7. + uTime * .0006).r * .55 + texture2D(uNoise, q * vec2(.37, .26) + vK.zy * 5. - uTime * .0011).g * .30 + texture2D(uNoise, q * vec2(.95, .70) + vK.yz * 3.).b * .15, body = smoothstep(1., .10, length(q)), a = smoothstep(.42, .74, body * .66 + n * .66 - .12) * vK.x; if (a < .004) discard;
        vec3 v = normalize(vP - uCam); float up = clamp(.5 + .5 * q.y + (n - .5) * 1.2, 0., 1.), through = pow(max(dot(v, uSunDir), 0.), 6.); vec3 c = uSunCol * (.10 + .20 * up + .18 * through) + uSkyAmb * (.72 + .34 * up); gl_FragColor = vec4(air(c, vP), a * .94); }` });
    this.mesh = new THREE.Mesh(g, m); this.mesh.name = 'Summit cloud'; this.mesh.frustumCulled = false; this.mesh.renderOrder = 6; this.mesh.castShadow = this.mesh.receiveShadow = false; this.mesh.raycast = () => {};
  }
  tick(s) { this.u.uShut.value = closedAt(this.q, s); }
  dispose() { this.mesh.geometry.dispose(); this.mesh.material.dispose(); this.mesh.removeFromParent(); }
}
