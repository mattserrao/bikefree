// Fireflies over a field or a shore after dark: small lights that drift, swell and fade, each in its own time. One draw. (Fireflies that rise in a wood as the rider comes: fireflies.js.) [kyoto treatment, 26 Dec 2026]
//
//   scene "fieldFireflies": { "zones": [{ "fromM", "toM", "side": "left" | "right", "lat": [nearest m, farthest m], "per100": to 100 m of road, "upM": [lowest, highest] over the ground }], "color": "#hex", "size": m across, "seed" }
//   const F = new FieldFireflies(parent, cfg, { frameAt, heightAt, low })      F.count · F.dispose()      (it keeps its own time while it is drawn)
//   planFieldFireflies(cfg, frameAt, low)      where each has its place [{ x, z, up, p }]        pure
import * as THREE from '../../../../vendor/three.js';

const h01 = (a, b = 0) => { const s = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return s - Math.floor(s); };
export function planFieldFireflies(cfg, frameAt, low = false) {
  const out = [], seed = cfg.seed || 1;
  (cfg.zones || []).forEach((z, j) => {
    const [a, b] = z.lat || [7, 40], [u0, u1] = z.upM || [.5, 2.6], sd = z.side === 'left' ? -1 : 1, n = Math.round((z.toM - z.fromM) / 100 * (z.per100 || 60) * (low ? .5 : 1));
    for (let i = 0; i < n; i++) { const f = frameAt(z.fromM + (z.toM - z.fromM) * (i + h01(i + seed, j + 1.7)) / n), l = sd * (a + (b - a) * h01(i * 1.7 + seed, j + 5.1) ** 1.4); out.push({ x: f.x - f.fz * l, z: f.z + f.fx * l, up: u0 + (u1 - u0) * h01(i * 2.3 + seed, j + 2.9) ** 1.5, p: h01(i * 5.3 + seed, j) * 100 }); }
  });
  return out;
}

export class FieldFireflies {
  constructor(parent, cfg, { frameAt, heightAt = () => 0, low = false }) {
    const list = planFieldFireflies(cfg, frameAt, low), at = new Float32Array(list.length * 3), p = new Float32Array(list.length), g = new THREE.BufferGeometry(); this.count = list.length;
    list.forEach((q, i) => { at.set([q.x, heightAt(q.x, q.z) + q.up, q.z], i * 3); p[i] = q.p; }); g.setAttribute('position', new THREE.BufferAttribute(at, 3)); g.setAttribute('aP', new THREE.BufferAttribute(p, 1));
    this.u = { uT: { value: 0 }, uC: { value: new THREE.Color(cfg.color || '#d8ff7a') }, uS: { value: cfg.size || .16 }, uH: { value: 540 } };
    this.material = new THREE.ShaderMaterial({ uniforms: this.u, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
      vertexShader: `#include <common>\n#include <logdepthbuf_pars_vertex>\nattribute float aP; uniform float uT, uS, uH; varying float vB;
        void main() { float t = uT * (.5 + .3 * fract(aP * 7.3)) + aP; vec3 w = position + vec3(sin(t * .9) + .5 * sin(t * 2.3), .35 * sin(t * 1.3), cos(t * .7) + .5 * cos(t * 1.9)) * .8; float b = .5 + .5 * sin(uT * (1.1 + .7 * fract(aP * 3.1)) + aP * 6.3); vB = b * b * b;
          vec4 v = viewMatrix * vec4(w, 1.); gl_Position = projectionMatrix * v;\n#include <logdepthbuf_vertex>\n gl_PointSize = clamp(uS * 3.2 * uH * projectionMatrix[1][1] * .5 / max(.5, -v.z), 2.6, 26.) * (.55 + .45 * vB); }`,
      fragmentShader: `#include <common>\n#include <logdepthbuf_pars_fragment>\nuniform vec3 uC; varying float vB;
        void main() {\n#include <logdepthbuf_fragment>\nfloat d = length(gl_PointCoord - .5) * 2.; float k = smoothstep(1., 0., d); k = .35 * k * k + smoothstep(.42, .12, d); if (k * vB < .02) discard; gl_FragColor = vec4(mix(uC, vec3(1., 1., .82), smoothstep(.4, .0, d) * .6) * k * vB * 1.5, 1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}` });
    this.mesh = new THREE.Points(g, this.material); this.mesh.name = 'Field fireflies'; this.mesh.renderOrder = 6; this.mesh.userData.bake = false; g.computeBoundingSphere(); const size = new THREE.Vector2();
    this.mesh.onBeforeRender = (r) => { this.u.uT.value = performance.now() / 1000 % 3600; this.u.uH.value = (r.getRenderTarget()?.height) || r.getDrawingBufferSize(size).y; }; parent.add(this.mesh);
  }
  dispose() { this.mesh.geometry.dispose(); this.material.dispose(); this.mesh.removeFromParent(); }
}
