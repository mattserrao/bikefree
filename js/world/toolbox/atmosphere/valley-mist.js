// [sky and atmosphere, 8 Dec 2026] (user chose "C. Valley mist": low mist pooling in valleys, on top of the distance haze)
//
// Where the valleys are: the map's ground sampled on a grid (GRID × GRID over the land's box), and how far each point lies
// below its surroundings — the ground blurred over ~BLUR m minus the ground itself. A valley floor is tens of metres below
// its blurred neighbourhood; a ridge or a plain is not. The post pass (post.js applyAP) marches each pixel's ray through
// a thin layer over that: thicker the deeper the valley, thinning out with height above the ground.
//
//   const map = buildValleyMap((x, z) => world._groundH(x, z), { x0, z0, x1, z1 })
//   map.texture (DataTexture RG half float: r valley depth m, g ground height m), map.box (Vector4 x0, z0, x1, z1)
import * as THREE from '../../../../vendor/three.js';

export function buildValleyMap(groundAt, box, { grid = 256, blurM = 700 } = {}) {
  const N = grid, W = box.x1 - box.x0, D = box.z1 - box.z0, H = new Float32Array(N * N);
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const y = groundAt(box.x0 + (i + .5) / N * W, box.z0 + (j + .5) / N * D);
    H[j * N + i] = Number.isFinite(y) ? y : 0;
  }
  // the neighbourhood: two passes of a separable box blur (close to a Gaussian)
  const r = Math.max(1, Math.round(blurM / (Math.max(W, D) / N))), tmp = new Float32Array(N * N), B = new Float32Array(H);
  const pass = (src, dst, horiz) => {
    for (let a = 0; a < N; a++) {
      let s = 0, n = 0;
      const at = (b) => (horiz ? src[a * N + b] : src[b * N + a]);
      for (let b = -r; b <= r; b++) if (b >= 0 && b < N) { s += at(b); n++; }
      for (let b = 0; b < N; b++) {
        if (horiz) dst[a * N + b] = s / n; else dst[b * N + a] = s / n;
        const out = b - r, inn = b + r + 1;
        if (out >= 0) { s -= at(out); n--; }
        if (inn < N) { s += at(inn); n++; }
      }
    }
  };
  for (let k = 0; k < 2; k++) { pass(B, tmp, true); pass(tmp, B, false); }
  const data = new Uint16Array(N * N * 2);
  for (let k = 0; k < N * N; k++) { data[k * 2] = THREE.DataUtils.toHalfFloat(Math.max(0, B[k] - H[k])); data[k * 2 + 1] = THREE.DataUtils.toHalfFloat(H[k]); }
  const texture = new THREE.DataTexture(data, N, N, THREE.RGFormat, THREE.HalfFloatType);
  texture.minFilter = texture.magFilter = THREE.LinearFilter; texture.wrapS = texture.wrapT = THREE.ClampToEdgeWrapping; texture.needsUpdate = true;
  return { texture, box: new THREE.Vector4(box.x0, box.z0, box.x1, box.z1) };
}
