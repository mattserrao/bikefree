// Dust that hangs over a road where a race has just gone through: low soft puffs along the way before and behind the rider, drifting off on the wind, bright against a low sun. Mist or spray in another colour. [roubaix treatment, 25 Dec 2026]
//
//   scene "roadDust": [{ "fromM", "toM", "color": "#d8b98a", "amount": 0–1, "highM": 2.6 (how high it hangs), "wideM": 7 (how far off the road it goes) }]      stretches of the ride; it fades in and out over their first and last 60 m
//   const D = new RoadDust(parent, list, { frameAt, end, ride: () => metre | null, low })      D.tick(dt, camera) · D.dispose()
// One draw, a few hundred puffs that belong to places on the road, so they stand still as one rides through them; none on Light, none outside its stretches.
import * as THREE from '../../../../vendor/three.js';

const AHEAD = 95, BEHIND = 12;
/** How thick it is at a metre, and which stretch: [0–1, index]        pure */
export function dustAt(list, s) { let best = 0, at = -1; (list || []).forEach((q, i) => { const e = Math.min((s - q.fromM) / 60, (q.toM - s) / 60, 1), k = e > 0 ? e * (q.amount ?? 1) : 0; if (k > best) { best = k; at = i; } }); return [best, at]; }
const h01 = (a, b = 0) => { const s = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return s - Math.floor(s); };

export class RoadDust {
  constructor(parent, list, { frameAt, end, ride = () => null, low = false }) {
    this.group = new THREE.Group(); this.group.name = 'Road dust'; parent.add(this.group); this.list = list; this.frameAt = frameAt; this.end = end; this.ride = ride; this.at = NaN; if (low || !list?.length) return;
    const n = this.n = 230, g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); this.A = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); this.B = new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3); for (const a of [this.A, this.B]) a.setUsage(THREE.DynamicDrawUsage); g.setAttribute('aAt', this.A); g.setAttribute('aK', this.B); g.instanceCount = n;
    this.U = { uT: { value: 0 }, uC: { value: new THREE.Color('#d8b98a') }, uK: { value: 0 } };
    this.mesh = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: this.U, vertexShader: /* glsl */`
      attribute vec4 aAt; attribute vec3 aK; uniform float uT, uK; varying vec2 vQ; varying float vA, vR, vL;
      void main(){ float t = fract(uT * (.045 + .03 * aK.x) + aK.x * 7.); vec3 p = aAt.xyz + vec3(1.5, .5, -.9) * (t - .3) * 2.6; vec4 v = viewMatrix * vec4(p, 1.); float s = aAt.w * (.75 + .6 * t); v.xy += position.xy * vec2(s, s * .62); vQ = position.xy; vR = aK.x * 17.; vL = position.y;
        vA = uK * aK.y * smoothstep(0., .18, t) * smoothstep(1., .55, t) * smoothstep(2.5, 9., -v.z) * smoothstep(${AHEAD.toFixed(1)}, ${(AHEAD * .55).toFixed(1)}, -v.z); gl_Position = projectionMatrix * v; }`, fragmentShader: /* glsl */`
      varying vec2 vQ; varying float vA, vR, vL; uniform vec3 uC;
      float bl(vec2 p){ return sin(p.x * 3.1 + vR) * sin(p.y * 2.7 - vR * 1.3) * .5 + sin(p.x * 6.3 - vR * 2.) * sin(p.y * 5.9 + vR) * .28; }
      void main(){ float d = length(vQ) + bl(vQ) * .20, a = smoothstep(1., .05, d); a *= a * vA; if (a < .004) discard; gl_FragColor = vec4(uC * (1.25 + .35 * vL + .12 * bl(vQ * 1.6)), a);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }` })); this.mesh.name = 'Road dust puffs'; this.mesh.frustumCulled = false; this.mesh.renderOrder = 6; this.mesh.visible = false; this.group.add(this.mesh);
  }
  /** each puff belongs to a piece of road 0.45 m long: the ones the rider has passed are set down again ahead */
  _lay(s, q) { const step = (AHEAD + BEHIND) / this.n, j0 = Math.floor((s - BEHIND) / step); for (let i = 0; i < this.n; i++) { const j = j0 + ((i - j0) % this.n + this.n) % this.n, m = Math.max(0, Math.min(this.end - 1, j * step)), f = this.frameAt(m), r = (h01(j, 1) * 2 - 1), d = Math.sign(r) * Math.abs(r) ** .8 * (q.wideM ?? 7), y = f.y + .25 + (q.highM ?? 2.6) * h01(j, 2) ** 1.6; this.A.setXYZW(i, f.x - f.fz * d, y, f.z + f.fx * d, 1.5 + 2.4 * h01(j, 3)); this.B.setXYZ(i, h01(j, 4), .5 + .5 * h01(j, 5), 0); } this.A.needsUpdate = this.B.needsUpdate = true; }
  tick(dt) { if (!this.mesh) return; const s = this.ride(); const [k, i] = s == null ? [0, -1] : dustAt(this.list, s); this.mesh.visible = k > .01; if (!this.mesh.visible) return; const q = this.list[i]; this.U.uT.value = (this.U.uT.value + (dt || 0)) % 1000; this.U.uK.value = k * .30; this.U.uC.value.set(q.color || '#d8b98a'); if (!(Math.abs(s - this.at) < .45)) { this.at = s; this._lay(s, q); } }
  dispose() { this.mesh?.geometry.dispose(); this.mesh?.material.dispose(); this.group.removeFromParent(); }
}
