// Flag throwers in a square: rows of silk flags swung low in figures of eight, thrown high all together, turning over at the top, and caught again. [siena treatment, 24 Dec 2026]
// All of them in two draws (silk, poles), moved in the shader, so they cost nothing between frames. The people who hold them are the scene's own (roadsidePeople). No real emblems: plain fields of two colours.
//
//   "flagToss": [{ "lat", "lon", "yM" (the ground there, m above the sea), "turnDeg" (which way the row runs, compass), "count": 6, "rowM": 3.4 (from one to the next), "upM": 15 (how high they fly), "paints": ["#…", "#…"], "sizeM": 1.7 }]
import * as THREE from '../../../../vendor/three.js';
import { anchor } from '../core/shader-patch.js';

const CYCLE = 6.4, UP = 1 - 2.9 / CYCLE;      // (seconds from throw to throw; the share of it in the hand)
/** Where a flag is at t seconds: [m over the hand, turns made, how far the swing goes 0–1]        pure */
export function tossAt(t, up = 15) { const u = ((t / CYCLE) % 1 + 1) % 1; if (u < UP) { const k = u / UP; return [0, 0, Math.sin(Math.PI * k) ** .5]; } const k = (u - UP) / (1 - UP); return [4 * up * k * (1 - k), 2 * k, 0]; }
const MOVE = /* glsl */`uniform float uT; attribute vec4 aAt; attribute vec2 aKind;
  vec3 tossed(vec3 p, out float shade) { float t = uT + aAt.w, u = fract(t / ${CYCLE.toFixed(2)}), k = clamp((u - ${UP.toFixed(4)}) / ${(1 - UP).toFixed(4)}, 0., 1.), air = step(${UP.toFixed(4)}, u), sw = (1. - air) * sqrt(max(0., sin(3.14159 * min(1., u / ${UP.toFixed(4)}))));
    float w = t * 2.6, cloth = aKind.x; p.z += cloth * sin(p.x * 3.1 - t * 7.5 + aAt.w * 9.) * .16 * p.x; p.y -= cloth * p.x * p.x * .10; shade = .80 + .24 * cos(p.x * 3.1 - t * 7.5 + aAt.w * 9.);
    float a = mix(sin(w) * 1.15 * sw + .15, 6.28318 * 2. * k + .15, air), b = sin(w * .5) * 1.5 * sw + air * k * 5.; p.y -= .45 * air; p = vec3(p.x * cos(a) - p.y * sin(a), p.x * sin(a) + p.y * cos(a), p.z); p = vec3(p.x * cos(b) + p.z * sin(b), p.y, -p.x * sin(b) + p.z * cos(b)); p.y += .45 * air;
    return p + aAt.xyz + vec3(0., 1.45 + 4. * aKind.y * k * (1. - k) * air, 0.); }`;

/** One flag about the thrower's hand: x out along the cloth, y up the pole → [x, y, colour 0 | 1] by threes: two halves and a diamond on their join        pure */
export function silk(size = 1.7, n = 8) {
  const o = [], y0 = .42, q = (x0, x1, a, b, c) => { for (const [x, y] of [[x0, a], [x1, a], [x1, b], [x0, a], [x1, b], [x0, b]]) o.push([x, y, c]); };
  for (let i = 0; i < n; i++) for (let j = 0; j < 4; j++) { const x0 = i / n * size, x1 = (i + 1) / n * size, m = (i + .5) / n, y = (j + .5) / 4, d = Math.abs(m - .5) + Math.abs(y - .5) < .30 ? 1 : 0; q(x0, x1, y0 + j / 4 * size, y0 + (j + 1) / 4 * size, (y > .5 ? 1 : 0) ^ d); }
  return o;
}

export class FlagToss {
  constructor(parent, list, { toLocal }) {
    this.group = new THREE.Group(); this.group.name = 'Flag throwers'; parent.add(this.group); this.uT = { value: 0 }; const S = { p: [], a: [], k: [], c: [] }, R = { p: [], a: [], k: [], c: [] }, C = new THREE.Color(), wood = new THREE.Color('#d9c8a0'); let box = new THREE.Box3();
    list.forEach((q, g) => {
      const o = toLocal(q.lat, q.lon), t = (q.turnDeg || 0) * Math.PI / 180, n = q.count ?? 6, up = q.upM ?? 15, paint = (q.paints || ['#c8402e', '#f2e6c8']).map((h) => C.clone().set(h));
      for (let i = 0; i < n; i++) {
        const d = (i - (n - 1) / 2) * (q.rowM ?? 3.4), x = o.x + Math.sin(t) * d, z = o.z - Math.cos(t) * d, ph = g * 2.3 + (i % 2) * .16; box.expandByPoint(new THREE.Vector3(x, q.yM, z));
        for (const [a, b, c] of silk(q.sizeM ?? 1.7)) { S.p.push(a, b, 0); S.a.push(x, q.yM, z, ph); S.k.push(1, up); const f = paint[c]; S.c.push(f.r, f.g, f.b); }
        const w = .022, y0 = -.32, y1 = .42 + (q.sizeM ?? 1.7); for (const [ax, az] of [[1, 0], [0, 1]]) for (const [s, y] of [[-1, y0], [1, y0], [1, y1], [-1, y0], [1, y1], [-1, y1]]) { R.p.push(ax * s * w, y, az * s * w); R.a.push(x, q.yM, z, ph); R.k.push(0, up); R.c.push(wood.r, wood.g, wood.b); }
      }
    });
    box.expandByScalar(20); const mat = () => { const m = new THREE.MeshStandardMaterial({ vertexColors: true, side: THREE.DoubleSide, roughness: .8 }); m.onBeforeCompile = (s) => { s.uniforms.uT = this.uT; s.vertexShader = s.vertexShader.replace(anchor('#include <common>'), `#include <common>\n${MOVE}\nvarying float vSh;`).replace(anchor('#include <begin_vertex>'), 'vec3 transformed = tossed(position, vSh);'); s.fragmentShader = s.fragmentShader.replace(anchor('#include <common>'), '#include <common>\nvarying float vSh;').replace(anchor('#include <color_fragment>'), '#include <color_fragment>\ndiffuseColor.rgb *= vSh;'); }; m.customProgramCacheKey = () => 'flag-toss'; return m; }, M = mat();
    this.parts = [[S, 'Thrown flags'], [R, 'Thrown flags poles']].map(([q, name]) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(q.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(q.p.map((_, i) => (i % 3 === 1 ? .6 : i % 3 === 2 ? .8 : 0)), 3)); g.setAttribute('aAt', new THREE.Float32BufferAttribute(q.a, 4)); g.setAttribute('aKind', new THREE.Float32BufferAttribute(q.k, 2)); g.setAttribute('color', new THREE.Float32BufferAttribute(q.c, 3)); g.boundingSphere = box.getBoundingSphere(new THREE.Sphere()); const m = new THREE.Mesh(g, M); m.name = name; m.castShadow = false; this.group.add(m); return m; });
  }
  tick(dt) { this.uT.value += dt || 0; }
  dispose() { for (const o of this.parts) { o.geometry.dispose(); o.material.dispose(); } this.group.removeFromParent(); }
}
