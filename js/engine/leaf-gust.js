// A gust strips the trees: autumn leaves stream across the road on a hard wind, turning over and over, and some tumble along the ground. A scene asks:
// "leafGust": { zones: [{ fromM, toM, k (how much, 0–1) }], colors: ['#d9982e', …], windDeg (the compass way it blows to), mps (11), count (900), sizeM (.085) }.
// The leaves live in a box that travels with the eye and wraps at its edges, so each keeps its place in the world as one rides through. One draw; the engine only, not on Light. Silent. [castillo treatment, 24 Dec 2026]
import * as THREE from '../../vendor/three.js';
import { G, COMMON } from './lit.js';

const rng = (s) => () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646, ease = (k) => { const t = Math.max(0, Math.min(1, k)); return t * t * (3 - 2 * t); };
/** How much of it there is at s metres        pure */
export const gustAt = (zones, s, soft = 130) => (zones || []).reduce((a, z) => Math.max(a, (z.k ?? 1) * Math.min(ease((s - z.fromM) / soft), ease((z.toM - s) / soft))), 0);
export class LeafGust {
  constructor(q) {
    this.q = q; const N = q.count || 900, r = rng(4611), A = new Float32Array(N * 4), B = new Float32Array(N * 4), C = new Float32Array(N * 3), K = (q.colors || ['#d9982e', '#c0641f', '#9a3a1c']).map((c) => new THREE.Color(c)), a = (q.windDeg ?? 135) * Math.PI / 180;
    for (let i = 0; i < N; i++) { A.set([r(), r(), r(), r()], i * 4); B.set([r(), r() < .38 ? 1 : 0, r(), r()], i * 4); const c = K[Math.floor(r() * K.length)], l = .8 + .4 * r(); C.set([c.r * l, c.g * l, c.b * l], i * 3); }
    const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([0, -1.1, 0, .52, -.42, .08, .55, .30, .10, 0, 1.1, 0, -.55, .30, .10, -.52, -.42, .08], 3)); g.setIndex([0, 1, 2, 0, 2, 3, 0, 3, 4, 0, 4, 5]); for (const [n, v, k] of [['aA', A, 4], ['aB', B, 4], ['aC', C, 3]]) g.setAttribute(n, new THREE.InstancedBufferAttribute(v, k)); g.instanceCount = N;
    this.u = { uWay: { value: new THREE.Vector4(Math.sin(a), -Math.cos(a), q.mps || 11, q.sizeM || .085) }, uAmt: { value: 0 } };
    const m = new THREE.ShaderMaterial({ side: THREE.DoubleSide, forceSinglePass: true, transparent: true, depthWrite: false, uniforms: { ...G, ...this.u }, vertexShader: /* glsl */`${COMMON}
      attribute vec4 aA, aB; attribute vec3 aC; uniform vec4 uWay; uniform float uAmt; varying vec3 vN, vP, vC; varying float vK;
      void main(){ vec3 B = vec3(46., 11., 46.); float low = aB.y, run = uTime * uWay.z * mix(.75 + .5 * aB.x, .42 + .3 * aB.x, low), gust = .5 + .5 * sin(uTime * .9 + aA.x * 1.5); vec2 side = vec2(-uWay.y, uWay.x);
        vec2 c = aA.xz * B.xz + uWay.xy * run + side * sin(uTime * (1.1 + aB.z) + aB.w * 6.283) * 1.3; vec2 o = uCam.xz; c = mod(c - o + B.xz * .5, B.xz) - B.xz * .5 + o; float gr = land(c), high = low > .5 ? .06 + .55 * pow(abs(sin(uTime * (2.2 + aB.z * 2.) + aB.w * 6.283)), 2.) * gust : .5 + 9. * aA.y + .8 * sin(uTime * (1.3 + aB.z) + aB.x * 6.283);
        vec3 C = vec3(c.x, gr + high, c.y); float d = distance(C, uCam), t = uTime * (5. + 5. * aB.z) + aB.w * 6.283, w = max(uWay.w * (.75 + .5 * aB.x), d * .0016); vec3 Q = position * w, N = vec3(0., 0., 1.); float s1 = sin(t), c1 = cos(t), s2 = sin(t * .63 + aB.x * 6.), c2 = cos(t * .63 + aB.x * 6.);
        Q.yz = mat2(c1, s1, -s1, c1) * Q.yz; N.yz = mat2(c1, s1, -s1, c1) * N.yz; Q.xz = mat2(c2, s2, -s2, c2) * Q.xz; N.xz = mat2(c2, s2, -s2, c2) * N.xz; vP = C + Q; vN = N; vC = aC;
        vK = step(aA.w, uAmt * (.55 + .45 * gust)) * smoothstep(23., 17., length(c - o)) * smoothstep(2.6, 5.5, d); gl_Position = vK > .01 ? projectionMatrix * viewMatrix * vec4(vP, 1.) : vec4(2., 2., 2., 1.); }`,
      fragmentShader: /* glsl */`${COMMON}
      varying vec3 vN, vP, vC; varying float vK;
      void main(){ vec3 v = normalize(vP - uCam); float n = dot(normalize(vN), uSunDir), face = sign(dot(vN, -v)), lit = max(n * face, 0.), through = max(-n * face, 0.); float sh = lightAt(vP.xz).r; gl_FragColor = vec4(air(vC * (uSunCol * (lit * .30 + through * .34) * (.35 + .65 * sh) + uSkyAmb * .55), vP), vK); }` });
    this.mesh = new THREE.Mesh(g, m); this.mesh.name = 'Leaf gust'; this.mesh.frustumCulled = false; this.mesh.renderOrder = 6; this.mesh.castShadow = this.mesh.receiveShadow = false; this.mesh.visible = false; this.mesh.raycast = () => {};
  }
  tick(s) { const k = gustAt(this.q.zones, s); this.u.uAmt.value = k; this.mesh.visible = k > .01; }
  dispose() { this.mesh.geometry.dispose(); this.mesh.material.dispose(); this.mesh.removeFromParent(); }
}
