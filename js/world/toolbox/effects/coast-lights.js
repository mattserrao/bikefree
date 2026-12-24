// The lights of a coast that come on as evening falls: windows, lamps, boats, each a small warm point that is never lost with distance. [amalfi treatment, 24 Dec 2026]
//
//   scene "coastLights": { "fromM", "fullM": the ride's metres between which they come on, one after the other, "points": [[lat, lon, metres over the ground, or over the sea where that lies higher], …], "colors": ["#ffc27a", …], "sizeM": .55, "k": brightness, 1 }
//   const L = new CoastLights(parent, cfg, { toLocal, heightAt, metre })      L.tick(dt, eye) · L.dispose()
// One draw for all. Off unless a scene asks.
import * as THREE from '../../../../vendor/three.js';

/** how bright light i of n is when the ride is at metre s: each has its own moment to come on        pure */
export const litAt = (s, i, { fromM, fullM }) => { const q = Math.abs(Math.sin(i * 91.7 + 1.3) * 437.5) % 1, k = (s - fromM) / Math.max(1, fullM - fromM); return Math.max(0, Math.min(1, (k - q * .85) / .15)); };

export class CoastLights {
  constructor(parent, cfg, { toLocal, heightAt, metre }) {
    this.c = { sizeM: .55, k: 1, colors: ['#ffc27a', '#ffb060', '#ffd9a0', '#fff0cf'], fromM: 0, fullM: 1, ...cfg }; this.metre = metre; const P = this.c.points || [], pos = [], col = [], id = [], C = new THREE.Color();
    P.forEach(([la, lo, up], i) => { const q = toLocal(la, lo); pos.push(q.x, Math.max(0, heightAt(q.x, q.z)) + up, q.z); C.set(this.c.colors[i % this.c.colors.length]); col.push(C.r, C.g, C.b); id.push(Math.abs(Math.sin(i * 91.7 + 1.3) * 437.5) % 1); });
    const g = this.g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('aC', new THREE.Float32BufferAttribute(col, 3)); g.setAttribute('aI', new THREE.Float32BufferAttribute(id, 1));
    this.m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uK: { value: 0 }, uS: { value: this.c.sizeM }, uB: { value: this.c.k }, uH: { value: 900 } }, vertexShader: '#include <common>\n#include <logdepthbuf_pars_vertex>\nattribute vec3 aC; attribute float aI; uniform float uK, uS, uH; varying vec3 vC; varying float vA; void main(){ vec4 v = viewMatrix * vec4(position, 1.); gl_Position = projectionMatrix * v; float px = uS * uH / max(1., -v.z); gl_PointSize = clamp(px * 5., 4.2, 20.); vC = aC; vA = clamp((uK - aI * .85) / .15, 0., 1.) * clamp(.35 + px, .35, 1.) * smoothstep(30., 110., -v.z);\n#include <logdepthbuf_vertex>\n}',
      fragmentShader: '#include <common>\n#include <logdepthbuf_pars_fragment>\nuniform float uB; varying vec3 vC; varying float vA; void main(){\n#include <logdepthbuf_fragment>\nfloat r = length(gl_PointCoord - .5) * 2.; float a = (1. - smoothstep(.10, .34, r)) + .20 * (1. - smoothstep(.0, 1., r)); a *= vA; if (a < .006) discard; gl_FragColor = vec4(vC * uB * 1.6, a);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' });
    this.p = new THREE.Points(g, this.m); this.p.name = 'Coast lights'; this.p.visible = false; g.computeBoundingSphere(); parent.add(this.p);
  }
  tick(dt, camera) { const c = camera?.position || camera; if (!c) return; const s = this.metre?.(c); if (s == null) return; const k = Math.max(0, Math.min(1, (s - this.c.fromM) / Math.max(1, this.c.fullM - this.c.fromM))); this.m.uniforms.uK.value = k; this.p.visible = k > 0; if (camera?.projectionMatrix && globalThis.innerHeight) this.m.uniforms.uH.value = globalThis.innerHeight * camera.projectionMatrix.elements[5] / 2; }
  dispose() { this.g.dispose(); this.m.dispose(); this.p.removeFromParent(); }
}
