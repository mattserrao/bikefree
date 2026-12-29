// A storm that passes over the far side of a lake or a plain while the sun stays on the rider: a dark flat cloud base under a white head, curtains of rain hanging from it down to the ground, its shadow on the water, and where the rain meets the sun's own angle a piece of a rainbow. [songkul treatment, 26 Dec 2026]
//
//   scene "farStorm": { "from": [lat, lon], "to": [lat, lon]: where its middle stands at the first and at the last of "keys", "keys": [[ride's metre, how strong 0–1], …], "groundM": the height it rains on, m above the sea, "baseM": its base over that, 900; "topM": its head, 4200; "wideM": how broad it is, 11000; "bow": 0–1 the rainbow, .5; "shadeM": how deep its shadow lies on the ground, 0: none; "taper": 0–1 its head falls away to both sides instead of ending upright, 0 [chicago] }
//   const F = new FarStorm(cfg, (lat, lon) → { x, z })      F.tick(the ride's metre) · F.mesh · F.dispose()
// One draw, none while its strength is 0. Off unless a scene asks; the engine only.
import * as THREE from '../../vendor/three.js';
import { G, COMMON } from './lit.js';

/** { k: strength, at: 0–1 of its way } for a rider at metre s        pure */
export function stormAt(keys, s) {
  const a = keys[0], z = keys[keys.length - 1], at = Math.max(0, Math.min(1, (s - a[0]) / Math.max(1, z[0] - a[0]))); if (s <= a[0]) return { k: a[1], at }; if (s >= z[0]) return { k: z[1], at };
  const i = keys.findIndex((q) => q[0] > s), p = keys[i - 1], q = keys[i], t = (s - p[0]) / (q[0] - p[0]); return { k: p[1] + (q[1] - p[1]) * t * t * (3 - 2 * t), at };
}

export class FarStorm {
  constructor(q, toLocal) {
    this.q = q; this.a = toLocal(...q.from); this.b = toLocal(...q.to); const N = 24, P = [], I = [];
    for (let i = 0; i <= N; i++) for (const y of [0, 1]) P.push(i / N * 2 - 1, y, 0);      // (a curtain bent round the rider, z 0; its shadow on the ground, z 1)
    for (let i = 0; i < N; i++) { const k = i * 2; I.push(k, k + 2, k + 1, k + 1, k + 2, k + 3); }
    if (q.shadeM) { const k = P.length / 3; P.push(-1, 0, 1, 1, 0, 1, 1, 1, 1, -1, 1, 1); I.push(k, k + 1, k + 2, k, k + 2, k + 3); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I);
    this.u = { uMid: { value: new THREE.Vector2(this.a.x, this.a.z) }, uK: { value: 0 }, uSize: { value: new THREE.Vector4(q.groundM, q.baseM ?? 900, q.topM ?? 4200, (q.wideM ?? 11000) / 2) }, uBow: { value: q.bow ?? .5 }, uDeep: { value: q.shadeM || 0 }, uTaper: { value: q.taper || 0 } };
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { ...G, ...this.u }, vertexShader: /* glsl */`${COMMON}
      uniform vec2 uMid; uniform vec4 uSize; uniform float uDeep; varying vec3 vP; varying vec3 vQ;
      void main(){ vec2 d = uMid - uCam.xz, f = normalize(d), s = vec2(-f.y, f.x); float far = length(d), a = position.x * uSize.w / far; vQ = position; vec3 P;
        if (position.z < .5) { vec2 w = f * cos(a) + s * sin(a); P = vec3(uCam.x + w.x * far, uSize.x - 40. + position.y * (uSize.z + 40.), uCam.z + w.y * far); } else { vec2 c = uMid + s * position.x * uSize.w * 1.05 + f * (position.y * 1.5 - 1.) * uDeep; P = vec3(c.x, uSize.x + 5., c.y); }
        vP = P; gl_Position = projectionMatrix * viewMatrix * vec4(P, 1.); }`,
      fragmentShader: /* glsl */`${COMMON}
      uniform vec4 uSize; uniform float uK, uBow, uTaper; varying vec3 vP; varying vec3 vQ;
      vec3 bowC(float t){ return clamp(vec3(1.5 - abs(t - .92) * 4.2, 1.35 - abs(t - .52) * 3.6, 1.4 - abs(t - .14) * 4.4), 0., 1.); }
      void main(){ float x = vQ.x, side = smoothstep(1., .62, abs(x));
        if (vQ.z > .5) { float e = smoothstep(1., .45, length(vec2(x, vQ.y * 2. - 1.))); gl_FragColor = vec4(uSkyAmb * vec3(.10, .15, .20), e * .55 * uK); return; }
        float h = vP.y - uSize.x, b = uSize.y, t = h / uSize.z, drift = uTime * .0009; vec2 p = vec2(x * 2.3, h / uSize.w * 2.3);
        float n1 = texture2D(uNoise, p * .19 + vec2(drift, 0.)).r, n2 = texture2D(uNoise, p * .52 + vec2(drift * 1.6, .3)).r, n3 = texture2D(uNoise, p * 1.35 + vec2(drift * 2.2, .7)).r, n = n1 * .5 + n2 * .32 + n3 * .18;
        float tower = .5 + .5 * sin(x * 7.4 + 1.1) * cos(x * 3.1 - .4), dome = min(.93, mix(.70, .32, smoothstep(.1, 1., abs(x + .10))) + .16 * tower + (n - .5) * .95) * mix(1., smoothstep(1.02, .30, abs(x)) + (n2 - .5) * .22, uTaper), head = smoothstep(dome + .05, dome - .07, t) * smoothstep(b * .80 + (n2 - .5) * b * .5, b * 1.14 + (n2 - .5) * b * .5, h) * smoothstep(1., .80, abs(x) + (n - .5) * .5);      // (the cloud over its ragged base)
        float lit = texture2D(uNoise, p * .52 + vec2(drift * 1.6, .3) + vec2(.018, .030)).r - n2, sunny = clamp(.42 + lit * 2.6 + (t - .30) * .9, 0., 1.); float amb = dot(uSkyAmb, vec3(.33)); vec3 grey = amb * vec3(.80, .93, 1.12); vec3 c = mix(grey * mix(.20, .34, n2), uSunCol * .22 + uSkyAmb * .62, sunny * sunny * smoothstep(b * 1.7, b * 3.4, h + (n1 - .5) * b * 2.4));
        float shaft = texture2D(uNoise, vec2(x * .62 + drift * 2., .37)).r, line = texture2D(uNoise, vec2(x * 4.2 + h / uSize.w * .55 + drift * 3., h / uSize.w * .22 + uTime * .010)).g, rain = (.30 + .85 * smoothstep(.30, .58, shaft)) * (.62 + .60 * line) * smoothstep(b * 1.25, b * .7, h) * side;      // (rain in shafts, slanting on the wind)
        vec3 wet = grey * mix(.52, .27, clamp(h / b, 0., 1.)); float a = head, r = clamp(rain, 0., 1.) * .93; vec3 col = mix(wet, c, a / max(a + r * (1. - a), .001)); a = a + r * (1. - a);
        float ang = degrees(acos(clamp(dot(normalize(vP - uCam), -uSunDir), -1., 1.))), w = (ang - 40.4) / 1.7; vec3 bow = w > -.1 && w < 1.1 ? bowC(w) * smoothstep(-.1, .12, w) * smoothstep(1.1, .88, w) : vec3(0.); col += bow * uBow * uSunCol * .17 * smoothstep(.12, .5, max(r, a * .55)) * smoothstep(b * 2.3, b * .5, h);
        a *= uK * smoothstep(-.02, .015, t + .02); if (a < .004) discard; vec3 hazy = air(col, vP); gl_FragColor = vec4(mix(col, hazy, .55), a * .97); }` });
    this.mesh = new THREE.Mesh(g, m); this.mesh.name = 'Far storm'; this.mesh.frustumCulled = false; this.mesh.renderOrder = 5; this.mesh.castShadow = this.mesh.receiveShadow = false; this.mesh.raycast = () => {}; this.mesh.visible = false;
  }
  tick(s) { const q = stormAt(this.q.keys, s); this.mesh.visible = q.k > .004; this.u.uK.value = q.k; this.u.uMid.value.set(this.a.x + (this.b.x - this.a.x) * q.at, this.a.z + (this.b.z - this.a.z) * q.at); }
  dispose() { this.mesh.geometry.dispose(); this.mesh.material.dispose(); this.mesh.removeFromParent(); }
}
