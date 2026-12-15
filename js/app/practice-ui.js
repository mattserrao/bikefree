// [1.6.0] Team Practice on a route (owner: "Add a mode which can be added to routes: Team Practice … reuse a lot of the
// existing wiring and not introduce excessive clutter"). A switch in the route options (beside "Ride a workout"), with a
// team target (% of FTP) and "vs another team" under it; the practice (js/race/team-practice.js) stepped with the session's
// clock like a race; the team's averaged watts set your speed (js/session.js teamPowerW), your draft lightens the trainer as
// in a race (session.draft); the race's calls (keys 1–3, the handlebars' B / ▲ / ▼) are Swap, Harder and Easier; the
// teammates and the rival team drawn by the race's riders (world.setRaceSource), on the minimap, in the race HUD panel and
// the summary. Never with a race or a workout. (Part of the app: js/app.js imports every module in js/app/.)
import { TICK_MS } from '../session.js';
import { saveSettings } from '../settings.js';
import { wrapDist, routeAt } from '../gpx.js';
import { makeField } from '../race/field.js';
import { TeamPractice, PRACTICE } from '../race/team-practice.js';
import { $, toast, log, settings, session, profiles, fmtDist, distUnit, escapeHtml } from './core.js';
import { currentRace, raceable } from './race-ui.js';
import { raceTeam } from './team.js';

const PCTS = [70, 75, 80, 85, 90, 95, 100, 105, 110];

/** The saved setup: { on, pct (0.5–1.3), vs }. */
export function practiceSetup() {
  const p = settings.practice && typeof settings.practice === 'object' ? settings.practice : {};
  const pct = Number(p.pct);
  return { on: !!p.on, pct: pct >= PRACTICE.pctRange[0] && pct <= PRACTICE.pctRange[1] ? pct : 0.9, vs: !!p.vs };
}
export function setPracticeSetup(change) {
  settings.practice = { ...practiceSetup(), ...change };
  saveSettings(settings);
  renderPracticeOpt();
  document.dispatchEvent(new (document.defaultView?.CustomEvent || CustomEvent)('bf:practice'));   // (the workout line hides: js/app/workouts-ui.js)
}
/** Whether Start rides a team practice on this route (not on a race's start, nor where a race couldn't run). */
export const practiceOn = (r = session.route) => practiceSetup().on && raceable(r);

// ---------- The route options' switch ----------
export function renderPracticeOpt(r = session.route) {
  const box = $('pvTeam');
  if (!box) return;
  const show = !!r && raceable(r);
  box.hidden = !show;
  if (!show) return;
  const s = practiceSetup();
  $('tpOn').checked = s.on;
  $('tpMore').hidden = !s.on;
  $('tpVs').checked = s.vs;
  $('tpPct').value = String(Math.round(s.pct * 100));
  $('tpSub').textContent = s.on ? `You + 3 teammates · team target ${Math.round(settings.ftp * s.pct)} W · Swap, Harder, Easier: keys 1–3` : '';
}
function wire() {
  const on = $('tpOn');
  if (!on) return;
  $('tpPct').innerHTML = PCTS.map((p) => `<option value="${p}">${p} % of FTP</option>`).join('');
  on.addEventListener('change', () => setPracticeSetup({ on: on.checked }));
  $('tpVs').addEventListener('change', () => setPracticeSetup({ vs: $('tpVs').checked }));
  $('tpPct').addEventListener('change', () => setPracticeSetup({ pct: Number($('tpPct').value) / 100 }));
  renderPracticeOpt();
}
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', wire); else wire();

// ---------- The practice ----------
let tp = null, P = null;
export const currentPractice = () => tp;

/** Called as the ride screen opens (js/app/ride-screen.js startRide, after prepareRace): a practice, or none. */
export function preparePractice({ workout = false } = {}) {
  const s = practiceSetup(), r = session.route;
  if (!s.on || currentRace() || workout || session.mode !== 'route' || !raceable(r)) { endPractice(); return; }
  if (tp && P?.route === r && session.hasRide) return;
  const startM = session.routeStart;
  const finishM = session.routeFinishM ?? session.routeGoalM ?? (r.netRide && !r.netOpen && r.lapM > 0 ? r.lapM : r.total > 0 ? r.total : 10000);
  const seed = (Date.now() / 1000) | 0;
  // the riders, as a race's: a 12-rider team field (three teams of four), your team and the next one
  const field = makeField({ size: 12, mode: 'teams', ftp: settings.ftp, riderKg: settings.riderKg, seed, userName: profiles.active?.name?.trim() || 'You', userTeam: raceTeam() });
  const pick = (t) => field.bots.filter((b) => b.team === t).slice(0, 4).map((b) => ({ id: b.id, name: b.name, kit: b.kit || null, hue: b.hue, light: b.light, css: b.css, code: field.teams[t].code }));
  const params = session.physicsParams();
  tp = new TeamPractice({ ftp: settings.ftp, pct: s.pct, mates: pick(0), rival: s.vs ? { name: field.teams[1].name, mates: pick(1) } : null, finishM, params, seed,
    gradeAt: (d) => routeAt(r, wrapDist(r, startM + d)).grade });
  P = { route: r, startM, field, finishM, look: new Map([...pick(0), ...pick(1)].map((m) => [m.id, m])), doneNoted: false };
  session.teamParams = { ...params, cda: params.cda * (1 - PRACTICE.teamCut) };
  session.teamPowerW = 0;
  session.raceCalls = true;   // (the handlebars' B, ▲, ▼: Swap, Harder, Easier)
  session.draft = 0;
  toast(`Team practice: you + 3 · target ${Math.round(tp.targetW)} W${s.vs ? ` · vs ${field.teams[1].name}` : ''} · 1 Swap, 2 Harder, 3 Easier`);
  log('app', `Team practice: target ${Math.round(tp.targetW)} W, ${fmtDist(finishM, 1)} ${distUnit()}${s.vs ? `, vs ${field.teams[1].name}` : ''}`, 'ok');
}
export function endPractice() {
  if (!tp) return;
  tp = null; P = null;
  session.teamPowerW = null; session.teamParams = null;
  if (!currentRace()) { session.draft = 0; session.raceCalls = false; }
  const box = $('hRace');
  if (box && !currentRace()) { box.hidden = true; box.classList.remove('tp'); }
}

/** Your call: 'swap' | 'harder' | 'easier' (keys 1–3, the handlebars). */
export function practiceCall(kind) {
  if (!tp) return;
  const t = tp.call(kind);
  if (t) { toast(t); hudAt = 0; }
}
for (const [ev, kind] of [['race-attack', 'swap'], ['race-sitin', 'swap'], ['race-pull', 'harder'], ['race-chase', 'easier']]) session.addEventListener(ev, () => practiceCall(kind));

session.addEventListener('tick', (e) => {
  if (!tp) return;
  if (session.mode !== 'route' || session.route !== P.route || currentRace()) { endPractice(); return; }
  const { runSteps = 0 } = e.detail || {};
  const dt = TICK_MS / 1000;
  const pedalling = session.power > 0 || session.cadence > 0;
  for (let i = 0; i < runSteps; i++) tp.step(dt, { s: session.routeRidden, power: session.power, pedalling });
  session.teamPowerW = tp.teamW;
  session.draft = tp.userDraft;
  for (const ev of tp.takeEvents()) {
    log('app', `Team practice: ${ev.text}`, ev.kind === 'finish' ? 'ok' : 'info');
    if (ev.kind === 'ask' || ev.kind === 'rival-finish' || ev.kind === 'finish') toast(ev.text);
  }
  renderHud();
});

// ---------- The HUD (the race panel), the world, the minimap, the summary ----------
let hudAt = 0;
const short = (n) => { const [f, ...l] = String(n).split(' '); return l.length ? `${f} ${l.join(' ')[0]}.` : f; };   // (Brieuc T.)
function renderHud(now = performance.now()) {
  const box = $('hRace'), pill = $('hDraft');
  if (!box || !tp) return;
  if (pill) { pill.hidden = !(tp.userDraft >= 0.05); if (!pill.hidden) $('hDraftV').textContent = `−${Math.round(tp.userDraft * 100)} %`; }
  if (now - hudAt < 250) return;
  hudAt = now;
  const lead = tp.leader, k = tp.userIndex;
  const line = tp.order.map((id) => { const m = tp.members.find((x) => x.id === id); const nm = m.isUser ? 'You' : escapeHtml(short(m.name)); return `<li class="${m.isUser ? 'me' : ''}${m === lead ? ' front' : ''}">${nm}</li>`; }).join('');
  const ask = !lead.isUser && lead.pulled > lead.pullS ? `<div class="rc-note">${escapeHtml(lead.name)} wants to swap — 1 / B</div>` : '';
  const gap = tp.rivalGapM;
  const vs = gap == null ? '' : `<div class="rc-note">${escapeHtml(tp.rival.name)} ${Math.abs(gap) < 1 ? 'level' : `${Math.round(Math.abs(gap))} m ${gap > 0 ? 'behind' : 'ahead'}`}</div>`;
  box.innerHTML = `<div class="rc-pos"><b>${k === 0 ? 'On the front' : `${k + 1}${['', '', 'nd', 'rd', 'th'][k + 1] || 'th'} in line`}</b><small>Team ${Math.round(tp.teamW)} W · target ${Math.round(tp.targetW)} W</small></div>` +
    `<ol class="rc-list tp-line">${line}</ol>${ask}${vs}`;
  box.classList.add('tp');
  box.hidden = false;
}

/** The riders for the world (js/world/toolbox/life/race-riders.js), as js/app/race-ui.js raceRidersFor gives them, or null. */
export function practiceRidersFor(route) {
  if (!tp || route !== P?.route) return null;
  const run = session.running;
  return tp.riders().map((b) => {
    const m = P.look.get(b.id) || {};
    const v = b.team === 'rival' ? b.v : session.speedMps;
    return { id: b.id, pos: wrapDist(route, P.startM + b.s), x: b.x, speed: run ? v : 0, cadence: run ? b.cadence : 0, grade: tp.gradeAt(b.s), power: run ? b.power : 0,
      ftp: tp.ftp, hue: m.hue ?? 0, light: m.light ?? 1, kit: m.kit || null, name: b.name, code: m.code || '', css: m.css || '' };
  });
}
export function practiceDots(route) {
  if (!tp || route !== P?.route) return null;
  return tp.riders().map((b) => ({ pos: wrapDist(route, P.startM + b.s), color: P.look.get(b.id)?.css || '#ddd' }));
}
/** The summary's lines, or ''. */
export function practiceSummaryHtml() {
  if (!tp) return '';
  const swaps = tp.members.filter((m) => !m.isUser).length;
  const R = tp.rival;
  let res = '';
  if (R) {
    if (tp.finishT != null && (R.finishT == null || tp.finishT <= R.finishT)) res = `Your team beat ${escapeHtml(R.name)}`;
    else if (R.finishT != null) res = `${escapeHtml(R.name)} won${tp.finishT != null ? ` by ${(tp.finishT - R.finishT).toFixed(1)} s` : ''}`;
    else res = `vs ${escapeHtml(R.name)}: ${tp.rivalGapM >= 0 ? `${Math.round(tp.rivalGapM)} m up` : `${Math.round(-tp.rivalGapM)} m down`}`;
  }
  return `<div class="row"><b>Team practice${res ? ` · ${res}` : ''}</b><small class="muted">you + ${swaps} · target ${Math.round(tp.targetW)} W</small></div>`;
}
