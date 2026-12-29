// The menu's screens ([home, 14 Dec 2026]; [home, 29 Dec 2026] the owner's mock: claude/home-rider-page-mock-2026-12-29.md):
//   home      today's ride (js/app/today.js), Routes · Races · Workouts, then the passport and rows of routes
//             (js/app/home-rows.js): it scrolls, and never has to be scrolled to ride
//   rider     you, behind the avatar: your level, kit, achievements and rides; Edit is the profile
//   workouts  js/app/workouts-view.js      routes  today's globe, place panel and preview      races  js/app/races-view.js
// The view is #setup's data-view (css/style.css shows and hides the parts); the header's logo goes home and a breadcrumb
// says where you are. Devices, avatar and settings are in the header everywhere.
// (Part of the app: js/app.js imports every module in js/app/.)
import { dataStore } from '../data/index.js';
import * as store from '../store.js';   // [1.0.1] your last route (the Routes card's live line)
import { levelFor } from '../xp.js';
import { KIT_ITEMS } from '../kit/catalog.js';
import { $, profiles, settings, imperial, escapeHtml, toast, fmtDist, distUnit, fmtElev, elevUnit, fmtTime, inUnits } from './core.js';
import { setRoutePicked } from './route-loading.js';
import { showPane } from './route-options.js';
import { kitNow, swatchCss, kitSnapshot, kitSeen } from './kit-ui.js';
import { ACH_ICONS } from './ach-toast.js';   // [1.5.2]
import { buildFeed, levelTimes, catOf } from './ach-feed.js';
import { paintAvatar } from './country-flags.js';
import { nextGoals } from './general-ui.js';
import { flipDialog, flipView } from './flip.js';   // [1.30.0] a card opens by turning over
import { factOf, drawRowTraces } from './route-browser.js';
import { openProfile } from './profiles-ui.js';
import { goLabel } from './ach-go.js';   // [1.28.0] a goal opens what earns it
import { loadAchievementsDoc, segmentMaps, startedGoals } from './segments-ui.js';
/** [1.28.0] the rider page's achievements: the latest earned, then the goals nearest done. */
export const ACH_CARD = { earned: 5, goals: 5 };

const VIEWS = ['home', 'rider', 'workouts', 'routes', 'races'];
const CRUMB = { rider: 'Rider', workouts: 'Workouts', routes: 'Routes', races: 'Races' };
let view = 'home';
const listeners = new Set();
export const currentView = () => view;
/** Call fn(view) whenever the view changes. */
export const onView = (fn) => listeners.add(fn);

export function setView(v) {
  view = VIEWS.includes(v) ? v : 'home';
  $('setup').dataset.view = view;
  $('crumb').hidden = $('backHome').hidden = view === 'home';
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
  if (view === 'rider') renderRider();
  scrollTo({ top: 0 }); overPicture();
}

// on a phone the header lies over today's picture until it has scrolled away (css/style.css: the same width)
const phone = typeof matchMedia === 'function' ? matchMedia('(max-width: 640px)') : { matches: false };
phone.addEventListener?.('change', () => overPicture());
function overPicture() { document.querySelector('#setup > header').classList.toggle('over', phone.matches && view === 'home' && (document.querySelector('#hubCont .td-slide:not([inert]) .td-say')?.getBoundingClientRect().top ?? 99) > 72); }   // (or until its words would run under it)
addEventListener('scroll', overPicture, { passive: true });
for (const id of ['homeLink', 'backHome']) $(id).addEventListener('click', () => setView('home'));
$('hub').addEventListener('click', (e) => {
  const m = e.target.closest('.hub-mode[data-view]');
  if (m) flipView(m, () => setView(m.dataset.view));
});
// (the cards open the dialogs the header's buttons open)
const press = (id) => () => $(id)?.click();
// [1.5.2] (owner: "the “create your profile” button in the setup profile box to be “sign-in”. This then opens the sign-in/
//  create account options") signed out with no profile yet: Sign in (the account dialog, which also offers a profile on
//  this device only); otherwise Edit profile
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
$('profileBtn').addEventListener('click', () => setView('rider'));
$('hpEdit').addEventListener('click', () => openProfile());
// "Test your FTP": the test, on the road it suits (js/app/workouts-view.js)
$('hpFtp').addEventListener('click', async () => { $('profileDlg').close(); setView('workouts'); (await import('./workouts-view.js')).openWorkout('ftp'); });

// ---------- the rider page ----------
const initials = (n) => (String(n || '').trim().split(/\s+/).map((w) => w[0]).join('').slice(0, 2) || '?').toUpperCase();
const fmtXp = (n) => Math.round(n).toLocaleString('en-US');
let run = 0;
export async function renderRider() {
  const me = ++run, p = profiles.active;
  paintAvatar($('hpAvatar'), p, initials(p.name));   // [1.6.1] your flag, else your initials
  $('hpName').textContent = p.name?.trim() || 'Rider';
  const kg = Number(p.weightKg) || settings.riderKg;
  const facts = `${imperial() ? `${Math.round(kg * 2.20462)} lb` : `${Math.round(kg)} kg`} · FTP ${p.ftp ?? settings.ftp} W`;
  // level and XP
  let L = null;
  try { L = levelFor((await dataStore().getXp(p.id || 'local')).xp); } catch { L = levelFor(0); }
  if (me !== run) return;
  $('hpFacts').textContent = facts;
  $('hpXp').hidden = !(L.xp > 0);   // ([menu clean-up, 29 Dec 2026] nothing at zero)
  $('hpXpBar').style.width = `${Math.round(L.progress * 100)}%`;
  $('hpXpText').textContent = L.to != null ? `Level ${L.level} · ${fmtXp(L.xp - L.from)} of ${fmtXp(L.to - L.from)} XP` : `Level ${L.level} · ${fmtXp(L.xp)} XP`;
  // kit
  const k = kitNow();
  if (k.jersey) { $('hubKitSw').style.background = swatchCss(k.jersey); $('hubKitName').textContent = [k.jersey.name, KIT_ITEMS.find((i) => i.id === k.choice.bike)?.name].filter(Boolean).join(' · '); }
  $('hubKitSum').textContent = k.earned ? `${k.earned} of ${k.total} items earned` : '';
  kitSnapshot(640, 520).then((url) => {   // ([1.5.2] your rider in your kit: a 3D still, made once per kit)
    if (me !== run || !url) return;
    const box = $('hubKitPic'); let img = box.querySelector('img');
    if (!img) { img = document.createElement('img'); img.alt = 'Your rider in your kit'; box.prepend(img); }
    if (img.src !== url) img.src = url;
    box.classList.add('has-pic');
  });
  renderAchCard(me);
  renderRides(me);
}

// ---------- your rides: a row of them, the newest first ----------
export const RECENT_N = 8;
const itemOf = (r, items) => items.find((x) => x.id === r.itemId) || items.find((x) => x.name === r.name || x.name.replace(' (built-in)', '') === r.name);   // (an older ride by its name)
const when = (t) => (t ? new Date(t).toLocaleDateString(undefined, { month: 'short', day: 'numeric' }) : '');
function rideCardHtml(r, aw, it) {
  const sm = r.summary || r, f = it && factOf(it), n = (aw?.items || []).filter((i) => i.kind === 'achievement').length, pbs = (aw?.items || []).filter((i) => /\bPB\b|top time/.test(i.label || '')).length;
  const nums = [`${fmtDist(sm.distanceM, 1)} ${distUnit()}`, sm.timerS != null ? fmtTime(sm.timerS) : '', sm.avgPower ? `${Math.round(sm.avgPower)} W` : '', sm.ascentM != null ? `${Math.round(fmtElev(sm.ascentM)).toLocaleString()} ${elevUnit()}` : ''].filter(Boolean);
  const got = [aw?.xp ? `+${aw.xp} XP` : '', pbs ? `${pbs} PB${pbs === 1 ? '' : 's'}` : '', n ? `${n} achievement${n === 1 ? '' : 's'}` : ''].filter(Boolean);
  const pic = f?.pic ? `<img src="${escapeHtml(f.pic)}" alt="" loading="lazy" decoding="async">` : it ? `<canvas data-trace="${escapeHtml(it.id)}" aria-hidden="true"></canvas>` : '<span class="h-nopic" aria-hidden="true"></span>';
  return `<button type="button" class="h-card" data-ride="${escapeHtml(String(r.id))}">${pic}<b>${escapeHtml(String(r.name || 'Ride').replace(/^Demo · /, ''))}</b><small>${escapeHtml(when(r.startedAt))}</small><small>${nums.join(' · ')}</small>${got.length ? `<small class="got">${got.join(' · ')}</small>` : ''}</button>`;
}
let recent = [];
async function renderRides(me) {
  const u = profiles.active?.id || 'local';
  const [rides, awards, { routeItems }] = await Promise.all([store.listRides().catch(() => []), dataStore().getXpAwards(u).catch(() => []), import('./routes-menu.js')]);
  if (me !== run) return;
  recent = (rides || []).filter((x) => !x.demo && profiles.ownerOf(x) === u && (x.summary || x).distanceM > 0).sort((a, b) => (b.startedAt || 0) - (a.startedAt || 0)).slice(0, RECENT_N);
  $('hubRides').hidden = !recent.length;
  const html = recent.map((r) => rideCardHtml(r, (awards || []).find((a) => a.rideId === r.id), itemOf(r, routeItems))).join('');
  if ($('ridesRow').dataset.html !== html) { $('ridesRow').innerHTML = html; $('ridesRow').dataset.html = html; drawRowTraces($('ridesRow')); }
}
$('ridesAll').addEventListener('click', async () => (await import('./summary.js')).openHistory());
$('ridesRow').addEventListener('click', async (e) => {   // (its route's card: ride it again)
  const b = e.target.closest('[data-ride]'), r = b && recent.find((x) => String(x.id) === b.dataset.ride); if (!r) return;
  const [{ routeItems }, { openCard, once }, { openHistory }] = await Promise.all([import('./routes-menu.js'), import('./route-card.js'), import('./summary.js')]), it = itemOf(r, routeItems);
  if (it) openCard(once(factOf(it))); else openHistory();
});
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
  // ([menu clean-up, 29 Dec 2026] owner: hidden until something's earned; a saved ride is a start too)
  const begun = state.some((s) => s.unlockedAt) || kitNow().earned > 0 || (await store.listRides().catch(() => [])).some((r) => !r.demo && profiles.ownerOf(r) === u);
  if (me !== run) return;
  $('hubAch').hidden = !begun;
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
let achHtml = '';
function drawAchRow(cards) { const html = cards.map((c) => `<li>${c}</li>`).join(''); if (html !== achHtml) $('hubAchList').innerHTML = `<ul class="ach-row">${achHtml = html}</ul>`; }

// [1.30.0] (asked several times over while the page starts: drawn once, when they've all asked)
let soon = 0;
const homeSoon = () => { if (view === 'rider' && !soon) soon = setTimeout(() => { soon = 0; if (view === 'rider') renderRider(); }, 30); };
document.addEventListener('bf:home', homeSoon);
document.addEventListener('bf:routes', homeSoon);
document.addEventListener('bf:synced', homeSoon);
setView('home');
