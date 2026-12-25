// Rings of coloured light round a dome or a tower, one over the other, their colours climbing: calm for most of the ride, a show where the scene asks for one. [kigali treatment, 25 Dec 2026]
//
//   scene "ringLights": [{ "at": [lat, lon], "y": the foot of the lowest ring (m above the sea), "profile": [[half width m, height m], …] from foot to top, "rings": 24, "bandM": how high a band is, .8, "colors": ["#rrggbb", …], "show": [[the ride's metre, 0 calm – 1 the whole show], …], "k": brightness, 1 }]
//   const R = new RingLights(parent, list, { toLocal, metre })      R.tick(dt, camera) · R.dispose()
// One draw a dome. A band is never thinner than a pixel or two, so the dome reads from kilometres away. Off unless a scene asks.
import * as THREE from '../../../../vendor/three.js';
import { share } from './hill-homes.js';

/** half width and slope of a profile [[r, h], …] at height h        pure */
export function onProfile(P, h) { let i = 1; while (i < P.length - 1 && P[i][1] < h) i++; const [r0, h0] = P[i - 1], [r1, h1] = P[i], k = (h - h0) / Math.max(1e-6, h1 - h0), l = Math.hypot(r1 - r0, h1 - h0) || 1; return { r: r0 + (r1 - r0) * k, dr: (r1 - r0) / l, dh: (h1 - h0) / l }; }

export class RingLights {
  constructor(parent, list, { toLocal, metre }) {
    this.metre = metre; this.t = 0; this.sets = [];
    for (const c of list || []) {
      const o = { rings: 24, bandM: .8, k: 1, colors: ['#1f7fe0', '#ffd23a', '#2fb36a'], show: [[0, 0]], ...c }, p = toLocal(...o.at), top = o.profile.at(-1)[1], P = [], T = [], U = [], I = [], S = 96;
      for (let i = 0; i < o.rings; i++) { const h = top * ((i + .5) / o.rings) ** 1.06, q = onProfile(o.profile, h); if (q.r < 1) continue; const base = P.length / 3; for (let j = 0; j <= S; j++) { const a = j / S * Math.PI * 2; for (const e of [-1, 1]) { P.push(Math.cos(a) * (q.r + .9), h, Math.sin(a) * (q.r + .9)); T.push(Math.cos(a) * q.dr * e, q.dh * e, Math.sin(a) * q.dr * e); U.push(i / o.rings, j / S); } if (j < S) { const k = base + j * 2; I.push(k, k + 1, k + 2, k + 2, k + 1, k + 3); } } }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('aT', new THREE.Float32BufferAttribute(T, 3)); g.setAttribute('aU', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); g.computeBoundingSphere();
      const n = o.colors.length, m = new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { uT: { value: 0 }, uShow: { value: 0 }, uB: { value: o.k }, uW: { value: o.bandM / 2 }, uC: { value: o.colors.map((q) => new THREE.Color(q)) } },
        vertexShader: '#include <common>\n#include <logdepthbuf_pars_vertex>\nattribute vec3 aT; attribute vec2 aU; uniform float uW; varying vec2 vU; void main(){ vU = aU; vec4 w = modelMatrix * vec4(position, 1.); w.xyz += aT * max(uW, distance(w.xyz, cameraPosition) * .00062); gl_Position = projectionMatrix * viewMatrix * w;\n#include <logdepthbuf_vertex>\n}',
        fragmentShader: `#include <common>\n#include <logdepthbuf_pars_fragment>\nuniform float uT, uShow, uB; uniform vec3 uC[${n}]; varying vec2 vU; vec3 pick(float x){ x = fract(x) * ${n}.; vec3 c = uC[0]; for (int i = 0; i < ${n}; i++) { float d = abs(x - float(i)); d = min(d, ${n}. - d); c = mix(c, uC[i], smoothstep(.62, .38, d)); } return c; } void main(){\n#include <logdepthbuf_fragment>\nfloat calm = vU.x * .9 - uT * .016, run = vU.x * 1.5 + vU.y * 2. - uT * .22, k = .78 + .22 * sin(vU.x * 9. - uT * .5); float beat = .55 + .75 * pow(.5 + .5 * sin(vU.x * 18.85 - uT * 3.4 + vU.y * 12.566), 2.); vec3 c = mix(pick(calm) * k, pick(run) * beat, uShow); gl_FragColor = vec4(c * uB * (1.5 + .9 * uShow), 1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}` });
      const mesh = new THREE.Mesh(g, m); mesh.name = 'Rings of light'; mesh.position.set(p.x, o.y, p.z); mesh.userData.bake = false; parent.add(mesh); this.sets.push({ o, m, mesh, g });
    }
  }
  tick(dt, camera) { this.t += dt; const c = camera?.position || camera, s = c ? this.metre?.(c) : null; for (const q of this.sets) { q.m.uniforms.uT.value = this.t; if (s != null) q.m.uniforms.uShow.value += (share(q.o.show, s) - q.m.uniforms.uShow.value) * (this.set ? Math.min(1, dt * .8) : 1); } if (s != null) this.set = true; }
  dispose() { for (const q of this.sets) { q.g.dispose(); q.m.dispose(); q.mesh.removeFromParent(); } }
}
