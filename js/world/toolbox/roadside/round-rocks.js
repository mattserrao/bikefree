// Shore rocks the ice has worn round: low backs of grey gneiss with a dark tide line, in place of the kit's broken blocks. [atlantic treatment, 23 Dec 2026]
//
//   scene "shoreRocks": { "color": "#8b8a85", "wet": "#33352e", "share": 1 (the share of the kit's many that stay), "low": .7 (their height to the blocks') }
//   roundRocks(cfg) → { geometry: [two shapes, 7 m wide and 5 m high as the kit's blocks are], material }      roadside/details.js lays them where the blocks would lie
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';

/** one stone: a dome pulled long, with a steeper lee side and two or three smaller backs on it        pure */
export function roundRock(seed, cfg = {}) {
  const R = randomSequence(seed), n = 18, m = 8, P = [], C = [], I = [], grey = new THREE.Color(cfg.color || '#8b8a85'), wet = new THREE.Color(cfg.wet || '#33352e'), c = new THREE.Color(), k = Array.from({ length: 4 }, () => [R() * 6.283, .3 + R() * .5, .10 + R() * .16, 2 + Math.floor(R() * 3)]), low = cfg.low ?? .7;
  for (let j = 0; j <= m; j++) for (let i = 0; i <= n; i++) {
    const a = (i % n) / n * 6.283, t = j / m, r = Math.sin(t * Math.PI / 2), up = Math.cos(t * Math.PI / 2) ** .8; let f = 1; for (const [p, , w, q] of k) f += w * .55 * Math.cos(a * q + p); let y = up; for (const [p, d, w] of k) { const e = Math.hypot(Math.cos(a) * r - Math.cos(p) * d, Math.sin(a) * r - Math.sin(p) * d); y += w * Math.exp(-((e / .26) ** 2)); }
    const lee = 1 - .22 * Math.max(0, Math.sin(a)); P.push(Math.cos(a) * r * f * 3.5, y * 5 * low * (.9 + .1 * f), Math.sin(a) * r * f * lee * 3.1); const h = P.at(-2), g = Math.max(0, Math.min(1, (h - 1.5) / .8)); c.copy(wet).lerp(grey, g).multiplyScalar(.88 + .24 * ((Math.sin(i * 12.9 + j * 78.2) * 43758.5 % 1 + 1) % 1) * .5); C.push(c.r, c.g, c.b);
  }
  for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) { const a = j * (n + 1) + i, b = a + 1, d = a + n + 1, e = d + 1; I.push(a, b, d, b, e, d); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I); g.computeVertexNormals(); g.computeBoundingBox(); g.computeBoundingSphere(); return g;
}
export const roundRocks = (cfg) => ({ geometry: [roundRock(41, cfg), roundRock(97, cfg)], material: new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .92 }) });
