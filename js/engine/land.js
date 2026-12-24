// The land as a strip along the road: a 3.5 km window of fine ground (2 m cells) that follows the rider, filled in by
// workers a tile at a time (land-worker.js), over a 64 km square of coarse far land. Nothing is downloaded for it.
// Both keep clear of the road and of what is laid beside it, in every size of cell they are drawn with.
import * as THREE from '../../vendor/three.js';
import { G } from './lit.js';

const N = 2048, TN = 128, TILE = 256, REACH = 7, KEY = (a, b) => a * 65536 + b, WIDE = [0, 1024, 1536, 1792], ROWS = N + 1024;                              // (REACH tiles each way: ±1792 m)
/** The faces of what is laid on the ground beside the road (a city's lanes and pavements, a park's paths), three corners each, for the worker to keep the land under. */
export function laidFaces(terrain) {
  let out = new Float32Array(90000), len = 0; const put = (P, a, b, c) => { const n = P.array; if (len + 9 > out.length) { const b2 = new Float32Array(out.length * 2); b2.set(out); out = b2; } for (const q of [a, b, c]) { out[len++] = n[q * 3]; out[len++] = n[q * 3 + 1]; out[len++] = n[q * 3 + 2]; } }, L = terrain.landscape;
  for (const g of [terrain.avenue?.group, terrain.parkEdge?.group]) for (const m of g?.children || []) { const K = m.geometry?.attributes.aK, P = K && m.geometry.attributes.position, Q = K && m.geometry.attributes.normal; if (!K || /wall/i.test(m.name)) continue; const I = m.geometry.index?.array, end = I ? I.length : P.count; for (let t = 0; t < end; t += 3) { const [a, b, c] = I ? [I[t], I[t + 1], I[t + 2]] : [t, t + 1, t + 2], k = K.getX(a); if (k === 2 || k > 5 || k > 4.2 && k < 5 || Math.abs(Q.getY(a)) < .7) continue; if (k === 4 && [a, b, c].some((q) => P.getY(q) < L.heightAt(P.getX(q), P.getZ(q)))) continue; put(P, a, b, c); } }   // (a grass bank's foot runs into the ground on purpose)
  for (const m of terrain.parkPaths?.group.children || []) { const P = m.geometry.attributes.position, I = m.geometry.index.array; for (let i = 0; i < I.length; i += 3) put(P, I[i], I[i + 1], I[i + 2]); }
  for (const m of terrain.laidGround || []) { const P = m.geometry.attributes.position, I = m.geometry.index.array; for (let i = 0; i < I.length; i += 3) put(P, I[i], I[i + 1], I[i + 2]); }   // [silverton treatment] a railway's bed, a dry creek's sand
  return out.slice(0, len);
}
export class LandWindow {
  constructor(renderer, setup, onError) {
    this.fallow = !!setup.fallow;
    this.r = renderer; this.h = new Float32Array(N * N); this.road = new Uint8Array(N * N).fill(255); this.wet = new Uint8Array(N * N); this.cover = new Uint8Array(512 * 512 * 4); this.shore = new Uint16Array(512 * 512);
    this.have = new Map(); this.hv = new Float64Array(256).fill(NaN); this.since = new Float32Array(256); this.stale = new Set(); this.v = 1; this.queue = []; this.up = []; this.pend = new Set(); this.fresh = 0; this.onError = onError; this.clock = 0; this.ring = 0; this.speed = 8; this.w = new Float32Array(256); this.wk = new Float64Array(256).fill(NaN); this.sun = 1;
    const rep = { wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping }, tex = (a, n, f, t, o, rows = n) => { const x = new THREE.DataTexture(a, n, rows, f, t); Object.assign(x, { minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, ...o }); x.needsUpdate = true; renderer.initTexture(x); x.image.data = null; x.onUpdate = null; return x; }, mip = { ...rep, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, anisotropy: 8 };
    this.tex = { height: tex(new Float32Array(N * ROWS), N, THREE.RedFormat, THREE.FloatType, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }, ROWS), info: tex(new Uint16Array(N * N * 4), N, THREE.RGBAFormat, THREE.HalfFloatType, mip),
      light: tex(new Uint8Array(512 * 512 * 4).fill(255), 512, THREE.RGBAFormat, THREE.UnsignedByteType, rep), shore: tex(new Uint16Array(512 * 512), 512, THREE.RedFormat, THREE.HalfFloatType, rep), cover: tex(new Uint8Array(512 * 512 * 4), 512, THREE.RGBAFormat, THREE.UnsignedByteType, rep) };
    const mk = (n, f, t, o, w = n) => { const x = new THREE.DataTexture(null, w, n, f, t); Object.assign(x, { minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, ...o }); return x; }; this.farH = mk(1024, THREE.RedFormat, THREE.FloatType, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }, 1536); this.farI = mk(512, THREE.RGBAFormat, THREE.UnsignedByteType, {});
    G.uHeight.value = this.tex.height; G.uSlope.value = this.tex.info; G.uLight.value = this.tex.light; G.uShore.value = this.tex.shore; G.uCover.value = this.tex.cover; G.uSea.value = setup.sea; G.uWin.value.set(0, 0, -1, -1); G.uHere.value = this.w;
    this.workers = Array.from({ length: Math.min(3, Math.max(1, (navigator.hardwareConcurrency || 4) - 3)) }, () => { const w = new Worker(new URL('./land-worker.js', import.meta.url), { type: 'module' }); w.free = false; w.onmessage = (e) => this._from(w, e.data); w.onerror = (e) => onError(e.message || 'the land worker stopped'); w.postMessage({ t: 'init', ...setup }); return w; });
    this.farAt = null; this.farJob = null;
  }
  _from(w, m) {
    if (this.gone) return; w.free = true; const key = `${m.i},${m.j}`, J = this.farJob;
    if (m.t === 'error') { this.onError(`${m.of}: ${m.message}`); if (m.of === 'tile') this.pend.delete(key); }
    else if (m.t === 'tile') { this.pend.delete(key); if (this.soon?.want.has(key) && !(Math.abs(m.i + .5 - this.ci) <= 8 && Math.abs(m.j + .5 - this.cj) <= 8)) this.soon.held.set(key, m); else this.up.push([key, m]); }
    else if (m.t === 'light') { this.pend.delete(`l${key}`); if (m.v === this.v && this._got(m.i, m.j)) this.up.push([key, m]); }
    else if (m.t === 'far' && J && m.job === J.id) {
      if (m.k > 23) J.I.set(m.d, (m.k - 24) * 512 * 64 * 4); else { const n = m.k < 16 ? 1024 : 512, j0 = (m.k & 15) * 64, o = m.k < 16 ? 0 : 1024; for (let j = 0; j < 64; j++) J.H.set(m.d.subarray(j * n, (j + 1) * n), (j0 + j) * 1536 + o); }
      if (!--J.left) { if (J.newH) { this.farH.image.data = J.H; this.farH.needsUpdate = true; } this.farI.image.data = J.I; this.farI.needsUpdate = true; G.uFarH.value = this.farH; G.uFarI.value = this.farI; G.uFarO.value.set(J.x0, J.z0, 64, 1024); G.uFarN.value.set(J.x0 + 24576, J.z0 + 24576, 32, 512); this.far = J; this.farReady = true; this.farJob = null; }
    }
    this._pump();
  }
  /** The next thing each free worker does: the land near the ride, then the far land, then the rest, then light. */
  _pump() {
    for (const w of this.workers) { if (!w.free) continue; const t = this.queue[0], J = this.farJob; let m = null;
      const S = this.soon, jump = () => { while (S?.todo.length) { const [i, j] = S.todo.shift(), key = `${i},${j}`; if (S.held.has(key) || this.pend.has(key) || this._got(i, j)) continue; this.pend.add(key); return { t: 'tile', v: this.v, i, j }; } return null; };   // (the place a jump lands at comes before the far corners of here)
      if (J?.todo.length && (!this.farReady || !t || t[2] > 300)) m = { t: 'far', job: J.id, x0: J.x0, z0: J.z0, k: J.todo.shift() };
      else if (S?.todo.length && (!t || t[2] > 550) && (m = jump())) { /* asked for */ }
      else if (t) { this.queue.shift(); this.pend.add(`${t[0]},${t[1]}`); m = { t: 'tile', v: this.v, i: t[0], j: t[1] }; }
      else if (this.dim?.length) { const q = this.dim.shift(); if (!this._got(q[0], q[1])) continue; this.pend.add(`l${q[0]},${q[1]}`); m = { t: 'light', v: this.v, i: q[0], j: q[1] }; }
      if (!m) return; w.free = false; w.postMessage(m); }
  }
  _farFrom(x, z) { const x0 = Math.round(x / 2048) * 2048 - 32768, z0 = Math.round(z / 2048) * 2048 - 32768, same = this.far && this.far.x0 === x0 && this.far.z0 === z0; this.farAt = [x0 + 32768, z0 + 32768]; this.farJob = { id: this.farN = (this.farN || 0) + 1, x0, z0, newH: !same, H: same ? this.far.H : new Float32Array(1536 * 1024), I: new Uint8Array(512 * 512 * 4), todo: Array.from({ length: 32 }, (_, k) => k).filter((k) => !same || k > 23), left: same ? 8 : 32 }; }
  /** Which tiles are wanted, by how soon the ride needs them: along the road for the next 15 s, then round about. ahead(m): the road m metres on. */
  /** Tiles round a place the ride will jump to (js/app/snow-jump.js), worked out while the workers have nothing nearer to do and kept until update() lands there. */
  prefetch(x, z, reach = 1000) {
    const id = `${Math.round(x)},${Math.round(z)}`; if (this.soon?.id === id) return; const want = new Map(); for (let j = Math.floor((z - reach + 2048) / TILE); j <= Math.floor((z + reach + 2048) / TILE); j++) for (let i = Math.floor((x - reach + 2048) / TILE); i <= Math.floor((x + reach + 2048) / TILE); i++) { const d = Math.hypot(i * TILE - 2048 + TILE / 2 - x, j * TILE - 2048 + TILE / 2 - z); if (d <= reach + 180) want.set(`${i},${j}`, [i, j, d]); }
    this.soon = { id, x, z, want, held: new Map(), todo: [...want.values()].sort((p, q) => p[2] - q[2]) }; this._pump();
  }
  /** How much of what prefetch() asked for is here (0–1). */
  get fetched() { const S = this.soon; return S ? S.held.size / Math.max(1, S.want.size) : 1; }
  _plan(x, z, ahead) {
    const P = [[x, z, 0]]; if (ahead) for (let m = 80, L = Math.max(250, Math.min(800, this.speed * 15)); m <= L; m += 80) { const q = ahead(m); if (q) P.push([q.x, q.z, m]); }
    const q = [], dim = [], late = new Set(this.up.map((u) => u[0])); for (let j = -REACH; j < REACH; j++) for (let i = -REACH; i < REACH; i++) { const a = this.ci + i, b = this.cj + j, key = `${a},${b}`, got = this._got(a, b); if (got ? !this.stale.has(key) || this.pend.has(`l${key}`) : this.pend.has(key) || late.has(key)) continue; const x0 = a * TILE - 2048, z0 = b * TILE - 2048; let c = 1e9; for (const [px, pz, m] of P) c = Math.min(c, Math.hypot(Math.max(x0 - px, 0, px - x0 - TILE), Math.max(z0 - pz, 0, pz - z0 - TILE)) + m * .35); (got ? dim : q).push([a, b, c]); }
    const by = (p, q) => p[2] - q[2]; this.queue = q.sort(by); this.dim = dim.sort(by);
  }
  /** Follow the rider: ask for tiles, take in those that are ready, and let each melt into what lies there. */
  update(x, z, dt, budget = 2, ahead = null) {
    const ci = Math.round((x + 2048) / TILE), cj = Math.round((z + 2048) / TILE), jump = this.px === undefined ? 1e9 : Math.hypot(x - this.px, z - this.pz), leap = this.leap = jump > 600 || (this.leap && this.ring < 3), snap = !this.settled || leap; this.snap = snap; this.px = x; this.pz = z; this.clock += dt; if (dt > 0 && !snap) this.speed += (Math.min(50, jump / dt) - this.speed) * Math.min(1, dt);
    if (!this.farJob && (!this.farAt || this.farOld || Math.max(Math.abs(x - this.farAt[0]), Math.abs(z - this.farAt[1])) > 5000)) { this.farOld = false; this._farFrom(x, z); } if (this.farReady && jump > 600 && Math.max(Math.abs(x - this.far.x0 - 32768), Math.abs(z - this.far.z0 - 32768)) > 30000) { this.farReady = false; this._farFrom(x, z); }
    if (this.soon && jump > 600 && this.px !== undefined && Math.hypot(x - this.soon.x, z - this.soon.z) < 700) { for (const q of this.soon.held) this.up.push(q); this.up.sort((p, q) => Math.hypot(p[1].i + .5 - ci, p[1].j + .5 - cj) - Math.hypot(q[1].i + .5 - ci, q[1].j + .5 - cj)); this.soon = null; }
    if (ci !== this.ci || cj !== this.cj || this.dirty || !(this.clock < this.next)) { this.ci = ci; this.cj = cj; this.dirty = false; this.next = this.clock + .5; this._plan(x, z, ahead); }
    let n = 0; if (this.ring < 3 || this.up.length > 6) budget = Math.max(budget, 3); while (this.up.length && n < budget) { const [key, m] = this.up.shift(); if (m.t === 'light') { if (m.v === this.v && this._got(m.i, m.j)) { this._bind(() => this._sub(this.tex.light, (m.i & 15) * 32, (m.j & 15) * 32, 32, 'RGBA', 'UNSIGNED_BYTE', m.li)); this.stale.delete(key); } n += .25; } else if (Math.abs(m.i + .5 - this.ci) <= 8 && Math.abs(m.j + .5 - this.cj) <= 8) { this._put(key, m); if (m.v !== this.v) this.stale.add(key); n++; } }
    if (this.mips && (!this.up.length || ++this.mipWait > 6)) { this._mip(); this.mips = false; this.mipWait = 0; }
    this._melt(x, z, dt, snap); this._pump();
  }
  _got(a, b) { return this.hv[((b & 15) << 4) | (a & 15)] === KEY(a, b); }
  /** How much of the fine land shows (lit.js here()): a weight at every corner where four tiles meet, 1 only when all four are there, growing over a second. So one late tile takes nothing from its neighbours but their edge, and nothing jumps. */
  _melt(x, z, dt, snap) {
    const { ci, cj, w, wk } = this, W = G.uWin.value; let moved = false, ring = REACH; for (let j = -REACH; j < REACH; j++) for (let i = -REACH; i < REACH; i++) if (!this._got(ci + i, cj + j)) ring = Math.min(ring, Math.max(i < 0 ? -i - 1 : i, j < 0 ? -j - 1 : j)); this.ring = ring; if (this.farReady && ring >= 2) this.once = true;
    for (let j = -7; j <= 8; j++) for (let i = -7; i <= 8; i++) { const a = ci + i, b = cj + j, k = ((b & 15) << 4) | (a & 15), key = KEY(a, b), o = w[k]; if (wk[k] !== key) { wk[k] = key; w[k] = 0; } if (i > 7 || j > 7 || !this._got(a, b) || !this._got(a - 1, b) || !this._got(a, b - 1) || !this._got(a - 1, b - 1)) w[k] = 0; else if (w[k] < 1) w[k] = snap ? 1 : Math.min(1, w[k] + dt); if (w[k] !== o) moved = true; }
    G.uLandMid.value.set(ci * TILE - 2048, cj * TILE - 2048);
    // the box round the rider where all of it shows: there the shaders need not look the weights up
    const a = Math.floor((x + 2048) / TILE), b = Math.floor((z + 2048) / TILE); if (!moved && a === this.ea && b === this.eb && ci === this.ec && cj === this.ed) return; this.ea = a; this.eb = b; this.ec = ci; this.ed = cj;
    const full = (i, j) => Math.abs(i - ci) < 8 && Math.abs(j - cj) < 8 && w[((j & 15) << 4) | (i & 15)] >= 1, span = (i0, i1, j0, j1) => { for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) if (!full(i, j)) return false; return true; }; if (!span(a, a + 1, b, b + 1)) { W.set(0, 0, -1, -1); return; }
    const q = [a, b, a + 1, b + 1], open = [1, 1, 1, 1], u = (x + 2048) / TILE, v = (z + 2048) / TILE, reach = (k) => (k === 0 ? u - q[0] : k === 1 ? v - q[1] : k === 2 ? q[2] - u : q[3] - v); for (;;) { let k = -1; for (let i = 0; i < 4; i++) if (open[i] && (k < 0 || reach(i) < reach(k))) k = i; if (k < 0) break; const e = q[k] + (k < 2 ? -1 : 1); if (k % 2 ? span(q[0], q[2], e, e) : span(e, e, q[1], q[3])) q[k] = e; else open[k] = 0; }
    W.set(q[0] * TILE - 2048, q[1] * TILE - 2048, q[2] * TILE - 2048, q[3] * TILE - 2048);
  }
  /** The weight at a place, as the shaders have it: 0 the far land, 1 the fine. */
  shown(x, z) { if (Math.max(Math.abs(x - G.uLandMid.value.x), Math.abs(z - G.uLandMid.value.y)) >= 2048) return 0; const u = (x + 2048) / TILE, v = (z + 2048) / TILE, i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j, w = (i, j) => this.w[((j & 15) << 4) | (i & 15)], k = Math.min(1, ((w(i, j) * (1 - a) + w(i + 1, j) * a) * (1 - b) + (w(i, j + 1) * (1 - a) + w(i + 1, j + 1) * a) * b) / .35); return k * k * (3 - 2 * k); }
  get ready() { return !!this.farReady && (this.once || this.ring >= 2); }
  get progress() { const J = this.farJob; return Math.min(1, (this.farReady ? .3 : J ? .3 * (1 - J.left / 32) : 0) + .7 * Math.min(1, this.have.size / 16)); }
  _gl(t) { return this.r.properties.get(t).__webglTexture; }
  _put(key, m) {
    const X = (m.i & 15) * TN, Z = (m.j & 15) * TN; const slot = ((m.j & 15) << 4) | (m.i & 15); this.stale.delete(this.have.get(slot)); this.have.set(slot, key); this.hv[slot] = KEY(m.i, m.j); this.since[slot] = this.snap ? -9 : this.clock; this.stale.delete(key); this.fresh++;
    for (let j = 0; j < TN; j++) { const o = (Z + j) * N + X; this.h.set(m.H.subarray(j * TN, (j + 1) * TN), o); for (let i = 0; i < TN; i++) { const q = (j * TN + i) * 4; this.road[o + i] = THREE.DataUtils.fromHalfFloat(m.info[q + 3]) * 255; this.wet[o + i] = THREE.DataUtils.fromHalfFloat(m.info[q + 2]) * 255; } } this.onTile?.(m.i * TILE - 2048, m.j * TILE - 2048, TILE);   // (once its heights are here)
    if (this.fallow) for (let i = 3; i < m.cv.length; i += 4) if (m.cv[i] > 122 && m.cv[i] < 216) m.cv[i] = 107;   // [atlantic treatment] a route's own "fallow": the map's farmland lies as meadow, with its grass
    const x = X / 4, z = Z / 4; for (let j = 0; j < 32; j++) { this.cover.set(m.cv.subarray(j * 128, j * 128 + 128), ((z + j) * 512 + x) * 4); this.shore.set(m.sh.subarray(j * 32, j * 32 + 32), (z + j) * 512 + x); }
    this._bind(() => { this._sub(this.tex.height, X, Z, TN, 'RED', 'FLOAT', m.H); for (let l = 1, o = 0; l < 5; l++) { const n = TN >> l; this._sub(this.tex.height, WIDE[l - 1] + (X >> l), N + (Z >> l), n, 'RED', 'FLOAT', m.wide.subarray(o, o + n * n)); o += n * n; }
      this._sub(this.tex.info, X, Z, TN, 'RGBA', 'HALF_FLOAT', m.info); this._sub(this.tex.light, x, z, 32, 'RGBA', 'UNSIGNED_BYTE', m.li); this._sub(this.tex.shore, x, z, 32, 'RED', 'HALF_FLOAT', m.sh); this._sub(this.tex.cover, x, z, 32, 'RGBA', 'UNSIGNED_BYTE', m.cv); }); this.mips = true; this.mipWait ||= 0;
  }
  _bind(f) { const gl = this.r.getContext(), flip = gl.getParameter(gl.UNPACK_FLIP_Y_WEBGL), pre = gl.getParameter(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL), al = gl.getParameter(gl.UNPACK_ALIGNMENT); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); f(); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, flip); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, pre); gl.pixelStorei(gl.UNPACK_ALIGNMENT, al); }
  _sub(t, x, y, n, format, type, data) { const gl = this.r.getContext(), st = this.r.state; st.activeTexture(gl.TEXTURE0); st.bindTexture(gl.TEXTURE_2D, this._gl(t)); gl.texSubImage2D(gl.TEXTURE_2D, 0, x, y, n, n, gl[format], gl[type], data); }
  _mip() { const gl = this.r.getContext(); this.r.state.bindTexture(gl.TEXTURE_2D, this._gl(this.tex.info)); gl.generateMipmap(gl.TEXTURE_2D); }
  /** Another sun: everything's light is worked out again, nearest first; the land itself stays as it is. */
  setSun(d) { for (const w of this.workers) w.postMessage({ t: 'sun', sun: d }); this.v++; this.stale = new Set(this.have.values()); if (this.farJob) this.farAt = this.farJob = null; else this.farOld = true; this.dirty = true; }
  // ---------- questions the plants and the people ask ----------
  _tile(x, z) { return this._got(Math.floor((x + 2048) / TILE), Math.floor((z + 2048) / TILE)); }
  /** Is the fine land there (and shown: a tile that came late needs a second)? */
  has(x, z) { const a = Math.floor((x + 2048) / TILE), b = Math.floor((z + 2048) / TILE); return this._got(a, b) && this.clock - this.since[((b & 15) << 4) | (a & 15)] > .7; }
  later(x, z) { return !this.has(x, z) || this.shown(x, z) < .97; }
  linAt(x, z) { const gx = (x + 2048) / 2, gz = (z + 2048) / 2, i = Math.floor(gx), j = Math.floor(gz), u = gx - i, v = gz - j, h = this.h, a = i & 2047, c = (j & 2047) * N; let b = (i + 1) & 2047, d = ((j + 1) & 2047) * N; if ((i & 127) === 127 || (j & 127) === 127) { const p = i >> 7, q = j >> 7, r = (i + 1) >> 7, s = (j + 1) >> 7; if (r !== p && !(this._got(r, q) && this._got(r, s))) b = a; if (s !== q && !(this._got(p, s) && this._got(r, s))) d = c; }   // (at the edge of a tile whose neighbour is not there yet: its own last cell)
    return (h[c + a] * (1 - u) + h[c + b] * u) * (1 - v) + (h[d + a] * (1 - u) + h[d + b] * u) * v; }
  heightAt(x, z) { return this.linAt(x, z); }
  _c(x, z) { return (Math.floor((z + 2048) / 2) & 2047) * N + (Math.floor((x + 2048) / 2) & 2047); }
  roadDist(x, z) { return this.road[this._c(x, z)] / 255 * 40; }
  wetAt(x, z) { return this.wet[this._c(x, z)] / 255; }
  _m(x, z) { return (Math.floor((z + 2048) / 8) & 511) * 512 + (Math.floor((x + 2048) / 8) & 511); }
  /** [forest, moisture, bare rock, open land (0 wild, ~.4 meadow, ~.67 farmland, 1 built)] 0–1 */
  coverAt(x, z, o = []) { const k = this._m(x, z) * 4; for (let c = 0; c < 4; c++) o[c] = this.cover[k + c] / 255; return o; }
  shoreAt(x, z) { return THREE.DataUtils.fromHalfFloat(this.shore[this._m(x, z)]); }
  dispose() { this.gone = true; for (const w of this.workers) w.terminate(); for (const t of [...Object.values(this.tex), this.farH, this.farI]) t.dispose(); for (const k of ['uHeight', 'uSlope', 'uLight', 'uShore', 'uCover', 'uFarH', 'uFarI']) G[k].value = null; G.uWin.value.set(0, 0, -1, -1); }
}
