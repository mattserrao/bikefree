// The Hour record's test bench: the real app at index.html?bench=hour, with a panel that rides the demo and jumps through the sixty minutes, so its
// calls, its light and its end can be seen without riding them. Nothing is kept: the demo sets no records, your own best is not read, and the summary
// offers no Save. Loaded only with ?bench=hour (js/app.js). [hour record, 28 Dec 2026]
import { $, session, trainer } from './core.js';
import { velo } from './velo-choice.js';
import { routeItems, setSelectedRouteId } from './routes-menu.js';
import { setRoutePicked, previewSelectedRoute } from './route-loading.js';
import { showPane } from './route-options.js';
import { startRide, onRideScreen } from './ride-screen.js';
import { clockText, HOUR } from '../velodrome/hour.js';

// each a few seconds before something happens (seconds ridden)
export const JUMPS = [[595, '10 min done'], [1795, 'Halfway'], [2700, 'Three quarters'], [3295, '5 min to go'], [3535, 'Final minute'], [3585, 'Last 15 s']];
const BESTS = [[null, 'No best yet'], [23000, 'Best 23 km (you win)'], [25000, 'Best 25 km (you lose)']];
velo.bench = { best: null };

/** Ride on to second t of the hour, whole laps at the speed of now: so you stay where you are on the track. */
export function jumpTo(t) {
  const now = session.rideS || 0, dt = t - now, lap = session.route?.total || 1000;
  if (!session.clockRuns || dt <= 0) return false;
  session.distanceM += Math.round((session.speedMps || 6.7) * dt / lap) * lap;
  session.rideS = t; session.movingS += dt;
  return true;
}
async function begin() {
  for (let i = 0; i < 100 && !routeItems.some((r) => r.velodrome); i++) await new Promise((ok) => setTimeout(ok, 100));
  const it = routeItems.find((r) => r.velodrome); if (!it) return;
  setSelectedRouteId(it.id); setRoutePicked(true); velo.mode = 'event'; velo.event = 'hour'; showPane('route'); await previewSelectedRoute();
  if (!trainer.demo) $('demoBtn').click();
  startRide();
}

const box = document.createElement('div'); box.id = 'hourBench';
box.innerHTML = `<style>#hourBench{position:fixed;left:12px;top:50%;transform:translateY(-50%);z-index:900;display:grid;grid-template-columns:100%;gap:6px;box-sizing:border-box;width:190px;padding:10px;border-radius:10px;background:rgba(12,16,24,.88);color:#fff;font:600 13px system-ui,sans-serif}
#hourBench button,#hourBench select{box-sizing:border-box;width:100%;font:inherit;padding:7px 8px;border:1px solid #3a4658;border-radius:7px;background:#1b2432;color:#fff;text-align:left}#hourBench button:disabled{opacity:.4}#hourBench small{font-weight:500;color:#b9c6d8}</style>
<div>Hour record test<br><small id="hbNote">Demo ride. Nothing is saved.</small></div>
<select aria-label="Best hour to chase">${BESTS.map(([m, l], i) => `<option value="${i}">${l}</option>`).join('')}</select><button type="button" data-go>Start</button>
${JUMPS.map(([t, l]) => `<button type="button" data-t="${t}" disabled>${l}</button>`).join('')}`;
document.body.append(box);
box.addEventListener('click', (e) => { const b = e.target.closest('button'); if (!b) return; b.blur(); if (b.dataset.go != null) begin(); else jumpTo(+b.dataset.t); });
box.querySelector('select').addEventListener('change', (e) => { const m = BESTS[+e.target.value][0]; velo.bench.best = m ? { m } : null; e.target.blur(); });
for (const id of ['sumSave', 'sumDownload']) $(id).style.display = 'none';
session.addEventListener('tick', () => {
  const on = !!session.clockRuns, t = session.rideS || 0;
  for (const b of box.querySelectorAll('[data-t]')) b.disabled = !on || t >= +b.dataset.t;
  box.querySelector('[data-go]').disabled = box.querySelector('select').disabled = onRideScreen;
  $('hbNote').textContent = on ? `${clockText(HOUR.s - t)} left. Nothing is saved.` : 'Demo ride. Nothing is saved.';
});
