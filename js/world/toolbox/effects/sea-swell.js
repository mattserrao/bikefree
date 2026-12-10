// [Long Valley visual pass, 9 Dec 2026] The sea's swell (user: "rolling swell", "breaking surf on beaches", "calm
// harbour inside the Môle"; photo look only). The main water plane — the sea — moves:
//   - the open sea: three long swell trains from the west-south-west (the Atlantic), their crests sharpened (Gerstner-ish),
//     a little lower far out to sea;
//   - near the shore: the swell turns to face it (its phase follows the distance to the shore), shoals (taller, steeper)
//     and, where the shore is gentle (a beach), breaks: a crest of foam, whitewater running in behind it, a swash lace at
//     the water's edge, the water running a few metres up the sand. Against walls and rock it only lifts and slaps;
//   - calm zones (the harbour inside the Môle: opts.calm, [lat, lon, r0, r1] each) take most of it out.
//
// Where the coast is: a 256² "coast map" around the camera (4 m cells, ~1 km), rebuilt in slices as the camera moves
// (two textures, swapped when one is done): per cell the signed distance to the shore (m, + at sea), the depth, the
// calm and the beach (a gentle shore). The water plane is rebuilt as a fine 4 m grid ±320 m round its centre (one
// geometry with the far plane round it: no new draw), displaced in its vertex shader; the shading (normals, foam) uses
// the same function per pixel, out to the horizon.
//
// The shader code lives in SWELL_GLSL, chained into the water material's patch (water-surface.js) with the SWELL
// uniforms: off (uSwellOn 0) on every other map and the default look. world.seaHeightAt(x, z) gives the same height on
// the CPU (boats).
//   "effects": { "seaSwell": { "photoOnly": true, "calm": [[lat, lon, r0, r1], …] } }
import * as THREE from '../../../../vendor/three.js';

const N = 256, CELL = 4, HALF = N * CELL / 2;         // the coast map: 1024 m square
const GRID = 160, GCELL = 4, GHALF = GRID * GCELL / 2; // the water's fine grid: ±320 m
const RECENTRE = 220;                                  // m the camera moves from the map's centre before it's rebuilt
const ROWS_PER_SLICE = 64;

/** The swell's uniforms (shared by the water material's patch: water-surface.js). */
export const SWELL = {
  tCoast: { value: null }, uCoastBox: { value: new THREE.Vector4(0, 0, 1, 1) }, uSwellOn: { value: 0 },
  uSeaY: { value: 0 }, uSwellAmp: { value: 1 }, uGridC: { value: new THREE.Vector3() },
};

// The trains: direction (toward where they travel), wavelength m, amplitude m, sharpness. (From the WSW, the coast lies E.)
const TRAINS = [[0.93, 0.37, 64, 0.34, 0.55], [0.82, 0.57, 39, 0.2, 0.5], [0.98, -0.2, 23, 0.09, 0.4]];
const G = 9.81;

export const SWELL_GLSL = /* glsl */`
uniform sampler2D tCoast; uniform vec4 uCoastBox; uniform float uSwellOn, uSeaY, uSwellAmp; uniform vec3 uGridC;
// the coast here: r signed distance to the shore (m, + at sea), g depth, b calm, a beach; far from the map: open sea
vec4 bfCoast(vec2 p) {
  vec2 uv = (p - uCoastBox.xy) / (uCoastBox.zw - uCoastBox.xy);
  vec4 open = vec4(400., 30., 0., 0.);
  // (an explicit level, read unconditionally: no gradient inside a branch — Windows' shader compiler, Intel GPUs)
  vec4 c = textureLod(tCoast, clamp(uv, 0., 1.), 0.);
  float e = smoothstep(.5, .46, max(abs(uv.x - .5), abs(uv.y - .5)));   // (the map's edge eases to the open sea; 0 outside it)
  return mix(open, c, e);
}
// one train: height and its slope (d/dx, d/dz), crests sharpened by k
vec3 bfTrain(vec2 p, vec2 d, float L, float a, float sh, float t) {
  float k = 6.2831853 / L, w = sqrt(9.81 * k), ph = dot(p, d) * k - w * t;
  float s = sin(ph), c = cos(ph);
  float q = .5 + .5 * s, h = a * (2. * pow(q, 1. + sh) - 1.);                  // (peaked crests, flat troughs)
  float dh = a * 2. * (1. + sh) * pow(max(q, 1e-4), sh) * .5 * c * k;
  return vec3(h, d * dh);
}
// the swell at p: (height above the sea's level, slope x, slope z, foam 0–1)
vec4 bfSwell(vec2 p, float t) {
  vec4 c = bfCoast(p);
  float dist = c.r, calm = c.b, beach = c.a;
  // the shore's direction (toward the sea): the distance field's gradient
  vec2 e = vec2(3., 0.);
  vec2 gd = vec2(bfCoast(p + e.xy).r - bfCoast(p - e.xy).r, bfCoast(p + e.yx).r - bfCoast(p - e.yx).r) / 6.;
  float far = mix(.75, 1., smoothstep(900., 250., dist));                         // (a little lower far out to sea)
  vec3 s = (bfTrain(p, vec2(${TRAINS[0][0]}, ${TRAINS[0][1]}), ${TRAINS[0][2]}., ${TRAINS[0][3]}, ${TRAINS[0][4]}, t)
          + bfTrain(p, vec2(${TRAINS[1][0]}, ${TRAINS[1][1]}), ${TRAINS[1][2]}., ${TRAINS[1][3]}, ${TRAINS[1][4]}, t)
          + bfTrain(p, vec2(${TRAINS[2][0]}, ${TRAINS[2][1]}), ${TRAINS[2][2]}., ${TRAINS[2][3]}, ${TRAINS[2][4]}, t)) * far;
  // near the shore: the swell turns to it, its phase from the distance (crests run in toward 0)
  float nearK = smoothstep(90., 35., dist);
  float L = mix(30., 18., smoothstep(40., 8., dist)), k = 6.2831853 / L;           // (shorter as it shoals)
  float ph = dist * 6.2831853 / 26. + t * 1.15 + .35 * sin(p.x * .021 + p.y * .017);   // (a gentle wobble along the shore)
  float q = .5 + .5 * sin(ph);
  float shoal = smoothstep(80., 12., dist);
  float brk = beach * smoothstep(16., 6., dist);                                    // (broken: whitewater, lower)
  float sh = mix(1.5, 4., shoal);
  float hb = (pow(q, sh) * 2. - .6) * mix(.32, .62, shoal) * (1. - .55 * brk);
  float dhb = 2. * sh * pow(max(q, 1e-4), sh - 1.) * .5 * cos(ph) * (6.2831853 / 26.) * mix(.32, .62, shoal) * (1. - .55 * brk);
  // walls and rock: no breaking, a gentler lift (the water slaps)
  float soft = mix(.55, 1., beach);
  vec3 b = vec3(hb * soft, gd * dhb * soft);
  s = mix(s, b, nearK);
  // over the sand: the run-up thins to nothing a few metres in; the harbour stays calm
  float amp = smoothstep(-1.5, 3., dist) * (1. - .92 * calm) * uSwellAmp;
  s *= amp;
  // foam: the breaking crest, the whitewater behind it, the swash at the edge (beaches); a ring of it on walls and rock
  float crest = smoothstep(.8, .97, q) * smoothstep(26., 15., dist) * smoothstep(3., 9., dist) * (.6 + .4 * sin(p.x * .07 - p.y * .05 + t * .3));
  float white = smoothstep(.35, .95, q) * smoothstep(13., 2., dist) * smoothstep(-2., 1., dist) * .8;
  float swash = smoothstep(1.4, 0., abs(dist - .3 - .9 * sin(t * .9 + p.x * .05 + p.y * .03))) * (.55 + .45 * sin(p.x * .19 + p.y * .23));
  float foam = beach * max(crest, max(white * .8, swash)) + (1. - beach) * smoothstep(3.5, 0., dist) * smoothstep(-2., 0., dist) * smoothstep(.45, 1., q) * .8;
  foam *= (1. - .85 * calm);
  return vec4(s, foam) * step(.5, uSwellOn);
}`;

/** The same swell on the CPU (boats on it): height above the sea's level at (x, z), t s. */
function swellHeight(map, x, z, t) {
  const c = map ? map.sample(x, z) : [400, 30, 0, 0];
  const [dist, , calm, beach] = c;
  const far = mix(.75, 1, ss(900, 250, dist));
  let h = 0;
  for (const [dx, dz, L, a, sh] of TRAINS) {
    const k = 2 * Math.PI / L, w = Math.sqrt(G * k), q = .5 + .5 * Math.sin((x * dx + z * dz) * k - w * t);
    h += a * (2 * Math.pow(q, 1 + sh) - 1);
  }
  h *= far;
  const nearK = ss(90, 35, dist), q = .5 + .5 * Math.sin(dist * 2 * Math.PI / 26 + t * 1.15 + .35 * Math.sin(x * .021 + z * .017));
  const shoal = ss(80, 12, dist), brk = beach * ss(16, 6, dist), sh = mix(1.5, 4, shoal);
  const hb = (Math.pow(q, sh) * 2 - .6) * mix(.32, .62, shoal) * (1 - .55 * brk) * mix(.55, 1, beach);
  h = mix(h, hb, nearK);
  return h * ss(-1.5, 3, dist) * (1 - .92 * calm);
}
const mix = (a, b, t) => a + (b - a) * t;
const ss = (a, b, v) => { const t = Math.max(0, Math.min(1, (v - a) / (b - a))); return t * t * (3 - 2 * t); };

/** The fine water grid (±GHALF at GCELL) and the far plane round it out to ±outer, one geometry (y up, at 0). */
export function seaGeometry(outer) {
  const pos = [], idx = [], n1 = GRID + 1;
  for (let j = 0; j <= GRID; j++) for (let i = 0; i <= GRID; i++) pos.push(-GHALF + i * GCELL, 0, -GHALF + j * GCELL);
  for (let j = 0; j < GRID; j++) for (let i = 0; i < GRID; i++) {
    const a = j * n1 + i, b = a + 1, c = a + n1, d = c + 1;
    idx.push(a, c, b, b, c, d);
  }
  // the far plane: a frame of four quads from the grid's edge out (the grid's edge stays flat: no cracks)
  const o = pos.length / 3, g = GHALF, R = outer;
  pos.push(-R, 0, -R, R, 0, -R, R, 0, R, -R, 0, R, -g, 0, -g, g, 0, -g, g, 0, g, -g, 0, g);
  const q = (a, b, c, d) => idx.push(o + a, o + d, o + b, o + b, o + d, o + c);
  q(0, 1, 5, 4); q(1, 2, 6, 5); q(2, 3, 7, 6); q(3, 0, 4, 7);
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('normal', new THREE.Float32BufferAttribute(new Array(pos.length).fill(0).map((_, k) => (k % 3 === 1 ? 1 : 0)), 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(new Array(pos.length / 3 * 2).fill(0), 2));
  geo.setIndex(idx);
  geo.boundingSphere = new THREE.Sphere(new THREE.Vector3(), R * 1.5);
  return geo;
}

/** A coast map's builder: the cells' raw data in slices, then the distance field and the texture. */
class CoastMap {
  constructor(world, calm) {
    this.world = world; this.calm = calm;
    this.tex = [0, 1].map(() => {
      const t = new THREE.DataTexture(new Uint16Array(N * N * 4), N, N, THREE.RGBAFormat, THREE.HalfFloatType);
      t.minFilter = t.magFilter = THREE.LinearFilter; t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; return t;
    });
    this.front = -1; this.job = null; this.cx = this.cz = null;
    this.h = new Float32Array(N * N); this.data = [new Float32Array(N * N * 4), new Float32Array(N * N * 4)];
  }
  /** start a build centred on (cx, cz) */
  start(cx, cz) { this.job = { cx: Math.round(cx / CELL) * CELL, cz: Math.round(cz / CELL) * CELL, row: 0 }; }
  /** some rows (or the whole build when all) — true when a new map went up */
  step(all = false) {
    const J = this.job; if (!J) return false;
    const w = this.world, x0 = J.cx - HALF, z0 = J.cz - HALF;
    const end = all ? N : Math.min(N, J.row + ROWS_PER_SLICE);
    for (let j = J.row; j < end; j++) for (let i = 0; i < N; i++) {
      const x = x0 + (i + .5) * CELL, z = z0 + (j + .5) * CELL;
      let h = w.ground?.at ? w.ground.at(x, z) : w._groundH(x, z);
      const f = w.cut?.fill?.(x, z); if (f > h) h = f;
      // (an upper pool's water is land to the sea)
      if (w.poolAt(x, z) > w.seaLevel + .5) h = Math.max(h, 5);
      this.h[j * N + i] = Number.isFinite(h) ? h : 5;
    }
    J.row = end;
    if (J.row < N) return false;
    this._finish(J); this.job = null; return true;
  }
  _finish(J) {
    const H = this.h, sea = this.world.seaLevel, wet = new Uint8Array(N * N);
    for (let k = 0; k < N * N; k++) wet[k] = H[k] < sea + .1 ? 1 : 0;
    // the distance to the other side (chamfer 3-4, then scaled to metres), both ways
    const dist = (inside) => {
      const D = new Float32Array(N * N), BIG = 1e6;
      for (let k = 0; k < N * N; k++) D[k] = wet[k] === inside ? BIG : 0;
      const f = (k, o, c) => { const v = D[o] + c; if (v < D[k]) D[k] = v; };
      for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
        const k = j * N + i; if (!D[k]) continue;
        if (i > 0) f(k, k - 1, 3); if (j > 0) { f(k, k - N, 3); if (i > 0) f(k, k - N - 1, 4); if (i < N - 1) f(k, k - N + 1, 4); }
      }
      for (let j = N - 1; j >= 0; j--) for (let i = N - 1; i >= 0; i--) {
        const k = j * N + i; if (!D[k]) continue;
        if (i < N - 1) f(k, k + 1, 3); if (j < N - 1) { f(k, k + N, 3); if (i < N - 1) f(k, k + N + 1, 4); if (i > 0) f(k, k + N - 1, 4); }
      }
      for (let k = 0; k < N * N; k++) D[k] = Math.min(D[k], BIG) * CELL / 3;
      return D;
    };
    const dSea = dist(1), dLand = dist(0);
    // the land's slope near the shore (a beach: gentle), blurred out over the water a little
    const slope = new Float32Array(N * N), wgt = new Float32Array(N * N);
    for (let j = 1; j < N - 1; j++) for (let i = 1; i < N - 1; i++) {
      const k = j * N + i; if (wet[k] || dLand[k] > 26) continue;
      slope[k] = H[k] < sea + 2.2 ? 0 : 1; wgt[k] = dLand[k] <= 16 ? 1 : 0; if (!wgt[k]) slope[k] = 0;
    }
    const blur = (A, Wt, r) => {
      const t = new Float32Array(N * N), tw = new Float32Array(N * N), o = new Float32Array(N * N), ow = new Float32Array(N * N);
      for (let j = 0; j < N; j++) { let s = 0, n = 0; for (let i = -r; i < N + r; i++) { const a = i + r, b = i - r - 1; if (a < N && a >= 0) { s += A[j * N + a]; n += Wt[j * N + a]; } if (b >= 0 && b < N) { s -= A[j * N + b]; n -= Wt[j * N + b]; } if (i >= 0 && i < N) { t[j * N + i] = s; tw[j * N + i] = n; } } }
      for (let i = 0; i < N; i++) { let s = 0, n = 0; for (let j = -r; j < N + r; j++) { const a = j + r, b = j - r - 1; if (a < N && a >= 0) { s += t[a * N + i]; n += tw[a * N + i]; } if (b >= 0 && b < N) { s -= t[b * N + i]; n -= tw[b * N + i]; } if (j >= 0 && j < N) { o[j * N + i] = s; ow[j * N + i] = n; } } }
      return [o, ow];
    };
    const [sB, wB] = blur(slope, wgt, 6);
    // the signed distance smoothed over ~12 m (the drawn shore's steps don't print into the foam)
    const SD = new Float32Array(N * N), one = new Float32Array(N * N).fill(1);
    for (let k = 0; k < N * N; k++) SD[k] = wet[k] ? dSea[k] - CELL / 2 : -(dLand[k] - CELL / 2);
    const [sdB, sdW] = blur(SD, one, 3);
    const D = this.data[this.front === 0 ? 1 : 0], x0 = J.cx - HALF, z0 = J.cz - HALF;
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
      const k = j * N + i, x = x0 + (i + .5) * CELL, z = z0 + (j + .5) * CELL;
      const sd = Math.abs(SD[k]) < 40 ? sdB[k] / sdW[k] : SD[k];
      const sl = wB[k] > .5 ? sB[k] / wB[k] : 1;
      let calm = 0;
      for (const c of this.calm) { const d = Math.hypot(x - c.x, z - c.z); calm = Math.max(calm, ss(c.r1, c.r0, d)); }
      D[k * 4] = Math.max(-64, Math.min(1200, sd)); D[k * 4 + 1] = Math.max(0, Math.min(60, sea - H[k]));
      D[k * 4 + 2] = calm; D[k * 4 + 3] = 1 - ss(.25, .65, sl);
    }
    const back = this.front === 0 ? 1 : 0, tex = this.tex[back], T = tex.image.data;
    for (let k = 0; k < N * N * 4; k++) T[k] = THREE.DataUtils.toHalfFloat(D[k]);
    tex.needsUpdate = true;
    this.front = back; this.cx = J.cx; this.cz = J.cz;
  }
  get texture() { return this.front < 0 ? null : this.tex[this.front]; }
  /** the cell values at (x, z): [dist, depth, calm, beach] (bilinear) */
  sample(x, z) {
    if (this.front < 0) return [400, 30, 0, 0];
    const D = this.data[this.front], u = (x - (this.cx - HALF)) / CELL - .5, v = (z - (this.cz - HALF)) / CELL - .5;
    if (u < 0 || v < 0 || u >= N - 1 || v >= N - 1) return [400, 30, 0, 0];
    const i = Math.floor(u), j = Math.floor(v), fu = u - i, fv = v - j, out = [0, 0, 0, 0];
    for (let c = 0; c < 4; c++) {
      const a = D[(j * N + i) * 4 + c], b = D[(j * N + i + 1) * 4 + c], d = D[((j + 1) * N + i) * 4 + c], e = D[((j + 1) * N + i + 1) * 4 + c];
      out[c] = mix(mix(a, b, fu), mix(d, e, fu), fv);
    }
    return out;
  }
  dispose() { for (const t of this.tex) t.dispose(); }
}

export const seaSwell = {
  install(world, opts = {}) {
    if (opts.photoOnly && !world.photo) return null;
    let map = null, geoSwapped = false, t0 = 0;
    const calmLL = opts.calm || [];
    const handle = {
      tick(t) {
        t0 = t;
        if (!world.water || !world.ground || !world.proj) return;
        if (!map) {
          world.seaLevel ??= (world.waterY ?? 0.35) - .35;
          map = new CoastMap(world, calmLL.map(([la, lo, r0, r1]) => { const p = world.proj.toLocal(la, lo); return { x: p.x, z: p.z, r0, r1 }; }));
          world.seaHeightAt = (x, z) => swellHeight(map, x, z, t0); world._seaMap = map;
        }
        if (!geoSwapped) {
          const old = world.water.geometry, outer = old.parameters?.width ? old.parameters.width / 2 : 10400;
          world.water.geometry = seaGeometry(outer); old.dispose(); geoSwapped = true;
          world.water.frustumCulled = false;
        }
        const c = world.camera.position;
        if (!map.job && (map.cx == null || Math.max(Math.abs(c.x - map.cx), Math.abs(c.z - map.cz)) > RECENTRE)) map.start(c.x, c.z);
        if (map.step(map.front < 0)) {
          SWELL.tCoast.value = map.texture;
          SWELL.uCoastBox.value.set(map.cx - HALF, map.cz - HALF, map.cx + HALF, map.cz + HALF);
          SWELL.uSwellOn.value = 1;
        }
        SWELL.uSeaY.value = world.waterY;
        SWELL.uGridC.value.copy(world.water.position);
      },
      /** a still: the map for the camera now */
      prepare() { if (map?.job) map.step(true); },
      dispose() { SWELL.uSwellOn.value = 0; SWELL.tCoast.value = null; map?.dispose(); if (world.seaHeightAt) delete world.seaHeightAt; },
    };
    return handle;
  },
};
