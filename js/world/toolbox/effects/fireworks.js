// Fireworks over the roofs, when a ride or a race is finished. [pittsburgh showcase, second polish, 22 Dec 2026] (owner: "the great tree lights up with fireworks")
//
//   scene "fireworks": { "atM", "side", "lat": the square they are fired round, "reachM": [from, to], "minM": roofs no lower than, "seconds": 26 }
//   const F = new Fireworks(parent, sites, { low, light, seconds })      sites: [{ x, y, z }] roofs      F.start() · F.tick(dt, camera, heightPx) · F.busy · F.dispose()
//
// Everything is worked out in the shader from when and where each shell burst: a slot a shell, the sparks' directions fixed at the start; a tick only writes a few numbers. Two draws, and none while nothing burns.
// Shells: 0 peony, 1 willow (gold, long, falling), 2 ring with a heart, 3 palm (thick arms), 4 glitter, 5 two colours. No sound. Their light on snow and walls: street-light.js fx (light.flash).
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';

const SLOTS = 12, LIFE = [2.6, 5.2, 2.8, 3.4, 3.8, 3.0], RISE = 1.15, COL = ['#ff3b2e', '#ffc23c', '#3fd4ff', '#58e06a', '#ff5fb0', '#b07cff', '#fff0d0'];
/** what is fired when: [seconds, kind, colour, second colour, size m] — quick at the start, slow gold in the middle, everything at the end        pure */
export function programme(seconds = 26, seed = 3) {
  const r = randomSequence(seed), L = [[.1, 0, 1, 6, 30], [.7, 5, 0, 1, 26], [1.3, 2, 2, 6, 24]]; let t = 2.6; while (t < seconds - 6) { const k = [1, 3, 0, 4, 2, 5][L.length % 6], c = Math.floor(r() * 7); L.push([t, k, k === 1 ? 1 : c, (c + 2 + Math.floor(r() * 3)) % 7, k === 1 ? 34 : 22 + 12 * r()]); if (r() < .4) L.push([t + .22, 0, Math.floor(r() * 7), 6, 18 + 8 * r()]); t += .75 + .75 * r(); }
  for (let k = 0; k < 9; k++) L.push([seconds - 5.4 + k * .34, [1, 0, 4, 5, 3][k % 5], k % 5 === 0 ? 1 : k % 7, 6, 28 + 8 * r()]); return L.sort((a, b) => a[0] - b[0]);
}

export class Fireworks {
  constructor(parent, sites, { low = false, light = null, seconds = 26 } = {}) {
    const N = low ? 120 : 260, r = randomSequence(11), P = new Float32Array(SLOTS * N * 3), A = new Float32Array(SLOTS * N * 4); this.sites = sites; this.light = light; this.list = programme(seconds); this.t = -1; this.i = 0; this.rand = randomSequence(29); this.next = 0; this.busy = false; this._v = new THREE.Vector3(); this._c = new THREE.Color(); this.sky = new THREE.Color(0, 0, 0);
    for (let s = 0, o = 0; s < SLOTS; s++) for (let i = 0; i < N; i++, o++) { const y = 1 - 2 * (i + .5) / N, a = i * 2.39996, q = Math.sqrt(1 - y * y); P.set([Math.cos(a) * q, y, Math.sin(a) * q], o * 3); A.set([s, i / N, r(), r()], o * 4); }
    this.S = Array.from({ length: SLOTS }, () => new THREE.Vector4(0, 0, 0, -99)); this.K = Array.from({ length: SLOTS }, () => new THREE.Vector4()); this.C1 = Array.from({ length: SLOTS }, () => new THREE.Vector3()); this.C2 = Array.from({ length: SLOTS }, () => new THREE.Vector3()); this.F = new Float32Array(SLOTS);      // (S: where, when it bursts · K: kind, size, life, how far below it was fired)
    this.u = { uT: { value: 0 }, uPx: { value: 900 }, uS: { value: this.S }, uK: { value: this.K }, uC1: { value: this.C1 }, uC2: { value: this.C2 } }; this.group = new THREE.Group(); this.group.name = 'Fireworks'; this.group.visible = false; parent.add(this.group);
    const head = `#include <common>\n#include <logdepthbuf_pars_vertex>\nuniform float uT, uPx; uniform vec4 uS[${SLOTS}], uK[${SLOTS}]; uniform vec3 uC1[${SLOTS}], uC2[${SLOTS}]; varying vec3 vC; varying float vA;`, frag = (body) => `#include <common>\n#include <logdepthbuf_pars_fragment>\nvarying vec3 vC; varying float vA; void main() {\n#include <logdepthbuf_fragment>\nfloat r = length(gl_PointCoord - .5) * 2.; if (r > 1. || vA < .003) discard; ${body}\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}`;
    const mat = (vertexShader, fragmentShader) => new THREE.ShaderMaterial({ uniforms: this.u, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, vertexShader, fragmentShader });
    this.sparks = mat(`${head} attribute vec4 aS;
      void main() { int i = int(aS.x + .5); vec4 S = uS[i], K = uK[i]; float age = uT - S.w, kind = K.x, R = K.y, life = K.z; vec3 d = position, c = uC1[i], p = S.xyz; float k = aS.y, size = 1., a = 0.;
        if (age < 0.) { // the climb: a short bright tail
          float lag = k * .28, q = clamp((age + ${RISE}) / ${RISE} - lag, 0., 1.); q = 1. - (1. - q) * (1. - q); p.y -= K.w * (1. - q); p.x += sin(q * 9. + S.x) * .5; p.xz += (aS.zw - .5) * (.3 + lag * 3.); a = step(k, .22) * step(0., age + ${RISE}) * (1. - lag * 3.) * .8; c = vec3(1., .74, .4); size = .7;
        } else {
          float t = age / life, f = 1. - exp(-age * 2.6), g = 1., drop = 2.4 * age * age;
          if (kind < .5) { a = pow(1. - t, 1.4); d *= .86 + .2 * aS.z; }
          else if (kind < 1.5) { float tail = aS.z * .55; float ag = max(0., age - tail * .9); f = (1. - exp(-ag * 1.5)); drop = 2.1 * ag * ag * .8; a = pow(max(0., 1. - t), 1.2) * (1. - aS.z * .6); d.y = d.y * .8 + .25; size = .8; c = mix(vec3(1., .72, .3), vec3(1., .5, .16), t); }
          else if (kind < 2.5) { if (k < .72) { float an = k / .72 * 6.2832; vec3 e = normalize(vec3(cos(S.x), .55, sin(S.x))), u = normalize(cross(e, vec3(0., 1., .2))), w = cross(e, u); d = u * cos(an) + w * sin(an); } else { d *= .42; c = uC2[i]; } a = pow(1. - t, 1.3); drop *= .7; }
          else if (kind < 3.5) { float arm = floor(k * 11.), an = arm * 2.4; d = normalize(vec3(cos(an) * .8, .75 - mod(arm, 3.) * .42, sin(an) * .8)); float ag = max(0., age - aS.z * .5); f = 1. - exp(-ag * 1.9); drop = 2.6 * ag * ag; a = pow(max(0., 1. - t), 1.3) * (1. - aS.z * .5); size = 1.25; d += (vec3(aS.w, aS.z, fract(aS.w * 7.3)) - .5) * .07; }
          else if (kind < 4.5) { d *= .7 + .4 * aS.z; a = pow(1. - t, .8) * step(.45, fract(aS.w * 9. + age * (5. + 5. * aS.z))) * 1.3; c = mix(c, vec3(1., .95, .85), .6); drop *= .8; size = .85; }
          else { c = d.y * .6 + d.x * .8 > 0. ? c : uC2[i]; c = mix(c, vec3(1., .9, .7), smoothstep(.45, .8, t)); a = pow(1. - t, 1.5); }
          p += d * R * f; p.y -= drop; a *= step(age, life); c = mix(vec3(1.), c, smoothstep(0., .16, age));
        }
        vec4 mv = viewMatrix * vec4(p, 1.); gl_Position = projectionMatrix * mv;\n#include <logdepthbuf_vertex>\nfloat px = .9 * size * uPx / max(1., -mv.z); gl_PointSize = a > 0. ? clamp(px, 2., 26.) : 0.; vA = a * min(1., px / 2.); vC = c; }`, frag('float core = smoothstep(.45, .05, r), halo = pow(1. - r, 2.5); gl_FragColor = vec4((mix(vC, vec3(1.), core * .55) * core * 2.4 + vC * halo * .9) * vA, 1.);'));
    this.haze = mat(`${head} void main() { int i = int(position.x + .5); vec4 S = uS[i], K = uK[i]; float age = uT - S.w; vec3 p = S.xyz; p.y -= max(0., age) * 1.2; vec4 mv = viewMatrix * vec4(p, 1.); gl_Position = projectionMatrix * mv;\n#include <logdepthbuf_vertex>\nfloat a = age < 0. ? 0. : exp(-age * 2.2) * .55 + .05 * smoothstep(K.z * 1.3, 0., age); gl_PointSize = a > .002 ? min(720., K.y * 3.4 * uPx / max(1., -mv.z)) : 0.; vA = a; vC = uC1[i]; }`, frag('float f = pow(1. - r, 2.2); gl_FragColor = vec4(vC * f * vA, 1.);'));
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('aS', new THREE.BufferAttribute(A, 4)); const h = new THREE.BufferGeometry(), hp = new Float32Array(SLOTS * 3); for (let i = 0; i < SLOTS; i++) hp[i * 3] = i; h.setAttribute('position', new THREE.BufferAttribute(hp, 3));
    for (const [geo, m, n] of [[h, this.haze, 'Fireworks, their glow'], [g, this.sparks, 'Fireworks, sparks']]) { const q = new THREE.Points(geo, m); q.name = n; q.frustumCulled = false; q.renderOrder = 6; q.userData.bake = false; this.group.add(q); }
  }
  start() { if (this.busy || !this.sites.length) return; this.busy = true; this.t = 0; this.i = 0; this.group.visible = true; for (const s of this.S) s.w = -99; }
  /** A shell up from a roof before the eye, to burst where the sky is open: between 17 and 34 degrees up. */
  _fire([, kind, a, b, size], camera) {
    const r = this.rand, c = camera.position, d = camera.getWorldDirection(this._v); let best = null, bs = -1e9; for (const s of this.sites) { const x = s.x - c.x, z = s.z - c.z, l = Math.hypot(x, z) || 1, q = (x * d.x + z * d.z) / (l * (Math.hypot(d.x, d.z) || 1)) + .5 * r(); if (q > bs) { bs = q; best = s; } }
    const i = this.next++ % SLOTS, x = best.x + (r() - .5) * 16, z = best.z + (r() - .5) * 16, D = Math.max(60, Math.hypot(x - c.x, z - c.z)), y = Math.max(best.y + 26, c.y + D * Math.tan((17 + 17 * r()) * Math.PI / 180)); this.S[i].set(x, y, z, this.t + RISE); this.K[i].set(kind, size, LIFE[kind], y - best.y); for (const [C, k] of [[this.C1, a], [this.C2, b]]) { this._c.set(COL[k]); C[i].set(this._c.r, this._c.g, this._c.b); } this.F[i] = size / 28;
  }
  tick(dt, camera, height = 900) {
    if (!this.busy || !camera?.position) return; this.t += Math.min(.1, dt || 0); this.u.uT.value = this.t; if (camera.fov) this.u.uPx.value = height / (2 * Math.tan(camera.fov * Math.PI / 360)); while (this.i < this.list.length && this.list[this.i][0] <= this.t) this._fire(this.list[this.i++], camera);
    let r = 0, g = 0, b = 0, on = this.i < this.list.length; for (let i = 0; i < SLOTS; i++) { const age = this.t - this.S[i].w; if (age < this.K[i].z) on = true; if (age < 0 || age > 4) continue; const k = this.F[i] * (Math.exp(-age * 2.4) + .12 * Math.max(0, 1 - age / 4)), c = this.C1[i]; r += c.x * k; g += c.y * k; b += c.z * k; }
    this.light?.flash(r, g, b); if (!on) { this.busy = false; this.group.visible = false; this.light?.flash(0, 0, 0); }
  }
  dispose() { for (const m of this.group.children) m.geometry.dispose(); this.sparks.dispose(); this.haze.dispose(); this.group.removeFromParent(); }
}
