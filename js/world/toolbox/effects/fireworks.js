// Fireworks over the roofs, when a ride or a race is finished. [pittsburgh showcase, second polish, 22 Dec 2026] (owner: "the great tree lights up with fireworks")
//
//   scene "fireworks": { "atM", "side", "lat": the square they are fired round, "reachM": how far the houses round it matter, "seconds": 26 }
//                       [sydney treatment, 23 Dec 2026] "from": [[lat, lon, m above the sea], …]: they rise from these places (a bridge's arch, boats) in place of the roofs, "high": [60, 170] m over them, "sizeK": 3 (larger, for a far one);
//                       [lavaux treatment, 24 Dec 2026] "salvo": 2 (so many shells at a time), "sparkK": 1.8 (thicker sparks), "waterM": m above the sea: a lake that mirrors them (one draw more while they burn)
//                       "during": [fromM, toM]: also while the ride is on this stretch      F.risesFrom(places, cfg) · F.ride(s)
//                       [monaco] "duringRide": [fromM, toM]: the same by the metre of a ride of several laps (routes.js rideLight.laps)
//                       [lasvegas second round] "more": [{ "from": […], "duringRide": [fromM, toM] }, …]: other places for other stretches of the ride
//   const F = new Fireworks(parent, sites, { low, light, seconds })      sites: [{ x, z, y, r, pts }] the buildings round about, y their roofs      F.start() · F.tick(dt, camera, heightPx) · F.busy · F.dispose()
//
// Everything is worked out in the shader from when and where each shell burst: a slot a shell, the sparks' directions fixed at the start; a tick only writes a few numbers. Two draws, and none while nothing burns.
// Shells: 0 peony, 1 willow (gold, long, falling), 2 ring with a heart, 3 palm (thick arms), 4 glitter, 5 two colours. No sound. Their light on snow and walls: street-light.js fx (light.flash).
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';

const SLOTS = 18, LIFE = [2.6, 5.2, 2.8, 3.4, 3.8, 3.0], RISE = 1.15, COL = ['#ff3b2e', '#ffc23c', '#3fd4ff', '#58e06a', '#ff5fb0', '#b07cff', '#fff0d0'];
/** what is fired when: [seconds, kind, colour, second colour, size m] — quick at the start, slow gold in the middle, everything at the end        pure */
export function programme(seconds = 26, seed = 3) {
  const r = randomSequence(seed), L = [[.1, 0, 1, 6, 30], [.7, 5, 0, 1, 26], [1.3, 2, 2, 6, 24]]; let t = 2.6; while (t < seconds - 6) { const k = [1, 3, 0, 4, 2, 5][L.length % 6], c = Math.floor(r() * 7); L.push([t, k, k === 1 ? 1 : c, (c + 2 + Math.floor(r() * 3)) % 7, k === 1 ? 34 : 22 + 12 * r()]); if (r() < .4) L.push([t + .22, 0, Math.floor(r() * 7), 6, 18 + 8 * r()]); t += .36 + .44 * r(); }
  for (let k = 0; k < 9; k++) L.push([seconds - 5.4 + k * .34, [1, 0, 4, 5, 3][k % 5], k % 5 === 0 ? 1 : k % 7, 6, 28 + 8 * r()]); return L.sort((a, b) => a[0] - b[0]);
}

export class Fireworks {
  constructor(parent, sites, { low = false, light = null, seconds = 26 } = {}) {
    const D = low ? 70 : 130, LAG = low ? 5 : 8, N = D * LAG, r = randomSequence(11), P = new Float32Array(SLOTS * N * 3), A = new Float32Array(SLOTS * N * 4); this.sites = sites; this.light = light; this.list = programme(seconds); this.t = -1; this.i = 0; this.rand = randomSequence(29); this.next = 0; this.busy = false; this._v = new THREE.Vector3(); this._c = new THREE.Color(); this.sky = new THREE.Color(0, 0, 0);
    for (let s = 0, o = 0; s < SLOTS; s++) for (let i = 0; i < D; i++) { const y = 1 - 2 * (i + .5) / D, a = i * 2.39996, q = Math.sqrt(1 - y * y), z = r(); for (let l = 0; l < LAG; l++, o++) { P.set([Math.cos(a) * q, y, Math.sin(a) * q], o * 3); A.set([s, i / D, z, l / LAG], o * 4); } }      // (each spark is drawn where it is and at LAG moments before: its tail)
    this.S = Array.from({ length: SLOTS }, () => new THREE.Vector4(0, 0, 0, -99)); this.K = Array.from({ length: SLOTS }, () => new THREE.Vector4()); this.C1 = Array.from({ length: SLOTS }, () => new THREE.Vector3()); this.C2 = Array.from({ length: SLOTS }, () => new THREE.Vector3()); this.F = new Float32Array(SLOTS);      // (S: where, when it bursts · K: kind, size, life, how far below it was fired)
    this.u = { uT: { value: 0 }, uPx: { value: 900 }, uS: { value: this.S }, uK: { value: this.K }, uC1: { value: this.C1 }, uC2: { value: this.C2 } }; this.group = new THREE.Group(); this.group.name = 'Fireworks'; this.group.visible = false; parent.add(this.group);
    const head = `#include <common>\n#include <logdepthbuf_pars_vertex>\nuniform float uT, uPx; uniform vec4 uS[${SLOTS}], uK[${SLOTS}]; uniform vec3 uC1[${SLOTS}], uC2[${SLOTS}]; varying vec3 vC; varying float vA;`, frag = (body) => `#include <common>\n#include <logdepthbuf_pars_fragment>\nvarying vec3 vC; varying float vA; void main() {\n#include <logdepthbuf_fragment>\nfloat r = length(gl_PointCoord - .5) * 2.; if (r > 1. || !(vA > .003)) discard; ${body}\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}`;
    const mat = (vertexShader, fragmentShader) => new THREE.ShaderMaterial({ uniforms: this.u, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, vertexShader, fragmentShader });
    this.sparks = mat(`${head} attribute vec4 aS;
      void main() { int i = int(aS.x + .5); vec4 S = uS[i], K = uK[i]; float age = uT - S.w, kind = K.x, R = K.y, life = K.z; vec3 d = position, c = uC1[i], p = S.xyz; float k = aS.y, size = 1., a = 0.;
        float lag = aS.w, ag, fall;
        if (age < 0.) { // the climb: a short bright tail
          float q = clamp((age + ${RISE}) / ${RISE} - (k + lag / 8.) * .32, 0., 1.); q = 1. - (1. - q) * (1. - q); p.y -= K.w * (1. - q); p.x += sin(q * 9. + S.x) * .5; p.xz += (vec2(aS.z, fract(aS.z * 7.7)) - .5) * (.2 + k * 1.6); a = step(k, .3) * step(0., age + ${RISE}) * (1. - k * 3.) * .7; c = vec3(1., .66, .3); size = .6;
        } else {
          float t = min(age / life, 1.), L = kind < .5 ? .42 : kind < 1.5 ? 1.25 : kind < 2.5 ? .3 : kind < 3.5 ? .85 : kind < 4.5 ? .12 : .4; ag = age - lag * L * min(1., age * .9); float v = 2.6; fall = 2.4;
          if (kind < .5) { a = pow(1. - t, 1.1); d *= .84 + .2 * aS.z; }
          else if (kind < 1.5) { v = 1.35; fall = 1.9; a = pow(1. - t, .9) * .8; d.y = d.y * .75 + .3; c = mix(vec3(1., .66, .22), vec3(1., .42, .10), t); }
          else if (kind < 2.5) { if (k < .7) { float an = k / .7 * 6.2832; vec3 e = normalize(vec3(cos(S.x), .7, sin(S.x))), u = normalize(cross(e, vec3(0., 1., .2))), w = cross(e, u); d = u * cos(an) + w * sin(an); } else { d *= .45; c = uC2[i]; } a = pow(1. - t, 1.); fall = 1.5; }
          else if (kind < 3.5) { float arm = floor(k * 12.), an = arm * 2.4; d = normalize(vec3(cos(an) * .8, .8 - mod(arm, 3.) * .42, sin(an) * .8)) + (vec3(aS.z, fract(aS.z * 3.7), fract(aS.z * 7.3)) - .5) * .10; v = 1.7; a = pow(1. - t, 1.) * 1.1; size = 1.2; c = mix(c, vec3(1., .7, .35), smoothstep(.2, .9, lag)); }
          else if (kind < 4.5) { d *= .55 + .55 * aS.z; ag = age; d += (vec3(lag, fract(lag * 5.3 + aS.z), fract(lag * 3.1 + aS.z * 2.)) - .5) * .5; a = pow(1. - t, .6) * step(.55, fract(aS.z * 9. + lag * 7.1 + age * (3. + 4. * aS.z))) * 1.5; c = mix(c, vec3(1., .93, .8), .55); fall = 1.4; size = .8; lag = 0.; }
          else { c = d.y * .6 + d.x * .8 > 0. ? c : uC2[i]; a = pow(1. - t, 1.1); }
          p += d * R * (1. - exp(-ag * v)); p.y -= fall * ag * ag; a *= step(age, life) * pow(1. - lag, 1.6); size *= 1. - .55 * lag; c = mix(vec3(1.), c, smoothstep(0., .14, age));
        }
        vec4 mv = viewMatrix * vec4(p, 1.); gl_Position = projectionMatrix * mv;\n#include <logdepthbuf_vertex>\nfloat px = 1.75 * size * uPx / max(1., -mv.z); gl_PointSize = a > 0. ? clamp(px, 2., 40.) : 0.; vA = a * min(1., px / 2.); vC = c; }`, frag('float core = smoothstep(.42, .04, r), halo = pow(1. - r, 2.4); gl_FragColor = vec4((mix(vC, vec3(1.), core * .28) * core * 4.2 + vC * halo * 1.3) * vA, 1.);'));
    this.haze = mat(`${head} void main() { int i = int(position.x + .5); vec4 S = uS[i], K = uK[i]; float age = uT - S.w; vec3 p = S.xyz; p.y -= max(0., age) * 1.2; vec4 mv = viewMatrix * vec4(p, 1.); gl_Position = projectionMatrix * mv;\n#include <logdepthbuf_vertex>\nfloat a = age < 0. ? 0. : exp(-age * 2.2) * .55 + .05 * smoothstep(K.z * 1.3, 0., age); gl_PointSize = a > .002 ? min(720., K.y * 3.4 * uPx / max(1., -mv.z)) : 0.; vA = a; vC = uC1[i]; }`, frag('float f = pow(1. - r, 2.2); gl_FragColor = vec4(vC * f * vA, 1.);'));
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('aS', new THREE.BufferAttribute(A, 4)); const h = new THREE.BufferGeometry(), hp = new Float32Array(SLOTS * 3); for (let i = 0; i < SLOTS; i++) hp[i * 3] = i; h.setAttribute('position', new THREE.BufferAttribute(hp, 3));
    for (const [geo, m, n] of [[h, this.haze, 'Fireworks, their glow'], [g, this.sparks, 'Fireworks, sparks']]) { const q = new THREE.Points(geo, m); q.name = n; q.frustumCulled = false; q.renderOrder = 6; q.userData.bake = false; this.group.add(q); }
  }
  /** [sydney treatment] The places they rise from, for a scene that names them. */
  risesFrom(places, { high = [60, 170], sizeK = 3, during = null, duringRide = null, salvo = 1, sparkK = 1, waterM = null, more = null } = {}) {
    this.more = more; this.home = places; this.from = places; this.high = high; this.sizeK = sizeK; this.during = during; this.duringRide = duringRide; this.salvo = salvo; if (sparkK === 1 && waterM == null) return;
    const V = this.sparks.vertexShader = this.sparks.vertexShader.replace('float px = 1.75', `float px = ${(1.75 * sparkK).toFixed(3)}`); this.sparks.needsUpdate = true; if (waterM == null) return;
    // the mirrored spark is drawn where its ray meets the water, so that the shore and what floats there still hide it
    const m = this.mirror = this.sparks.clone(); m.uniforms = this.u; m.vertexShader = V.replace('vec4 mv =', `vec3 mp = vec3(p.x, ${(2 * waterM).toFixed(2)} - p.y, p.z); mp.x += sin(p.y * 1.7 + uT * 2.3) * 1.6; float mt = clamp((${(waterM + .3).toFixed(2)} - cameraPosition.y) / min(mp.y - cameraPosition.y, -.01), 0., 1.); p = cameraPosition + (mp - cameraPosition) * mt; size *= mt * 1.3; a *= .42;\nvec4 mv =`);
    const q = new THREE.Points(this.group.children[1].geometry, m); q.name = 'Fireworks, on the water'; q.frustumCulled = false; q.renderOrder = 6; q.userData.bake = false; this.group.add(q);
  }
  /** s: the rider's metre */
  ride(s, whole = null) { const M = !this.busy && whole != null && this.more?.find((q) => whole >= q.duringRide[0] && whole < q.duringRide[1]); if (M) { this.from = M.places; this.start(); return; } if (!this.busy && this.home) this.from = this.home; const W = this.duringRide; if (W && whole != null && !this.busy && whole >= W[0] && whole < W[1]) this.start(); if (this.during && !this.busy && s >= this.during[0] && s < this.during[1]) this.start(); }
  start() { if (this.busy || !this.sites.length && !this.from) return; this.busy = true; this.t = 0; this.i = 0; this.group.visible = true; for (const s of this.S) s.w = -99; }
  /** Can the eye see that spot over the roofs? */
  _clear(c, x, y, z) { const L = Math.hypot(x - c.x, z - c.z), n = Math.ceil(L / 5); for (let k = 2; k <= n; k++) { const t = k / n, X = c.x + (x - c.x) * t, Y = c.y + (y - c.y) * t, Z = c.z + (z - c.z) * t; for (const s of this.sites) if (Y < s.y + 2 && (s.x - X) ** 2 + (s.z - Z) ** 2 < s.r * s.r) { let i = false; const P = s.pts; for (let a = 0, b = P.length - 1; a < P.length; b = a++) { const p = P[a], q = P[b]; if ((p[1] > Z) !== (q[1] > Z) && X < (q[0] - p[0]) * (Z - p[1]) / (q[1] - p[1]) + p[0]) i = !i; } if (i) return false; } } return true; }
  /** A shell up over the roofs, to burst where the picture shows open sky. */
  _fire([, kind, a, b, size], camera) {
    if (this.from) { const r = this.rand, q = this.from[Math.floor(r() * this.from.length)], up = this.high[0] + (this.high[1] - this.high[0]) * r(), i = this.next++ % SLOTS, R = size * this.sizeK; this.S[i].set(q.x + (r() - .5) * 50, q.y + up, q.z + (r() - .5) * 50, this.t + RISE); this.K[i].set(kind, R, LIFE[kind] * 1.25, up); for (const [C, k] of [[this.C1, a], [this.C2, b]]) { this._c.set(COL[k]); C[i].set(this._c.r, this._c.g, this._c.b); } this.F[i] = size / 180; return; }
    const r = this.rand, c = camera.position, v = this._v; let bx = 0, by = 0, bz = 0, bs = -1; for (let k = 0; k < 40 && bs < 3; k++) { const wide = .82 + k * .012, D = 85 + 80 * r(), sx = (r() * 2 - 1) * wide, sy = -.05 + r() * (.85 + k * .008); v.set(sx, sy, .5).unproject(camera).sub(c).normalize(); if (v.y < .1) continue; const x = c.x + v.x * D, y = c.y + v.y * D, z = c.z + v.z * D, q = Math.hypot(v.x, v.z) || 1, ox = -v.z / q * size * .55, oz = v.x / q * size * .55; const w = this._clear(c, x, y, z) ? 1 + this._clear(c, x + ox, y, z + oz) + this._clear(c, x - ox, y, z - oz) : 0; if (w > bs) { bs = w; bx = x; by = y; bz = z; } }
    const i = this.next++ % SLOTS; this.S[i].set(bx, by, bz, this.t + RISE); this.K[i].set(kind, size, LIFE[kind], Math.min(70, by - c.y)); for (const [C, k] of [[this.C1, a], [this.C2, b]]) { this._c.set(COL[k]); C[i].set(this._c.r, this._c.g, this._c.b); } this.F[i] = size / 28;
  }
  tick(dt, camera, height = 900) {
    if (!this.busy || !camera?.position) return; this.t += Math.min(.1, dt || 0); this.u.uT.value = this.t; if (camera.fov) this.u.uPx.value = height / (2 * Math.tan(camera.fov * Math.PI / 360)); while (this.i < this.list.length && this.list[this.i][0] <= this.t) { const L = this.list[this.i++]; for (let k = 0; k < (this.salvo || 1); k++) this._fire(k ? [L[0], L[1], (L[2] + 3 * k) % 7, L[3], L[4]] : L, camera); }
    let r = 0, g = 0, b = 0, on = this.i < this.list.length; for (let i = 0; i < SLOTS; i++) { const age = this.t - this.S[i].w; if (age < this.K[i].z) on = true; if (age < 0 || age > 4) continue; const k = this.F[i] * (Math.exp(-age * 2.4) + .12 * Math.max(0, 1 - age / 4)), c = this.C1[i]; r += c.x * k; g += c.y * k; b += c.z * k; }
    this.light?.flash(r, g, b); if (!on) { this.busy = false; this.group.visible = false; this.light?.flash(0, 0, 0); }
  }
  dispose() { for (const m of this.group.children) m.geometry.dispose(); this.sparks.dispose(); this.mirror?.dispose(); this.haze.dispose(); this.group.removeFromParent(); }
}
