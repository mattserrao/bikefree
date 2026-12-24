// A pod of orcas that keeps a rider company along a shore: tall fins, black backs that roll up and under, breath that hangs in the air. [lofoten treatment, 24 Dec 2026]
//
//   scene "seaPods": [{ "fromM", "toM": where they swim, "side", "lat": m from the road's middle, 60, "count": 4, "leadM": how far ahead of the rider they keep, 34, "scale": 1.35 (a little over life reads better from the bike), "breath": how bright their breath is, .3, "waterM": the water's height, .05 }]
//   const P = new SeaPods(parent, list, { frameAt, low })      P.tick(dt, camera) · P.dispose()
// One draw for the animals, one for their breath, none while the rider is elsewhere. They never leave their stretch.
import * as THREE from '../../../../vendor/three.js';

/** where one of them is in its breath: t seconds into a cycle of T → { y (m over its cruising depth), pitch, blow 0–1 }        pure */
export function surfacing(t, T = 7.5) { const u = ((t % T) + T) % T, up = 3.4; if (u > up) return { y: 0, pitch: 0, blow: Math.max(0, 1 - (u - up) / 1.2) * .25 }; const k = u / up; return { y: Math.sin(Math.PI * k), pitch: .42 * Math.cos(Math.PI * k), blow: k < .12 ? 0 : Math.sin(Math.PI * Math.min(1, (k - .12) / .88)) }; }

/** nose to +z, 6.4 m long        pure geometry */
export function orcaGeometry() {
  const P = [], C = [], I = [], black = [.016, .020, .028], white = [.78, .82, .86], grey = [.30, .34, .40], ring = 14, prof = [[3.2, .05, 0], [2.95, .34, -.02], [2.4, .60, 0], [1.6, .80, .03], [.5, .90, .04], [-.6, .80, .06], [-1.5, .55, .09], [-2.3, .28, .12], [-2.9, .11, .13]];
  prof.forEach(([z, r, y], j) => { for (let i = 0; i <= ring; i++) { const a = i / ring * Math.PI * 2, x = Math.cos(a) * r * .86, v = Math.sin(a) * r; P.push(x, y + v, z); const belly = v < -r * .52 && z > -2, eye = Math.abs(v - r * .32) < r * .16 && z > 1.4 && z < 2.6 && Math.abs(x) > r * .5, saddle = z < -.4 && z > -1.7 && v > r * .35 && v < r * .92; C.push(...(belly || eye ? white : saddle ? grey : black)); } if (j) for (let i = 0; i < ring; i++) { const a = (j - 1) * (ring + 1) + i, b = a + ring + 1; I.push(a, a + 1, b, a + 1, b + 1, b); } });
  const fin = (pts, col) => { const o = P.length / 3; for (const p of pts) { P.push(...p); C.push(...col); } for (let k = 1; k < pts.length - 1; k++) I.push(o, o + k, o + k + 1, o, o + k + 1, o + k); };
  fin([[0, .84, .75], [0, 1.45, .42], [0, 2.05, .02], [0, 2.42, -.36], [0, 2.30, -.42], [0, 1.6, -.36], [0, .84, -.55]], black);
  for (const s of [-1, 1]) { fin([[0, .12, -2.6], [s * .55, .15, -2.95], [s * 1.05, .18, -3.45], [s * .45, .15, -3.28], [0, .13, -3.15]], black); fin([[s * .55, -.35, 1.7], [s * 1.25, -.7, 1.25], [s * 1.35, -.8, .85], [s * .6, -.45, .9]], black); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I); g.computeVertexNormals(); return g;
}

export class SeaPods {
  constructor(parent, list, { frameAt, low = false, where = null }) {
    this.group = new THREE.Group(); this.group.name = 'Orcas'; parent.add(this.group); this.frameAt = frameAt; this.t = 0; this.where = where; this.s = 0; this.pods = (list || []).map((c) => ({ side: 'right', lat: 60, count: 4, leadM: 34, scale: 1.35, breath: .3, waterM: .05, ...c, at: null })); this.n = this.pods.reduce((a, p) => a + p.count, 0); if (!this.n) return;
    this.body = new THREE.InstancedMesh(orcaGeometry(), new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .38, side: THREE.DoubleSide }), this.n); this.body.name = 'Orca backs'; this.body.frustumCulled = false; this.body.castShadow = false; this.group.add(this.body);
    const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, 1, 2, 0, -1, 2, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); this.puff = new THREE.InstancedBufferAttribute(new Float32Array(this.n * 4), 4); this.puff.setUsage(THREE.DynamicDrawUsage); g.setAttribute('aP', this.puff); g.instanceCount = this.n;
    this.breath = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uK: { value: this.pods[0].breath }, uS: { value: this.pods[0].scale / 1.35 } }, vertexShader: `#include <common>\n#include <logdepthbuf_pars_vertex>\nattribute vec4 aP; uniform float uS; varying vec2 vQ; varying float vA; void main(){ float k = aP.w; vQ = vec2(position.x, position.y - 1.); vA = k; vec4 v = viewMatrix * vec4(aP.xyz, 1.); v.xy += position.xy * vec2(.55 + 1.0 * (1. - k), 1.1 + 1.1 * k) * uS; gl_Position = projectionMatrix * v;\n#include <logdepthbuf_vertex>\n}`, fragmentShader: `#include <common>\n#include <logdepthbuf_pars_fragment>\nuniform float uK; varying vec2 vQ; varying float vA; void main(){\n#include <logdepthbuf_fragment>\nfloat w = .35 + .5 * (vQ.y * .5 + .5), d = length(vec2(vQ.x / w, vQ.y)), a = pow(smoothstep(1., 0., d), 1.6) * vA * .62; if (a < .004) discard; gl_FragColor = vec4(vec3(.80, .90, 1.) * uK, a);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}` })); this.breath.name = 'Orca breath'; this.breath.frustumCulled = false; this.breath.renderOrder = 6; this.group.add(this.breath); this.group.visible = false; void low;
  }
  tick(dt, camera) {
    if (!this.n) return; this.t += dt; const c = camera?.position, s = this.s = (c && this.where ? this.where(c) : null) ?? this.s; const near = this.pods.some((p) => s > p.fromM - 500 && s < p.toM + 200); this.group.visible = near; if (!near) return; const M = new THREE.Matrix4(), E = new THREE.Euler(0, 0, 0, 'YXZ'), Q = new THREE.Quaternion(), S = new THREE.Vector3(), V = new THREE.Vector3(); let i = 0;
    for (const p of this.pods) {
      const want = Math.max(p.fromM, Math.min(p.toM, s + p.leadM)); if (p.at == null || Math.abs(want - p.at) > 260) p.at = want; else p.at += Math.max(-1, Math.min(12 * dt, (want - p.at) * Math.min(1, dt * .6))); const sg = p.side === 'left' ? -1 : 1;
      for (let k = 0; k < p.count; k++, i++) { const f = this.frameAt(p.at + 7 * Math.sin(k * 2.4) + k * 5.5 - p.count * 2.7), lat = (p.lat + 9 * Math.sin(k * 4.1 + 1)) * sg, big = k === 0 ? 1 : .72 + .16 * ((k * .618) % 1), a = surfacing(this.t + k * 1.9), size = p.scale * big; V.set(f.x - f.fz * lat, p.waterM - 2.2 * size + a.y * 2.15 * size, f.z + f.fx * lat); E.set(-a.pitch, Math.atan2(f.fx, f.fz) + .08 * Math.sin(k * 3 + this.t * .1), 0); this.body.setMatrixAt(i, M.compose(V, Q.setFromEuler(E), S.setScalar(size))); this.puff.setXYZW(i, V.x + f.fx * 1.7 * size, p.waterM + .35 * size, V.z + f.fz * 1.7 * size, a.blow); }
    }
    this.body.instanceMatrix.needsUpdate = true; this.puff.needsUpdate = true;
  }
  dispose() { if (this.n) for (const m of [this.body, this.breath]) { m.geometry.dispose(); m.material.dispose(); } this.group.removeFromParent(); }
}
