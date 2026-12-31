// Races against bot riders in the app ([features, 12 Dec 2026], owner: "No live multiplayer (no server yet). Build offline
// races"): the setup in Ride options (field size, Free-for-all or Teams, Easy / Medium / Hard), the race (js/race/race.js)
// stepped with the session's clock like the pacer, the user's draft handed to the session (it lightens the trainer: js/session.js
// riderParams), the field drawn in the 3D world (js/world/toolbox/life/race-riders.js, through world.setRaceSource), the HUD
// (place, gaps, the riders round you, a Drafting cue), the minimap's dots, and the placings in the summary (XP: js/app/xp-ui.js).
// A race keeps to its course: on a network route the turns are locked to the plan (session.turnsLocked).
// (Part of the app: js/app.js imports every module in js/app/.)
import { sound, COUNTDOWN_S } from '../sound.js';
import { TICK_MS } from '../session.js';
import { saveSettings } from '../settings.js';
import { wrapDist, routeAt } from '../gpx.js';
import { startArchM, toLapLine } from '../route-plan.js';
import { makeField, clampSize, DIFFICULTY } from '../race/field.js';
import { courseCheckpoints, JERSEY_KIT, JERSEYS } from '../race/stage-race.js';   // [home, 14 Dec] stages
import { playerKit, setPlayerKit } from '../kit/current.js';
import { Race } from '../race/race.js';
import { $, toast, log, settings, session, profiles, fmtDist, distUnit, escapeHtml } from './core.js';
import { noteRace } from './xp-ui.js';
import { renderOptsSummary, sameAsCurrent, setRaceStart, raceStartNow } from './route-options.js';
import { openSummary } from './summary.js';   // [features, 12 Dec] the race's results pop up at its finish
import { playCeremony, CEREMONY } from './ceremony.js';   // [1.3.1] the podium
import { raceTeam, myTeam } from './team.js';   // [1.3.2] your team
import { FLAGS } from './flags.js';   // [1.3.2] your flag in the standings

// ---------- The setup ----------
// [home, 14 Dec 2026] (owner: races get their own section) The setup lives in the Races view (js/app/races-view.js), no
// longer in Ride options: settings.race keeps the field's size, kind and difficulty (and, PR B, the team plan and role);
// a race is armed only by starting from the Races view — the Routes menu's Start rides alone.
const MODES = ['ffa', 'teams'];
export const PLANS = ['protect', 'sprint', 'breakaway', 'climber'];
// [home, 14 Dec] (PR B) a tour's stage: { tourId, name, stage, stages, seed, fatigue, formK, gcGap, jerseys: { lider: id … },
// setup, onDone(race) } — set by js/app/tours-ui.js before the stage starts; null for a single race
let stageCtx = null;
export function setStageContext(c) { stageCtx = c || null; }
let armed = false;
/** Arm (or disarm) the next ride as a race (the Races view's Start). */
export function armRace(on) { armed = !!on; }
/** The saved race setup ({ on, size, mode, difficulty }), cleaned; on: armed by the Races view. */
export function raceSetup() {
  const r = settings.race && typeof settings.race === 'object' ? settings.race : {};
  return { on: armed, size: clampSize(r.size ?? 20), mode: MODES.includes(r.mode) ? r.mode : 'ffa', difficulty: DIFFICULTY[r.difficulty] ? r.difficulty : 'medium',
    plan: PLANS.includes(r.plan) ? r.plan : 'protect', role: r.role === 'domestique' ? 'domestique' : 'leader' };   // ([home, 14 Dec] team races: your team's plan, your role)
}
/** Change the saved setup (the Races view's controls). */
export function setRaceSetup(change) {
  const { on, ...keep } = { ...raceSetup(), ...change };
  settings.race = keep;
  saveSettings(settings);
}
/** (Ride options no longer has a race: nothing to add to its summary.) */
export function raceOptsText() { return ''; }
export function renderRaceChoice() { renderOptsSummary(); }
// the Routes menu's Start (not a resume of the race under way) rides without bots
$('startBtn')?.addEventListener('click', () => { if (!(race && session.hasRide && sameAsCurrent())) { armRace(false); setRaceStart(null); } }, { capture: true });

// ---------- The race under way ----------
let race = null;      // the Race, or null
let R = null;         // { key, route, startM, setup, finishedNoted, lastEventAt }
const raceKey = (setup) => `${session.route?.name}:${session.routeStart}:${session.routeFinishM ?? session.routeGoalM ?? 'lap'}:${setup.size}:${setup.mode}:${setup.difficulty}:${setup.plan}:${setup.role}:${settings.ftp}:${stageCtx ? `${stageCtx.tourId}#${stageCtx.stage}` : ''}`;
/** A route a race can run on: a course with a line to follow (not Endless, not a network free ride). */
export const raceable = (r) => !!r && !r.endless && !r.endlessRide && !r.free;   // ([1.6.1] the velodrome too: a bunch race over so many laps)

/** The race's finish (ridden metres): the ride's finish or goal, else one lap (a loop), else the route's end, else 10 km. */
function finishOf(r) {
  // ([1.0.2] owner: "allow laps for very short routes" — a tour stage of so many laps round a loop)
  if (raceStartNow()?.lengthM > 0) return raceStartNow().lengthM;   // ([1.6.1] a tour stage on part of a route)
  const laps = raceStartNow()?.laps || r.raceLaps || 1, lap = r.netRide && !r.netOpen && r.lapM > 0 ? r.lapM : r.closed && r.total > 0 ? r.total : 0;
  if (lap > 0 && session.routeFinishM == null && (laps > 1 || session.routeGoalM == null)) return lap * laps + toLapLine(r, session.routeStart);   // (from the line to the line)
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
  const setup = stageCtx ? { ...raceSetup(), ...stageCtx.setup, on: raceSetup().on } : raceSetup();
  if (!setup.on || session.mode !== 'route' || !session.route) { endRace(); return; }
  if (!raceable(session.route)) { endRace(); toast('Races need a route with a course (not Endless or a free ride)'); return; }
  const key = raceKey(setup);
  if (race && R?.key === key && session.hasRide) return;
  const r = session.route, startM = session.routeStart, finishM = finishOf(r);
  const params = session.physicsParams();
  const startLineM = startArchM(r, startM, { params, finishM }) - startM;
  const ctx = stageCtx;
  // ([home, 14 Dec] a tour: the same seeded field every stage, as tired as its stages left it; the field's form from stage 1;
  //  the overall gaps for the tactics; the stage's climbs and sprint)
  const seed = ctx ? ctx.seed : (Date.now() / 1000) | 0;
  const field = makeField({ ...setup, ftp: ctx?.ftp ?? settings.ftp, riderKg: settings.riderKg, seed, userName: profiles.active?.name?.trim() || 'You', userRole: setup.role, fatigue: ctx?.fatigue || null, userTeam: raceTeam() });   // ([1.3.2] your team)
  const eleAt = (d) => routeAt(r, wrapDist(r, startM + d)).ele;
  const checkpoints = ctx ? courseCheckpoints(eleAt, startLineM, finishM) : [];
  race = new Race({ field, startLineM, finishM, params, seed, user: { name: profiles.active?.name?.trim() || 'You' },
    gradeAt: (d) => routeAt(r, wrapDist(r, startM + d)).grade, plan: setup.plan, checkpoints,
    nudge: !ctx || ctx.stage === 0, formK: ctx && ctx.stage > 0 ? ctx.formK || 1 : 1, gcGap: ctx?.gcGap || null, narrows: r.scene?.narrows || null, courseM: (d) => wrapDist(r, startM + d) });
  R = { key, route: r, startM, setup, finishedNoted: false, toastAt: 0, ctx };
  session.raceCalls = field.mode === 'teams';   // ([home, 14 Dec] the handlebars' B, Z, ▲ and ▼ call your team)
  wearJerseys(ctx?.jerseys);
  session.turnsLocked = !!r.netRide;
  session.draft = 0;
  toast(`Race: ${field.size} riders · ${field.mode === 'teams' ? `${field.teams.length} teams` : 'free-for-all'} · ${DIFFICULTY[field.difficulty].label}${r.netRide ? ' · the course follows the route (no turns)' : ''}`);
  log('app', `Race: ${field.size} riders, ${field.mode === 'teams' ? `${field.teams.length} teams` : 'free-for-all'}, ${DIFFICULTY[field.difficulty].label} (bots average ${Math.round(field.avgW)} W), ${fmtDist(finishM, 1)} ${distUnit()}`, 'ok');
}

/** [home, 14 Dec] The tour's jerseys on their holders: a bot's outfit, or yours (your own kit back after the stage). */
let wearing = null;
function wearJerseys(J) {
  if (!J || !race) return;
  for (const [j, id] of Object.entries(J)) {
    if (!id || !JERSEY_KIT[j]) continue;
    const b = race.bots.find((x) => x.id === id);
    if (b) { b.kit = { ...(b.kit || { shorts: '#121418', frame: { a: '#1f2a44', b: '#ff7a1a' }, wheels: '#16171a', skin: '#d6a07c' }), jersey: { ...JERSEY_KIT[j], q: JERSEY_KIT[j].b } }; b.jersey = j; b.css = JERSEY_KIT[j].a; }
    else if (id === 'you' && !wearing) { wearing = playerKit(); setPlayerKit({ ...(wearing || {}), jersey: { ...JERSEY_KIT[j], q: JERSEY_KIT[j].b } }); race.user.jersey = j; }
  }
  if (race.user) race.user.jerseys = Object.entries(J).filter(([, id]) => id === 'you').map(([j]) => j);
}
/** [home, 14 Dec] Your call to your team: 'attack' | 'chase' | 'pull' | 'sitin' (keys 1–4, the handlebars). */
export function raceCall(kind) {
  if (!race) return;
  if (race.mode !== 'teams') { toast('Team calls are for team races'); return; }
  const t = race.call(kind);
  toast(t || 'No teammate free to answer');
}
for (const [ev, kind] of [['race-attack', 'attack'], ['race-chase', 'chase'], ['race-pull', 'pull'], ['race-sitin', 'sitin']]) session.addEventListener(ev, () => raceCall(kind));
/** [home, 14 Dec] the stage scored once (js/app/tours-ui.js onDone): at the results, or when the race ends after your finish. */
function scoreOnce() {
  if (!race || !R?.ctx || R.scored || race.user.finishT == null) return;
  R.scored = true;
  try { const end = R.ctx.onDone?.(race); if (end) R.tourEnd = end; } catch (err) { log('app', `Tour: ${err?.message || err}`, 'error'); }
}
/** No race any more (racing turned off, another ride, the ride over). */
export function endRace() {
  if (!race) return;
  scoreOnce();
  race = null; R = null;
  session.draft = 0; session.turnsLocked = false; session.raceCalls = false;
  if (wearing !== null) { setPlayerKit(wearing); wearing = null; import('./kit-ui.js').then((m) => m.refreshKit()).catch(() => {}); }
  renderRaceHud();
}

export const currentRace = () => race;
/** (the stage under way, or null: the tests) */
export const raceState = () => (R ? { ctx: !!R.ctx, scored: !!R.scored, resultsShown: !!R.resultsShown, finishedNoted: !!R.finishedNoted } : null);

/** [features, 12 Dec, owner: "when the race concludes for the user, a pop-up with the race results and a prompt to save /
 *  export the .fit"] The summary opens this long after you cross the line (the riders round you cross meanwhile). */
export const RESULTS_AFTER_S = 7;

/** [1.32.0] The countdown, timed so its GO lands as you roll over the start line; the bell as you start a race's last lap. */
const ATTACK_GAP_S = 45, LAST_KM = 1000;
function raceSounds() {
  const s = session.routeRidden, v = session.speedMps;
  if (!R.counted) {
    if (race.phase !== 'neutral') { R.counted = true; sound.cue('countdown', { now: true, from: COUNTDOWN_S }); }   // (already over it: GO alone)
    else if (v > 1) {
      // (still getting up to speed: how long the line is away at the speed you'll average to it)
      R.gain = .7 * (R.gain || 0) + .3 * Math.max(0, Math.min(1.5, (v - (R.vWas ?? v)) / (TICK_MS / 1000)));
      const eta = (race.startLineM - s) / (v + R.gain * COUNTDOWN_S / 2);
      if (eta <= COUNTDOWN_S) { R.counted = true; sound.cue('countdown', { now: true, from: Math.max(0, COUNTDOWN_S - eta) }); }
    }
    R.vWas = v;
  }
  // the last kilometer (of a race longer than that by half)
  if (!R.lastKm && race.phase === 'race' && race.user.finishT == null && race.finishM - race.startLineM > LAST_KM * 1.5 && s >= race.finishM - LAST_KM) { R.lastKm = true; sound.cue('last-km'); }
  const laps = raceStartNow()?.laps || R.route.raceLaps || 1, lap = session.routeFinishM == null && laps > 1 ? (race.finishM - toLapLine(R.route, R.startM)) / laps : 0;
  if (lap && !R.bell && race.phase === 'race' && race.user.finishT == null && s >= race.finishM - lap) { R.bell = true; if (!session.route.velodrome) sound.cue('lap'); }
}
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
  raceSounds();
  for (const ev of race.takeEvents()) {
    log('app', `Race: ${ev.text}`, ev.kind === 'finish' || ev.kind === 'win' ? 'ok' : 'info');
    if (ev.kind !== 'start' && ev.kind !== 'finish') toast(ev.text);
    // [1.32.0] a rival attacks or goes clear: heard at most every ATTACK_GAP_S, and not once you've finished
    if ((ev.kind === 'attack' || ev.kind === 'break') && race.user.finishT == null && race.t - (R.attackAt ?? -1e9) > ATTACK_GAP_S) { R.attackAt = race.t; sound.cue('attack'); }
  }
  if (!R.finishedNoted && race.user.finishT != null) {
    R.finishedNoted = true;
    const res = race.result();
    sound.cue(res.place === 1 ? 'win' : 'finish');   // [1.32.0]
    noteRace({ place: res.place, field: res.field, difficulty: race.difficulty, role: res.role === 'domestique' ? 'domestique' : null, leaderPlace: res.leaderPlace,
      ...(R.ctx ? { stage: R.ctx.stage, tourId: R.ctx.tourId } : {}) });
    toast(`Race finished: ${ordinal(res.place)} of ${res.field}${res.place === 1 ? ' — you win!' : ''}`);
    if (res.place === 1) document.dispatchEvent(new (document.defaultView?.CustomEvent || CustomEvent)('bf:celebrate', { detail: { kind: 'race-win', stage: !!R.ctx } }));   // ([1.3.1] a salute: js/app/emotes-ui.js)
    scoreOnce();   // ([home, 14 Dec] a tour's stage scored as you cross: riders still out on course at their projected times)
    R.resultsAt = performance.now() + RESULTS_AFTER_S * 1000;
    // (a race of laps over the line of a scene with a finish view: the results wait for the roll-out and the camera's look round)
    if (session.routeFinishM == null && toLapLine(R.route, R.startM) && R.route.scene?.finishView) {
      const f = R.route.scene.finishView, mine = R; R.resultsAt += ((f.swingS ?? 3.5) + (f.holdS ?? 3) + (res.place === 1 ? 3 : 0)) * 1000;   // (a win: the salute's camera first)
      session.addEventListener('finishViewDone', () => { if (R === mine) R.resultsAt = Math.min(R.resultsAt, performance.now()); }, { once: true });
    }
  }
  // a DNF: the whole field home and you never crossed (stopped short): the results all the same, once
  if (!R.finishedNoted && R.resultsAt == null && race.phase === 'race' && race.bots.every((b) => b.finishT != null)) R.resultsAt = performance.now() + RESULTS_AFTER_S * 1000;
  // the results pop up once (Keep riding closes them for good); not over a summary already open (a ride's own finish)
  if (R.resultsAt != null && !R.resultsShown && performance.now() >= R.resultsAt) {
    R.resultsShown = true;
    scoreOnce();
    if (!$('summary').open) {
      const res = race.result(), title = res.place != null ? `Race finished — ${ordinal(res.place)} of ${res.field}` : 'Race — did not finish';
      // ([1.3.1] a podium place, or a tour's end: the ceremony first, then the summary)
      const cer = ceremonyFor(res);
      if (cer) playCeremony(cer).then(() => { if (!$('summary').open) openSummary(title); });
      else openSummary(title);
    }
  }
  // the placings kept up to date while the summary shows them (riders still out on course finish)
  if ($('summary').open && !$('sumRace').hidden && performance.now() - (R.tableAt || 0) > 1000) { R.tableAt = performance.now(); $('sumRace').innerHTML = raceSummaryHtml(); }
  renderRaceHud();
});
/**
 * [1.3.1] The ceremony for a race's results (js/app/ceremony.js), or null: a tour's end (the overall podium, then the
 * points and mountains winners in their jerseys), else your podium place (the stage's or the race's top three).
 */
export function ceremonyFor(res) {
  const you = () => profiles.active?.name?.trim() || 'You';
  const kitOf = (id) => (id === 'you' || id === race?.user?.id ? playerKit() : race?.bots.find((b) => b.id === id)?.kit || null);
  const T = R?.tourEnd;
  if (T?.gc?.length) {
    return { title: T.name, scenes: [
      { caption: `${T.gc[0].name} wins ${T.name}`, sub: T.gc.map((g, i) => `${i + 1}. ${g.name}`).join(' · '), durS: CEREMONY.gcS,
        riders: T.gc.map((g, i) => ({ name: g.name, kit: kitOf(g.id), place: i + 1, you: g.id === 'you' })) },
      ...T.jerseys.map((j) => ({ caption: `${JERSEYS[j.jersey]} jersey`, sub: j.name, durS: CEREMONY.jerseyS,
        riders: [{ name: j.name, kit: { ...(kitOf(j.id) || {}), jersey: { ...JERSEY_KIT[j.jersey], q: JERSEY_KIT[j.jersey].b } }, place: 1 }] })),
    ] };
  }
  if (!(res?.place >= 1 && res.place <= 3)) return null;
  const top = res.rows.slice(0, 3).map((r, i) => ({ name: r.isUser ? you() : r.name, kit: kitOf(r.isUser ? 'you' : r.id), place: i + 1, you: r.isUser }));
  return { title: R?.ctx ? `${R.ctx.name} · stage ${R.ctx.stage + 1}` : 'Race podium',
    scenes: [{ caption: res.place === 1 ? 'You win!' : `${ordinal(res.place)} place`, sub: top.map((t) => `${t.place}. ${t.name}`).join(' · '), riders: top }] };
}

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
// [1.3.2] the team codes (yours: your team's, in a free-for-all too) and your flag, in the HUD's list and the results
function codeOfRow(row) {
  if (row.isUser) return myTeam().code;
  return race?.field.teams.find((t) => t.id === row.team)?.code || '';
}
const codeTag = (row) => { const c = codeOfRow(row); return c ? `<small class="rc-code">${escapeHtml(c)}</small>` : ''; };
function myFlag() {
  const f = FLAGS.find((x) => x.code === myTeam().flag);
  return f ? `<svg class="rc-flag" viewBox="0 0 30 20" aria-label="${escapeHtml(f.name)}">${f.svg}</svg>` : '';
}
/** [home, 14 Dec] the jerseys a rider wears in the HUD's list (a tour's stage): small swatches; the best team's number. */
function jerseyTags(row) {
  const J = R?.ctx?.jerseys;
  if (!J) return '';
  let h = '';
  for (const j of ['lider', 'puntos', 'montana']) if (J[j] === row.id) h += `<em class="rc-j rc-${j}" title="${JERSEYS[j]}"></em>`;
  if (J.equipo != null && row.team === J.equipo) h += '<em class="rc-j rc-equipo" title="Best team">1</em>';
  return h;
}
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
    rows.push(`<li class="${r.isUser ? 'me' : ''}"><span>${r.place}</span><i style="background:${colourOf(r)}"></i><span>${codeTag(r)}${r.isUser ? myFlag() : ''}${escapeHtml(r.isUser ? 'You' : r.name)}${jerseyTags(r)}</span><span>${k === 0 ? (r.finishT != null ? 'finished' : 'leader') : fmtRaceGap(r.gapS)}</span></li>`);
    last = k;
  }
  const stageLine = R?.ctx ? `<div class="rc-note">${escapeHtml(R.ctx.name)} · stage ${R.ctx.stage + 1} of ${R.ctx.stages}${race.checkpoints.length ? ` · ${race.checkpoints.filter((c) => c.kind === 'climb').length} climbs, ${race.checkpoints.some((c) => c.kind === 'sprint') ? 'a sprint' : 'no sprint'}` : ''}</div>` : '';
  // ([mobile quality, 21 Dec] a phone's one line: the place, the gaps, the leader; a tap opens the rest — hud-layout.js)
  const mini = `<div class="rc-mini"><b>${me.place}<i>/${st.length}</i></b>${done ? `<span>finished · ${fmtRaceGap(race.user.finishT, '')}</span>` : `${ahead ? `<span>▲ ${fmtRaceGap(gapTo(ahead), '')}</span>` : ''}${behind ? `<span>▼ ${fmtRaceGap(gapTo(behind), '')}</span>` : ''}${i > 0 ? `<span>leader ${fmtRaceGap(me.gapS)}</span>` : '<span>leading</span>'}`}<em aria-hidden="true"></em></div>`;
  box.innerHTML = mini + stageLine + `<div class="rc-pos"><b>${me.place} / ${st.length}</b><small>${done ? `finished · ${fmtRaceGap(race.user.finishT, '')}` : `${fmtDist(Math.max(0, race.finishM - session.routeRidden), 1)} ${distUnit()} to go`}</small></div>` +
    `<div class="rc-gaps">${ahead ? `<small>ahead</small><b>${fmtRaceGap(gapTo(ahead), '−')}</b>` : ''}${behind ? `<small>behind</small><b>${fmtRaceGap(gapTo(behind))}</b>` : ''}${i > 0 ? `<small>leader</small><b>${fmtRaceGap(me.gapS)}</b>` : ''}</div>` +
    `<ol>${rows.join('')}</ol>`;
  box.hidden = false;
}

// ---------- The world and the minimap ----------
/** The field for the 3D world ([features] world.setRaceSource): each bot where it is on the route, or null without a race. */
export function raceRidersFor(route) {
  if (!race || route !== R?.route) return null;
  const run = session.running;
  const teams = race.field.teams;
  const first = race.bots.reduce((a, b) => (b.finishT != null && b.finishT < (a?.finishT ?? race.user.finishT ?? Infinity) ? b : a), null);
  const one = race.riders.find((x) => x.fin === 1), team = race.mode === 'teams' ? one?.team : null;
  return race.bots.map((b) => ({ id: b.id, push: b.finishT == null && race.phase === 'race' && (b.state === 'attack' || b.state === 'sprint'), done: b.finishT != null, place: b.fin, close: b.close, mate: team != null && b.team === team, team: race.mode === 'teams' ? b.team : null, won: b === first && race.raceT - b.finishT < 4, pos: wrapDist(route, R.startM + b.s), x: b.x, speed: run ? b.v : 0, cadence: run ? b.cad : 0,
    grade: race.gradeAt(b.s), power: run ? b.power : 0, ftp: b.cp, hue: b.hue, light: b.light, kit: b.kit || null,
    name: b.name, code: teams.find((t) => t.id === b.team)?.code || '', css: b.css || '' }));   // ([1.3.2] the name plates)
}
/** The field on the minimap: [{ pos, color }] (route metres), or null. */
export function raceDots(route) {
  if (!race || route !== R?.route) return null;
  return race.bots.map((b) => ({ pos: wrapDist(route, R.startM + b.s), color: b.css || '#ddd' }));   // ([home, 14 Dec] a jersey's holder: its colour, wearJerseys)
}

// ---------- The summary ----------
/** The race's placings for the summary (and its XP noted), or '' without a race. */
export function raceSummaryHtml() {
  if (!race || race.t0 == null) return '';
  const res = race.result();
  noteRace(res.place != null ? { place: res.place, field: res.field, difficulty: race.difficulty, role: res.role === 'domestique' ? 'domestique' : null, leaderPlace: res.leaderPlace,
    ...(R?.ctx ? { stage: R.ctx.stage, tourId: R.ctx.tourId } : {}) } : null);   // (a DNF earns no race XP)
  const teamOf = (id) => race.field.teams.find((t) => t.id === id);
  const rows = res.rows.map((r) => {
    const t = teamOf(r.team), b = race.bots.find((x) => x.id === r.id);
    const dot = `<i class="team-dot" style="background:${r.isUser ? 'var(--accent)' : b?.css || '#ccc'}"></i>`;
    return `<tr class="${r.isUser ? 'me' : ''}"><td>${r.isUser && res.place == null ? 'DNF' : r.place}</td><td>${dot}${codeTag(r)}${r.isUser ? myFlag() : ''}${escapeHtml(r.isUser ? 'You' : r.name)}</td>` +
      `${race.mode === 'teams' ? `<td>${escapeHtml(t?.name || '')}</td>` : ''}<td>${r.isUser && res.place == null ? '—' : `${fmtRaceGap(r.time, '')}${r.projected ? ' <small class="muted">est.</small>' : ''}`}</td><td>${r.place === 1 ? '' : fmtRaceGap(r.gapS)}</td></tr>`;
  }).join('');
  const head = res.place != null ? `<b>Race · ${ordinal(res.place)} of ${res.field}</b>` : `<b>Race · did not finish</b> <small class="muted">${fmtDist(Math.max(0, session.routeRidden), 1)} of ${fmtDist(res.finishM, 1)} ${distUnit()}</small>`;
  const teams = race.mode === 'teams' ? `<p class="muted small">Teams (best three places): ${res.teams.map((t, k) => `${k + 1}. ${escapeHtml(t.name)}${t.id === 0 ? ' (yours)' : ''}`).join(' · ')}</p>` : '';
  return `<div class="row">${head}<small class="muted">${DIFFICULTY[race.difficulty].label} · ${race.mode === 'teams' ? 'teams' : 'free-for-all'}</small></div>` +
    `<table><thead><tr><th>#</th><th>Rider</th>${race.mode === 'teams' ? '<th>Team</th>' : ''}<th>Time</th><th>Gap</th></tr></thead><tbody>${rows}</tbody></table>${teams}` +
    (res.role === 'domestique' && res.leaderPlace ? `<p class="muted small">Your leader ${escapeHtml(res.leaderName || '')} finished ${ordinal(res.leaderPlace)}</p>` : '') +
    (R?.ctx?.summaryHtml ? R.ctx.summaryHtml() : '');   // ([home, 14 Dec] a tour's stage: the overall and the jerseys)
}
