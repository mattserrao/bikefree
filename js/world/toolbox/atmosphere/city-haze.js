// What hangs in a cold evening's air over a lit city: soft round glows about great lamps, their beams in the haze, steam lit from below. [pittsburgh showcase, third polish, 23 Dec 2026] (owner: "Game night at the ballpark")
//
//   scene "cityHaze": { "glows": [[x, y, z, r, "#colour", k], …], "beams": [[x, y, z, to x, y, z, r there, r at its end, "#colour", k], …], "steam": [[x, y, z, height, width, "#colour", k], …] }      metres in the ride's own frame, y over the sea
//   const H = new CityHaze(parent, cfg, { low })      H.tick(dt, camera) · H.dispose()
//
// Four corners a glow, a beam or a puff, turned to the eye by the vertex shader; everything in one place (600 m) is one draw. No textures, nothing written to the depth.
import * as THREE from '../../../../vendor/three.js';
import { HASH_GLSL } from '../materials/glsl-noise.js';

const CELL = 600, REACH = 2600, PUFFS = 11;
/** the pieces by place: Map key → [{ a: from, b: to, r: [r0, r1], kind, c, k, ph }]        pure */
export function hazeCells(cfg, low = false) {
  const by = new Map(), put = (o) => { const k = `${Math.floor(o.a[0] / CELL)},${Math.floor(o.a[2] / CELL)}`; (by.get(k) || by.set(k, []).get(k)).push(o); };
  for (const [x, y, z, r, c, k = 1] of cfg.glows || []) put({ a: [x, y, z], b: [x, y, z], r: [r, r], kind: 0, c, k, ph: 0 });
  for (const [x, y, z, u, v, w, r0, r1, c, k = 1] of cfg.beams || []) put({ a: [x, y, z], b: [u, v, w], r: [r0, r1], kind: 1, c, k, ph: 0 });
  for (const [x, y, z, h, w, c, k = 1] of cfg.steam || []) { const n = low ? 6 : PUFFS; for (let i = 0; i < n; i++) put({ a: [x, y, z], b: [x + h * .42, y + h, z - h * .16], r: [w * .42, w * 1.5], kind: 2, c, k: k * (low ? 1.5 : 1), ph: i / n }); }
  return by;
}
export class CityHaze {
  constructor(parent, cfg, { low = false } = {}) {
    this.group = new THREE.Group(); this.group.name = 'City haze'; parent.add(this.group); this.uniforms = { uT: { value: 0 } }; const col = new THREE.Color();
    this.material = new THREE.ShaderMaterial({ uniforms: this.uniforms, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
      vertexShader: `#include <common>
        #include <logdepthbuf_pars_vertex>
        attribute vec3 aTo; attribute vec4 aR; attribute vec4 aC; attribute vec2 aQ; uniform float uT; varying vec2 vQ; varying vec4 vC; varying vec2 vK;
        void main() {
          vec3 A = position, B = aTo; float kind = aR.z; vQ = aQ; vC = aC; vK = vec2(kind, aR.w); vec3 wp;
          if (kind < .5 || kind > 1.5) { float r = aR.x, t = 0.; if (kind > 1.5) { t = fract(aR.w + uT * .045); float e = 1. - pow(1. - t, 1.6); A = mix(A, B, vec3(t * t, e, t * t)); r = mix(aR.x, aR.y, sqrt(t)); A.x += sin(aR.w * 40. + t * 5.) * r * .22; vC.a *= smoothstep(0., .10, t) * pow(1. - t, 1.5); }
            vec4 mv = viewMatrix * vec4(A, 1.); mv.xy += aQ * r; mv.xyz *= 1. - min(.02, 2. / max(1., -mv.z)); gl_Position = projectionMatrix * mv; vC.a *= smoothstep(2600., 1800., -mv.z); }
          else { float t = aQ.y * .5 + .5; wp = mix(A, B, t); vec3 V = normalize(wp - cameraPosition), L = normalize(B - A), S = cross(L, V); float l = length(S); S /= max(l, 1e-3); wp += S * aQ.x * mix(aR.x, aR.y, t); vC.a *= smoothstep(.05, .5, l); vec4 mv = viewMatrix * vec4(wp, 1.); gl_Position = projectionMatrix * mv; }
          #include <logdepthbuf_vertex>
        }`,
      fragmentShader: `#include <common>
        #include <logdepthbuf_pars_fragment>
        ${HASH_GLSL}
        uniform float uT; varying vec2 vQ; varying vec4 vC; varying vec2 vK;
        void main() {
          #include <logdepthbuf_fragment>
          float a, cover = 0.; vec3 c = vC.rgb;
          if (vK.x < .5) { float r = length(vQ); if (r >= 1.) discard; a = pow(1. - r, 2.4) * .55 + .30 * exp(-r * r * 26.); }
          else if (vK.x < 1.5) { float t = clamp(vQ.y * .5 + .5, 0., 1.), x = clamp(1. - vQ.x * vQ.x, 0., 1.); a = x * x * pow(1. - t, 1.35) * smoothstep(0., .03, t) * .5; }
          else { float r = length(vQ) + (vn2(vQ * 2.1 + vK.y * 37. + vec2(0., -uT * .12)) - .5) * .62; if (r > 1.) discard; a = smoothstep(1., .15, r); cover = a * vC.a * .55; c *= .72 + .4 * (vQ.y * -.5 + .5); a *= .55; }
          gl_FragColor = vec4(c * a * vC.a, cover);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }` });
    this.cells = [];
    for (const [key, list] of hazeCells(cfg, low)) {
      const n = list.length, P = new Float32Array(n * 12), T = new Float32Array(n * 12), R = new Float32Array(n * 16), C = new Float32Array(n * 16), Q = new Float32Array(n * 8), I = [], box = new THREE.Box3(), v = new THREE.Vector3();
      list.forEach((o, i) => { col.set(o.c); for (const p of [o.a, o.b]) { v.set(...p); box.expandByPoint(v.clone().addScalar(o.r[1])).expandByPoint(v.clone().addScalar(-o.r[1])); } [[-1, -1], [1, -1], [1, 1], [-1, 1]].forEach(([x, y], j) => { const e = i * 4 + j; P.set(o.a, e * 3); T.set(o.b, e * 3); R.set([o.r[0], o.r[1], o.kind, o.ph], e * 4); C.set([col.r, col.g, col.b, o.k], e * 4); Q.set([x, y], e * 2); }); I.push(i * 4, i * 4 + 1, i * 4 + 2, i * 4, i * 4 + 2, i * 4 + 3); });
      const g = new THREE.BufferGeometry(); for (const [k, a, s] of [['position', P, 3], ['aTo', T, 3], ['aR', R, 4], ['aC', C, 4], ['aQ', Q, 2]]) g.setAttribute(k, new THREE.BufferAttribute(a, s)); g.setIndex(I); g.boundingBox = box; g.boundingSphere = box.getBoundingSphere(new THREE.Sphere());
      const m = new THREE.Mesh(g, this.material); m.name = `City haze ${key}`; m.userData.bake = false; m.castShadow = m.receiveShadow = false; m.renderOrder = 6; this.group.add(m); this.cells.push(m);
    }
  }
  tick(dt, camera) { this.uniforms.uT.value = (this.uniforms.uT.value + Math.min(.1, dt || 0)) % 2000; const p = camera?.position; if (p) for (const m of this.cells) { const s = m.geometry.boundingSphere; m.visible = Math.hypot(s.center.x - p.x, s.center.z - p.z) - s.radius < REACH; } }
  dispose() { for (const m of this.cells) m.geometry.dispose(); this.material.dispose(); this.group.removeFromParent(); }
}
