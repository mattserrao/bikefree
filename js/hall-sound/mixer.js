// A place's live sound: a crowd that rises and falls, your bike, a tunnel, and people talking over it. Knows nothing of any route: a pack (such as
// js/hall-sound/velodrome.js) says where things are, a director (director.js) says what happens. No DOM, no settings. [hour sound, 30 Dec 2026]
//
//   const m = new Mixer({ ctx, out, base, small })   an AudioContext, where to play into (its destination), the files' folder; small: a phone's speaker
//   await m.start()            the beds, looping, silent until setHeat
//   m.setHeat(h, s)            0 a hum · .5 lively · 1 nobody is sitting down; over s seconds
//   m.setZone(z)               { crowd, bike, tunnel }: how much of each you hear here; out of a tunnel the crowd bursts open
//   m.play(name, { bus, gain, pan, slide, delay, late })   a file once → { length, stop } | null
//   m.say(name, { bytes })     speech: the crowd steps back under it → its length in seconds (0: could not)
//   m.setLevels({ crowd, voice })   0–1 each      m.stop(s)   fades everything and lets go
const LOOPS = ['hum', 'life', 'roar'];
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));

export class Mixer {
  constructor({ ctx, out = ctx.destination, base, small = false }) {
    this.ctx = ctx; this.base = base; this.kept = new Map(); this.live = new Set(); this.heat = 0; this.zone = null; this.dead = false; this.level = { crowd: 1, voice: 1 };
    const c = ctx, G = (v, to) => { const g = c.createGain(); g.gain.value = v; g.connect(to); return g; };
    const F = (type, f, q, gain, to) => { const b = c.createBiquadFilter(); b.type = type; b.frequency.value = f; b.Q.value = q; if (gain != null) b.gain.value = gain; b.connect(to); return b; };
    const limit = c.createDynamicsCompressor(); for (const [k, v] of Object.entries({ threshold: -7, knee: 5, ratio: 14, attack: .003, release: .18 })) limit[k].value = v;
    this.end = G(1, out); limit.connect(this.end);
    // tone: a phone's speaker has no bass and a hard edge, so more body, less edge, and overtones in place of the bass it can't play
    const edge = F('peaking', 3300, .7, small ? -4 : -1.5, limit), body = F('peaking', 460, .7, small ? 4.5 : 1, edge);
    this.master = G(1, F('lowshelf', 180, .7, small ? -3 : 2.5, body));
    if (small) { const bend = c.createWaveShaper(); bend.curve = Float32Array.from({ length: 513 }, (_, i) => Math.tanh(3 * (i / 256 - 1) + .8) - Math.tanh(.8)); bend.connect(F('bandpass', 420, .5, null, G(.7, limit))); this.master.connect(F('lowpass', 190, .7, null, bend)); }
    this.voice = G(1.25, this.master); this.hall = G(1, this.master); this.duck = G(1, this.hall);
    this.muffle = F('lowpass', 20000, .4, null, this.duck); this.crowd = G(1, this.muffle); this.bike = G(0, this.duck);
    const echo = c.createConvolver(); echo.buffer = tunnelEcho(c); echo.connect(this.duck); this.send = G(0, echo); this.bike.connect(this.send);
    this.bed = Object.fromEntries(LOOPS.map((n) => [n, G(0, this.crowd)]));
  }

  _fetch(name) { return fetch(new URL(`${name}.mp3`, this.base)).then((r) => { if (!r.ok) throw new Error(`${name}: ${r.status}`); return r.arrayBuffer(); }); }
  /** Decoded sound is large (a chant: 6 MB), so only what comes back all the time is kept. */
  load(name, keep = false) {
    if (this.kept.has(name)) return this.kept.get(name);
    const p = this._fetch(name).then((b) => this.ctx.decodeAudioData(b));
    if (keep) { this.kept.set(name, p); p.catch(() => this.kept.delete(name)); }
    return p;
  }

  async start() {
    const bufs = await Promise.all([...LOOPS.map((n) => this._fetch(n).then((b) => this.ctx.decodeAudioData(b))), this.load('burst', true)]);
    if (this.dead) return false;
    LOOPS.forEach((n, i) => this._run(seamless(this.ctx, bufs[i]), this.bed[n]));
    this._run(wheels(this.ctx), this.bike); const b = this.ctx.createGain(); b.gain.value = .55; b.connect(this.bike); this._run(breath(this.ctx), b);
    this.on = true; return true;
  }
  _run(buf, to) { const s = this.ctx.createBufferSource(); s.buffer = buf; s.loop = true; s.connect(to); s.start(0, Math.random() * buf.duration * .8); this.live.add(s); }
  _to(p, v, s) { const t = this.ctx.currentTime; p.cancelScheduledValues(t); p.setTargetAtTime(v, t, Math.max(.01, s / 3)); }

  setLevels({ crowd = this.level.crowd, voice = this.level.voice } = {}) { this.level = { crowd, voice }; this._to(this.hall.gain, crowd, .2); this._to(this.voice.gain, 1.25 * voice, .2); }
  setHeat(h, s = 2.5) {
    this.heat = h = clamp(h); const up = (a, b) => clamp((h - a) / (b - a));
    this._to(this.bed.hum.gain, .34 + .3 * up(.05, .45) - .35 * up(.5, 1), s); this._to(this.bed.life.gain, .02 + .78 * up(.12, .6) - .2 * up(.8, 1), s); this._to(this.bed.roar.gain, .8 * up(.55, 1) ** 1.3, s);
  }
  setZone(z, moving = 1) {
    const was = this.zone, left = was?.tunnel && !z.tunnel, s = z.tunnel || left ? .22 : 1.6;
    if (z !== was) {
      this.zone = z; this._to(this.muffle.frequency, z.tunnel ? 260 : 20000, z.tunnel ? .25 : .12); this._to(this.send.gain, z.tunnel ? .95 : 0, .2); this._to(this.crowd.gain, z.crowd, s);
      if (left && this.on) {
        this.play('burst', { gain: .4 + .95 * this.heat });
        const g = this.crowd.gain, t = this.ctx.currentTime; g.cancelScheduledValues(t); g.setTargetAtTime(z.crowd * 1.45, t, .07); g.setTargetAtTime(z.crowd, t + 2.2, 1.4);
      }
    }
    const b = z.bike * .3 * clamp(moving); if (z !== was || Math.abs(b - (this.bikeAt ?? 0)) > .015) { this.bikeAt = b; this._to(this.bike.gain, b, s); }   // (no wheels while you stand)
  }

  async play(name, { bus = 'crowd', gain = 1, pan = 0, slide = null, delay = 0, late = 0, buffer = null } = {}) {
    const asked = this.ctx.currentTime; let b;
    try { b = buffer || await this.load(name); } catch (err) { this.onError?.(err); return null; }
    if (this.dead) return null;
    const c = this.ctx, s = c.createBufferSource(), g = c.createGain(), t = Math.max(c.currentTime, asked + delay); s.buffer = b; g.gain.value = gain; s.connect(g);
    if (c.createStereoPanner && (pan || slide != null)) { const p = c.createStereoPanner(); p.pan.setValueAtTime(pan, t); if (slide != null) p.pan.linearRampToValueAtTime(slide, t + b.duration); g.connect(p); p.connect(this[bus]); } else g.connect(this[bus]);
    s.start(t, late); this.live.add(s); s.onended = () => { this.live.delete(s); g.disconnect(); };
    return { length: b.duration - late, at: t, stop: (f = .3) => { this._to(g.gain, 0, f); try { s.stop(c.currentTime + f * 1.5); } catch { /* ended */ } } };
  }
  /** bytes: a promise of one line's mp3 (js/hall-sound/commentary.js cuts it from its one file). */
  async say(bytes, { gain = 1, delay = 0, dip = .5 } = {}) {
    const asked = this.ctx.currentTime; let buffer;
    try { buffer = await this.ctx.decodeAudioData(await bytes); } catch (err) { this.onError?.(err); return null; }
    const v = await this.play('', { buffer, bus: 'voice', gain: gain * (.5 + .5 * Math.min(1, this.heat * 1.6)), delay: Math.max(0, asked + delay - this.ctx.currentTime) }); if (!v) return null;
    const d = this.duck.gain; d.setTargetAtTime(dip, Math.max(0, v.at - .12), .08); d.setTargetAtTime(1, v.at + v.length - .1, .35); return v;
  }

  stop(s = 1.2) {
    if (this.dead) return; this.dead = true; this.on = false; this._to(this.end.gain, 0, s);
    setTimeout(() => { for (const x of this.live) try { x.stop(); } catch { /* ended */ } this.live.clear(); this.kept.clear(); this.end.disconnect(); }, s * 1500);
  }
}

/** Cut an mp3's padded ends and blend its end into its start, so it goes round without a gap. */
function seamless(c, buf) {
  const r = buf.sampleRate, cut = .08 * r | 0, x = .5 * r | 0, n = buf.length - 2 * cut - x; if (n < x) return buf;
  const o = c.createBuffer(buf.numberOfChannels, n, r);
  for (let ch = 0; ch < buf.numberOfChannels; ch++) { const s = buf.getChannelData(ch), d = o.getChannelData(ch); d.set(s.subarray(cut, cut + n)); for (let i = 0; i < x; i++) { const a = i / x * Math.PI / 2; d[i] = s[cut + i] * Math.sin(a) + s[cut + n + i] * Math.cos(a); } }
  return o;
}
/** Hard walls close by: a flutter between them, then a short tail. */
function tunnelEcho(c) {
  const n = c.sampleRate * 1.1 | 0, b = c.createBuffer(2, n, c.sampleRate);
  for (let ch = 0; ch < 2; ch++) { const d = b.getChannelData(ch); let lp = 0; for (let i = 0; i < n; i++) { lp += ((Math.random() * 2 - 1) - lp) * .35; d[i] = lp * Math.exp(-i / c.sampleRate * 6.5) * .5; } for (let k = 1; k < 16; k++) { const at = (.0165 + ch * .0012) * k * c.sampleRate | 0; if (at < n) d[at] += .8 * (k % 2 ? 1 : -1) * .78 ** k; } }
  return b;
}
/** Boards, tyres and chain: made here, as a track bike has no freewheel to click. */
function wheels(c) {
  const r = c.sampleRate, n = r * 4, b = c.createBuffer(2, n, r), R = () => Math.random() * 2 - 1;
  for (let ch = 0; ch < 2; ch++) {
    const d = b.getChannelData(ch); let a = 0, a2 = 0, h = 0, h2 = 0, k = 0; const seam = r / 5.5 | 0;
    for (let i = 0; i < n; i++) { const t = i / r, w = R(); a += (w - a) * .012; a2 += (a - a2) * .012; h += (w - h) * .5; h2 += (h - h2) * .12; k = k * .9965 + (i % seam < 40 ? R() * .12 : 0); d[i] = a2 * 5.5 * (.85 + .15 * Math.sin(2 * Math.PI * 1.5 * t)) + (h - h2) * .035 * (.75 + .25 * Math.sin(2 * Math.PI * 3 * t)) * (.5 + .5 * Math.sin(2 * Math.PI * 75 * t)) + h2 * .05 + k * .5; }
  }
  return b;
}
function breath(c) {
  const r = c.sampleRate, n = r * 2, b = c.createBuffer(1, n, r), d = b.getChannelData(0); let a = 0, z = 0;
  for (let i = 0; i < n; i++) { const t = i / n, out = t < .5, e = out ? Math.sin(Math.PI * t / .5) ** 1.6 : t > .58 && t < .95 ? Math.sin(Math.PI * (t - .58) / .37) ** 2 * .6 : 0; a += (Math.random() * 2 - 1 - a) * (out ? .16 : .3); z += (a - z) * .05; d[i] = (a - z) * e * .5; }
  return b;
}
