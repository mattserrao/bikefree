// Paper lanterns set afloat: hundreds of small lights drifting on a lake beside the road, each with its reflection. One draw. [hanoi treatment, 23 Dec 2026]
//
//   scene "waterLanterns": { "zones": [{ "fromM", "toM", "side": "left" | "right", "lat": [nearest m, farthest m], "per100": lanterns to 100 m of road, "y"? }], "y": the water's height (else the land's there), "size": m across, "colors": ["#hex", …], "seed" }
//   const L = new WaterLanterns(parent, cfg, { frameAt, heightAt, low })      L.count · L.dispose()      (it keeps its own time while it is drawn)
//   planLanterns(cfg, frameAt, low)      where each floats [{ x, z, k, c, p, y }]        pure
import * as THREE from '../../../../vendor/three.js';

const h01 = (a, b = 0) => { const s = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return s - Math.floor(s); };
const COLORS = ['#ff8a3a', '#ffb347', '#ff6a4a', '#ffd070', '#ff9ab0'];

export function planLanterns(cfg, frameAt, low = false) {
  const out = [], seed = cfg.seed || 1;
  (cfg.zones || []).forEach((z, j) => {
    const [a, b] = z.lat || [12, 70], sd = z.side === 'left' ? -1 : 1, n = Math.round((z.toM - z.fromM) / 100 * (z.per100 || 20) * (low ? .5 : 1));
    for (let i = 0; i < n; i++) {
      const r = h01(i + seed, j + 1.7), q = h01(i * 1.7 + seed, j + 5.1), s = z.fromM + (z.toM - z.fromM) * (i + r) / n, l = sd * (a + (b - a) * q ** 1.7), f = frameAt(s);      // (more of them near the shore)
      out.push({ x: f.x - f.fz * l, z: f.z + f.fx * l, k: .8 + .5 * h01(i, seed + j), c: Math.floor(h01(i * 3.1, seed) * 997), p: h01(i * 5.3, j) * 6.283, y: z.y ?? cfg.y });
    }
  });
  return out;
}

/** a small open box of paper on a wooden float, and the same upside down for its reflection (aR 1) */
function shape() {
  const P = [], R = [], I = [], add = (p, r) => { const o = P.length / 3; for (const q of p) { P.push(...q); R.push(r); } I.push(o, o + 1, o + 2, o, o + 2, o + 3); };
  for (const r of [0, 1]) for (let i = 0; i < 4; i++) { const a = i * Math.PI / 2 + Math.PI / 4, b = a + Math.PI / 2, y0 = r ? 0 : .02, y1 = r ? -2.4 : .62, w = .5, v = r ? .34 : .40; add([[Math.cos(a) * w, y0, Math.sin(a) * w], [Math.cos(b) * w, y0, Math.sin(b) * w], [Math.cos(b) * v, y1, Math.sin(b) * v], [Math.cos(a) * v, y1, Math.sin(a) * v]], r); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('aR', new THREE.Float32BufferAttribute(R, 1)); g.setIndex(I); return g;
}

export class WaterLanterns {
  constructor(parent, cfg, { frameAt, heightAt = () => 0, low = false }) {
    const list = planLanterns(cfg, frameAt, low), size = cfg.size || .8, cols = (cfg.colors || COLORS).map((c) => new THREE.Color(c)), g = shape(), col = new Float32Array(list.length * 4), m = new THREE.Matrix4(); this.count = list.length;
    this.u = { uT: { value: 0 } };
    this.material = new THREE.ShaderMaterial({ uniforms: this.u, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
      vertexShader: `#include <common>\n#include <logdepthbuf_pars_vertex>\nattribute float aR; attribute vec4 aC; uniform float uT; varying vec3 vC; varying vec2 vQ;
        void main() { vec3 p = position; float t = uT * .5 + aC.w; vec4 w = modelMatrix * instanceMatrix * vec4(0., 0., 0., 1.); float k = length(instanceMatrix[0].xyz); w.xz += vec2(sin(t * .31), cos(t * .23)) * 1.6; w.y += .035 * sin(t * 2.1);
          float d = distance(w.xyz, cameraPosition), far = 1. + smoothstep(60., 420., d) * 1.7; if (aR > .5) p.x += .10 * sin(p.y * 5. + uT * 1.7 + aC.w * 3.); w.xyz += p * k * far; vC = aC.rgb; vQ = vec2(p.y, aR);
          gl_Position = projectionMatrix * viewMatrix * w;\n#include <logdepthbuf_vertex>\n}`,
      fragmentShader: `#include <common>\n#include <logdepthbuf_pars_fragment>\nvarying vec3 vC; varying vec2 vQ;
        void main() {\n#include <logdepthbuf_fragment>\nfloat k = vQ.y > .5 ? .30 * exp(vQ.x * 1.5) : .55 + .75 * exp(-vQ.x * 3.2); vec3 c = mix(vC, vec3(1., .86, .55), vQ.y > .5 ? 0. : .5 * exp(-vQ.x * 4.5)); gl_FragColor = vec4(c * k, 1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}` });
    this.mesh = new THREE.InstancedMesh(g, this.material, list.length); this.mesh.name = 'Floating lanterns'; this.mesh.renderOrder = 6; this.mesh.frustumCulled = false; this.mesh.castShadow = this.mesh.receiveShadow = false;
    list.forEach((q, i) => { const y = q.y ?? heightAt(q.x, q.z), k = size * q.k; m.makeRotationY(q.p).scale(new THREE.Vector3(k, k, k)).setPosition(q.x, y + .03, q.z); this.mesh.setMatrixAt(i, m); cols[q.c % cols.length].toArray(col, i * 4); col[i * 4 + 3] = q.p; });
    g.setAttribute('aC', new THREE.InstancedBufferAttribute(col, 4)); this.mesh.onBeforeRender = () => { this.u.uT.value = performance.now() / 1000 % 3600; }; parent.add(this.mesh);
  }
  dispose() { this.mesh.geometry.dispose(); this.material.dispose(); this.mesh.dispose(); this.mesh.removeFromParent(); }
}
