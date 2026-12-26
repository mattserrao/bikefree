// Fireflies in the dusk of a wood: a few low over the ferns at first, then hundreds that rise between the trunks as the rider comes, each with its own slow blink. [giants treatment, 25 Dec 2026]
//
//   scene "fireflies": { "zones": [{ "fromM", "toM", "perM": how many a metre of road, 3, "k": 1, "rise": metres they climb as one rides up, 7, "near": 3.4 and "far": 26 from the road's middle, "swarm": 0–1 how many of them wait low and go up together, .6 }], "colors", "sizeM": .10, "seed" }
//   const F = new Fireflies(parent, cfg, { frameAt, heightAt, metre, low })      F.tick(dt, camera) · F.dispose()        planFireflies(cfg, frameAt, heightAt, low) pure
// One draw; where each is follows in the shader from the time and from how far off the rider still is. Drawn only near a zone.
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';

export function planFireflies(cfg, { frameAt, heightAt, low = false }) {
  const R = randomSequence(cfg.seed || 77), P = [], A = [], B = [];
  for (const z of cfg.zones || []) { const n = Math.round((z.toM - z.fromM) * (z.perM ?? 3) * (low ? .4 : 1)), a = z.near ?? 3.4, b = z.far ?? 26; for (let i = 0; i < n; i++) { const m = z.fromM + (z.toM - z.fromM) * (i + R()) / n, sd = R() < .5 ? -1 : 1, off = sd * (a + (b - a) * R() ** 1.5), f = frameAt(m), x = f.x - f.fz * off, y = f.z + f.fx * off; P.push(x, heightAt(x, y) + .35 + 1.7 * R() ** 2, y); A.push(R(), R(), R(), m); B.push(R() < (z.swarm ?? .6) ? (z.rise ?? 7) * (.25 + .95 * R()) : .8 * R(), (z.k ?? 1) * (.55 + .45 * R())); } }
  return { P, A, B };
}
export class Fireflies {
  constructor(parent, cfg, { frameAt, heightAt, metre, low = false }) {
    this.c = cfg; this.metre = metre; const q = planFireflies(cfg, { frameAt, heightAt, low }), g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(q.P, 3)); g.setAttribute('aA', new THREE.Float32BufferAttribute(q.A, 4)); g.setAttribute('aB', new THREE.Float32BufferAttribute(q.B, 2));
    const C = (cfg.colors || ['#e8ff7a', '#ffe27a']).map((c) => new THREE.Color(c)); this.u = { uT: { value: 0 }, uS: { value: -1e4 }, uH: { value: 900 }, uZ: { value: cfg.sizeM ?? .10 }, uC1: { value: C[0] }, uC2: { value: C[1] || C[0] } };
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: this.u,
      vertexShader: `#include <common>\n#include <logdepthbuf_pars_vertex>\nattribute vec4 aA; attribute vec2 aB; uniform float uT, uS, uH, uZ; uniform vec3 uC1, uC2; varying vec3 vC; varying float vA;
        void main(){ float ahead = aA.w - uS, up = 1. - smoothstep(6. + 26. * aA.x, 34. + 60. * aA.x, ahead), t = uT * (.35 + .4 * aA.y) + aA.x * 40.; vec3 p = position; p.y += aB.x * up + .28 * sin(t * 1.9 + aA.z * 6.); p.x += (.5 + .7 * aA.z) * sin(t + aA.y * 9.) + .9 * up * sin(t * .6 + aA.x * 20.); p.z += (.5 + .7 * aA.x) * cos(t * .83 + aA.z * 9.) + .9 * up * cos(t * .5 + aA.y * 20.);
        float b = sin(uT * (1.1 + 1.3 * aA.y) + aA.z * 43.), on = .10 + .90 * smoothstep(-.15, .75, b); vec4 v = viewMatrix * vec4(p, 1.); gl_Position = projectionMatrix * v; float px = uZ * uH / max(.6, -v.z); gl_PointSize = clamp(px * 6., 3.2, 30.); vC = mix(uC1, uC2, aA.z); vA = on * aB.y * clamp(.30 + px * .5, .30, 1.) * (1. - smoothstep(110., 170., -v.z)) * smoothstep(1.4, 4., -v.z);\n#include <logdepthbuf_vertex>\n}`,
      fragmentShader: `#include <common>\n#include <logdepthbuf_pars_fragment>\nvarying vec3 vC; varying float vA; void main(){\n#include <logdepthbuf_fragment>\nfloat r = length(gl_PointCoord - .5) * 2.; float a = ((1. - smoothstep(.08, .26, r)) * 1.0 + .26 * pow(max(0., 1. - r), 1.6)) * vA; if (a < .004) discard; gl_FragColor = vec4(mix(vC, vec3(1.), (1. - smoothstep(.02, .16, r)) * .5) * 1.7, a);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}` });
    this.p = new THREE.Points(g, m); this.p.name = 'Fireflies'; this.p.frustumCulled = false; this.p.visible = false; this.p.renderOrder = 8; this.p.raycast = () => {}; parent.add(this.p);
  }
  tick(dt, camera) {
    const c = camera?.position || camera; if (!c) return; const s = this.metre(c), on = s != null && (this.c.zones || []).some((z) => s > z.fromM - 190 && s < z.toM + 60); this.p.visible = on; if (!on) return;
    this.u.uT.value += dt; this.u.uS.value = s; if (camera?.projectionMatrix && globalThis.innerHeight) this.u.uH.value = globalThis.innerHeight * camera.projectionMatrix.elements[5] / 2;
  }
  dispose() { this.p.geometry.dispose(); this.p.material.dispose(); this.p.removeFromParent(); }
}
