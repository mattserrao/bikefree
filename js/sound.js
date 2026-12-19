// The app's sound (19 Dec 2026, owner: menu music and event sounds; "No ambient noises on rides for right now"). Plays the
// files in audio/ (rendered offline: tools/audio/) through two volume groups:
//   music   the main menu's piece: a quiet opening once, then its fuller part round and round (MENU's loop points)
//   events  short sounds for moments in a ride (CUES): one at a time, the biggest first, the music held down under them
// Browsers allow sound only after a click, tap or key: unlock() is called from one (js/app/sound-ui.js). No Web Audio (tests,
// old browsers): everything here does nothing. No DOM and no settings of its own: configure() is told them.
//
//   sound.configure({ sound, menuMusic, menuMusicVol, eventSounds, eventVol })   the settings (volumes 0–100)
//   sound.unlock()                                    in a click, tap or key: makes or wakes the audio
//   sound.menuStart() / sound.menuStop(fadeS)         the menu's music
//   sound.sceneStart('podium') / sound.sceneStop()   music under a scene (with the events' switch and volume)
//   sound.cue('finish')                               an event (queued, biggest first); { now: true, from: s } at once
const BASE = new URL('../audio/', import.meta.url);
/** The menu's piece (Good Legs, electronic): it lifts at ~12 s; from `end` it goes back to `start` (seconds, sample-exact). */
export const MENU = { file: 'menu.mp3', start: 19.21832199546485, end: 85.42521541950113 };
/** The events: their place in the queue (higher first) and how long one has the floor before the next (seconds). */
export const CUES = {
  countdown:   { rank: 9, holdS: 4.2 },   // three ticks a second apart, then GO at COUNTDOWN_S
  finish:      { rank: 8, holdS: 3 },
  tour:        { rank: 9, holdS: 6.5, over: ['win', 'finish', 'jersey'] },
  win:         { rank: 8, holdS: 3.6, over: ['finish'] },   // (over: it takes the place of these, the same moment's smaller sound)
  level:       { rank: 7, holdS: 2.4 },
  jersey:      { rank: 7, holdS: 2.8 },
  kom:         { rank: 6, holdS: 2.4, over: ['best'] },
  best:        { rank: 6, holdS: 1.8 },
  'last-km':   { rank: 6, holdS: 3 },
  attack:      { rank: 6, holdS: 2.4 },
  'achievement-big': { rank: 5, holdS: 2.8, over: ['achievement'] },
  kit:         { rank: 5, holdS: 1.8 },
  achievement: { rank: 5, holdS: 1.4 },
  lap:         { rank: 4, holdS: 1.6 },
  segment:     { rank: 3, holdS: 1.3 },
  'segment-done': { rank: 3, holdS: 1.3 },
};
export const COUNTDOWN_S = 3;
/** Longer pieces under a scene, stopped with it: the podium's (js/app/ceremony.js). */
export const SCENES = { podium: 'podium.mp3' };
const GATHER_MS = 140;     // moments that land together are put in order first
const WAIT_MS = 8000;      // one that has waited longer than this is dropped: its moment has gone
const REPEAT_MS = 2500;    // the same sound again within this (three achievements at once): once
const DUCK = .4;           // the music under an event
const level = (v, k) => Math.max(0, Math.min(1, (Number(v) || 0) / 100)) ** 1.6 * k;

export class Sound {
  constructor() {
    this.cfg = { sound: true, menuMusic: true, menuMusicVol: 60, eventSounds: true, eventVol: 70 };
    this.ctx = null; this.unlocked = false; this.hidden = false;
    this.buffers = new Map(); this.queue = []; this.last = new Map(); this.busyUntil = 0; this.timer = null;
    this.wantMenu = false; this.menu = null; this.scene = null; this.onError = null;
  }
  get musicOn() { return !!(this.cfg.sound && this.cfg.menuMusic); }
  get eventsOn() { return !!(this.cfg.sound && this.cfg.eventSounds); }

  configure(c = {}) {
    for (const k of Object.keys(this.cfg)) if (c[k] !== undefined) this.cfg[k] = c[k];
    this._levels();
    if (this.wantMenu && this.musicOn) this._menuPlay(); else if (!this.musicOn) this._menuEnd(.3);
    if (!this.eventsOn) { this.queue.length = 0; this.sceneStop(.3); }
  }
  _levels() {
    if (!this.ctx) return;
    const t = this.ctx.currentTime;
    this.music.gain.setTargetAtTime(this.musicOn ? level(this.cfg.menuMusicVol, 1.5) : 0, t, .08);
    this.events.gain.setTargetAtTime(this.eventsOn ? level(this.cfg.eventVol, 1.1) : 0, t, .05);
  }

  /** Call from a click, tap or key. */
  unlock() {
    if (!this.cfg.sound) return false;
    if (!this.ctx) {
      const AC = globalThis.AudioContext || globalThis.webkitAudioContext;
      if (!AC) return false;
      try { this.ctx = new AC({ latencyHint: 'interactive' }); } catch { return false; }
      const c = this.ctx, limit = c.createDynamicsCompressor();
      limit.threshold.value = -8; limit.ratio.value = 6; limit.connect(c.destination);
      this.duck = c.createGain(); this.duck.connect(limit);
      this.music = c.createGain(); this.music.gain.value = 0; this.music.connect(this.duck);
      this.events = c.createGain(); this.events.gain.value = 0; this.events.connect(limit);
      this._levels();
    }
    this.unlocked = true;
    this._session(this.wantMenu && this.musicOn);
    if (this.ctx.state !== 'running' && !this.hidden) this.ctx.resume().catch(() => {});
    if (this.wantMenu && this.musicOn) this._menuPlay();
    return true;
  }
  /** The page hidden (another tab, the phone locked): silent; back: on again. */
  setHidden(h) {
    this.hidden = !!h;
    if (!this.ctx) return;
    if (h) { this.hush?.pause(); this.ctx.suspend().catch(() => {}); } else { this.ctx.resume().catch(() => {}); this._session(!!this.menu); }
  }
  /**
   * iPhone and iPad: web audio is muted by Silent Mode unless an ordinary audio element plays too, so a silent one runs while
   * the menu's music does. On a ride it stops and the session is "ambient": your own music or podcast can keep playing.
   */
  _session(music) {
    const S = globalThis.navigator?.audioSession;
    if (!S) return;   // (Safari only: nowhere else needs it)
    try { S.type = music ? 'playback' : 'ambient'; } catch { /* as it was */ }
    if (music) { this.hush ||= silentElement(); this.hush?.play?.()?.catch?.(() => {}); } else this.hush?.pause?.();
  }

  _load(file) {
    if (!this.buffers.has(file)) {
      const p = fetch(new URL(file, BASE)).then((r) => { if (!r.ok) throw new Error(`${file}: ${r.status}`); return r.arrayBuffer(); }).then((b) => this.ctx.decodeAudioData(b));
      p.catch((err) => { this.buffers.delete(file); this.onError?.(err); });   // (tried again the next time)
      this.buffers.set(file, p);
    }
    return this.buffers.get(file);
  }
  /** The events' files, fetched ahead of a ride so the first one is on time. */
  preload() { if (this.ctx && this.eventsOn) for (const f of [...Object.keys(CUES).map((id) => `${id}.mp3`), ...Object.values(SCENES)]) this._load(f).catch(() => {}); }

  // ---------- The menu's music ----------
  menuStart() { this.wantMenu = true; if (this.unlocked && this.musicOn) { this._session(true); this._menuPlay(); } }
  menuStop(fadeS = 1.8) { this.wantMenu = false; this._menuEnd(fadeS); if (this.ctx) this._session(false); }
  async _menuPlay() {
    if (this.menu || !this.ctx) return;
    const me = this.menu = {};
    let buf;
    try { buf = await this._load(MENU.file); } catch { if (this.menu === me) this.menu = null; return; }
    if (this.menu !== me) return;   // (a ride started, or the music was turned off, while it loaded)
    const c = this.ctx, g = c.createGain(), s = c.createBufferSource();
    s.buffer = buf; s.loop = true; s.loopStart = MENU.start; s.loopEnd = MENU.end;
    s.connect(g).connect(this.music); s.start();
    me.s = s; me.g = g;
  }
  _menuEnd(fadeS) {
    const m = this.menu; this.menu = null;
    if (this.ctx) this.buffers.delete(MENU.file);   // (30 MB decoded: not kept through a ride)
    if (!m?.s) return;
    const t = this.ctx.currentTime;
    m.g.gain.setTargetAtTime(0, t, fadeS / 4); m.s.stop(t + fadeS * 1.5);
    m.s.onended = () => m.g.disconnect();
  }

  // ---------- Under a scene ----------
  async sceneStart(id) {
    if (!SCENES[id] || !this.eventsOn || !this.unlocked) return;
    this.sceneStop(.3);
    const me = this.scene = {};
    let buf;
    try { buf = await this._load(SCENES[id]); } catch { return; }
    if (this.scene !== me) return;   // (skipped meanwhile)
    const c = this.ctx, g = c.createGain(), s = c.createBufferSource();
    s.buffer = buf; s.connect(g).connect(this.events); s.start();
    me.s = s; me.g = g;
  }
  sceneStop(fadeS = 1.6) {
    const m = this.scene; this.scene = null;
    if (!m?.s) return;
    const t = this.ctx.currentTime;
    m.g.gain.setTargetAtTime(0, t, fadeS / 4); m.s.stop(t + fadeS * 1.5);
    m.s.onended = () => m.g.disconnect();
  }

  // ---------- Events ----------
  cue(id, { now = false, from = 0 } = {}) {
    if (!CUES[id] || !this.eventsOn || !this.unlocked || this.hidden) return false;
    const t = performance.now();
    if (t - (this.last.get(id) ?? -1e9) < REPEAT_MS) return false;
    this.last.set(id, t);
    for (const o of CUES[id].over || []) { this.last.set(o, t); this.queue = this.queue.filter((q) => q.id !== o); }
    if (now) { this._play(id, from); return true; }
    this.queue.push({ id, t });
    this._next(GATHER_MS);
    return true;
  }
  _next(ms) {
    if (this.timer != null) return;
    this.timer = setTimeout(() => {
      this.timer = null;
      const t = performance.now();
      this.queue = this.queue.filter((q) => t - q.t < WAIT_MS).sort((a, b) => CUES[b.id].rank - CUES[a.id].rank || a.t - b.t);
      if (!this.queue.length) return;
      if (t >= this.busyUntil) this._play(this.queue.shift().id);
      if (this.queue.length) this._next(Math.max(50, this.busyUntil - performance.now()));
    }, ms);
  }
  async _play(id, from = 0) {
    const hold = Math.max(.5, CUES[id].holdS - from);
    this.busyUntil = performance.now() + hold * 1000;
    const asked = performance.now();
    let buf;
    try { buf = await this._load(`${id}.mp3`); } catch { return; }
    if (!this.eventsOn || performance.now() - asked > 1500) return;   // (too late to belong to its moment)
    const c = this.ctx, s = c.createBufferSource(), t = c.currentTime;
    s.buffer = buf; s.connect(this.events); s.start(t, from);
    const d = this.duck.gain; d.cancelScheduledValues(t); d.setTargetAtTime(DUCK, t, .06); d.setTargetAtTime(1, t + hold, .5);
  }
}

/** Half a second of silence in an <audio> element, looping (made here: no file). */
function silentElement() {
  if (typeof Audio === 'undefined' || typeof btoa === 'undefined') return null;
  const n = 4000, u = new Uint8Array(44 + n).fill(128), v = new DataView(u.buffer), w = (o, s) => { for (let i = 0; i < s.length; i++) u[o + i] = s.charCodeAt(i); };
  w(0, 'RIFF'); v.setUint32(4, 36 + n, true); w(8, 'WAVEfmt '); v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 1, true);
  v.setUint32(24, 8000, true); v.setUint32(28, 8000, true); v.setUint16(32, 1, true); v.setUint16(34, 8, true); w(36, 'data'); v.setUint32(40, n, true);
  const a = new Audio(); a.loop = true; a.setAttribute?.('playsinline', ''); a.src = `data:audio/wav;base64,${btoa(String.fromCharCode(...u))}`;
  return a;
}

export const sound = new Sound();
