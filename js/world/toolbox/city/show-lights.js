// A whole city's neon in one or two draws: glass tubes, bulbs and lit letters, each coming on at its own metre of the ride and, later in the evening, moving. All movement is in the shader. [lasvegas, 28 Dec 2026]
//
//   scene "showLights": { "file": "models/<place>/lights.json", "leadM": 140 (how far ahead of the rider a light comes on), "moveM": [9000, 13000] (the ride's metres over which the still lights begin to move), "off": .07 (what a dark tube shows), "power": 1 }
//   the file: { format: "bikefree-show-lights-1", o: [x, y, z] (its middle, the scene's metres), s: 100 (steps to the metre), colors: ["#ff…"], strokes: [[kind, colour, program, phase, phase a metre, onM, width, gap, power, [x, y, z, …]]] }
//     kind 0 a tube along the points (it always shows its width to the camera) · 1 bulbs every `gap` m along them · 2 triangles, three points each (letters, lit panels)
//     program 0 still · 1 a light that runs along · 2 a wave · 3 slow breathing · 4 single bulbs that glimmer · 5 filling up, holding, emptying.  Nothing goes on and off more than about once a second.
//   const L = new ShowLights(parent, cfg, data, { ride: () => metres ridden over all laps | null, dusk: { value } | null, low })      L.tick(dt, camera) · L.dispose()
import * as THREE from '../../../../vendor/three.js';
import { HASH_GLSL } from '../materials/glsl-noise.js';

const CHUNK = 420, ON = 50;
/** The strokes as corners, sorted into squares of the map: [{ p, d, e, c, k, i, n }]. A tube's piece is four corners with its direction, a bulb four corners with none, a letter's triangle three.        pure */
export function expand(data, low = false) {
  const S = data.s || 100, cells = new Map(), col = (data.colors || ['#ffffff']).map((h) => { const n = parseInt(h.slice(1), 16); return [n >> 16, (n >> 8) & 255, n & 255]; });
  const cell = (x, z) => { const k = `${Math.floor(x / S / CHUNK)},${Math.floor(z / S / CHUNK)}`; let c = cells.get(k); if (!c) cells.set(k, c = { p: [], d: [], e: [], c: [], k: [], i: [], n: 0 }); return c; };
  const corner = (o, x, y, z, d, u, v, w, C, prog, ph, on, pw) => { o.p.push(x / S, y / S, z / S); o.d.push(d[0], d[1], d[2]); o.e.push(u, v, w); o.c.push(C[0] / 255, C[1] / 255, C[2] / 255, pw); o.k.push(prog, ph, on); return o.n++; };
  for (const [kind, ci, prog, ph0, phm, on, w, gap, pw, P] of data.strokes || []) {
    const C = col[ci] || [255, 255, 255];
    if (kind === 2) { for (let j = 0; j + 8 < P.length; j += 9) { const o = cell(P[j], P[j + 2]), a = [0, 3, 6].map((q) => corner(o, P[j + q], P[j + q + 1], P[j + q + 2], [0, 0, 0], 0, 0, 0, C, prog, ph0, on, pw)); o.i.push(...a); } continue; }
    let run = 0, next = kind === 1 ? gap / 2 : 0; const step = kind === 1 ? gap * (low ? 2 : 1) : 0;
    for (let j = 0; j + 5 < P.length; j += 3) {
      const A = [P[j], P[j + 1], P[j + 2]], B = [P[j + 3], P[j + 4], P[j + 5]], v = B.map((q, i) => (q - A[i]) / S), L = Math.hypot(...v); if (L < 1e-4) continue; const d = v.map((q) => q / L);
      if (kind === 0) { const o = cell((A[0] + B[0]) / 2, (A[2] + B[2]) / 2), a = ph0 + run * phm, b = ph0 + (run + L) * phm, q = [[A, -1, -1, a], [A, 1, -1, a], [B, 1, 1, b], [B, -1, 1, b]].map(([X, s, t, f]) => corner(o, ...X, d, s, t, w, C, prog, f, on, pw)); o.i.push(q[0], q[1], q[2], q[0], q[2], q[3]); }
      else for (; next <= run + L; next += step) { const t = next - run, X = A.map((q, i) => q + d[i] * t * S), o = cell(X[0], X[2]), q = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([s, r]) => corner(o, ...X, [0, 0, 0], s, r, w * (low ? 1.3 : 1), C, prog, ph0 + next * phm, on, pw)); o.i.push(q[0], q[1], q[2], q[0], q[2], q[3]); }
      run += L;
    }
  }
  return [...cells.values()];
}
/** How far the still lights have begun to move, 0 to 1.        pure */
export const moving = (ride, [a, b] = [0, 1]) => { const k = Math.max(0, Math.min(1, (ride - a) / Math.max(1, b - a))); return k * k * (3 - 2 * k); };

export class ShowLights {
  constructor(parent, cfg, data, { ride = () => null, dusk = null, low = false } = {}) {
    this.cfg = cfg; this.ride = ride; this.far = -1e9; this.group = new THREE.Group(); this.group.name = 'Show lights'; this.group.position.set(...(data.o || [0, 0, 0])); parent.add(this.group);
    this.u = { uT: { value: 0 }, uAt: { value: 0 }, uMove: { value: 0 }, uOff: { value: cfg.off ?? .07 }, uPow: { value: cfg.power ?? 1 }, uPx: { value: .0012 }, uDusk: dusk || { value: 1 } };
    this.material = new THREE.ShaderMaterial({ uniforms: this.u, side: THREE.DoubleSide,
      vertexShader: `#include <common>
        #include <logdepthbuf_pars_vertex>
        attribute vec3 aDir, aE, aK; attribute vec4 aCol; uniform float uPx, uAt; varying vec4 vCol; varying vec2 vE; varying vec3 vK; varying float vOn, vThin;
        void main() {
          vec4 w = modelMatrix * vec4(position, 1.); vec3 to = cameraPosition - w.xyz; float dist = max(.5, length(to)); to /= dist; float px = dist * uPx, r = aE.z, wide = max(r, px * .75); vThin = aE.z > 0. ? clamp(r / wide, 0., 1.) : 1.;
          if (aE.z > 0.) { bool tube = dot(aDir, aDir) > .5; vec3 a = tube ? cross(aDir, to) : cross(vec3(0., 1., 0.), to); a = normalize(a + vec3(1e-5, 0., 0.)); vec3 b = tube ? aDir : cross(to, a); w.xyz += (a * aE.x + b * aE.y * (tube ? .35 : 1.)) * wide + to * .04; }
          vCol = aCol; vE = aE.z > 0. ? aE.xy : vec2(0.); vK = aK; vOn = smoothstep(0., 25., uAt - aK.z); gl_Position = projectionMatrix * viewMatrix * w;
          #include <logdepthbuf_vertex>
        }`,
      fragmentShader: `#include <common>
        #include <logdepthbuf_pars_fragment>
        uniform float uT, uMove, uOff, uPow, uDusk; varying vec4 vCol; varying vec2 vE; varying vec3 vK; varying float vOn, vThin;
        ${HASH_GLSL}
        float saw(float p) { return fract(p); }
        void main() {
          #include <logdepthbuf_fragment>
          float r = dot(vE, vE) > 0. ? (abs(vK.x - 4.) < .5 || vThin < .995 ? length(vE) : abs(vE.x)) : 0.; float p = floor(vK.x + .5), f = vK.y, m = 1.;
          if (p == 1.) m = .28 + .95 * smoothstep(.62, .98, 1. - abs(saw(uT * .5 - f) * 2. - 1.));
          else if (p == 2.) m = .62 + .42 * sin((uT * .42 - f) * 6.2832);
          else if (p == 3.) m = .72 + .30 * sin((uT * .16 - f) * 6.2832);
          else if (p == 4.) { float h = hw31(vec3(floor(f * 97.), 3., 7.)); m = .45 + .75 * pow(.5 + .5 * sin((uT * (.25 + .3 * h) + h) * 6.2832), 3.); }
          else if (p == 5.) { float c = saw(uT * .11) * 1.5, q = saw(f); m = .22 + .85 * smoothstep(q - .02, q + .03, c) * (1. - smoothstep(q + .98, q + 1.03, c + .5 * step(1., c))); }
          m = mix(1., m, uMove); float core = 1. - smoothstep(.15, 1., r) * .55; vec3 c = vCol.rgb * vCol.rgb; vec3 lit = (c * 2.3 + vec3(.30) * core * core * step(.001, dot(vE, vE))) * core * m * vCol.a * uPow * vThin;
          vec3 dark = (c * .30 + vec3(.012)) * uOff * (1.4 - uDusk); gl_FragColor = vec4(mix(dark + c * uOff * .5, lit * mix(.55, 1., uDusk), vOn), 1.);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }` });
    for (const c of expand(data, low)) { const g = new THREE.BufferGeometry(), put = (n, a, k) => g.setAttribute(n, new THREE.Float32BufferAttribute(a, k)); put('position', c.p, 3); put('aDir', c.d, 3); put('aE', c.e, 3); put('aCol', c.c, 4); put('aK', c.k, 3); g.setIndex(c.i); g.computeBoundingSphere(); const m = new THREE.Mesh(g, this.material); m.name = 'Show lights'; m.castShadow = m.receiveShadow = false; m.userData.bake = false; this.group.add(m); }
    this.n = this.group.children.length;
  }
  tick(dt, camera) {
    this.u.uT.value = (this.u.uT.value + Math.min(.1, dt || 0)) % 3600; const s = this.ride(); if (s != null) { if (s > this.far || s < this.far - 400) this.far = s; this.u.uAt.value = this.far + (this.cfg.leadM ?? 140); this.u.uMove.value = moving(this.far, this.cfg.moveM); }
    const c = camera?.isCamera ? camera : null; if (c?.fov) this.u.uPx.value = 2 * Math.tan(c.fov * Math.PI / 360) / (globalThis.innerHeight || 800);
  }
  dispose() { this.group.removeFromParent(); for (const m of this.group.children) m.geometry.dispose(); this.material.dispose(); }
}
