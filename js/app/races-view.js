// The Races section ([home, 14 Dec 2026], owner: "Within races, now users can select from the existing tours, single-route
// race, or create their own tour (1-4 stages)"). Opened from the home screen (js/app/home.js).
//   Single race   pick a route (the catalog's routes and the cities' preset routes), the field (riders, free-for-all or
//                 teams, difficulty), Start: the route is previewed as the Routes menu would, the race armed
//                 (js/app/race-ui.js armRace) and the ride started.
//   Tours, Create a tour   stage races (PR B).
// (Part of the app: js/app.js imports every module in js/app/.)
import { DIFFICULTY } from '../race/field.js';
import { raceXp } from '../xp.js';
import { $, settings, trainer, fmtDist, distUnit, fmtElev, elevUnit, escapeHtml, toast } from './core.js';
import { routeItems, setSelectedRouteId } from './routes-menu.js';
import { previewSelectedRoute, previewRoute } from './route-loading.js';
import { showPane, setRaceStart } from './route-options.js';
import { raceSetup, setRaceSetup, armRace, raceable, setStageContext, currentRace } from './race-ui.js';
import { PAIR_LABEL } from './devices.js';   // [1.6.2]
import { routeFacts, newFilters, filterBarHtml, bindFilterBar, applyFilters, rowHtml, drawRowTraces } from './route-browser.js';   // [1.1.0]
import { onView } from './home.js';

// ---------- tabs ----------
let tab = 'tours';   // ([home, 14 Dec] PR B: the tours first)
function showTab(t) {
  tab = t;
  for (const b of document.querySelectorAll('[data-rtab]')) { const on = b.dataset.rtab === t; b.classList.toggle('on', on); b.setAttribute('aria-selected', String(on)); }
  for (const p of document.querySelectorAll('[data-rpane]')) p.hidden = p.dataset.rpane !== t;
  for (const fn of tabListeners) { try { fn(t); } catch { /* (a pane's own redraw) */ } }
  document.dispatchEvent(new (document.defaultView?.Event || Event)('bf:race-tab'));   // ([globe] js/app/globe-menu.js)
}
const tabListeners = new Set();
/** (PR B's tours and builder draw themselves when their tab opens.) */
export const onRaceTab = (fn) => tabListeners.add(fn);
export { showTab };
document.querySelector('.rv-tabs').addEventListener('click', (e) => { const b = e.target.closest('[data-rtab]'); if (b) showTab(b.dataset.rtab); });

// ---------- the routes a race can run on ----------
// ([1.1.0] the facts are the shared route browser's: js/app/route-browser.js)
export const raceRoutes = routeFacts;

// ---------- Single race ----------
let picked = null;
const rf = newFilters();   // ([1.1.0] the single race's filters: Length, Terrain, Region, Sort, search)
function renderRoutes({ keepFocus = false } = {}) {
  const list = raceRoutes();
  if (!picked || !list.some((r) => r.id === picked)) picked = list.find((r) => r.item.routeId === 'picodeaguila')?.id || list[0]?.id || null;
  const shown = applyFilters(list, rf);
  if (!keepFocus) $('rvFilter').innerHTML = filterBarHtml(rf, { search: true, sortDefault: 'By place' });
  let html = '', last = null;
  for (const r of shown) {
    if (rf.sort === 'default' && r.group !== last) { html += `<li class="rb-group">${escapeHtml(r.group)}</li>`; last = r.group; }
    html += rowHtml(r, { on: r.id === picked, attrs: 'role="option"', laps: r.item.raceLaps || 1 });
  }
  $('rvRoutes').innerHTML = html || '<li class="rb-none">No route matches. <button type="button" class="link" data-rb-clear>Clear the filters</button></li>';
  drawRowTraces($('rvRoutes'));
  renderField();
}
$('rvRoutes').addEventListener('click', (e) => {
  if (e.target.closest('[data-rb-clear]')) { Object.assign(rf, newFilters()); renderRoutes(); return; }
  const b = e.target.closest('button[data-id]'); if (!b) return; picked = b.dataset.id; renderRoutes();
});
bindFilterBar($('rvFilter'), rf, (o) => renderRoutes(o || {}));

const seg = (name, list, on) => `<div class="seg" data-set="${name}" role="group">${list.map(([v, label]) => `<button type="button" data-v="${v}" class="${v === on ? 'on' : ''}">${label}</button>`).join('')}</div>`;
/** The field's controls (shared with PR B's tours and builder: `title`, `startLabel`). */
export function fieldHtml({ startLabel, xpLine = true } = {}) {
  const r = raceSetup(), avg = Math.round(settings.ftp * DIFFICULTY[r.difficulty].mult);
  const win = Math.round(raceXp(1, r.size, r.difficulty));
  return `<h3>Field</h3>
    <div><label class="lab" for="rvSize">Riders: <b id="rvSizeOut">${r.size}</b> (you included)</label><input type="range" id="rvSize" min="5" max="40" step="1" value="${r.size}"></div>
    <div><span class="lab">Kind</span>${seg('mode', [['ffa', 'Free-for-all'], ['teams', 'Teams']], r.mode)}</div>
    <div><span class="lab">Difficulty</span>${seg('difficulty', [['easy', 'Easy'], ['medium', 'Medium'], ['hard', 'Hard']], r.difficulty)}</div>
    ${r.mode === 'teams' ? `<div><span class="lab">Team plan</span>${seg('plan', [['protect', 'Protect the leader'], ['sprint', 'Sprint'], ['breakaway', 'Breakaway'], ['climber', 'Climber']], r.plan)}</div>
    <div><span class="lab">Your role</span>${seg('role', [['leader', 'Leader'], ['domestique', 'Domestique']], r.role)}</div>
    <div class="rv-calls">In the race: <kbd>1</kbd> Attack · <kbd>2</kbd> Chase · <kbd>3</kbd> Pull · <kbd>4</kbd> Sit in<br>On the Zwift Ride: B attack · ▼ chase · ▲ pull · Z sit in</div>` : ''}
    <p class="rv-note">${r.size - 1} riders averaging <b>${avg} W</b> (${Math.round(DIFFICULTY[r.difficulty].mult * 100)}% of your ${settings.ftp} W FTP). The field adapts to your form in the first 5 minutes.${r.mode === 'teams' ? ' Teams are even.' : ''} Drafting saves you watts.</p>
    ${xpLine ? `<div class="rv-xp"><span>Win on ${DIFFICULTY[r.difficulty].label}</span><b>+${win} XP</b></div>` : ''}
    ${startLabel ? `<button type="button" class="primary start" id="rvStart" ${trainer.connected ? '' : 'data-pair'}>${trainer.connected ? escapeHtml(startLabel) : PAIR_LABEL}</button>` : ''}`;
}
export function bindField(el, redraw) {
  el.addEventListener('click', (e) => {
    const b = e.target.closest('[data-set] button[data-v]');
    if (!b) return;
    setRaceSetup({ [b.parentElement.dataset.set]: b.dataset.v });
    redraw();
  });
  el.addEventListener('input', (e) => { if (e.target.id === 'rvSize') { const o = el.querySelector('#rvSizeOut'); if (o) o.textContent = e.target.value; } });
  el.addEventListener('change', (e) => { if (e.target.id === 'rvSize') { setRaceSetup({ size: Number(e.target.value) }); redraw(); } });
}
function renderField() {
  const r = raceRoutes().find((x) => x.id === picked);
  $('rvField').innerHTML = fieldHtml({ startLabel: r ? `Start race: ${r.name}` : 'Pick a route' });
}
bindField($('rvField'), renderField);

/** Start a race on a route item: previewed as the Routes menu would, armed, ridden. */
export async function startRaceOn(itemId, { startM = 0, laps = 1, lengthM = null } = {}) {
  setRaceStart({ offsetM: startM, laps, lengthM });
  setSelectedRouteId(itemId);
  showPane('route');
  await previewSelectedRoute();
  if (!previewRoute || !raceable(previewRoute)) { toast('Races need a route with a course'); return false; }
  armRace(true);
  const { startRide } = await import('./ride-screen.js');
  await startRide();
  return true;
}
$('rvField').addEventListener('click', (e) => { if (e.target.closest('#rvStart') && picked) { setStageContext(null); startRaceOn(picked, { laps: raceRoutes().find((r) => r.id === picked)?.item.raceLaps || 1 }); } });

onView((v) => { if (v === 'races') { renderRoutes(); showTab(tab); } else if (!currentRace()) setRaceStart(null); });   // (Routes and Workouts: your own start and length again)
// (the trainer pairing changes the Start button)
let devOn = null;
document.addEventListener('bf:devices', () => { if (trainer.connected === devOn) return; devOn = trainer.connected; if ($('setup').dataset.view === 'races' && tab === 'single') renderField(); });
