// A trail of flower petals on the road that lights up ahead of the rider, runs before him and stays alight behind. [guanajuato, 28 Dec 2026]
//
//   scene "petalTrail": { "fromM", "toM", "perM": 14, "wideM": 3.4 (how far to each side of the middle they lie), "leadM": 46 (how far ahead of him the light has come), "wakeAt": .7 (only once the city's lamps are up so far: cityBlocks.live), "colors": ["#ffb02e", …], "k": 1, "liftM": .7 }
//   const T = new PetalTrail(parent, cfg, { frameAt, metre, dusk, low })      T.tick(dt, camera) · T.dispose()      frontAt(s, was, cfg) pure
// Before the light comes the petals lie there as plain petals. At its front they flare and rise a little, turning, then settle and glow. One draw call; a third as many on Light. A version of the game without the lamps' level shows it whenever he is there.
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';

/** the metre the light has reached with the rider at s: leadM ahead of him, faster than he is over the first metres, never back; a new pass from before the start begins again        pure */
export const frontAt = (s, was, { fromM, leadM = 46 }) => { if (s < fromM - 160) return fromM - 1; const w = Math.max(0, Math.min(1, (s - fromM + 60) / 60)); return Math.max(was, fromM - 1 + (s - fromM + leadM + 1) * w); };

export class PetalTrail {
  constructor(parent, cfg, { frameAt, metre, dusk = null, low = false }) {
    this.c = cfg; this.o = { metre, dusk }; const L = cfg.toM - cfg.fromM, n = Math.round(L * (cfg.perM || 14) * (low ? .34 : 1)), R = randomSequence(811), g = this.g = new THREE.InstancedBufferGeometry(); g.instanceCount = n; g.setIndex([0, 1, 2, 0, 2, 3]); g.setAttribute('position', new THREE.Float32BufferAttribute([-.5, 0, -.34, .5, 0, -.2, .5, 0, .2, -.5, 0, .34], 3));
    const at = new Float32Array(n * 4), sd = new Float32Array(n * 4), W = cfg.wideM ?? 3.4;
    for (let i = 0; i < n; i++) { const m = cfg.fromM + L * (i + R()) / n, f = frameAt(m), band = R(), sway = Math.sin(m * .055) * .9, lat = band < .62 ? sway + (R() + R() - 1) * 1.15 : (R() * 2 - 1) * W, y = f.y + .095 + .03 * R(); at.set([f.x - f.fz * lat, y, f.z + f.fx * lat, m], i * 4); sd.set([R(), R(), R(), R()], i * 4); }      // (most of them in a winding band, the rest strewn from kerb to kerb)
    g.setAttribute('aAt', new THREE.InstancedBufferAttribute(at, 4)); g.setAttribute('aSd', new THREE.InstancedBufferAttribute(sd, 4)); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e9); const C = (cfg.colors || ['#ff8a10', '#ffa51f', '#ff6a10']).map((c) => new THREE.Color(c)); while (C.length < 3) C.push(C[0]);
    this.u = { uF: { value: 0 }, uT: { value: 0 }, uK: { value: cfg.k ?? 1 }, uDay: { value: .5 }, uLift: { value: cfg.liftM ?? .7 }, uA: { value: C[0] }, uB: { value: C[1] }, uC: { value: C[2] } };
    this.m = new THREE.ShaderMaterial({ uniforms: this.u, side: THREE.DoubleSide, transparent: true, depthWrite: false,
      vertexShader: `#include <common>
        #include <logdepthbuf_pars_vertex>
        attribute vec4 aAt, aSd; uniform float uF, uT, uK, uDay, uLift; uniform vec3 uA, uB, uC; varying vec3 vC; varying float vA; varying vec2 vQ;
        void main() { vQ = position.xz * vec2(2., 2.9); float past = uF - aAt.w - aSd.z * 5., on = smoothstep(0., 5., past), flare = on * exp(-max(0., past - 4.) * .11), a = aSd.x * 6.283, up = uLift * flare * (.35 + aSd.y) * (.7 + .3 * sin(uT * 2.3 + a));
          vec3 p = aAt.xyz + vec3(sin(uT * 1.1 + a) * .22 * flare, up, cos(uT * .9 + a * 2.) * .22 * flare); float d = distance(p, cameraPosition), r = (.046 + .030 * aSd.y) * (1. + .5 * flare), g = max(r, d * .0022), t = a + uT * 1.6 * flare, e = (.25 + 1.3 * flare) * (aSd.z - .5) * 2.;
          vec3 q = position * g * 2.; q = vec3(q.x, q.x * sin(e) + q.z * sin(e * .7), q.z); q = vec3(q.x * cos(t) + q.z * sin(t), q.y, -q.x * sin(t) + q.z * cos(t)); vec4 mv = viewMatrix * vec4(p + q, 1.);
          vec3 c = aSd.w < .4 ? uA : aSd.w < .75 ? uB : uC; vC = c * (uDay + uK * on * (.95 + 1.1 * flare + .14 * sin(uT * 3. + a * 5.))); vA = min(1., r / g + .15) * smoothstep(1.1, 2.6, d); gl_Position = projectionMatrix * mv;
          #include <logdepthbuf_vertex>
        }`,
      fragmentShader: `#include <common>
        #include <logdepthbuf_pars_fragment>
        varying vec3 vC; varying float vA; varying vec2 vQ; void main() {
        #include <logdepthbuf_fragment>
        float w = .92 * sqrt(max(0., 1. - vQ.x * vQ.x)) * (.72 + .28 * vQ.x); if (abs(vQ.y) > w + .04) discard; float e = abs(vQ.y) / max(w, .05); gl_FragColor = vec4(vC * (.62 + .30 * vQ.x + .34 * e * e) * (1. - .28 * smoothstep(.16, .0, abs(vQ.y))) , vA);      // (a petal: narrow where it sat, a fold down its middle, its rim thin and bright)
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }` });
    this.mesh = new THREE.Mesh(g, this.m); this.mesh.name = 'Trail of petals'; this.mesh.frustumCulled = false; this.mesh.castShadow = false; this.mesh.renderOrder = 5; this.mesh.visible = false; parent.add(this.mesh); this.f = cfg.fromM - 1;
  }
  tick(dt, camera) {
    const c = camera?.position || camera; if (!c) return; const s = this.o.metre(c), D = this.o.dusk?.(), C = this.c; this.mesh.visible = s != null && s > C.fromM - 260 && s < C.toM + 60; if (!this.mesh.visible) { this.f = C.fromM - 1; return; }
    const up = D == null || D > (C.wakeAt ?? .7); this.f = up ? frontAt(s + 5, this.f, C) : C.fromM - 1; this.u.uF.value = this.f; this.u.uT.value += Math.min(.1, dt || 0); this.u.uDay.value = .62 - .44 * (D ?? .8);
  }
  dispose() { this.g.dispose(); this.m.dispose(); this.mesh.removeFromParent(); }
}
