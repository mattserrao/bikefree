// A long water beside the road whose jets rise as the rider passes: a wave of lit water that keeps pace with him, higher from lap to lap, its light lying on the water. [lasvegas, 28 Dec 2026]
//
//   scene "jetWave": { "path": [[lat, lon, metre of the lap abreast of it, its own height (without: yM)], …], "yM": the water's height over the sea, "wideM": 34 (the water, across the path), "everyM": 5, "rows": [{ "off": 0 (m across), "high": 18, "colors": ["#46f0e0", "#ff5ab4"] }],
//                      a row may arch over the road: { "off", "arch": m across to where it lands (+ right of the path), "high", "rideM": [from, to] by the ride's metres over all laps, [lasvegas second round]
//                      "laps": [.45, .7, 1] (how high, by lap), "lengthM": one lap }
//   const J = new JetWave(parent, cfg, { toLocal, ride: () => metres over all laps | null, dusk: { value } | null, low })      J.tick(dt) · J.dispose()          two draws: the water, the jets
import * as THREE from '../../../../vendor/three.js';
import { HASH_GLSL } from '../materials/glsl-noise.js';

/** the jets: [x, z, across x, across z, metre, phase, row, height]        pure */
export function planWave(cfg, toLocal, low = false) {
  const P = (cfg.path || []).map(([la, lo, m, y]) => { const q = toLocal(la, lo); return { x: q.x, z: q.z, m, y: y ?? cfg.yM ?? 0 }; }), out = [], step = (cfg.everyM || 5) * (low ? 1.6 : 1); let run = 0, next = step / 2;
  for (let i = 1; i < P.length; i++) { const a = P[i - 1], b = P[i], L = Math.hypot(b.x - a.x, b.z - a.z); if (L < 1e-3) continue; const nx = -(b.z - a.z) / L, nz = (b.x - a.x) / L; for (; next <= run + L; next += step) { const k = (next - run) / L, x = a.x + (b.x - a.x) * k, z = a.z + (b.z - a.z) * k, m = a.m + (b.m - a.m) * k, y = a.y + (b.y - a.y) * k; (cfg.rows || []).forEach((r, j) => { if (r.betweenM && (m < r.betweenM[0] || m > r.betweenM[1] || Math.round(next / step) % (r.each || 1))) return; out.push([x + nx * (r.off || 0), z + nz * (r.off || 0), nx, nz, m, (next * .0731 + j * .37) % 1, j, y]); }); } run += L; }
  return out;
}
/** how high on this lap, 0-1        pure */
export const lapPower = (laps, ride, lap) => { const L = laps?.length ? laps : [1], q = Math.max(0, ride) / Math.max(1, lap), i = Math.min(L.length - 1, Math.floor(q)); return L[i]; };
// how high the water stands d m after (−: before) the rider comes abreast: a crest just ahead of him, a lower swell running on both sides, a murmur elsewhere
const WAVE = 'float swell(float d, float t) { float a = exp(-pow((d + 10.) / 24., 2.)), b = exp(-pow((d + 6.) / 95., 2.)); return .10 + .90 * a + .42 * b * (1. - a) * (.55 + .45 * sin(d * .16 + t * 1.3)); }';
const LOG_V = '#include <logdepthbuf_vertex>', LOG_F = '#include <logdepthbuf_fragment>', END = '#include <tonemapping_fragment>\n#include <colorspace_fragment>';

export class JetWave {
  constructor(parent, cfg, { toLocal, ride = () => null, dusk = null, low = false }) {
    this.cfg = cfg; this.ride = ride; this.group = new THREE.Group(); this.group.name = 'Jet wave'; parent.add(this.group); const J = planWave(cfg, toLocal, low), R = cfg.rows || [];
    this.u = { uT: { value: 0 }, uS: { value: -1e4 }, uK: { value: 0 }, uLap: { value: 0 }, uAll: { value: -1 }, uDusk: dusk || { value: 1 } };
    const N = (cfg.rows || []).some((q) => q.arch) ? 16 : 10, g = new THREE.InstancedBufferGeometry(), p = [], I = []; for (let i = 0; i <= N; i++) p.push(-1, i / N, 0, 1, i / N, 0); for (let i = 0; i < N; i++) I.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setIndex(I); g.instanceCount = J.length;
    const A = new Float32Array(J.length * 4), B = new Float32Array(J.length * 2), C = new Float32Array(J.length * 3), D = new Float32Array(J.length * 3), E = new Float32Array(J.length * 4), c = new THREE.Color(), box = new THREE.Box3(); J.forEach((q, i) => { const w = R[q[6]]; E.set([q[2] * (w.arch || 0), q[3] * (w.arch || 0), w.rideM?.[0] ?? -1, w.rideM?.[1] ?? -1], i * 4); A.set([q[0], q[7], q[1], q[4]], i * 4); B.set([q[5], R[q[6]].high || 14], i * 2); const L = R[q[6]].colors || ['#a0e8ff']; c.set(L[0]).toArray(C, i * 3); c.set(L[L.length - 1]).toArray(D, i * 3); box.expandByPoint(new THREE.Vector3(q[0], q[7], q[1])); });
    for (const [n, a, k] of [['aA', A, 4], ['aE', E, 4], ['aB', B, 2], ['aC', C, 3], ['aD', D, 3]]) g.setAttribute(n, new THREE.InstancedBufferAttribute(a, k)); box.expandByScalar(30); const sph = g.boundingSphere = box.getBoundingSphere(new THREE.Sphere());
    this.jets = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: this.u, transparent: true, depthWrite: false, side: THREE.DoubleSide,
      vertexShader: `#include <common>
        #include <logdepthbuf_pars_vertex>
        attribute vec4 aA, aE; uniform float uAll; attribute vec2 aB; attribute vec3 aC, aD; uniform float uT, uS, uK, uLap; varying vec3 vQ, vC; varying float vArch; ${WAVE}
        void main() { bool arch = dot(aE.xy, aE.xy) > .1; float h = aB.y * uK * swell(uS - aA.w, uT) * (.94 + .06 * sin(uT * 3.1 + aB.x * 40.)); vec3 b = aA.xyz, to = normalize(vec3(cameraPosition.x - b.x, 0., cameraPosition.z - b.z)), r = vec3(to.z, 0., -to.x); float t = position.y, wide = mix(.16, .20 + h * .055, smoothstep(0., .8, t)) + distance(b, cameraPosition) * .0007;
          if (arch) h = aB.y * smoothstep(-78., -46., uS - aA.w) * smoothstep(26., 6., uS - aA.w) * step(aE.z, uAll) * step(uAll, aE.w) * (.97 + .03 * sin(uT * 2. + aB.x * 40.));
          vec3 w = b + vec3(0., h * t, 0.) + r * (position.x * wide + sin(uT * 1.3 + aB.x * 20. + t * 3.) * .10 * t * h * .1); if (arch) { float s = clamp(h / aB.y, 0., 1.); vec3 al = normalize(vec3(aE.x, 0., aE.y)); vec3 side = vec3(-al.z, 0., al.x); w = b + vec3(aE.x, 0., aE.y) * t * s + vec3(0., 4. * h * t * (1. - t), 0.) + side * position.x * (.30 + .95 * t * t); } vQ = vec3(position.x, arch ? t * .74 : t, arch ? 26. : h); vC = mix(aC, aD, .5 + .5 * sin(uT * .35 + aA.w * .05 + uLap * 1.7)); vArch = arch ? t : -1.; gl_Position = projectionMatrix * viewMatrix * vec4(w, 1.);
          ${LOG_V}
        }`,
      fragmentShader: `#include <common>
        #include <logdepthbuf_pars_fragment>
        ${HASH_GLSL}
        uniform float uT, uDusk; varying vec3 vQ, vC; varying float vArch;
        void main() {
          ${LOG_F}
          float e = 1. - vQ.x * vQ.x, n = vn2(vec2(vQ.x * 2.4 + 7., vQ.y * vQ.z * .55 - uT * 3.4)), m = vn2(vec2(vQ.x * 5., vQ.y * vQ.z * 1.5 - uT * 7.)), a = e * smoothstep(0., .03, vQ.y) * (1. - smoothstep(.62, 1., vQ.y + .25 * n)) * mix(1., smoothstep(.25, .7, n * .6 + m * .4), smoothstep(.2, .8, vQ.y)); if (vArch >= 0.) { float l = vArch * 30., st = vn2(vec2(vQ.x * 3.5 + 3., l * .32 - uT * 2.6)), dr = vn2(vec2(vQ.x * 7. + 11., l * 2.6 - uT * 11.)), core = exp(-vQ.x * vQ.x * 14.), loose = smoothstep(.12, .95, vArch); a = smoothstep(0., .03, vArch) * (core * mix(.95, .30 + .6 * st, loose) + e * loose * .75 * smoothstep(.52, .80, dr) + e * .16 * st); n = st; } if (a < .015) discard;
          vec3 night = vC * (1.7 - .8 * vQ.y) * (.65 + .7 * n) + vec3(.22) * n, day = vec3(.86, .92, .97) * (.6 + .4 * n); gl_FragColor = vec4(mix(day, night, smoothstep(.12, .7, uDusk)), a * .8);
          ${END}
        }` })); this.jets.name = 'Jet wave water jets'; this.jets.renderOrder = 5;
    // the water itself: dark, moving a little, the jets' colours lying on it in long streaks
    const W = (cfg.wideM || 30) / 2, wp = [], ws = [], wi = [], Q = J.filter((q) => q[6] === 0), o0 = R[0]?.off || 0; Q.forEach((q, i) => { for (const s of [-1, 1]) { wp.push(q[0] + q[2] * (s * W - o0), q[7], q[1] + q[3] * (s * W - o0)); ws.push(q[4], s); } if (i) wi.push(i * 2 - 2, i * 2 - 1, i * 2, i * 2 - 1, i * 2 + 1, i * 2); });
    const wg = new THREE.BufferGeometry(); wg.setAttribute('position', new THREE.Float32BufferAttribute(wp, 3)); wg.setAttribute('aS', new THREE.Float32BufferAttribute(ws, 2)); wg.setIndex(wi); wg.boundingSphere = sph.clone(); const L0 = R[0]?.colors || ['#46f0e0'];
    this.u.uC0 = { value: new THREE.Color(L0[0]) }; this.u.uC1 = { value: new THREE.Color(L0[L0.length - 1]) };
    this.water = new THREE.Mesh(wg, new THREE.ShaderMaterial({ uniforms: this.u, side: THREE.DoubleSide,
      vertexShader: `#include <common>
        #include <logdepthbuf_pars_vertex>
        attribute vec2 aS; varying vec2 vS; varying vec3 vW; void main() { vS = aS; vW = position; gl_Position = projectionMatrix * viewMatrix * vec4(position, 1.);
          ${LOG_V}
        }`,
      fragmentShader: `#include <common>
        #include <logdepthbuf_pars_fragment>
        ${HASH_GLSL}
        uniform float uT, uS, uK, uLap, uDusk; uniform vec3 uC0, uC1; varying vec2 vS; varying vec3 vW; ${WAVE}
        void main() {
          ${LOG_F}
          vec3 V = normalize(cameraPosition - vW); float r1 = vn2(vW.xz * .9 + uT * .5), r2 = vn2(vW.zx * 2.3 - uT * .8), f = .04 + .96 * pow(1. - clamp(V.y, 0., 1.), 5.), rip = r1 * .6 + r2 * .4, h = uK * swell(uS - vS.x + (rip - .5) * 9., uT);
          vec3 sky = mix(vec3(.34, .30, .42), vec3(.035, .045, .11), clamp(uDusk, 0., 1.)), c = vec3(.010, .030, .045) + sky * f * (.7 + .6 * rip), g = mix(uC0, uC1, .5 + .5 * sin(uT * .35 + vS.x * .05 + uLap * 1.7)); c += g * h * (.16 + .62 * smoothstep(.46, .72, rip)) * (1.1 - .55 * abs(vS.y)) * mix(.25, 1., uDusk); gl_FragColor = vec4(c, 1.);
          ${END}
        }` })); this.water.name = 'Jet wave water'; for (const m of [this.water, this.jets]) { m.castShadow = m.receiveShadow = false; m.userData.bake = false; m.frustumCulled = true; this.group.add(m); }
  }
  tick(dt) { dt = Math.min(.1, dt || 0); const u = this.u, s = this.ride(), E = this.cfg.lengthM || 1; u.uT.value = (u.uT.value + dt) % 900; if (s == null) return; const k = lapPower(this.cfg.laps, s, E); u.uS.value = ((s % E) + E) % E; u.uAll.value = s; u.uLap.value = Math.floor(s / E); u.uK.value += (k - u.uK.value) * (u.uK.value ? 1 - Math.exp(-dt / 1.5) : 1); }
  dispose() { this.group.removeFromParent(); for (const m of [this.jets, this.water]) { m.geometry.dispose(); m.material.dispose(); } }
}
