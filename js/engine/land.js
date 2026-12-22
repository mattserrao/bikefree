// The land as a strip along the road: a 3.5 km window of fine ground (2 m cells) that follows the rider, filled in by
// workers a tile at a time (land-worker.js), over a 64 km square of coarse far land. Nothing is downloaded for it.
// Both keep clear of the road and of what is laid beside it, in every size of cell they are drawn with.
import * as THREE from '../../vendor/three.js';
import { G } from './lit.js';

const N = 2048, TN = 128, TILE = 256, REACH = 7, WIDE = [0, 1024, 1536, 1792], ROWS = N + 1024;                              // (REACH tiles each way: ±1792 m)
/** The faces of what is laid on the ground beside the road (a city's lanes and pavements, a park's paths), three corners each, for the worker to keep the land under. */
export function laidFaces(terrain) {
  const out = [], put = (P, a, b, c) => { const n = P.array; for (const q of [a, b, c]) out.push(n[q * 3], n[q * 3 + 1], n[q * 3 + 2]); }, L = terrain.landscape;
  for (const g of [terrain.avenue?.group, terrain.parkEdge?.group]) for (const m of g?.children || []) { const K = m.geometry?.attributes.aK, P = K && m.geometry.attributes.position, Q = K && m.geometry.attributes.normal; if (!K || /wall/i.test(m.name)) continue; for (let i = 0; i < P.count; i += 3) { const k = K.getX(i); if (k === 2 || k > 5 || Math.abs(Q.getY(i)) < .7) continue; if (k === 4 && [0, 1, 2].some((q) => P.getY(i + q) < L.heightAt(P.getX(i + q), P.getZ(i + q)))) continue; put(P, i, i + 1, i + 2); } }   // (a grass bank's foot runs into the ground on purpose)
  for (const m of terrain.parkPaths?.group.children || []) { const P = m.geometry.attributes.position, I = m.geometry.index.array; for (let i = 0; i < I.length; i += 3) put(P, I[i], I[i + 1], I[i + 2]); }
  return new Float32Array(out);
}
export class LandWindow {
  constructor(renderer, setup, onError) {
    this.r = renderer; this.h = new Float32Array(N * N); this.road = new Uint8Array(N * N).fill(255); this.wet = new Uint8Array(N * N); this.cover = new Uint8Array(512 * 512 * 4); this.shore = new Uint16Array(512 * 512);
    this.have = new Map(); this.stale = new Set(); this.want = []; this.v = 1; this.queue = []; this.up = []; this.busy = 0; this.R = 0; this.fresh = 0; this.onError = onError;
    const rep = { wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping }, tex = (a, n, f, t, o, rows = n) => { const x = new THREE.DataTexture(a, n, rows, f, t); Object.assign(x, { minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, ...o }); x.needsUpdate = true; renderer.initTexture(x); x.image.data = null; x.onUpdate = null; return x; }, mip = { ...rep, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, anisotropy: 8 };
    this.tex = { height: tex(new Float32Array(N * ROWS), N, THREE.RedFormat, THREE.FloatType, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }, ROWS), info: tex(new Uint16Array(N * N * 4), N, THREE.RGBAFormat, THREE.HalfFloatType, mip),
      light: tex(new Uint8Array(512 * 512 * 4).fill(255), 512, THREE.RGBAFormat, THREE.UnsignedByteType, rep), shore: tex(new Uint16Array(512 * 512), 512, THREE.RedFormat, THREE.HalfFloatType, rep), cover: tex(new Uint8Array(512 * 512 * 4), 512, THREE.RGBAFormat, THREE.UnsignedByteType, rep) };
    const mk = (n, f, t, o, w = n) => { const x = new THREE.DataTexture(null, w, n, f, t); Object.assign(x, { minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, ...o }); return x; }; this.farH = mk(1024, THREE.RedFormat, THREE.FloatType, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }, 1536); this.farI = mk(512, THREE.RGBAFormat, THREE.UnsignedByteType, {});
    G.uHeight.value = this.tex.height; G.uSlope.value = this.tex.info; G.uLight.value = this.tex.light; G.uShore.value = this.tex.shore; G.uCover.value = this.tex.cover; G.uSea.value = setup.sea; G.uWin.value.set(0, 0, 0, 0); G.uWinR.value = 1; this.box = null; this.ring = 0;
    this.workers = Array.from({ length: Math.min(3, Math.max(1, (navigator.hardwareConcurrency || 4) - 3)) }, () => { const w = new Worker(new URL('./land-worker.js', import.meta.url), { type: 'module' }); w.free = false; w.onmessage = (e) => this._from(w, e.data); w.onerror = (e) => onError(e.message || 'the land worker stopped'); w.postMessage({ t: 'init', ...setup }); return w; });
    this.farAt = null; this.farBusy = false;
  }
  _from(w, m) {
    if (this.gone) return;
    if (m.t === 'error') { this.onError(`${m.of}: ${m.message}`); w.free = true; if (m.of === 'tile') { this.busy--; this.pend?.delete(`${m.i},${m.j}`); } else if (m.of === 'far') this.farBusy = false; return; }
    w.free = true;
    if (m.t === 'far') { this.farBusy = false; if (m.v === this.v) { const F = new Float32Array(1536 * 1024); for (let j = 0; j < 1024; j++) { F.set(m.H.subarray(j * 1024, (j + 1) * 1024), j * 1536); if (j < m.n2) F.set(m.H2.subarray(j * m.n2, (j + 1) * m.n2), j * 1536 + 1024); } this.farH.image.data = F; this.farH.needsUpdate = true; this.farI.image.data = m.I; this.farI.needsUpdate = true; G.uFarH.value = this.farH; G.uFarI.value = this.farI; G.uFarO.value.set(m.x0, m.z0, m.c, m.n); G.uFarN.value.set(m.x2, m.z2, 32, m.n2); this.farReady = true; this.farAt = [m.x0 + m.n * m.c / 2, m.z0 + m.n * m.c / 2]; } }
    else if (m.t === 'tile') { this.busy--; const key = `${m.i},${m.j}`; this.pend?.delete(key); if (m.v === this.v) this.up.push([key, m]); }
    this._pump();
  }
  _pump() {
    for (const w of this.workers) { if (!w.free) continue; if (this.farNext && !this.farBusy) { w.free = false; this.farBusy = true; w.postMessage({ t: 'far', v: this.v, x: this.farNext[0], z: this.farNext[1] }); this.farNext = null; continue; } const t = this.queue.shift(); if (!t) return; w.free = false; this.busy++; this.pend.add(`${t[0]},${t[1]}`); w.postMessage({ t: 'tile', v: this.v, i: t[0], j: t[1] }); }
  }
  /** Follow the rider: which tiles are wanted, nearest first; the window's edges move out as they come in. */
  update(x, z, dt, budget = 2) {
    const ci = Math.round((x + 2048) / TILE), cj = Math.round((z + 2048) / TILE);
    if ((!this.farAt || Math.max(Math.abs(x - this.farAt[0]), Math.abs(z - this.farAt[1])) > 5000) && !this.farBusy && !this.farNext) this.farNext = [x, z];
    if (ci !== this.ci || cj !== this.cj || this.dirty) {
      this.ci = ci; this.cj = cj; this.dirty = false; this.pend ||= new Set(); this.queue.length = 0; const q = [];
      for (let j = -REACH; j < REACH; j++) for (let i = -REACH; i < REACH; i++) { const a = ci + i, b = cj + j, key = `${a},${b}`; if ((this._got(a, b) && !this.stale.has(key)) || this.pend.has(key) || this.up.some(([k]) => k === key)) continue; q.push([a, b, Math.hypot((a + .5) * TILE - 2048 - x, (b + .5) * TILE - 2048 - z)]); }
      this.queue = q.sort((a, b) => a[2] - b[2]);
    }
    let n = 0; if (this.ring < 3) budget = Math.max(budget, 4); while (this.up.length && n < budget) { const [key, m] = this.up.shift(); if (Math.abs(m.i + .5 - this.ci) <= 8 && Math.abs(m.j + .5 - this.cj) <= 8) { this._put(key, m); n++; } }
    if (this.mips && (!this.up.length || ++this.mipWait > 6)) { this._mip(); this.mips = false; this.mipWait = 0; }
    this._edges(x, z, dt); this._pump();
  }
  _got(a, b) { return this.have.get(((b & 15) << 4) | (a & 15)) === `${a},${b}`; }
  /** The window: the largest box of finished tiles round the rider's own. Its edges are places on the land, not distances from a middle that jumps from tile to tile, so the fine ground under the rider never lets go of them. */
  _edges(x, z, dt) {
    const a = Math.floor((x + 2048) / TILE), b = Math.floor((z + 2048) / TILE), W = G.uWin.value; if (a !== this.ea || b !== this.eb || this.fresh !== this.eFresh) {
      this.ea = a; this.eb = b; this.eFresh = this.fresh; let q = null;
      if (this._got(a, b)) { q = [a, b, a, b]; const row = (i0, i1, j0, j1) => { for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) if (!this._got(i, j)) return false; return true; }, open = [1, 1, 1, 1], u = (x + 2048) / TILE, v = (z + 2048) / TILE, reach = (k) => (k === 0 ? u - q[0] : k === 1 ? v - q[1] : k === 2 ? q[2] + 1 - u : q[3] + 1 - v); for (;;) { let k = -1; for (let i = 0; i < 4; i++) if (open[i] && (k < 0 || reach(i) < reach(k))) k = i; if (k < 0) break; const e = q[k] + (k < 2 ? -1 : 1), on = k % 2; if (Math.abs(e - (on ? b : a)) <= 8 && (on ? row(q[0], q[2], e, e) : row(e, e, q[1], q[3]))) q[k] = e; else open[k] = 0; } }   // (the nearest edge goes out first)
      this.goal = q && [q[0] * TILE - 2048 + 24, q[1] * TILE - 2048 + 24, (q[2] + 1) * TILE - 2048 - 24, (q[3] + 1) * TILE - 2048 - 24];
    }
    const g = this.goal, near = (e) => Math.min(x - e[0], z - e[1], e[2] - x, e[3] - z); if (!g) { this.box = null; this.ring = 0; W.set(0, 0, 0, 0); G.uWinR.value = 1; return; }
    const o = this.box, d = 160 * dt; this.ring = Math.max(0, Math.floor((near(g) + 24) / TILE + .5)); this.box = !o || !this.settled || near(o) < 200 ? [...g] : [Math.max(g[0], o[0] - d), Math.max(g[1], o[1] - d), Math.min(g[2], o[2] + d), Math.min(g[3], o[3] + d)];
    W.fromArray(this.box); G.uWinR.value = Math.max(1, Math.min(240, near(this.box) * .4));   // (uWinR: how wide the band is where fine and far land melt into each other)
  }
  get ready() { return !!this.farReady && this.ring >= 2; }
  get progress() { return Math.min(1, (this.farReady ? .3 : 0) + .7 * Math.min(1, this.have.size / 16)); }
  _gl(t) { return this.r.properties.get(t).__webglTexture; }
  _put(key, m) {
    const gl = this.r.getContext(), st = this.r.state, X = (m.i & 15) * TN, Z = (m.j & 15) * TN; this.have.set(((m.j & 15) << 4) | (m.i & 15), key); this.stale.delete(key); this.fresh++;
    for (let j = 0; j < TN; j++) { const o = (Z + j) * N + X; this.h.set(m.H.subarray(j * TN, (j + 1) * TN), o); for (let i = 0; i < TN; i++) { const q = (j * TN + i) * 4; this.road[o + i] = THREE.DataUtils.fromHalfFloat(m.info[q + 3]) * 255; this.wet[o + i] = THREE.DataUtils.fromHalfFloat(m.info[q + 2]) * 255; } }
    const x = X / 4, z = Z / 4; for (let j = 0; j < 32; j++) { this.cover.set(m.cv.subarray(j * 128, j * 128 + 128), ((z + j) * 512 + x) * 4); this.shore.set(m.sh.subarray(j * 32, j * 32 + 32), (z + j) * 512 + x); }
    const flip = gl.getParameter(gl.UNPACK_FLIP_Y_WEBGL), pre = gl.getParameter(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL), al = gl.getParameter(gl.UNPACK_ALIGNMENT); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
    const put = (t, a, b, n, f, ty, d) => { st.activeTexture(gl.TEXTURE0); st.bindTexture(gl.TEXTURE_2D, this._gl(t)); gl.texSubImage2D(gl.TEXTURE_2D, 0, a, b, n, n, f, ty, d); };
    put(this.tex.height, X, Z, TN, gl.RED, gl.FLOAT, m.H); for (let l = 1, o = 0; l < 5; l++) { const n = TN >> l; put(this.tex.height, WIDE[l - 1] + (X >> l), N + (Z >> l), n, gl.RED, gl.FLOAT, m.wide.subarray(o, o + n * n)); o += n * n; } put(this.tex.info, X, Z, TN, gl.RGBA, gl.HALF_FLOAT, m.info); put(this.tex.light, x, z, 32, gl.RGBA, gl.UNSIGNED_BYTE, m.li); put(this.tex.shore, x, z, 32, gl.RED, gl.HALF_FLOAT, m.sh); put(this.tex.cover, x, z, 32, gl.RGBA, gl.UNSIGNED_BYTE, m.cv);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, flip); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, pre); gl.pixelStorei(gl.UNPACK_ALIGNMENT, al); this.mips = true; this.mipWait ||= 0;
  }
  _mip() { const gl = this.r.getContext(); this.r.state.bindTexture(gl.TEXTURE_2D, this._gl(this.tex.info)); gl.generateMipmap(gl.TEXTURE_2D); }
  /** Another sun: everything's light is worked out again, nearest first; the ground stays where it is meanwhile. */
  setSun(d) { for (const w of this.workers) w.postMessage({ t: 'sun', sun: d }); this.v++; this.stale = new Set(this.have.values()); this.up.length = 0; this.pend?.clear(); this.farAt = null; this.dirty = true; }
  // ---------- questions the plants and the people ask ----------
  _tile(x, z) { const a = Math.floor((x + 2048) / TILE), b = Math.floor((z + 2048) / TILE); return this.have.get(((b & 15) << 4) | (a & 15)) === `${a},${b}`; }
  has(x, z) { return this._tile(x, z); }
  later(x, z) { return !this._tile(x, z); }
  linAt(x, z) { const gx = (x + 2048) / 2, gz = (z + 2048) / 2, i = Math.floor(gx), j = Math.floor(gz), u = gx - i, v = gz - j, h = this.h, a = i & 2047, b = (i + 1) & 2047, c = (j & 2047) * N, d = ((j + 1) & 2047) * N; return (h[c + a] * (1 - u) + h[c + b] * u) * (1 - v) + (h[d + a] * (1 - u) + h[d + b] * u) * v; }
  heightAt(x, z) { return this.linAt(x, z); }
  _c(x, z) { return (Math.floor((z + 2048) / 2) & 2047) * N + (Math.floor((x + 2048) / 2) & 2047); }
  roadDist(x, z) { return this.road[this._c(x, z)] / 255 * 40; }
  wetAt(x, z) { return this.wet[this._c(x, z)] / 255; }
  _m(x, z) { return (Math.floor((z + 2048) / 8) & 511) * 512 + (Math.floor((x + 2048) / 8) & 511); }
  /** [forest, moisture, bare rock, open land (0 wild, ~.4 meadow, ~.67 farmland, 1 built)] 0–1 */
  coverAt(x, z, o = []) { const k = this._m(x, z) * 4; for (let c = 0; c < 4; c++) o[c] = this.cover[k + c] / 255; return o; }
  shoreAt(x, z) { return THREE.DataUtils.fromHalfFloat(this.shore[this._m(x, z)]); }
  dispose() { this.gone = true; for (const w of this.workers) w.terminate(); for (const t of [...Object.values(this.tex), this.farH, this.farI]) t.dispose(); for (const k of ['uHeight', 'uSlope', 'uLight', 'uShore', 'uCover', 'uFarH', 'uFarI']) G[k].value = null; }
}
