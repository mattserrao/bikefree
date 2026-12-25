// The water of a city's fountains, moving: jets that rise from a ring or a point and fall in a bow, breaking into drops, white by day and lit from below in the evening. [madrid treatment, 24 Dec 2026]
//
//   scene "fountainJets": [{ "lat", "lon", "yM" (the basin's water, m above the sea), "rings": [{ "n": 24, "r": 12 (where they rise, m from the middle), "to": 5 (where they fall), "high": 4, "thick": .16, "turn": 0 (degrees) }],
//                            "color": "#ffd9a0" (their light), "show": { "fromM", "toM", "high": 2.2 } (between these metres of the ride they rise so many times as high, in waves round the ring) }]
//
// "r" and "to" alike: a jet straight up. One draw for all of them: a ribbon a jet, turned to the camera, its shape worked out on the graphics card.
//   const J = new FountainJets(parent, list, { toLocal, where: (camera) => metres along the ride | null, dusk: { value } | null, low })      J.tick(dt, camera) · J.dispose()
import * as THREE from '../../../../vendor/three.js';
import { HASH_GLSL } from '../materials/glsl-noise.js';

/** every jet: [x, y, z, angle, where it falls (m further out), how high, how thick, phase 0–1, which fountain]        pure */
export function planJets(list, toLocal, low = false) {
  const out = []; list.forEach((q, f) => { const o = toLocal(q.lat, q.lon); for (const g of q.rings || []) { const n = Math.max(1, Math.round((g.n || 1) * (low && g.n > 8 ? .6 : 1))); for (let i = 0; i < n; i++) { const a = (i / n + (g.turn || 0) / 360) * Math.PI * 2; out.push([o.x + Math.cos(a) * (g.r || 0), q.yM + (g.up || 0), o.z + Math.sin(a) * (g.r || 0), a, (g.to ?? g.r ?? 0) - (g.r || 0), g.high || 3, (g.thick || .16) * (low && g.n > 8 ? 1.4 : 1), i / n, f]); } } }); return out;
}
const N = 14;
export class FountainJets {
  constructor(parent, list, { toLocal, where = null, dusk = null, low = false }) {
    this.list = list; this.where = where; const J = planJets(list, toLocal, low), g = new THREE.InstancedBufferGeometry(); g.instanceCount = J.length; const p = [], I = []; for (let i = 0; i <= N; i++) p.push(i / N, -1, 0, i / N, 1, 0); for (let i = 0; i < N; i++) I.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setIndex(I);
    const A = new Float32Array(J.length * 4), B = new Float32Array(J.length * 4), C = new Float32Array(J.length * 4), col = new THREE.Color(), box = new THREE.Box3(), v = new THREE.Vector3(); J.forEach((q, i) => { A.set([q[0], q[1], q[2], q[3]], i * 4); B.set([q[4], q[5], q[6], q[7]], i * 4); col.set(list[q[8]].color || '#ffd9a0'); C.set([col.r, col.g, col.b, Math.min(3, q[8])], i * 4); box.expandByPoint(v.set(q[0], q[1], q[2])); }); g.setAttribute('aA', new THREE.InstancedBufferAttribute(A, 4)); g.setAttribute('aB', new THREE.InstancedBufferAttribute(B, 4)); g.setAttribute('aC', new THREE.InstancedBufferAttribute(C, 4));
    box.expandByScalar(24); g.boundingSphere = box.getBoundingSphere(new THREE.Sphere()); this.k = [0, 0, 0, 0]; this.u = { uT: { value: 0 }, uShow: { value: new THREE.Vector4() }, uHigh: { value: new THREE.Vector4(...[0, 1, 2, 3].map((i) => list[i]?.show?.high ?? 1)) }, uDusk: dusk || { value: 0 } };
    this.material = new THREE.ShaderMaterial({ uniforms: this.u, transparent: true, depthWrite: false, side: THREE.DoubleSide,
      vertexShader: `#include <common>
        #include <logdepthbuf_pars_vertex>
        attribute vec4 aA, aB, aC; uniform float uT; uniform vec4 uShow, uHigh; varying vec2 vQ; varying vec3 vC; varying float vF, vH;
        vec3 at(float t, float high, float len) { float wob = sin(uT * 1.7 + aB.w * 40. + t * 5.) * .05 * t; return vec3(aA.x + cos(aA.w) * len * t - sin(aA.w) * wob, aA.y + 4. * high * t * (1. - t), aA.z + sin(aA.w) * len * t + cos(aA.w) * wob); }
        void main() { int f = int(aC.w + .5); float s = f == 0 ? uShow.x : f == 1 ? uShow.y : f == 2 ? uShow.z : uShow.w, H = f == 0 ? uHigh.x : f == 1 ? uHigh.y : f == 2 ? uHigh.z : uHigh.w;
          float wave = .72 + .28 * sin(uT * 1.9 - aB.w * 12.566), high = aB.y * (1. + s * (H * wave - 1.)) * (.95 + .05 * sin(uT * 2.3 + aB.w * 31.)), t = position.x; vec3 p = at(t, high, aB.x), q = at(min(1., t + .03), high, aB.x) - at(max(0., t - .03), high, aB.x), w = normalize(cross(normalize(q + vec3(1e-4)), normalize(cameraPosition - p)) + vec3(1e-5));
          float d = distance(p, cameraPosition), wide = aB.z * (.35 + 1.25 * smoothstep(.12, .95, t)) + d * .0009; p += w * position.y * wide; vQ = vec2(t * (2. + high * .9), position.y); vF = smoothstep(0., .04, t) * (1. - .75 * smoothstep(.62, 1., t)); vH = t; vC = aC.rgb; gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.);
          #include <logdepthbuf_vertex>
        }`,
      fragmentShader: `#include <common>
        #include <logdepthbuf_pars_fragment>
        ${HASH_GLSL}
        uniform float uT, uDusk; varying vec2 vQ; varying vec3 vC; varying float vF, vH;
        void main() {
          #include <logdepthbuf_fragment>
          float e = 1. - vQ.y * vQ.y, n = vn2(vec2(vQ.x * 5. - uT * 7., vQ.y * 2.2 + vQ.x)), m = vn2(vec2(vQ.x * 13. - uT * 15., vQ.y * 4.)), brk = mix(1., smoothstep(.34, .62, n * .6 + m * .4), smoothstep(.25, .8, vH)); float a = e * vF * brk; if (a < .02) discard;
          float k = clamp((uDusk - .15) / .85, 0., 1.); vec3 day = vec3(.86, .92, .97) * (.62 + .4 * n), night = vC * (1.55 - .7 * vH) * (.7 + .6 * n); gl_FragColor = vec4(mix(day * (1. - .55 * k), night, smoothstep(.1, .75, k)), a * .82);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }` });
    this.mesh = new THREE.Mesh(g, this.material); this.mesh.name = 'Fountain jets'; this.mesh.castShadow = this.mesh.receiveShadow = false; this.mesh.renderOrder = 4; this.mesh.userData.bake = false; parent.add(this.mesh);
  }
  tick(dt, camera) {
    dt = Math.min(.1, dt || 0); this.u.uT.value = (this.u.uT.value + dt) % 900; if (!this.where || !camera) return; const s = this.where(camera.position || camera); if (s == null) return;
    this.list.forEach((q, i) => { if (i > 3 || !q.show) return; const { fromM: a, toM: b } = q.show, on = a < b ? s >= a && s <= b : s >= a || s <= b; this.k[i] += ((on ? 1 : 0) - this.k[i]) * (1 - Math.exp(-dt / .8)); }); this.u.uShow.value.set(...this.k);
  }
  dispose() { this.mesh.removeFromParent(); this.mesh.geometry.dispose(); this.material.dispose(); }
}
