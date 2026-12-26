// Coloured smoke from the torches fans light beside a climb: soft puffs that rise, spread, lean on the wind and thin out. [flanders treatment, 24 Dec 2026]
//
//   scene "fanSmoke": [{ "atM", "right": metres right of the road's middle (− left), "color": "#f0c419", "highM": how high it climbs, 7, "wideM": how far it spreads, 4.6, "puffs": 30 }]
//   const F = new FanSmoke(parent, list, { frameAt, heightAt, low })      F.tick(dt, camera, s) · F.dispose()
// [stelvio treatment, 25 Dec 2026] "onM": [from, to]: lit only while the ride is between these metres (a wave of torches up a mountainside); "farM": still seen from so far off, 420. (core/ride-spot.js says where the ride is.)
// One draw for all; none on Light; nothing drawn while no torch is within 420 m of the camera.
import * as THREE from '../../../../vendor/three.js';
import { rider } from '../core/ride-spot.js';

export class FanSmoke {
  constructor(parent, list, { frameAt, heightAt, low = false }) {
    this.group = new THREE.Group(); this.group.name = 'Fan smoke'; parent.add(this.group); this.t = 0; this.at = []; if (low || !list?.length) return;
    const A = [], B = [], C = [], O = [], timed = list.some((c) => c.onM || c.farM); this.far = Math.max(420, ...list.map((c) => c.farM || 0)); let q = 11; const rnd = () => ((q = (q * 16807) % 2147483647) - 1) / 2147483646;
    for (const c of list) { const f = frameAt(c.atM), r = c.right || 0, x = f.x - f.fz * r, z = f.z + f.fx * r, y = heightAt(x, z) + 1.7, col = new THREE.Color(c.color || '#f0c419'), n = c.puffs || 30; this.at.push([x, y, z]); for (let i = 0; i < n; i++) { A.push(x, y, z); B.push((i + rnd() * .6) / n, rnd(), c.highM || 7, c.wideM || 4.6); C.push(col.r, col.g, col.b); O.push(...(c.onM || [-1e9, 1e9]), c.farM || 420); } }
    const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.setAttribute('aAt', new THREE.InstancedBufferAttribute(new Float32Array(A), 3)); g.setAttribute('aK', new THREE.InstancedBufferAttribute(new Float32Array(B), 4)); g.setAttribute('aC', new THREE.InstancedBufferAttribute(new Float32Array(C), 3)); if (timed) g.setAttribute('aOn', new THREE.InstancedBufferAttribute(new Float32Array(O), 3)); g.instanceCount = A.length / 3;
    this.U = { uT: { value: 0 }, uSun: { value: timed ? 3.6 : 2.4 }, uFade: { value: 420 }, ...(timed ? { uS: { value: 0 } } : {}) };
    this.mesh = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: this.U, vertexShader: /* glsl */`
      attribute vec3 aAt, aC; attribute vec4 aK; ${timed ? 'attribute vec3 aOn; uniform float uS; ' : ''}uniform float uT, uFade; varying vec2 vQ; varying vec3 vC; varying float vA, vR, vL;
      void main(){ float t = fract(aK.x + uT * (.085 + .02 * aK.y)), a = aK.y * 6.283 + aK.x * 9., up = 1. - (1. - t) * (1. - t); vec3 p = aAt + vec3(cos(a) * aK.w * .34 * t + 2.6 * t * t, aK.z * up * (.7 + .4 * aK.y), sin(a) * aK.w * .34 * t - 1.5 * t * t);
        float s = mix(.22, aK.w * .52, sqrt(t)); vec4 v = viewMatrix * vec4(p, 1.); float r = a + uT * .25 * (aK.y - .5); vec2 q = mat2(cos(r), sin(r), -sin(r), cos(r)) * position.xy; v.xy += position.xy * s; vQ = q; vC = aC; vR = aK.y * 17.; vL = position.y; vA = smoothstep(0., .06, t) * (1. - smoothstep(.42, 1., t)) * smoothstep(${timed ? 'aOn.z, aOn.z * .7' : 'uFade, uFade * .7'}, -v.z)${timed ? ' * smoothstep(aOn.x + t * 60., aOn.x + t * 60. + 12., uS) * smoothstep(aOn.y + t * 60. + 12., aOn.y + t * 60., uS)' : ''}; gl_Position = projectionMatrix * v; }`, fragmentShader: /* glsl */`
      varying vec2 vQ; varying vec3 vC; varying float vA, vR, vL; uniform float uSun;
      float bl(vec2 p){ return sin(p.x * 3.1 + vR) * sin(p.y * 2.7 - vR * 1.3) * .5 + sin(p.x * 6.3 - vR * 2.) * sin(p.y * 5.9 + vR) * .28; }
      void main(){ float d = length(vQ) + bl(vQ) * .22, a = smoothstep(1., .15, d) * vA * .86; if (a < .004) discard; vec3 c = vC * (.52 + .34 * (vL * .5 + .5) + .12 * bl(vQ * 1.7)) + vec3(.05); gl_FragColor = vec4(c * uSun, a);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }` })); this.mesh.name = 'Fan smoke puffs'; this.mesh.frustumCulled = false; this.mesh.renderOrder = 6; this.mesh.visible = false; this.mesh.userData.replaced = false; this.group.add(this.mesh);
  }
  tick(dt, camera, s) { if (!this.mesh) return; this.t += dt; const p = camera?.position; this.mesh.visible = !p || this.at.some(([x, , z]) => (x - p.x) ** 2 + (z - p.z) ** 2 < this.far ** 2); if (this.U.uS) this.U.uS.value = s ?? rider.ride ?? 0; this.U.uT.value = this.t % 1000; }
  dispose() { this.mesh?.geometry.dispose(); this.mesh?.material.dispose(); this.group.removeFromParent(); }
}
