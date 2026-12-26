// A river of cloud that pours over a ridge and down its far side, slowly, and dissolves at the bottom: a real sight where a trade wind banks cloud against a crater's wall. A scene asks: "cloudFall": [{ path: [[lat, lon], … up to 10] (from behind the ridge down to where it is gone), widthM (or [at its head, at its foot]),
// count (260), sizeM ([120, 260]), mps (9), deepM (70: how thick it lies), amount (1), keys: [[metre of the ride, how much 0–1], …] (all along unless given) }]. Soft puffs in one draw, each going down the path over the ground as it is, faster where it falls.
// [stelvio treatment, 25 Dec 2026] front: [[metre of the ride, how far down the path it has come 0–1], …]: it breaks off at the head and runs down as the ride goes on (ice off a hanging glacier); liftM: so far over the land it runs (a placed mountain stands on it).
// [aoraki treatment] billow: true: powder snow, in white heads with shade between them, where cloud is one soft veil.
// The engine only (the phones' older world goes without). Silent. [haleakala treatment, 24 Dec 2026]
import * as THREE from '../../vendor/three.js';
import { G, COMMON } from './lit.js';
import { veilAt } from './cloud-veil.js';

const MAX = 10, rng = (s) => () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646;
/** The path in the shader's form: [x, z, metres so far] for each point, the last one repeated        pure */
export function pathOf(P) { const o = []; let l = 0; P.slice(0, MAX).forEach((p, i) => { if (i) l += Math.hypot(p.x - P[i - 1].x, p.z - P[i - 1].z); o.push([p.x, p.z, l]); }); while (o.length < MAX) o.push([...o.at(-1)]); return { points: o, lengthM: l }; }
export class CloudFall {
  constructor(q, toLocal, low = false) {
    this.q = q; const P = pathOf(q.path.map(([la, lo]) => toLocal(la, lo))), N = Math.round((q.count || 260) * (low ? .5 : 1)), r = rng(q.seed || 4711), [s0, s1] = q.sizeM || [120, 260], [w0, w1] = [].concat(q.widthM ?? 700, q.widthM ?? 700), A = new Float32Array(N * 4), B = new Float32Array(N * 4);
    for (let i = 0; i < N; i++) { const a = r() * 2 - 1; A.set([(i + r()) / N, Math.sign(a) * Math.abs(a) ** 1.25, r(), r()], i * 4); B.set([s0 + (s1 - s0) * r(), r(), r(), .85 + .3 * r()], i * 4); }
    const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.setAttribute('aA', new THREE.InstancedBufferAttribute(A, 4)); g.setAttribute('aB', new THREE.InstancedBufferAttribute(B, 4)); g.instanceCount = N;
    this.u = { uWay: { value: P.points.map((v) => new THREE.Vector3(...v)) }, uFall: { value: new THREE.Vector4(P.lengthM, q.mps || 9, w0, w1) }, uDeep: { value: q.deepM ?? 70 }, uAmt: { value: 0 }, ...(q.front ? { uFront: { value: 0 } } : {}) };
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { ...G, ...this.u }, vertexShader: /* glsl */`${COMMON}
      attribute vec4 aA, aB; uniform vec3 uWay[${MAX}]; uniform vec4 uFall; uniform float uDeep; ${q.front ? 'uniform float uFront; ' : ''}varying vec3 vP; varying vec2 vQ; varying vec4 vK;
      void main(){ float t = fract(aA.x + uTime * uFall.y * aB.w / uFall.x), at = t * uFall.x; vec2 c = uWay[0].xy, d = vec2(1., 0.);
        for (int i = 1; i < ${MAX}; i++) { float a = uWay[i - 1].z, b = uWay[i].z; if (b > a && at >= a) { float k = clamp((at - a) / (b - a), 0., 1.); c = mix(uWay[i - 1].xy, uWay[i].xy, k); d = normalize(uWay[i].xy - uWay[i - 1].xy); } }
        float w = mix(uFall.z, uFall.w, t); c += vec2(-d.y, d.x) * (aA.y * w * .5 + sin(t * 9. + aA.w * 6.) * w * .05); float size = aB.x * (.75 + .5 * t), gr = max(landLin(c), max(landLin(c + d * size * .5), landLin(c - d * size * .5)) - size * .35); vec3 C = vec3(c.x, gr + size * .06 + uDeep * aA.z * (1. - .75 * abs(aA.y)) * (1. - .5 * t)${q.liftM ? ` + ${(+q.liftM).toFixed(1)}` : ''}, c.y);
        vec3 to = uCam - C; float L = length(to); to /= max(L, 1.); vec3 X = normalize(cross(vec3(0., 1., 0.), to)), Y = cross(to, X); float side = sign(dot(X.xz, d)) + .001;
        // (the puff lies along the slope it runs down)
        float dip = clamp((landLin(c + d * 60.) - landLin(c - d * 60.)) / 120., -1.1, .8) * dot(X.xz, d); vP = C + (X + vec3(0., dip * .8, 0.)) * position.x * size * ${q.billow ? '1.05' : '1.35'} + Y * position.y * size * ${q.billow ? '.80' : '.46'}; vQ = position.xy; vK = vec4(smoothstep(0., .10, t) * smoothstep(1., .66, t) * smoothstep(40., 260., L), aB.y, aB.z, side); ${q.front ? 'vK.x *= smoothstep(uFront, uFront - .16, t); ' : ''}gl_Position = projectionMatrix * viewMatrix * vec4(vP, 1.); }`,
      fragmentShader: /* glsl */`${COMMON}
      uniform float uAmt; varying vec3 vP; varying vec2 vQ; varying vec4 vK;
      void main(){ vec2 q = vec2(vQ.x * vK.w, vQ.y); float n = texture2D(uNoise, q * vec2(.12, .15) + vK.yz * 7. - vec2(uTime * .008, 0.)).r * .58 + texture2D(uNoise, q * vec2(.34, .41) + vK.zy * 5. - vec2(uTime * .017, 0.)).g * .42, body = smoothstep(1., .08, length(q)), a = smoothstep(.36, .80, n * .74 + body * .42) * body * vK.x * uAmt; if (a < .006) discard;
        a *= smoothstep(-14., 40., vP.y - landLin(vP.xz));
        vec3 v = normalize(vP - uCam); float through = pow(max(dot(v, uSunDir), 0.), 4.), up = .5 + .5 * q.y; vec3 c = uSunCol * (.060 + .125 * up * n * 1.6 + .06 * through) + uSkyAmb * (.70 + .28 * up); ${q.billow ? `vec3 sv = normalize((viewMatrix * vec4(uSunDir, 0.)).xyz), nb = normalize(vec3(vQ.x, vQ.y, .55) + 1.5 * vec3(texture2D(uNoise, q * .22 + vK.yz * 3.).r - .5, texture2D(uNoise, q * .22 + vK.zy * 3. + .3).r - .5, 0.)); float bl = .47 + .20 * dot(nb, sv) + .55 * (n - .5); c = vec3(dot(uSunCol * .23 + uSkyAmb * .62, vec3(.3, .59, .11))) * vec3(.97, 1., 1.04) * mix(.40, 1.14, smoothstep(.34, .64, bl)); a = smoothstep(.10, .62, a) * 1.5; ` : ''}gl_FragColor = vec4(air(c, vP), a * .56); }` });
    this.mesh = new THREE.Mesh(g, m); this.mesh.name = 'Cloud fall'; this.mesh.frustumCulled = false; this.mesh.renderOrder = 6.4; this.mesh.castShadow = this.mesh.receiveShadow = false; this.mesh.visible = false; this.mesh.raycast = () => {};
  }
  tick(s) { const k = (this.q.keys ? veilAt(this.q.keys, s) : 1) * (this.q.amount ?? 1); this.u.uAmt.value = k; if (this.q.front) this.u.uFront.value = veilAt(this.q.front, s) * 1.2; this.mesh.visible = k > .004; }
  dispose() { this.mesh.geometry.dispose(); this.mesh.material.dispose(); this.mesh.removeFromParent(); }
}
