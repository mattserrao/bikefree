// Canopy sky light: how much of the sky the forest floor still sees through the crowns over it, for every lit surface
// under the woods (user, 3 Dec 2026 — "try 1–4 … only in the CNY map", item 3 of the SmartImposter-WebGPU review,
// Project doc claude/smartimposter-review.md: its geometric-optical canopy model).
//
// The bake (baked-light.js) darkens the sky light only straight under a crown it knows of, and the canopy map round the
// rider (canopy-shade.js) decides the sun; between the crowns of a dense stand the floor stayed as bright as an open
// lawn. Here, as in a geometric-optical model of a stand: the light through it falls as exp(−k·x), x the crown area over
// the ground (each crown's πr² × its leaf density, summed over a cell and spread over its neighbours, ÷ the cell's area).
// A lone tree in a yard: x small, nearly no change; a closed stand: x ≈ 1 or more, its floor well down in sky light.
//
// One small texture: N × N cells of CELL m (3.8 km square) round the camera, re-centred as the camera moves on and redrawn
// a slice a frame (no hitch). R: the sky light's share (0–1). Read by every material the bake patches (bfSkyGap), only
// once a map turns the "canopyLight" effect on (toolbox/effects/canopy-light.js): elsewhere it is 1 and costs a branch.
import * as THREE from '../../../../vendor/three.js';

// ([tree-depth 3 Dec] 256 × 8 m → 384 × 10 m: past the far forest's thinning (thinFar, from ~0.9 km), so the stands'
//  shade — on their floor and on their far cards — reaches as far as the trees are thinned)
export const N = 384;        // cells a side
export const CELL = 10;      // m a cell
const SIZE = N * CELL;       // 3840 m
const MOVE = 320;            // m the camera moves before the map is re-centred

const blank = new THREE.DataTexture(new Uint8Array([255, 0, 0, 255]), 1, 1, THREE.RGBAFormat); blank.needsUpdate = true;
/** Shared uniforms (the bake's patch spreads them into every material it patches). */
export const SKY_GAP = {
  bfSkyTex: { value: blank },
  bfSkyBox: { value: new THREE.Vector4(0, 0, 1 / SIZE, 0) },   // x0, z0, 1/size, on (0/1)
};

/** GLSL: bfSkyGap(world position) → the sky light's share there (1: open sky). Include-guarded. */
export const SKY_GAP_GLSL = /* glsl */`
#ifndef BF_SKY_GAP
#define BF_SKY_GAP
uniform sampler2D bfSkyTex; uniform vec4 bfSkyBox;
float bfSkyGap(vec3 w) {
  if (bfSkyBox.w <= 0.) return 1.;
  vec2 uv = (w.xz - bfSkyBox.xy) * bfSkyBox.z;
  if (uv.x <= 0. || uv.y <= 0. || uv.x >= 1. || uv.y >= 1.) return 1.;
  // (faded out over the map's outer tenth: its edge never shows as a line on a far hillside)
  vec2 e = min(uv, 1. - uv);
  return mix(1., texture2D(bfSkyTex, uv).r, smoothstep(0., .1, min(e.x, e.y)));
}
#endif
`;

/**
 * The gap map. `update(camera, crowns)` each frame: re-centres after the camera has moved MOVE m (or `dirty`), drawing
 * the new map into a back buffer a slice at a time (budgetMs a frame) and swapping it in when complete.
 * crowns(x, z, R) → an iterable of [x, z, r (m), dens (0–1)] near (x, z) — read lazily, a tile at a time.
 * opts: k (how fast the light falls with crown cover), strength (0–1: how much of that loss is applied), floor (the
 * least sky light a closed stand leaves: the sky low in the gaps and the light scattered down through the leaves).
 */
export class CanopyLight {
  constructor({ k = .9, strength = .85, floor = .32 } = {}) {
    this.k = k; this.strength = strength; this.floor = floor;
    this.data = new Uint8Array(N * N * 4).fill(255);
    this.tex = new THREE.DataTexture(this.data, N, N, THREE.RGBAFormat, THREE.UnsignedByteType);
    this.tex.magFilter = THREE.LinearFilter; this.tex.minFilter = THREE.LinearFilter; this.tex.generateMipmaps = false;
    this.tex.flipY = false; this.tex.needsUpdate = true;
    this.acc = new Float32Array(N * N); this.tmp = new Float32Array(N * N); this.back = null;
    this._at = null; this.dirty = true; this._job = null;
    this.stats = { trees: 0, ms: 0, meanCover: 0 };
  }
  attach() { SKY_GAP.bfSkyTex.value = this.tex; SKY_GAP.bfSkyBox.value.w = 1; }
  detach() { if (SKY_GAP.bfSkyTex.value === this.tex) { SKY_GAP.bfSkyTex.value = blank; SKY_GAP.bfSkyBox.value.w = 0; } }
  setVisible(v) { SKY_GAP.bfSkyBox.value.w = v && SKY_GAP.bfSkyTex.value === this.tex ? 1 : 0; }
  dispose() { this.detach(); this.tex.dispose(); }

  update(camera, crowns, budgetMs = 1.5) {
    const c = camera.position;
    if (!this._job && (this.dirty || !this._at || Math.hypot(c.x - this._at.x, c.z - this._at.z) >= MOVE)) {
      this.dirty = false; this._at = { x: c.x, z: c.z };
      this._job = this._draw(c, crowns);
    }
    if (!this._job) return false;
    const t0 = performance.now(), end = t0 + (budgetMs <= 0 ? 1e9 : budgetMs);
    let r;
    do r = this._job.next(end); while (!r.done && performance.now() < end);
    this.stats.ms += performance.now() - t0;
    if (!r.done) return false;
    this._job = null;
    const D = this.data; this.data = this.back; this.back = D;
    this.tex.image.data = this.data; this.tex.needsUpdate = true;
    SKY_GAP.bfSkyBox.value.set(r.value.x0, r.value.z0, 1 / SIZE, SKY_GAP.bfSkyBox.value.w);
    return true;
  }
  /** Draw now, whole (a tool's still frame). */
  flush(camera, crowns) { this.dirty = true; this._job = null; this.update(camera, crowns, 0); }

  *_draw(c, crowns) {
    this.stats = { trees: 0, ms: this.stats.ms, meanCover: 0 };
    const x0 = Math.round(c.x / CELL) * CELL - SIZE / 2, z0 = Math.round(c.z / CELL) * CELL - SIZE / 2;
    const A = this.acc, T = this.tmp; A.fill(0);
    let end = yield, n = 0;
    // 1. each crown's area into the cells it covers: a crown under a cell wide all in its cell; a wider one spread
    //    evenly over the cells its disc's box covers (good to a cell — the blur below rounds it off)
    for (const [x, z, r, dens] of crowns(c.x, c.z, SIZE * .5 + 20)) {
      if ((++n & 511) === 0 && performance.now() > end) end = yield;
      const u = (x - x0) / CELL, v = (z - z0) / CELL;
      if (u < -2 || v < -2 || u > N + 1 || v > N + 1) continue;
      const a = Math.PI * r * r * dens, rc = r / CELL;
      if (rc < .5) { const i = Math.floor(u), j = Math.floor(v); if (i >= 0 && j >= 0 && i < N && j < N) A[j * N + i] += a; continue; }
      const i0 = Math.max(0, Math.floor(u - rc)), i1 = Math.min(N - 1, Math.floor(u + rc)), j0 = Math.max(0, Math.floor(v - rc)), j1 = Math.min(N - 1, Math.floor(v + rc));
      const share = a / ((Math.floor(u + rc) - Math.floor(u - rc) + 1) * (Math.floor(v + rc) - Math.floor(v - rc) + 1));
      for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) A[j * N + i] += share;
    }
    this.stats.trees = n;
    end = yield;
    // 2. a 3 × 3 blur (1-2-1 each way): a stand's edge eases over ~2 cells, and the floor just inside it is already
    //    darker than the lawn just outside, as under real crowns that lean out over their edge
    for (let j = 0; j < N; j++) {
      const o = j * N;
      for (let i = 0; i < N; i++) T[o + i] = (A[o + Math.max(0, i - 1)] + 2 * A[o + i] + A[o + Math.min(N - 1, i + 1)]) * .25;
      if ((j & 31) === 31 && performance.now() > end) end = yield;
    }
    for (let j = 0; j < N; j++) {
      const o = j * N, a = Math.max(0, j - 1) * N, b = Math.min(N - 1, j + 1) * N;
      for (let i = 0; i < N; i++) A[o + i] = (T[a + i] + 2 * T[o + i] + T[b + i]) * .25;
      if ((j & 31) === 31 && performance.now() > end) end = yield;
    }
    // 3. the light through it: exp(−k·x), x the crown area over the ground
    const D = this.back ||= new Uint8Array(N * N * 4), inv = 1 / (CELL * CELL), k = this.k, s = this.strength, fl = this.floor;
    let sum = 0;
    for (let q = 0; q < N * N; q++) {
      const x = A[q] * inv; sum += x;
      const l = Math.max(fl, 1 - s * (1 - Math.exp(-k * x)));
      D[q * 4] = Math.round(l * 255); D[q * 4 + 1] = Math.min(255, Math.round(x * 100)); D[q * 4 + 2] = 0; D[q * 4 + 3] = 255;
      if ((q & 8191) === 8191 && performance.now() > end) end = yield;
    }
    this.stats.meanCover = sum / (N * N);
    return { x0, z0 };
  }
}
