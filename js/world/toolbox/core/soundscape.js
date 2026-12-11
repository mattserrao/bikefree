// The soundscape (lifted from Long Valley's, 11 Dec 2026 — landmarks/longvalley/soundscape.js is now its sources): synthesized,
// positional ambience for any map or route scene, through the world-sound mixer (core/sound.js: quiet, Settings → World
// sounds); no audio files. Louder the nearer the source, panned to its side (the camera's right).
//
//   const grid = new SourceGrid();  grid.add(kind, x, z, r, gain, extra)       the sources (a map's or a scene's builder:
//                                                                             toolbox/life/sound-sources.js, longvalley/soundscape.js)
//   const S = new Soundscape({ grid, loops: loopsFor(gridKinds(grid)), sample, hour, paused, rules })
//   S.tick(time, camera); S.setNight(v); S.dispose()
//
// Source kinds — loops: surf, lap, sluice, falls, fountain, cafe, market, vines/cicadas, traffic, crowd; one-shots: bell (f, count),
// ding (a small bell), cows (bells; rules.cowbells false: lowing), cowbells, cattle (lowing), sheep, goats, farm (a rooster),
// gulls, sealions, whales, ducks, horn, train, pa, busker, ravens, coyotes, birds; area hints: woods, open, desert, town,
// windy (the wind bed louder). The wind bed and the crickets always.
import { worldSound } from './sound.js';
import { WIND } from '../atmosphere/wind.js';

export const SOUND_CELL_M = 250;
const TAU = Math.PI * 2;
const clamp = (v, a = 0, b = 1) => (v < a ? a : v > b ? b : v);

// ---------------------------------------------------------------- pure parts (test/lv-soundscape.test.mjs, test/soundscape.test.mjs)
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
export const LOOPS = {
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
  // ---- [11 Dec, the other maps] (toolbox/life/sound-sources.js builds their sources)
  traffic(ctx, out) {   // a city's distant traffic: a low rumble with a tyre hiss over it, slowly breathing
    const g = gainNode(ctx, .7, out);
    return [nz(ctx, g, { kind: 'brown', freq: 140, q: .6, gain: 2.2 }), nz(ctx, g, { kind: 'white', type: 'bandpass', freq: 900, q: .5, gain: .035 }),
      lfo(ctx, .07, .18, g.gain), lfo(ctx, .19, .08, g.gain)];
  },
  crowd(ctx, out) {   // a crowd at the roadside: a bright babble that swells and ebbs (race day, a start and finish)
    const sw = gainNode(ctx, .6, out);
    return [nz(ctx, sw, { kind: 'brown', type: 'bandpass', freq: 520, q: .9, gain: 3.4 }), nz(ctx, sw, { kind: 'white', type: 'bandpass', freq: 1500, q: .8, gain: .09 }),
      lfo(ctx, .13, .22, sw.gain), lfo(ctx, .31, .1, sw.gain), lfo(ctx, 2.7, .06, sw.gain)];
  },
  falls(ctx, out) {   // a waterfall's roar: deep, broad and steady
    const g = gainNode(ctx, .9, out);
    return [nz(ctx, g, { kind: 'brown', freq: 380, q: .4, gain: 2.2 }), nz(ctx, g, { kind: 'white', type: 'bandpass', freq: 1300, q: .3, gain: .16 }), lfo(ctx, .11, .06, g.gain)];
  },
};

// the one-shots: (ctx, out, level, t, rnd) → seconds they last
export const SHOT = {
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
  // ---- [11 Dec, the other maps]
  /** A tow-boat's or a river boat's horn: one long blast, or a long and a short, on two low reedy notes. */
  horn(ctx, out, level, t, rnd) {
    const f = 92 + rnd() * 30, blasts = rnd() < .5 ? [[0, 2.2]] : [[0, 1.6], [2.1, .6]];
    for (const [s, d] of blasts) for (const [m, k] of [[1, 1], [1.26, .7], [2, .35]]) {
      const o = ctx.createOscillator(), e = gainNode(ctx, 0); o.type = 'sawtooth'; o.frequency.value = f * m;
      e.gain.setValueAtTime(0, t + s); e.gain.linearRampToValueAtTime(.05 * k * level, t + s + .12); e.gain.setValueAtTime(.05 * k * level, t + s + d - .2); e.gain.linearRampToValueAtTime(0, t + s + d);
      o.connect(filter(ctx, 'lowpass', 700, .9, e)); e.connect(out); o.start(t + s); o.stop(t + s + d + .05);
    }
    return 4;
  },
  /** A raven: two to four hoarse "kraa"s. */
  raven(ctx, out, level, t, rnd) {
    let s = t;
    for (let n = 2 + Math.floor(rnd() * 3); n > 0; n--) {
      const f = 420 + rnd() * 120, o = ctx.createOscillator(), e = gainNode(ctx, 0); o.type = 'sawtooth';
      o.frequency.setValueAtTime(f * 1.15, s); o.frequency.linearRampToValueAtTime(f * .8, s + .28);
      const r = lfo(ctx, 55, f * .12, o.frequency);
      env(e, s, .02, .05 * level, .32);
      o.connect(filter(ctx, 'bandpass', 1100, 1.6, e)); e.connect(out); o.start(s); o.stop(s + .36); r.stop(s + .36);
      s += .45 + rnd() * .25;
    }
    return s - t + .3;
  },
  /** A duck: a few nasal quacks. */
  duck(ctx, out, level, t, rnd) {
    let s = t;
    for (let n = 1 + Math.floor(rnd() * 4); n > 0; n--) {
      const o = ctx.createOscillator(), e = gainNode(ctx, 0); o.type = 'sawtooth';
      o.frequency.setValueAtTime(330 + rnd() * 40, s); o.frequency.linearRampToValueAtTime(250, s + .16);
      env(e, s, .01, .05 * level, .18);
      o.connect(filter(ctx, 'bandpass', 1250, 4, e)); e.connect(out); o.start(s); o.stop(s + .2);
      s += .2 + rnd() * .15;
    }
    return s - t + .2;
  },
  /** A sea lion's bark: a few harsh, honking barks. */
  sealion(ctx, out, level, t, rnd) {
    let s = t;
    for (let n = 2 + Math.floor(rnd() * 4); n > 0; n--) {
      const f = 210 + rnd() * 60, o = ctx.createOscillator(), e = gainNode(ctx, 0); o.type = 'sawtooth';
      o.frequency.setValueAtTime(f, s); o.frequency.linearRampToValueAtTime(f * 1.25, s + .08); o.frequency.linearRampToValueAtTime(f * .9, s + .22);
      const r = lfo(ctx, 38, f * .2, o.frequency);
      env(e, s, .015, .06 * level, .25);
      o.connect(filter(ctx, 'bandpass', 700, 2, e)); e.connect(out); o.start(s); o.stop(s + .3); r.stop(s + .3);
      s += .32 + rnd() * .2;
    }
    return s - t + .3;
  },
  /** A whale's blow: a breathy whoosh offshore. */
  spout(ctx, out, level, t) {
    burst(ctx, out, t, 'bandpass', 900, .5, .07 * level, 1.6);
    burst(ctx, out, t + .05, 'lowpass', 300, .7, .09 * level, 1.2);
    return 2;
  },
  /** A train passing the station: a rumble that swells and fades, the wheels' beat on the joints, a two-note horn. */
  train(ctx, out, level, t, rnd) {
    const src = ctx.createBufferSource(); src.buffer = worldSound.noise('brown', 4); src.loop = true;
    const f = filter(ctx, 'lowpass', 260, .6), g = gainNode(ctx, 0); env(g, t, 5, .5 * level, 14);
    src.connect(f).connect(g).connect(out); src.start(t, rnd() * 3); src.stop(t + 14.2);
    for (let k = 0; k < 16; k++) burst(ctx, out, t + 3 + k * .42 + (k % 2) * .12, 'bandpass', 380, 1.4, .04 * level * Math.sin(Math.PI * k / 16), .08);
    if (rnd() < .6) for (const [m, s] of [[1, 0], [1.19, 0], [1, .9]]) tone(ctx, out, 'sawtooth', 311 * m, 311 * m, t + 1.2 + s, .7, .012 * level, .05);
    return 15;
  },
  /** A loudspeaker: an announcer's voice, words without meaning, through a horn's narrow band. */
  pa(ctx, out, level, t, rnd) {
    let s = t;
    const o = ctx.createOscillator(); o.type = 'sawtooth'; o.frequency.setValueAtTime(150, t);
    const e = gainNode(ctx, 0), bp = filter(ctx, 'bandpass', 1400, 1.4, e), bp2 = filter(ctx, 'bandpass', 700, 2.2, e);
    o.connect(bp); o.connect(bp2); e.connect(filter(ctx, 'highpass', 400, .7, out));
    e.gain.setValueAtTime(0, t);
    for (let w = 4 + Math.floor(rnd() * 6); w > 0; w--) {
      const d = .14 + rnd() * .22;
      o.frequency.linearRampToValueAtTime(130 + rnd() * 70, s + d * .5);
      e.gain.linearRampToValueAtTime(.05 * level, s + .03); e.gain.setValueAtTime(.05 * level, s + d - .04); e.gain.linearRampToValueAtTime(0, s + d);
      s += d + .05 + rnd() * .12;
    }
    o.start(t); o.stop(s + .1);
    return s - t + .4;
  },
  /** A cheer going up from the crowd. */
  cheer(ctx, out, level, t, rnd) {
    const src = ctx.createBufferSource(); src.buffer = worldSound.noise('white', 2); src.loop = true;
    const f = filter(ctx, 'bandpass', 1100 + rnd() * 400, .7), g = gainNode(ctx, 0);
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(.06 * level, t + .6); g.gain.linearRampToValueAtTime(.04 * level, t + 1.8); g.gain.linearRampToValueAtTime(0, t + 3.2);
    src.connect(f).connect(g).connect(out); src.start(t); src.stop(t + 3.3);
    return 3.5;
  },
  /** A cow lowing (a range cow, a dairy cow: no bell). */
  moo(ctx, out, level, t, rnd) {
    const f = 105 + rnd() * 30, d = .9 + rnd() * .7, o = ctx.createOscillator(), e = gainNode(ctx, 0); o.type = 'sawtooth';
    o.frequency.setValueAtTime(f * .9, t); o.frequency.linearRampToValueAtTime(f * 1.1, t + d * .3); o.frequency.linearRampToValueAtTime(f * .85, t + d);
    e.gain.setValueAtTime(0, t); e.gain.linearRampToValueAtTime(.08 * level, t + .15); e.gain.setValueAtTime(.08 * level, t + d - .25); e.gain.linearRampToValueAtTime(0, t + d);
    o.connect(filter(ctx, 'bandpass', 420, 2.5, e)); o.connect(filter(ctx, 'bandpass', 900, 3, gainNode(ctx, .35, e))); e.connect(out);
    o.start(t); o.stop(t + d + .05);
    return d + .3;
  },
  /** A coyote's howl at dusk: a rising, wavering note and a yip or two. */
  coyote(ctx, out, level, t, rnd) {
    const f = 560 + rnd() * 120, o = ctx.createOscillator(), e = gainNode(ctx, 0);
    o.frequency.setValueAtTime(f, t); o.frequency.linearRampToValueAtTime(f * 1.7, t + .9); o.frequency.linearRampToValueAtTime(f * 1.5, t + 2); o.frequency.linearRampToValueAtTime(f * 1.1, t + 2.5);
    const v = lfo(ctx, 6, f * .03, o.frequency);
    e.gain.setValueAtTime(0, t); e.gain.linearRampToValueAtTime(.035 * level, t + .5); e.gain.setValueAtTime(.035 * level, t + 2); e.gain.linearRampToValueAtTime(0, t + 2.6);
    o.connect(e).connect(out); o.start(t); o.stop(t + 2.7); v.stop(t + 2.7);
    for (let k = 0; k < 2; k++) tone(ctx, out, 'triangle', f * 1.9, f * 1.4, t + 2.9 + k * .22, .12, .02 * level, .01);
    return 3.8;
  },
  /** A busker's tune across the path: a few plucked notes on a pentatonic scale. */
  busker(ctx, out, level, t, rnd) {
    const scale = [196, 220, 247, 294, 330, 392, 440]; let s = t;
    for (let n = 6 + Math.floor(rnd() * 6); n > 0; n--) {
      const f = scale[Math.floor(rnd() * scale.length)];
      const o = ctx.createOscillator(), e = gainNode(ctx, 0); o.type = 'triangle'; o.frequency.value = f;
      env(e, s, .004, .03 * level, .9);
      o.connect(filter(ctx, 'lowpass', 1800, .7, e)); e.connect(out); o.start(s); o.stop(s + 1);
      s += .22 + rnd() * .2;
    }
    return s - t + 1;
  },
};

// ---------------------------------------------------------------- the engine
/** Long Valley's loops (the ones its sources need). */
export const BASE_LOOPS = ['wind', 'surf', 'lap', 'sluice', 'fountain', 'cafe', 'cicadas', 'crickets'];
/** The loop each source kind plays through (kinds not here are one-shots or area hints). */
export const LOOP_OF = { surf: 'surf', lap: 'lap', sluice: 'sluice', fountain: 'fountain', cafe: 'cafe', market: 'cafe', vines: 'cicadas', cicadas: 'cicadas',
  traffic: 'traffic', crowd: 'crowd', falls: 'falls' };
/** The loops a set of source kinds needs: the wind, the crickets, and each kind's own. */
export function loopsFor(kinds, extra = []) {
  const s = new Set(['wind', 'crickets', ...extra]);
  for (const k of kinds) if (LOOP_OF[k]) s.add(LOOP_OF[k]);
  return [...s];
}
/** The source kinds on a grid. */
export const gridKinds = (grid) => { const s = new Set(); for (const a of grid.cells.values()) for (const x of a) s.add(x.kind); return s; };

/**
 * The soundscape's mixer loop, for any map or scene: the loops set each frame from the loudest source of each kind at the
 * camera (a SourceGrid), the land round the rider (sample), and the one-shots due.
 *   new Soundscape({ grid, prefix, loops, sample(x, z, area, herd), hour(), fixedClock(), paused(), rules })
 *   rules: { cowbells: true (a herd's 'cows' ring bells; false: they low), arrivalBells: false (a fixed clock: the bells
 *            ring as you come into earshot, at most every 3 min), desertCalls: false (ravens by day, a coyote at dusk in
 *            the desert), wind: 1 (the wind bed's level), birds: 1 }
 *   .tick(time, camera)   .setNight(v)   .dispose()
 */
export class Soundscape {
  constructor({ grid, prefix = 'ss', loops = BASE_LOOPS, sample = null, hour = () => KEY_HOUR.midday, fixedClock = () => false, paused = () => false, rules = {}, seed = 90127 } = {}) {
    this.grid = grid; this.prefix = prefix; this.loopNames = loops.filter((n) => LOOPS[n]); this.sample = sample;
    this.hourOf = hour; this.fixedClock = fixedClock; this.pausedOf = paused;
    this.rules = { cowbells: true, arrivalBells: false, desertCalls: false, wind: 1, birds: 1, ...rules };
    this.best = {}; this.area = { woods: 0, pasture: 0, field: 0, town: 0, desert: 0 };
    this.herd = { cows: { l: 0, x: 0, z: 0 }, sheep: { l: 0, x: 0, z: 0 }, goats: { l: 0, x: 0, z: 0 }, farm: { l: 0, x: 0, z: 0 } };
    this.next = {}; this.refs = {}; this.voices = null; this.frame = 0; this.paused = false; this.night = 0; this.lastHour = null;
    this.rx = 1; this.rz = 0; this.bellAt = -1e9; this.bellNear = false;
    let s = seed; this.rnd = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
  }
  setNight(v) { this.night = v; }
  _voices() {
    const V = {};
    for (const name of this.loopNames) {
      let pan = null;
      const v = worldSound.loop(`${this.prefix}-${name}`, (c, out) => { pan = c.createStereoPanner ? c.createStereoPanner() : null; if (pan) pan.connect(out); return LOOPS[name](c, pan || out, this.refs); });
      V[name] = { v, pan, p: 0 };
    }
    return V;
  }
  _set(V, level, p = 0) {
    if (!V) return;
    V.v.set(level);
    if (V.pan && Math.abs(p - V.p) > .04) { V.p = p; V.pan.pan.setTargetAtTime(p, V.pan.context.currentTime, .25); }
  }
  /** A one-shot at a level and pan (through its own panner into the mixer; nothing while the mixer sleeps). */
  shot(name, level, pan, ...args) {
    const c = worldSound.ctx; if (!c || !worldSound.enabled || !worldSound._awake || level < .01) return;
    const p = c.createStereoPanner ? c.createStereoPanner() : c.createGain(); if (p.pan) p.pan.value = clamp(pan, -1, 1);
    p.connect(worldSound.master);
    let dur = 2; try { dur = SHOT[name](c, p, Math.min(1, level), c.currentTime + .03, this.rnd, ...args); } catch { /* */ }
    setTimeout(() => { try { p.disconnect(); } catch { /* */ } }, (dur + 1) * 1000);
  }
  /** Due: the one-shot `key` may sound now (then not again for lo–hi s, longer the fainter `l` is). */
  due(key, time, l, lo, hi) {
    const next = this.next, rnd = this.rnd;
    if (next[key] == null) { next[key] = time + lo * rnd(); return false; }
    if (time < next[key]) return false;
    next[key] = time + (lo + (hi - lo) * rnd()) / Math.max(.25, Math.min(1, .3 + l));
    return true;
  }
  dispose() { if (this.voices) for (const V of Object.values(this.voices)) V.v.stop?.(); this.voices = null; }

  tick(time, cam) {
    if (!cam) return;
    this.frame++;
    const frame = this.frame;
    if ((frame & 7) === 1) this.paused = !!this.pausedOf();   // (the app's ride paused: silence — the mixer sleeps without touch())
    if (this.paused || !worldSound.enabled || !worldSound.touch()) return;
    const V = this.voices ||= this._voices(), best = this.best, area = this.area, herd = this.herd, rnd = this.rnd, R = this.rules;
    const x = cam.position.x, z = cam.position.z, y = cam.position.y, e = cam.matrixWorld.elements;
    { const l = Math.hypot(e[0], e[2]) || 1; this.rx = e[0] / l; this.rz = e[2] / l; }
    if ((frame & 31) === 1 && this.sample) this.sample(x, z, area, herd);
    this.grid.hear(x, z, best);
    const hour = this.hourOf(), night = this.night, day = 1 - night, B = (k) => best[k] || null;
    const panTo = (sx, sz) => panOf(sx, sz, x, z, this.rx, this.rz);
    const pick = (a, b) => (a && b ? (b.l > a.l ? b : a) : a || b || null);
    const shot = (...a) => this.shot(...a), due = (...a) => this.due(...a);
    const L = (k) => B(k)?.l || 0;
    // (area hints on the grid: a scene's woods, open country, desert — the map's land sampled where it has one)
    const woods = Math.max(area.woods, L('woods')), desert = Math.max(area.desert, L('desert')), town = Math.max(area.town, L('town'));
    const pasture = area.pasture, field = Math.max(area.field, L('open'));

    // ---- wind: the shared gusts at the camera (more where a source says it's exposed: a col, a headland)
    const dir = WIND.uWindDir.value, push = windPush(x, z, time, dir.x, dir.y, WIND.uWindK.value);
    V.wind?.v.set(windBedLevel(push, y) * R.wind * (1 + 1.2 * L('windy')));
    if ((frame & 3) === 0 && this.refs.windF) { const t = this.refs.windF.context.currentTime; this.refs.windF.frequency.setTargetAtTime(240 + 380 * push, t, .4); this.refs.windH.frequency.setTargetAtTime(800 + 700 * push, t, .4); }

    // ---- water
    for (const [k, lv] of [['surf', .3], ['lap', .2], ['sluice', .2], ['fountain', .16], ['falls', .34]]) { const b = B(k); if (V[k]) this._set(V[k], lv * (b?.l || 0), b?.l ? panTo(b.x, b.z) : 0); }
    // ---- village life: cafés by day (8–22), the night market in the evening
    const cafe = B('cafe'), mk = B('market'), cafeL = (cafe?.l || 0) * hours(hour, 8, 22) * (.35 + .65 * day), mkL = (mk?.l || 0) * Math.max(hours(hour, 17, 24), night);
    const cv = mkL > cafeL ? mk : cafe;
    this._set(V.cafe, .12 * Math.max(cafeL, mkL), cv?.l ? panTo(cv.x, cv.z) : 0);
    if (Math.max(cafeL, mkL) > .15 && due('clink', time, Math.max(cafeL, mkL), 3, 10)) shot('clink', Math.max(cafeL, mkL), panTo(cv.x, cv.z) + (rnd() - .5) * .4);
    // ---- a city's traffic, a crowd (its cheers), a loudspeaker
    const tr = B('traffic'); if (V.traffic) this._set(V.traffic, .13 * (tr?.l || 0) * (.45 + .55 * day), tr?.l ? panTo(tr.x, tr.z) * .6 : 0);
    const cr = B('crowd'), crL = (cr?.l || 0) * (.3 + .7 * day);
    if (V.crowd) this._set(V.crowd, .16 * crL, cr?.l ? panTo(cr.x, cr.z) * .5 : 0);
    if (crL > .25 && due('cheer', time, crL, 6, 20)) shot('cheer', crL * (.5 + .5 * rnd()), (rnd() - .5) * 1.2);
    const pa = B('pa'); if (pa?.l > .05 && day > .3 && due('pa', time, pa.l, 14, 40)) shot('pa', pa.l, panTo(pa.x, pa.z));
    // ---- nature: cicadas (desert, vines; 9:30–19:30), crickets at night in the open
    const vines = pick(B('vines'), B('cicadas')), cic = Math.max(area.desert, vines?.l || 0) * hours(hour, 9.5, 19.5, 1) * day;
    this._set(V.cicadas, .06 * cic, !area.desert && vines?.l ? panTo(vines.x, vines.z) * .5 : 0);
    const open = Math.min(1, pasture + field + woods * .5 + (R.desertCalls ? desert * .6 : 0)) * (1 - (R.desertCalls ? 0 : desert)) * (1 - town);
    this._set(V.crickets, .04 * night * open);

    // ---- the one-shots
    // farm: cowbells (or lowing), bleats, the rooster in the morning
    const cows = pick(B('cows'), herd.cows), sheep = pick(B('sheep'), herd.sheep), goats = pick(B('goats'), herd.goats), farm = pick(B('farm'), herd.farm);
    if (R.cowbells) { if (cows?.l > .02 && due('cowbell', time, cows.l, .8, 4.5)) shot('cowbell', cows.l * (.4 + .6 * rnd()) * (.4 + .6 * day), panTo(cows.x + (rnd() - .5) * 30, cows.z + (rnd() - .5) * 30)); }
    else if (cows?.l > .02 && due('moo', time, cows.l, 10, 30)) shot('moo', cows.l * (.5 + .5 * rnd()), panTo(cows.x, cows.z));
    const cattle = B('cattle'); if (cattle?.l > .02 && due('moo2', time, cattle.l, 8, 26)) shot('moo', cattle.l * (.5 + .5 * rnd()), panTo(cattle.x + (rnd() - .5) * 40, cattle.z + (rnd() - .5) * 40));
    const bells2 = B('cowbells'); if (bells2?.l > .02 && due('cowbell2', time, bells2.l, .8, 4.5)) shot('cowbell', bells2.l * (.4 + .6 * rnd()) * (.4 + .6 * day), panTo(bells2.x + (rnd() - .5) * 40, bells2.z + (rnd() - .5) * 40));
    if (sheep?.l > .02 && day > .3 && due('bleat', time, sheep.l, 7, 22)) shot('bleat', sheep.l * (.5 + .5 * rnd()), panTo(sheep.x, sheep.z), false);
    if (goats?.l > .02 && day > .3 && due('goat', time, goats.l, 9, 26)) shot('bleat', goats.l * (.5 + .5 * rnd()), panTo(goats.x, goats.z), true);
    const morning = hours(hour, 5.5, 10, .75) * day;
    if (farm?.l > .03 && morning > .2 && due('rooster', time, farm.l, 25, 70)) shot('rooster', farm.l * morning, panTo(farm.x, farm.z));
    // coast: gulls (fewer at night), sea lions, a whale's blow
    const gulls = B('gulls');
    if (gulls?.l > .02 && due('gull', time, gulls.l * (.2 + .8 * day), 5, 18)) shot('gull', gulls.l * (.25 + .75 * day) * (.5 + .5 * rnd()), clamp(panTo(gulls.x, gulls.z) + (rnd() - .5) * .8, -1, 1));
    const sl = B('sealions'); if (sl?.l > .02 && due('sealion', time, sl.l, 5, 16)) shot('sealion', sl.l * (.5 + .5 * rnd()), panTo(sl.x, sl.z));
    const wh = B('whales'); if (wh?.l > .02 && day > .3 && due('spout', time, wh.l, 20, 60)) shot('spout', wh.l, panTo(wh.x, wh.z));
    // water birds, rivers' horns, trains
    const dk = B('ducks'); if (dk?.l > .02 && day > .2 && due('duck', time, dk.l, 6, 20)) shot('duck', dk.l * (.5 + .5 * rnd()), panTo(dk.x, dk.z));
    const hn = B('horn'); if (hn?.l > .02 && due('horn', time, hn.l, 35, 110)) shot('horn', hn.l, panTo(hn.x, hn.z));
    const tn = B('train'); if (tn?.l > .02 && due('train', time, tn.l, 70, 200)) shot('train', tn.l, panTo(tn.x, tn.z));
    const bk = B('busker'); if (bk?.l > .05 && day > .3 && due('busker', time, bk.l, 5, 14)) shot('busker', bk.l, panTo(bk.x, bk.z));
    // ravens (a source, or the desert by day), a coyote at dusk
    const rv = Math.max(L('ravens'), R.desertCalls ? desert * .6 : 0);
    if (rv > .02 && day > .3 && due('raven', time, rv, 12, 40)) shot('raven', rv * (.5 + .5 * rnd()), (rnd() - .5) * 1.4);
    const dusk = Math.max(hours(hour, 19, 23.5, .75), night * .7);
    const coy = Math.max(L('coyotes'), R.desertCalls ? desert : 0) * dusk;
    if (coy > .1 && due('coyote', time, coy, 40, 120)) shot('coyote', coy * .8, (rnd() - .5) * 1.6);
    // woods: birdsong by day (a dawn chorus), an owl at night (a park's trees count as woods: 'birds' sources)
    const birds = Math.min(1, Math.max(woods * 1.4 + field * .25 + pasture * .15, L('birds')) * R.birds) * hours(hour, 5.5, 20.5) * day * (1 + .8 * hours(hour, 5.5, 8.5, .5)) * (1 - area.desert);
    if (birds > .05 && due('bird', time, birds, 2, 9)) shot('bird', Math.min(1, birds) * (.4 + .6 * rnd()), (rnd() - .5) * 1.4);
    if (night > .6 && woods > .25 && due('owl', time, woods, 30, 80)) shot('owl', woods * night * .9, (rnd() - .5) * 1.2);
    // bells: on the hour (the ride's clock), the nearest church in earshot; on a fixed clock (rules.arrivalBells), as you
    // come into earshot of one (at most every 3 minutes), the hour it is
    const hr = Math.floor(hour), b = B('bell');
    if (this.lastHour != null && hr !== this.lastHour && bellsAt(hr)) { if (b?.l > .02) shot('bell', b.l, panTo(b.x, b.z), b.s.f || 330, bellCount(hr)); }
    this.lastHour = hr;
    if (R.arrivalBells && this.fixedClock()) {
      const near = (b?.l || 0) > .12;
      if (near && !this.bellNear && time - this.bellAt > 180 && bellsAt(hr)) { this.bellAt = time; shot('bell', b.l, panTo(b.x, b.z), b.s.f || 330, b.s.count || Math.min(4, bellCount(hr))); }
      this.bellNear = near;
    }
    // a small bell (an incline's car, a tram): rung now and then near its source
    const db = B('ding'); if (db?.l > .05 && due('ding', time, db.l, 25, 60)) shot('bell', db.l * .5, panTo(db.x, db.z), db.s.f || 1250, 2);
  }
}
