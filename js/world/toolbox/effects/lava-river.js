// Rivers of molten lava: a bright stream under drifting plates of dark crust that tear, turn and close again, hottest in the middle and where the plates part, black banks. Shines by itself, by day and by night. [timanfaya treatment, 25 Dec 2026]
//
//   const R = new LavaRiver(parent, points, { uTime, gain, name, speed })      points: [[x, z, half the width in metres, height of the surface], …] downstream      R.mesh · R.U.uHeat (0–1: how much of it is alight) · R.dispose()
// Used by effects/lava-fire.js (scene "lavaFire") and landscape/lava-tube.js. One draw a river. LAVA_GLSL: lavaHue(heat 0–1) → its light, lavaCrust(metres down, metres across, time) → heat.
import * as THREE from '../../../../vendor/three.js';
import { HASH_GLSL } from '../materials/glsl-noise.js';

export const LAVA_GLSL = /* glsl */`
vec3 lavaHue(float h){ h = clamp(h, 0., 1.2); return mix(mix(vec3(.010, .0035, .0025), vec3(.52, .030, .003), smoothstep(.06, .34, h)), mix(vec3(1.5, .20, .012), vec3(2.6, 1.05, .20), smoothstep(.68, 1.05, h)), smoothstep(.28, .66, h)); }
/* distance to the seams between drifting plates (0 on a seam), and the plate's own number */
vec2 lavaPlate(vec2 p){ vec2 i = floor(p), f = fract(p); float a = 9., b = 9., id = 0.; for (int y = -1; y < 2; y++) for (int x = -1; x < 2; x++) { vec2 g = vec2(float(x), float(y)), h = hw22(i + g), d = g + .12 + .76 * h - f; float l = dot(d, d); if (l < a) { b = a; a = l; id = h.x + h.y * 3.7; } else if (l < b) b = l; } return vec2(sqrt(b) - sqrt(a), fract(id * 7.31)); }
float lavaCrust(float u, float v, float half_, float t, float hot){ vec2 p = vec2(u - t * 1.7, v); p += (vec2(vn2(p * .23 + 3.), vn2(p * .23 + 17.)) - .5) * 3.4; float edge = abs(v) / half_;
  vec2 A = lavaPlate(p * vec2(.20, .30)), B = lavaPlate(p * vec2(.62, .78) + 9.); float seam = 1. - smoothstep(.0, .30 + .22 * hot, A.x), fine = (1. - smoothstep(.0, .16, B.x)) * .55, open_ = smoothstep(.40, .78, vn2(vec2(u - t * 2.1, v * 1.4) * .115 + 5.) + .30 * hot - .10 * edge), breath = .84 + .16 * sin(t * .9 + A.y * 40.);
  float h = max(max(seam * .92, fine * (.55 + .45 * seam)), open_ * (.60 + .34 * vn2(vec2(u - t * 2.6, v) * .9))) * breath + .05 + .05 * A.y; h += (1. - smoothstep(.0, .16, abs(edge - .90))) * .16; return h * (1. - .55 * smoothstep(.88, 1.0, edge)); }`;

/** smooth noise along one line, 0–1        pure */
export const wave = (u) => { const i = Math.floor(u), f = u - i, h = (n) => { const v = Math.sin(n * 127.1 + 311.7) * 43758.5453; return v - Math.floor(v); }, t = f * f * (3 - 2 * f); return h(i) + (h(i + 1) - h(i)) * t; };
/** the ribbon's rows: evenly spaced, each with the way across it        pure: [{ x, z, y, half, nx, nz, u }] */
export function riverRows(P, step = 5) {
  const out = []; let u = 0; for (let i = 0; i + 1 < P.length; i++) { const a = P[i], b = P[i + 1], d = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.round(d / step)); for (let k = 0; k < n; k++) { const t = k / n; out.push({ x: a[0] + (b[0] - a[0]) * t, z: a[1] + (b[1] - a[1]) * t, half: a[2] + (b[2] - a[2]) * t, y: a[3] + (b[3] - a[3]) * t, u: u + d * t }); } u += d; }
  const e = P.at(-1); out.push({ x: e[0], z: e[1], half: e[2], y: e[3], u });
  return out.map((q, i) => { const a = out[Math.max(0, i - 1)], b = out[Math.min(out.length - 1, i + 1)], l = Math.hypot(b.x - a.x, b.z - a.z) || 1; return { ...q, nx: -(b.z - a.z) / l, nz: (b.x - a.x) / l }; });
}

export class LavaRiver {
  constructor(parent, points, { uTime, gain = 1, name = 'Lava river', speed = 1, hot = .5, step = 5, rag = 0, bank = 0 }) {
    const R = this.rows = riverRows(points, step), pos = [], at = [], ix = [], n = 6; R.forEach((q, i) => { for (let k = 0; k <= n; k++) { const v = (k / n) * 2 - 1, w = q.half * v * (1 - rag * wave(q.u / Math.max(3, q.half * 1.6) + (v < 0 ? 40 : 0))) * (1 + (Math.abs(v) === 1 ? .10 * Math.sin(q.u * .37) + .07 * Math.sin(q.u * .91 + v) : 0)); pos.push(q.x + q.nx * w, q.y + .22 * (1 - v * v), q.z + q.nz * w); at.push(q.u, w, q.half); } if (i) for (let k = 0; k < n; k++) { const a = (i - 1) * (n + 1) + k, b = a + 1, c = a + n + 1, d = c + 1; ix.push(a, b, c, b, d, c); } });
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('aAt', new THREE.Float32BufferAttribute(at, 3)); g.setIndex(ix); g.computeBoundingSphere();
    this.U = { uTime: uTime || { value: 0 }, uGain: { value: gain }, uHeat: { value: 1 }, uSpeed: { value: speed }, uHot: { value: hot } };
    this.mat = new THREE.ShaderMaterial({ uniforms: this.U, side: THREE.DoubleSide, vertexShader: `#include <common>\n#include <logdepthbuf_pars_vertex>\nattribute vec3 aAt; varying vec3 vAt; varying float vD; void main(){ vAt = aAt; vec4 mvPosition = modelViewMatrix * vec4(position, 1.); vD = -mvPosition.z; gl_Position = projectionMatrix * mvPosition;\n#include <logdepthbuf_vertex>\n}`,
      fragmentShader: `#include <common>\n#include <logdepthbuf_pars_fragment>\nuniform float uTime, uGain, uHeat, uSpeed, uHot; varying vec3 vAt; varying float vD; ${HASH_GLSL}${LAVA_GLSL}\nvoid main(){\n#include <logdepthbuf_fragment>\nfloat far = smoothstep(250., 1100., vD), h = mix(lavaCrust(vAt.x, vAt.y, vAt.z, uTime * uSpeed, uHot), .40 + .30 * vn2(vec2(vAt.x * .035 - uTime * uSpeed * .03, vAt.y / vAt.z * 1.3)) + .22 * vn2(vec2(vAt.x * .11 - uTime * uSpeed * .06, vAt.y / vAt.z * 2.7 + 7.)), far) * uHeat; gl_FragColor = vec4(lavaHue(h) * uGain * mix(1., 1.35, far), 1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}` });
    this.mesh = new THREE.Mesh(g, this.mat); this.mesh.name = name; this.mesh.userData.noShadow = true; this.mesh.userData.bake = false; parent.add(this.mesh);
    if (bank) {      // walls of crust that it has built itself: broken, higher here and lower there
      const p = [], c = [], I = [], S = [[.78, .02], [1.02, .34], [1.0, .30], [1.0, -.7]], E = [0, .16, .62, 1.5]; R.forEach((q, i) => { for (const sd of [-1, 1]) for (let k = 0; k < 4; k++) { const f = 1 - rag * wave(q.u / Math.max(3, q.half * 1.6) + (sd < 0 ? 40 : 0)), up = .55 + .9 * wave(q.u * .9 + sd * 9 + k * 3), w = sd * (q.half * f * S[k][0] + bank * E[k] * (.6 + .8 * wave(q.u * .7 + sd * 5 + k * 7))); p.push(q.x + q.nx * w, q.y + (S[k][1] > 0 ? S[k][1] * bank * up : S[k][1]), q.z + q.nz * w); const t = .020 + .020 * wave(q.u * 1.7 + k * 11 + sd); c.push(t * 1.08, t, t * .98); } if (i) for (const o of [0, 4]) for (let k = 0; k < 3; k++) { const a = (i - 1) * 8 + o + k, b = a + 1, d = a + 8, e = d + 1; if (o) I.push(a, b, d, b, e, d); else I.push(a, d, b, b, d, e); } });
      const b = new THREE.BufferGeometry(); b.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); b.setAttribute('color', new THREE.Float32BufferAttribute(c, 3)); b.setIndex(I); const f = b.toNonIndexed(); f.computeVertexNormals(); f.computeBoundingSphere(); b.dispose(); this.bank = new THREE.Mesh(f, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .9, side: THREE.DoubleSide })); this.bank.name = `Lava rock banks ${name}`; this.bank.castShadow = false; this.bank.receiveShadow = true; this.bank.userData.noShadow = true; this.bank.userData.bake = false; parent.add(this.bank);
    }
  }
  dispose() { if (this.bank) { this.bank.geometry.dispose(); this.bank.material.dispose(); this.bank.removeFromParent(); } this.mesh.geometry.dispose(); this.mat.dispose(); this.mesh.removeFromParent(); }
}
