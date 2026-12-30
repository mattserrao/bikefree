// [1.5.0] The velodrome's app side (owner's plan, claude/velodrome2-plan-2026-12-14.md): the laps and their times, the
// track events (4 km pursuit, 1 km time trial, Hour record), the records (your fastest lap and each event's best, a
// board of every profile on this device), the best-lap ghost, the pacer lights' pace (a workout's target; an event's
// best), the power trail's colour, the FTP test as an event, the announcer's calls (text: the big screen and a banner),
// and what the arena wears (the flags, your team on the barrier). The world draws it all
// (js/world/velodrome-world.js setArena); the preview's Laps · Free ride · Event pick is here too.
// (Part of the app: js/app.js imports every module in js/app/.)
import { sound } from '../sound.js';
import { LapTracker, TRACK_EVENTS, EVENT_BY_ID, better, fmtLap, eventPaceMps, steadySpeed } from '../velodrome/laps.js';
import { HOUR, HourRide, bestAt, countOf, hourHeat, clockText } from '../velodrome/hour.js';   // [hour record]
import { FINISH_S } from '../velodrome/track.js';
import { metresAt, timeAtMetres } from '../ghost.js';
import { powerRequired } from '../physics.js';
import { zoneColor } from '../workout.js';
import { saveSettings } from '../settings.js';
import { playerKit } from '../kit/current.js';
import { $, session, settings, profiles, escapeHtml, fmtDist, distUnit } from './core.js';
import { velo } from './velo-choice.js';
import { world } from './ride-screen.js';
import { pacer, fmtGap } from './pacer-ui.js';
import { raceTeam } from './team.js';
import { FLAGS } from './flags.js';
import { chosen, showPane } from './route-options.js';
import { renderPreview } from './preview.js';
import { previewRoute } from './route-loading.js';

export const VELO_UI = { callS: 4, lastLapCallS: 5, ftpCountS: 3, finalMinuteS: 60 };
const KEY = (u) => `bikefree.velodrome.${u}`;
const userId = () => profiles.active?.id || 'local';
const clock = () => session.rideS ?? session.movingS ?? 0;
const isDemo = () => session.demoSpeedMps != null;

// ---------- the records (per profile, on this device) ----------
/** { lap: { s, at, track }, events: { pursuit: { s, at }, kilo: { s, at }, hour: { m, at, track } }, laps, done: [event ids] } */
export function veloRecords(u = userId()) {
  try { const r = JSON.parse(localStorage.getItem(KEY(u)) || '{}') || {}; return { lap: r.lap || null, events: r.events || {}, laps: r.laps || 0, done: r.done || [] }; } catch { return { lap: null, events: {}, laps: 0, done: [] }; }
}
function saveRecords(r, u = userId()) { try { localStorage.setItem(KEY(u), JSON.stringify(r)); } catch { /* private mode: this visit only */ } }
/** The board across every profile: [{ name, lap, pursuit, kilo, hour, me }]. */
export function veloBoard() {
  const all = profiles.all?.length ? profiles.all : [{ id: 'local', name: '' }];
  return all.map((p, i) => { const r = veloRecords(p.id); return { name: p.name?.trim() || `Rider ${i + 1}`, lap: r.lap?.s ?? null, pursuit: r.events.pursuit?.s ?? null, kilo: r.events.kilo?.s ?? null, hour: r.events.hour?.m ?? null, me: p.id === userId() }; })
    .filter((x) => x.lap != null || x.pursuit != null || x.kilo != null || x.hour != null);
}
/** The General achievements' facts (js/general-achievements.js 'velodrome'). */
export function veloFacts(u = userId()) { const r = veloRecords(u); return { laps: r.laps, bestLapS: r.lap?.s ?? null, events: r.done }; }

// ---------- this ride ----------
let lastClock = 0, tracker = null, laps = [], rideBest = null, ev = null, calls = [], lightPos = null, lightT = null, ftp = null, wired = null, lastTotal = 0, hour = null;
function reset() { hour = null; velo.hour = null; tracker = null; laps = []; rideBest = null; ev = null; calls = []; lightPos = null; ftp = null; hideSum(); }
const active = () => !!world?.velodromeWorld && !!world.route;
const total = () => world?.route?.total || 1000;
const lineM = () => FINISH_S / (world?.route?.trackScale || 1);
/** Where the rider is on the lap (route metres): a route ride's own, else the scenery's loop. */
function riderPos() { return session.mode === 'route' && session.route?.velodrome ? session.routePos : ((session.distanceM % total()) + total()) % total(); }

function call(text, s = VELO_UI.callS, accent = '#ffcf3a', big = false) { calls.push({ text, until: clock() + s, accent, big }); calls = calls.filter((c) => c.until > clock()).slice(-3); }
/** The lap you are on (the Hour record: by its distance). */
const lapNow = () => (hour ? 1 + Math.floor(hour.m / total()) : Math.max(1, tracker?.lapN || 1));
const callNow = () => { const now = calls.filter((c) => c.until > clock()); return now.filter((c) => c.big).at(-1) || now.at(-1) || null; };   // (big: a lap's time doesn't cover it)

/** Laps to go (a finish line ahead), else null. */
function lapsToGo() {
  if (!(session.mode === 'route' && session.route?.velodrome && session.routeFinishM != null && tracker?.lapT0 != null)) return null;
  return Math.max(0, Math.ceil((session.routeFinishM - (session.routeRidden ?? 0) - 1) / total()));
}

session.addEventListener('tick', () => {
  if (!active()) { velo.hour = null; if (wired) { wired = null; } return; }
  if (wired !== world) wire();
  if (!session.running && !session.hasRide) { if (session.standing) { if (hour || ev || laps.length) reset(); velo.hour = { clock: clockText(HOUR.s), projM: null, gapM: null, bestM: hourBest()?.m ?? null, lap: 1 }; } else velo.hour = null; return; }
  const t = clock();
  if (t < lastClock - 1) reset();   // (a new ride: its clock from 0)
  lastClock = t;
  if (!tracker || total() !== lastTotal) { tracker = new LapTracker(total(), lineM()); lastTotal = total(); }
  if (hour && ev && !ev.done && session.trackEvent !== 'hour') { ev = null; hour = null; velo.hour = null; }   // (another ride chosen in the middle of the hour)
  if (session.trackEvent && !ev) {
    ev = { def: EVENT_BY_ID[session.trackEvent], t0: 0, done: false, score: null }; call(`${ev.def.name} — go!`, 4);
    if (ev.def.id === 'hour' && !session.clockRuns) { ev.t0 = t; session.clockRuns = true; }   // (chosen in the middle of a ride: its sixty minutes from now)
  }
  if (ev?.def.id === 'hour' && !hour) { hour = new HourRide(hourBest()); Object.assign(tracker, { prevM: tracker.since(riderPos()), lapN: 1, lapT0: t, track: [[0, 0]], lastS: t }); }   // (off from the line itself: the first lap counts)
  const done = tracker.update(riderPos(), t);
  if (done && session.running) onLap(done);
  if (ev?.def.id === 'hour' && !ev.done) hourTick(t - ev.t0);
  ftpTick(t);
  // the pacer lights' block runs on at its pace; far from you (a new interval, a stop) it starts again beside you
  const v = paceMps(), pos = riderPos();
  if (v == null) lightPos = null;
  else {
    // ([hour record] always where your best hour was by now, however far off that is)
    if (hour && ev && !ev.done) lightPos = lineM() + (bestAt(hour.best, hour.t) ?? v * hour.t);
    else if (lightPos == null || Math.abs(lightPos - pos) > 250) lightPos = ev && !tracker.lapN ? lineM() : pos;
    else if (session.running) lightPos += v * Math.max(0, Math.min(1, t - (lightT ?? t)));
  }
  lightT = t;
});

// ---------- the Hour record ----------
const hourBest = () => (velo.bench ? velo.bench.best : veloRecords().events.hour) || null;
const dist = (m, d = 2) => `${fmtDist(m, d)} ${distUnit()}`;
const gapText = (g) => `${g < 0 ? '−' : '+'}${fmtGap(g)}`;
function hourTick(t) {
  for (const e of hour.update(t, session.routeRidden ?? session.distanceM)) {
    if (e.id === 'call') {
      const last = e.s === HOUR.calls.at(-1)[0];
      call(last ? e.text : `${e.text} · ${e.gapM != null ? gapText(e.gapM) : dist(hour.m)}`, last ? 6 : 8, e.gapM < 0 ? '#ffcf3a' : '#7cf08f', true);
      if (last) { world?.ringBell?.(); if (!velo.hallBell) sound.cue('lap'); }
    } else if (e.id === 'past') { call('Past your best hour!', 8, '#7cf08f', true); world?.cheer?.(); sound.cue('best'); }
    else if (e.id === 'over') { session.clockRuns = false; finishEvent(hour.score()); }
  }
  velo.hour = { clock: clockText(HOUR.s - t), count: countOf(t), done: ev.done, projM: ev.done ? hour.score() : hour.projected(), gapM: hour.gapM(), bestM: hour.best?.m ?? null, lap: lapNow() };
}
/** [hour sound] The hour as the sound follows it (js/app/hall-sound-ui.js), or null: { line (waiting for GO), t, pos and total (route metres round the lap), v, watts, gapM, moving, over, record }. */
export function hourNow() {
  if (!active()) return null;
  const at = { pos: riderPos(), total: total(), v: session.speedMps || 0, watts: session.power1s || 0, moving: !!session.running && (session.speedMps || 0) > .5 };
  if (session.standing) return { ...at, line: true, t: 0, gapM: null, over: false };
  if (!hour || !ev) return null;
  return { ...at, line: false, t: session.clockRuns ? clock() - ev.t0 : hour.t, gapM: hour.gapM(), over: ev.done, record: !!ev.record };
}
session.addEventListener('standStart', () => { if (active()) sound.cue('countdown', { now: true, from: 0 }); });

function onLap({ n, s, track }) {
  laps.push({ n, s });
  const rec = veloRecords(), demo = isDemo();
  const newEver = better('lap', s, rec.lap?.s), newRide = !rideBest || s < rideBest.s;
  if (newRide) rideBest = { s, track };
  if (!demo) { rec.laps = (rec.laps || 0) + 1; if (newEver) rec.lap = { s: +s.toFixed(2), at: Date.now(), track }; saveRecords(rec); }
  const togo = lapsToGo();
  if (newEver && !demo) call(`New best lap ${fmtLap(s)}`, 5, '#7cf08f');
  else if (newRide && laps.length > 1) call(`Best lap today ${fmtLap(s)}`, 4);
  else call(`Lap ${n} · ${fmtLap(s)}`, 3, '#ffffff');
  if (togo === 1) call('Last lap!', VELO_UI.lastLapCallS, '#ffcf3a');
  if (togo === 1) { world?.ringBell?.(); sound.cue('lap'); }   // ([1.32.0] heard too)
  renderSum();
}

function finishEvent(score) {
  if (!ev || ev.done) return;
  ev.done = true; ev.score = score;
  const rec = veloRecords(), old = ev.def.timeS ? hourBest()?.m : rec.events[ev.def.id]?.s, demo = isDemo();
  const shown = ev.def.timeS ? `${fmtDist(score, 2)} ${distUnit()}` : fmtLap(score);
  if (!demo) {
    if (better(ev.def.id, score, old)) rec.events[ev.def.id] = ev.def.timeS ? { m: Math.round(score), at: Date.now(), ...(hour ? { track: hour.track.map(Math.round) } : {}) } : { s: +score.toFixed(2), at: Date.now() };
    if (!rec.done.includes(ev.def.id)) rec.done.push(ev.def.id);
    saveRecords(rec);
  }
  ev.record = better(ev.def.id, score, old) && (!demo || !!velo.bench);
  call(hour ? `${shown}${ev.record ? ' · new record!' : ' in the hour'}` : `${ev.def.name}: ${shown}${ev.record ? ' — event record!' : ''}`, 8, ev.record ? '#7cf08f' : '#ffcf3a', true);
  world?.cheer?.();
  if (ev.def.timeS && session.mode === 'route' && !session.routeDone) { session.routeDone = true; session._lastSent = null; session.dispatchEvent(new Event('routeFinished')); }
  renderSum();
}
session.addEventListener('routeFinished', () => { if (active() && ev && !ev.done && ev.def.distM) finishEvent(clock()); });

// ---------- the FTP test as an event ----------
function ftpTick(t) {
  const w = session.inWorkout ? session.workout : null;
  const isTest = !!w && /\bftp\b|ramp test/i.test(w.name || '');
  if (!isTest) { if (ftp) { ftp = null; world?.setMood?.('normal'); } return; }
  const segs = w.segments || [], test = segs.reduce((a, b) => (b.duration > (a?.duration || 0) ? b : a), null);
  ftp ||= { counted: false, final: false, ended: false };
  world?.setMood?.('spot');
  const wt = session.workoutT ?? 0, into = wt - (test?.start ?? 0);
  ftp.count = into < 0 && into > -VELO_UI.ftpCountS - 1 ? Math.ceil(-into) : null;
  if (into >= 0 && into < 2 && !ftp.counted) { ftp.counted = true; call('Go! 20 minutes — hold it steady', 5, '#7cf08f'); }
  if (test && into >= test.duration - VELO_UI.finalMinuteS && into < test.duration && !ftp.final) { ftp.final = true; call('Final minute!', 6, '#ffcf3a'); }
  if (test && into >= test.duration && !ftp.ended) { ftp.ended = true; call('What a ride! Test done', 8, '#7cf08f'); world?.cheer?.(); world?.setMood?.('normal'); }
  if (ftp.ended) world?.setMood?.('normal');
}

// ---------- the pace, the ghost, the trail ----------
/** The pacer lights' speed (m/s), or null (off): an event's best pace, a workout's target, the pacer's. */
export function paceMps() {
  if (hour && ev && !ev.done) return eventPaceMps(ev.def, hour.best);
  if (ev && !ev.done) return eventPaceMps(ev.def, ev.def.timeS ? veloRecords().events[ev.def.id] : veloRecords().events[ev.def.id]);
  const target = session.workoutTarget;
  if (target > 0) { const p = session.physicsParams?.(); return steadySpeed(target, (v) => powerRequired(v, 0, p)); }
  if (pacer.on && pacer.speed > 0) return pacer.speed;
  return null;
}
/** [1.5.0] The best-lap ghost (js/app/ghost-ui.js asks): your best lap ever (else this ride's) from the line, the gap. */
export function lapGhost() {
  if (!active() || !tracker || tracker.lapT0 == null) return null;
  const best = veloRecords().lap || rideBest;
  if (!best?.track?.length) return null;
  const t = clock(), s = t - tracker.lapT0, m = metresAt(best.track, s), end = best.track.at(-1);
  if (s > end[0] + 2) return null;
  const mine = tracker.since(riderPos()), tg = timeAtMetres(best.track, mine);
  const speed = s < end[0] ? metresAt(best.track, s + 1) - m : 0, kit = playerKit();
  return { kind: 'lap', pos: (lineM() + m) % total(), speed, cadence: speed > .5 ? 92 : 0, kit, kitKey: JSON.stringify(kit || null), gapS: tg != null && mine > 5 ? s - tg : null };
}
const trailColor = () => (session.running ? zoneColor((session.power3s || 0) / Math.max(1, settings.ftp || 200)) : null);

// ---------- what the world shows ----------
function boardData() {
  const t = clock(), inLap = tracker?.inLap(t, riderPos()), best = veloRecords().lap?.s ?? rideBest?.s ?? null, last = laps.at(-1)?.s ?? null;
  const c = callNow(), togo = lapsToGo();
  const d = { title: 'BIKEFREE VELODROME', big: inLap ? fmtLap(inLap.s) : '–:–', rows: [], call: c?.text || '', accent: c?.accent || '#ffcf3a', count: ftp?.count ?? null };
  d.rows.push(`LAST ${last != null ? fmtLap(last) : '–'}   BEST ${best != null ? fmtLap(best) : '–'}`);
  d.rows.push(`${Math.round(session.power1s || 0)} W   ·   ${togo != null ? `${togo} TO GO` : `LAP ${Math.max(1, (tracker?.lapN || 0) + (tracker?.lapN ? 0 : 1))}`}`);
  // (the band of light along the finish straight: js/world/velodrome/band.js)
  const gap = session.running && inLap ? lapGhost()?.gapS : null, target = session.inWorkout && !session.workoutDone ? session.workoutTarget : 0; d.band = { lap: togo != null ? (togo === 1 ? 'LAST' : `${togo} TO GO`) : String(Math.max(1, tracker?.lapN || 1)), last: togo === 1, clock: d.big, gapS: gap != null && Math.abs(gap) < 60 ? gap : null, best: best != null ? fmtLap(best) : null, target: target > 0 ? Math.round(target) : null };
  if (session.standing) {   // [hour record] at the line: the whole hour, then 3-2-1
    const b = hourBest(); d.title = 'HOUR RECORD'; d.big = clockText(HOUR.s); d.rows = [b ? `YOUR BEST ${dist(b.m)}` : 'NO BEST YET', '']; d.call = 'Pedal to start'; d.accent = '#ffcf3a';
    d.count = session.standLeft != null ? Math.max(1, Math.ceil(session.standLeft)) : null; d.band = { clock: d.big, best: b ? dist(b.m) : null }; return d;
  }
  if (hour && ev && !ev.done) {
    const g = hour.gapM(), p = hour.projected(), left = clockText(HOUR.s - hour.t);
    d.title = 'HOUR RECORD'; d.big = left; d.count = countOf(hour.t);
    d.rows = [`${dist(hour.m)}${p != null ? ` · PACE ${dist(p, 1)}` : ''}`, `${g != null ? `${gapText(g)} ON BEST` : `${Math.round(session.power1s || 0)} W`} · LAP ${lapNow()}`];
    d.band = { clock: left, pace: p != null ? dist(p, 1) : null, gap: g != null ? gapText(g) : null, behind: g < 0, best: hour.best ? dist(hour.best.m) : null };
  } else if (ev) {
    d.title = ev.def.name.toUpperCase();
    d.big = ev.done ? (ev.def.timeS ? `${fmtDist(ev.score, 2)} ${distUnit()}` : fmtLap(ev.score)) : ev.def.timeS ? fmtClock(Math.max(0, ev.def.timeS - t)) : fmtLap(t);
    d.rows[0] = ev.def.timeS ? `${fmtDist(session.routeRidden ?? 0, 2)} ${distUnit()} so far` : `${fmtDist(Math.max(0, ev.def.distM - (session.routeRidden ?? 0)), 2)} ${distUnit()} to go`;
    if (hour) d.rows = [hour.best ? `BEST BEFORE ${dist(hour.best.m)}` : 'YOUR FIRST HOUR', `${Math.floor(hour.m / total())} FULL LAPS`];
    if (!session.running && !t) d.call ||= 'Pedal to start';
  }
  d.gate = togo != null ? (togo === 1 ? 'LAST LAP' : `${togo} TO GO`) : `LAP ${lapNow()}`;   // ([velodrome treatment] over the tunnel's mouth)
  return d;
}
const fmtClock = (s) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
/** [velodrome treatment, 26 Dec 2026] What the hall's light follows (js/velodrome/show.js): the workout's step and how hard it is, the laps to go, an event, a race. */
function sessionState() {
  const inW = !!session.inWorkout && !session.workoutDone, seg = inW ? session.segment : null, target = session.workoutTarget, t = clock();
  return { workout: inW, kind: `${seg?.kind || ''} ${seg?.label || ''}`, share: target > 0 ? target / Math.max(1, settings.ftp || 200) : null,
    togo: hour && ev && !ev.done && HOUR.s - hour.t <= VELO_UI.finalMinuteS ? 1 : lapsToGo(), laps: session.routeFinishM != null ? Math.round(session.routeFinishM / total()) : null, heat: hour && ev && !ev.done ? hourHeat(hour.t) : null, event: !!ev && !ev.done, race: !!world?.raceSource?.()?.length, done: !!ev?.done };
}
function lapBoardData() {
  const togo = lapsToGo();
  return togo != null ? { big: String(togo), sub: togo === 1 ? 'LAST LAP' : 'LAPS TO GO', bell: togo === 1 } : { big: String(lapNow()), sub: 'LAP', bell: false };
}
function wire() {
  wired = world;
  world.setArena?.({ board: boardData, lapBoard: lapBoardData, pacer: () => (lightPos == null ? null : { pos: ((lightPos % total()) + total()) % total() }), trail: trailColor, session: sessionState });
  try {
    const team = raceTeam(), mine = FLAGS.find((f) => f.code === team.flag);
    world.setDress?.({ team: { name: team.name, code: team.code, a: team.kit?.jersey?.a || '#ff7a1a', b: team.kit?.jersey?.b || '#1f2a44' }, flags: [...(mine ? [mine] : []), ...FLAGS.filter((f) => f !== mine)].map((f) => f.svg) });
  } catch { /* the arena's own dress */ }
}
// V: the television's cameras, on and off (the pause menu's Camera has them too)
document.addEventListener('keydown', (e) => {
  if ((e.key !== 'v' && e.key !== 'V') || e.metaKey || e.ctrlKey || e.altKey || !active() || !session.running || e.target.closest?.('input, select, textarea') || document.querySelector('dialog[open]')) return;
  world.setCamera(world.tvView ? (settings.camera === 'tv' ? 'close' : settings.camera) : 'tv'); e.preventDefault();
});
// the banner on the HUD: the latest call
let lastBanner = 0;
session.addEventListener('tick', () => {
  const now = performance.now(); if (now - lastBanner < 200) return; lastBanner = now;
  const el = $('hVeloCall'); if (!el) return;
  const c = active() ? callNow() : null;
  el.hidden = !c;
  if (c && el.textContent !== c.text) { el.textContent = c.text; el.style.setProperty('--accent', c.accent); }
});

// ---------- the summary ----------
function hideSum() { const el = $('sumTrack'); if (el) { el.hidden = true; el.innerHTML = ''; } }
function renderSum() {
  const el = $('sumTrack'); if (!el) return;
  if (!laps.length && !ev?.done) { hideSum(); return; }
  const best = laps.length ? Math.min(...laps.map((l) => l.s)) : null;
  el.hidden = false;
  el.innerHTML = `<h3>Velodrome</h3>${ev?.done ? `<p class="velo-ev"><b>${escapeHtml(ev.def.name)}</b> ${ev.def.timeS ? `${fmtDist(ev.score, 2)} ${distUnit()}` : fmtLap(ev.score)}${ev.record ? ' · <span class="good">event record</span>' : ''}</p>` : ''}`
    + (laps.length ? `<p>${laps.length} lap${laps.length > 1 ? 's' : ''} · best ${fmtLap(best)}${veloRecords().lap && Math.abs(veloRecords().lap.s - best) < .01 && !isDemo() ? ' · <span class="good">your record</span>' : ''}</p>`
    + `<div class="velo-laps">${laps.slice(-12).map((l) => `<span class="${l.s === best ? 'best' : ''}">${l.n}<b>${fmtLap(l.s)}</b></span>`).join('')}</div>` : '');
}
document.addEventListener('bf:ride-saved', reset);

// ---------- the preview: Laps · Free ride · Event, and the records ----------
/** The pick over Start (the velodrome only). */
export function renderVeloPick() {
  const el = $('veloPick'); if (!el) return;
  const show = (chosen === 'route' && !!previewRoute?.velodrome) || (chosen === 'free' && velo.mode === 'free' && settings.scenery === 'builtin-velodrome');
  el.hidden = !show;
  if (!show) return;
  const rec = veloRecords();
  el.innerHTML = `<div class="seg velo-mode" role="tablist">${[['laps', 'Laps'], ['free', 'Free ride'], ['event', 'Track event']].map(([k, l]) => `<button type="button" data-velo="${k}" class="${velo.mode === k ? 'on' : ''}">${l}</button>`).join('')}</div>`
    + (velo.mode === 'event' ? `<div class="velo-events">${TRACK_EVENTS.map((e) => { const b = rec.events[e.id]; return `<button type="button" data-ev="${e.id}" class="${velo.event === e.id ? 'on' : ''}"><b>${escapeHtml(e.name)}</b><small>${b ? `best ${e.timeS ? `${fmtDist(b.m, 2)} ${distUnit()}` : fmtLap(b.s)}` : escapeHtml(e.about)}</small></button>`; }).join('')}</div>` : '')
    + (velo.mode === 'free' ? '<p class="muted velo-note">No laps to ride and no finish: set the grade with ▲ ▼. The lap board still counts.</p>' : '');
}
/** The records under the route's preview. */
export function veloRecordsHtml() {
  const rows = veloBoard();
  if (!rows.length) return '<p class="muted">No records yet — your fastest lap and each event\'s best show here, for every profile on this device.</p>';
  const c = (v, h) => (v == null ? '–' : h ? `${fmtDist(v, 2)} ${distUnit()}` : fmtLap(v));
  return `<table class="velo-board"><thead><tr><th></th><th>Lap</th><th>Pursuit</th><th>Kilo</th><th>Hour</th></tr></thead><tbody>${rows.map((r) => `<tr class="${r.me ? 'me' : ''}"><td>${escapeHtml(r.name)}</td><td>${c(r.lap)}</td><td>${c(r.pursuit)}</td><td>${c(r.kilo)}</td><td>${c(r.hour, true)}</td></tr>`).join('')}</tbody></table>`;
}
document.addEventListener('click', (e) => {
  const m = e.target.closest?.('#veloPick [data-velo]'), evb = e.target.closest?.('#veloPick [data-ev]');
  if (m) {
    velo.mode = m.dataset.velo;
    if (velo.mode === 'free') { settings.scenery = 'builtin-velodrome'; saveSettings(settings); showPane('free'); }
    else if (chosen !== 'route') showPane('route');
    else renderPreview();
  } else if (evb) { velo.event = evb.dataset.ev; renderPreview(); }
});
