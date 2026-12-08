// [sky and atmosphere, 8 Dec 2026] (user: "move forward with sky and atmosphere upgrades … best practices for Three.js";
// chose A — one atmosphere model — and C — valley mist — with a partly cloudy, more dramatic sky)
//
// One atmosphere for the sky, the sun's light, the ambient light (the environment is captured from the sky) and the
// distance haze, after Hillaire, "A Scalable and Production Ready Sky and Atmosphere Rendering Technique" (EGSR 2020):
// Earth's air as Rayleigh (molecules), Mie (aerosols) and ozone, and three small tables —
//   - transmittance:        how much sunlight survives from a height, along a direction, to the top of the air;
//   - multiple scattering:  the light scattered more than once, per height, for the sun's angle (Hillaire's Ψms);
//   - sky view:             the sky's radiance seen from the camera's height, by direction (azimuth from the sun, elevation);
//   - aerial perspective:   the light the air adds between the camera and a point, and how much of the point shows through,
//                           by direction and distance (a small 3D texture the post pass reads per pixel).
// Long Valley's sun is fixed, so the first two are made once; the last two when the camera's height has moved ~60 m.
// Computed in JavaScript (a few ms; no render targets, no float-texture extensions): half-float textures, filtered.
// The air is flat over the map (no curvature: the map is tens of km, the air's scale heights 1.2 and 8 km).
//
// Units: radiance for a sun of irradiance 1 (white); the caller scales by its sun's intensity, so the sky, the haze
// and the lit ground share one exposure.
//
//   const atmo = new AtmosphereModel({ sunDir, haze })      sunDir: world direction toward the sun (y up)
//   atmo.update(cameraHeightM)  → true when the sky and haze tables were remade
//   atmo.skyTexture (DataTexture: u azimuth from the sun 0…π, v elevation, folded toward the horizon)
//   atmo.apTexture (Data3DTexture: u azimuth, v elevation, w √(distance / AP_MAX)) rgb in-scatter, a transmittance
//   atmo.sunColor (THREE.Color: the sunlight that reaches the camera's height, its largest channel 1), atmo.sunK
//   atmo.horizon (THREE.Color: the sky's mean colour just above the horizon), atmo.zenith
import * as THREE from '../../../../vendor/three.js';

// Earth (per metre): Bruneton / Hillaire's reference values
const RAY = [5.802e-6, 13.558e-6, 33.1e-6], RAY_H = 8000;
const MIE_S = 3.996e-6, MIE_E = 4.44e-6, MIE_H = 1200, MIE_G = .8;
const OZO = [.65e-6, 1.881e-6, .085e-6];
const TOP = 80000;   // (the air's top for the integrals: past it, nothing left that shows)
export const AP_MAX = 40000;   // the aerial perspective's reach (m)
const SKY_W = 48, SKY_H = 64, AP_A = 16, AP_E = 24, AP_D = 32;

const ozone = (h) => Math.max(0, 1 - Math.abs(h - 25000) / 15000);
function extinction(h, mie, out) {
  const r = Math.exp(-h / RAY_H), m = Math.exp(-h / MIE_H) * mie, o = ozone(h);
  out[0] = RAY[0] * r + MIE_E * m + OZO[0] * o; out[1] = RAY[1] * r + MIE_E * m + OZO[1] * o; out[2] = RAY[2] * r + MIE_E * m + OZO[2] * o;
  return out;
}
const phaseR = (mu) => 3 / (16 * Math.PI) * (1 + mu * mu);
function phaseM(mu, g = MIE_G) {   // Cornette-Shanks
  const g2 = g * g;
  return 3 / (8 * Math.PI) * ((1 - g2) * (1 + mu * mu)) / ((2 + g2) * Math.pow(Math.max(1e-4, 1 + g2 - 2 * g * mu), 1.5));
}

export class AtmosphereModel {
  /** sunDir: toward the sun (world, y up). haze: the aerosols × Earth's (1 a clear day; Long Valley's hazy summer ~1.6). */
  constructor({ sunDir, haze = 1.6, groundAlbedo = .12 } = {}) {
    this.sunDir = sunDir.clone().normalize(); this.mie = haze; this.albedo = groundAlbedo;
    this.sunColor = new THREE.Color(1, 1, 1); this.sunK = 1;
    this.horizon = new THREE.Color(); this.zenith = new THREE.Color();
    this._e = [0, 0, 0];
    this._buildTransmittance();
    this._buildMulti();
    this.skyTexture = null; this.apTexture = null; this._h = null;
  }

  // ---- transmittance: T(h, μ) to the top (0 when the ray meets the ground), 64 × 32 (μ, h)
  _buildTransmittance() {
    const NM = 64, NH = 32, T = this._T = new Float32Array(NM * NH * 3), e = this._e;
    this._TN = [NM, NH];
    for (let j = 0; j < NH; j++) {
      const h = (j / (NH - 1)) ** 2 * TOP;
      for (let i = 0; i < NM; i++) {
        const mu = i / (NM - 1) * 2 - 1, k = (j * NM + i) * 3;
        if (mu < -.02 && h < 60000) { T[k] = T[k + 1] = T[k + 2] = 0; continue; }   // (into the ground: a flat earth's far horizon)
        const len = mu > .01 ? (TOP - h) / mu : 400000, n = 40, dt = len / n;
        let o0 = 0, o1 = 0, o2 = 0;
        for (let s = 0; s < n; s++) {
          const y = h + mu * dt * (s + .5); if (y > TOP) break;
          extinction(Math.max(0, y), this.mie, e); o0 += e[0] * dt; o1 += e[1] * dt; o2 += e[2] * dt;
        }
        T[k] = Math.exp(-o0); T[k + 1] = Math.exp(-o1); T[k + 2] = Math.exp(-o2);
      }
    }
  }
  /** The transmittance from height h toward direction cosine μ (bilinear in the table). */
  trans(h, mu, out) {
    const [NM, NH] = this._TN, T = this._T;
    const fi = (Math.max(-1, Math.min(1, mu)) + 1) / 2 * (NM - 1), fj = Math.sqrt(Math.max(0, Math.min(1, h / TOP))) * (NH - 1);
    const i0 = Math.min(NM - 2, Math.floor(fi)), j0 = Math.min(NH - 2, Math.floor(fj)), a = fi - i0, b = fj - j0;
    for (let c = 0; c < 3; c++) {
      const v00 = T[(j0 * NM + i0) * 3 + c], v10 = T[(j0 * NM + i0 + 1) * 3 + c], v01 = T[((j0 + 1) * NM + i0) * 3 + c], v11 = T[((j0 + 1) * NM + i0 + 1) * 3 + c];
      out[c] = (v00 * (1 - a) + v10 * a) * (1 - b) + (v01 * (1 - a) + v11 * a) * b;
    }
    return out;
  }

  // ---- multiple scattering: Ψms(h) for the sun's angle (Hillaire §5.5), 32 heights
  _buildMulti() {
    const NH = 32, M = this._M = new Float32Array(NH * 3), sunMu = this.sunDir.y, e = this._e, tS = [0, 0, 0], tv = [0, 0, 0];
    const dirs = []; for (let k = 0; k < 64; k++) { const z = 1 - 2 * (k + .5) / 64, r = Math.sqrt(1 - z * z), a = k * 2.39996; dirs.push([r * Math.cos(a), z, r * Math.sin(a)]); }
    for (let j = 0; j < NH; j++) {
      const h0 = (j / (NH - 1)) ** 2 * TOP;
      const L2 = [0, 0, 0], F = [0, 0, 0];
      for (const d of dirs) {
        const mu = d[1], len = mu > .01 ? (TOP - h0) / mu : mu < -.01 ? Math.min(h0 / -mu, 400000) : 200000, n = 20, dt = len / n;
        let o0 = 0, o1 = 0, o2 = 0;
        for (let s = 0; s < n; s++) {
          const y = Math.max(0, h0 + mu * dt * (s + .5));
          const r = Math.exp(-y / RAY_H), m = Math.exp(-y / MIE_H) * this.mie;
          extinction(y, this.mie, e);
          const T0 = Math.exp(-o0), T1 = Math.exp(-o1), T2 = Math.exp(-o2);
          this.trans(y, sunMu, tS);
          const sc = [RAY[0] * r + MIE_S * m, RAY[1] * r + MIE_S * m, RAY[2] * r + MIE_S * m];
          const ph = 1 / (4 * Math.PI);   // (isotropic, as Hillaire assumes for the higher orders)
          for (let c = 0; c < 3; c++) {
            const Tc = c ? (c === 1 ? T1 : T2) : T0, ex = e[c];
            const segT = Math.exp(-ex * dt), integ = (1 - segT) / Math.max(ex, 1e-12);
            L2[c] += Tc * sc[c] * tS[c] * ph * integ / 64 * 4 * Math.PI;
            F[c] += Tc * sc[c] * integ / 64;
          }
          o0 += e[0] * dt; o1 += e[1] * dt; o2 += e[2] * dt;
        }
        // (the ground's bounce, where the ray meets it)
        if (mu < -.01) { this.trans(0, sunMu, tS); for (let c = 0; c < 3; c++) { const Tc = Math.exp(-[o0, o1, o2][c]); L2[c] += Tc * tS[c] * Math.max(0, sunMu) * this.albedo / Math.PI / 64 * 4 * Math.PI * (1 / (4 * Math.PI)); } }
      }
      void tv;
      for (let c = 0; c < 3; c++) M[j * 3 + c] = L2[c] / Math.max(1e-4, 1 - F[c]);
    }
  }
  _multi(h, out) {
    const M = this._M, f = Math.sqrt(Math.max(0, Math.min(1, h / TOP))) * 31, j = Math.min(30, Math.floor(f)), a = f - j;
    for (let c = 0; c < 3; c++) out[c] = M[j * 3 + c] * (1 - a) + M[(j + 1) * 3 + c] * a;
    return out;
  }

  /** Light along a ray from height h0, direction d (unit, y up), out to `len` m: in-scatter (rgb) and transmittance. */
  _march(h0, d, len, n, ins, T, slices = null, sliceAt = null) {
    const sun = this.sunDir, mu = d[0] * sun.x + d[1] * sun.y + d[2] * sun.z, pR = phaseR(mu), pM = phaseM(mu), e = this._e, tS = [0, 0, 0], ms = [0, 0, 0];
    let o0 = 0, o1 = 0, o2 = 0, l0 = 0, l1 = 0, l2 = 0, t = 0, si = 0;
    for (let s = 0; s < n; s++) {
      const t1 = len * ((s + 1) / n) ** 1.6, dt = t1 - t, tm = t + dt * .5;   // (finer near the camera)
      const y = h0 + d[1] * tm;
      if (y < 0) { t = t1; continue; }
      const r = Math.exp(-y / RAY_H), m = Math.exp(-y / MIE_H) * this.mie;
      extinction(y, this.mie, e);
      this.trans(y, sun.y, tS); this._multi(y, ms);
      for (let c = 0; c < 3; c++) {
        const ex = e[c], Tc = Math.exp(-(c ? (c === 1 ? o1 : o2) : o0));
        const sR = RAY[c] * r, sM = MIE_S * m;
        const S = (sR * pR + sM * pM) * tS[c] + (sR + sM) * ms[c];
        const segT = Math.exp(-ex * dt), integ = (1 - segT) / Math.max(ex, 1e-12);
        const v = Tc * S * integ;
        if (c === 0) l0 += v; else if (c === 1) l1 += v; else l2 += v;
      }
      o0 += e[0] * dt; o1 += e[1] * dt; o2 += e[2] * dt; t = t1;
      // (the aerial perspective's slices: the running totals where each slice's distance is passed)
      if (slices) while (si < sliceAt.length && sliceAt[si] <= t + 1e-3) { const k = si * 4; slices[k] = l0; slices[k + 1] = l1; slices[k + 2] = l2; slices[k + 3] = Math.exp(-(o0 + o1 * 2 + o2) / 4); si++; }
    }
    if (slices) while (si < sliceAt.length) { const k = si * 4; slices[k] = l0; slices[k + 1] = l1; slices[k + 2] = l2; slices[k + 3] = Math.exp(-(o0 + o1 * 2 + o2) / 4); si++; }
    ins[0] = l0; ins[1] = l1; ins[2] = l2; T[0] = Math.exp(-o0); T[1] = Math.exp(-o1); T[2] = Math.exp(-o2);
  }

  /** The direction for a table's (azimuth from the sun 0…1 → 0…π, v → elevation, folded toward the horizon). */
  _dir(u, v, out) {
    const az = u * Math.PI, s = v * 2 - 1, el = Math.sign(s) * s * s * Math.PI / 2;
    const sa = Math.atan2(this.sunDir.z, this.sunDir.x), a = sa + az, ce = Math.cos(el);
    out[0] = Math.cos(a) * ce; out[1] = Math.sin(el); out[2] = Math.sin(a) * ce;
    return out;
  }

  /**
   * Remake the sky and haze tables for the camera's height (m) once it has moved ~60 m: true when new tables are in.
   * The first time all at once; after that a little each call (`budgetMs`: the tables take ~80 ms — at once, a hitch on
   * every climb), the old tables shown until the new ones are done.
   */
  update(h, budgetMs = 2) {
    h = Math.max(0, h);
    if (!this._job && (this._h == null || Math.abs(h - this._h) >= 60)) { this._job = this._tables(h); if (this._h == null) budgetMs = Infinity; this._h = h; }
    if (!this._job) return false;
    const t0 = performance.now();
    for (;;) { const r = this._job.next(); if (r.done) { this._job = null; return true; } if (performance.now() - t0 > budgetMs) return false; }
  }
  *_tables(h) {
    const d = [0, 0, 0], ins = [0, 0, 0], T = [0, 0, 0];
    // the sky view: 48 × 64
    const sky = new Float32Array(SKY_W * SKY_H * 4);
    let hz = [0, 0, 0], hn = 0, zn = [0, 0, 0];
    for (let j = 0; j < SKY_H; j++) for (let i = 0; i < SKY_W; i++) {
      const u = i / (SKY_W - 1), v = j / (SKY_H - 1); this._dir(u, v, d);
      const dy = Math.max(d[1], -1), len = dy > .002 ? Math.min((TOP - h) / dy, 600000) : dy < -.002 ? Math.min(h / -dy, 200000) : 300000;
      this._march(h, [d[0], Math.max(dy, -1), d[2]], len, 36, ins, T);
      const k = (j * SKY_W + i) * 4; sky[k] = ins[0]; sky[k + 1] = ins[1]; sky[k + 2] = ins[2]; sky[k + 3] = 1;
      if (d[1] > .01 && d[1] < .08) { hz[0] += ins[0]; hz[1] += ins[1]; hz[2] += ins[2]; hn++; }
      if (j === SKY_H - 1) { zn[0] += ins[0] / SKY_W; zn[1] += ins[1] / SKY_W; zn[2] += ins[2] / SKY_W; }
      if ((i & 7) === 7) yield;
    }
    const hzc = [hz[0] / hn, hz[1] / hn, hz[2] / hn], znc = zn.slice();
    // the aerial perspective: 16 × 24 × 32 (azimuth, elevation, √distance)
    const sliceAt = []; for (let k = 0; k < AP_D; k++) sliceAt.push(((k + 1) / AP_D) ** 2 * AP_MAX);
    const ap = new Float32Array(AP_A * AP_E * AP_D * 4), sl = new Float32Array(AP_D * 4);
    for (let j = 0; j < AP_E; j++) for (let i = 0; i < AP_A; i++) {
      this._dir(i / (AP_A - 1), j / (AP_E - 1), d);
      this._march(h, d, AP_MAX, 48, ins, T, sl, sliceAt);
      for (let k = 0; k < AP_D; k++) { const o = ((k * AP_E + j) * AP_A + i) * 4, q = k * 4; ap[o] = sl[q]; ap[o + 1] = sl[q + 1]; ap[o + 2] = sl[q + 2]; ap[o + 3] = sl[q + 3]; }
      if ((i & 1) === 1) yield;
    }
    this.horizon.setRGB(...hzc); this.zenith.setRGB(...znc);
    // the sun's light at the camera
    this.trans(h, this.sunDir.y, T);
    const mx = Math.max(T[0], T[1], T[2]); this.sunColor.setRGB(T[0] / mx, T[1] / mx, T[2] / mx); this.sunK = mx;
    // the textures (half float, filtered); w of the aerial perspective's: slice k holds the distance ((k + 1) / N)² × MAX,
    // so the shader's w = √(dist / MAX) − ½ / N
    const half = (src) => { const o = new Uint16Array(src.length); for (let k = 0; k < src.length; k++) o[k] = THREE.DataUtils.toHalfFloat(src[k]); return o; };
    if (!this.skyTexture) {
      this.skyTexture = new THREE.DataTexture(half(sky), SKY_W, SKY_H, THREE.RGBAFormat, THREE.HalfFloatType);
      this.skyTexture.minFilter = this.skyTexture.magFilter = THREE.LinearFilter; this.skyTexture.wrapS = this.skyTexture.wrapT = THREE.ClampToEdgeWrapping;
      this.apTexture = new THREE.Data3DTexture(half(ap), AP_A, AP_E, AP_D); this.apTexture.format = THREE.RGBAFormat; this.apTexture.type = THREE.HalfFloatType;
      this.apTexture.minFilter = this.apTexture.magFilter = THREE.LinearFilter; this.apTexture.wrapS = this.apTexture.wrapT = this.apTexture.wrapR = THREE.ClampToEdgeWrapping;
      this.apTexture.unpackAlignment = 1;
    } else { this.skyTexture.image.data = half(sky); this.apTexture.image.data = half(ap); }
    this.skyTexture.needsUpdate = true; this.apTexture.needsUpdate = true;
  }
  dispose() { this.skyTexture?.dispose(); this.apTexture?.dispose(); }
}

/** GLSL: the tables' look-ups. atmoUV(dir, sunDir) → (u azimuth, v elevation) as the tables lay them out. */
export const ATMO_GLSL = /* glsl */`
  vec2 atmoUV(vec3 d, vec3 sunDir) {
    vec2 hd = normalize(d.xz + vec2(1e-6, 0.)), hs = normalize(sunDir.xz + vec2(1e-6, 0.));
    float u = acos(clamp(dot(hd, hs), -1., 1.)) / 3.14159265;
    float el = asin(clamp(d.y, -1., 1.)) / 1.5707963;
    float v = .5 + .5 * sign(el) * sqrt(abs(el));
    return vec2(u, v);
  }`;
