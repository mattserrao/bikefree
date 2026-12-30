// [1.3.2] The ghost (owner: "Ghost rider: your PB on a segment … your best time on a route … gap shown on screen").
//   - a route: each ride of a route to its finish line is timed along the way (the ride clock against the metres ridden,
//     about once a second); saved (not a demo, not a discarded ride) and faster than the best, it's the route's best —
//     per rider, per route, start and finish, on this device. Ride it again and the ghost rides that best beside you
//   - a segment: as you start one, your PB on it (its splits) rides from the line with you, until its time is up
//     (a segment's ghost takes the place of the route's while it lasts)
//   - the gap (a route's, a lap's; a segment's is in its own bubble): a pill on the ride screen — the ghost's time where you are now against yours (+ behind, − ahead)
// The worlds draw it (world.setGhostSource → js/world/toolbox/life/ghost-rider.js). Not in a race (the field is enough).
// (Part of the app: js/app.js imports every module in js/app/.)
import { timeAt } from '../segments.js';
import { wrapDist } from '../gpx.js';
import { playerKit } from '../kit/current.js';
import { currentRace } from './race-ui.js';
import { lapGhost } from './velodrome-ui.js';   // [1.5.0]
import { $, session, profiles, settings } from './core.js';

export const GHOST_UI = { sampleS: 1, maxPoints: 900, segmentLingerS: 3, routeLingerS: 8 };
const KEY = (u) => `bikefree.ghost.${u}`;
const userId = () => profiles.active?.id || 'local';
const isDemo = () => session.demoSpeedMps != null;
const clock = () => session.rideS ?? session.movingS ?? 0;

/** A route ride's key: the route, where it starts, where it finishes (null: no finish line, no ghost). */
export function routeKey() {
  const r = session.route;
  if (session.mode !== 'route' || !r || session.routeFinishM == null) return null;
  return `${r.itemId || r.name}|${Math.round(session.routeStart || 0)}|${Math.round(session.routeFinishM)}`;
}
function bests(u = userId()) { try { return JSON.parse(localStorage.getItem(KEY(u)) || '{}'); } catch { return {}; } }
function saveBests(b, u = userId()) { try { localStorage.setItem(KEY(u), JSON.stringify(b)); } catch { /* full or private: kept for this visit only */ } }
export const routeBest = (key) => (key ? bests()[key] || null : null);

import { thin, metresAt, timeAtMetres, fracAt } from '../ghost.js';   // (the tracks' arithmetic: pure)
export { thin, metresAt, timeAtMetres, fracAt };

// ---------- recording a route ride ----------
let rec = null;    // { key, track, done: { t, track } | null }
let play = null;   // { key, best } the route's best, ridden now
let seg = null;    // { def, best, m0, t0, L } a segment's PB, ridden now
session.addEventListener('tick', () => {
  const key = routeKey();
  if (!key || !session.running) return;
  const t = clock(), m = session.routeRidden ?? 0;
  if (!rec || rec.key !== key || m < (rec.track.at(-1)?.[1] ?? 0) - 50) { rec = { key, track: [[0, 0]], done: null }; play = routeBest(key) ? { key, best: routeBest(key) } : null; }
  if (!rec.done && t - rec.track.at(-1)[0] >= GHOST_UI.sampleS && m >= rec.track.at(-1)[1]) rec.track.push([+t.toFixed(1), +m.toFixed(1)]);
});
session.addEventListener('routeFinished', () => {
  if (!rec || rec.key !== routeKey() || rec.done) return;
  rec.track.push([+clock().toFixed(1), +(session.routeFinishM ?? session.routeRidden).toFixed(1)]);
  rec.done = { t: clock(), track: thin(rec.track), demo: isDemo() };
});
/** The ride saved (js/app/summary.js): its finish, if faster than the best, is the route's best now. */
document.addEventListener('bf:ride-saved', () => {
  const d = rec?.done;
  if (d && !d.demo) {
    const b = bests(), old = b[rec.key];
    if (!old || d.t < old.t) { b[rec.key] = { t: +d.t.toFixed(1), at: Date.now(), track: d.track }; saveBests(b); }
  }
  rec = null; play = null; seg = null;
});

// ---------- a segment's PB ----------
document.addEventListener('bf:segment', (e) => {
  const d = e.detail || {};
  if (d.phase === 'start' && d.best?.elapsedS > 0 && session.mode === 'route') {
    seg = { def: d.def, best: d.best, m0: session.routeRidden ?? 0, t0: clock(), L: d.def.lengthM || d.def.L || 0 };
  } else if (d.phase === 'end' && seg?.def.id === d.def?.id) seg = { ...seg, ending: clock() };
});

// ---------- what the world draws, and the gap ----------
/** The ghost where it is now: { pos, speed, cadence, kit, kitKey, kind, gapS } or null. */
export function ghostNow(route = session.route) {
  if (settings.ghost === false || currentRace()) return null;
  { const lg = lapGhost(); if (lg) return lg; }   // ([1.5.0] the velodrome: your best lap, each lap)
  if (session.mode !== 'route' || !route) return null;
  const t = clock(), kit = playerKit(), kitKey = JSON.stringify(kit || null);
  if (seg && seg.L > 0) {
    const s = t - seg.t0;
    if (s <= seg.best.elapsedS + GHOST_UI.segmentLingerS && !(seg.ending != null && t - seg.ending > GHOST_UI.segmentLingerS)) {
      const f = fracAt(seg.best, s), m = seg.m0 + seg.L * f, ahead = fracAt(seg.best, s + 1) - f;
      const mine = Math.max(0, Math.min(1, ((session.routeRidden ?? 0) - seg.m0) / seg.L));
      return { kind: 'segment', name: seg.def.name, pos: wrapDist(route, (session.routeStart || 0) + m), speed: f < 1 ? ahead * seg.L : 0, cadence: f < 1 ? 88 : 0, kit, kitKey,
        gapS: mine > 0 ? s - timeAt(seg.best, mine) : null };
    }
    seg = null;
  }
  if (play?.key === routeKey() && play.best?.track?.length) {
    const tr = play.best.track, m = metresAt(tr, t), end = tr.at(-1);
    if (t > end[0] + GHOST_UI.routeLingerS) return null;
    const speed = t < end[0] ? (metresAt(tr, t + 1) - m) : 0;
    const tg = timeAtMetres(tr, session.routeRidden ?? 0);
    return { kind: 'route', pos: wrapDist(route, (session.routeStart || 0) + m), speed, cadence: speed > .5 ? 86 : 0, kit, kitKey, gapS: tg != null && (session.routeRidden ?? 0) > 5 ? t - tg : null };
  }
  return null;
}

const fmtGap = (g) => `${g > 0 ? '+' : '−'}${Math.abs(g) < 60 ? Math.abs(g).toFixed(1) + ' s' : `${Math.floor(Math.abs(g) / 60)}:${String(Math.floor(Math.abs(g) % 60)).padStart(2, '0')}`}`;
let lastPill = 0;
session.addEventListener('tick', () => {
  const now = performance.now(); if (now - lastPill < 250) return; lastPill = now;
  const pill = $('hGhost'); if (!pill) return;
  const g = session.running || session.hasRide ? ghostNow() : null;
  pill.hidden = !(g && g.gapS != null) || g.kind === 'segment';   // ([small updates, 29 Dec 2026] a segment's gap is in its own bubble)
  if (pill.hidden) return;
  $('hGhostL').textContent = g.kind === 'lap' ? 'Best lap' : 'Best ghost';
  $('hGhostV').textContent = fmtGap(g.gapS);
  pill.classList.toggle('behind', g.gapS > 0.05); pill.classList.toggle('ahead', g.gapS < -0.05);
});
