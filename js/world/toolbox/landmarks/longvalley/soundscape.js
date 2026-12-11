// Long Valley — the soundscape (11 Dec 2026; owner: "all four families, synthesized, positional … sparse and tasteful").
// Everything synthesised with Web Audio through the world-sound mixer (core/sound.js: quiet, Settings → World sounds); no
// audio files. Louder the nearer the source, panned to its side (the camera's right).
//
//   farm and animals   cowbells near the herds (soft random clanks), a sheep's or a goat's bleat now and then, a rooster
//                      near the farmsteads in the morning — the gorge's cows and the moor's flocks from the hero data, and
//                      the barns the city streams in round the rider (graph-city.js _animals keeps its herds near them)
//   coast and water    the surf under the cliffs and along the shores (a slow, uneven swell), gulls over the harbour and
//                      the headlands, water lapping in the harbour, at the locks and along the lake, the oasis and the
//                      tarn; the rush of the lock sluices and the falls
//   villages           the church bells on the hour (the ride's clock: its day runs dawn to night, 6:00 → 22:00; struck
//                      7 to 21), a fountain's trickle, a café's murmur in the village centres by day (the night market's
//                      in the evening), a cup's clink now and then
//   wind and nature    a wind bed that follows the shared gusts (atmosphere/wind.js bfWindAt at the camera; more on the
//                      heights), cicadas in the desert and the vineyards by day, birdsong in the woods by day (a dawn
//                      chorus), crickets in the fields and an owl in the woods at night
//
// The sources ({ kind, x, z, r, gain }) are built once in finish() into a coarse grid (SOUND_CELL_M): each frame reads the
// camera's one cell, keeps the loudest per kind and sets the loops; the land round the rider (woods, pasture, desert)
// and the nearby barns are sampled twice a second. Nothing plays while the ride is paused (the app's source: paused) —
// without worldSound.touch() the mixer fades out and suspends — nor once the map is gone (dispose: the loops stopped).
import { worldSound } from '../../core/sound.js';
import { WIND } from '../../atmosphere/wind.js';

export const SOUND_CELL_M = 250;
const TAU = Math.PI * 2;
const clamp = (v, a = 0, b = 1) => (v < a ? a : v > b ? b : v);

// ---------------------------------------------------------------- pure parts (test/lv-soundscape.test.mjs)
/** The fall-off with distance d inside radius R: 1 at the source, 0 at R (quadratic). */
export const fall = (d, R) => { const k = 1 - d / R; return k > 0 ? k * k : 0; };

/** The push of the shared wind at (x, z) at time t — atmosphere/wind.js bfWindAt's length: 0.35 between the gusts, up to
 *  1 in one, times the wind's strength k. (dx, dz): the direction it blows toward. */
export function windPush(x, z, t, dx = .8, dz = .6, k = 1) {
  const l = Math.hypot(dx, dz) || 1; dx /= l; dz /= l;
  const along = x * dx + z * dz, across = -x * dz + z * dx;
  const front = .5 + .5 * Math.sin(along * .05 - t * .3 + Math.sin(across * .013 + t * .05) * 2);
  return (.35 + .65 * front * front * front) * k;
}
/** The wind bed's level for a push at a camera height (m): a little more on the heights. */
export const windBedLevel = (push, y = 0) => (.025 + .07 * push) * (1 + clamp((y - 300) / 1500, 0, .5));

/** The ride's clock: its day (graph-world rideDay.f, dawn 0 → night 1) as hours, 6:00 → 22:00 (noon near the sun's top). */
export const clockHour = (f) => 6 + 16 * clamp(f);
/** The clock for a fixed time of day (graph-world timeKey). */
export const KEY_HOUR = { morning: 8, midday: 12.5, golden: 18.5, night: 22.5 };
/** Strokes for the hour (12-hour: 13:00 → 1, noon and midnight → 12). */
export const bellCount = (hour) => { const h = ((Math.floor(hour) % 12) + 12) % 12; return h === 0 ? 12 : h; };
/** The bells strike 7:00 to 21:00 (quiet at night). */
export const bellsAt = (hour) => { const h = Math.floor(hour); return h >= 7 && h <= 21; };
/** 0–1 inside the hours [a, b], easing over `ramp` hours at each end. */
export const hours = (h, a, b, ramp = .75) => clamp(Math.min((h - a) / ramp + .5, (b - h) / ramp + .5));

/** The pan (-1 left … 1 right) of a source at (sx, sz) heard at (x, z) by a camera whose right is (rx, rz). */
export function panOf(sx, sz, x, z, rx, rz) {
  const dx = sx - x, dz = sz - z, d = Math.hypot(dx, dz);
  if (d < 4) return 0;
  return clamp((dx * rx + dz * rz) / d, -1, 1) * .7 * Math.min(1, d / 25);   // (near one, less: it's all round you)
}

/** The sound sources on a coarse grid: add(kind, x, z, r, gain, extra); hear(x, z, out) → out[kind] = the loudest. */
export class SourceGrid {
  constructor(cell = SOUND_CELL_M) { this.cell = cell; this.cells = new Map(); this.count = 0; }
  static key(i, j) { return (i + 32768) * 65536 + (j + 32768); }
  add(kind, x, z, r, gain = 1, extra = null) {
    if (!Number.isFinite(x) || !Number.isFinite(z) || !(r > 0)) return null;
    const s = { kind, x, z, r, gain, ...extra }, c = this.cell;
    for (let i = Math.floor((x - r) / c); i <= Math.floor((x + r) / c); i++) for (let j = Math.floor((z - r) / c); j <= Math.floor((z + r) / c); j++) {
      const k = SourceGrid.key(i, j); let a = this.cells.get(k); if (!a) this.cells.set(k, a = []); a.push(s);
    }
    this.count++;
    return s;
  }
  /** For each kind, the loudest source heard at (x, z) (gain × fall-off): out[kind] = { l, x, z, s }; l 0 where none. */
  hear(x, z, out = {}) {
    for (const k in out) out[k].l = 0;
    const a = this.cells.get(SourceGrid.key(Math.floor(x / this.cell), Math.floor(z / this.cell)));
    if (!a) return out;
    for (let i = 0; i < a.length; i++) {
      const s = a[i], dx = s.x - x, dz = s.z - z, d2 = dx * dx + dz * dz;
      if (d2 >= s.r * s.r) continue;
      const l = s.gain * fall(Math.sqrt(d2), s.r), b = out[s.kind] ||= { l: 0, x: 0, z: 0, s: null };
      if (l > b.l) { b.l = l; b.x = s.x; b.z = s.z; b.s = s; }
    }
    return out;
  }
}

/** Points every `step` m along a polyline of {x, z}. */
export function resample(pts, step) {
  const out = []; if (!pts.length) return out;
  out.push(pts[0]); let carry = 0;
  for (let i = 0; i + 1 < pts.length; i++) {
    const a = pts[i], b = pts[i + 1], l = Math.hypot(b.x - a.x, b.z - a.z);
    let d = step - carry;
    for (; d <= l; d += step) out.push({ x: a.x + (b.x - a.x) * d / l, z: a.z + (b.z - a.z) * d / l });
    carry = l - (d - step);
  }
  return out;
}

// ---------------------------------------------------------------- synthesis
/** Looping noise (the mixer's shared buffers, started at a random point so the voices don't run in step). */
function nz(ctx, out, { kind = 'brown', type = 'lowpass', freq = 400, q = .7, gain = 1 } = {}) {
  const src = ctx.createBufferSource(); src.buffer = worldSound.noise(kind, 4); src.loop = true;
  const f = ctx.createBiquadFilter(); f.type = type; f.frequency.value = freq; f.Q.value = q;
  const g = ctx.createGain(); g.gain.value = gain;
  src.connect(f).connect(g).connect(out); src.start(ctx.currentTime, Math.random() * 3.5);
  return Object.assign(src, { filter: f });
}
/** A slow oscillator added to a parameter (depth either side of its value). */
function lfo(ctx, hz, depth, param, type = 'sine') {
  const o = ctx.createOscillator(), g = ctx.createGain(); o.type = type; o.frequency.value = hz; g.gain.value = depth;
  o.connect(g).connect(param); o.start(ctx.currentTime + Math.random() * .1); return o;
}
const gainNode = (ctx, v, to) => { const g = ctx.createGain(); g.gain.value = v; if (to) g.connect(to); return g; };
const filter = (ctx, type, freq, q, to) => { const f = ctx.createBiquadFilter(); f.type = type; f.frequency.value = freq; f.Q.value = q; if (to) f.connect(to); return f; };
/** An envelope: 0 → peak over `a` s, then down to silence by `dur`. */
function env(g, t, a, peak, dur) { g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(peak, t + a); g.gain.exponentialRampToValueAtTime(.0003, t + dur); }
function tone(ctx, out, type, f0, f1, t, dur, peak, a = .01) {
  const o = ctx.createOscillator(), g = ctx.createGain(); o.type = type;
  o.frequency.setValueAtTime(f0, t); if (f1 !== f0) o.frequency.exponentialRampToValueAtTime(f1, t + dur * .9);
  env(g, t, a, peak, dur); o.connect(g).connect(out); o.start(t); o.stop(t + dur + .05); return o;
}
function burst(ctx, out, t, type, freq, q, peak, dur) {
  const s = ctx.createBufferSource(); s.buffer = worldSound.noise('white', 2);
  const f = filter(ctx, type, freq, q), g = ctx.createGain(); env(g, t, .003, peak, dur);
  s.connect(f).connect(g).connect(out); s.start(t, Math.random() * 1.5); s.stop(t + dur + .05);
}

// the loops: build(ctx, out) → [sources to stop]; `refs` keeps the filters the tick moves
const LOOPS = {
  wind(ctx, out, refs) {
    const a = nz(ctx, out, { kind: 'brown', freq: 320, q: .5, gain: 1.4 }), b = nz(ctx, out, { kind: 'white', type: 'bandpass', freq: 1100, q: .35, gain: .045 });
    refs.windF = a.filter; refs.windH = b.filter; return [a, b];
  },
  surf(ctx, out) {   // the swell: two slow, unrelated waves on the level, the wash brightening at the crest
    const sw = gainNode(ctx, .5, out);
    const a = nz(ctx, sw, { kind: 'brown', freq: 520, q: .4, gain: 1.7 }), b = nz(ctx, sw, { kind: 'white', freq: 2200, q: .3, gain: .1 });
    return [a, b, lfo(ctx, .093, .3, sw.gain), lfo(ctx, .057, .17, sw.gain), lfo(ctx, .093, 240, a.filter.frequency)];
  },
  lap(ctx, out) {
    const g = gainNode(ctx, .45, out);
    return [nz(ctx, g, { kind: 'brown', type: 'bandpass', freq: 480, q: 1.1, gain: 2.4 }), nz(ctx, g, { kind: 'white', type: 'bandpass', freq: 1500, q: 2.5, gain: .05 }),
      lfo(ctx, 1.15, .28, g.gain), lfo(ctx, 1.9, .16, g.gain), lfo(ctx, .37, .1, g.gain)];
  },
  sluice(ctx, out) {
    const g = gainNode(ctx, .85, out);
    return [nz(ctx, g, { kind: 'white', type: 'bandpass', freq: 850, q: .45, gain: .45 }), nz(ctx, g, { kind: 'brown', freq: 260, q: .5, gain: 1.6 }), lfo(ctx, .23, .1, g.gain)];
  },
  fountain(ctx, out) {
    const g = gainNode(ctx, .6, out);
    return [nz(ctx, g, { kind: 'white', type: 'bandpass', freq: 2400, q: 1.2, gain: .5 }), nz(ctx, g, { kind: 'white', type: 'bandpass', freq: 4800, q: 1.8, gain: .22 }),
      lfo(ctx, 8.3, .22, g.gain), lfo(ctx, 12.7, .14, g.gain), lfo(ctx, .5, .1, g.gain)];
  },
  cafe(ctx, out) {   // voices: a low babble whose syllables come and go
    const g = gainNode(ctx, .6, out);
    return [nz(ctx, g, { kind: 'brown', type: 'bandpass', freq: 380, q: 1.3, gain: 3 }), nz(ctx, g, { kind: 'brown', type: 'bandpass', freq: 900, q: 2, gain: 1.1 }),
      lfo(ctx, 3.1, .17, g.gain), lfo(ctx, 4.7, .13, g.gain), lfo(ctx, 1.3, .12, g.gain), lfo(ctx, .21, .1, g.gain)];
  },
  cicadas(ctx, out) {   // two choruses: a narrow hiss pulsed at ~40 Hz, swelling and ebbing
    const st = [];
    for (const [f, hz, sw, k] of [[5200, 42, .11, 1], [4600, 37, .07, .7]]) {
      const swell = gainNode(ctx, .6, out), pulse = gainNode(ctx, .5, swell);
      st.push(nz(ctx, pulse, { kind: 'white', type: 'bandpass', freq: f, q: 9, gain: 3.2 * k }), lfo(ctx, hz, .5, pulse.gain, 'square'), lfo(ctx, sw, .35, swell.gain));
    }
    return st;
  },
  crickets(ctx, out) {   // two crickets: a ~4.5 kHz tone in pulses, in chirps
    const st = [];
    for (const [f, hz, gate, k] of [[4300, 30, 2.4, 1], [4750, 34, 3.1, .6]]) {
      const g = gainNode(ctx, .5 * k, out), p = gainNode(ctx, .5, g), o = ctx.createOscillator(); o.frequency.value = f; o.connect(p); o.start();
      st.push(o, lfo(ctx, hz, .5, p.gain, 'square'), lfo(ctx, gate, .5 * k, g.gain, 'square'));
    }
    return st;
  },
};

// the one-shots: (ctx, out, level, t, rnd) → seconds they last
const SHOT = {
  /** A cowbell: a few inharmonic partials, a knock of the clapper; often struck twice. */
  cowbell(ctx, out, level, t, rnd) {
    const f0 = 520 + rnd() * 380, n = rnd() < .4 ? 2 : 1;
    for (let k = 0; k < n; k++) {
      const s = t + k * (.13 + rnd() * .14), l = level * (k ? .6 : 1);
      for (const [m, g, d] of [[1, 1, .5], [1.51, .55, .38], [2.1, .4, .3], [2.73, .25, .22], [3.6, .15, .15]]) tone(ctx, out, 'sine', f0 * m, f0 * m, s, d, .06 * g * l, .004);
      burst(ctx, out, s, 'bandpass', 1800, 1.5, .03 * l, .03);
    }
    return 1;
  },
  /** A bleat: a buzzy voice with its quaver, through two formants; a goat's higher and quicker. */
  bleat(ctx, out, level, t, rnd, goat = false) {
    const f0 = (goat ? 470 : 300) * (.9 + rnd() * .25), dur = .55 + rnd() * .45;
    const o = ctx.createOscillator(); o.type = 'sawtooth';
    o.frequency.setValueAtTime(f0 * 1.06, t); o.frequency.linearRampToValueAtTime(f0, t + .14); o.frequency.linearRampToValueAtTime(f0 * .9, t + dur);
    const vib = lfo(ctx, 6.5, f0 * .02, o.frequency);
    const q = gainNode(ctx, .55), trem = lfo(ctx, goat ? 27 : 19, .45, q.gain, 'triangle');
    const e = ctx.createGain(); e.gain.setValueAtTime(0, t); e.gain.linearRampToValueAtTime(.07 * level, t + .06); e.gain.setValueAtTime(.07 * level, t + dur - .15); e.gain.exponentialRampToValueAtTime(.0003, t + dur);
    e.connect(out);
    o.connect(q); q.connect(filter(ctx, 'bandpass', goat ? 1300 : 950, 3, e)); q.connect(filter(ctx, 'bandpass', 2400, 4, gainNode(ctx, .4, e)));
    o.start(t); for (const x of [o, vib, trem]) x.stop(t + dur + .05);
    return dur + .2;
  },
  /** A rooster: cock-a-doodle-doo — four syllables, the last long, rising then falling, a rasp on it. */
  rooster(ctx, out, level, t, rnd) {
    const k = .9 + rnd() * .2, o = ctx.createOscillator(); o.type = 'sawtooth';
    const e = gainNode(ctx, 0), rasp = lfo(ctx, 46, 18, o.frequency);
    e.gain.setValueAtTime(0, t);
    for (const [s, d, f0, f1, f2] of [[0, .11, 520, 700, 700], [.15, .11, 640, 720, 720], [.31, .13, 700, 820, 820], [.5, .8, 820, 930, 560]]) {
      o.frequency.setValueAtTime(f0 * k, t + s); o.frequency.linearRampToValueAtTime(f1 * k, t + s + d * .35); o.frequency.linearRampToValueAtTime(f2 * k, t + s + d);
      e.gain.setValueAtTime(0, t + s); e.gain.linearRampToValueAtTime(.05 * level, t + s + .025); e.gain.setValueAtTime(.05 * level, t + s + d - .04); e.gain.linearRampToValueAtTime(0, t + s + d);
    }
    o.connect(filter(ctx, 'bandpass', 1300, 2.5, e)); o.connect(filter(ctx, 'bandpass', 2600, 3, gainNode(ctx, .5, e)));
    e.connect(filter(ctx, 'lowpass', 4000, .7, out));
    o.start(t); o.stop(t + 1.4); rasp.stop(t + 1.4);
    return 1.6;
  },
  /** Gulls: one to four calls, "kyow", each a little lower. */
  gull(ctx, out, level, t, rnd) {
    const n = 1 + Math.floor(rnd() * 4), base = 1150 + rnd() * 300; let s = t;
    for (let k = 0; k < n; k++) {
      const f = base * (1 - k * .04), o = ctx.createOscillator(), e = gainNode(ctx, 0); o.type = 'sawtooth';
      o.frequency.setValueAtTime(f, s); o.frequency.linearRampToValueAtTime(f * 1.45, s + .06); o.frequency.exponentialRampToValueAtTime(f * 1.05, s + .32);
      env(e, s, .03, .045 * level, .38);
      o.connect(filter(ctx, 'bandpass', 2300, 3.5, e)); e.connect(out); o.start(s); o.stop(s + .42);
      s += .32 + rnd() * .12;
    }
    return s - t + .5;
  },
  /** A church bell's toll (its hum, prime, minor third, fifth, nominal …), `count` strokes 2.4 s apart. */
  bell(ctx, out, level, t, rnd, f = 330, count = 1) {
    for (let k = 0; k < count; k++) {
      const s = t + k * 2.4;
      for (const [m, g, d] of [[.5, .35, 6.5], [1, .6, 5], [1.19, .3, 3.5], [1.5, .2, 3], [2, .45, 2.8], [2.51, .15, 1.8], [3.01, .12, 1.3]]) tone(ctx, out, 'sine', f * m * (1 + (rnd() - .5) * .002), f * m, s, d, .05 * g * level, .006);
      burst(ctx, out, s, 'bandpass', 2400, 1, .015 * level, .04);
    }
    return count * 2.4 + 7;
  },
  /** A bird: a warble, a two-note call repeated, a trill, or a fluty phrase. */
  bird(ctx, out, level, t, rnd) {
    const style = Math.floor(rnd() * 4), pk = .03 * level; let s = t;
    if (style === 0) for (let n = 6 + Math.floor(rnd() * 7); n > 0; n--) { const d = .04 + rnd() * .05, f = 2500 + rnd() * 3500; tone(ctx, out, 'sine', f, f * (.8 + rnd() * .5), s, d, pk, .006); s += d + .02 + rnd() * .03; }
    else if (style === 1) { const hi = 3900 + rnd() * 600; for (let n = 3 + Math.floor(rnd() * 3); n > 0; n--) { tone(ctx, out, 'sine', hi, hi * .95, s, .11, pk, .008); tone(ctx, out, 'sine', hi * .74, hi * .7, s + .15, .1, pk * .8, .008); s += .34; } }
    else if (style === 2) { const f = 3800 + rnd() * 1200; for (let n = 10 + Math.floor(rnd() * 9); n > 0; n--) { tone(ctx, out, 'sine', f, f * .84, s, .035, pk * .8, .004); s += .06; } }
    else for (let n = 4 + Math.floor(rnd() * 4); n > 0; n--) { const d = .12 + rnd() * .14, f = 1700 + rnd() * 1500; tone(ctx, out, 'sine', f, f * (.85 + rnd() * .35), s, d, pk * 1.1, .02); s += d + .04 + rnd() * .08; }
    return s - t + .3;
  },
  /** An owl: hoo … hu-hoooo (the last one wavering). */
  owl(ctx, out, level, t, rnd) {
    const f = 380 + rnd() * 60;
    for (const [s, d, wav] of [[0, .6, 0], [1.8, .16, 0], [2.05, .95, 1]]) {
      const o = ctx.createOscillator(), e = gainNode(ctx, 0); o.frequency.setValueAtTime(f * 1.03, t + s); o.frequency.linearRampToValueAtTime(f * .96, t + s + d);
      e.gain.setValueAtTime(0, t + s); e.gain.linearRampToValueAtTime(.05 * level, t + s + d * .25); e.gain.linearRampToValueAtTime(0, t + s + d);
      const w = gainNode(ctx, 1, out); e.connect(w); let tr = null; if (wav) tr = lfo(ctx, 13, .4, w.gain);
      o.connect(e); o.start(t + s); o.stop(t + s + d + .05); tr?.stop(t + s + d + .05);
    }
    return 3.3;
  },
  /** A cup set down on a saucer. */
  clink(ctx, out, level, t, rnd) {
    const f = 2600 + rnd() * 1400;
    tone(ctx, out, 'sine', f, f, t, .16, .02 * level, .002); tone(ctx, out, 'sine', f * 2.7, f * 2.7, t, .09, .008 * level, .002);
    if (rnd() < .4) tone(ctx, out, 'sine', f * 1.12, f * 1.12, t + .09, .12, .012 * level, .002);
    return .4;
  },
};

// ---------------------------------------------------------------- the module
const BARN = new Set([13, 21, 22]), FARMHOUSE = 20;
const WOODS = new Set([2, 30, 31]), PASTURE = new Set([11, 28, 29]), FIELD = new Set([1, 10, 12, 20, 24, 32]), TOWN = new Set([0, 4, 6, 8]);
// the land sampled round the rider: the spot, 8 at 50 m, 8 at 110 m
const RING = [[0, 0], ...[50, 110].flatMap((r) => [0, 1, 2, 3, 4, 5, 6, 7].map((k) => [Math.cos(k * TAU / 8 + r) * r, Math.sin(k * TAU / 8 + r) * r]))];
const hashN = (n) => { const s = Math.sin(n * 12.9898 + 78.233) * 43758.5453; return s - Math.floor(s); };

export function soundscapeModels(ctx) {
  const { local, host } = ctx;
  const grid = new SourceGrid();
  const best = {};                       // the loudest per kind at the camera (SourceGrid.hear)
  const area = { woods: 0, pasture: 0, field: 0, town: 0, desert: 0 };
  const herd = { cows: { l: 0, x: 0, z: 0 }, sheep: { l: 0, x: 0, z: 0 }, goats: { l: 0, x: 0, z: 0 }, farm: { l: 0, x: 0, z: 0 } };
  const next = {};                       // one-shots: when each may sound next (s)
  const refs = {};
  let voices = null, frame = 0, paused = false, night = 0, lastHour = null, ready = false, rx = 1, rz = 0, push = .5;
  let seed = 90127; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };

  const W = () => host.world || null;
  function build() {
    const J = host.heroJson?.landmarks || [], P = (a) => local(a[0], a[1]);
    const of = (model) => J.filter((l) => l.model === model);
    const line = (pts, step, kind, r, gain = 1) => { for (const q of resample(pts, step)) grid.add(kind, q.x, q.z, r, gain); };
    // ---- coast and water
    for (const l of of('lv_coastcliffs')) {
      const coast = (l.coast || []).map(P); line(coast, 40, 'surf', 320);
      line(coast, 450, 'gulls', 380, .55);
      for (const f of l.fall || []) { const q = P(f); grid.add('sluice', q.x, q.z, 180, .8); }
    }
    for (const l of of('lv_desert')) {
      line((l.seaCliff || []).map((s) => P(s)), 40, 'surf', 300, .9);
      for (const b of l.basin || []) { const q = P(b); grid.add('lap', q.x, q.z, 50, .55); }
    }
    for (const l of of('lv_braise')) {
      const ring = (l.island || []).map(P); if (ring.length) ring.push(ring[0]);
      line(ring, 40, 'surf', 300, .9);
      for (const b of l.birds || []) { const q = P(b); grid.add('gulls', q.x, q.z, 350, .7); }
    }
    for (const l of of('lv_harbour')) {
      const c = P(l.center); grid.add('gulls', c.x, c.z, 700, 1);
      line((l.shore || []).map(P), 40, 'lap', 70, .85);
    }
    for (const l of of('lv_lighthouse')) { const c = P(l.center); grid.add('gulls', c.x, c.z, 500, .7); }
    for (const g of host.world?.json?.effects?.coastLife?.gulls || []) { const q = P(g); grid.add('gulls', q.x, q.z, 400, .8); }
    for (const l of of('lv_lake')) {
      for (const r of l.reeds || []) { const q = P(r); grid.add('lap', q.x, q.z, 80, .7); }
      for (const k of ['jetty', 'boathouse']) if (l[k]?.p) { const q = P(l[k].p); grid.add('lap', q.x, q.z, 60, .8); }
    }
    for (const l of of('lv_locks')) for (const lk of l.locks || []) {
      const pts = (lk.line || []).map(P); if (pts.length < 2) continue;
      const a = pts[0], b = pts[pts.length - 1];
      grid.add('sluice', (a.x + b.x) / 2, (a.z + b.z) / 2, 70, lk.keeper ? 1 : .8);
      for (const q of [a, b]) grid.add('lap', q.x, q.z, 55, .7);
    }
    for (const l of of('lv_gorge')) {
      for (const f of l.falls || []) { const q = P(f); grid.add('sluice', q.x, q.z, 140, .9); }
      if (l.tarn) { const q = P(l.tarn); grid.add('lap', q.x, q.z, 200, .45); }
      for (const c of l.cows || []) { const q = P(c); grid.add('cows', q.x, q.z, 260, Math.min(1, .5 + (c[2] || 6) / 18)); }
    }
    for (const l of of('lv_wall')) { const f = (l.fall || []).map(P); for (const q of [f[0], f[f.length - 1]]) if (q) grid.add('sluice', q.x, q.z, 160, .8); }
    // ---- farm and animals
    for (const l of of('lv_moor')) {
      for (const f of l.flocks || []) { if (!/sheep/i.test(f[2] || '')) continue; const q = P(f); grid.add('sheep', q.x, q.z, 260, Math.min(1, .5 + (f[3] || 8) / 20)); }
      if (l.farm) { const q = P(l.farm); grid.add('farm', q.x, q.z, 350); }
    }
    const placed = host.lvCountryPlaced || [];
    for (const [a, x, z] of placed) {
      if (/lv_cfarmbarn|lv_clongere|lv_cciderpress/.test(a)) grid.add('farm', x, z, 350);
      else if (a === 'lv_cvines') grid.add('vines', x, z, 120);
      else if (a === 'lv_clavoir') grid.add('fountain', x, z, 40, .8);
    }
    // ---- villages: the bells, the fountains, the cafés
    const bells = [];
    const bell = (x, z, f, gain = 1) => { if (bells.some((b) => Math.hypot(b.x - x, b.z - z) < 300)) return; bells.push({ x, z }); grid.add('bell', x, z, 1600, gain, { f }); };
    for (const l of of('lv_kerbrume')) {
      for (const p of l.pieces || []) {
        const q = P(p.p);
        if (/marien/.test(p.k)) bell(q.x, q.z, 262, 1);
        else if (/kirche/.test(p.k)) bell(q.x, q.z, 349, .8);
        else if (/brunnen/.test(p.k)) grid.add('fountain', q.x, q.z, 45);
      }
      for (const k of ['cafe', 'terraces']) for (const c of l[k] || []) { const q = P(c.p); grid.add('cafe', q.x, q.z, 70); }
      const c = P(l.center); grid.add('cafe', c.x, c.z, 220, .6);
    }
    for (const l of of('lv_village')) {
      const c = P(l.center); bell(c.x, c.z, 330, .9); grid.add('cafe', c.x, c.z, 110, .6);
      if (l.fountain?.p) { const q = P(l.fountain.p); grid.add('fountain', q.x, q.z, 45); grid.add('cafe', q.x, q.z, 90, .7); }   // (the square: its fountain)
    }
    for (const l of of('lv_pic')) for (const p of l.props || []) {
      if (p.k === 'fountain' || p.k === 'trough') { const q = P(p.at); grid.add('fountain', q.x, q.z, p.k === 'fountain' ? 45 : 30, p.k === 'fountain' ? 1 : .6); }
    }
    for (const l of of('lv_market')) { const c = P(l.center); grid.add('market', c.x, c.z, 150); }
    // the villages named on their entry boards: the middle of a name's boards
    const named = new Map();
    for (const l of of('lv_country')) for (const sg of l.signs || []) {
      if (sg.kind !== 'village' || !sg.p) continue;
      const q = P(sg.p), k = sg.lines?.[0] || '?', v = named.get(k) || { x: 0, z: 0, n: 0 };
      v.x += q.x; v.z += q.z; v.n++; named.set(k, v);
    }
    for (const v of named.values()) { const x = v.x / v.n, z = v.z / v.n; bell(x, z, 330, .9); grid.add('cafe', x, z, 110, .5); }
    for (const [a, x, z] of placed) {
      if (/lv_cchapel|lv_csailors_chapel/.test(a)) bell(x, z, 440, .7);
      else if (a === 'lv_cabbey') bell(x, z, 294, .9);
    }
    // ---- nature: the vineyards (the desert and the woods: sampled from the land as you ride)
    for (const l of of('lv_vineyards')) for (const p of l.plots || []) { const q = P(p.c); grid.add('vines', q.x, q.z, Math.max(p.w || 40, p.d || 40) / 2 + 100); }
    host.lvSoundStats = { sources: grid.count, cells: grid.cells.size, bells: bells.length }; host.lvSoundGrid = grid;   // (QC, tests)
  }

  /** The land round (x, z) — woods, pasture, fields, town (fractions), the desert — and the barns near by: their herds. */
  function sample(x, z) {
    const w = W(), C = w?.city;
    area.woods = area.pasture = area.field = area.town = 0;
    if (C?.land && C.landAt) {
      for (const [ox, oz] of RING) { const c = C.landAt(x + ox, z + oz); if (WOODS.has(c)) area.woods++; else if (PASTURE.has(c)) area.pasture++; else if (FIELD.has(c)) area.field++; else if (TOWN.has(c)) area.town++; }
      area.woods /= RING.length; area.pasture /= RING.length; area.field /= RING.length; area.town /= RING.length;
    }
    area.desert = w?.desertAt?.(x, z, 0, false) ? 1 : 0;
    for (const k in herd) herd[k].l = 0;
    const chunks = host.buildingChunks; if (!chunks) return;
    const ti = Math.floor(x / 400), tj = Math.floor(z / 400), graze = .25 + .75 * Math.min(1, area.pasture * 1.6);
    for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) for (const o of chunks.get(`${ti + a},${tj + b}`) || []) {
      if (o.hidden || !(BARN.has(o.kind) || o.kind === FARMHOUSE)) continue;
      const d = Math.hypot(o.cx - x, o.cz - z);
      const f = fall(d, 350); if (f > herd.farm.l) Object.assign(herd.farm, { l: f, x: o.cx, z: o.cz });
      if (!BARN.has(o.kind)) continue;
      // (graph-city.js _animals: cattle mostly, near the barns; a flock or goats on some farms; horses on others — silent)
      const h = o.kind === 22 ? 0 : hashN(Math.round(o.cx * 3.1 + o.cz * 1.7)), kind = h < .55 ? 'cows' : h < .7 ? 'sheep' : h < .8 ? 'goats' : null;
      if (!kind) continue;
      const l = fall(d, 500) * graze; if (l > herd[kind].l) Object.assign(herd[kind], { l, x: o.cx, z: o.cz });
    }
  }

  function makeVoices() {
    const V = {};
    for (const name of Object.keys(LOOPS)) {
      let pan = null;
      const v = worldSound.loop(`lv-${name}`, (c, out) => { pan = c.createStereoPanner ? c.createStereoPanner() : null; if (pan) pan.connect(out); return LOOPS[name](c, pan || out, refs); });
      V[name] = { v, pan, p: 0 };
    }
    return V;
  }
  const setV = (V, level, p = 0) => {
    V.v.set(level);
    if (V.pan && Math.abs(p - V.p) > .04) { V.p = p; V.pan.pan.setTargetAtTime(p, V.pan.context.currentTime, .25); }
  };
  /** A one-shot at a level and pan (through its own panner into the mixer; nothing while the mixer sleeps). */
  function shot(name, level, pan, ...args) {
    const c = worldSound.ctx; if (!c || !worldSound.enabled || !worldSound._awake || level < .01) return;
    const p = c.createStereoPanner ? c.createStereoPanner() : c.createGain(); if (p.pan) p.pan.value = clamp(pan, -1, 1);
    p.connect(worldSound.master);
    let dur = 2; try { dur = SHOT[name](c, p, Math.min(1, level), c.currentTime + .03, rnd, ...args); } catch { /* */ }
    setTimeout(() => { try { p.disconnect(); } catch { /* */ } }, (dur + 1) * 1000);
  }
  /** Due: the one-shot `key` may sound now (then not again for lo–hi s, longer the fainter `l` is). */
  const due = (key, time, l, lo, hi) => {
    if (next[key] == null) { next[key] = time + lo * rnd(); return false; }
    if (time < next[key]) return false;
    next[key] = time + (lo + (hi - lo) * rnd()) / Math.max(.25, Math.min(1, .3 + l));
    return true;
  };
  const panTo = (x, z, cx, cz) => panOf(x, z, cx, cz, rx, rz);
  const pick = (a, b) => (a && b ? (b.l > a.l ? b : a) : a || b || null);

  function stop() { if (voices) for (const V of Object.values(voices)) V.v.stop?.(); voices = null; }

  return {
    models: {},
    finish() {
      try { build(); ready = true; } catch (err) { console.warn(`Long Valley soundscape: ${err.message}`); }
      host.own?.({ dispose: stop });
    },
    setNight(v) { night = v; },
    tick(time) {
      const cam = host.camera; if (!ready || !cam) return;
      frame++;
      const w = W();
      if ((frame & 7) === 1) paused = !!w?.source?.()?.paused;   // (the app's ride paused: silence — the mixer sleeps without touch())
      if (paused || !worldSound.enabled || !worldSound.touch()) return;
      const V = voices ||= makeVoices();
      const x = cam.position.x, z = cam.position.z, y = cam.position.y, e = cam.matrixWorld.elements;
      { const l = Math.hypot(e[0], e[2]) || 1; rx = e[0] / l; rz = e[2] / l; }
      if ((frame & 31) === 1) sample(x, z);
      grid.hear(x, z, best);
      const hour = w?.rideDay?.f != null ? clockHour(w.rideDay.f) : KEY_HOUR[w?.timeKey] ?? 12.5;
      const day = 1 - night, B = (k) => best[k] || null;

      // ---- wind: the shared gusts at the camera
      const dir = WIND.uWindDir.value; push = windPush(x, z, time, dir.x, dir.y, WIND.uWindK.value);
      V.wind.v.set(windBedLevel(push, y));
      if ((frame & 3) === 0 && refs.windF) { const t = refs.windF.context.currentTime; refs.windF.frequency.setTargetAtTime(240 + 380 * push, t, .4); refs.windH.frequency.setTargetAtTime(800 + 700 * push, t, .4); }

      // ---- water
      for (const [k, lv] of [['surf', .3], ['lap', .2], ['sluice', .2], ['fountain', .16]]) { const b = B(k); setV(V[k], lv * (b?.l || 0), b?.l ? panTo(b.x, b.z, x, z) : 0); }
      // ---- village life: cafés by day (8–22), the night market in the evening
      const cafe = B('cafe'), mk = B('market'), cafeL = (cafe?.l || 0) * hours(hour, 8, 22) * (.35 + .65 * day), mkL = (mk?.l || 0) * Math.max(hours(hour, 17, 24), night);
      const cv = mkL > cafeL ? mk : cafe;
      setV(V.cafe, .12 * Math.max(cafeL, mkL), cv?.l ? panTo(cv.x, cv.z, x, z) : 0);
      if (Math.max(cafeL, mkL) > .15 && due('clink', time, Math.max(cafeL, mkL), 3, 10)) shot('clink', Math.max(cafeL, mkL), panTo(cv.x, cv.z, x, z) + (rnd() - .5) * .4);
      // ---- nature: cicadas (desert, vines; 9:30–19:30), crickets at night in the open
      const vines = B('vines'), cic = Math.max(area.desert, vines?.l || 0) * hours(hour, 9.5, 19.5, 1) * day;
      setV(V.cicadas, .06 * cic, !area.desert && vines?.l ? panTo(vines.x, vines.z, x, z) * .5 : 0);
      const open = Math.min(1, area.pasture + area.field + area.woods * .5) * (1 - area.desert) * (1 - area.town);
      setV(V.crickets, .04 * night * open);

      // ---- the one-shots
      // farm: cowbells, bleats, the rooster in the morning
      const cows = pick(B('cows'), herd.cows), sheep = pick(B('sheep'), herd.sheep), goats = herd.goats, farm = pick(B('farm'), herd.farm);
      if (cows?.l > .02 && due('cowbell', time, cows.l, .8, 4.5)) shot('cowbell', cows.l * (.4 + .6 * rnd()) * (.4 + .6 * day), panTo(cows.x + (rnd() - .5) * 30, cows.z + (rnd() - .5) * 30, x, z));
      if (sheep?.l > .02 && day > .3 && due('bleat', time, sheep.l, 7, 22)) shot('bleat', sheep.l * (.5 + .5 * rnd()), panTo(sheep.x, sheep.z, x, z), false);
      if (goats.l > .02 && day > .3 && due('goat', time, goats.l, 9, 26)) shot('bleat', goats.l * (.5 + .5 * rnd()), panTo(goats.x, goats.z, x, z), true);
      const morning = hours(hour, 5.5, 10, .75) * day;
      if (farm?.l > .03 && morning > .2 && due('rooster', time, farm.l, 25, 70)) shot('rooster', farm.l * morning, panTo(farm.x, farm.z, x, z));
      // coast: gulls (fewer at night)
      const gulls = B('gulls');
      if (gulls?.l > .02 && due('gull', time, gulls.l * (.2 + .8 * day), 5, 18)) shot('gull', gulls.l * (.25 + .75 * day) * (.5 + .5 * rnd()), clamp(panTo(gulls.x, gulls.z, x, z) + (rnd() - .5) * .8, -1, 1));
      // woods: birdsong by day (a dawn chorus), an owl at night
      const birds = Math.min(1, area.woods * 1.4 + area.field * .25 + area.pasture * .15) * hours(hour, 5.5, 20.5) * day * (1 + .8 * hours(hour, 5.5, 8.5, .5)) * (1 - area.desert);
      if (birds > .05 && due('bird', time, birds, 2, 9)) shot('bird', Math.min(1, birds) * (.4 + .6 * rnd()), (rnd() - .5) * 1.4);
      if (night > .6 && area.woods > .25 && due('owl', time, area.woods, 30, 80)) shot('owl', area.woods * night * .9, (rnd() - .5) * 1.2);
      // bells: on the hour (the ride's clock), the nearest church in earshot
      const hr = Math.floor(hour);
      if (lastHour != null && hr !== lastHour && bellsAt(hr)) { const b = B('bell'); if (b?.l > .02) shot('bell', b.l, panTo(b.x, b.z, x, z), b.s.f || 330, bellCount(hr)); }
      lastHour = hr;
    },
  };
}
