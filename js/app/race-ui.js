// Races against bot riders in the app ([features, 12 Dec 2026], owner: "No live multiplayer (no server yet). Build offline
// races"): the setup in Ride options (field size, Free-for-all or Teams, Easy / Medium / Hard), the race (js/race/race.js)
// stepped with the session's clock like the pacer, the user's draft handed to the session (it lightens the trainer: js/session.js
// riderParams), the field drawn in the 3D world (js/world/toolbox/life/race-riders.js, through world.setRaceSource), the HUD
// (place, gaps, the riders round you, a Drafting cue), the minimap's dots, and the placings in the summary (XP: js/app/xp-ui.js).
// A race keeps to its course: on a network route the turns are locked to the plan (session.turnsLocked).
// (Part of the app: js/app.js imports every module in js/app/.)
import { TICK_MS } from '../session.js';
import { saveSettings } from '../settings.js';
import { wrapDist, routeAt } from '../gpx.js';
import { startArchM } from '../route-plan.js';
import { makeField, clampSize, DIFFICULTY } from '../race/field.js';
import { Race } from '../race/race.js';
import { $, toast, log, settings, session, profiles, fmtDist, distUnit, escapeHtml } from './core.js';
import { noteRace } from './xp-ui.js';
import { renderOptsSummary } from './route-options.js';
import { openSummary } from './summary.js';   // [features, 12 Dec] the race's results pop up at its finish

// ---------- The setup (Ride options) ----------
const MODES = ['ffa', 'teams'];
/** The saved race setup ({ on, size, mode, difficulty }), cleaned. */
export function raceSetup() {
  const r = settings.race && typeof settings.race === 'object' ? settings.race : {};
  return { on: !!r.on, size: clampSize(r.size ?? 20), mode: MODES.includes(r.mode) ? r.mode : 'ffa', difficulty: DIFFICULTY[r.difficulty] ? r.difficulty : 'medium' };
}
function setSetup(change) {
  settings.race = { ...raceSetup(), ...change };
  saveSettings(settings);
  renderRaceChoice();
}
/** The fold's summary text for the race ('' when off). */
export function raceOptsText() {
  const r = raceSetup();
  return r.on ? `race ${r.size} · ${r.mode === 'teams' ? 'teams' : 'free-for-all'} · ${DIFFICULTY[r.difficulty].label.toLowerCase()}` : '';
}
export function renderRaceChoice() {
  const r = raceSetup(), on = (sel, v) => { for (const b of $(sel)?.children || []) b.classList.toggle('on', b.dataset[Object.keys(b.dataset)[0]] === v); };
  on('raceSeg', r.on ? '1' : '0'); on('raceModeSeg', r.mode); on('raceDiffSeg', r.difficulty);
  if ($('raceCtl')) $('raceCtl').hidden = !r.on;
  if ($('raceSize')) { $('raceSize').value = String(r.size); $('raceSizeOut').textContent = String(r.size); }
  const avg = Math.round(settings.ftp * DIFFICULTY[r.difficulty].mult);
  if ($('raceNote')) $('raceNote').textContent = `${r.size - 1} bots averaging ${avg} W (${Math.round(DIFFICULTY[r.difficulty].mult * 100)} % of your FTP, ${settings.ftp} W), spread ±16 %. ` +
    'To the ride’s finish (set its Length), or one lap. Drafting lightens your trainer.';
  renderOptsSummary();
}
$('raceSeg')?.addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) setSetup({ on: b.dataset.race === '1' }); });
$('raceModeSeg')?.addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) setSetup({ mode: b.dataset.mode }); });
$('raceDiffSeg')?.addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) setSetup({ difficulty: b.dataset.diff }); });
$('raceSize')?.addEventListener('input', (e) => { $('raceSizeOut').textContent = e.target.value; });
$('raceSize')?.addEventListener('change', (e) => setSetup({ size: clampSize(e.target.value) }));

// ---------- The race under way ----------
let race = null;      // the Race, or null
let R = null;         // { key, route, startM, setup, finishedNoted, lastEventAt }
const raceKey = (setup) => `${session.route?.name}:${session.routeStart}:${session.routeFinishM ?? session.routeGoalM ?? 'lap'}:${setup.size}:${setup.mode}:${setup.difficulty}:${settings.ftp}`;
/** A route a race can run on: a course with a line to follow (not Endless, not a network free ride). */
export const raceable = (r) => !!r && !r.endless && !r.endlessRide && !r.free;

/** The race's finish (ridden metres): the ride's finish or goal, else one lap (a loop), else the route's end, else 10 km. */
function finishOf(r) {
  if (session.routeFinishM != null) return session.routeFinishM;
  if (session.routeGoalM != null) return session.routeGoalM;
  if (r.netRide && !r.netOpen && r.lapM > 0) return r.lapM;
  if (r.closed && r.total > 0) return r.total;
  return r.total > 0 && !r.netRide ? r.total : 10000;
}

/**
 * Called as the ride screen opens (js/app/ride-screen.js startRide): a new race when racing is on for this route ride and
 * there's none for it yet (or the ride is new); none otherwise.
 */
export function prepareRace() {
  const setup = raceSetup();
  if (!setup.on || session.mode !== 'route' || !session.route) { endRace(); return; }
  if (!raceable(session.route)) { endRace(); toast('Races need a route with a course (not Endless or a free ride)'); return; }
  const key = raceKey(setup);
  if (race && R?.key === key && session.hasRide) return;
  const r = session.route, startM = session.routeStart, finishM = finishOf(r);
  const params = session.physicsParams();
  const startLineM = startArchM(r, startM, { params, finishM }) - startM;
  const seed = (Date.now() / 1000) | 0;
  const field = makeField({ ...setup, ftp: settings.ftp, riderKg: settings.riderKg, seed, userName: profiles.active?.name?.trim() || 'You' });
  race = new Race({ field, startLineM, finishM, params, seed, user: { name: profiles.active?.name?.trim() || 'You' },
    gradeAt: (d) => routeAt(r, wrapDist(r, startM + d)).grade });
  R = { key, route: r, startM, setup, finishedNoted: false, toastAt: 0 };
  session.turnsLocked = !!r.netRide;
  session.draft = 0;
  toast(`Race: ${field.size} riders · ${field.mode === 'teams' ? `${field.teams.length} teams` : 'free-for-all'} · ${DIFFICULTY[field.difficulty].label}${r.netRide ? ' · the course follows the route (no turns)' : ''}`);
  log('app', `Race: ${field.size} riders, ${field.mode === 'teams' ? `${field.teams.length} teams` : 'free-for-all'}, ${DIFFICULTY[field.difficulty].label} (bots average ${Math.round(field.avgW)} W), ${fmtDist(finishM, 1)} ${distUnit()}`, 'ok');
}

/** No race any more (racing turned off, another ride, the ride over). */
export function endRace() {
  if (!race) return;
  race = null; R = null;
  session.draft = 0; session.turnsLocked = false;
  renderRaceHud();
}

export const currentRace = () => race;

/** [features, 12 Dec, owner: "when the race concludes for the user, a pop-up with the race results and a prompt to save /
 *  export the .fit"] The summary opens this long after you cross the line (the riders round you cross meanwhile). */
export const RESULTS_AFTER_S = 7;

// the race's step: as the pacer's (js/app/pacer-ui.js), the same fixed steps as the session, after them
session.addEventListener('tick', (e) => {
  if (!race) return;
  if (session.mode !== 'route' || session.route !== R.route) { endRace(); return; }
  const { runSteps = 0, steps = runSteps } = e.detail || {};
  const dt = TICK_MS / 1000;
  // ([features] once you're over the line the race runs on even while the summary holds the ride: the others finish)
  const n = race.user.finishT != null ? steps : runSteps;
  for (let i = 0; i < n; i++) race.step(dt, { s: session.routeRidden, v: session.speedMps, power: session.power });
  session.draft = race.userDraft;
  for (const ev of race.takeEvents()) {
    log('app', `Race: ${ev.text}`, ev.kind === 'finish' || ev.kind === 'win' ? 'ok' : 'info');
    if (ev.kind !== 'start' && ev.kind !== 'finish') toast(ev.text);
  }
  if (!R.finishedNoted && race.user.finishT != null) {
    R.finishedNoted = true;
    const res = race.result();
    noteRace({ place: res.place, field: res.field, difficulty: race.difficulty });
    toast(`Race finished: ${ordinal(res.place)} of ${res.field}${res.place === 1 ? ' — you win!' : ''}`);
    R.resultsAt = performance.now() + RESULTS_AFTER_S * 1000;
  }
  // a DNF: the whole field home and you never crossed (stopped short): the results all the same, once
  if (!R.finishedNoted && R.resultsAt == null && race.phase === 'race' && race.bots.every((b) => b.finishT != null)) R.resultsAt = performance.now() + RESULTS_AFTER_S * 1000;
  // the results pop up once (Keep riding closes them for good); not over a summary already open (a ride's own finish)
  if (R.resultsAt != null && !R.resultsShown && performance.now() >= R.resultsAt) {
    R.resultsShown = true;
    if (!$('summary').open) {
      const res = race.result();
      openSummary(res.place != null ? `Race finished — ${ordinal(res.place)} of ${res.field}` : 'Race — did not finish');
    }
  }
  // the placings kept up to date while the summary shows them (riders still out on course finish)
  if ($('summary').open && !$('sumRace').hidden && performance.now() - (R.tableAt || 0) > 1000) { R.tableAt = performance.now(); $('sumRace').innerHTML = raceSummaryHtml(); }
  renderRaceHud();
});
// the ride over (the summary's finish resets the session): no race behind the menu
session.addEventListener('change', () => { if (race && !session.hasRide && race.t > 0) endRace(); });

// ---------- The HUD ----------
const ordinal = (n) => { const t = n % 100, u = n % 10; return `${n}${t >= 11 && t <= 13 ? 'th' : u === 1 ? 'st' : u === 2 ? 'nd' : u === 3 ? 'rd' : 'th'}`; };
/** A time gap: "+4.2 s", "+1:05", "—". */
export function fmtRaceGap(s, sign = '+') {
  if (!Number.isFinite(s)) return '—';
  const a = Math.abs(s);
  const body = a < 60 ? `${a.toFixed(1)} s` : `${Math.floor(a / 60)}:${String(Math.floor(a % 60)).padStart(2, '0')}`;
  return `${sign}${body}`;
}
const colourOf = (row) => {
  if (row.isUser) return 'var(--accent, #ff7a1a)';
  const b = race?.bots.find((x) => x.id === row.id);
  return b?.css || '#ccc';
};
let lastHud = 0;
function renderRaceHud(now = performance.now()) {
  const box = $('hRace'), pill = $('hDraft');
  if (!box) return;
  if (!race) { box.hidden = true; if (pill) pill.hidden = true; return; }
  // Drafting: the cue at once, the panel 4× a second
  const cut = race.userDraft;
  if (pill) { pill.hidden = !(cut >= 0.05); if (!pill.hidden) $('hDraftV').textContent = `−${Math.round(cut * 100)} %`; }
  if (now - lastHud < 250) return;
  lastHud = now;
  const st = race.standings(), i = st.findIndex((r) => r.isUser), me = st[i];
  if (race.phase === 'neutral') {
    const toLine = Math.max(0, race.startLineM - session.routeRidden);
    box.innerHTML = `<div class="rc-pos"><b>${st.length} riders</b><small>${race.mode === 'teams' ? `${race.field.teams.length} teams` : 'free-for-all'} · ${DIFFICULTY[race.difficulty].label}</small></div>` +
      `<div class="rc-note">Rolling start · the race starts at the line${toLine > 1 ? ` in ${Math.round(toLine)} m` : ''}</div>`;
    box.hidden = false;
    return;
  }
  const ahead = st[i - 1], behind = st[i + 1], lead = st[0];
  const gapTo = (o) => (o ? Math.abs(o.gapS - me.gapS) : null);
  const done = me.finishT != null;
  const rows = [];
  const show = new Set([0, 1, 2, i - 1, i, i + 1].filter((k) => k >= 0 && k < st.length));
  let last = -1;
  for (const k of [...show].sort((a, b) => a - b)) {
    if (k > last + 1) rows.push('<li class="sep">⋯</li>');
    const r = st[k];
    rows.push(`<li class="${r.isUser ? 'me' : ''}"><span>${r.place}</span><i style="background:${colourOf(r)}"></i><span>${escapeHtml(r.isUser ? 'You' : r.name)}</span><span>${k === 0 ? (r.finishT != null ? 'finished' : 'leader') : fmtRaceGap(r.gapS)}</span></li>`);
    last = k;
  }
  box.innerHTML = `<div class="rc-pos"><b>${me.place} / ${st.length}</b><small>${done ? `finished · ${fmtRaceGap(race.user.finishT, '')}` : `${fmtDist(Math.max(0, race.finishM - session.routeRidden), 1)} ${distUnit()} to go`}</small></div>` +
    `<div class="rc-gaps">${ahead ? `<small>ahead</small><b>${fmtRaceGap(gapTo(ahead), '−')}</b>` : ''}${behind ? `<small>behind</small><b>${fmtRaceGap(gapTo(behind))}</b>` : ''}${i > 0 ? `<small>leader</small><b>${fmtRaceGap(me.gapS)}</b>` : ''}</div>` +
    `<ol>${rows.join('')}</ol>`;
  box.hidden = false;
}

// ---------- The world and the minimap ----------
/** The field for the 3D world ([features] world.setRaceSource): each bot where it is on the route, or null without a race. */
export function raceRidersFor(route) {
  if (!race || route !== R?.route) return null;
  const run = session.running;
  return race.bots.map((b) => ({ id: b.id, pos: wrapDist(route, R.startM + b.s), x: b.x, speed: run ? b.v : 0, cadence: run ? b.cad : 0,
    grade: race.gradeAt(b.s), power: run ? b.power : 0, ftp: b.cp, hue: b.hue, light: b.light, kit: b.kit || null }));
}
/** The field on the minimap: [{ pos, color }] (route metres), or null. */
export function raceDots(route) {
  if (!race || route !== R?.route) return null;
  return race.bots.map((b) => ({ pos: wrapDist(route, R.startM + b.s), color: b.css || '#ddd' }));
}

// ---------- The summary ----------
/** The race's placings for the summary (and its XP noted), or '' without a race. */
export function raceSummaryHtml() {
  if (!race || race.t0 == null) return '';
  const res = race.result();
  noteRace(res.place != null ? { place: res.place, field: res.field, difficulty: race.difficulty } : null);   // (a DNF earns no race XP)
  const teamOf = (id) => race.field.teams.find((t) => t.id === id);
  const rows = res.rows.map((r) => {
    const t = teamOf(r.team), b = race.bots.find((x) => x.id === r.id);
    const dot = `<i class="team-dot" style="background:${r.isUser ? 'var(--accent)' : b?.css || '#ccc'}"></i>`;
    return `<tr class="${r.isUser ? 'me' : ''}"><td>${r.isUser && res.place == null ? 'DNF' : r.place}</td><td>${dot}${escapeHtml(r.isUser ? 'You' : r.name)}</td>` +
      `${race.mode === 'teams' ? `<td>${escapeHtml(t?.name || '')}</td>` : ''}<td>${r.isUser && res.place == null ? '—' : `${fmtRaceGap(r.time, '')}${r.projected ? ' <small class="muted">est.</small>' : ''}`}</td><td>${r.place === 1 ? '' : fmtRaceGap(r.gapS)}</td></tr>`;
  }).join('');
  const head = res.place != null ? `<b>Race · ${ordinal(res.place)} of ${res.field}</b>` : `<b>Race · did not finish</b> <small class="muted">${fmtDist(Math.max(0, session.routeRidden), 1)} of ${fmtDist(res.finishM, 1)} ${distUnit()}</small>`;
  const teams = race.mode === 'teams' ? `<p class="muted small">Teams (best three places): ${res.teams.map((t, k) => `${k + 1}. ${escapeHtml(t.name)}${t.id === 0 ? ' (yours)' : ''}`).join(' · ')}</p>` : '';
  return `<div class="row">${head}<small class="muted">${DIFFICULTY[race.difficulty].label} · ${race.mode === 'teams' ? 'teams' : 'free-for-all'}</small></div>` +
    `<table><thead><tr><th>#</th><th>Rider</th>${race.mode === 'teams' ? '<th>Team</th>' : ''}<th>Time</th><th>Gap</th></tr></thead><tbody>${rows}</tbody></table>${teams}`;
}
