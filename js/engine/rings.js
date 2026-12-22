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

/** GLSL: the ground's own: every corner stays where its grid has it, and only its height melts into the wider ring's. c: the cell; gAt: the land as cells of c m have it (land-worker.js: the road is over it in each). */
export const RISE = /* glsl */`
float gAt(vec2 p, float c){
  if (c > 48.) { ivec2 i = clamp(ivec2(round((p - uFarO.xy) / uFarO.z)), ivec2(0), ivec2(int(uFarO.w) - 1)); return texelFetch(uFarH, i, 0).r; }
  if (c < 3.) return land(p); float k = inWin(p); if (k <= 0.) return farLand(p); int l = c < 6. ? 1 : c < 12. ? 2 : c < 24. ? 3 : 4; ivec2 i = (ivec2(round((p + 2048.) * .5)) >> l) & (2047 >> l);
  float r = texelFetch(uHeight, ivec2(l < 2 ? 0 : l < 3 ? 1024 : l < 4 ? 1536 : 1792, 2048) + i, 0).r; return k < 1. ? mix(farLand(p), r, k) : r; }
vec3 riseAt(vec3 g){ float c = g.y; vec2 o = floor(uCentre / (2. * c)) * 2. * c, p = o + g.xz * c; float r = max(abs(p.x - uCentre.x), abs(p.y - uCentre.y)) / (${M / 2}. * c), s = smoothstep(.68, .88, r), y = gAt(p, c);
  if (s > 0.) { vec2 d = fract(g.xz * .5) * vec2(2., -2.) * c; float w = d.x == 0. && d.y == 0. ? gAt(p, 2. * c) : .5 * (gAt(p + d, 2. * c) + gAt(p - d, 2. * c)); y = mix(y, w, s); } return vec3(p.x, y, p.y); }`;
