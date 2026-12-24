// Tours in the app ([home, 14 Dec 2026], PR B; owner: "select from the existing tours … or create their own tour (1-4
// stages)", "One stage per sitting"). The rules: js/race/stage-race.js; the prebuilt tours: js/race/tours.js.
//   Tours tab        the prebuilt tours and your own; the one in progress with its standings (overall, points, mountains, team)
//   Create a tour    a name, 1–4 stages from the routes a race can run on, the field; Save, or Start stage 1
//   Continue bars    on the home screen and in Races: the next stage, or Abandon (asked first)
// A tour's progress is kept per rider on this device (localStorage), one stage per sitting: each stage is a race
// (js/app/race-ui.js setStageContext) on the same seeded field, scored when its results show; the last stage's ride carries
// the tour's XP (js/app/xp-ui.js noteTour).
// (Part of the app: js/app.js imports every module in js/app/.)
import { sound } from '../sound.js';
import { TOURS, TOUR_BY_ID, MAX_STAGES, REGIONS, stagesNow } from '../race/tours.js';
import { PLACE_HEROES } from './place-hero.js';   // [brumes tours] a tour card's picture
import { KIT_ITEMS } from '../kit/catalog.js';   // [brumes tours] the winner's jersey's name
import { newTour, scoreStage, standings, jerseys, gcGaps, JERSEYS } from '../race/stage-race.js';
import { $, toast, log, settings, profiles, trainer, fmtDist, distUnit, fmtElev, elevUnit, escapeHtml } from './core.js';
import { raceSetup, setStageContext } from './race-ui.js';
import { raceRoutes, startRaceOn, fieldHtml, bindField, onRaceTab, showTab } from './races-view.js';
import { wireRows, bindRows } from './route-carousels.js';
import { syncGlobe, tourView, regionOfTour, showTour } from './globe-menu.js';   // [globe]
import { newFilters, filterBarHtml, bindFilterBar, applyFilters, rowHtml, drawRowTraces } from './route-browser.js';   // [1.1.0] the tour builder's routes
import { noteTour } from './xp-ui.js';
import { myTeam } from './team.js';   // [1.3.2]
import { TEAM_KITS } from '../race/field.js';
import { onView, setView } from './home.js';
import { routeAt, wrapDist } from '../gpx.js';   // [1.0.2] the stage's profile on "Today's ride"
import { loadRouteItem } from './route-loading.js';
import { PAIR_LABEL } from './devices.js';   // [1.6.2] Start pairs the trainer when there's none
import { partEditorHtml, fillPartEditors, setPart, LAPS_MAX } from './tour-stage-parts.js';   // [1.6.1] a stage's part of its route

// ---------- storage (per rider, this device) ----------
const key = () => `bikefree.tours.v1.${profiles.active?.id || 'local'}`;
function load() { try { return stagesNow(JSON.parse(localStorage.getItem(key())) || {}); } catch { return {}; } }
function save(d) { try { localStorage.setItem(key(), JSON.stringify(d)); } catch (err) { log('app', `Tours: ${err?.message || err}`, 'error'); } }
export const activeTour = () => load().active || null;
const myTours = () => load().mine || [];

// ---------- helpers ----------
const fmtT = (s) => { const a = Math.max(0, Math.round(s)), h = Math.floor(a / 3600), m = Math.floor((a % 3600) / 60), x = a % 60; return h ? `${h}:${String(m).padStart(2, '0')}:${String(x).padStart(2, '0')}` : `${m}:${String(x).padStart(2, '0')}`; };
const ord = (n) => { const t = n % 100, u = n % 10; return `${n}${t >= 11 && t <= 13 ? 'th' : u === 1 ? 'st' : u === 2 ? 'nd' : u === 3 ? 'rd' : 'th'}`; };
function stageInfo(st) {
  const r = raceRoutes().find((x) => x.id === st.item);
  const n = st.laps > 1 ? st.laps : 1;   // ([1.0.2] a short circuit's laps: its distance and climbing that many times)
  const km = st.km ?? (st.lengthM > 0 ? (st.lengthM / 1000) * n : r?.km != null ? r.km * n : null), climb = st.climbM ?? (r?.climb != null ? r.climb * n : null);
  // ([1.6.1] a part of the route: its name after the route's — "Tour des Brumes · Le Mur")
  return { name: `${st.name || r?.name || st.item}${st.part?.label ? ` · ${st.part.label}` : ''}${n > 1 ? ` · ${n} laps` : ''}`, sub: st.sub || r?.where || '', km, climb, ok: !!r };
}
// [brumes tours, 14 Dec] (owner: "tour cards should have an image from one of the route cards") a stage's route picture:
// a Côte des Brumes route's own, a scenic route's, an Out West route's map picture
function stageImage(st) {
  const id = String(st?.item || '');
  let m = /^builtin-graph-(lv-[\w-]+)$/.exec(id);
  if (m) return `routes/places/longvalley/${m[1]}.webp`;
  m = /^builtin-park-(\w+)$/.exec(id);
  if (m && PLACE_HEROES.includes(m[1])) return `routes/places/${m[1]}.webp`;
  m = /^builtin-graph-(outwest)-/.exec(id);
  return m && PLACE_HEROES.includes(m[1]) ? `routes/places/${m[1]}.webp` : null;
}
const tourImage = (def) => def.image || def.stages.map(stageImage).find(Boolean) || null;
const jerseySvg = (j) => `<em class="rc-j rc-${j}"></em>`;

// ---------- the continue bars ----------
// ([1.26.0] the home screen's is one of Today's ride's three cards: js/app/today.js draws it from tourSlide)
function tourNow() {
  const t = activeTour();
  if (!t) return null;
  const st = t.stages[t.stage], info = stageInfo(st), J = jerseys(t), gc = standings(t, 'gc'), me = gc.findIndex((r) => r.id === 'you');
  const gap = me > 0 ? ` · ${ord(me + 1)} overall, ${fmtT(gc[me].value - gc[0].value)} down` : me === 0 && t.stage > 0 ? ' · you lead the overall' : '';
  const mine = Object.entries(J).filter(([j, v]) => v === 'you' && j !== 'equipo').map(([j]) => j), worn = mine.map((j) => JERSEYS[j]);
  return { t, st, info, gap, mine, wear: worn.length ? ` · you wear ${worn.join(', ')}` : '' };
}
function renderContinue() {
  document.dispatchEvent(new (document.defaultView?.Event || Event)('bf:tours'));
  const el = $('rvCont'), n = tourNow();
  if (!el) return;
  if (!n) { el.hidden = true; el.innerHTML = ''; return; }
  const { t, info, gap, mine, wear } = n;
  el.innerHTML = `<span class="hc-j">${mine.map(jerseySvg).join('') || jerseySvg('lider')}</span>` +
    `<div class="hc-t"><b>${t.stage === 0 ? 'Start' : 'Continue'} ${escapeHtml(t.name)} · Stage ${t.stage + 1} of ${t.stages.length}</b>` +
    `<small>${escapeHtml(info.name)}${info.km != null ? ` · ${fmtDist(info.km * 1000, 1)} ${distUnit()}` : ''}${gap}${wear}</small></div>` +
    `<button type="button" class="primary" data-tour-go ${trainer.connected ? '' : 'data-pair'}>${trainer.connected ? `Ride stage ${t.stage + 1}` : 'Pair your trainer'}</button>` +
    '<button type="button" class="hbtn" data-tour-abandon>Abandon tour</button>';
  el.hidden = false;
}
/** [1.0.2] (owner: "If you have an active tour, it should be on the main page to resume on your next ride") "Today's ride", the
 *  tour's card: the stage's picture, its profile, where you stand, and one click to ride it. */
export function tourSlide() {
  const n = tourNow();
  if (!n) return '';
  const { t, st, info, gap, mine, wear } = n, img = stageImage(st) || tourImage(TOUR_BY_ID[t.id] || t);
  return `${img ? `<img class="td-img" src="${escapeHtml(img)}" alt="">` : '<span class="td-img td-noimg" aria-hidden="true"></span>'}<div class="td-body">
    <small class="td-k"><span>Today's ride · </span>${t.stage ? 'Continue' : 'Start'} ${escapeHtml(t.name)}</small>
    <b class="td-t">Stage ${t.stage + 1} of ${t.stages.length} · ${escapeHtml(info.name)}</b>
    <small class="td-s">${info.km != null ? `${fmtDist(info.km * 1000, 1)} ${distUnit()}` : ''}${info.climb != null ? ` · ${fmtElev(info.climb).toLocaleString()} ${elevUnit()} climbing` : ''}${gap}${wear}</small>
    <svg class="td-prof" id="tdProf" viewBox="0 0 400 60" preserveAspectRatio="none" aria-hidden="true"></svg>
    <div class="td-acts"><button type="button" class="primary" data-tour-go ${trainer.connected ? '' : 'data-pair'}>${trainer.connected ? `Ride stage ${t.stage + 1}` : 'Pair<span> your trainer</span> to ride'}</button>
      <span class="hc-j">${mine.map(jerseySvg).join('')}</span>
      <button type="button" class="link" data-tour-view>Standings</button></div></div>`;
}
export function drawTourSlide() { const n = tourNow(); if (n) drawStageProfile(n.st, n.info); }
/** How many times you've finished a tour. */
export const tourTimesDone = (id) => (load().history || []).filter((h) => h.id === id).length;
/** [1.0.2] "Today's ride": the stage's climbing profile (its route loaded; the profile kept for the next time). */
const profCache = new Map();
/** A stage's profile as points on a 400 × 60 box (its route loaded once; kept). */
async function stageProfilePts(st, info) {
  const key = `${st.item}@${st.startM || 0}x${st.laps || 1}+${st.lengthM || 0}`;
  if (profCache.has(key)) return profCache.get(key);
  const item = raceRoutes().find((r) => r.id === st.item)?.item;
  if (!item) return null;
  try {
    const r = await loadRouteItem(item), len = (info.km || (r.lapM || r.total) / 1000) * 1000, startM = st.startM || 0;
    const ele = Array.from({ length: 81 }, (_, i) => routeAt(r, wrapDist(r, startM + (len * i) / 80)).ele);
    const lo = Math.min(...ele), hi = Math.max(lo + 30, ...ele);
    const pts = ele.map((e, i) => `${(i * 5).toFixed(1)},${(56 - ((e - lo) / (hi - lo)) * 50).toFixed(1)}`);
    profCache.set(key, pts);
    return pts;
  } catch { return null; }
}
const profPath = (pts) => `<path d="M0,60 L${pts.join(' L')} L400,60 Z" class="td-fill"/><path d="M${pts.join(' L')}" class="td-line"/>`;
async function drawStageProfile(st, info, svg = null) {
  const pts = await stageProfilePts(st, info);
  const el = svg || $('tdProf');
  if (pts && el) el.innerHTML = profPath(pts);
}
document.addEventListener('click', (e) => {
  if (e.target.closest('[data-tour-view]')) { setView('races'); showTab('tours'); return; }
  if (e.target.closest('[data-tour-go]')) { rideNextStage(); return; }
  if (e.target.closest('[data-tour-abandon]')) {
    const t = activeTour();
    if (t && confirm(`Abandon ${t.name}? Its standings so far are lost.`)) { const d = load(); d.active = null; save(d); renderAll(); toast(`${t.name} abandoned`); }
  }
});

// ---------- a stage ----------
export async function rideNextStage() {
  const t = activeTour();
  if (!t || t.done) return;
  const st = t.stages[t.stage];
  setStageContext({
    tourId: t.id, name: t.name, stage: t.stage, stages: t.stages.length, seed: t.seed, fatigue: t.fatigue, formK: t.formK, ftp: t.setup.ftp,
    gcGap: t.stage > 0 ? gcGaps(t) : null, jerseys: t.stage > 0 ? jerseys(t) : null,
    setup: { size: t.setup.size, mode: t.setup.mode, difficulty: t.setup.difficulty, plan: t.setup.plan, role: t.setup.role },
    onDone: (race) => stageDone(t.id, t.stage, race), summaryHtml: () => tourSummaryHtml(),
  });
  if (!(await startRaceOn(st.item, { startM: st.startM || 0, laps: st.laps || 1, lengthM: st.lengthM || null }))) setStageContext(null);
}

/** A stage's results into the tour (once, when they show); the tour's end into the ride's XP. */
function stageDone(tourId, stage, race) {
  const d = load(), t = d.active;
  if (!t || t.id !== tourId || t.stage !== stage) return;
  const res = race.result();
  const rows = res.rows.map((r) => ({ id: r.id, name: r.isUser ? (profiles.active?.name?.trim() || 'You') : r.name, team: r.team, isUser: r.isUser, finishT: r.time }));
  const mine = (J) => ['lider', 'puntos', 'montana'].filter((j) => J?.[j] === 'you'), had = t.stage > 0 ? mine(jerseys(t)) : [];
  const sum = scoreStage(t, { rows, checkpoints: race.checkpoints.map((c) => ({ kind: c.kind, cat: c.cat, double: c.double, order: c.order })), fatigue: race.fatigue(), formK: race.formK });
  lastStage = { tour: JSON.parse(JSON.stringify(t)), sum };
  let tourEnd = null;
  if (t.done) {
    const gc = standings(t, 'gc'), J = jerseys(t), place = gc.findIndex((r) => r.id === 'you') + 1;
    const nm = (id) => (id === 'you' ? profiles.active?.name?.trim() || 'You' : t.names[id] || id);
    tourEnd = { name: t.name, gc: gc.slice(0, 3).map((r) => ({ id: r.id, name: nm(r.id) })),
      jerseys: ['puntos', 'montana'].filter((j) => J[j]).map((j) => ({ jersey: j, id: J[j], name: nm(J[j]) })) };   // ([1.3.1] the ceremony: the podium, then the points and mountains)
    const kept = Object.entries(J).filter(([j, v]) => (j === 'equipo' ? v === 0 && t.setup.mode === 'teams' : v === 'you')).map(([j]) => ({ id: j, name: JERSEYS[j] }));
    const stageWins = t.stageWins.you || 0;
    noteTour({ id: TOUR_BY_ID[t.id] ? t.id : 'custom', ...(TOUR_BY_ID[t.id]?.grand ? { grand: true } : {}), name: t.name, gcPlace: place, jerseys: kept, teamWin: J.equipo === 0 && t.setup.mode === 'teams', custom: !TOUR_BY_ID[t.id], stageWins, stages: t.results.length });   // ([1.2.1] its XP per stage)
    d.history = [...(d.history || []), { id: t.id, name: t.name, at: Date.now(), gcPlace: place, jerseys: kept.map((j) => j.id), stageWins, stages: t.results.map((r) => r.userPlace ?? null) }].slice(-50);   // ([1.2.0] each stage's placing)
    d.active = null;
    toast(place === 1 ? `You win ${t.name}!` : `${t.name} finished: ${ord(place)} overall`);
    if (place === 1) document.dispatchEvent(new (document.defaultView?.CustomEvent || CustomEvent)('bf:celebrate', { detail: { kind: 'tour-win', grand: !!TOUR_BY_ID[t.id]?.grand } }));   // ([1.3.1] a tour won: its salute)
  } else {
    d.active = t;
    toast(`Stage ${stage + 1}: ${sum.userPlace ? ord(sum.userPlace) : 'done'} · stage ${t.stage + 1} next`);
  }
  // [1.32.0] the tour won; else a jersey you didn't have before this stage
  if (t.done && standings(t, 'gc')[0]?.id === 'you') sound.cue('tour');
  else if (mine(jerseys(t)).some((j) => !had.includes(j))) sound.cue('jersey');
  save(d);
  log('app', `Tour ${t.name}: stage ${stage + 1} scored (winner ${sum.winnerName})`, 'ok');
  setStageContext(null);
  renderAll();
  return tourEnd;   // ([1.3.1] the tour's end: its ceremony, js/app/race-ui.js)
}
let lastStage = null;
/** The summary's tour block (js/app/race-ui.js raceSummaryHtml): the overall after this stage and the jerseys. */
export function tourSummaryHtml() {
  if (!lastStage) return '';
  const t = lastStage.tour, gc = standings(t, 'gc'), J = jerseys(t), lead = gc[0]?.value ?? 0;
  const me = gc.findIndex((r) => r.id === 'you'), show = new Set([0, 1, 2, 3, 4, me].filter((i) => i >= 0));
  const rows = [...show].sort((a, b) => a - b).map((i) => { const r = gc[i]; return `<tr class="${r.id === 'you' ? 'me' : ''}"><td>${i + 1}</td><td>${escapeHtml(r.id === 'you' ? 'You' : r.name)}${['lider', 'puntos', 'montana'].filter((j) => J[j] === r.id).map(jerseySvg).join('')}</td><td>${i === 0 ? fmtT(r.value) : `+${fmtT(r.value - lead)}`}</td></tr>`; }).join('');
  const holder = (j) => (J[j] == null ? '—' : j === 'equipo' ? escapeHtml(`Team ${+J[j] + 1}`) : escapeHtml(J[j] === 'you' ? 'You' : t.names[J[j]] || J[j]));
  return `<h4 class="tour-h">${escapeHtml(t.name)} · ${t.done ? 'final standings' : `after stage ${t.stage} of ${t.stages.length}`}</h4>` +
    `<table><thead><tr><th>#</th><th>Overall</th><th>Time</th></tr></thead><tbody>${rows}</tbody></table>` +
    `<p class="tour-j">${['lider', 'puntos', 'montana', 'equipo'].map((j) => `${jerseySvg(j)} ${JERSEYS[j]}: <b>${holder(j)}</b>`).join(' · ')}</p>`;
}

// ---------- Tours tab ----------
let stTab = 'gc';
function tourCard(def, { mine = false } = {}) {
  const infos = def.stages.map(stageInfo), km = infos.reduce((a, x) => a + (x.km || 0), 0), climb = infos.reduce((a, x) => a + (x.climb || 0), 0);
  const top = Math.max(1, ...infos.map((x) => x.climb || 0));
  const reward = mine ? 'Tour winner jersey' : (KIT_ITEMS.find((i) => i.slot === 'jersey' && i.unlock.some((r) => r.type === 'tour' && r.kind === 'win' && r.tour === def.id))?.name || def.name) + ' jersey';
  const img = tourImage(def);
  const f = def.field || {};
  return `<article class="hub-card tour${def.grand ? ' tour-grand' : ''}" data-tour="${escapeHtml(def.id)}">
    ${img ? `<img class="tour-img" src="${escapeHtml(img)}" alt="" loading="lazy" decoding="async">` : ''}
    <div class="tour-top"><div>${def.grand ? '<small class="tour-kick">Grand tour</small>' : ''}<h3>${escapeHtml(def.name)}</h3><small class="hub-mu">${escapeHtml(def.where || 'Your tour')} · ${def.stages.length} stage${def.stages.length === 1 ? '' : 's'}</small></div>
      <span class="badge">${f.size ?? raceSetup().size} riders · ${(f.mode ?? raceSetup().mode) === 'teams' ? 'Teams' : 'Free-for-all'}</span></div>
    <ol class="tour-st">${infos.map((x, i) => `<li><span class="tn">${i + 1}</span><div><b>${escapeHtml(x.name)}</b>${x.sub ? `<small>${escapeHtml(x.sub)}</small>` : ''}<i class="tour-bar" title="Climbing: the bar is full on the tour's hilliest stage"><i style="width:${Math.max(5, Math.round(((x.climb || 0) / top) * 100))}%"></i></i></div>` +
      `<small>${x.km != null ? `${fmtDist(x.km * 1000, 1)} ${distUnit()}` : ''}${x.climb != null ? ` · ${Math.round(fmtElev(x.climb)).toLocaleString()} ${elevUnit()}` : ''}</small></li>`).join('')}</ol>
    <div class="tour-tot">Total <b>${fmtDist(km * 1000, 1)} ${distUnit()}</b> · climbing <b>${Math.round(fmtElev(climb)).toLocaleString()} ${elevUnit()}</b> <small class="hub-mu">· <i class="tour-key"></i> each stage's climbing</small></div>
    <div class="tour-jl">${['lider', 'puntos', 'montana', 'equipo'].map((j) => `<span>${jerseySvg(j)}${JERSEYS[j]}</span>`).join('')}</div>
    <small class="hub-mu">Win it: <b>${escapeHtml(reward)}</b> · +600 XP${def.grand ? ' · finish it: +400 XP and the finisher’s socks' : ''}</small>
    <div class="tour-act"><button type="button" class="primary" data-tour-start="${escapeHtml(def.id)}">Start tour</button>${mine ? `<button type="button" class="hbtn" data-tour-delete="${escapeHtml(def.id)}">Delete</button>` : ''}</div>
  </article>`;
}
function standingsHtml(t) {
  const list = standings(t, stTab), lead = list[0]?.value ?? 0;
  const fmt = (r, i) => (stTab === 'gc' || stTab === 'team' ? (i === 0 ? fmtT(r.value) : `+${fmtT(r.value - lead)}`) : `${r.value} pts`);
  const name = (r) => (stTab === 'team' ? (r.team === 0 ? `${myTeam().name} (yours)` : TEAM_KITS[r.team]?.name || `Team ${r.team + 1}`) : r.id === 'you' ? 'You' : r.name);   // ([1.3.2] your team's name)
  const me = list.findIndex((r) => (stTab === 'team' ? r.team === 0 : r.id === 'you'));
  const show = [...new Set([...list.keys()].slice(0, 10).concat(me >= 0 ? [me] : []))].sort((a, b) => a - b);
  return `<div class="seg tight tour-stabs">${[['gc', 'Overall'], ['points', 'Points'], ['kom', 'Mountains'], ['team', 'Team']].map(([k, l]) => `<button type="button" data-st="${k}" class="${k === stTab ? 'on' : ''}">${l}</button>`).join('')}</div>` +
    (list.length ? `<table class="tour-table"><tbody>${show.map((i) => `<tr class="${i === me ? 'me' : ''}"><td>${i + 1}</td><td>${escapeHtml(name(list[i]))}</td><td>${fmt(list[i], i)}</td></tr>`).join('')}</tbody></table>` : '<p class="hub-mu">After stage 1.</p>');
}
// ---------- [1.2.0] the Tours tab: rows of cards that flip open ----------
// (owner: "instead of a vertical scroll, a horizontal carousel and also shows progress along each race series … When
// clicking on a tour card, the card flips and expands showing the back and details/settings for the tour along with the
// start button") Rows — Côte des Brumes, More tours, Your tours (with "+ Create a tour") — that scroll sideways. A card's
// front: its picture, a bar per stage (ridden, next, to come), Under way / Won / Finished; its best result and how many
// times finished. Clicked, it flips while growing into a panel: the stages (picture, numbers, profile, your placing), the
// settings (difficulty, team plan, role, riders, kind — the field's locked once the tour begins: Start over to change it),
// the rewards and Start. The settings are kept per tour.
const prefsOf = (def) => {
  const p = load().prefs?.[def.id] || {}, s = raceSetup(), f = def.field || {};
  return { size: p.size ?? f.size ?? s.size, mode: p.mode ?? f.mode ?? s.mode, difficulty: p.difficulty ?? s.difficulty, plan: p.plan ?? s.plan, role: p.role ?? s.role };
};
function setPref(def, k, v) {
  const d = load(); d.prefs = d.prefs || {}; d.prefs[def.id] = { ...prefsOf(def), [k]: v };
  // (the tour under way: its team plan and role from the next stage; the field stays as it began)
  if (d.active?.id === def.id && (k === 'plan' || k === 'role')) d.active.setup = { ...d.active.setup, [k]: v };
  save(d);
}
/** Your record on a tour: times finished, the best overall place and its jerseys, the last run's stage placings. */
function recordOf(def) {
  const runs = (load().history || []).filter((h) => h.id === def.id);
  if (!runs.length) return null;
  const best = runs.reduce((a, b) => (b.gcPlace && (!a.gcPlace || b.gcPlace < a.gcPlace) ? b : a));
  return { times: runs.length, place: best.gcPlace, jerseys: [...new Set(runs.flatMap((r) => r.jerseys || []))].filter((j) => j !== 'equipo'), last: runs[runs.length - 1] };
}
const defById = (id) => TOUR_BY_ID[id] || myTours().find((x) => x.id === id);
function totals(def) {
  const infos = def.stages.map(stageInfo);
  return { infos, km: infos.reduce((a, x) => a + (x.km || 0), 0), climb: infos.reduce((a, x) => a + (x.climb || 0), 0) };
}
const nums = (km, climb) => `${fmtDist(km * 1000, 1)} ${distUnit()} · ${Math.round(fmtElev(climb)).toLocaleString()} ${elevUnit()}`;
function progressBars(def, t, rec) {
  const n = def.stages.length, at = t ? t.stage : -1, all = !t && !!rec;
  return `<div class="tc-dots" aria-label="Stages">${def.stages.map((_, i) => `<i class="${all || i < at ? 'd' : i === at ? 'n' : ''}"></i>`).join('')}<span>${t ? `Stage ${at + 1} of ${n}` : all ? 'All stages ridden' : `${n} stage${n === 1 ? '' : 's'}`}</span></div>`;
}
function standingLine(t) {
  const gc = standings(t, 'gc'), me = gc.findIndex((r) => r.id === 'you'), J = jerseys(t);
  const worn = ['lider', 'puntos', 'montana'].filter((j) => J[j] === 'you');
  const pos = !t.stage ? 'Not ridden yet' : me === 0 ? 'Leading the overall' : me > 0 ? `${ord(me + 1)} overall, ${fmtT(gc[me].value - gc[0].value)} down` : '';
  return `${pos}${worn.length ? ` · wearing ${worn.map((j) => `${jerseySvg(j)} ${JERSEYS[j]}`).join(', ')}` : ''}`;
}
function cardFront(def) {
  const t = activeTour()?.id === def.id ? activeTour() : null, rec = recordOf(def), { km, climb } = totals(def), img = tourImage(def);
  const badge = t ? '<span class="tc-badge live">Under way</span>' : rec?.place === 1 ? '<span class="tc-badge won">Won</span>' : rec ? `<span class="tc-badge done">Finished ${ord(rec.place)}</span>` : '';
  const res = t ? standingLine(t) : rec ? `Best: ${rec.place === 1 ? 'won overall' : `${ord(rec.place)} overall`}${rec.jerseys.length ? ` · ${rec.jerseys.map((j) => `${jerseySvg(j)} ${JERSEYS[j]}`).join(', ')}` : ''} · finished ${rec.times}×` : '<span class="sr-only">Not started</span>';   // ([1.6.2] the empty stage bars say it)
  return `<div class="tc-pic">${img ? `<img src="${escapeHtml(img)}" alt="" loading="lazy" decoding="async">` : ''}${badge}${def.grand ? '<span class="tc-kick">Grand tour</span>' : ''}</div>
    <div class="tc-body"><b>${escapeHtml(def.name)}</b><small>${escapeHtml(def.where || 'Your tour')} · ${nums(km, climb)}</small>${progressBars(def, t, rec)}<div class="tc-res">${res}</div></div>`;
}
const segH = (k, list, on, locked) => `<div class="seg tight" data-tp="${k}" role="group">${list.map(([v, l]) => `<button type="button" data-v="${v}" class="${v === on ? 'on' : ''}" ${locked ? 'disabled' : ''}>${l}</button>`).join('')}</div>`;
function cardBack(def) {
  const t = activeTour()?.id === def.id ? activeTour() : null, rec = recordOf(def), { infos, km, climb } = totals(def), img = tourImage(def), p = prefsOf(def);
  const locked = !!t, other = activeTour() && !t ? activeTour() : null, mine = !TOUR_BY_ID[def.id];
  const place = (i) => (t ? t.results[i]?.userPlace : rec?.last?.stages?.[i]);
  const reward = mine ? 'Tour winner jersey' : (KIT_ITEMS.find((it) => it.slot === 'jersey' && it.unlock.some((r) => r.type === 'tour' && r.kind === 'win' && r.tour === def.id))?.name || def.name) + ' jersey';
  const stages = infos.map((x, i) => {
    const done = t ? i < t.stage : !!rec, next = t && i === t.stage, pl = place(i);
    return `<li class="${done ? 'd' : ''}${next ? ' n' : ''}"><span class="no">${done ? '✓' : i + 1}</span>${stageImage(def.stages[i]) ? `<img src="${escapeHtml(stageImage(def.stages[i]))}" alt="" loading="lazy">` : '<span class="ph"></span>'}
      <span class="sn"><b>${escapeHtml(x.name)}</b><small>${x.sub ? `${escapeHtml(x.sub)} · ` : ''}${x.km != null ? nums(x.km, x.climb || 0) : ''}</small></span>
      <span class="sp"><svg viewBox="0 0 400 60" preserveAspectRatio="none" data-prof="${i}" aria-hidden="true"></svg><small>${next ? 'Next' : pl ? (t ? ord(pl) : `last: ${ord(pl)}`) : ''}</small></span></li>`;
  }).join('');
  const status = t ? standingLine(t) : rec ? `Your best: ${rec.place === 1 ? 'won' : ord(rec.place)} overall · finished ${rec.times}×` : 'Not ridden yet';
  const go = t ? `Ride stage ${t.stage + 1}` : rec ? 'Ride it again' : 'Start stage 1';
  return `<div class="tb-head">${img ? `<img src="${escapeHtml(img)}" alt="">` : ''}<div class="tb-t"><b>${escapeHtml(def.name)}</b><small>${escapeHtml(def.where || 'Your tour')} · ${def.stages.length} stage${def.stages.length === 1 ? '' : 's'} · ${nums(km, climb)}</small></div>
      <button type="button" class="tb-close" data-tf-close aria-label="Close">×</button></div>
    <div class="tb-body"><div><h4>Stages</h4><ol class="tb-st">${stages}</ol><p class="tb-status">${status}</p>
      ${t && t.stage ? `<details class="tb-stand"><summary>Standings</summary>${standingsHtml(t)}</details>` : ''}</div>
      <div class="tb-set"><div><span class="lab">Difficulty</span>${segH('difficulty', [['easy', 'Easy'], ['medium', 'Medium'], ['hard', 'Hard']], p.difficulty, locked)}</div>
        <div><span class="lab">Team plan</span>${segH('plan', [['protect', 'Protect'], ['sprint', 'Sprint'], ['breakaway', 'Breakaway'], ['climber', 'Climber']], p.plan, false)}</div>
        <div><span class="lab">Your role</span>${segH('role', [['leader', 'Leader'], ['domestique', 'Domestique']], p.role, false)}</div>
        <div><label class="lab" for="tpSize">Riders: <b id="tpSizeOut">${t ? t.setup.size : p.size}</b>${def.field?.size ? ` (the tour's own: ${def.field.size})` : ''}</label><input type="range" id="tpSize" min="5" max="40" step="1" value="${t ? t.setup.size : p.size}" ${locked ? 'disabled' : ''}></div>
        <div><span class="lab">Kind</span>${segH('mode', [['teams', 'Teams'], ['ffa', 'Free-for-all']], t ? t.setup.mode : p.mode, locked)}</div>
        ${locked ? '<p class="tb-lock">The field is set for this tour. <button type="button" class="link" data-tf-restart>Start over</button> to change it.</p>' : ''}
        <div class="tb-prize"><b>Win it: ${escapeHtml(reward)}</b><span>+600 XP${def.grand ? ' · finish it: +400 XP and the finisher’s socks' : ''}</span><span class="tour-jl">${['lider', 'puntos', 'montana', 'equipo'].map((j) => `<span>${jerseySvg(j)}${JERSEYS[j]}</span>`).join('')}</span></div></div></div>
    <div class="tb-foot"><small>${t ? 'Team plan and role apply from the next stage' : other ? `${escapeHtml(other.name)} is under way: starting this one abandons it` : 'One stage per sitting · your progress is saved'}</small>
      ${mine && !t ? '<button type="button" class="hbtn" data-tf-delete>Delete</button>' : ''}${t ? '<button type="button" class="hbtn" data-tf-abandon>Abandon tour</button>' : ''}
      <button type="button" class="primary" data-tf-go ${trainer.connected ? '' : 'data-pair'}>${trainer.connected ? go : PAIR_LABEL}</button></div>`;
}
function renderTours() {
  const box = $('rvTours');
  if (!box) return;
  const row = (title, defs, extra = '') => `<section class="tc-region"><div class="tc-rh"><h3>${escapeHtml(title)}</h3><small>${defs.length} tour${defs.length === 1 ? '' : 's'}</small>
      <div class="tc-arr"><button type="button" data-dir="-1" aria-label="Back">‹</button><button type="button" data-dir="1" aria-label="More">›</button></div></div>
    <div class="tc-row" tabindex="0">${extra}${defs.map((d) => `<button type="button" class="tc-card${d.grand ? ' grand' : ''}" data-tour="${escapeHtml(d.id)}">${cardFront(d)}</button>`).join('')}</div></section>`;
  const brumes = TOURS.filter((d) => d.region === 'Côte des Brumes'), more = TOURS.filter((d) => d.region !== 'Côte des Brumes');
  // ([globe, 16 Dec] the countries' first, then the home island's; a continent or region looked at on the globe: its own only)
  const at = tourView(), here = at && at.regions.flatMap((k) => TOURS.filter((d) => regionOfTour(d) === k));
  box.innerHTML = here ? row(at.name, here) + '<p class="gl-all"><button type="button" class="hbtn" data-globe-all>Show every region</button></p>'
    : row('Around the world', more) + row('Côte des Brumes · home island', brumes)
    + row('Your tours', myTours(), '<button type="button" class="tc-card tc-new" data-tf-create><span>+</span><b>Create a tour</b><small>1–4 stages on any routes</small></button>');
  wireRows(box);   // (js/app/route-carousels.js: the Routes rows' too)
  syncGlobe();
}
document.addEventListener('bf:tour-region', renderTours);
document.addEventListener('bf:synced', renderTours);
addEventListener('resize', () => { for (const sec of document.querySelectorAll('.tc-region')) sec.querySelector('.tc-row')?.dispatchEvent(new Event('scroll')); if (flip) place(flip.el, target()); });
if ($('rvTours')) bindRows($('rvTours'));
$('rvTours')?.addEventListener('click', (e) => {
  if (e.target.closest('[data-tf-create]')) { showTab('build'); return; }
  const c = e.target.closest('.tc-card[data-tour]');
  if (c) openTour(c);
});

// the flip: the card's rectangle grows into a centred panel while it turns over; closing reverses it
let flip = null;
const reduce = () => typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches;
function target() { const w = Math.min(1000, innerWidth - 32), h = Math.min(680, innerHeight - 40); return { left: (innerWidth - w) / 2, top: (innerHeight - h) / 2, width: w, height: h }; }
const place = (el, r) => Object.assign(el.style, { left: `${r.left}px`, top: `${r.top}px`, width: `${r.width}px`, height: `${r.height}px` });
function openTour(card) {
  if (flip) return;
  const def = defById(card.dataset.tour);
  if (!def) return;
  const scrim = document.createElement('div'), el = document.createElement('div');
  scrim.className = 'tf-scrim';
  el.className = 'tf'; el.setAttribute('role', 'dialog'); el.setAttribute('aria-modal', 'true'); el.setAttribute('aria-label', def.name); el.dataset.tour = def.id;
  el.innerHTML = `<div class="tf-in"><div class="tf-face tf-front">${cardFront(def)}</div><div class="tf-face tf-back">${cardBack(def)}</div></div>`;
  place(el, card.getBoundingClientRect());
  document.body.append(scrim, el);
  card.style.visibility = 'hidden';
  flip = { el, scrim, card, def };
  const go = () => { place(el, target()); el.classList.add('open'); scrim.classList.add('on'); };
  if (reduce()) { el.classList.add('instant'); go(); } else requestAnimationFrame(() => requestAnimationFrame(go));
  bindBack(el, def);
  setTimeout(() => el.querySelector('[data-tf-close]')?.focus(), reduce() ? 0 : 560);
}
function closeTour({ now = false } = {}) {
  if (!flip) return;
  const { el, scrim, card, def } = flip; flip = null;
  const done = () => { el.remove(); scrim.remove(); card.style.visibility = ''; if (card.isConnected) card.focus({ preventScroll: true }); if (TOUR_BY_ID[def.id]) showTour(def); };   // ([globe] closed: the tour's line on the globe)
  if (now || reduce() || !card.isConnected) { done(); return; }
  place(el, card.getBoundingClientRect()); el.classList.remove('open'); scrim.classList.remove('on');
  setTimeout(done, 560);
}
/** The back drawn again (a setting changed), the panel kept open. */
function redrawBack() {
  if (!flip) return;
  flip.el.querySelector('.tf-back').innerHTML = cardBack(flip.def);
  flip.el.querySelector('.tf-front').innerHTML = cardFront(flip.def);
  drawBackProfiles(flip.el, flip.def);
}
function drawBackProfiles(el, def) {
  def.stages.forEach((st, i) => { const svg = el.querySelector(`svg[data-prof="${i}"]`); if (svg) drawStageProfile(st, stageInfo(st), svg); });
}
function bindBack(el, def) {
  drawBackProfiles(el, def);
  el.addEventListener('click', (e) => {
    if (e.target.closest('[data-tf-close]')) { closeTour(); return; }
    const st = e.target.closest('[data-st]');
    if (st) { stTab = st.dataset.st; redrawBack(); el.querySelector('.tb-stand')?.setAttribute('open', ''); return; }
    const b = e.target.closest('[data-tp] button[data-v]');
    if (b && !b.disabled) { setPref(def, b.parentElement.dataset.tp, b.dataset.v); redrawBack(); renderContinue(); return; }
    if (e.target.closest('[data-tf-go]')) {
      const t = activeTour();
      closeTour({ now: true });
      if (t?.id === def.id) rideNextStage(); else startTour(def.id);
      return;
    }
    if (e.target.closest('[data-tf-restart]')) {
      if (!confirm(`Start ${def.name} over? Its progress so far is dropped; the field takes your settings.`)) return;
      const d = load(); d.active = null; save(d);
      redrawBack(); renderAll();
      return;
    }
    if (e.target.closest('[data-tf-abandon]')) {
      if (!confirm(`Abandon ${def.name}? Its progress is lost.`)) return;
      const d = load(); d.active = null; save(d); closeTour({ now: true }); renderAll(); return;
    }
    if (e.target.closest('[data-tf-delete]')) {
      if (!confirm('Delete this tour?')) return;
      const d = load(); d.mine = (d.mine || []).filter((x) => x.id !== def.id); save(d); closeTour({ now: true }); renderTours();
    }
  });
  el.addEventListener('input', (e) => { if (e.target.id === 'tpSize') el.querySelector('#tpSizeOut').textContent = e.target.value; });
  el.addEventListener('change', (e) => { if (e.target.id === 'tpSize') { setPref(def, 'size', Number(e.target.value)); redrawBack(); } });
}
document.addEventListener('click', (e) => { if (flip && e.target === flip.scrim) closeTour(); });
document.addEventListener('keydown', (e) => { if (flip && e.key === 'Escape') { e.preventDefault(); closeTour(); } });
onView((v) => { if (v !== 'races') closeTour({ now: true }); });

/** Start a tour (prebuilt id or one of yours) with its settings: asked first if another is under way; then its first stage. */
export function startTour(id) {
  const def = defById(id);
  if (!def) return;
  const cur = activeTour();
  if (cur && cur.id !== id && !confirm(`${cur.name} is under way (stage ${cur.stage + 1} of ${cur.stages.length}). Abandon it and start ${def.name}?`)) return;
  const p = prefsOf(def);
  const tour = newTour(def, { ...p, ftp: settings.ftp, seed: (Date.now() / 1000) | 0 });
  const d = load(); d.active = tour; save(d);
  renderAll();
  rideNextStage();
}

// ---------- Create a tour ----------
// ([1.1.0] the stages as route rows, picked from the shared route browser: js/app/route-browser.js)
let draft = { name: 'My tour', stages: [] }, adding = false;
/** [1.6.1] A new stage: the whole route (the velodrome: 10 laps). */
const newStage = (id) => (raceRoutes().find((r) => r.id === id)?.item?.velodrome ? { item: id, laps: 10, part: { kind: 'whole' } } : { item: id, ...(raceRoutes().find((r) => r.id === id)?.item?.raceLaps > 1 ? { laps: raceRoutes().find((r) => r.id === id).item.raceLaps } : {}), part: { kind: 'whole' } });   // ([spain] Madrid: its race's laps)
const bf = newFilters();
function renderBuild({ keepFocus = false } = {}) {
  const box = $('rvBuild');
  if (!box) return;
  const routes = raceRoutes();
  // ([1.6.1] a stage: { item, part, startM, lengthM, laps … } — js/app/tour-stage-parts.js)
  draft.stages = draft.stages.filter((st) => st && routes.some((r) => r.id === st.item));
  const picked = draft.stages.map((st) => routes.find((r) => r.id === st.item));
  const infos = draft.stages.map(stageInfo);
  const km = infos.reduce((a, x) => a + (x.km || 0), 0), climb = infos.reduce((a, x) => a + (x.climb || 0), 0), top = Math.max(1, ...infos.map((x) => x.climb || 0));
  const full = picked.length >= MAX_STAGES, open = (adding || !picked.length) && !full;
  if (keepFocus && open) { renderPicker(routes); return; }
  box.innerHTML = `<div class="rv-two"><section class="hub-card rv-field">
      <div><label class="lab" for="tbName">Tour name</label><input type="text" id="tbName" value="${escapeHtml(draft.name)}" maxlength="40"></div>
      <div><span class="lab">Stages · ${picked.length} of ${MAX_STAGES}, ridden in this order, one per sitting</span>
        <ol class="tb-stages">${picked.map((r, i) => rowHtml(partFact(r, draft.stages[i], infos[i]), { tag: 'li', liCls: 'tb-stage', cls: 'tb-row', laps: draft.stages[i].laps || 1, extra: `<span class="tn">${i + 1}</span><button type="button" class="hbtn tb-x" data-tb-clear="${i}" aria-label="Remove stage ${i + 1}">×</button>${partEditorHtml(draft.stages[i], i, r)}` })).join('')}</ol>
        ${full ? '' : open ? '' : '<button type="button" class="hbtn tb-add" id="tbAdd">+ Add a stage</button>'}</div>
      ${open ? `<div class="tb-pick"><div class="tb-pick-h"><b>Add stage ${picked.length + 1}</b>${picked.length ? '<button type="button" class="link" id="tbAddClose">Done adding</button>' : ''}</div><div class="rb-wrap" id="tbFilter"></div><ul class="rv-routes tb-list" id="tbList"></ul></div>` : ''}
      ${picked.length ? `<div${picked.length < 2 ? ' hidden' : ''}><span class="lab">Climbing by stage</span><div class="tb-prof">${infos.map((x, i) => `<div><i style="height:${Math.max(8, Math.round(((x.climb || 0) / top) * 54))}px"></i>Stage ${i + 1}</div>`).join('')}</div></div>
      <div class="tour-tot">${picked.length} stage${picked.length === 1 ? '' : 's'} · total <b>${fmtDist(km * 1000, 1)} ${distUnit()}</b> · climbing <b>${Math.round(fmtElev(climb)).toLocaleString()} ${elevUnit()}</b></div>` : ''}
    </section>
    <section class="hub-card rv-field" id="tbField"></section></div>`;
  if (open) renderPicker(routes);
  drawRowTraces(box);
  fillPartEditors(box, draft.stages, picked, () => renderTotals());
  $('tbField').innerHTML = fieldHtml({ xpLine: false }) + `<div class="rv-xp"><span>Win the tour</span><b>+600 XP · Tour winner jersey</b></div>
    <div class="tour-jl">${['lider', 'puntos', 'montana', 'equipo'].map((j) => `<span>${jerseySvg(j)}${JERSEYS[j]}</span>`).join('')}</div>
    <div class="tour-act"><button type="button" class="primary" id="tbStart" ${!picked.length ? 'disabled' : trainer.connected ? '' : 'data-pair'}>${!picked.length ? 'Add a stage to start' : trainer.connected ? 'Start stage 1' : PAIR_LABEL}</button><button type="button" class="hbtn" id="tbSave" ${picked.length ? '' : 'disabled'}>Save tour</button></div>`;
}
/** [1.6.1] A stage's row shows its part's numbers (per lap: rowHtml multiplies by the laps). */
const partFact = (r, st, info) => { const n = st.laps > 1 ? st.laps : 1; return st.lengthM > 0 ? { ...r, km: (info.km ?? 0) / n, climb: (info.climb ?? 0) / n } : r; };
/** [1.6.1] A part moved: the stage rows' numbers and the totals, without redrawing the editors. */
function renderTotals() {
  const box = $('rvBuild'), infos = draft.stages.map(stageInfo);
  if (!box) return;
  const km = infos.reduce((a, x) => a + (x.km || 0), 0), climb = infos.reduce((a, x) => a + (x.climb || 0), 0), top = Math.max(1, ...infos.map((x) => x.climb || 0));
  const tot = box.querySelector('.tour-tot');
  if (tot) tot.innerHTML = `${infos.length} stage${infos.length === 1 ? '' : 's'} · total <b>${fmtDist(km * 1000, 1)} ${distUnit()}</b> · climbing <b>${Math.round(fmtElev(climb)).toLocaleString()} ${elevUnit()}</b>`;
  box.querySelectorAll('.tb-prof > div > i').forEach((el, i) => { el.style.height = `${Math.max(8, Math.round(((infos[i]?.climb || 0) / top) * 54))}px`; });
  box.querySelectorAll('.tb-stage').forEach((li, i) => { const n = li.querySelector('.rb-num > span'); if (n && infos[i]) n.textContent = `${fmtDist((infos[i].km || 0) * 1000, 1)} ${distUnit()} · ${Math.round(fmtElev(infos[i].climb || 0)).toLocaleString()} ${elevUnit()}`; });
}
function renderPicker(routes) {
  const f = $('tbFilter'), l = $('tbList');
  if (!f || !l) return;
  if (!f.firstChild) f.innerHTML = filterBarHtml(bf, { search: true, sortDefault: 'By place' });
  const shown = applyFilters(routes, bf);
  l.innerHTML = shown.map((r) => rowHtml(r, { attrs: 'data-tb-add' })).join('') || '<li class="rb-none">No route matches.</li>';
  drawRowTraces(l);
}
function draftDef() {
  const stages = draft.stages.filter(Boolean).map((st) => ({ ...st, part: st.part ? { ...st.part } : { kind: 'whole' }, name: raceRoutes().find((r) => r.id === st.item)?.name || st.item }));
  return { id: `mine-${Date.now().toString(36)}`, name: (draft.name || 'My tour').trim().slice(0, 40) || 'My tour', where: 'Your tour', stages };
}
bindFilterBar($('rvBuild'), bf, (o) => { if ($('tbFilter')) { if (!o?.keepFocus) $('tbFilter').innerHTML = ''; renderPicker(raceRoutes()); } });
$('rvBuild')?.addEventListener('input', (e) => { if (e.target.id === 'tbName') draft.name = e.target.value; });
// [1.6.1] a stage's part (its kind) and the velodrome's laps
$('rvBuild')?.addEventListener('change', (e) => {
  const k = e.target.closest('[data-tb-kind]');
  if (k) {
    const st = draft.stages[+k.dataset.tbKind];
    if (st) { if (k.value === 'whole') setPart(st, null, 'whole'); else st.part = { kind: k.value }; renderBuild(); }
    return;
  }
  const l = e.target.closest('[data-tb-laps]');
  if (l) { const st = draft.stages[+l.dataset.tbLaps]; if (st) { st.laps = Math.max(1, Math.min(LAPS_MAX, Math.round(Number(l.value) || 1))); renderBuild(); } }
});
$('rvBuild')?.addEventListener('click', (e) => {
  const c = e.target.closest('[data-tb-clear]');
  if (c) { draft.stages.splice(+c.dataset.tbClear, 1); renderBuild(); return; }
  const add = e.target.closest('[data-tb-add][data-id]');
  if (add) { if (draft.stages.length < MAX_STAGES) draft.stages.push(newStage(add.dataset.id)); adding = draft.stages.length < MAX_STAGES && adding; renderBuild(); return; }
  if (e.target.closest('#tbAdd')) { adding = true; renderBuild(); return; }
  if (e.target.closest('#tbAddClose')) { adding = false; renderBuild(); return; }
  if (e.target.closest('#tbSave')) { const def = draftDef(); const d = load(); d.mine = [...(d.mine || []), def].slice(-20); save(d); toast(`${def.name} saved under Tours`); showTab('tours'); return; }
  if (e.target.closest('#tbStart')) { const def = draftDef(); const d = load(); d.mine = [...(d.mine || []), def].slice(-20); save(d); startTour(def.id); }
});
bindField($('rvBuild'), () => renderBuild());

function renderAll() { renderContinue(); if ($('setup').dataset.view === 'races') { renderTours(); renderBuild(); } }
onRaceTab((t) => { if (t === 'tours') renderTours(); if (t === 'build') renderBuild(); renderContinue(); });
onView((v) => { if (v === 'home' || v === 'races') renderContinue(); });
let devOn = null;
document.addEventListener('bf:devices', () => { if (trainer.connected === devOn) return; devOn = trainer.connected; renderAll(); });
renderContinue();
export { renderAll as renderTours };
