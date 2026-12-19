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
import { levelFor, xpForLevel } from '../xp.js';
import { KIT_ITEMS, EARNABLE, resolveKit } from '../kit/catalog.js';   // [1.0.2] your next unlock
import { $, profiles, settings, imperial, escapeHtml, toast, fmtDist, distUnit, fmtElev, elevUnit, fmtTime, inUnits } from './core.js';
import { chooseWorkout } from './workouts-ui.js';   // [workouts on routes]
import { setRoutePicked } from './route-loading.js';
import { showPane } from './route-options.js';
import { kitNow, swatchCss, isUnlocked, openKit, kitSnapshot, kitSeen } from './kit-ui.js';
import { ACH_ICONS } from './ach-toast.js';   // [1.5.2]
import { buildFeed, levelTimes, catOf } from './ach-feed.js';
import { paintAvatar } from './country-flags.js';
export const ACH_CARD = { n: 5, everyS: 5, pauseS: 8 };
/** The keyframes for n slides: each shown for its share of the turn (a short fade either side). */
function rotStyle(n) {
  if (document.getElementById(`achRotCss${n}`)) return;
  const share = 100 / n, fade = Math.min(4, share / 6);
  const el = document.createElement('style'); el.id = `achRotCss${n}`;
  el.textContent = `@keyframes achRot${n}{0%{opacity:0;transform:translateY(4px)}${fade.toFixed(2)}%{opacity:1;transform:none}${(share - fade).toFixed(2)}%{opacity:1;transform:none}${share.toFixed(2)}%{opacity:0}100%{opacity:0}}`
    + `@keyframes achDot${n}{0%{background:var(--accent);width:14px}${(share - 0.01).toFixed(2)}%{background:var(--accent);width:14px}${share.toFixed(2)}%{background:var(--line);width:6px}100%{background:var(--line);width:6px}}`;
  document.head.appendChild(el);
}
import { nextGoal } from './general-ui.js';
import { loadAchievementsDoc, segmentMaps } from './segments-ui.js';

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
  if (m) setView(m.dataset.view);
});
// (the cards open the dialogs the header's buttons open)
const press = (id) => () => $(id)?.click();
// [1.5.2] (owner: "the “create your profile” button in the setup profile box to be “sign-in”. This then opens the sign-in/
//  create account options") signed out with no profile yet: Sign in (the account dialog, which also offers a profile on
//  this device only); otherwise Edit profile
$('hpEdit').addEventListener('click', () => { if ($('hpEdit').dataset.act === 'signin') openAccount(); else $('profileBtn').click(); });
document.addEventListener('bf:account', () => renderHome());
// [1.5.1] (owner: "clicking next unlock should open player customization"; "Clicking achievements should open achievements.
//  Shouldn't need to use a small “all” button"; "Clicking rider kit should open rider kit") — the whole card opens it
const cardOpens = (id, fn) => {
  const el = $(id); if (!el) return;
  el.classList.add('hub-tap'); el.setAttribute('role', 'button'); el.tabIndex = 0;
  el.addEventListener('click', (e) => { if (!e.target.closest('a, input, select, textarea, button, .hp-acct')) fn(e); });   // (its own buttons do their own thing)
  el.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); fn(e); } });
};
cardOpens('hubAch', press('achBtn'));
cardOpens('hubKit', press('pdKit'));
cardOpens('hubNext', () => openKit($('hubNext').dataset.slot || 'jersey'));
cardOpens('hubProfile', press('profileBtn'));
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
  $('hpFacts').textContent = `${imperial() ? `${Math.round(kg * 2.20462)} lb` : `${Math.round(kg)} kg`} · FTP ${p.ftp ?? settings.ftp} W`;
  // level and XP
  let L = null;
  try { L = levelFor((await dataStore().getXp(p.id || 'local')).xp); } catch { L = levelFor(0); }
  if (me !== run) return;
  $('hpFacts').textContent = `Level ${L.level} · ${$('hpFacts').textContent}`;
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
  renderNext(me, L);
  renderLast(me);
}

// ---------- [1.0.2] your next unlock (owner: "Next unlock teaser") ----------
// The kit closest to earning: from the tour under way (finish it, win it), else the next level's reward; shown on a rider
// in that kit, with what's left to do.
const KIT_ORDER = ['jersey', 'frame', 'wheels', 'helmet', 'socks', 'glasses', 'shorts'];
function riderSvg(k) {
  const j = k.jersey, F = k.frame;
  return `<svg class="nx-rider" viewBox="0 0 120 100" aria-hidden="true">
    <circle cx="28" cy="74" r="18" fill="none" stroke="${k.wheels}" stroke-width="5"/><circle cx="92" cy="74" r="18" fill="none" stroke="${k.wheels}" stroke-width="5"/>
    <path d="M28 74 L52 50 L80 50 L92 74 M52 50 L62 74 L80 50 M78 44 L80 50" fill="none" stroke="${F.a}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="M62 74 L58 62 L50 66 M62 74 L70 66" fill="none" stroke="${k.shorts}" stroke-width="7" stroke-linecap="round"/>
    ${k.socks ? `<path d="M50 66 L48 72 M70 66 L71 72" stroke="${k.socks}" stroke-width="7" stroke-linecap="round"/>` : ''}
    <path d="M52 52 Q60 26 84 30 L88 38 Q70 38 60 56 Z" fill="${j.a}" stroke="${j.b}" stroke-width="2"/>
    <path d="M60 40 Q70 32 82 34" fill="none" stroke="${j.p}" stroke-width="4"/>
    <path d="M84 30 L96 44" stroke="${j.a}" stroke-width="7" stroke-linecap="round"/>
    <ellipse cx="90" cy="22" rx="9" ry="7" fill="${k.helmet || j.a}"/>${k.glasses ? `<rect x="92" y="23" width="7" height="3" rx="1.5" fill="${k.glasses}"/>` : ''}
    <path d="M52 50 L48 50 M78 44 L92 40" stroke="${F.b}" stroke-width="3" stroke-linecap="round"/></svg>`;
}
async function renderNext(me, L) {
  const { activeTour } = await import('./tours-ui.js');
  if (me !== run) return;
  const box = $('hubNext'), t = activeTour(), locked = EARNABLE.filter((it) => !isUnlocked(it.id));
  const left = t ? t.stages.length - t.stage : 0;
  let pick = null, line = '', pct = 0;
  if (t) {
    const fin = locked.find((it) => it.unlock.some((r) => r.type === 'tour' && r.kind === 'finish' && (!r.tour || r.tour === t.id)));
    const win = locked.find((it) => it.unlock.some((r) => r.type === 'tour' && r.kind === 'win' && r.tour === t.id));
    pick = fin || win;
    if (pick) { line = `${pick.how} · ${left} stage${left === 1 ? '' : 's'} to go`; pct = t.stage / t.stages.length; }
  }
  if (!pick && L) {
    const lv = locked.map((it) => ({ it, lv: Math.min(...it.unlock.filter((r) => r.type === 'level').map((r) => r.level)) })).filter((x) => Number.isFinite(x.lv) && x.lv > L.level).sort((a, b) => a.lv - b.lv)[0];
    if (lv) {
      pick = lv.it;
      const need = xpForLevel(lv.lv) - L.xp;
      line = `Reach level ${lv.lv} · ${need.toLocaleString()} XP to go`;
      pct = Math.max(0, Math.min(1, (L.xp - xpForLevel(L.level)) / (xpForLevel(lv.lv) - xpForLevel(L.level))));
    }
  }
  if (!pick) { box.hidden = true; return; }
  // you in that item, the rest as you wear it now
  const cur = kitNow().choice || {};
  const kit = resolveKit({ ...cur, [pick.slot]: pick.id });
  box.innerHTML = `<div class="nx-pic">${riderSvg(kit)}</div><div class="nx-t"><small class="hub-k">Next unlock</small><b>${escapeHtml(pick.name)}<span class="hub-mu">${escapeHtml(pick.slot)}</span></b>
    <small>${escapeHtml(line)}</small><i class="xp-bar"><i style="width:${Math.round(pct * 100)}%"></i></i></div>`;
  box.dataset.slot = pick.slot;   // ([1.5.1] the card opens the kit at this slot)
  box.hidden = false;
}

// ---------- [1.0.2] your last ride (owner: "Last-ride card") ----------
async function renderLast(me) {
  const u = profiles.active?.id || 'local';
  const [rides, awards] = await Promise.all([store.listRides().catch(() => []), dataStore().getXpAwards(u).catch(() => [])]);
  if (me !== run) return;
  const box = $('hubLast');
  const S = (x) => x.summary || x;   // (a saved ride's numbers: its summary, js/recorder.js)
  const r = (rides || []).filter((x) => !x.demo && S(x).distanceM > 0).sort((a, b) => (b.startedAt || 0) - (a.startedAt || 0))[0];
  if (!r) { box.hidden = true; return; }
  const aw = (awards || []).find((a) => a.rideId === r.id);
  const pbs = (aw?.items || []).filter((i) => /\bPB\b|top time/.test(i.label || '')).length;
  const sm = S(r), time = sm.timerS ?? null, watts = sm.avgPower ?? null, climb = sm.ascentM ?? null;
  const when = r.startedAt ? new Date(r.startedAt).toLocaleDateString(undefined, { weekday: 'short', month: 'short', day: 'numeric' }) : '';
  const stat = (v, l) => `<span><b>${v}</b><small>${l}</small></span>`;
  box.innerHTML = `<div class="ls-top"><small class="hub-k">Last ride${when ? ` · ${escapeHtml(when)}` : ''}</small>${pbs ? `<em class="kom-pb">${pbs} PB${pbs === 1 ? '' : 's'}</em>` : ''}</div>
    <b class="ls-name">${escapeHtml(String(r.name || 'Ride').replace(/^Demo · /, ''))}</b>
    <div class="ls-stats">${stat(`${fmtDist(sm.distanceM, 1)}`, distUnit())}${time != null ? stat(fmtTime(time), 'time') : ''}${climb != null ? stat(fmtElev(climb).toLocaleString(), elevUnit()) : ''}${watts ? stat(Math.round(watts), 'avg W') : ''}${aw?.xp ? stat(`+${aw.xp}`, 'XP') : ''}</div>
    ${r.mode === 'route' && (r.itemId || r.name) ? `<button type="button" class="hbtn" id="lsAgain">Ride it again</button>` : ''}`;
  box.hidden = false;
  $('lsAgain')?.addEventListener('click', () => rideAgain(r));
  // [1.6.1] the recent rides behind it (the card flips open: openRecent)
  recent = (rides || []).filter((x) => !x.demo && S(x).distanceM > 0).sort((a, b) => (b.startedAt || 0) - (a.startedAt || 0)).slice(0, RECENT_N)
    .map((x) => ({ ride: x, award: (awards || []).find((a) => a.rideId === x.id) || null }));
  box.querySelector('.ls-top small').insertAdjacentHTML('beforeend', recent.length > 1 ? ' · <span class="ls-more">tap for recent rides</span>' : '');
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
  el.innerHTML = `<div class="tf-in"><div class="tf-face tf-front hub-card hub-last">${card.innerHTML}</div><div class="tf-face tf-back rr-back">
    <div class="rr-top"><b>Recent rides</b><small class="hub-mu">${recent.length} most recent</small><button type="button" class="hbtn" data-rr-close aria-label="Close">×</button></div>
    <div class="tc-row rr-row">${recent.map(rideCardHtml).join('')}</div>
    <div class="rr-act"><button type="button" class="hbtn" id="rrAll">All rides</button></div></div></div>`;
  placeEl(el, card.getBoundingClientRect());
  document.body.append(scrim, el);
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
  const it = menu.routeItems.find((x) => x.id === r.itemId) || menu.routeItems.find((x) => x.name === r.name || x.name.replace(' (built-in)', '') === r.name);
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
  const mapList = (maps || []).filter((m) => m.achievements), ids = mapList.map((m) => m.id), mapName = new Map(mapList.map((m) => [m.id, m.name]));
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
  const got = state.filter((s) => s.unlockedAt && names.has(s.achievementId)).sort((a, b) => new Date(b.unlockedAt) - new Date(a.unlockedAt));
  $('hubAchCount').textContent = total ? `${got.length} of ${total} earned` : '';
  // ([1.5.2] owner: "achievements should show a recent achievement, or a placeholder box for an unsigned in / brand new
  //  account"; then "scroll through up to 5 of the most recent" — auto-rotating, only what's earned) the feed's latest five
  //  (achievements, levels reached, kit unlocks: js/app/ach-feed.js), one at a time; none yet: the next goal, greyed
  const [awards, seen] = await Promise.all([dataStore().getXpAwards ? dataStore().getXpAwards(u).catch(() => []) : [], Promise.resolve(kitSeen(u))]);
  if (me !== run) return;
  const feed = buildFeed({ state, defs: names, levels: levelTimes(awards), seen }).slice(0, ACH_CARD.n);
  const card = (n, sub, extra = '', cls = '') => {
    const ic = n.kind === 'kit' && n.item ? `<span class="ach-ic kit" style="background:${swatchCss(n.item)}"></span>` : `<span class="ach-ic">${ACH_ICONS[n.icon] || ACH_ICONS.medal}</span>`;
    return `<div class="ach-card${cls}">${ic}<span><b>${escapeHtml(n.name)}</b><span>${escapeHtml(n.description || '')}</span><small>${escapeHtml(sub)}</small>${extra}</span></div>`;
  };
  const box = $('hubAchList');
  box.classList.remove('rotating', 'paused');
  if (feed.length) {
    box.innerHTML = `<div class="ach-rot">${feed.map((n, i) => `<div class="ach-slide${i ? '' : ' on'}">${card(n, [n.kind === 'level' ? 'Level reached' : n.kind === 'kit' ? 'Kit unlocked' : '', ago(n.at), n.place].filter(Boolean).join(' · '))}</div>`).join('')}</div>`
      + (feed.length > 1 ? `<div class="ach-dots" aria-hidden="true">${feed.map((_, i) => `<i class="${i ? '' : 'on'}"></i>`).join('')}</div>` : '');
    if (feed.length > 1) {
      // (a CSS animation turns them — no timer: each slide and dot in its turn, ACH_CARD.everyS apiece; paused while
      //  hovered, and for a while after a touch)
      rotStyle(feed.length);
      const rot = box.querySelector('.ach-rot'), dots = box.querySelector('.ach-dots');
      for (const el of [...rot.children, ...dots.children]) el.style.animation = '';
      [...rot.children].forEach((el, i) => { el.style.animation = `achRot${feed.length} ${feed.length * ACH_CARD.everyS}s ${i * ACH_CARD.everyS}s infinite`; });
      [...dots.children].forEach((el, i) => { el.style.animation = `achDot${feed.length} ${feed.length * ACH_CARD.everyS}s ${i * ACH_CARD.everyS}s infinite`; });
      box.classList.add('rotating');
      box.ontouchstart = () => { box.classList.add('paused'); clearTimeout(box._resume); box._resume = setTimeout(() => box.classList.remove('paused'), ACH_CARD.pauseS * 1000); };
    }
  } else {
    const g = await nextGoal().catch(() => null);
    if (me !== run) return;
    box.innerHTML = g ? card({ name: g.name, description: g.description, icon: g.icon }, `Next goal · ${g.progress}`, `<i class="ach-bar"><i style="width:${Math.round(g.pct * 100)}%"></i></i>`, ' todo')
      : card({ name: 'Your first achievement', description: 'Ride a route to earn your first' }, 'Next goal', '', ' todo');
  }
}

document.addEventListener('bf:home', () => { if (view === 'home') renderHome(); });
setView('home');
