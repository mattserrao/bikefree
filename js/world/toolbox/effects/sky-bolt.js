// Lightning that strikes where the ride says: a branching bolt out of the cloud, one soft flash over land and sky, a glow where it hits. [olympus treatment, 26 Dec 2026]
//
//   scene "skyBolts": [{ "fromM": the metre at which it strikes, "atM", "right", "aheadM": the place it hits (metres right of the road at atM and straight on from there), "upM": how high over the road that is, 0, "highM": how high up it comes from, 420, "width": m, 2.2, "lean": m it comes from beside the place, 90, "flash": 0–1 how bright the land goes, .5, "seed", "color", "sparks": how many stones and sparks fly, 0 }]
//   Each strikes once as the rider passes its metre (again on the next ride). One gentle pulse of about a second and never two within 1.2 s: nothing here flickers.
//   const L = new SkyBolts(parent, list, { frameAt, whereAt: ({ x, z }) => metres or null, low })      L.tick(dt, camera) · L.strike(i) · L.dispose()        Two draws, only while one is seen. Silent.
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';

/** A bolt's branches from (0, high) to (0, 0): [[[x, y, z], …], how strong], the trunk first        pure */
export function branches(high, lean, rand) {
  const walk = (a, b, n, r) => { let P = [a, b]; for (let k = 0; k < n; k++) { const Q = [P[0]]; for (let i = 1; i < P.length; i++) { const p = P[i - 1], q = P[i], m = p.map((v, j) => (v + q[j]) / 2 + (rand() - .5) * r * (j === 1 ? .35 : 1)); Q.push(m, q); } P = Q; r *= .54; } return P; };
  const T = walk([lean, high, lean * .4], [0, 0, 0], 6, high * .30), out = [[T, 1]]; for (let k = 0; k < 7; k++) { const i = 6 + Math.floor(rand() * 40), p = T[i], L = high * (.16 + .22 * rand()), a = rand() * 6.283; out.push([walk(p, [p[0] + Math.cos(a) * L * .8, p[1] - L * (.5 + .5 * rand()), p[2] + Math.sin(a) * L * .8], 4, L * .34), .34 + .2 * rand()]); } return out;
}
/** How bright t seconds after the strike: { bolt, flash }        pure */
export const pulse = (t) => (t < 0 || t > 1.5 ? { bolt: 0, flash: 0 } : { bolt: Math.min(1, t / .05) * Math.exp(-Math.max(0, t - .30) * 5.2), flash: Math.min(1, t / .09) * Math.exp(-Math.max(0, t - .10) * 3.6) });

export class SkyBolts {
  constructor(parent, list, { frameAt, whereAt, low = false }) {
    this.group = new THREE.Group(); this.group.name = 'Sky bolts'; parent.add(this.group); this.whereAt = whereAt; this.last = null; this.since = 9;
    this.U = { uK: { value: 0 }, uCol: { value: new THREE.Color('#cfe2ff') } };
    this.mat = new THREE.ShaderMaterial({ uniforms: this.U, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false, vertexShader: `attribute vec3 to; attribute vec2 side; varying float vS, vP; uniform float uK;
      void main(){ vec4 a = modelViewMatrix * vec4(position, 1.), b = modelViewMatrix * vec4(to, 1.); vec2 d = normalize(b.xy - a.xy + 1e-5); float w = abs(side.x) * (1. + max(0., -a.z - 260.) / 300.); a.xy += vec2(-d.y, d.x) * sign(side.x) * w * 3.4; vS = sign(side.x); vP = side.y; gl_Position = projectionMatrix * a; }`,
      fragmentShader: 'varying float vS, vP; uniform float uK; uniform vec3 uCol; void main(){ float d = min(1., abs(vS)), core = smoothstep(.17, .07, d), halo = pow(1. - d, 2.6) * .34; gl_FragColor = vec4(mix(uCol, vec3(1.), core) * (core * 2.2 + halo) * vP * uK, 1.); }' });
    this.sheet = new THREE.Mesh(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)), new THREE.ShaderMaterial({ uniforms: { uF: { value: 0 } }, transparent: true, depthTest: false, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, vertexShader: 'varying vec2 v; void main(){ v = position.xy; gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader: 'varying vec2 v; uniform float uF; void main(){ gl_FragColor = vec4(vec3(.62, .74, 1.) * uF * (.55 + .45 * smoothstep(-.6, .9, v.y)), 1.); }' })); this.sheet.frustumCulled = false; this.sheet.renderOrder = 999; this.sheet.name = 'Sky bolt flash'; this.sheet.visible = false; this.sheet.userData.bake = false; this.group.add(this.sheet);
    this.list = list.map((q, k) => {
      const f = frameAt(q.atM), r = q.right || 0, u = q.aheadM || 0, rand = randomSequence(q.seed ?? 71 + k * 13), pos = [], to = [], side = [], I = []; for (const [P, s] of branches(q.highM ?? 420, q.lean ?? 90, rand).slice(0, low ? 4 : 8)) for (let i = 0; i < P.length; i++) { const p = P[i], n = P[Math.min(P.length - 1, i + 1)], b = P[Math.max(0, i - 1)], e = i < P.length - 1 ? n : [p[0] * 2 - b[0], p[1] * 2 - b[1], p[2] * 2 - b[2]], w = (q.width ?? 2.2) * (.35 + .65 * s) * (s < 1 ? 1 - .8 * i / P.length : 1), j = pos.length / 3; pos.push(...p, ...p); to.push(...e, ...e); side.push(w, s, -w, s); if (i) I.push(j - 2, j - 1, j, j - 1, j + 1, j); }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('to', new THREE.Float32BufferAttribute(to, 3)); g.setAttribute('side', new THREE.Float32BufferAttribute(side, 2)); g.setIndex(I); const m = new THREE.Mesh(g, this.mat); m.name = 'Sky bolt'; m.position.set(f.x - f.fz * r + f.fx * u, f.y + (q.upM || 0), f.z + f.fx * r + f.fz * u); m.visible = false; m.renderOrder = 8; m.frustumCulled = false; m.userData.bake = false; this.group.add(m);
      let P = null; if (q.sparks && !low) { const n = q.sparks, a = new Float32Array(n * 3), v = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const t = rand() * 6.283, u = 4 + 15 * rand(); v.set([Math.cos(t) * u, 5 + 20 * rand(), Math.sin(t) * u], i * 3); } const h = new THREE.BufferGeometry(); h.setAttribute('position', new THREE.BufferAttribute(a, 3)); h.setAttribute('v', new THREE.BufferAttribute(v, 3)); P = new THREE.Points(h, new THREE.ShaderMaterial({ uniforms: { uT: { value: 0 } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, vertexShader: 'attribute vec3 v; uniform float uT; varying float k; void main(){ vec3 p = v * uT * (1. - .12 * uT) + vec3(0., -4.9 * uT * uT, 0.); k = max(0., 1. - uT / 2.6); vec4 m = modelViewMatrix * vec4(p, 1.); gl_PointSize = clamp(420. * k / -m.z, 1., 9.); gl_Position = projectionMatrix * m; }', fragmentShader: 'varying float k; void main(){ float d = length(gl_PointCoord - .5) * 2.; if (d > 1.) discard; gl_FragColor = vec4(mix(vec3(1., .55, .2), vec3(.9, .95, 1.), k * k) * (1. - d) * k * 1.6, 1.); }' })); P.position.copy(m.position); P.visible = false; P.frustumCulled = false; P.name = 'Sky bolt sparks'; P.userData.bake = false; this.group.add(P); }
      return { q, m, P, t: null, done: false };
    });
  }
  strike(i) { const b = this.list[i]; if (!b || this.since < 1.2) return false; b.t = 0; b.done = true; this.since = 0; return true; }
  tick(dt, camera) {
    const e = camera?.position || camera, s = e && this.whereAt?.(e), h = Math.min(.1, dt || 0); this.since += h;
    if (s != null) { if (this.last != null && Math.abs(s - this.last) < 60) this.list.forEach((b, i) => { if (!b.done && this.last < b.q.fromM && s >= b.q.fromM) this.strike(i); else if (b.done && s < b.q.fromM - 200) b.done = false; }); this.last = s; }
    let K = 0, F = 0; for (const b of this.list) { if (b.t == null) continue; b.t += h; const p = pulse(b.t); b.m.visible = p.bolt > .01; K = Math.max(K, p.bolt); F = Math.max(F, p.flash * (b.q.flash ?? .5)); if (b.P) { b.P.visible = b.t < 2.6; b.P.material.uniforms.uT.value = b.t; } if (b.t > 2.7) { b.t = null; b.m.visible = false; if (b.P) b.P.visible = false; } }
    this.U.uK.value = K; this.sheet.visible = F > .004; this.sheet.material.uniforms.uF.value = F * .42;
  }
  dispose() { this.group.traverse((o) => { o.geometry?.dispose(); if (o.material && o.material !== this.mat) o.material.dispose(); }); this.mat.dispose(); this.group.removeFromParent(); }
}
