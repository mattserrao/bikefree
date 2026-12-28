// A shower that comes and goes while the ride is on one stretch: thin streaks round the eye, nothing before and after. The wet road is the light's own business (routes.js rideLight "wet"). [lasvegas, 28 Dec 2026]
//
//   scene "passingShower": { "fromM", "toM": metres of the ride (over all laps), "easeM": 180 (how long it takes to come and to go), "color": "#c8d4f0", "strength": 1 }
//   const S = new PassingShower(parent, cfg, { ride: () => metres | null, low })      S.tick(dt, camera) · S.dispose()          one draw while it rains, none otherwise
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';

/** how hard it rains, 0-1        pure */
export const showerAt = (s, { fromM: a, toM: b, easeM: e = 180 }) => { const k = Math.max(0, Math.min(1, (s - a) / e, (b - s) / e)); return k * k * (3 - 2 * k); };
const BOX = [34, 18, 34];
export class PassingShower {
  constructor(parent, cfg, { ride = () => null, low = false }) {
    this.cfg = cfg; this.ride = ride; const n = low ? 420 : 1100, R = randomSequence(77), g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.instanceCount = n; g.setAttribute('aO', new THREE.InstancedBufferAttribute(Float32Array.from({ length: n * 4 }, () => R()), 4));
    this.u = { uT: { value: 0 }, uK: { value: 0 }, uC: { value: new THREE.Color(cfg.color || '#c8d4f0') }, uBox: { value: new THREE.Vector3(...BOX) } };
    this.mesh = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: this.u, transparent: true, depthWrite: false, side: THREE.DoubleSide,
      vertexShader: `#include <common>
        #include <logdepthbuf_pars_vertex>
        attribute vec4 aO; uniform float uT, uK; uniform vec3 uBox; varying float vA; varying vec2 vE;
        void main() { vec3 p = aO.xyz * uBox + vec3(uT * 1.6, -uT * (15. + 5. * aO.w), uT * .6), c = cameraPosition; p = mod(p - c + uBox * .5, uBox) - uBox * .5 + c; vec3 dir = normalize(vec3(-.10, 1., -.04)), to = p - c, r = normalize(cross(dir, to)); float d = length(to); vec3 w = p + dir * position.y * (.55 + .5 * aO.w) + r * position.x * (.0045 + d * .00045); vA = step(aO.w, .15 + .85 * uK) * smoothstep(1.2, 3., d) * (1. - smoothstep(12., 17., d)) * uK; vE = position.xy; gl_Position = projectionMatrix * viewMatrix * vec4(w, 1.);
          #include <logdepthbuf_vertex>
        }`,
      fragmentShader: `#include <common>
        #include <logdepthbuf_pars_fragment>
        uniform vec3 uC; varying float vA; varying vec2 vE;
        void main() {
          #include <logdepthbuf_fragment>
          float a = vA * (1. - vE.x * vE.x) * sin(vE.y * 3.14159) * .34; if (a < .01) discard; gl_FragColor = vec4(uC, a);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }` })); this.mesh.name = 'Passing shower'; this.mesh.frustumCulled = false; this.mesh.visible = false; this.mesh.userData.bake = false; this.mesh.renderOrder = 8; parent.add(this.mesh);
  }
  tick(dt) { const s = this.ride(), k = s == null ? 0 : showerAt(s, this.cfg) * (this.cfg.strength ?? 1); this.u.uT.value = (this.u.uT.value + Math.min(.1, dt || 0)) % 600; this.u.uK.value = k; this.mesh.visible = k > .01; }
  dispose() { this.mesh.removeFromParent(); this.mesh.geometry.dispose(); this.mesh.material.dispose(); }
}
