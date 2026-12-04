// Writes js/world/toolbox/vegetation/blue-noise.js: a 64 × 64 blue-noise tile (void and cluster, Ulichney 1993) for the
// tree engine's swap dissolves. Run: node tools/make_blue_noise.mjs  (deterministic: the same file every run)
import { writeFileSync } from 'node:fs';

const N = 64, S = 1.9, R = 9;   // tile size, the energy filter's sigma (texels) and its reach
const idx = (x, y) => ((y + N) % N) * N + ((x + N) % N);
const ker = [];
for (let dy = -R; dy <= R; dy++) for (let dx = -R; dx <= R; dx++) ker.push([dx, dy, Math.exp(-(dx * dx + dy * dy) / (2 * S * S))]);

let seed = 12345;
const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);

const on = new Uint8Array(N * N), E = new Float64Array(N * N);
const add = (i, s) => { const x = i % N, y = (i / N) | 0; for (const [dx, dy, w] of ker) E[idx(x + dx, y + dy)] += s * w; };
const tightest = () => { let b = -1, v = -Infinity; for (let i = 0; i < N * N; i++) if (on[i] && E[i] > v) { v = E[i]; b = i; } return b; };
const voidest = () => { let b = -1, v = Infinity; for (let i = 0; i < N * N; i++) if (!on[i] && E[i] < v) { v = E[i]; b = i; } return b; };

// 1. an initial pattern of ~10 % ones, relaxed until the tightest cluster and the largest void stop swapping
const M0 = Math.round(N * N * .1);
for (let k = 0; k < M0;) { const i = Math.floor(rnd() * N * N); if (!on[i]) { on[i] = 1; add(i, 1); k++; } }
for (let it = 0; it < 10000; it++) {
  const c = tightest(); on[c] = 0; add(c, -1);
  const v = voidest(); if (v === c) { on[c] = 1; add(c, 1); break; }
  on[v] = 1; add(v, 1);
}
const rank = new Int32Array(N * N).fill(-1);
const base = on.slice(), baseE = E.slice();
// 2. ranks below M0: take the tightest cluster away, one at a time
for (let r = M0 - 1; r >= 0; r--) { const c = tightest(); on[c] = 0; add(c, -1); rank[c] = r; }
// 3. ranks from M0 up: fill the largest void, one at a time
on.set(base); E.set(baseE);
for (let r = M0; r < N * N; r++) { const v = voidest(); on[v] = 1; add(v, 1); rank[v] = r; }

const bytes = Uint8Array.from(rank, (r) => Math.floor(r * 256 / (N * N)));
const b64 = Buffer.from(bytes).toString('base64');
const out = `// A ${N} × ${N} blue-noise tile (void and cluster), written by tools/make_blue_noise.mjs — do not edit by hand.
// [tree-depth] The tree engine's swap dissolves read it in place of the screen-space hash (impostor-material.js and the
// grown models' patch): a finer, even stipple with no visible pattern, offset per tree so neighbours don't dissolve in step.
import * as THREE from '../../../../vendor/three.js';

const DATA = '${b64}';
let tex = null;
/** The tile as an R8 texture, nearest, repeating (made once). */
export function blueNoiseTexture() {
  if (tex) return tex;
  const bin = globalThis.atob ? globalThis.atob(DATA) : Buffer.from(DATA, 'base64').toString('binary');
  const a = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) a[i] = bin.charCodeAt(i);
  tex = new THREE.DataTexture(a, ${N}, ${N}, THREE.RedFormat, THREE.UnsignedByteType);
  tex.minFilter = tex.magFilter = THREE.NearestFilter; tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.generateMipmaps = false; tex.unpackAlignment = 1; tex.needsUpdate = true;
  return tex;
}
/** The shared uniform (filled on first use). */
export const BLUE = { value: null };
/** GLSL: teBN(j) — the tile's value at this pixel, turned by j (0–1, a tree's own offset); uniform in [0, 1). */
export const BLUE_GLSL = /* glsl */\`
  uniform sampler2D uBlue;
  float teBN(float j) { return fract((texelFetch(uBlue, ivec2(gl_FragCoord.xy) & ${N - 1}, 0).r * 255. + .5) / 256. + j); }\`;
`;
writeFileSync(new URL('../js/world/toolbox/vegetation/blue-noise.js', import.meta.url), out);
// a quick check: the mean and the share of each quarter (an even ramp)
const q = [0, 0, 0, 0]; for (const v of bytes) q[v >> 6]++;
console.log(`blue-noise.js: ${N}×${N}, quarters ${q.join(' / ')}`);
