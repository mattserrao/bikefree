// The home screen ([home, 14 Dec 2026], owner: "The main landing page should now be a new page where we focus on pairing
// the trainer, logging in a profile, achievements settings etc. Essentially, one view higher than the current. In this
// screen, the user can select Route, Workouts or Races"). The menu that was the landing page is now one level down:
//   home      the profile, devices (the demo under them), achievements, kit, fitness (coming soon), settings; Routes ·
//             Workouts · Races
//   routes    today's map, place panel and preview (Routes tab)      workouts  the same, Workouts tab
//   races     js/app/races-view.js
// The view is #setup's data-view (css/style.css shows and hides the parts); the header's logo goes home and a breadcrumb
// says where you are. The trainer chip is on the home screen only (owner), and anywhere while the demo's on.
// (Part of the app: js/app.js imports every module in js/app/.)
import { account, openAccount } from './account-ui.js';   // [1.5.2]
import { dataStore } from '../data/index.js';
import * as store from '../store.js';   // [1.0.1] your last route (the Routes card's live line)
import { levelFor } from '../xp.js';
import { KIT_ITEMS } from '../kit/catalog.js';
import { $, profiles, settings, imperial, escapeHtml, toast, fmtDist, distUnit, fmtElev, elevUnit, fmtTime, inUnits } from './core.js';
import { chooseWorkout } from './workouts-ui.js';   // [workouts on routes]
import { setRoutePicked } from './route-loading.js';
import { showPane } from './route-options.js';
import { kitNow, swatchCss, kitSnapshot, kitSeen } from './kit-ui.js';
import { ACH_ICONS } from './ach-toast.js';   // [1.5.2]
import { buildFeed, levelTimes, catOf } from './ach-feed.js';
import { paintAvatar } from './country-flags.js';
import { nextGoals } from './general-ui.js';
import { flipDialog, flipView } from './flip.js';   // [1.30.0] a card opens by turning over
import { drawTrace } from '../views.js';
import { dragScroll } from './drag-scroll.js';   // [1.29.0]
import { goLabel } from './ach-go.js';   // [1.28.0] a goal opens what earns it
import { loadAchievementsDoc, segmentMaps, startedGoals } from './segments-ui.js';
/** [1.28.0] the home's Achievements row: the latest earned, then the goals nearest done. */
export const ACH_CARD = { earned: 5, goals: 5 };

const VIEWS = ['home', 'routes', 'races'];   // ([workouts on routes, 14 Dec] Workouts is an option on a route now)
const CRUMB = { routes: 'Routes', races: 'Races' };
let view = 'home';
const listeners = new Set();
export const currentView = () => view;
/** Call fn(view) whenever the view changes. */
export const onView = (fn) => listeners.add(fn);

export function setView(v) {
  view = VIEWS.includes(v) ? v : 'home';
  $('setup').dataset.view = view;
  $('crumb').hidden = view === 'home';
  $('crumbName').textContent = CRUMB[view] || '';
  if (view === 'routes') {
    setRoutePicked(false);   // ([1.0.2] the preview empty until you pick a route)
    showPane('route');
    // ([1.0.2] owner: "on first load, des Brumes map is a solid color and blank" — it was drawn at boot while Routes was
    // hidden, 0 px wide: drawn again now it's on screen, as a resize does)
    requestAnimationFrame(() => dispatchEvent(new (document.defaultView?.Event || Event)('resize')));
  }
  for (const fn of listeners) { try { fn(view); } catch { /* (a view's own redraw) */ } }
  document.dispatchEvent(new (document.defaultView?.CustomEvent || CustomEvent)('bf:view', { detail: view }));
  playBackground(view === 'home');   // ([1.0.2] the menu's own modules: no import of this one)
  if (view === 'home') renderHome();
  scrollTo({ top: 0 });
}

// [1.0.2] the home screen's moving background: plays on the home screen only, and not under reduced motion (its still)
function playBackground(on) {
  const v = document.getElementById('hubBgVideo');
  if (!v || typeof v.play !== 'function') return;
  const still = typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (on && !still) { v.preload = 'auto'; v.play()?.catch?.(() => {}); } else v.pause?.();
}
if (typeof document !== 'undefined') requestAnimationFrame(() => playBackground(view === 'home'));
$('homeLink').addEventListener('click', () => setView('home'));
$('hub').addEventListener('click', (e) => {
  const m = e.target.closest('.hub-mode[data-view]');
  if (m) flipView(m, () => setView(m.dataset.view));
});
// (the cards open the dialogs the header's buttons open)
const press = (id) => () => $(id)?.click();
// [1.5.2] (owner: "the “create your profile” button in the setup profile box to be “sign-in”. This then opens the sign-in/
//  create account options") signed out with no profile yet: Sign in (the account dialog, which also offers a profile on
//  this device only); otherwise Edit profile
$('hpEdit').addEventListener('click', () => { if ($('hpEdit').dataset.act === 'signin') openAccount(); else $('profileBtn').click(); });
document.addEventListener('bf:account', () => homeSoon());
// [1.5.1] (owner: "clicking next unlock should open player customization"; "Clicking achievements should open achievements.
//  Shouldn't need to use a small “all” button"; "Clicking rider kit should open rider kit") — the whole card opens it
const cardOpens = (id, fn) => {
  const el = $(id); if (!el) return;
  el.classList.add('hub-tap'); el.setAttribute('role', 'button'); el.tabIndex = 0;
  el.addEventListener('click', (e) => { if (!e.target.closest('a, input, select, textarea, button, .hp-acct')) fn(e); });   // (its own buttons do their own thing)
  el.addEventListener('keydown', (e) => { if ((e.key === 'Enter' || e.key === ' ') && !e.target.closest('a, input, select, textarea, button')) { e.preventDefault(); fn(e); } });
};
cardOpens('hubAch', () => flipDialog($('hubAch'), $('achievements'), press('achBtn')));
cardOpens('hubKit', () => flipDialog($('hubKit'), $('kitDlg'), press('pdKit')));
cardOpens('hubProfile', () => flipDialog($('hubProfile'), $('profileDlg'), press('profileBtn')));
cardOpens('hubLast', () => openRecent());   // [1.6.1] (its Ride it again still rides it again)   // [1.6.1] (owner: "clicking on the profile card in the top left opens your profile card")
// ([menu tidy, 14 Dec] the Settings card is gone: Settings is in the header, top right)
// [workouts on routes, 14 Dec] "Test your FTP": Routes, with the FTP test chosen as the workout on the route shown
$('hpFtp').addEventListener('click', async () => {
  setView('routes');
  const w = await chooseWorkout((it) => it.ftpTest);
  if (w) toast(`${w.name} chosen — pick a route to ride it on`);
});
// the trainer chip (home only, or while the demo's on) takes you to the devices
$('devChip').addEventListener('click', () => { if (view !== 'home') setView('home'); }, { capture: true });

// ---------- the cards ----------
const initials = (n) => (String(n || '').trim().split(/\s+/).map((w) => w[0]).join('').slice(0, 2) || '?').toUpperCase();
const fmtXp = (n) => Math.round(n).toLocaleString('en-US');
let run = 0;
export async function renderHome() {
  const me = ++run, p = profiles.active;
  paintAvatar($('hpAvatar'), p, initials(p.name));   // [1.6.1] your flag, else your initials
  $('hpName').textContent = p.name?.trim() || 'Set up profile';
  // ([1.1.0] one profile prompt: this card — the header's chip just the avatar until there's a name; no banner)
  const named = !!p.name?.trim();
  const signIn = !named && account().configured && !account().signedIn;
  $('hpEdit').dataset.act = signIn ? 'signin' : 'edit';
  $('hpEdit').textContent = named ? 'Edit profile' : signIn ? 'Sign in' : 'Create your profile';
  $('hpEdit').classList.toggle('primary', !named);
  $('profileBtn').classList.toggle('no-name', !named);
  const kg = Number(p.weightKg) || settings.riderKg;
  const facts = `${imperial() ? `${Math.round(kg * 2.20462)} lb` : `${Math.round(kg)} kg`} · FTP ${p.ftp ?? settings.ftp} W`;
  // level and XP
  let L = null;
  try { L = levelFor((await dataStore().getXp(p.id || 'local')).xp); } catch { L = levelFor(0); }
  if (me !== run) return;
  $('hpFacts').textContent = `Level ${L.level} · ${facts}`;
  $('hpXpBar').style.width = `${Math.round(L.progress * 100)}%`;
  $('hpXpText').textContent = L.to != null ? `${fmtXp(L.xp - L.from)} of ${fmtXp(L.to - L.from)} XP to level ${L.level + 1}` : `${fmtXp(L.xp)} XP · top level`;
  // kit
  const k = kitNow();
  if (k.jersey) { $('hubKitSw').style.background = swatchCss(k.jersey); $('hubKitName').textContent = [k.jersey.name, KIT_ITEMS.find((i) => i.id === k.choice.bike)?.name].filter(Boolean).join(' · '); }
  $('hubKitSum').textContent = `${k.earned} of ${k.total} items earned`;
  kitSnapshot(320, 240).then((url) => {   // ([1.5.2] your rider in your kit: a 3D still, made once per kit)
    if (me !== run || !url) return;
    const box = $('hubKitPic'); let img = box.querySelector('img');
    if (!img) { img = document.createElement('img'); img.alt = 'Your rider in your kit'; box.prepend(img); }
    if (img.src !== url) img.src = url;
    box.classList.add('has-pic');
  });
  renderAchCard(me);
  renderLive(me);
  renderLast(me);
}

// ---------- [1.0.2] your last ride (owner: "Last-ride card") ----------
let lastHtml = '', drawLastMap = () => {};
addEventListener('resize', () => drawLastMap());
/** A saved ride's route in the menu (by its id; an older ride by its name). */
const itemOf = (r, items) => items.find((x) => x.id === r.itemId) || items.find((x) => x.name === r.name || x.name.replace(' (built-in)', '') === r.name);
async function renderLast(me) {
  const u = profiles.active?.id || 'local';
  const [rides, awards] = await Promise.all([store.listRides().catch(() => []), dataStore().getXpAwards(u).catch(() => [])]);
  if (me !== run) return;
  const box = $('hubLast');
  const S = (x) => x.summary || x;   // (a saved ride's numbers: its summary, js/recorder.js)
  const r = (rides || []).filter((x) => !x.demo && S(x).distanceM > 0).sort((a, b) => (b.startedAt || 0) - (a.startedAt || 0))[0];
  if (!r) { box.hidden = true; lastHtml = ''; return; }
  const aw = (awards || []).find((a) => a.rideId === r.id);
  const pbs = (aw?.items || []).filter((i) => /\bPB\b|top time/.test(i.label || '')).length;
  const sm = S(r), time = sm.timerS ?? null, watts = sm.avgPower ?? null, climb = sm.ascentM ?? null;
  const when = r.startedAt ? new Date(r.startedAt).toLocaleDateString(undefined, { weekday: 'short', month: 'short', day: 'numeric' }) : '';
  const stat = (v, l) => `<span><b>${v}</b><small>${l}</small></span>`;
  // [1.30.0] (owner: "I'd like the last ride to show the route map on the right side") the route's line; none for a ride with no route
  const { routeItems, routeOutline } = await import('./routes-menu.js');
  if (me !== run) return;
  const it = r.mode === 'route' ? itemOf(r, routeItems) : null, line = it && routeOutline(it);
  const html = `<div class="ls-tx"><div class="ls-top"><small class="hub-k">Last ride${when ? ` · ${escapeHtml(when)}` : ''}</small>${pbs ? `<em class="kom-pb">${pbs} PB${pbs === 1 ? '' : 's'}</em>` : ''}</div>
    <b class="ls-name">${escapeHtml(String(r.name || 'Ride').replace(/^Demo · /, ''))}</b>
    <div class="ls-stats">${stat(`${fmtDist(sm.distanceM, 1)}`, distUnit())}${time != null ? stat(fmtTime(time), 'time') : ''}${climb != null ? stat(fmtElev(climb).toLocaleString(), elevUnit()) : ''}${watts ? stat(Math.round(watts), 'avg W') : ''}${aw?.xp ? stat(`+${aw.xp}`, 'XP') : ''}</div>
    <div class="ls-act">${r.mode === 'route' && (r.itemId || r.name) ? `<button type="button" class="hbtn" id="lsAgain">Ride it again</button>` : ''}<!--more--></div></div>
    ${line ? `<canvas class="ls-map" data-trace="${escapeHtml(it.id)}" role="img" aria-label="The route's map"></canvas>` : ''}`;
  // [1.6.1] the recent rides behind it (the card flips open: openRecent)
  recent = (rides || []).filter((x) => !x.demo && S(x).distanceM > 0).sort((a, b) => (b.startedAt || 0) - (a.startedAt || 0)).slice(0, RECENT_N)
    .map((x) => ({ ride: x, award: (awards || []).find((a) => a.rideId === x.id) || null }));
  const whole = html.replace('<!--more-->', recent.length > 1 ? '<span class="ls-more">Recent rides ›</span>' : '');
  box.hidden = false;
  if (whole !== lastHtml) {   // (drawn already: left as it is, its map too)
    box.innerHTML = lastHtml = whole;
    box.classList.toggle('has-map', !!line);
    $('lsAgain')?.addEventListener('click', () => rideAgain(r));
  }
  drawLastMap = () => { const c = box.querySelector('.ls-map'); if (c?.clientWidth && line) drawTrace(c, line, Infinity); };
  drawLastMap();
}

// ---------- [1.6.1] the recent rides (owner: "last ride card: … click to expand and have another carousel? Same design
// language as other cards, but show the recent rides, small route map icon, time watts etc."): the card flips open (as a
// tour's card: the Tours tab) into a row of ride cards — the route's line, the date and name, time, distance, avg watts,
// climb, avg speed, XP and achievements — and All rides (the saved rides: the header's Rides button is gone) ----------
export const RECENT_N = 10;
let recent = [], lflip = null;
function rideCardHtml({ ride: r, award: aw }) {
  const sm = r.summary || r;
  const when = r.startedAt ? new Date(r.startedAt).toLocaleDateString(undefined, { weekday: 'short', month: 'short', day: 'numeric' }) : '';
  const spd = sm.avgSpeed > 0 ? `${(sm.avgSpeed * (imperial() ? 2.23694 : 3.6)).toFixed(1)}` : null;
  const ach = (aw?.items || []).filter((i) => i.kind === 'achievement').length;
  const pbs = (aw?.items || []).filter((i) => /\bPB\b|top time/.test(i.label || '')).length;
  const stat = (v, l) => `<span><b>${v}</b><small>${l}</small></span>`;
  const trace = r.itemId ? `<canvas class="rr-map" data-trace="${escapeHtml(r.itemId)}" aria-hidden="true"></canvas>` : `<span class="rr-map rr-none" aria-hidden="true"></span>`;
  return `<article class="rr-card" data-ride="${escapeHtml(String(r.id))}">${trace}
    <div class="rr-h"><small class="hub-k">${escapeHtml(when)}</small><b>${escapeHtml(String(r.name || 'Ride').replace(/^Demo · /, ''))}</b></div>
    <div class="ls-stats rr-stats">${sm.timerS != null ? stat(fmtTime(sm.timerS), 'time') : ''}${stat(fmtDist(sm.distanceM, 1), distUnit())}${sm.avgPower ? stat(Math.round(sm.avgPower), 'avg W') : ''}${sm.ascentM != null ? stat(Math.round(fmtElev(sm.ascentM)).toLocaleString(), elevUnit()) : ''}${spd ? stat(spd, imperial() ? 'mph' : 'km/h') : ''}</div>
    <div class="rr-foot">${aw?.xp ? `<em class="rr-xp">+${aw.xp} XP</em>` : ''}${ach ? `<em>${ach} achievement${ach === 1 ? '' : 's'}</em>` : ''}${pbs ? `<em class="kom-pb">${pbs} PB${pbs === 1 ? '' : 's'}</em>` : ''}</div></article>`;
}
function flipTarget() { const w = Math.min(1000, innerWidth - 32), h = Math.min(400, innerHeight - 40); return { left: (innerWidth - w) / 2, top: (innerHeight - h) / 2, width: w, height: h }; }
const placeEl = (el, r) => Object.assign(el.style, { left: `${r.left}px`, top: `${r.top}px`, width: `${r.width}px`, height: `${r.height}px` });
const reduceMotion = () => typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches;
export function openRecent() {
  const card = $('hubLast');
  if (lflip || !card || card.hidden) return;
  const scrim = document.createElement('div'), el = document.createElement('div');
  scrim.className = 'tf-scrim';
  el.className = 'tf rr-flip'; el.setAttribute('role', 'dialog'); el.setAttribute('aria-modal', 'true'); el.setAttribute('aria-label', 'Recent rides');
  el.innerHTML = `<div class="tf-in"><div class="tf-face tf-front hub-card hub-last${card.classList.contains('has-map') ? ' has-map' : ''}">${card.innerHTML}</div><div class="tf-face tf-back rr-back">
    <div class="rr-top"><b>Recent rides</b><small class="hub-mu">${recent.length} most recent</small><button type="button" class="hbtn" data-rr-close aria-label="Close">×</button></div>
    <div class="tc-row rr-row">${recent.map(rideCardHtml).join('')}</div>
    <div class="rr-act"><button type="button" class="hbtn" id="rrAll">All rides</button></div></div></div>`;
  placeEl(el, card.getBoundingClientRect());
  document.body.append(scrim, el);
  { const a = card.querySelector('.ls-map'), b = el.querySelector('.tf-front .ls-map'); if (a && b) { b.width = a.width; b.height = a.height; b.removeAttribute('data-trace'); b.getContext('2d')?.drawImage?.(a, 0, 0); } }   // (the copy's map)
  card.style.visibility = 'hidden';
  lflip = { el, scrim, card };
  const go = () => { placeEl(el, flipTarget()); el.classList.add('open'); scrim.classList.add('on'); };
  if (reduceMotion()) { el.classList.add('instant'); go(); } else requestAnimationFrame(() => requestAnimationFrame(go));
  import('./route-browser.js').then((m) => setTimeout(() => m.drawRowTraces(el), reduceMotion() ? 0 : 600)).catch(() => {});
  el.addEventListener('click', async (e) => {
    if (e.target.closest('[data-rr-close]')) { closeRecent(); return; }
    if (e.target.closest('#rrAll')) { closeRecent({ now: true }); const { openHistory } = await import('./summary.js'); openHistory(); }
  });
  scrim.addEventListener('click', () => closeRecent());
  setTimeout(() => el.querySelector('[data-rr-close]')?.focus(), reduceMotion() ? 0 : 560);
}
export function closeRecent({ now = false } = {}) {
  if (!lflip) return;
  const { el, scrim, card } = lflip; lflip = null;
  const done = () => { el.remove(); scrim.remove(); card.style.visibility = ''; };
  if (now || reduceMotion()) { done(); return; }
  placeEl(el, card.getBoundingClientRect()); el.classList.remove('open'); scrim.classList.remove('on');
  setTimeout(done, 560);
}
document.addEventListener('keydown', (e) => { if (lflip && e.key === 'Escape') { e.preventDefault(); closeRecent(); } });
addEventListener('resize', () => { if (lflip) placeEl(lflip.el, flipTarget()); });
/** Routes, with that ride's route picked (by its id; an older ride by its name). */
async function rideAgain(r) {
  const menu = await import('./routes-menu.js');
  const it = itemOf(r, menu.routeItems);
  await openRoute(it);
}
/** Routes, with a route picked ([1.26.0] Today's ride's See route too). */
export async function openRoute(it) {
  const menu = await import('./routes-menu.js');
  setView('routes');
  if (!it) { toast('That route isn\'t in the list any more'); return; }
  menu.setSelectedRouteId(it.id);
  setRoutePicked(true);
  const { previewSelectedRoute } = await import('./route-loading.js');
  await previewSelectedRoute();
  menu.renderRouteCards?.();
}

/** [1.0.1] the big cards' live lines: Routes your last route ridden (else the featured one), Races the tour under way (else a new one). */
async function renderLive(me) {
  const rides = await store.listRides().catch(() => []);
  const last = (rides || []).filter((r) => r.mode === 'route' && !r.demo).sort((a, b) => (b.startedAt || 0) - (a.startedAt || 0))[0];
  const { activeTour } = await import('./tours-ui.js');   // (tours-ui imports this module: loaded when it's needed)
  if (me !== run) return;
  $('hmRoutesLive').textContent = last ? `Last ride · ${String(last.name || '').replace(/^Demo · /, '')}` : 'Featured · Tour des Brumes on Côte des Brumes';
  const t = activeTour();
  $('hmRacesLive').textContent = t ? `Under way · ${t.name}, stage ${t.stage + 1} of ${t.stages.length}` : 'New · the Grand Tour des Brumes, 8 stages';
}

/** "just now", "5 min ago", "3 h ago", "2 days ago", else the date. */
function ago(t) {
  if (!Number.isFinite(t)) return '';
  const s = (Date.now() - t) / 1000;
  if (s < 90) return 'just now';
  if (s < 3600) return `${Math.round(s / 60)} min ago`;
  if (s < 86400) return `${Math.round(s / 3600)} h ago`;
  if (s < 86400 * 14) { const d = Math.round(s / 86400); return d === 1 ? 'yesterday' : `${d} days ago`; }
  return new Date(t).toLocaleDateString([], { dateStyle: 'medium' });
}
/** Achievements: how many of every map's (and the general list's) are earned, and the latest three. */
async function renderAchCard(me) {
  const u = profiles.active?.id || 'local';
  const [state, maps] = await Promise.all([dataStore().getAchievements(u).catch(() => []), segmentMaps()]);
  const mapList = (maps || []).filter((m) => m.achievements || m.retired), ids = mapList.map((m) => m.id), mapName = new Map(mapList.map((m) => [m.id, m.name]));
  const docs = await Promise.all([...ids.map((m) => loadAchievementsDoc(m).catch(() => null)),
    fetch('routes/general-achievements.json').then((r) => (r.ok ? r.json() : null)).catch(() => null)]);
  if (me !== run) return;
  const names = new Map();
  let total = 0;
  for (const d of docs) for (const a of d?.achievements || []) {
    const gen = d.map === 'general' || !d.map;
    names.set(a.id, { name: inUnits(a.name), description: inUnits(a.description), icon: a.icon, place: gen ? null : mapName.get(d.map) || d.name || d.map, placeId: gen ? 'general' : d.map, cat: catOf(a, a.group) });
    total++;
  }
  // [central park, 19 Dec 2026] earned on a map that is gone: kept, and counted only for who has it
  const had = new Set(state.filter((s) => s.unlockedAt).map((s) => s.achievementId)); for (const d of docs) for (const a of d?.retired || []) if (had.has(a.id)) { names.set(a.id, { name: inUnits(a.name), description: inUnits(a.description), icon: a.icon, place: mapName.get(d.map) || d.map, placeId: d.map, cat: catOf({ ...a, criteria: {} }) }); total++; }
  const got = state.filter((s) => s.unlockedAt && names.has(s.achievementId)).sort((a, b) => new Date(b.unlockedAt) - new Date(a.unlockedAt));
  $('hubAchCount').textContent = total ? `${got.length} of ${total} earned` : '';
  // ([1.28.0] owner: "user should be able to swipe through the list") one row to swipe: the feed's latest five (achievements,
  //  levels reached, kit unlocks: js/app/ach-feed.js), then the five goals nearest done (a map's you've started, General's)
  const [awards, seen] = await Promise.all([dataStore().getXpAwards ? dataStore().getXpAwards(u).catch(() => []) : [], Promise.resolve(kitSeen(u))]);
  if (me !== run) return;
  const feed = buildFeed({ state, defs: names, levels: levelTimes(awards), seen }).slice(0, ACH_CARD.earned);
  const card = (n, sub, extra = '', cls = '', go = null) => {
    const ic = n.kind === 'kit' && n.item ? `<span class="ach-ic kit" style="background:${swatchCss(n.item)}"></span>` : `<span class="ach-ic">${ACH_ICONS[n.icon] || ACH_ICONS.medal}</span>`;
    return `<${go ? `button type="button" data-go="${escapeHtml(go)}"` : 'div'} class="ach-card${cls}">${ic}<span><b>${escapeHtml(n.name)}</b><span>${escapeHtml(n.description || '')}</span><small>${escapeHtml(sub)}</small>${extra}</span></${go ? 'button' : 'div'}>`;
  };
  const started = await startedGoals(mapList, docs.slice(0, mapList.length), state).catch(() => []);
  const goals = await nextGoals(ACH_CARD.goals, started).catch(() => []);
  if (me !== run) return;
  const list = [...feed.map((n) => card(n, [n.kind === 'level' ? 'Level reached' : n.kind === 'kit' ? 'Kit unlocked' : '', ago(n.at), n.place].filter(Boolean).join(' · '))),
    ...goals.map((g) => card(g, ['Goal', g.progress, g.place].filter(Boolean).join(' · '), `<i class="ach-bar"><i style="width:${Math.round(g.pct * 100)}%"></i></i><em>${goLabel(g.go)} ›</em>`, ' todo', g.go))];
  drawAchRow(list.length ? list : [card({ name: 'Your first achievement', description: 'Ride a route to earn your first' }, 'Goal', '', ' todo')]);
}
// (the row's own layout travels with its markup, like Today's ride's: a phone can hold the last build's style sheet)
let achHtml = '';
function drawAchRow(cards) {
  const box = $('hubAchList'), html = cards.map((c) => `<div role="listitem" style="flex:0 0 min(270px, 84%);min-width:0;display:grid;scroll-snap-align:start">${c}</div>`).join('');
  if (html === achHtml) return;   // (drawn already: where you'd swiped to stays)
  achHtml = html;
  const was = box.querySelector('.ach-row')?.scrollLeft || 0;
  box.innerHTML = `<div class="ach-row" role="list" aria-label="Latest achievements and next goals" style="display:flex;gap:10px;overflow-x:auto;scroll-snap-type:x proximity">${html}</div>`;
  const row = box.querySelector('.ach-row'), nav = $('hubAchNav');
  if (was) row.scrollLeft = was;
  const mark = () => { const end = row.scrollWidth - row.clientWidth; nav.hidden = end < 8; nav.children[0].disabled = row.scrollLeft < 8; nav.children[1].disabled = row.scrollLeft > end - 8; };
  row.addEventListener('scroll', mark, { passive: true });
  achMark = mark; mark();
}
let achMark = () => {};
dragScroll($('hubAchList'), '.ach-row', { calm: reduceMotion });
addEventListener('resize', () => achMark());
$('hubAchNav').addEventListener('click', (e) => {   // (a mouse's arrows: a screenful of cards at a time)
  const b = e.target.closest('button'), row = $('hubAchList').querySelector('.ach-row');
  if (b && row) row.scrollBy?.({ left: Number(b.dataset.by) * Math.max(280, row.clientWidth - 90), behavior: reduceMotion() ? 'auto' : 'smooth' });
});

// [1.30.0] (asked several times over while the page starts: drawn once, when they've all asked)
let soon = 0;
const homeSoon = () => { if (view === 'home' && !soon) soon = setTimeout(() => { soon = 0; if (view === 'home') renderHome(); }, 30); };
document.addEventListener('bf:home', homeSoon);
document.addEventListener('bf:routes', homeSoon);   // (the last ride's map)
setView('home');
