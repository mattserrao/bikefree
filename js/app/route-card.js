// [home, 29 Dec 2026] A route on a card (owner's mock, claude/home-rider-page-mock-2026-12-29.md): its picture, its climbing
// profile, time, distance and climb, and Ride. From today's picture and from the rows of the home screen (js/app/today.js,
// js/app/home-rows.js); Options is the route's page. rideNow: straight onto the road, for a card's Ride.
// (Part of the app: js/app.js imports every module in js/app/.)
import { $, session, trainer, toast, escapeHtml, fmtDist, distUnit, fmtElev, elevUnit } from './core.js';
import { gradesOf } from '../route-effort.js';
import { isPointToPoint } from '../gpx.js';
import { toLapLine } from '../route-plan.js';
import { minutesOf } from './route-browser.js';
import { setSelectedRouteId } from './routes-menu.js';
import { previewRoute, previewSelectedRoute } from './route-loading.js';
import { showPane, setRaceStart, fmtPlanTime } from './route-options.js';
import { setRouteWorkout, routeWorkoutNow } from './workouts-ui.js';
import { armRace, setStageContext } from './race-ui.js';
import { velo } from './velo-choice.js';

/** A route's climbing profile, filled, from its packed grades (no route loaded); `toM`: only that far. */
export function profileSvg(f, toM = null, cls = 'td-prof') {
  if (!f.profile) return '';
  const g = gradesOf(f.profile), ele = [0];
  for (const x of g) ele.push(ele[ele.length - 1] + x);
  const end = (ele.length - 1) * (toM ? Math.min(1, toM / (f.km * 1000)) : 1), n = 80, pts = Array.from({ length: n + 1 }, (_, i) => ele[Math.round((i / n) * end)]);
  const lo = Math.min(...pts), hi = Math.max(lo + 30, ...pts), d = pts.map((e, i) => `${i * 5},${(56 - ((e - lo) / (hi - lo)) * 50).toFixed(1)}`).join(' L');
  return `<svg class="${cls}" viewBox="0 0 400 60" preserveAspectRatio="none" aria-hidden="true"><path d="M0,60 L${d} L400,60 Z"/></svg>`;
}
/** A ride's numbers: about how long, how far, how much climbing. `x`: { f, laps, min, cutM }. */
export function rideNums(x) {
  const { f } = x, m = x.cutM || f.km * 1000 * (x.laps || 1), climb = (f.climb || 0) * (x.cutM ? x.cutM / (f.km * 1000) : x.laps || 1);
  return [x.min != null ? `~${fmtPlanTime(x.min * 60)}` : '', x.laps > 1 ? `${x.laps} laps` : '', `${fmtDist(m, 1)} ${distUnit()}`, `${Math.round(fmtElev(climb)).toLocaleString()} ${elevUnit()}`].filter(Boolean).map((t) => `<span>${t}</span>`).join('');
}
export const once = (f) => ({ f, laps: 1, min: minutesOf(f), cutM: null });
export const goBtn = (attrs) => `<button type="button" class="go" ${attrs} ${trainer.connected ? '' : 'data-pair'}>${trainer.connected ? 'Ride' : 'Pair trainer'}</button>`;

const dlg = $('routeDlg');
let shown = null;
function draw() {
  const { f } = shown;
  dlg.innerHTML = `<div class="rc-pic">${f.pic ? `<img src="${escapeHtml(f.pic)}" alt="">` : ''}${profileSvg(f, shown.cutM)}<button type="button" class="dlg-x" data-close aria-label="Close">×</button></div>
    <div class="rc-bd"><div><h2>${escapeHtml(f.name)}</h2>${f.where ? `<p>${escapeHtml(f.where)}</p>` : ''}</div><div class="nums">${rideNums(shown)}</div>
    <div class="rc-act">${goBtn('data-card-ride data-first')}<button type="button" class="quiet" data-card-more>Options</button></div></div>`;
}
/** Open a route's card. `x`: a suggestion { f, laps, min, cutM }, or `once(f)`. */
export function openCard(x) { shown = x; draw(); if (!dlg.open) dlg.showModal(); }
dlg.addEventListener('click', async (e) => {
  if (e.target === dlg || e.target.closest('[data-close]')) { dlg.close(); return; }
  const x = shown;
  if (e.target.closest('[data-card-ride]')) { dlg.close(); rideNow(x); }
  else if (e.target.closest('[data-card-more]')) { dlg.close(); (await import('./home.js')).openRoute(x.f.item); }
});
document.addEventListener('bf:devices', () => { if (dlg.open && dlg.querySelector('[data-card-ride]')?.hasAttribute('data-pair') === trainer.connected) draw(); });

/** Straight onto the road: from the route's start to a finish line (the whole route, the laps, or the part that fits); with a
 *  `workout`, round and round (or there and back) until the workout ends; `event`: one of the velodrome's (js/velodrome/laps.js). */
let starting = false, own = null;   // (own: the workout this put on the route, taken off it again once that ride is over)
document.addEventListener('bf:ride-closed', () => { if (!session.hasRide && velo.mode === 'event') velo.mode = 'laps'; if (own && !session.hasRide) { if (routeWorkoutNow() === own) setRouteWorkout(null); own = null; } });
export async function rideNow(x, workout = null, event = null) {
  if (!x || starting) return;
  if (session.hasRide) { (await import('./home.js')).openRoute(x.f.item); toast('A ride is in progress: finish it first, or switch to this route here'); return; }
  starting = true;
  try {
    setStageContext(null); armRace(false); setRouteWorkout(null); if (x.f.item.velodrome) velo.mode = event ? 'event' : 'laps'; if (event) velo.event = event;
    setSelectedRouteId(x.f.id); showPane('route');
    await previewSelectedRoute();
    const r = previewRoute;
    if (!r || (r.itemId && r.itemId !== x.f.id)) { toast('That route could not be loaded'); return; }
    const lapM = r.lapM || r.total, p2p = isPointToPoint(r) || !!r.netOpen, laps = x.laps || 1;
    setRaceStart(event ? null : { offsetM: 0, laps, lengthM: x.cutM || (p2p ? null : lapM * laps + toLapLine(r, 0)), solo: true });   // (toLapLine: laps end under the route's own gantry)
    if (workout) setRouteWorkout(own = workout);
    await (await import('./ride-screen.js')).startRide();
  } finally { starting = false; }
}
