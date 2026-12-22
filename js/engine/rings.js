// The ground's and the sea's mesh: nested square rings round the camera, each cell twice the last; a ring melts into the next at its edge.
import * as THREE from '../../vendor/three.js';

const M = 128;
export function ringGeometry(levels, cell0) {
  const pos = [], idx = [];
  for (let l = 0; l < levels; l++) {
    const base = pos.length / 3, c = cell0 * 2 ** l, hole = l ? M / 4 - 1 : 0;
    for (let j = 0; j <= M; j++) for (let i = 0; i <= M; i++) pos.push(i - M / 2, c, j - M / 2);
    for (let j = 0; j < M; j++) for (let i = 0; i < M; i++) {
      const a = i - M / 2, b = j - M / 2; if (hole && a >= -hole && a < hole && b >= -hole && b < hole) continue;
      const q = base + j * (M + 1) + i; idx.push(q, q + M + 1, q + 1, q + 1, q + M + 1, q + M + 2);
    }
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(new Float32Array(pos.length).fill(0).map((_, i) => (i % 3 === 1 ? 1 : 0)), 3)); g.setIndex(idx); return g;
}
/** GLSL: a ring's vertex (grid x, cell, grid z) → its place, melting into the next ring at the edge. */
export const RING = /* glsl */`
vec2 ringAt(vec3 g){ float c = g.y; vec2 o = floor(uCentre / (2. * c)) * 2. * c, p = o + g.xz * c; float r = max(abs(p.x - uCentre.x), abs(p.y - uCentre.y)) / (${M / 2}. * c);
  vec2 odd = fract(g.xz * .5) * 2.; return p - odd * c * smoothstep(.72, .93, r); }`;

