// A cliff-diving contest beside the road: divers in turn leave a platform, spread out like a swallow, close up and go into the water far below with a white crown of spray. [amalfi treatment, 24 Dec 2026]
//
//   scene "cliffDivers": [{ "atM", "right": where the platform's edge is (m from the road's middle, − left), "upM": its floor over the road, 1, "headDeg": compass way they jump, "waterY": height of the water, 0,
//       "everyS": 9 from one leap to the next, "phase": 0–1, "outM": how far out they land, 6, "scale": 1, "colors": bathing colours in turn }]
//   const D = new CliffDivers(parent, list, { frameAt })      D.tick(dt, eye) · D.dispose()
// Three draws for all of them, only within 420 m of the rider. Off unless a scene asks.
import * as THREE from '../../../../vendor/three.js';

const G = 9.81, STAND = 1.9, ease = (k) => k * k * (3 - 2 * k), clamp = (v) => Math.max(0, Math.min(1, v));
/** how long a fall of h metres takes, after a spring of v m/s upwards        pure */
export const fallS = (h, v = 2.6) => (v + Math.sqrt(v * v + 2 * G * h)) / G;
/** a diver u seconds into his turn, h metres over the water: { on, out (0–1 of the way), y (over the water), tip (0 upright … π head down), arms (0 at his sides, 1 spread, 2 over his head), wet: seconds since he went in }        pure */
export function diveAt(u, h) {
  const T = fallS(h); if (u < 0) return { on: false, wet: -1 }; if (u < STAND) return { on: true, out: 0, y: h, tip: 0, arms: 2 * ease(clamp((u - .3) / .7)) - ease(clamp((u - 1.3) / .5)), wet: -1 };
  const t = u - STAND; if (t >= T) return { on: false, wet: t - T }; const k = t / T; return { on: true, out: k, y: h + 2.6 * t - G * t * t / 2, tip: Math.PI * (.46 * ease(clamp(k / .35)) + .54 * ease(clamp((k - .42) / .5))), arms: 1 + ease(clamp((k - .60) / .25)), wet: -1 };
}
/** several coloured pieces as one */
const join = (list) => { const g = new THREE.BufferGeometry(), L = list.map((q) => (q.index ? q.toNonIndexed() : q)); for (const k of ['position', 'normal', 'color']) { const a = new Float32Array(L.reduce((n, q) => n + q.attributes[k].array.length, 0)); let o = 0; for (const q of L) { a.set(q.attributes[k].array, o); o += q.attributes[k].array.length; } g.setAttribute(k, new THREE.BufferAttribute(a, 3)); } return g; };
const paint = (g, c) => { const q = new THREE.Color(c), n = g.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) a.set([q.r, q.g, q.b], i * 3); g.setAttribute('color', new THREE.BufferAttribute(a, 3)); g.deleteAttribute('uv'); return g; };
const limb = (r, l, x, y, c) => paint(new THREE.CapsuleGeometry(r, l, 3, 8).translate(x, y, 0), c);

export class CliffDivers {
  constructor(parent, list, { frameAt }) {
    this.t = 0; this.group = new THREE.Group(); this.group.name = 'Cliff divers'; parent.add(this.group); const skin = '#c98f68';
    // the body round its own middle (.95 m over the feet), upright; an arm from its shoulder down
    const body = join([limb(.155, .36, 0, .24, skin), limb(.15, .10, 0, -.06, '#ffffff'), limb(.075, .70, -.085, -.52, skin), limb(.075, .70, .085, -.52, skin), paint(new THREE.SphereGeometry(.115, 10, 8).translate(0, .70, 0), skin), paint(new THREE.SphereGeometry(.12, 10, 6, 0, 6.3, 0, 1.5).translate(0, .72, -.012), '#2b1d14')]), arm = limb(.05, .56, 0, -.30, skin);
    this.mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .6 }); this.list = list.map((c) => { const q = { right: 6, upM: 1, headDeg: 180, waterY: 0, everyS: 9, phase: 0, outM: 6, scale: 1, colors: ['#c8322b', '#1f5fa8', '#f1c232', '#1d8a5a'], ...c }, f = frameAt(q.atM), a = q.headDeg * Math.PI / 180; return { ...q, x: f.x - f.fz * q.right, z: f.z + f.fx * q.right, y: f.y + q.upM, dx: Math.sin(a), dz: -Math.cos(a) }; });
    const n = this.list.length; this.body = new THREE.InstancedMesh(body, this.mat, n); this.arms = new THREE.InstancedMesh(arm, this.mat, n * 2); for (const m of [this.body, this.arms]) { m.frustumCulled = false; m.castShadow = true; this.group.add(m); }
    // the spray: a crown of drops for each, thrown up and out and falling back, and a ring that widens on the water
    const D = 46, pos = new Float32Array(n * D * 3), ab = new Float32Array(n * D * 3); for (let i = 0; i < n; i++) for (let k = 0; k < D; k++) { const o = (i * D + k) * 3, r = Math.sin(k * 127.1 + 3) * .5 + .5; pos.set([this.list[i].x + this.list[i].dx * this.list[i].outM, this.list[i].waterY, this.list[i].z + this.list[i].dz * this.list[i].outM], o); ab.set([k * 2.39996, r, i], o); }
    const g = this.sg = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('aD', new THREE.BufferAttribute(ab, 3)); this.wet = Array.from({ length: Math.max(1, n) }, () => -1);
    this.sm = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uWet: { value: this.wet }, uC: { value: new THREE.Color('#f4f8f8') } }, vertexShader: `#include <common>\n#include <logdepthbuf_pars_vertex>\nattribute vec3 aD; uniform float uWet[${Math.max(1, n)}]; varying float vA; void main(){ float t = uWet[int(aD.z + .5)], on = step(0., t) * step(t, 2.4); float up = 3.2 + 5.6 * aD.y, out_ = (.35 + 1.5 * (1. - aD.y)) * min(t, 1.6); vec3 p = position + vec3(cos(aD.x) * out_, max(.05, up * t - 4.9 * t * t), sin(aD.x) * out_); vA = on * (1. - smoothstep(.7, 2.2, t)); vec4 v = viewMatrix * vec4(p, 1.); gl_Position = projectionMatrix * v; gl_PointSize = clamp((5. + 9. * t) * 34. / max(1., -v.z), 1.5, 40.) * on;\n#include <logdepthbuf_vertex>\n}`,
      fragmentShader: '#include <common>\n#include <logdepthbuf_pars_fragment>\nuniform vec3 uC; varying float vA; void main(){\n#include <logdepthbuf_fragment>\nfloat r = length(gl_PointCoord - .5) * 2.; float a = vA * (1. - smoothstep(.3, 1., r)) * .8; if (a < .01) discard; gl_FragColor = vec4(uC, a);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' });
    this.spray = new THREE.Points(g, this.sm); this.spray.frustumCulled = false; this.spray.name = 'Cliff divers spray'; this.group.add(this.spray); this._m = [new THREE.Matrix4(), new THREE.Matrix4(), new THREE.Matrix4()]; this._c = new THREE.Color(); this.group.visible = false;
  }
  tick(dt, camera) {
    const c = camera?.position || camera; this.t += dt; if (!c || !this.list.length) return; this.group.visible = this.list.some((q) => Math.hypot(q.x - c.x, q.z - c.z) < 420); if (!this.group.visible) return;
    const [M, R, A] = this._m, hide = new THREE.Matrix4().makeScale(0, 0, 0);
    this.list.forEach((q, i) => {
      const turn = this.t / q.everyS + q.phase, u = (turn - Math.floor(turn)) * q.everyS, h = q.y - q.waterY, d = diveAt(u, h), k = q.scale; this.wet[i] = d.wet; if (!d.on) { this.body.setMatrixAt(i, hide); this.arms.setMatrixAt(i * 2, hide); this.arms.setMatrixAt(i * 2 + 1, hide); return; }
      // his own axes: z the way he jumps, x across; he tips forward about x
      M.makeBasis(new THREE.Vector3(q.dz, 0, -q.dx), new THREE.Vector3(0, 1, 0), new THREE.Vector3(q.dx, 0, q.dz)).setPosition(q.x + q.dx * q.outM * d.out, q.waterY + d.y + .95 * k, q.z + q.dz * q.outM * d.out).multiply(R.makeRotationX(d.tip)).multiply(R.makeScale(k, k, k)); this.body.setMatrixAt(i, M); this.body.setColorAt(i, this._c.set('#ffffff'));
      for (const s of [-1, 1]) { const a = d.arms <= 1 ? .12 + d.arms * 1.45 : 1.57 + (d.arms - 1) * 1.45; A.copy(M).multiply(R.makeTranslation(s * .20, .44, 0)).multiply(new THREE.Matrix4().makeRotationZ(s * a)); this.arms.setMatrixAt(i * 2 + (s > 0 ? 1 : 0), A); }
    });
    this.body.instanceMatrix.needsUpdate = this.arms.instanceMatrix.needsUpdate = true;
  }
  dispose() { this.body.geometry.dispose(); this.arms.geometry.dispose(); this.mat.dispose(); this.sg.dispose(); this.sm.dispose(); this.group.removeFromParent(); }
}
