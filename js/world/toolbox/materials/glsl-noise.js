import * as THREE from '../../../../vendor/three.js';
// [blocks] Shared GLSL: value noise and fbm on a plane, the one copy every shader includes (the sky domes, the
// endless map's ground). h21: a hash; vn: smooth value noise; fbm: five octaves.
export const NOISE_GLSL = /* glsl */`
float h21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
  return mix(mix(h21(i), h21(i + vec2(1, 0)), f.x), mix(h21(i + vec2(0, 1)), h21(i + vec2(1, 1)), f.x), f.y); }
float fbm(vec2 p) { float a = .5, s = 0.; for (int k = 0; k < 5; k++) { s += a * vn(p); p = p * 2.03 + 17.1; a *= .5; } return s; }
`;

// [review 27 Nov] Sin-free hashes and value noise, the one copy (~14 shaders carried their own). fract(sin(dot(p, k)) *
// 43758.5) loses its bits once the argument is large (GPU sin is only accurate near 0: world metres × 127 is ~1e5),
// so it repeats and correlates far from the origin; these are Dave Hoskins' "hash without sine" (MIT), exact for any
// input. hw21: vec2 → float; hw31: vec3 → float; hw22: vec2 → vec2; vn2 / vn3: smooth value noise on a plane / in
// space (vn2 is exactly the private copies' noise: the same hash and fade). Guarded, so two blocks of one shader can
// both include it. (h21 / vn / fbm above stay as they are: the sky domes and the endless ground draw with them.)
export const HASH_GLSL = /* glsl */`
#ifndef BF_HASH_GLSL
#define BF_HASH_GLSL
float hw21(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float hw31(vec3 p) { p = fract(p * .1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
vec2 hw22(vec2 p) { vec3 q = fract(vec3(p.xyx) * vec3(.1031, .1030, .0973)); q += dot(q, q.yzx + 33.33); return fract((q.xx + q.yz) * q.zy); }
float vn2(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
  return mix(mix(hw21(i), hw21(i + vec2(1., 0.)), f.x), mix(hw21(i + vec2(0., 1.)), hw21(i + 1.), f.x), f.y); }
float vn3(vec3 p) { vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
  return mix(mix(mix(hw31(i), hw31(i + vec3(1, 0, 0)), f.x), mix(hw31(i + vec3(0, 1, 0)), hw31(i + vec3(1, 1, 0)), f.x), f.y),
             mix(mix(hw31(i + vec3(0, 0, 1)), hw31(i + vec3(1, 0, 1)), f.x), mix(hw31(i + vec3(0, 1, 1)), hw31(i + vec3(1, 1, 1)), f.x), f.y), f.z); }
#endif
`;

// [perf] the ground's value noise from a texture: a 256² tile of random values, read with the hardware's bilinear
// filter at the smoothstep-faded position — exactly vn2's noise (other values, the same look), one texture read in place
// of four hashes. The ground shader calls it 30–50 times a pixel (fbm, the vista kit's ribs, ledges, patches…).
export const NOISE_TEX = (() => {
  const N = 256, data = new Uint8Array(N * N * 4);
  let s = 0x2f6b9d1;
  for (let i = 0; i < N * N; i++) { s = (s * 1664525 + 1013904223) >>> 0; data[i * 4] = s >>> 24; data[i * 4 + 3] = 255; }
  const t = new THREE.DataTexture(data, N, N, THREE.RGBAFormat);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = t.minFilter = THREE.LinearFilter; t.generateMipmaps = false;
  t.colorSpace = THREE.NoColorSpace; t.needsUpdate = true;
  return t;
})();
export const TEX_NOISE_GLSL = /* glsl */`
  uniform sampler2D bfNoiseTex;
  float bfTexN(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return texture2D(bfNoiseTex, (i + f + .5) / 256.).r; }
  #define vn2 bfTexN
`;   // (after HASH_GLSL: the code that follows calls vn2 and gets the texture's; bind NOISE_TEX as bfNoiseTex)

// [route-perf C/A, 30 Nov] The route ground's three-octave noise (surfaces.js bfFbm: octaves 1, 2, 4 of the noise above,
// weights .57 / .28 / .15) summed once into a texture: one read where bfFbm made three. The octaves' scales are 2 and 4
// (were 2.07 and 4.13) so the sum tiles over the noise's 256-unit period; 8 texels a unit hold the finest octave's
// smooth fade (two texels a cell). 2048² single channel (4 MB), made on first use. No mipmaps: the ground calls it
// inside branches, where a mipmapped read has no derivatives to go by — the same filtering as NOISE_TEX.
const FBM_RES = 2048, FBM_PER = FBM_RES / 256;
let fbmTex = null;
export function fbmTexture() {
  if (fbmTex) return fbmTex;
  const src = NOISE_TEX.image.data, N = 256, at = (i, j) => src[(((j & 255) * N) + (i & 255)) * 4] / 255;
  const fade = (f) => f * f * (3 - 2 * f);
  // NOISE_TEX's smooth noise at p: the four corners round floor(p), faded (bfTexN's read, done by hand)
  const n = (x, y) => {
    const i = Math.floor(x), j = Math.floor(y), fx = fade(x - i), fy = fade(y - j);
    const a = at(i, j), b = at(i + 1, j), c = at(i, j + 1), d = at(i + 1, j + 1);
    return (a + (b - a) * fx) * (1 - fy) + (c + (d - c) * fx) * fy;
  };
  const data = new Uint8Array(FBM_RES * FBM_RES);
  for (let v = 0; v < FBM_RES; v++) {
    const y = (v + .5) / FBM_PER;
    for (let u = 0; u < FBM_RES; u++) {
      const x = (u + .5) / FBM_PER;
      const s = n(x, y) * .57 + n(x * 2 + 17, y * 2 + 17) * .28 + n(x * 4 - 9, y * 4 - 9) * .15;
      data[v * FBM_RES + u] = Math.max(0, Math.min(255, Math.round(s * 255)));
    }
  }
  const t = new THREE.DataTexture(data, FBM_RES, FBM_RES, THREE.RedFormat, THREE.UnsignedByteType);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = t.minFilter = THREE.LinearFilter; t.generateMipmaps = false;
  t.colorSpace = THREE.NoColorSpace; t.unpackAlignment = 1; t.needsUpdate = true;
  return (fbmTex = t);
}
/** bfFbm(p) as one read of fbmTexture() (bind it as bfFbmTex). The texel centres sit at (k + .5) / 8 units. */
export const FBM_TEX_GLSL = /* glsl */`
  uniform sampler2D bfFbmTex;
  float bfFbm(vec2 p) { return texture2D(bfFbmTex, p / 256.).r; }
`;
