// What a snow blower throws: a white jet out of its chute that arches over the wall, tears into powder and drifts down behind. [glockner treatment, 24 Dec 2026]
//
//   scene "snowPlume": [{ "atM", "right": metres right of the road's middle (− left), "upM": the chute's mouth over the road, "outM": how far to the right it is thrown (− left), "alongM": how far up the road, "highM": how high over the mouth it arches, 6, "wideM": how wide the powder spreads, 4, "puffs": 90 }]
//   const F = new SnowPlume(parent, list, { frameAt, low })      F.tick(dt, camera) · F.dispose()
// One draw for all; half the puffs on Light; nothing drawn while none is within 700 m of the camera.
import * as THREE from '../../../../vendor/three.js';

export class SnowPlume {
  constructor(parent, list, { frameAt, low = false }) {
    this.group = new THREE.Group(); this.group.name = 'Snow plume'; parent.add(this.group); this.t = 0; this.at = []; if (!list?.length) return;
    const A = [], V = [], B = []; let q = 29; const rnd = () => ((q = (q * 16807) % 2147483647) - 1) / 2147483646;
    for (const c of list) {
      const f = frameAt(c.atM), r = c.right || 0, x = f.x - f.fz * r, z = f.z + f.fx * r, y = f.y + (c.upM ?? 3.5), o = c.outM ?? 14, l = c.alongM || 0, n = Math.round((c.puffs || 90) * (low ? .5 : 1)); this.at.push([x, y, z]);
      for (let i = 0; i < n; i++) { A.push(x, y, z); V.push(-f.fz * o + f.fx * l, c.highM ?? 6, f.fx * o + f.fz * l); B.push((i + rnd() * .8) / n, rnd(), rnd(), c.wideM ?? 4); }
    }
    const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.setAttribute('aAt', new THREE.InstancedBufferAttribute(new Float32Array(A), 3)); g.setAttribute('aV', new THREE.InstancedBufferAttribute(new Float32Array(V), 3)); g.setAttribute('aK', new THREE.InstancedBufferAttribute(new Float32Array(B), 4)); g.instanceCount = A.length / 3;
    this.U = { uT: { value: 0 }, uFade: { value: 700 } };
    this.mesh = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: this.U, vertexShader: /* glsl */`
      attribute vec3 aAt, aV; attribute vec4 aK; uniform float uT, uFade; varying vec2 vQ; varying float vA, vR, vL;
      void main(){ float t = fract(aK.x + uT * .42), a = aK.y * 6.283, go = 1. - pow(1. - t, 1.35), sp = aK.w * (.10 + .90 * t * t); vec3 p = aAt + vec3(aV.x, 0., aV.z) * go * (.86 + .28 * aK.z); p.y += aV.y * (4. * t * (1. - t) * (.86 + .28 * aK.y)) - 5.5 * t * t * t; p += vec3(cos(a), .55 * sin(a * 3.), sin(a)) * sp * aK.z * .6; p += vec3(1.1, .3, .7) * t * t * 2.;
        float s = mix(.30, aK.w * .62, t) * (.7 + .6 * aK.y); vec4 v = viewMatrix * vec4(p, 1.); v.xy += position.xy * s; vQ = position.xy; vR = aK.y * 19. + aK.x * 7.; vL = position.y; vA = smoothstep(0., .03, t) * (1. - smoothstep(.55, 1., t)) * mix(1., .62, t) * smoothstep(uFade, uFade * .75, -v.z); gl_Position = projectionMatrix * v; }`, fragmentShader: /* glsl */`
      varying vec2 vQ; varying float vA, vR, vL;
      float bl(vec2 p){ return sin(p.x * 3.3 + vR) * sin(p.y * 2.9 - vR * 1.3) * .5 + sin(p.x * 7.1 - vR * 2.) * sin(p.y * 6.3 + vR) * .32 + sin(p.x * 15. + vR) * sin(p.y * 13. - vR) * .16; }
      void main(){ float d = length(vQ) + bl(vQ) * .30, a = smoothstep(1., .25, d) * vA; if (a < .004) discard; vec3 c = mix(vec3(.62, .72, .86), vec3(1.02, 1.03, 1.05), clamp(vL * .42 + .60 + .18 * bl(vQ * 1.6), 0., 1.)); gl_FragColor = vec4(c * 2.3, a);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }` })); this.mesh.name = 'Thrown snow'; this.mesh.frustumCulled = false; this.mesh.renderOrder = 6; this.mesh.visible = false; this.group.add(this.mesh);
  }
  tick(dt, camera) { if (!this.mesh) return; this.t += dt; const p = camera?.position; this.mesh.visible = !p || this.at.some(([x, , z]) => (x - p.x) ** 2 + (z - p.z) ** 2 < 700 ** 2); this.U.uT.value = this.t % 1000; }
  dispose() { this.mesh?.geometry.dispose(); this.mesh?.material.dispose(); this.group.removeFromParent(); }
}
