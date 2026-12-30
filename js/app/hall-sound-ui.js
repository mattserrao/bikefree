// The Hour record's sound: the velodrome's crowd, chants and tunnel, and two commentators who follow your ride. What happens: js/hall-sound/director.js;
// what it sounds like: mixer.js; where and which: velodrome.js. Settings › Sound: "Velodrome crowd" and "Commentators", each with its volume. Without
// js/hall-sound/commentary.js and audio/hall/voices.mp3 (they can be deleted) there are no commentators and nothing else changes. [hour sound, 30 Dec 2026]
// (Part of the app: js/app.js imports every module in js/app/.)
import { sound } from '../sound.js';
import { log, session, settings } from './core.js';
import { isPhone } from '../settings.js';
import { Mixer } from '../hall-sound/mixer.js';
import { Director } from '../hall-sound/director.js';
import * as pack from '../hall-sound/velodrome.js';
import { hourNow } from './velodrome-ui.js';
import { velo } from './velo-choice.js';
import { world, onRideScreen } from './ride-screen.js';

const BASE = new URL('../../audio/hall/', import.meta.url), STEP_MS = 90, FULL = 1.6;
const vol = (v, top) => Math.max(0, Math.min(1, (Number(v) || 0) / 100)) ** FULL * top;
const wanted = () => !!(settings.sound !== false && (settings.hallSound !== false || settings.commentary !== false));
let run = null, words;
const quiet = (err) => log('app', `Hall sound: ${err?.message || err}`, 'debug');

async function begin() {
  const me = run = { timers: new Set(), talk: null, pos: null };
  words ??= await import('../hall-sound/commentary.js').catch(() => false);
  if (run !== me) return;
  if (!sound.unlock() || !sound.ctx) { run = null; return; }
  me.mix = new Mixer({ ctx: sound.ctx, base: BASE, small: isPhone() }); me.mix.onError = quiet; levels();
  me.dir = new Director({ pack, script: words ? words.SCRIPT : null });
  try { await me.mix.start(); } catch (err) { quiet(err); if (run === me) end(); return; }
  if (run !== me) { me.mix.stop(.1); return; }
  me.ready = true; velo.hallBell = settings.hallSound !== false; if (words && settings.commentary !== false) words.fetchVoices(BASE).catch(quiet);
}
function end(s = 1.5) { const me = run; run = null; velo.hallBell = false; if (!me) return; for (const t of me.timers) clearTimeout(t); me.mix?.stop(s); }
function levels() { run?.mix?.setLevels({ crowd: settings.hallSound === false ? 0 : vol(settings.hallVol, 1.77), voice: settings.commentary === false ? 0 : vol(settings.commentaryVol, 1.43) }); }
/** The settings changed (js/app/settings-ui.js). */
export function applyHallSound(live = {}) { Object.assign(settings, live); if (run && !wanted()) end(.4); else levels(); }

const later = (me, s, f) => { const id = setTimeout(() => { me.timers.delete(id); if (run === me) f(); }, s * 1000); me.timers.add(id); };
/** One line after another, with the small gaps and cut-ins of two people who know each other. */
async function talk(me, names, delay = 0) {
  const mine = me.talk = {}, c = me.mix.ctx; let at = c.currentTime + delay;
  const bytes = names.map((n) => words.line(n, BASE)); for (const b of bytes) b.catch(() => {});
  for (const [i, n] of names.entries()) {
    const l = words.SCRIPT[n]; if (i) at += l.gap; const wait = at - c.currentTime - .15; if (wait > 0) await new Promise((ok) => setTimeout(ok, wait * 1000));
    if (run !== me || me.talk !== mine || settings.commentary === false) return;
    const v = await me.mix.say(bytes[i], { gain: l.who === 'B' ? 1.05 : 1, delay: Math.max(0, at - c.currentTime) }); if (!v) return;
    me.voice = v; me.dir.spoke(v.length); at = v.at + v.length;
  }
}
function act(me, actions) {
  for (const a of actions) {
    if (a.delay > 1 && !a.number && !a.late && a.play !== 'countcrowd') { later(me, a.delay, () => act(me, [{ ...a, delay: 0 }])); continue; }
    if (a.heat != null) me.mix.setHeat(a.heat, a.over);
    if (a.play) me.mix.play(a.play, a);
    if (a.say && settings.commentary !== false) talk(me, a.say, a.delay);
    if (a.number && words && settings.commentary !== false) { const n = a.number; me.mix.say(words.line(`n${n}`, BASE), { gain: 1.05 + (10 - n) * .03, delay: Math.max(0, a.delay - words.COUNT[10 - n]), dip: .8 }); }
    if (a.cheer) world?.cheer?.();
    if (a.end) end(4);
  }
}
/** Where you are, between two of the ride's ticks. */
function here(me, h) {
  const now = performance.now(); if (me.pos !== h.pos) { me.pos = h.pos; me.posAt = now; }
  return ((h.pos + (h.moving ? h.v * Math.min(1.2, (now - me.posAt) / 1000) : 0)) / h.total) * pack.LAP;
}
setInterval(() => {
  const h = onRideScreen && !document.hidden ? hourNow() : null;
  if (!h || (h.over && !run)) { if (run && !document.hidden) end(); return; }
  if (!run) { if (wanted() && !h.over) begin(); return; }
  const me = run; if (!me.ready) return;
  const s = here(me, h); me.mix.setZone(pack.zoneAt(s), h.moving ? Math.min(1, h.v / 8) : 0);
  if (h.over) { if (!me.over) { me.over = true; me.talk = null; act(me, me.dir.over({ ahead: h.record })); } return; }
  if (h.line) act(me, me.dir.atLine());
  else { if (!me.off) { me.off = true; me.talk = null; me.voice?.stop(.25); }   // (GO: whoever was speaking stops)
    act(me, me.dir.update({ t: h.t, s, v: h.v, watts: h.watts, gapM: h.gapM, moving: h.moving })); }
}, STEP_MS);
document.addEventListener('bf:ride-closed', () => end());
export const hallSound = { get run() { return run; } };   // (tools/velodrome/sound_check.mjs)
