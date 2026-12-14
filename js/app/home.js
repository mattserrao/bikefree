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
import { dataStore } from '../data/index.js';
import * as store from '../store.js';   // [1.0.1] your last route (the Routes card's live line)
import { levelFor } from '../xp.js';
import { $, profiles, settings, imperial, escapeHtml, toast } from './core.js';
import { chooseWorkout } from './workouts-ui.js';   // [workouts on routes]
import { setRoutePicked } from './route-loading.js';
import { showPane } from './route-options.js';
import { kitNow, swatchCss } from './kit-ui.js';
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
  document.dispatchEvent(new (document.defaultView?.CustomEvent || CustomEvent)('bf:view', { detail: view }));   // ([1.0.2] the menu's own modules: no import of this one)
  if (view === 'home') renderHome();
  scrollTo({ top: 0 });
}

$('homeLink').addEventListener('click', () => setView('home'));
$('hub').addEventListener('click', (e) => {
  const m = e.target.closest('.hub-mode[data-view]');
  if (m) setView(m.dataset.view);
});
// (the cards open the dialogs the header's buttons open)
const press = (id) => () => $(id)?.click();
$('hpEdit').addEventListener('click', press('profileBtn'));
$('hpHistory').addEventListener('click', press('historyBtn'));
$('hubAchAll').addEventListener('click', press('achBtn'));
$('hubKitBtn').addEventListener('click', press('pdKit'));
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
  $('hpAvatar').textContent = initials(p.name);
  $('hpName').textContent = p.name?.trim() || 'Set up profile';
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
  if (k.jersey) { $('hubKitSw').style.background = swatchCss(k.jersey); $('hubKitName').textContent = k.jersey.name; }
  $('hubKitSum').textContent = `${k.earned} of ${k.total} items earned`;
  renderAchCard(me);
  renderLive(me);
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
  for (const d of docs) for (const a of d?.achievements || []) { names.set(a.id, { name: a.name, map: d.map === 'general' ? 'General' : mapName.get(d.map) || d.name || d.map }); total++; }
  const got = state.filter((s) => s.unlockedAt && names.has(s.achievementId)).sort((a, b) => new Date(b.unlockedAt) - new Date(a.unlockedAt));
  $('hubAchCount').textContent = total ? `${got.length} of ${total} earned` : '';
  $('hubAchList').innerHTML = got.slice(0, 3).map((s) => {
    const n = names.get(s.achievementId);
    return `<li><b>${escapeHtml(n.name)}</b><small>${escapeHtml(String(n.map || ''))}</small></li>`;
  }).join('') || '<li class="hub-mu">Ride a route to earn your first</li>';
}

document.addEventListener('bf:home', () => { if (view === 'home') renderHome(); });
setView('home');
