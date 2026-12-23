// Once a lap: a display team's nine jets go over in a V, trailing the flag's three colours, which hang in the last light and drift apart. No nation's or team's own markings. [paris treatment, 23 Dec 2026]
//
//   scene "flypast": { "fromM": the rider's place when it sets off, "atM": the place its path is measured from, "path": [[m ahead, m right, m up], …], "mps": 95, "lingerS": 60, "scale": 1.5, "gapM": 13, "colors": [left, middle, right] }
//   const F = new Flypast(parent, cfg, { frameAt, low })      F.tick(dt, camera, heightPx, s) · F.go(t) · F.light(sky, glow) · F.dispose()
// Two draws while it is there (the jets, their trails), none else. A trail is a strip laid along the whole path at the start: the shader shows as much of it as has been flown, wider and thinner with age.
import * as THREE from '../../../../vendor/three.js';
import { HASH_GLSL } from '../materials/glsl-noise.js';

const V = [[0, 0], [-1, -1], [1, -1], [-2, -2], [2, -2], [-3, -3], [3, -3], [-4, -4], [4, -4]];      // (places in the V: across, behind)
/** which colour each trails: the left wing's three outer the first, the right wing's the third, those between the second        pure */
export const trailOf = (i) => (V[i][0] <= -2 ? 0 : V[i][0] >= 2 ? 2 : 1);

/** A small trainer jet, nose along +z, about 11 m long: body, canopy, swept wings, tail. */
function jet() {
  const p = [], n = [], c = [], idx = [], add = (P, col) => { const o = p.length / 3, a = new THREE.Vector3(...P[0]), u = new THREE.Vector3(...P[1]).sub(a), v = new THREE.Vector3(...P[2]).sub(a), N = u.cross(v).normalize(); for (const q of P) { p.push(...q); n.push(N.x, N.y, N.z); c.push(...col); } for (let i = 2; i < P.length; i++) idx.push(o, o + i - 1, o + i); };
  const body = [.30, .33, .40], pale = [.72, .74, .78], dark = [.05, .06, .09], ring = [[5.6, .02, .0], [4.4, .34, .02], [2.4, .62, .10], [-1.5, .72, .06], [-4.0, .50, .10], [-5.2, .34, .14]], S = 10;
  for (let i = 0; i + 1 < ring.length; i++) for (let k = 0; k < S; k++) { const at = ([z, r, y], j) => { const a = j / S * 6.2832; return [Math.cos(a) * r, y + Math.sin(a) * r * .92, z]; }; add([at(ring[i], k), at(ring[i + 1], k), at(ring[i + 1], k + 1), at(ring[i], k + 1)], Math.sin((k + .5) / S * 6.2832) < -.3 ? pale : body); }
  add([[-.30, .52, 3.2], [-.36, .60, 1.2], [0, 1.12, 1.6], [0, .86, 3.0]], dark); add([[.30, .52, 3.2], [0, .86, 3.0], [0, 1.12, 1.6], [.36, .60, 1.2]], dark); add([[-.36, .60, 1.2], [-.2, .66, -.6], [0, .78, -.6], [0, 1.12, 1.6]], body); add([[.36, .60, 1.2], [0, 1.12, 1.6], [0, .78, -.6], [.2, .66, -.6]], body);
  for (const s of [-1, 1]) for (const up of [1, -1]) { const w = (P, col) => add(s * up > 0 ? P : [...P].reverse(), col), y = .03 * up; w([[s * .5, .16 + y, 1.5], [s * 4.7, .02 + y, -1.5], [s * 4.7, .02 + y, -2.5], [s * .5, .16 + y, -1.7]], up > 0 ? body : pale); w([[s * .3, .2 + y, -3.3], [s * 2.1, .12 + y, -4.7], [s * 2.1, .12 + y, -5.4], [s * .3, .2 + y, -4.9]], up > 0 ? body : pale); }
  for (const e of [1, -1]) add(e > 0 ? [[.04, .5, -2.7], [.04, 2.3, -4.9], [.04, 2.3, -5.7], [.04, .5, -5.0]] : [[-.04, .5, -5.0], [-.04, 2.3, -5.7], [-.04, 2.3, -4.9], [-.04, .5, -2.7]], body);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(n, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(c, 3)); g.setIndex(idx); return g;
}

export class Flypast {
  constructor(parent, cfg, { frameAt, low = false }) {
    this.cfg = cfg; this.t = -1; this.armed = true; this.mps = cfg.mps || 95; const gap = cfg.gapM || 13, f = frameAt(cfg.atM), way = new THREE.CatmullRomCurve3((cfg.path || [[-700, 20, 150], [0, 8, 95], [900, 0, 110], [2600, -60, 260]]).map(([a, l, u]) => new THREE.Vector3(f.x + f.fx * a - f.fz * l, f.y + u, f.z + f.fz * a + f.fx * l)), false, 'centripetal'); way.arcLengthDivisions = 400; this.L = way.getLength(); this.over = 4 * gap;
    const N = low ? 90 : 180, P = [], D = [], E = [], C = [], I = [], cols = (cfg.colors || ['#2f55c8', '#f6f3ee', '#d8262f']).map((h) => new THREE.Color(h)); this.frames = [];
    for (let i = 0; i <= N; i++) { const p = way.getPointAt(i / N), d = way.getTangentAt(i / N), r = new THREE.Vector3(-d.z, 0, d.x).normalize(); this.frames.push({ p, d, r }); }
    this.paths = V.map(([x, b]) => { const out = []; for (let i = 0; i <= N; i++) { const { p, r } = this.frames[i]; out.push(new THREE.Vector3().copy(p).addScaledVector(r, x * gap).setY(p.y + b * gap * .10)); } return out; });
    V.forEach(([, b], j) => { const c = cols[trailOf(j)], o = P.length / 3; for (let i = 0; i <= N; i++) { const p = this.paths[j][i], q = this.paths[j][Math.min(N, i + 1)], a = this.paths[j][Math.max(0, i - 1)], d = new THREE.Vector3().subVectors(q, a).normalize(); for (const e of [-1, 1]) { P.push(p.x, p.y, p.z); D.push(d.x, d.y, d.z); E.push(e, i / N * this.L - b * gap, j); C.push(c.r, c.g, c.b); } if (i) I.push(o + i * 2 - 2, o + i * 2 - 1, o + i * 2, o + i * 2 - 1, o + i * 2 + 1, o + i * 2); } });
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('aD', new THREE.Float32BufferAttribute(D, 3)); g.setAttribute('aE', new THREE.Float32BufferAttribute(E, 3)); g.setAttribute('aC', new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I);
    this.u = { uHead: { value: 0 }, uV: { value: this.mps }, uLife: { value: cfg.lingerS || 60 }, uSky: { value: new THREE.Color(.42, .46, .56) }, uGlow: { value: new THREE.Color(.5, .3, .2) }, uW: { value: (cfg.scale || 1.5) * .55 } };
    this.trail = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: this.u, transparent: true, depthWrite: false, side: THREE.DoubleSide, vertexShader: `#include <common>\n#include <logdepthbuf_pars_vertex>\nattribute vec3 aD, aE, aC; uniform float uHead, uV, uLife, uW; varying vec3 vC; varying vec4 vQ; varying float vAge;
      void main() { float back = uHead - aE.y, age = max(0., back) / uV; vec3 p = position; float w = uW * (1. + 5.5 * (1. - exp(-age * .22)) + age * .11); p += vec3(sin(aE.y * .011 + aE.z), .5 * cos(aE.y * .017 + aE.z * 2.), cos(aE.y * .013 + aE.z)) * age * .07; p.y -= age * .10; vec3 v = p - cameraPosition; vec3 s = normalize(cross(aD, v) + vec3(1e-5)); float d = length(v); p += s * aE.x * max(w, d * .0011); vC = aC; vQ = vec4(aE.x, aE.y, back, aE.z); vAge = age; gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.);\n#include <logdepthbuf_vertex>\n}`,
      fragmentShader: `#include <common>\n#include <logdepthbuf_pars_fragment>\nuniform float uLife; uniform vec3 uSky, uGlow; varying vec3 vC; varying vec4 vQ; varying float vAge; ${HASH_GLSL} 
      void main() {\n#include <logdepthbuf_fragment>\nif (vQ.z < 0.) discard; float a = abs(vQ.x), n = vn2(vec2(vQ.y * .10, vQ.x * 1.6 + vQ.w * 9.)) * .6 + vn2(vec2(vQ.y * .31, vQ.x * 3.4 + vQ.w * 5.)) * .4, old = smoothstep(1., 16., vAge), edge = smoothstep(1., .25, a + (n - .5) * .9 * old), k = edge * (1. - .45 * old * (1. - n)) * exp(-vAge / uLife * 1.7) * smoothstep(0., 14., vQ.z); if (k < .004) discard;
        vec3 lit = uSky + uGlow * (.55 + .45 * -vQ.x * sign(1.) * (1. - a * .4)); gl_FragColor = vec4(vC * lit * (.82 + .36 * n), k * .93);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}` })); this.trail.name = 'Fly-past, its colours'; this.trail.frustumCulled = false; this.trail.renderOrder = 4; this.trail.userData.bake = false; this.trail.visible = false; parent.add(this.trail);
    this.ju = { uSky: this.u.uSky, uGlow: this.u.uGlow }; this.jets = new THREE.InstancedMesh(jet(), new THREE.ShaderMaterial({ uniforms: this.ju, side: THREE.DoubleSide, vertexShader: `#include <common>\n#include <logdepthbuf_pars_vertex>\nattribute vec3 color; varying vec3 vC, vN; varying float vL; void main() { vC = color; vN = normalize(mat3(instanceMatrix) * normal); vL = max(smoothstep(4.5, 4.69, abs(position.x)), step(position.z, -5.15) * step(length(position.xy - vec2(0., .14)), .5)); gl_Position = projectionMatrix * viewMatrix * instanceMatrix * vec4(position, 1.);\n#include <logdepthbuf_vertex>\n}`,
      fragmentShader: `#include <common>\n#include <logdepthbuf_pars_fragment>\nuniform vec3 uSky, uGlow; varying vec3 vC, vN; varying float vL; void main() {\n#include <logdepthbuf_fragment>\ngl_FragColor = vec4(vC * (uSky * (.45 + .4 * vN.y) + uGlow * (.35 + .4 * abs(vN.x))) * .8 + vec3(1.6, 1.1, .7) * vL, 1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}` }), V.length); this.jets.name = 'Fly-past, nine jets'; this.jets.frustumCulled = false; this.jets.castShadow = false; this.jets.userData.bake = false; this.jets.visible = false; parent.add(this.jets);
    this.N = N; this._m = new THREE.Matrix4(); this._z = new THREE.Vector3(); this._x = new THREE.Vector3(); this._y = new THREE.Vector3(); this._p = new THREE.Vector3(); this.k = (cfg.scale || 1.5);
  }
  /** What its colours stand in: the sky's own light and the sunset's (scene brightness). */
  light(sky, glow) { this.u.uSky.value.copy(sky); this.u.uGlow.value.copy(glow); }
  go(t = 0) { this.t = t; }
  tick(dt, camera, height = 900, s = NaN) {
    const f = this.cfg.fromM; if (Number.isFinite(s)) { if (s >= f && s < f + 90) { if (this.armed) { this.armed = false; this.go(); } } else if (s < f - 40 || s > f + 1500) this.armed = true; }
    if (this.t < 0) return; this.t += Math.min(.1, dt || 0); const head = this.t * this.mps, gap = this.cfg.gapM || 13; this.u.uHead.value = head; this.trail.visible = this.t < this.L / this.mps + (this.cfg.lingerS || 60); if (!this.trail.visible) { this.t = -1; this.jets.visible = false; return; }
    this.jets.visible = head - 4 * gap < this.L; if (!this.jets.visible) return;
    V.forEach(([x, b], j) => { const d = head + b * gap, u = Math.max(0, Math.min(.99999, d / this.L)) * this.N, i = Math.floor(u), P = this.paths[j], w = Math.sin(this.t * 1.3 + j) * .35; this._p.lerpVectors(P[i], P[i + 1], u - i); this._z.subVectors(P[i + 1], P[i]).normalize(); this._x.set(this._z.z, 0, -this._z.x).normalize(); this._y.crossVectors(this._z, this._x); const k = d <= 0 || d >= this.L ? 0 : this.k; this._m.makeBasis(this._x, this._y, this._z).scale(_K.setScalar(Math.max(1e-6, k))).setPosition(this._p.x, this._p.y + w, this._p.z); this.jets.setMatrixAt(j, this._m); void x; }); this.jets.instanceMatrix.needsUpdate = true;
  }
  dispose() { for (const m of [this.trail, this.jets]) { m.geometry.dispose(); m.material.dispose(); m.removeFromParent(); } this.jets.dispose(); }
}
const _K = new THREE.Vector3();
