// Paper lanterns let go into the evening sky: hundreds of small warm lights that rise from a square or a courtyard as the rider comes near, drift on the wind and go out high up. [tokyo, round 2, 24 Dec 2026]
//
//   scene "skyLanterns": { "fromM", "toM", "areas": [{ x, z, r }] or [{ lat, lon, r }], "y": the ground they leave, "count": 400, "highM": 120 (where they are gone), "mps": 2.2 (how fast they rise), "size": 1 (m), "wind": [x, z] m/s, "colors": ["#hex", …] }
//
// They are let go one after another from the moment the rider passes fromM, so the first are high over the roofs when he comes to the place; past toM no more follow. One draw call, moved on the graphics card; half as many on Light.
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';

/** where each starts and when (0–1 of a rise): [x, z, phase, size, …]        pure */
export function planSkyLanterns(cfg, low = false) {
  const n = Math.round((cfg.count || 400) * (low ? .5 : 1)), R = randomSequence(cfg.seed || 1603), A = cfg.areas || [], W = A.map((a) => a.r * a.r), all = W.reduce((s, v) => s + v, 0) || 1, out = [];
  for (let i = 0; i < n; i++) { let u = R() * all, k = 0; while (k < A.length - 1 && u > W[k]) u -= W[k++]; const a = A[k], t = R() * 6.2832, r = Math.sqrt(R()) * a.r; out.push([a.x + Math.cos(t) * r, a.z + Math.sin(t) * r, (i + R()) / n, .72 + .56 * R()]); } return out;
}

export class SkyLanterns {
  constructor(parent, cfg, { low = false, toLocal = null } = {}) {
    const areas = (cfg.areas || []).map((a) => a.lat != null && toLocal ? { ...a, ...toLocal(a.lat, a.lon) } : a); this.cfg = { ...cfg, areas }; const list = planSkyLanterns(this.cfg, low), n = this.count = list.length, g = new THREE.InstancedBufferGeometry(); g.instanceCount = n;
    // a paper bag, open below: narrow foot, round shoulders; aH its height 0–1
    const P = [], N = [], H = [], I = [], prof = [[.30, 0], [.40, .35], [.42, .72], [.30, .96], [0, 1.04]], S = low ? 5 : 7; prof.forEach(([r, h]) => { for (let i = 0; i < S; i++) { const a = i / S * 6.2832; P.push(Math.cos(a) * r, h * 1.15, Math.sin(a) * r); N.push(Math.cos(a), 0, Math.sin(a)); H.push(h); } });
    for (let j = 0; j < prof.length - 1; j++) for (let i = 0; i < S; i++) { const a = j * S + i, b = j * S + (i + 1) % S; I.push(a, a + S, b, b, a + S, b + S); }
    g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('aH', new THREE.Float32BufferAttribute(H, 1)); g.setIndex(I);
    const at = new Float32Array(n * 4), tint = new Float32Array(n * 3), cols = (cfg.colors || ['#ffb257', '#ffc878', '#ff9a4a', '#ffd89a']).map((c) => new THREE.Color(c)); list.forEach((q, i) => { at.set(q, i * 4); cols[i % cols.length].toArray(tint, i * 3); }); g.setAttribute('aAt', new THREE.InstancedBufferAttribute(at, 4)); g.setAttribute('aTint', new THREE.InstancedBufferAttribute(tint, 3));
    this.u = { uT: { value: 0 }, uOff: { value: 1e6 }, uY: { value: cfg.y || 0 }, uHigh: { value: cfg.highM || 120 }, uV: { value: cfg.mps || 2.2 }, uSize: { value: cfg.size || 1 }, uWind: { value: new THREE.Vector2(...(cfg.wind || [.55, .3])) } };
    this.material = new THREE.ShaderMaterial({ uniforms: this.u, side: THREE.DoubleSide, transparent: true, depthWrite: true,
      vertexShader: `#include <common>
        #include <logdepthbuf_pars_vertex>
        attribute float aH; attribute vec4 aAt; attribute vec3 aTint; uniform float uT, uOff, uY, uHigh, uV, uSize; uniform vec2 uWind; varying vec3 vC; varying float vA;
        void main() { float rise = uHigh / uV, born = aAt.z * rise, t = uT - born, turn = floor(max(t, 0.) / rise), age = t - turn * rise, let_go = born + turn * rise;      // (each goes up again and again while the rider is on the stretch)
          float on = step(0., t) * step(let_go, uOff), up = age * uV * (.82 + .36 * fract(aAt.w * 7.3)), a = aAt.z * 91.; vec3 c = vec3(aAt.x, uY + 1.6 + up, aAt.y);
          c.xz += uWind * age * (.4 + .6 * smoothstep(8., 60., up)) + vec2(sin(age * .37 + a), cos(age * .29 + a * 1.7)) * (.6 + up * .035);
          float d = distance(c, cameraPosition), k = aAt.w * uSize * (1. + smoothstep(70., 420., d) * .9), q = .12 * sin(age * 1.1 + a); vec3 p = position * k; p.xy = mat2(cos(q), sin(q), -sin(q), cos(q)) * p.xy;
          vA = on * smoothstep(0., 2.5, age) * smoothstep(uHigh, uHigh * .72, up); vC = aTint * mix(1.55, .62, aH) * (.92 + .08 * sin(uT * 7. + a * 3.));
          gl_Position = vA > .004 ? projectionMatrix * viewMatrix * vec4(c + p, 1.) : vec4(2., 2., 2., 1.);
          #include <logdepthbuf_vertex>
        }`,
      fragmentShader: `#include <common>
        #include <logdepthbuf_pars_fragment>
        varying vec3 vC; varying float vA;
        void main() {
          #include <logdepthbuf_fragment>
          gl_FragColor = vec4(vC, vA);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }` });
    this.mesh = new THREE.Mesh(g, this.material); this.mesh.name = 'Sky lanterns'; this.mesh.frustumCulled = false; this.mesh.renderOrder = 5; this.mesh.castShadow = this.mesh.receiveShadow = false; this.mesh.visible = false; this.mesh.userData.bake = false; parent.add(this.mesh);
  }
  /** s: where the rider is (m). They begin as he passes fromM (a jump into the stretch finds them on their way), and the last leave as he passes toM. */
  tick(dt, s) {
    const { fromM: a, toM: b, highM = 120, mps = 2.2 } = this.cfg, U = this.u, rise = highM / mps, on = Number.isFinite(s) && s >= a && s <= b;
    if (on && !this.on) { this.on = true; U.uOff.value = 1e6; if (!this.mesh.visible) U.uT.value = Math.min(rise * .9, rise * .55 + Math.max(0, (s - a) / 9)); this.mesh.visible = true; }
    if (!on && this.on) { this.on = false; U.uOff.value = U.uT.value; }
    if (!this.mesh.visible) return; U.uT.value += Math.min(.1, dt || 0); if (!this.on && U.uT.value > U.uOff.value + rise) this.mesh.visible = false;
  }
  dispose() { this.mesh.removeFromParent(); this.mesh.geometry.dispose(); this.material.dispose(); }
}
