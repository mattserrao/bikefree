// Water jets that play in a lake: a tall one in the middle, a ring of lower ones round it, all falling back in drops. [central park, second round, 24 Dec 2026]
//
//   scene "jets": [{ "lat", "lon" | "atM", "right" (m from the road's middle, + right), "waterM": the water's height above the sea, "highM": 18, "ring": 6 (0: only the middle one), "ringM": 7, "ringHighM": a third of highM, "drops": 1300, "reachM": 900 }]
//   const F = new JetFountains(parent, list, { frameAt, toLocal, low })      F.tick(dt, camera) · F.light(sun, sky) · F.dispose()
// Each drop is a streak drawn along its own way, reckoned in the shader from the time alone. One draw a fountain, only within its reach; a third of the drops on Light. Silent.
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';

const G = 9.81;
/** A drop's height t seconds after it left a jet that climbs `high` metres        pure */
export const dropAt = (high, t) => Math.max(0, Math.sqrt(2 * G * high) * t - .5 * G * t * t);
/** Which jet each of n drops belongs to: [x, z, height], half of them the tall one's        pure */
export function jetsOf(c) { const n = c.ring ?? 6, R = c.ringM ?? 7, H = c.highM ?? 18, h = c.ringHighM ?? H / 3; return [[0, 0, H], ...Array.from({ length: n }, (_, i) => [Math.cos(i / n * 6.283) * R, Math.sin(i / n * 6.283) * R, h])]; }

export class JetFountains {
  constructor(parent, list, { frameAt, toLocal, low = false }) {
    this.light0 = { value: new THREE.Color(1, 1, 1) }; this.t = { value: 0 }; this.items = []; const rand = randomSequence(1862);
    for (const c of list) {
      let x, z; if (c.lat != null) ({ x, z } = toLocal(c.lat, c.lon)); else { const f = frameAt(c.atM); x = f.x - f.fz * (c.right || 0); z = f.z + f.fx * (c.right || 0); }
      const J = jetsOf(c), N = Math.round((c.drops || 1300) * (low ? .34 : 1)), jet = new Float32Array(N * 4), seed = new Float32Array(N * 3), g = new THREE.InstancedBufferGeometry(); g.setIndex([0, 1, 2, 0, 2, 3]); g.setAttribute('position', new THREE.Float32BufferAttribute([-.5, 0, 0, .5, 0, 0, .5, 1, 0, -.5, 1, 0], 3)); g.instanceCount = N;
      for (let i = 0; i < N; i++) { const [a, b, h] = J[i % 2 || J.length < 2 ? 0 : 1 + (i >> 1) % (J.length - 1)]; jet.set([a, b, h * (.72 + .28 * Math.sqrt(rand())), rand() * 6.283], i * 4); seed.set([rand(), rand(), rand()], i * 3); }
      g.setAttribute('aJet', new THREE.InstancedBufferAttribute(jet, 4)); g.setAttribute('aSeed', new THREE.InstancedBufferAttribute(seed, 3));
      const m = new THREE.ShaderMaterial({ uniforms: { uT: this.t, uLight: this.light0 }, side: THREE.DoubleSide,
        vertexShader: `attribute vec4 aJet; attribute vec3 aSeed; uniform float uT; varying float vS;
          void main() {
            float v = sqrt(19.62 * aJet.z), T = 2. * v / 9.81, t = fract(uT / T + aSeed.x) * T, out0 = (.018 + .055 * aSeed.y) * v; vec2 d = vec2(cos(aJet.w), sin(aJet.w));
            vec3 p = vec3(aJet.x, 0., aJet.y) + vec3(d.x * out0 * t, v * t - 4.905 * t * t, d.y * out0 * t), w = vec3(d.x * out0, v - 9.81 * t, d.y * out0);
            vec4 a = modelViewMatrix * vec4(p, 1.), b = modelViewMatrix * vec4(p + w * (.09 + .07 * aSeed.z), 1.); vec2 s = b.xy - a.xy; s = length(s) > 1e-4 ? normalize(s) : vec2(0., 1.);
            float wide = (.045 + .07 * aSeed.z + .10 * t / T) * (1. + min(1.6, -a.z / 170.)); vec4 q = mix(a, b, position.y); q.xy += vec2(-s.y, s.x) * position.x * wide - s * (position.y < .5 ? .05 : -.05);
            vS = .78 + .30 * aSeed.y; gl_Position = projectionMatrix * q;
          }`,
        fragmentShader: 'varying float vS; uniform vec3 uLight; void main() { gl_FragColor = vec4(vec3(.90, .95, 1.) * uLight * vS, 1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' });
      const mesh = new THREE.Mesh(g, m); mesh.name = 'Jet fountain, moving'; mesh.position.set(x, (c.waterM ?? 0) + .05, z); mesh.frustumCulled = false; mesh.visible = false; parent.add(mesh); this.items.push({ mesh, reach: c.reachM ?? 900 });
    }
  }
  tick(dt, camera) { this.t.value += Math.min(.1, dt || 0); const c = camera?.position || camera; if (c) for (const q of this.items) q.mesh.visible = Math.hypot(q.mesh.position.x - c.x, q.mesh.position.z - c.z) < q.reach; }
  /** The engine's sun and sky on the drops. */
  light(sun, sky) { this.light0.value.copy(sun).multiplyScalar(.24).add(sky); }
  dispose() { for (const { mesh } of this.items) { mesh.geometry.dispose(); mesh.material.dispose(); mesh.removeFromParent(); } }
}
