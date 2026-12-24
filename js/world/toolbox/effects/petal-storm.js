// A gust that tears the petals off the cherries and drives them across the road in waves, lit by the lamps they pass. [tokyo treatment, 24 Dec 2026]
//
//   "petals": { "zones": […], "storm": { "fromM", "toM", "count": 2600, "wind": 6 (m/s), "from": "left" | "right", "colors": ["#ffd9e4", …], "size": 1, "base": .3 (its own brightness, beside the lamps'), "k": 1, "calm": .22 (how much of it flies between two waves), "nearM": 2.4 (how near the eye) } }
//
// One instanced quad per petal in a 40 × 10 × 40 m box that travels with the eye, its edges wrapped in the shader (as petals.js): each keeps its place in the world. Three waves run through it one behind another,
// so the air fills and clears; petals swirl up behind each front. They take the street's own light (city/street-light.js) where there is one. One draw call; a third as many on Light.
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';

export class PetalStorm {
  constructor(parent, cfg, { low = false, light = null, routeDir = null } = {}) {
    this.cfg = cfg; this.routeDir = routeDir; const n = Math.round((cfg.count || 2600) * (low ? .33 : 1)), R = randomSequence(3517), g = new THREE.InstancedBufferGeometry(); g.instanceCount = n; g.setIndex([0, 1, 2, 0, 2, 3]);
    g.setAttribute('position', new THREE.Float32BufferAttribute([-.5, -.36, 0, .5, -.2, 0, .5, .2, 0, -.5, .36, 0], 3)); const seed = new Float32Array(n * 4), tint = new Float32Array(n * 3), cols = (cfg.colors || ['#ffdce6', '#ffeaf0', '#f8c3d3']).map((c) => new THREE.Color(c));
    for (let i = 0; i < n; i++) { seed.set([R(), R(), R(), (i + .5) / n], i * 4); cols[i % cols.length].toArray(tint, i * 3); }
    g.setAttribute('aSeed', new THREE.InstancedBufferAttribute(seed, 4)); g.setAttribute('aTint', new THREE.InstancedBufferAttribute(tint, 3));
    this.uniforms = { uT: { value: 0 }, uK: { value: 0 }, uCam: { value: new THREE.Vector3() }, uWind: { value: new THREE.Vector2(1, 0) }, uV: { value: cfg.wind || 6 }, uBase: { value: cfg.base ?? .30 }, uSize: { value: cfg.size || 1 }, uCalm: { value: cfg.calm ?? .22 }, uNear: { value: cfg.nearM ?? 2.4 }, ...(light?.u ? { uSlMap: light.u.uSlMap, uSlBox: light.u.uSlBox, uSlK: light.u.uSlK } : { uSlMap: { value: null }, uSlBox: { value: new THREE.Vector4(0, 0, 0, 0) }, uSlK: { value: 0 } }) };
    this.material = new THREE.ShaderMaterial({ uniforms: this.uniforms, side: THREE.DoubleSide, transparent: true, depthWrite: false,
      vertexShader: `attribute vec4 aSeed; attribute vec3 aTint; uniform float uT, uK, uV, uBase, uSize, uCalm, uNear; uniform vec3 uCam; uniform vec2 uWind; uniform sampler2D uSlMap; uniform vec4 uSlBox; uniform float uSlK; varying vec3 vC; varying float vA; varying vec2 vQ;
        void main() { vQ = position.xy * vec2(2., 2.8); vec3 B = vec3(40., 10., 40.); float a = aSeed.x * 6.283, v = uV * (.75 + .5 * aSeed.y); vec3 W = vec3(uWind.x, 0., uWind.y), S = vec3(-uWind.y, 0., uWind.x);
          vec3 p = aSeed.xyz * B + W * v * uT + vec3(0., -.32 * uT, 0.); float along = dot(p, W) - uV * uT * .92;
          p += S * sin(uT * (.8 + aSeed.z) + a) * 1.1 + vec3(0., 1., 0.) * (sin(along * .42 + a * .25) * 1.2 + sin(uT * 2.1 + a) * .3) + W * sin(uT * 1.3 + a * 2.) * .8;
          vec3 o = uCam + vec3(0., 3.4, 0.); p = mod(p - o + B * .5, B) - B * .5 + o;
          // the waves: three fronts at their own distances, drawn out sideways
          float w = dot(p, W) - uV * uT * .92, front = .5 + .5 * sin(w * .21 + .6 * sin(dot(p, S) * .11)), far = length((p - o).xz), d = distance(p, uCam);
          float r = (.052 + .036 * aSeed.z) * uSize, least = d * .0030, g = max(r, least), u = uT * (3. + aSeed.z * 5.) + a, t = a * 3. + uT * 1.7;
          vec3 q = position * 2. * g; q = vec3(q.x, q.y * cos(u) - q.z * sin(u), q.y * sin(u) + q.z * cos(u)); q = vec3(q.x * cos(t) + q.z * sin(t), q.y, -q.x * sin(t) + q.z * cos(t));
          vec4 mv = viewMatrix * vec4(p + q, 1.); vec2 m = (p.xz - uSlBox.xy) * uSlBox.zw; vec3 l = texture2D(uSlMap, m).rgb; l = l * l * 5. * uSlK;
          vA = step(aSeed.w, uK * (uCalm + (1. - uCalm) * smoothstep(.35, .9, front))) * smoothstep(19.5, 14., far) * smoothstep(uNear, uNear * 2.1, -mv.z) * min(1., r / g + .25);
          vC = aTint * (uBase + l * .62 * exp(-max(0., p.y - uCam.y + 1.) * .07)) * (.8 + .3 * abs(cos(u))); gl_Position = vA > .01 ? projectionMatrix * mv : vec4(2., 2., 2., 1.); }`,
      fragmentShader: `varying vec3 vC; varying float vA; varying vec2 vQ; void main() { if (dot(vQ, vQ) > 1.15) discard; gl_FragColor = vec4(vC, vA * .96);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }` });
    this.mesh = new THREE.Mesh(g, this.material); this.mesh.name = 'Petals in a gust'; this.mesh.frustumCulled = false; this.mesh.renderOrder = 6; this.mesh.castShadow = false; this.mesh.visible = false; parent.add(this.mesh);
  }
  /** how thick it blows at s metres (0–1): it rises over 70 m and dies away over 90 */
  strength(s) { const { fromM: a, toM: b, k = 1 } = this.cfg, e = (x) => { x = Math.max(0, Math.min(1, x)); return x * x * (3 - 2 * x); }; return k * Math.min(e((s - a) / 70), e((b - s) / 90)); }
  tick(dt, camera, s) {
    const p = camera?.position || camera; if (!p) return; const U = this.uniforms, k = Number.isFinite(s) ? this.strength(s) : 0; U.uK.value = k; this.mesh.visible = k > .005; if (!this.mesh.visible) return;
    U.uT.value += Math.min(.1, dt || 0); U.uCam.value.copy(p); const f = this.routeDir?.(s); if (f) { const q = this.cfg.from === 'right' ? 1 : -1, x = f.fz * q + f.fx * .35, z = -f.fx * q + f.fz * .35, l = Math.hypot(x, z) || 1; if (!this._set) { U.uWind.value.set(x / l, z / l); this._set = true; } }      // (across the road and a little along with the rider; kept as it began, or the air would jump)
  }
  dispose() { this.mesh.removeFromParent(); this.mesh.geometry.dispose(); this.material.dispose(); }
}
