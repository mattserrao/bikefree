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

// ---------- only the part in view ----------
// The rings hold 280 thousand triangles all round the camera, and each corner reads the land a dozen times: two thirds of them lie beside or behind the eye.
// The faces are put in order of their bearing (SECT slices, the list twice over so that any run of slices is one piece), and each frame draws the run in view;
// what is close to the middle is always drawn. Same faces, same places: nothing looks different.
const SECT = 32, NEAR = 72;
/** geometry: ringGeometry's. → { mesh(material) the two meshes in one, look(camera, centre) each frame } */
export function inSlices(geometry, material) {
  const P = geometry.attributes.position.array, I = geometry.index.array, close = [], sl = Array.from({ length: SECT }, () => []); for (let t = 0; t < I.length; t += 3) { let x = 0, z = 0, near = 1e9; for (let k = 0; k < 3; k++) { const o = I[t + k] * 3, a = P[o] * P[o + 1], b = P[o + 2] * P[o + 1]; x += a; z += b; near = Math.min(near, Math.hypot(a, b)); } if (near < NEAR) close.push(I[t], I[t + 1], I[t + 2]); else sl[Math.min(SECT - 1, Math.floor((Math.atan2(z, x) / (Math.PI * 2) + .5) * SECT))].push(I[t], I[t + 1], I[t + 2]); }
  const at = [0], all = []; for (let r = 0; r < 2; r++) for (const s of sl) { for (const v of s) all.push(v); at.push(all.length); }
  const mk = (idx) => { const g = new THREE.BufferGeometry(); for (const k in geometry.attributes) g.setAttribute(k, geometry.attributes[k]); g.setIndex(idx); return g; }, a = new THREE.Mesh(mk(close), material), b = new THREE.Mesh(mk(all), material); for (const m of [a, b]) m.frustumCulled = false; a.add(b);
  const d = new THREE.Vector3(); let from = 0, n = SECT; b.geometry.setDrawRange(0, at[SECT]);
  a.userData.look = (c) => {
    c.getWorldDirection(d); const flat = Math.hypot(d.x, d.z), T = Math.tan(c.fov * Math.PI / 360) / (c.zoom || 1);
    // half the width of what is seen, on the ground: wider the more the eye looks up or down; the whole ring when it looks steeply
    if (flat < .72 || T * Math.abs(d.y) / flat > .8) { from = 0; n = SECT; } else { const w = Math.atan(T * c.aspect / (flat - T * Math.abs(d.y))) + .32, m = Math.atan2(d.z, d.x), s = Math.PI * 2 / SECT, f = Math.floor((m - w + Math.PI) / s), e = Math.floor((m + w + Math.PI) / s); n = Math.min(SECT, e - f + 1); from = ((f % SECT) + SECT) % SECT; }
    b.geometry.setDrawRange(at[from], at[from + n] - at[from]);
  };
  const off = b.geometry.dispose.bind(b.geometry); a.geometry.addEventListener('dispose', off); b.name = a.name; return a;
}
