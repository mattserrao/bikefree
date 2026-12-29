// [home, 29 Dec 2026] Workouts, from the home screen (owner: picks one "usually by type", and "app should suggest" the route;
// his mock: claude/home-rider-page-mock-2026-12-29.md). A card per workout, easy to hard, the test last, each drawn as its own
// intervals in the zones' colours; a tap: its minutes, average watts, a route that suits it with Change, and Ride. Your own
// .zwo / .erg / .mrc files join the list by their type. (A route's page still has Ride a workout: js/app/workouts-ui.js.)
// (Part of the app: js/app.js imports every module in js/app/.)
import { $, settings, trainer, escapeHtml, fmtDist, distUnit } from './core.js';
import { zoneColor } from '../workout.js';
import { routeFacts, minutesOf } from './route-browser.js';
import { workoutsNow, removeWorkout } from './workouts-ui.js';
import { onView } from './home.js';
import { goBtn, rideNow } from './route-card.js';
import { veloRecords } from './velodrome-ui.js';

/** [29 Dec 2026] (owner: "under workouts, add the velodrome power hour") the velodrome's Hour record, last: no watts set, its own road. */
const HOUR = { id: 'hour', event: 'hour', type: 'Hour record', title: 'Hour record', mins: 60, note: 'as far as you can', own: false,
  w: { name: 'Hour record', duration: 3600, segments: [{ duration: 3600, from: 0.95, to: 0.95, kind: 'free', unit: 'ftp' }] } };
export const TYPES = ['Easy', 'Endurance', 'Tempo', 'Sweet spot', 'Threshold', 'VO2 max', 'FTP test'];
const NOTE = { 'builtin-openers-20': '3 short openers', 'builtin-ftp-test-20': '20 min all out' };
/** Flat roads to go round and round on, and the one each type is offered first. */
const ROADS = ['tokyo', 'monza', 'madrid', 'lasvegas', 'london', 'marrakech', 'velodrome'];
const SUGGEST = { Easy: 'tokyo', Endurance: 'monza', Tempo: 'london', 'Sweet spot': 'madrid', Threshold: 'monza', 'VO2 max': 'lasvegas', 'FTP test': 'velodrome' };

// ---------- what a workout is ----------
const parts = (w) => w.segments.map((s) => { const k = s.unit === 'w' ? 1 / settings.ftp : 1; return { s: s.duration, a: (s.from ?? 0) * k, b: (s.to ?? s.from ?? 0) * k, erg: s.kind === 'erg' }; });
/** Its type, from how long it spends how hard. */
export function typeOf(w) {
  if (w.ftpTest) return 'FTP test';
  const p = parts(w).filter((x) => x.erg), mins = (lo, hi = 9) => p.reduce((t, x) => { const m = (x.a + x.b) / 2; return t + (m >= lo && m < hi ? x.s : 0); }, 0) / 60;
  return mins(1.05) >= 6 ? 'VO2 max' : mins(0.95) >= 10 ? 'Threshold' : mins(0.84) >= 10 ? 'Sweet spot' : mins(0.76) >= 10 ? 'Tempo' : mins(0.62) >= 15 ? 'Endurance' : 'Easy';
}
/** "3 × 10 min": the hardest effort it repeats, if it does. */
export function shapeOf(w) {
  const p = parts(w).filter((x) => x.erg && x.s >= 30), top = Math.max(0, ...p.map((x) => Math.min(x.a, x.b))), hard = p.filter((x) => Math.min(x.a, x.b) >= top - 0.02);
  if (hard.length < 2 || top < 0.8 || hard.some((x) => x.s !== hard[0].s)) return '';
  return `${hard.length} × ${hard[0].s % 60 ? `${hard[0].s} s` : `${hard[0].s / 60} min`}`;
}
/** Its average watts (a part with no watts set: easy riding, or all of FTP in the test). */
export function averageW(w) {
  const p = parts(w), free = w.ftpTest ? 1 : 0.6;
  return Math.round((p.reduce((t, x) => t + x.s * (x.erg ? (x.a + x.b) / 2 : free), 0) / Math.max(1, w.duration)) * settings.ftp);
}
function chart(w) {
  let x = 0; const gap = w.duration / 400;
  return `<svg class="wv-ch" viewBox="0 0 ${w.duration} 120" preserveAspectRatio="none" aria-hidden="true">${parts(w).map((p) => {
    const free = w === HOUR.w ? 0.95 : w.ftpTest ? 1 : 0.6, a = p.erg ? p.a : free, b = p.erg ? p.b : free, y = (v) => (120 - Math.min(1.2, v) * 100).toFixed(1);
    const out = `<path fill="${zoneColor((a + b) / 2)}"${p.erg ? '' : ' opacity=".5"'} d="M${x + gap} 120V${y(a)}L${x + p.s - gap} ${y(b)}V120z"/>`; x += p.s; return out;
  }).join('')}</svg>`;
}
const info = (it) => { const w = it.w, type = typeOf(w), own = !it.id.startsWith('builtin'); return { ...it, type, own, title: own ? w.name : type, mins: Math.round(w.duration / 60), note: NOTE[it.id] || shapeOf(w) || (own ? '' : type === 'Endurance' ? 'steady' : '') }; };
export const listNow = () => workoutsNow().map(info).sort((a, b) => TYPES.indexOf(a.type) - TYPES.indexOf(b.type) || a.own - b.own).concat(HOUR);

// ---------- the page ----------
function render() {
  $('wvList').innerHTML = listNow().map((it) => `<button type="button" class="wv-card" data-wk="${escapeHtml(it.id)}">${chart(it.w)}<b>${escapeHtml(it.title)}</b><small>${[`${it.mins} min`, it.own ? it.type : '', it.note].filter(Boolean).map(escapeHtml).join(', ')}</small></button>`).join('');
}
$('wvAdd').addEventListener('click', () => $('workoutFile').click());
$('wvList').addEventListener('click', (e) => { const b = e.target.closest('[data-wk]'); if (b) openWorkout(b.dataset.wk); });
document.addEventListener('bf:workouts', (e) => { if ($('setup').dataset.view !== 'workouts') return; render(); if (e.detail?.added) openWorkout(e.detail.added); });
onView((v) => { if (v === 'workouts') render(); });

// ---------- a workout ----------
const dlg = $('wkDlg');
const picture = (f) => f.pic || '';
const idOf = (f) => (f.item.velodrome ? 'velodrome' : f.item.routeId);
let now = null;   // { it, road (its id), picking }
const roads = () => { const all = routeFacts(); return ROADS.map((id) => all.find((f) => idOf(f) === id)).filter(Boolean); };
function draw() {
  const { it, picking } = now, all = it.event ? roads().filter((x) => x.item.velodrome) : roads(), f = all.find((x) => idOf(x) === now.road) || all[0], avg = averageW(it.w);
  const n = f && it.w.duration / 60 / (minutesOf(f, avg) || 1), best = it.event ? veloRecords().events.hour?.m : null, say = !f ? '' : it.event ? '1 km a lap' : n < 1.6 ? 'About a lap' : `About ${Math.round(n)} laps`;
  dlg.innerHTML = `<div class="wv-hd">${chart(it.w)}<button type="button" class="dlg-x" data-close aria-label="Close">×</button></div>
    <div class="rc-bd"><div><h2>${escapeHtml(it.title)}</h2><div class="nums"><span>${it.mins} min</span>${it.note ? `<span>${escapeHtml(it.note)}</span>` : ''}${it.event ? (best ? `<span>Your best ${fmtDist(best, 2)} ${distUnit()}</span>` : '') : `<span>${avg} W average</span>`}</div></div>
    ${f ? `<div class="wv-road"><img src="${picture(f)}" alt=""><div><b>${escapeHtml(f.name)}</b><small>${say}</small></div>${picking || it.event ? '' : '<button type="button" class="quiet" data-change>Change</button>'}</div>` : ''}
    ${picking ? `<div class="wv-pick">${all.map((x) => `<button type="button" data-road="${idOf(x)}" aria-pressed="${x === f}"><img src="${picture(x)}" alt="" loading="lazy">${escapeHtml(x.name)}</button>`).join('')}</div>` : ''}
    <div class="rc-act">${goBtn('data-wk-ride data-first')}${it.own ? '<button type="button" class="quiet" data-remove>Remove</button>' : ''}</div></div>`;
  if (picking) dlg.querySelector('[aria-pressed="true"]')?.scrollIntoView?.({ block: 'nearest', inline: 'center' });
}
export function openWorkout(id) {
  const it = listNow().find((x) => x.id === id || (id === 'ftp' && x.type === 'FTP test'));
  if (!it) return;
  now = { it, road: it.event ? 'velodrome' : SUGGEST[it.type], picking: false };
  draw(); if (!dlg.open) dlg.showModal();
}
dlg.addEventListener('click', async (e) => {
  const b = e.target.closest('button');
  if (e.target === dlg || b?.matches('[data-close]')) { dlg.close(); return; }
  if (!b) return;
  if (b.dataset.road) { now.road = b.dataset.road; draw(); dlg.querySelector('[aria-pressed="true"]')?.focus(); }
  else if (b.matches('[data-change]')) { now.picking = true; draw(); dlg.querySelector('[aria-pressed="true"]')?.focus(); }
  else if (b.matches('[data-remove]')) { if (confirm(`Remove ${now.it.title}?`)) { dlg.close(); await removeWorkout(now.it.id); } }
  else if (b.matches('[data-wk-ride]')) { const f = roads().find((x) => idOf(x) === now.road) || roads()[0]; dlg.close(); if (f) { if (now.it.event) rideNow({ f, laps: 1 }, null, now.it.event); else rideNow({ f, laps: 1 }, now.it.w); } }
});
document.addEventListener('bf:devices', () => { if (dlg.open && dlg.querySelector('[data-wk-ride]')?.hasAttribute('data-pair') === trainer.connected) draw(); });
