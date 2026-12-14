// Tours in the app ([home, 14 Dec 2026], PR B; owner: "select from the existing tours … or create their own tour (1-4
// stages)", "One stage per sitting"). The rules: js/race/stage-race.js; the prebuilt tours: js/race/tours.js.
//   Tours tab        the prebuilt tours and your own; the one in progress with its standings (overall, points, mountains, team)
//   Create a tour    a name, 1–4 stages from the routes a race can run on, the field; Save, or Start stage 1
//   Continue bars    on the home screen and in Races: the next stage, or Abandon (asked first)
// A tour's progress is kept per rider on this device (localStorage), one stage per sitting: each stage is a race
// (js/app/race-ui.js setStageContext) on the same seeded field, scored when its results show; the last stage's ride carries
// the tour's XP (js/app/xp-ui.js noteTour).
// (Part of the app: js/app.js imports every module in js/app/.)
import { TOURS, TOUR_BY_ID, MAX_STAGES, REGIONS } from '../race/tours.js';
import { PLACE_HEROES } from './place-hero.js';   // [brumes tours] a tour card's picture
import { KIT_ITEMS } from '../kit/catalog.js';   // [brumes tours] the winner's jersey's name
import { newTour, scoreStage, standings, jerseys, gcGaps, JERSEYS } from '../race/stage-race.js';
import { $, toast, log, settings, profiles, trainer, fmtDist, distUnit, fmtElev, elevUnit, escapeHtml } from './core.js';
import { raceSetup, setStageContext } from './race-ui.js';
import { raceRoutes, startRaceOn, fieldHtml, bindField, onRaceTab, showTab } from './races-view.js';
import { newFilters, filterBarHtml, bindFilterBar, applyFilters, rowHtml, drawRowTraces } from './route-browser.js';   // [1.1.0] the tour builder's routes
import { noteTour } from './xp-ui.js';
import { onView, setView } from './home.js';
import { routeAt, wrapDist } from '../gpx.js';   // [1.0.2] the stage's profile on "Today's ride"
import { loadRouteItem } from './route-loading.js';

// ---------- storage (per rider, this device) ----------
const key = () => `bikefree.tours.v1.${profiles.active?.id || 'local'}`;
function load() { try { return JSON.parse(localStorage.getItem(key())) || {}; } catch { return {}; } }
function save(d) { try { localStorage.setItem(key(), JSON.stringify(d)); } catch (err) { log('app', `Tours: ${err?.message || err}`, 'error'); } }
export const activeTour = () => load().active || null;
const myTours = () => load().mine || [];

// ---------- helpers ----------
const fmtT = (s) => { const a = Math.max(0, Math.round(s)), h = Math.floor(a / 3600), m = Math.floor((a % 3600) / 60), x = a % 60; return h ? `${h}:${String(m).padStart(2, '0')}:${String(x).padStart(2, '0')}` : `${m}:${String(x).padStart(2, '0')}`; };
const ord = (n) => { const t = n % 100, u = n % 10; return `${n}${t >= 11 && t <= 13 ? 'th' : u === 1 ? 'st' : u === 2 ? 'nd' : u === 3 ? 'rd' : 'th'}`; };
function stageInfo(st) {
  const r = raceRoutes().find((x) => x.id === st.item);
  const n = st.laps > 1 ? st.laps : 1;   // ([1.0.2] a short circuit's laps: its distance and climbing that many times)
  const km = st.km ?? (r?.km != null ? r.km * n : null), climb = st.climbM ?? (r?.climb != null ? r.climb * n : null);
  return { name: `${st.name || r?.name || st.item}${n > 1 ? ` · ${n} laps` : ''}`, sub: st.sub || r?.where || '', km, climb, ok: !!r };
}
// [brumes tours, 14 Dec] (owner: "tour cards should have an image from one of the route cards") a stage's route picture:
// a Côte des Brumes route's own, a scenic route's, a CNY / SKAN route's map picture
function stageImage(st) {
  const id = String(st?.item || '');
  let m = /^builtin-graph-(lv-[\w-]+)$/.exec(id);
  if (m) return `routes/places/longvalley/${m[1]}.webp`;
  m = /^builtin-park-(\w+)$/.exec(id);
  if (m && PLACE_HEROES.includes(m[1])) return `routes/places/${m[1]}.webp`;
  m = /^builtin-graph-(cny|skan|pgh|nyc|outwest)-/.exec(id);
  return m && PLACE_HEROES.includes(m[1]) ? `routes/places/${m[1]}.webp` : null;
}
const tourImage = (def) => def.image || def.stages.map(stageImage).find(Boolean) || null;
const jerseySvg = (j) => `<em class="rc-j rc-${j}"></em>`;

// ---------- the continue bars ----------
function renderContinue() {
  const t = activeTour();
  for (const id of ['hubCont', 'rvCont']) {
    const el = $(id);
    if (!el) continue;
    if (!t) { el.hidden = true; el.innerHTML = ''; continue; }
    const st = t.stages[t.stage], info = stageInfo(st), J = jerseys(t), gc = standings(t, 'gc'), me = gc.findIndex((r) => r.id === 'you');
    const gap = me > 0 ? ` · ${ord(me + 1)} overall, ${fmtT(gc[me].value - gc[0].value)} down` : me === 0 && t.stage > 0 ? ' · you lead the overall' : '';
    const worn = Object.entries(J).filter(([j, v]) => v === 'you' && j !== 'equipo').map(([j]) => JERSEYS[j]);
    // [1.0.2] (owner: "If you have an active tour, it should be on the main page to resume on your next ride") the home
    // screen's "Today's ride": the stage's picture, its profile, where you stand, and one click to ride it
    if (id === 'hubCont') {
      const img = stageImage(st) || tourImage(TOUR_BY_ID[t.id] || t);
      el.classList.add('hub-today');
      el.innerHTML = `${img ? `<img class="td-img" src="${escapeHtml(img)}" alt="">` : ''}<div class="td-body">
        <small class="td-k">Today's ride · ${escapeHtml(t.name)}</small>
        <b class="td-t">Stage ${t.stage + 1} of ${t.stages.length} · ${escapeHtml(info.name)}</b>
        <small class="td-s">${info.km != null ? `${fmtDist(info.km * 1000, 1)} ${distUnit()}` : ''}${info.climb != null ? ` · ${fmtElev(info.climb)} ${elevUnit()} climbing` : ''}${gap}${worn.length ? ` · you wear ${worn.join(', ')}` : ''}</small>
        <svg class="td-prof" id="tdProf" viewBox="0 0 400 60" preserveAspectRatio="none" aria-hidden="true"></svg>
        <div class="td-acts"><button type="button" class="primary" data-tour-go ${trainer.connected ? '' : 'disabled'}>${trainer.connected ? `Ride stage ${t.stage + 1}` : 'Connect the trainer to ride'}</button>
          <span class="hc-j">${Object.entries(J).filter(([j, v]) => v === 'you' && j !== 'equipo').map(([j]) => jerseySvg(j)).join('')}</span>
          <button type="button" class="link" data-tour-view>Standings</button></div></div>`;
      el.hidden = false;
      drawStageProfile(st, info);
      continue;
    }
    el.innerHTML = `<span class="hc-j">${Object.entries(J).filter(([j, v]) => v === 'you' && j !== 'equipo').map(([j]) => jerseySvg(j)).join('') || jerseySvg('lider')}</span>` +
      `<div class="hc-t"><b>${t.stage === 0 ? 'Start' : 'Continue'} ${escapeHtml(t.name)} · Stage ${t.stage + 1} of ${t.stages.length}</b>` +
      `<small>${escapeHtml(info.name)}${info.km != null ? ` · ${fmtDist(info.km * 1000, 1)} ${distUnit()}` : ''}${gap}${worn.length ? ` · you wear ${worn.join(', ')}` : ''}</small></div>` +
      `<button type="button" class="primary" data-tour-go ${trainer.connected ? '' : 'disabled'}>${trainer.connected ? `Ride stage ${t.stage + 1}` : 'Connect the trainer'}</button>` +
      (id === 'rvCont' ? '<button type="button" class="hbtn" data-tour-abandon>Abandon tour</button>' : '');
    el.hidden = false;
  }
}
/** [1.0.2] "Today's ride": the stage's climbing profile (its route loaded; the profile kept for the next time). */
const profCache = new Map();
async function drawStageProfile(st, info) {
  const key = `${st.item}@${st.startM || 0}x${st.laps || 1}`;
  let pts = profCache.get(key);
  if (!pts) {
    const item = raceRoutes().find((r) => r.id === st.item)?.item;
    if (!item) return;
    try {
      const r = await loadRouteItem(item), len = (info.km || (r.lapM || r.total) / 1000) * 1000, startM = st.startM || 0;
      const ele = Array.from({ length: 81 }, (_, i) => routeAt(r, wrapDist(r, startM + (len * i) / 80)).ele);
      const lo = Math.min(...ele), hi = Math.max(lo + 30, ...ele);
      pts = ele.map((e, i) => `${(i * 5).toFixed(1)},${(56 - ((e - lo) / (hi - lo)) * 50).toFixed(1)}`);
      profCache.set(key, pts);
    } catch { return; }
  }
  const svg = $('tdProf');
  if (svg) svg.innerHTML = `<path d="M0,60 L${pts.join(' L')} L400,60 Z" class="td-fill"/><path d="M${pts.join(' L')}" class="td-line"/>`;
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
  if (!(await startRaceOn(st.item, { startM: st.startM || 0, laps: st.laps || 1 }))) setStageContext(null);
}

/** A stage's results into the tour (once, when they show); the tour's end into the ride's XP. */
function stageDone(tourId, stage, race) {
  const d = load(), t = d.active;
  if (!t || t.id !== tourId || t.stage !== stage) return;
  const res = race.result();
  const rows = res.rows.map((r) => ({ id: r.id, name: r.isUser ? (profiles.active?.name?.trim() || 'You') : r.name, team: r.team, isUser: r.isUser, finishT: r.time }));
  const sum = scoreStage(t, { rows, checkpoints: race.checkpoints.map((c) => ({ kind: c.kind, cat: c.cat, double: c.double, order: c.order })), fatigue: race.fatigue(), formK: race.formK });
  lastStage = { tour: JSON.parse(JSON.stringify(t)), sum };
  if (t.done) {
    const gc = standings(t, 'gc'), J = jerseys(t), place = gc.findIndex((r) => r.id === 'you') + 1;
    const kept = Object.entries(J).filter(([j, v]) => (j === 'equipo' ? v === 0 && t.setup.mode === 'teams' : v === 'you')).map(([j]) => ({ id: j, name: JERSEYS[j] }));
    const stageWins = t.stageWins.you || 0;
    noteTour({ id: TOUR_BY_ID[t.id] ? t.id : 'custom', ...(TOUR_BY_ID[t.id]?.grand ? { grand: true } : {}), name: t.name, gcPlace: place, jerseys: kept, teamWin: J.equipo === 0 && t.setup.mode === 'teams', custom: !TOUR_BY_ID[t.id], stageWins });
    d.history = [...(d.history || []), { id: t.id, name: t.name, at: Date.now(), gcPlace: place, jerseys: kept.map((j) => j.id), stageWins }].slice(-50);
    d.active = null;
    toast(place === 1 ? `You win ${t.name}!` : `${t.name} finished: ${ord(place)} overall`);
  } else {
    d.active = t;
    toast(`Stage ${stage + 1}: ${sum.userPlace ? ord(sum.userPlace) : 'done'} · stage ${t.stage + 1} next`);
  }
  save(d);
  log('app', `Tour ${t.name}: stage ${stage + 1} scored (winner ${sum.winnerName})`, 'ok');
  setStageContext(null);
  renderAll();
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
  const name = (r) => (stTab === 'team' ? `Team ${r.team + 1}${r.team === 0 ? ' (yours)' : ''}` : r.id === 'you' ? 'You' : r.name);
  const me = list.findIndex((r) => (stTab === 'team' ? r.team === 0 : r.id === 'you'));
  const show = [...new Set([...list.keys()].slice(0, 10).concat(me >= 0 ? [me] : []))].sort((a, b) => a - b);
  return `<div class="seg tight tour-stabs">${[['gc', 'Overall'], ['points', 'Points'], ['kom', 'Mountains'], ['team', 'Team']].map(([k, l]) => `<button type="button" data-st="${k}" class="${k === stTab ? 'on' : ''}">${l}</button>`).join('')}</div>` +
    (list.length ? `<table class="tour-table"><tbody>${show.map((i) => `<tr class="${i === me ? 'me' : ''}"><td>${i + 1}</td><td>${escapeHtml(name(list[i]))}</td><td>${fmt(list[i], i)}</td></tr>`).join('')}</tbody></table>` : '<p class="hub-mu">After stage 1.</p>');
}
function renderTours() {
  const box = $('rvTours');
  if (!box) return;
  const t = activeTour();
  // ([1.1.0] owner: the tours' field settings were at the very bottom, far from Start: a compact bar at the top — a prebuilt
  //  tour sets its own field size and kind; difficulty, team plan and role are yours)
  const r = raceSetup(), seg = (name, list, on) => `<div class="seg tight" data-set="${name}" role="group">${list.map(([v, l]) => `<button type="button" data-v="${v}" class="${v === on ? 'on' : ''}">${l}</button>`).join('')}</div>`;
  const bar = `<section class="hub-card tour-set"><span class="lab">Difficulty</span>${seg('difficulty', [['easy', 'Easy'], ['medium', 'Medium'], ['hard', 'Hard']], r.difficulty)}
    <span class="lab">Team plan</span>${seg('plan', [['protect', 'Protect'], ['sprint', 'Sprint'], ['breakaway', 'Breakaway'], ['climber', 'Climber']], r.plan)}
    <span class="lab">Your role</span>${seg('role', [['leader', 'Leader'], ['domestique', 'Domestique']], r.role)}</section>`;
  box.innerHTML = bar + (t ? `<section class="hub-card tour-now"><h3>${escapeHtml(t.name)} · standings after ${t.stage} of ${t.stages.length} stages</h3>${standingsHtml(t)}</section>` : '') +
    // ([brumes tours] grouped by region, then yours)
    REGIONS.map((g) => { const list = TOURS.filter((d) => d.region === g); return list.length ? `<h3 class="tour-group">${escapeHtml(g)}</h3><div class="tours">${list.map((d) => tourCard(d)).join('')}</div>` : ''; }).join('') +
    (myTours().length ? `<h3 class="tour-group">Your tours</h3><div class="tours">${myTours().map((d) => tourCard(d, { mine: true })).join('')}</div>` : '');
}
$('rvTours')?.addEventListener('click', (e) => {
  const st = e.target.closest('[data-st]');
  if (st) { stTab = st.dataset.st; renderTours(); return; }
  const go = e.target.closest('[data-tour-start]');
  if (go) { startTour(go.dataset.tourStart); return; }
  const del = e.target.closest('[data-tour-delete]');
  if (del && confirm('Delete this tour?')) { const d = load(); d.mine = (d.mine || []).filter((x) => x.id !== del.dataset.tourDelete); save(d); renderTours(); }
});
bindField($('rvTours'), () => renderTours());

/** Start a tour (prebuilt id or one of yours): asked first if another is under way; then its first stage. */
export function startTour(id) {
  const def = TOUR_BY_ID[id] || myTours().find((x) => x.id === id);
  if (!def) return;
  const cur = activeTour();
  if (cur && !confirm(`${cur.name} is under way (stage ${cur.stage + 1} of ${cur.stages.length}). Abandon it and start ${def.name}?`)) return;
  const s = raceSetup(), f = def.field || {};
  const tour = newTour(def, { size: f.size ?? s.size, mode: f.mode ?? s.mode, difficulty: s.difficulty, plan: s.plan, role: s.role, ftp: settings.ftp, seed: (Date.now() / 1000) | 0 });
  const d = load(); d.active = tour; save(d);
  renderAll();
  rideNextStage();
}

// ---------- Create a tour ----------
// ([1.1.0] the stages as route rows, picked from the shared route browser: js/app/route-browser.js)
let draft = { name: 'My tour', stages: [] }, adding = false;
const bf = newFilters();
function renderBuild({ keepFocus = false } = {}) {
  const box = $('rvBuild');
  if (!box) return;
  const routes = raceRoutes();
  draft.stages = draft.stages.filter(Boolean);
  const picked = draft.stages.map((id) => routes.find((r) => r.id === id)).filter(Boolean);
  const km = picked.reduce((a, r) => a + (r.km || 0), 0), climb = picked.reduce((a, r) => a + (r.climb || 0), 0), top = Math.max(1, ...picked.map((r) => r.climb || 0));
  const full = picked.length >= MAX_STAGES, open = (adding || !picked.length) && !full;
  if (keepFocus && open) { renderPicker(routes); return; }
  box.innerHTML = `<div class="rv-two"><section class="hub-card rv-field">
      <div><label class="lab" for="tbName">Tour name</label><input type="text" id="tbName" value="${escapeHtml(draft.name)}" maxlength="40"></div>
      <div><span class="lab">Stages · ${picked.length} of ${MAX_STAGES}, ridden in this order, one per sitting</span>
        <ol class="tb-stages">${picked.map((r, i) => rowHtml(r, { tag: 'li', liCls: 'tb-stage', cls: 'tb-row', extra: `<span class="tn">${i + 1}</span><button type="button" class="hbtn tb-x" data-tb-clear="${i}" aria-label="Remove stage ${i + 1}">×</button>` })).join('')}</ol>
        ${full ? '' : open ? '' : '<button type="button" class="hbtn tb-add" id="tbAdd">+ Add a stage</button>'}</div>
      ${open ? `<div class="tb-pick"><div class="tb-pick-h"><b>Add stage ${picked.length + 1}</b>${picked.length ? '<button type="button" class="link" id="tbAddClose">Done adding</button>' : ''}</div><div class="rb-wrap" id="tbFilter"></div><ul class="rv-routes tb-list" id="tbList"></ul></div>` : ''}
      ${picked.length ? `<div><span class="lab">Climbing by stage</span><div class="tb-prof">${picked.map((r, i) => `<div><i style="height:${Math.max(8, Math.round(((r.climb || 0) / top) * 54))}px"></i>Stage ${i + 1}</div>`).join('')}</div></div>
      <div class="tour-tot">${picked.length} stage${picked.length === 1 ? '' : 's'} · total <b>${fmtDist(km * 1000, 1)} ${distUnit()}</b> · climbing <b>${Math.round(fmtElev(climb)).toLocaleString()} ${elevUnit()}</b></div>` : ''}
    </section>
    <section class="hub-card rv-field" id="tbField"></section></div>`;
  if (open) renderPicker(routes);
  drawRowTraces(box);
  $('tbField').innerHTML = fieldHtml({ xpLine: false }) + `<div class="rv-xp"><span>Win the tour</span><b>+600 XP · Tour winner jersey</b></div>
    <div class="tour-jl">${['lider', 'puntos', 'montana', 'equipo'].map((j) => `<span>${jerseySvg(j)}${JERSEYS[j]}</span>`).join('')}</div>
    <div class="tour-act"><button type="button" class="primary" id="tbStart" ${picked.length && trainer.connected ? '' : 'disabled'}>${!picked.length ? 'Add a stage to start' : trainer.connected ? 'Start stage 1' : 'Connect the trainer to start'}</button><button type="button" class="hbtn" id="tbSave" ${picked.length ? '' : 'disabled'}>Save tour</button></div>`;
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
  const stages = draft.stages.filter(Boolean).map((id) => ({ item: id, name: raceRoutes().find((r) => r.id === id)?.name || id }));
  return { id: `mine-${Date.now().toString(36)}`, name: (draft.name || 'My tour').trim().slice(0, 40) || 'My tour', where: 'Your tour', stages };
}
bindFilterBar($('rvBuild'), bf, (o) => { if ($('tbFilter')) { if (!o?.keepFocus) $('tbFilter').innerHTML = ''; renderPicker(raceRoutes()); } });
$('rvBuild')?.addEventListener('input', (e) => { if (e.target.id === 'tbName') draft.name = e.target.value; });
$('rvBuild')?.addEventListener('click', (e) => {
  const c = e.target.closest('[data-tb-clear]');
  if (c) { draft.stages.splice(+c.dataset.tbClear, 1); renderBuild(); return; }
  const add = e.target.closest('[data-tb-add][data-id]');
  if (add) { if (draft.stages.length < MAX_STAGES) draft.stages.push(add.dataset.id); adding = draft.stages.length < MAX_STAGES && adding; renderBuild(); return; }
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
