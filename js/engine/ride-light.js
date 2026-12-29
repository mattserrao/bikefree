// The light of a ride that runs from late sun into the blue hour (routes.js "rideLight"), without a stutter: every sky it needs is worked out before the start,
// a step only blends two of them (on logarithms, as the eye sees it), and the steps are small. The city's lamps follow the same clock (terrain.setDusk). [paris treatment, 23 Dec 2026]
//
//   rideLight: { tracks: { wet: [[metre, value], …], lamps: … } (a value with a course of its own, whatever the keys say) [guanajuato], laps: n (the keys count on over n laps; world.rideM is that metre) [monaco], round: true for a lap whose last key is its first look again: every lap the same day [hetch hetchy treatment], turnAz: where the clouds' bright side is held, drift: how far they have moved round by every kilometre (degrees), keys: [{ atM, look }, …] }      each look goes on from the one before it; dusk 0–1: how far the sky has gone over to the blue hour; lamps 0–1; glow: that sky's strength; sunK: how much of the sun's strength is left where pale stone would burn out; night: 0–1 the moonlit sky (its sun is the moon) and even: 1 a sky the same all round: between two even keys with sunK near 0 the light may change its side unseen, from the sunset to the moon [sleepy hollow]
//   const L = new RideLight(world, cfg)      await L.prepare() · L.frame() once a frame · L.sky() in place of sky.js lightSky()
import * as THREE from '../../vendor/three.js';
import { G, SUN } from './lit.js';
import { skyTable, sunColour, duskAt, DUSK_SUN, skyMean, amberSky, nightTone, NIGHT_SUN } from './sky.js';

const W = 128, H = 64, STEP_M = 12, ENV_M = 36, T = THREE.DataUtils.toHalfFloat, F = THREE.DataUtils.fromHalfFloat, ln = (v) => Math.log(Math.max(1e-5, v)), ease = (k) => k * k * (3 - 2 * k), dir = (el, az, o) => { const e = el * Math.PI / 180, a = az * Math.PI / 180; return o.set(Math.sin(a) * Math.cos(e), Math.sin(e), -Math.cos(a) * Math.cos(e)); };
/** the look between two keys: numbers and lists go over evenly, the rest halfway        pure */
export const between = (a, b, k) => (typeof b === 'number' ? (a ?? 0) + (b - (a ?? 0)) * k : Array.isArray(b) ? b.map((v, i) => between(a?.[i], v, k)) : k > .5 ? b : a);
/** each key's look whole: what it does not say goes on from the one before        pure */
export function fullKeys(base, keys) { let l = { ...base }; return keys.map((q) => ({ atM: q.atM, look: (l = { ...l, ...q.look }) })); }
/** where the ride is between its keys → [i, k]        pure */
export function spanAt(keys, s) { let i = 0; while (i < keys.length - 2 && s >= keys[i + 1].atM) i++; const a = keys[i].atM, b = keys[i + 1].atM; return [i, ease(Math.max(0, Math.min(1, (s - a) / Math.max(1, b - a))))]; }

/** a value of its own along the ride: [[metre, value], …], straight lines between        pure */
export function trackAt(L, s) { let i = 0; while (i < L.length && L[i][0] <= s) i++; if (!i) return L[0][1]; if (i === L.length) return L.at(-1)[1]; const [a, u] = L[i - 1], [b, v] = L[i]; return u + (v - u) * (s - a) / Math.max(1e-6, b - a); }

/** a sky (logarithms) the same all the way round: each height's mean        pure */
export function evenSky(sky) { const o = new Float32Array(sky.length); for (let j = 0; j < H; j++) for (let c = 0; c < 3; c++) { let m = 0; for (let i = 0; i < W; i++) m += Math.exp(sky[(j * W + i) * 3 + c]); m = ln(m / W); for (let i = 0; i < W; i++) o[(j * W + i) * 3 + c] = m; } return o; }

export class RideLight {
  constructor(world, cfg) { this.w = world; this.cfg = cfg; this.keys = fullKeys(world.looks.own, cfg.keys); this.level = this.keys.map((q, i, K) => !!K[i + 1] && JSON.stringify(q.look) === JSON.stringify(K[i + 1].look));      // (two keys alike: nothing to blend between them) [sleepy hollow]
    this.s = NaN; this.envS = NaN; this.sunAt = new THREE.Vector3(9, 9, 9); this.landAt = new THREE.Vector3(9, 9, 9); this.D = new Float32Array(W * H * 3); this.ready = false; this.lap = 0; }
  /** The skies of its keys, each with the sun at the middle of the picture (sun: its height alone), as logarithms. */
  async prepare() {
    const had = SUN.clone(), sky = new Map(); for (const q of this.keys) { const el = q.look.sun[0], am = q.look.amber || 0, id = `${el}|${am}`; if (q.look.dusk >= 1 || sky.has(id)) continue; const e = el * Math.PI / 180; SUN.set(Math.cos(e), Math.sin(e), 0); const t = skyTable(W, H), h = t.image.data, o = new Float32Array(W * H * 3), sun = sunColour().clone(); if (am > 0) amberSky(am, h, sun); for (let i = 0; i < W * H; i++) for (let c = 0; c < 3; c++) o[i * 3 + c] = ln(F(h[i * 4 + c])); t.dispose(); sky.set(id, { sky: o, sun: sun.toArray().map(ln) }); SUN.copy(had); await new Promise((r) => setTimeout(r, 0)); }
    for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const c = duskAt((j / (H - 1)) ** 2, .5 + .5 * Math.cos(((i + .5) / W) * Math.PI * 2)); for (let n = 0; n < 3; n++) this.D[(j * W + i) * 3 + n] = ln(c[n]); }
    const dusk = DUSK_SUN.map(ln); for (const q of this.keys) { const k = q.look.dusk || 0, d = sky.get(`${q.look.sun[0]}|${q.look.amber || 0}`), g = ln(q.look.glow ?? 1); q.sky = k >= 1 ? this.D : k > 0 ? d.sky.map((v, i) => v + (this.D[i] + g - v) * k) : d.sky; if (k >= 1 && g) q.sky = this.D.map((v) => v + g); q.sun = d && k < 1 ? d.sun.map((v, i) => v + (dusk[i] + g - v) * k) : dusk.map((v) => v + g); const b = ln(q.look.sunK ?? 1); if (b) q.sun = q.sun.map((v) => v + b); if (q.look.night) this._night(q); if (q.look.even) q.sky = evenSky(q.sky); }
    this.ready = true; this.frame(true);
  }
  /** A key's moonlit sky and moonlight, as sky.js has them for a night's look. */
  _night(q) {
    const id = [q.look.sun[0], q.look.night, q.look.skyK ?? 1].join('|'), kept = (this.nights ||= new Map()).get(id); if (kept) { q.sky = kept; q.sun = NIGHT_SUN.map((v) => ln(v * q.look.night)); return; } const had = SUN.clone(), e = q.look.sun[0] * Math.PI / 180; SUN.set(Math.cos(e), Math.sin(e), 0); const t = skyTable(W, H), h = t.image.data, N = q.look.night * (q.look.skyK ?? 1), o = new Float32Array(W * H * 3); t.dispose(); SUN.copy(had);
    for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const p = (j * W + i) * 4, c = nightTone(F(h[p]), F(h[p + 1]), F(h[p + 2]), 1 - j / (H - 1), N); for (let n = 0; n < 3; n++) o[(j * W + i) * 3 + n] = ln(c[n]); }
    this.nights.set(id, o); q.sky = o; q.sun = NIGHT_SUN.map((v) => ln(v * q.look.night));
  }
  /** The way along the ride; round again after its end it stays evening. ([santorini treatment] linger: { seconds, toM }: once the ride has stopped and the finish view is on, the clock runs on to the keys that lie past its end: the sun goes down before his eyes.) */
  _at() { const L = this.cfg.linger, s = this._way(); if (!L || !this.w._fin) { this.t0 = null; return s; } const now = this.w.lingerT ?? performance.now() / 1000; this.t0 ??= now; this.lapsed = Math.min(1, Math.max(0, (now - this.t0 - (L.waitS || 0)) / L.seconds)); return s + (L.toM - s) * this.lapsed; }
  /** ([monaco, 27 Dec 2026] laps: n): the keys' metres run on over n laps, so that each lap has its own hour; a race of fewer or more laps has the same evening, drawn together or out. After the last key it stays night. */
  _laps() { const w = this.w, s = w.s || 0, src = w.source?.() || {}, end = w.route.dist.at(-1), rid = src.ridden; if (w.lapT != null) return w.lapT * end + s; if (rid == null) return s; if (this.from == null || rid < this.rode - 50) this.from = w._lapFrom ?? s - rid;      /* (_lapFrom: world.js _rideLaps counts from the first frame, this from the engine's first: both the same lap) */ this.rode = rid; const n = Math.max(0, Math.round((this.from + rid - s) / end)), all = w._lapFinish?.ridden, k = all > end * 1.5 ? this.cfg.laps * end / all : 1; return (n * end + s) * k; }
  _way() { const w = this.w, s = w.s || 0; if (this.cfg.laps > 1) { w.rideM = this._laps(); if (w.terrain) w.terrain.rideM = w.rideM; return w.rideM; } if (this.cfg.round) return s; const end = w.route.turnS || w.route.dist.at(-1), last = this.keys.at(-1).atM; if (this.was > end - 400 && s < 400 && (w.source?.().ridden ?? 0) > end) this.lap = 1; else if (s > 400 && s < last && Math.abs(s - this.was) > 400) this.lap = 0; this.was = s; return this.lap ? last : s; }
  frame(force = false) {
    const w = this.w; if (!this.ready || w.lookKey2 !== 'own') { if (w.lookKey2 !== 'own') this.s = NaN; return; } const s = this._at(); if (!force && Math.abs(s - this.s) < STEP_M) return; const far = !(Math.abs(s - this.s) < 300); this.s = s;
    const drift = (this.cfg.drift || 0) * s / 360000; if (drift && !force) G.uSkyTurn.value = -Math.atan2(-Math.cos(this.cfg.turnAz * Math.PI / 180), Math.sin(this.cfg.turnAz * Math.PI / 180)) / (Math.PI * 2) + drift; let [i, k] = spanAt(this.keys, s); const A = this.keys[i], B = this.keys[i + 1]; if (this.level[i]) k = 0; const n = this.n = [i, k], l = { ...A.look }; if (n[0] === this.n0 && n[1] === this.k0 && !force) return; this.n0 = i; this.k0 = k; for (const f in B.look) l[f] = between(A.look[f], B.look[f], k); for (const f in this.cfg.tracks || {}) l[f] = trackAt(this.cfg.tracks[f], s);
    // the sun goes in steps of half a degree (each has the trees' shade worked out again), wider ones once its disc is gone
    l.cleared = true; const want = dir(l.sun[0], l.sun[1], new THREE.Vector3()), step = this.t0 != null ? .0012 : l.dusk > .6 ? .045 : .009; const held = !force && this.sunAt.distanceTo(want) < step; if (!held) { this.sunAt.copy(want); this.sunIs = l.sun; } l.sun = this.sunIs;
    const O = w.terrain?.config?.oldTown, T = O?.litBy === 'lamps' && w.terrain.oldTown?.material?.userData.town?.uTnLit; if (T) T.value = O.lit * (l.lamps ?? 1);      // ([meteora treatment] the old street's windows go out as the day comes)
    if (w.terrain) w.terrain.lampsNow = l.lamps ?? 0;      // ([monaco] floodlights over a stand: bowl-crowd.js "floodK")
    w.looks.own = l; w._setLook('own'); G.uSkyTurn.value = -Math.atan2(-Math.cos(this.cfg.turnAz * Math.PI / 180), Math.sin(this.cfg.turnAz * Math.PI / 180)) / (Math.PI * 2) + drift;
    // (between two keys of the same moonlit sky there is nothing to light anew: only the picture's own tones go over) [sleepy hollow, second round]
    const still = A.look.night && A.sky === B.sky && A.look.cloudK === B.look.cloudK && A.look.halo === B.look.halo; if (still && this.lit === A.sky && !force && !far) return; this.lit = still ? A.sky : null;
    if (still || force || far || Math.abs(s - this.envS) >= ENV_M || k === 0 || k === 1) { this.envS = s; w._light(); } else { this.sky(); w._sunLight(); }
    if (this.landAt.distanceTo(SUN) > .035) { this.landAt.copy(SUN); w.land?.setSun(SUN.toArray()); }
  }
  /** The blend into the sky's own picture, turned to where the sun is. */
  sky() {
    if (!this.n) return; const [i, k] = this.n, a = this.keys[i], b = this.keys[i + 1], P = a.sky, Q = b.sky; if (G.uSky.value?.userData.ride !== this) { G.uSky.value?.dispose(); const t = G.uSky.value = new THREE.DataTexture(new Uint16Array(W * H * 4), W, H, THREE.RGBAFormat, THREE.HalfFloatType); t.userData.ride = this; t.wrapS = THREE.RepeatWrapping; t.minFilter = t.magFilter = THREE.LinearFilter; for (let q = 3; q < W * H * 4; q += 4) t.image.data[q] = T(1); }
    const h = G.uSky.value.image.data, turn = (((Math.atan2(SUN.z, SUN.x) / (Math.PI * 2)) * W) % W + W) % W, t0 = Math.floor(turn), f = turn - t0, row = new Float32Array(W * 3);
    for (let j = 0; j < H; j++) { const o = j * W * 3; for (let q = 0; q < W * 3; q++) row[q] = Math.exp(P[o + q] + (Q[o + q] - P[o + q]) * k); for (let x = 0; x < W; x++) { const u = ((x - t0 + W * 2) % W) * 3, v = ((x - t0 - 1 + W * 2) % W) * 3, d = (j * W + x) * 4; for (let c = 0; c < 3; c++) h[d + c] = T(row[u + c] * (1 - f) + row[v + c] * f); } }
    G.uSky.value.needsUpdate = true; G.uSunCol.value.setRGB(...a.sun.map((v, c) => Math.exp(v + (b.sun[c] - v) * k))); skyMean();
  }
}
