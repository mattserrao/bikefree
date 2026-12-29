// The workout list: built-in and your own .zwo / .erg files.
// (Part of the app: js/app.js imports every module in js/app/.)
import * as store from '../store.js';
import { parseWorkout, BUILT_IN_WORKOUTS, targetWatts, markFtpTest } from '../workout.js';
import { $, log, settings, fmtTime, escapeHtml, fmtDist, distUnit } from './core.js';
import { renderPreview } from './preview.js';
import { drawThumbs } from './routes-menu.js';
import { closeMenus, previewRoute } from './route-loading.js';
import { drawWorkout } from '../views.js';
import { workoutReach, chosen } from './route-options.js';
import { raceSetup } from './race-ui.js';
import { practiceOn, renderPracticeOpt } from './practice-ui.js';   // [1.6.0] Team Practice
document.addEventListener('bf:practice', () => renderPreview());

// ---------- Workouts ----------
let workoutItems = [];
let previewWorkout = null;
let selectedWorkoutId = null;
const workoutCache = new Map();

function parseWorkoutItem(item) {
  if (!workoutCache.has(item.id)) {
    const w = parseWorkout(item.text, item.filename || '');
    if (!w.name || w.name === 'Workout') w.name = item.name.replace(' (built-in)', '');
    if (item.ftpTest) markFtpTest(w);
    workoutCache.set(item.id, w);
  }
  return workoutCache.get(item.id);
}

async function refreshWorkoutList(selectId) {
  const builtins = BUILT_IN_WORKOUTS.map((b) => ({ ...b, kind: 'workout', name: `${parseWorkout(b.text).name} (built-in)` }));
  workoutItems = [...builtins, ...(await store.listLibrary('workout').catch(() => []))];
  if (selectId || !workoutItems.some((w) => w.id === selectedWorkoutId)) selectedWorkoutId = selectId || workoutItems[0].id;
  renderWorkoutList();
  previewSelectedWorkout();
  document.dispatchEvent(new (document.defaultView?.CustomEvent || CustomEvent)('bf:workouts', { detail: { added: selectId || null } }));   // [home, 29 Dec 2026] the Workouts page
}
/** Every workout that can be read: its item and, as `w`, the workout. */
const workoutsNow = () => workoutItems.flatMap((it) => { try { return [{ ...it, w: parseWorkoutItem(it) }]; } catch { return []; } });
async function removeWorkout(id) { await store.deleteLibraryItem(id); workoutCache.delete(id); if (selectedWorkoutId === id) selectedWorkoutId = null; await refreshWorkoutList(); }

function renderWorkoutList() {
  $('workoutList').innerHTML = workoutItems.map((it) => {
    let w = null;
    try { w = parseWorkoutItem(it); } catch { /* shown as unreadable */ }
    return `<button class="wrow ${it.id === selectedWorkoutId ? 'on' : ''}" data-id="${it.id}">
      <span><b>${escapeHtml(w ? w.name : it.name)}</b><span class="rsub">${w ? `${fmtTime(w.duration)}${it.id.startsWith('builtin') ? ' · built-in' : ''}` : 'Could not read this file'}</span></span>
      <canvas></canvas></button>`;
  }).join('');
  drawThumbs();
}
$('workoutList').addEventListener('click', (e) => {
  const row = e.target.closest('.wrow');
  if (!row) return;
  selectedWorkoutId = row.dataset.id;
  for (const r of $('workoutList').children) r.classList.toggle('on', r === row);
  previewSelectedWorkout();
  if (previewWorkout) { routeWorkout = previewWorkout; $('wkPick').hidden = true; renderPreview(); }   // [workouts on routes] chosen for the route
});

// ---------- [workouts on routes, 14 Dec 2026] a workout as an option on a route ----------
// (owner: "Should this be an option once you click a route?" — yes) The route preview's "Ride a workout" opens the list;
// a pick rides on the route (js/session.js setRouteWorkout): the trainer holds its watts, the route is the scenery. The
// home screen's Workouts card and the Routes view's Workouts tab are gone.
let routeWorkout = null;
const routeWorkoutNow = () => routeWorkout;
function setRouteWorkout(w) { routeWorkout = w || null; renderPreview(); }
/** Pick a workout by its id for the route (the profile card's "Test your FTP": the FTP test). */
async function chooseWorkout(match) {
  if (!workoutItems.length) await refreshWorkoutList();
  const item = workoutItems.find((it) => (typeof match === 'function' ? match(it) : it.id === match));
  if (!item) return null;
  selectedWorkoutId = item.id;
  renderWorkoutList();
  previewSelectedWorkout();
  routeWorkout = previewWorkout;
  renderPreview();
  return routeWorkout;
}
$('wkOpen').addEventListener('click', () => { $('wkPick').hidden = !$('wkPick').hidden; if (!$('wkPick').hidden) drawThumbs(); });
$('wkClose').addEventListener('click', () => { $('wkPick').hidden = true; });
$('wkChosen').addEventListener('click', (e) => {
  if (e.target.closest('[data-wk-change]')) { $('wkPick').hidden = false; drawThumbs(); }
  if (e.target.closest('[data-wk-clear]')) { $('wkPick').hidden = true; setRouteWorkout(null); }
});
/** The route preview's workout line (called from renderPreview on a route): the chosen workout, its chart and how far it goes. */
function renderRouteWorkout(r) {
  const box = $('pvWk'), w = routeWorkout, chart = $('pvWkChart');
  const show = chosen === 'route' && !!r && !r.endless && !practiceOn(r);   // ([1.6.0] a team practice rides without one)
  renderPracticeOpt(chosen === 'route' ? r : null);
  box.hidden = !show;
  if (!show) return;
  $('wkOpen').hidden = !!w;
  $('wkChosen').hidden = !w;
  chart.hidden = !w;
  document.querySelector('.pacer-opt')?.classList.toggle('off-wk', !!w);
  if (!w) return;
  const st = workoutStats(w), avgW = w.duration ? (st.kj * 1000) / w.duration : 0;
  const reach = workoutReach(r, w, avgW), km = `about ${fmtDist(reach.distM, 1)} ${distUnit()} on this route`;
  const past = reach.distM > reach.legM + 50 ? (reach.p2p ? ', then it turns and rides back' : ', then laps') : '';
  $('wkChosen').innerHTML = `<div class="wk-line"><span class="wk-k">Workout</span><b>${escapeHtml(w.name)}</b></div>
    <div class="wk-sub">${fmtTime(w.duration)} · ${km}${past} · the trainer holds the watts (ERG), the pacer is off</div>
    <div class="wk-acts"><button type="button" class="link" data-wk-change>Change</button><button type="button" class="link" data-wk-clear>Ride without a workout</button></div>`;
  drawWorkout(chart, w, 0, settings.ftp, 1);
}
/** What Start rides on a route: the chosen workout (never in a race). */
const workoutForStart = () => (routeWorkout && !raceSetup().on && !practiceOn() ? routeWorkout : null);   // ([1.6.0] nor in a team practice)

function previewSelectedWorkout() {
  const item = workoutItems.find((w) => w.id === selectedWorkoutId);
  $('workoutDelete').hidden = !item || item.id.startsWith('builtin');
  if (!item) return;
  try {
    previewWorkout = parseWorkoutItem(item);
  } catch (err) {
    previewWorkout = null;
    log('app', `Could not read workout: ${err.message}`, 'error');
    return;
  }
  renderPreview();
}

function workoutStats(w) {
  let work = 0, maxW = 0;
  for (const s of w.segments) {
    if (s.kind !== 'erg') continue;
    work += targetWatts(s, s.start + s.duration / 2, settings.ftp) * s.duration;
    maxW = Math.max(maxW, targetWatts(s, s.start, settings.ftp), targetWatts(s, s.start + s.duration, settings.ftp));
  }
  return { kj: Math.round(work / 1000), maxW };
}

$('workoutDelete').addEventListener('click', async () => {
  closeMenus();
  const id = selectedWorkoutId;
  if (!id || id.startsWith('builtin') || !confirm('Remove this workout from your library?')) return;
  await store.deleteLibraryItem(id);
  workoutCache.delete(id);
  selectedWorkoutId = null;
  await refreshWorkoutList();
});
$('workoutFile').addEventListener('change', async (e) => {
  closeMenus();
  const file = e.target.files[0];
  e.target.value = '';
  if (!file) return;
  try {
    const text = await file.text();
    const w = parseWorkout(text, file.name);
    const name = w.name && w.name !== 'Workout' ? w.name : file.name.replace(/\.\w+$/, '');
    const id = `workout-${Date.now()}`;
    await store.saveLibraryItem({ id, kind: 'workout', name, text, filename: file.name });
    log('app', `Loaded workout ${name}`, 'ok');
    await refreshWorkoutList(id);
  } catch (err) {
    log('app', `Could not load workout: ${err.message}`, 'error');
  }
});

export { workoutsNow, removeWorkout, previewWorkout, workoutCache, refreshWorkoutList, renderWorkoutList, workoutStats, routeWorkoutNow, setRouteWorkout, chooseWorkout, renderRouteWorkout, workoutForStart };
