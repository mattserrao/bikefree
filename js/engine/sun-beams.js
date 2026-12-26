// Sunlight standing between the boles of a wood: long soft beams that slant down from the gaps in the crowns to the floor, brighter toward the sun, opening and closing as the ride moves the gaps past it. [giants treatment, 25 Dec 2026]
//   scene "sunBeams": { "zones": [[fromM, toM, how strong 0–1], …], "everyM": 7 (one beam for so many metres of road), "acrossM": 30 (how far to either side), "highM": 44, "wideM": [.7, 2.6], "k": 1 }        the engine only, not on Light
//   const B = new SunBeams(cfg, { frameAt, heightAt })      B.mesh · B.tick(s) · B.dispose()        beamAt(zones, s) pure
// Each stands where it stands in the world, along the sun as it is just now; one draw for all of them, nothing where no zone is.
import * as THREE from '../../vendor/three.js';
import { G, COMMON } from './lit.js';

const rng = (s) => () => { s |= 0; s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }, ease = (t) => { const k = Math.max(0, Math.min(1, t)); return k * k * (3 - 2 * k); };
/** how strong the beams are at metre s, easing in and out over 120 m        pure */
export const beamAt = (zones, s, soft = 120) => (zones || []).reduce((a, [f, t, k = 1]) => Math.max(a, k * Math.min(ease((s - f) / soft + 1), ease((t - s) / soft + 1))), 0);

export class SunBeams {
  constructor(q, { frameAt, heightAt }) {
    this.q = q; const r = rng(7411), A = [], B = [], step = q.everyM || 7, X = q.acrossM || 30, [w0, w1] = q.wideM || [.9, 3.6];
    for (const [f, t, k = 1] of q.zones || []) for (let m = f; m < t; m += step * (.5 + r())) { const f1 = frameAt(m), a = r(), sd = r() < .5 ? -1 : 1, off = a < .22 ? (r() - .5) * 7 : sd * (4 + (X - 4) * r() ** 1.3), x = f1.x - f1.fz * off, z = f1.z + f1.fx * off, n = 1 + Math.floor(r() * 3); for (let i = 0; i < n; i++) { const dx = (r() - .5) * 5, dz = (r() - .5) * 5; A.push(x + dx, heightAt(x + dx, z + dz), z + dz, w0 + (w1 - w0) * r() ** 2); B.push(r(), r(), k * (.45 + .55 * r()), q.highM || 44); } }
    const g = new THREE.InstancedBufferGeometry(), P = [], I = []; for (let i = 0; i <= 6; i++) for (const s of [-1, 1]) P.push(s, i / 6, 0); for (let i = 0; i < 6; i++) { const a = i * 2; I.push(a, a + 1, a + 3, a, a + 3, a + 2); } g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.setAttribute('aA', new THREE.InstancedBufferAttribute(new Float32Array(A), 4)); g.setAttribute('aB', new THREE.InstancedBufferAttribute(new Float32Array(B), 4)); g.instanceCount = A.length / 4;
    this.u = { uK: { value: 0 } };
    const m = new THREE.ShaderMaterial({ side: THREE.DoubleSide, transparent: true, depthWrite: false, forceSinglePass: true, blending: THREE.AdditiveBlending, uniforms: { ...G, ...this.u }, vertexShader: /* glsl */`${COMMON}
      attribute vec4 aA, aB; uniform float uK; varying vec2 vQ; varying float vA; varying vec3 vP;
      void main(){ vec3 S = normalize(uSunDir); float el = max(S.y, .12), L = min(aB.w / el, 95.), d0 = distance(aA.xz, uCam.xz); vec3 p = aA.xyz + S * (position.y * L - .6), to = normalize(p - uCam), side = normalize(cross(S, to) + 1e-5); float w = aA.w * (.75 + .9 * position.y); p += side * position.x * w; vP = p; vQ = vec2(position.x, position.y);
        float open = texture2D(uNoise, (aA.xz + uCam.xz * .55) / 61. + aB.xy * 3.).r, gap = smoothstep(.40, .66, open + .10 * sin(uTime * .23 + aB.x * 6.283)), fwd = .20 + .80 * pow(max(dot(to, S), 0.), 2.2); vA = uK * aB.z * gap * fwd * smoothstep(5., 14., d0) * (1. - smoothstep(95., 150., d0));
        gl_Position = vA > .002 ? projectionMatrix * viewMatrix * vec4(p, 1.) : vec4(2., 2., 2., 1.); }`,
      fragmentShader: /* glsl */`${COMMON} varying vec2 vQ; varying float vA; varying vec3 vP;
      void main(){ float x = 1. - vQ.x * vQ.x, e = x * x * x * smoothstep(0., .10, vQ.y) * (1. - smoothstep(.45, 1., vQ.y)), n = .72 + .56 * texture2D(uNoise, vec2(vQ.x * .13 + vP.x * .01, vP.y / 31. - uTime * .006)).g, near = smoothstep(2.5, 9., distance(vP, uCam)); gl_FragColor = vec4(uSunCol * vec3(1.02, .98, .86) * (vA * e * n * near * .085), 1.); }` });
    this.mesh = new THREE.Mesh(g, m); this.mesh.name = 'Sun beams'; this.mesh.frustumCulled = false; this.mesh.renderOrder = 7; this.mesh.castShadow = this.mesh.receiveShadow = false; this.mesh.visible = false; this.mesh.raycast = () => {};
  }
  tick(s) { const k = beamAt(this.q.zones, s) * (this.q.k ?? 1); this.u.uK.value = k; this.mesh.visible = k > .01; }
  dispose() { this.mesh.geometry.dispose(); this.mesh.material.dispose(); this.mesh.removeFromParent(); }
}
