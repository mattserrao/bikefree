// Hundreds of small lights that draw figures in the night sky and fly from one to the next as the ride goes on. [lasvegas, 28 Dec 2026]
//
//   scene "skyFigures": { "count": 420, "size": .9 (m), "moveM": 70 (metres of the ride a change takes), "figures": [{ "fromM": metre of the ride (over all laps), "at": [lat, lon, m over the sea] its middle, "faceDeg": the compass bearing it is looked at along, "highM": 60,
//                         "lines": [[x, y, x, y, …], …] (0-1 across its height, y up), "color": "#ffc850", "color2": "#ff5ab4" }], "toM": they go out }
//   const F = new SkyFigures(parent, cfg, { toLocal, ride: () => metres | null, low })      F.tick(dt) · F.dispose()          one draw, none before the first figure
import * as THREE from '../../../../vendor/three.js';

/** n points spread evenly along the lines        pure */
export function spread(lines, n) {
  const seg = []; let L = 0; for (const l of lines) for (let i = 0; i + 3 < l.length; i += 2) { const d = Math.hypot(l[i + 2] - l[i], l[i + 3] - l[i + 1]); if (d > 1e-6) { seg.push([l[i], l[i + 1], l[i + 2], l[i + 3], L, d]); L += d; } }
  const out = []; let j = 0; for (let i = 0; i < n && seg.length; i++) { const s = L * (i + .5) / n; while (j < seg.length - 1 && s > seg[j][4] + seg[j][5]) j++; const [a, b, c, d, at, len] = seg[j], k = Math.min(1, (s - at) / len); out.push([a + (c - a) * k, b + (d - b) * k]); } return out;
}
/** which figure, and how far the lights have flown on to it from the one before: [index | -1, 0-1]        pure */
export function stageAt(figs, s, move = 70) { let i = -1; while (i + 1 < figs.length && s >= figs[i + 1].fromM) i++; return i < 0 ? [-1, 0] : [i, Math.min(1, (s - figs[i].fromM) / move)]; }

export class SkyFigures {
  constructor(parent, cfg, { toLocal, ride = () => null, low = false }) {
    this.cfg = cfg; this.ride = ride; this.i = -2; const n = this.n = Math.round((cfg.count || 400) * (low ? .6 : 1)), c = new THREE.Color();
    this.P = (cfg.figures || []).map((q) => { const o = toLocal(q.at[0], q.at[1]), a = q.faceDeg * Math.PI / 180, rx = Math.cos(a), rz = Math.sin(a), H = q.highM || 50, p = new Float32Array(n * 3), C = new Float32Array(n * 3), A = new THREE.Color(q.color || '#ffc850'), B = new THREE.Color(q.color2 || q.color || '#ffc850'); spread(q.lines, n).forEach(([x, y], i) => { const w = ((i * .618) % 1 - .5) * 2.5; p.set([o.x + rx * (x - .5) * H + rz * w, q.at[2] + (y - .5) * H, o.z + rz * (x - .5) * H - rx * w], i * 3); c.lerpColors(A, B, Math.min(1, Math.max(0, y))).toArray(C, i * 3); }); return { p, C }; });
    const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.instanceCount = n; for (const k of ['aP', 'aQ', 'aC', 'aD']) g.setAttribute(k, new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3)); g.setAttribute('aI', new THREE.InstancedBufferAttribute(Float32Array.from({ length: n }, (_, i) => (i * .618034) % 1), 1));
    this.u = { uT: { value: 0 }, uK: { value: 0 }, uOn: { value: 0 }, uSize: { value: cfg.size || .9 } };
    this.mesh = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: this.u, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
      vertexShader: `#include <common>
        #include <logdepthbuf_pars_vertex>
        attribute vec3 aP, aQ, aC, aD; attribute float aI; uniform float uT, uK, uSize; varying vec2 vE; varying vec3 vC; varying float vT;
        void main() { float k = smoothstep(0., 1., clamp(uK * 1.5 - aI * .5, 0., 1.)), arch = sin(k * 3.14159); vec3 p = mix(aP, aQ, k) + vec3(sin(aI * 40.) * 9., 7. + 8. * aI, cos(aI * 53.) * 9.) * arch + .22 * vec3(sin(uT * .9 + aI * 30.), sin(uT * 1.1 + aI * 50.), cos(uT * .8 + aI * 20.));
          vec4 v = viewMatrix * vec4(p, 1.); float s = max(uSize, -v.z * .0021); v.xy += position.xy * s * 1.8; vE = position.xy; vC = mix(aC, aD, k); vT = .82 + .18 * sin(uT * 2. + aI * 60.); gl_Position = projectionMatrix * v;
          #include <logdepthbuf_vertex>
        }`,
      fragmentShader: `#include <common>
        #include <logdepthbuf_pars_fragment>
        uniform float uOn; varying vec2 vE; varying vec3 vC; varying float vT;
        void main() {
          #include <logdepthbuf_fragment>
          float r = length(vE), core = 1. - smoothstep(.22, .42, r), halo = pow(max(0., 1. - r), 2.5); if (r > 1.) discard; gl_FragColor = vec4((vC * vC * (3.0 * core + .8 * halo) + vC * .5 * core) * vT * uOn, 1.);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }` })); this.mesh.name = 'Sky figures'; this.mesh.frustumCulled = false; this.mesh.visible = false; this.mesh.userData.bake = false; this.mesh.renderOrder = 6; parent.add(this.mesh);
  }
  tick(dt) {
    const s = this.ride(), u = this.u; u.uT.value = (u.uT.value + Math.min(.1, dt || 0)) % 900; if (s == null || !this.P.length) return; const F = this.cfg.figures, [i, k] = stageAt(F, s, this.cfg.moveM || 70); this.mesh.visible = i >= 0 && s < (this.cfg.toM ?? 1e9); if (i < 0) { this.i = -2; return; }
    if (i !== this.i) { this.i = i; const a = this.mesh.geometry.attributes, from = this.P[Math.max(0, i - 1)], to = this.P[i]; if (i === 0) { a.aP.array.set(to.p); for (let j = 0; j < this.n; j++) { a.aP.array[j * 3 + 1] = F[0].at[2] - (F[0].highM || 50) * .9; } a.aC.array.set(to.C); } else { a.aP.array.set(from.p); a.aC.array.set(from.C); } a.aQ.array.set(to.p); a.aD.array.set(to.C); for (const n of ['aP', 'aQ', 'aC', 'aD']) a[n].needsUpdate = true; }
    u.uK.value = k; u.uOn.value = i === 0 ? Math.min(1, k * 3) : 1;
  }
  dispose() { this.mesh.removeFromParent(); this.mesh.geometry.dispose(); this.mesh.material.dispose(); }
}
