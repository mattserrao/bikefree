// [1.26.0, 18 Dec 2026] "Today's ride" on the home screen: three cards that take turns (owner: "a short, 30min ride “quick easy
// spin” · resume progress “continue the tour” or “start a tour” · [somewhere new]"; "turn slowly, plus swipe"; "start right away"):
//   easy   a flat route (or a few laps) of about half an hour at 60 % of FTP; another one each day
//   tour   the tour under way, its next stage; with none, a tour to start
//   new    a route in a country you haven't ridden, its flag to earn; all ridden: a route you haven't, or not for longest
// The tour under way comes first, else the easy spin. They turn every TURN_S until you touch them; not under reduced motion.
// (Part of the app: js/app.js imports every module in js/app/.)
import { $, settings, session, trainer, toast, escapeHtml, fmtDist, distUnit, fmtElev, elevUnit } from './core.js';
import * as store from '../store.js';
import { gradesOf } from '../route-effort.js';
import { isPointToPoint } from '../gpx.js';
import { toLapLine } from '../route-plan.js';
import { TOURS } from '../race/tours.js';
import { routeFacts, minutesOf, dots } from './route-browser.js';
import { routeItems, setSelectedRouteId } from './routes-menu.js';
import { previewRoute, previewSelectedRoute } from './route-loading.js';
import { showPane, setRaceStart, fmtPlanTime } from './route-options.js';
import { setRouteWorkout } from './workouts-ui.js';
import { armRace, setStageContext } from './race-ui.js';
import { showTab } from './races-view.js';
import { onView, setView, openRoute } from './home.js';
import { FLAGS, flagHtml } from './flags.js';
import { countriesRidden } from './general-ui.js';
import { activeTour, tourSlide, drawTourSlide, tourTimesDone } from './tours-ui.js';

export const TURN_S = 8, EASY_SHARE = 0.6, EASY_MIN = 30;

// ---------- what to suggest ----------
/** The day's number (local), so a suggestion stays put all day. */
const dayNo = (d = new Date()) => Math.floor((d.getTime() - d.getTimezoneOffset() * 60e3) / 864e5);
const turn = (list, n) => list[((n % list.length) + list.length) % list.length];
const easyWatts = () => Math.max(40, Math.round((settings.ftp * EASY_SHARE) / 5) * 5);
const laps = (f) => /Loop/.test(f.kind || '') || f.item.lapLoop;   // (can be ridden round and round)

/** The easy spin: { f, laps, min, cutM } — a flat route about EASY_MIN long, whole; with none, a longer one ridden that far. */
export function easySpin(facts = routeFacts(), day = dayNo()) {
  const flat = facts.filter((f) => f.km > 0 && f.profile && !f.item.velodrome && f.region !== 'mine' && f.steep <= 4)
    .map((f) => { const min = minutesOf(f, easyWatts()), n = laps(f) && min < 20 ? Math.min(4, Math.max(1, Math.round(EASY_MIN / min))) : 1; return { f, laps: n, min: min * n, cutM: null }; });
  const fit = flat.filter((x) => Math.abs(x.min - EASY_MIN) <= 4);
  if (fit.length) return turn(fit, day);
  const long = flat.filter((x) => x.min > EASY_MIN && x.f.steep <= 2);
  if (!long.length) return null;
  const x = turn(long, day);
  return { ...x, min: EASY_MIN, cutM: Math.round((x.f.km * 1000 * EASY_MIN) / x.min / 100) * 100 };
}
const codeOf = (f) => (f.region === 'brumes' ? 'BR' : f.cc);
/** Somewhere new: { f, laps, min, flag } (`flag`: the one it earns, or null). Rides of up to an hour and a quarter first. */
export function somewhereNew(facts, ridden, rides, day = dayNo()) {
  const all = facts.filter((f) => f.km > 0 && f.profile && !f.item.velodrome && f.region !== 'mine')
    .map((f) => { const n = f.item.raceLaps || 1; return { f, laps: n, min: minutesOf(f) * n }; });
  const fair = (list) => { const s = list.filter((x) => x.min <= 75); return s.length ? s : [...list].sort((a, b) => a.min - b.min).slice(0, 1); };
  const missing = FLAGS.filter((c) => !ridden.has(c.code) && all.some((x) => codeOf(x.f) === c.code));
  const easyOnes = missing.filter((c) => all.some((x) => codeOf(x.f) === c.code && x.min <= 75)), left = easyOnes.length ? easyOnes : missing;   // (Austria's one route takes three hours: last)
  if (left.length) { const flag = turn(left, day); return { ...turn(fair(all.filter((x) => codeOf(x.f) === flag.code)), Math.floor(day / left.length)), flag }; }
  const last = new Map();
  for (const r of rides) if (r.itemId) last.set(r.itemId, Math.max(last.get(r.itemId) || 0, r.startedAt || 0));
  const fresh = all.filter((x) => !last.has(x.f.id));
  if (fresh.length) return { ...turn(fair(fresh), day), flag: null };
  return { ...all.sort((a, b) => last.get(a.f.id) - last.get(b.f.id))[0], flag: null };
}
/** With no tour under way: one to start — not finished yet, two to four stages, another each day. */
const tourToStart = (day = dayNo()) => { const t = TOURS.filter((x) => !x.grand), open = t.filter((x) => !tourTimesDone(x.id)); return turn(open.length ? open : t, day); };

// ---------- the cards ----------
/** A route's climbing profile from its packed grades (no route loaded), on the 400 × 60 box the tour's uses. */
function profileSvg(f) {
  const g = gradesOf(f.profile), ele = [0];
  for (const x of g) ele.push(ele[ele.length - 1] + x);
  const n = 80, pts = Array.from({ length: n + 1 }, (_, i) => ele[Math.round((i / n) * (ele.length - 1))]);
  const lo = Math.min(...pts), hi = Math.max(lo + 30, ...pts), d = pts.map((e, i) => `${i * 5},${(56 - ((e - lo) / (hi - lo)) * 50).toFixed(1)}`).join(' L');
  return `<svg class="td-prof" viewBox="0 0 400 60" preserveAspectRatio="none" aria-hidden="true"><path d="M0,60 L${d} L400,60 Z" class="td-fill"/><path d="M${d}" class="td-line"/></svg>`;
}
const PAIR = 'Pair<span> your trainer</span> to ride';   // (a phone: the short words)
const img = (src) => (src ? `<img class="td-img" src="${escapeHtml(src)}" alt="" decoding="async">` : '<span class="td-img td-noimg" aria-hidden="true"></span>');
function routeSlide(kind, kicker, x, line) {
  const { f } = x, m = x.cutM || f.km * 1000 * x.laps, climb = (f.climb || 0) * (x.cutM ? x.cutM / (f.km * 1000) : x.laps);
  return `${img(f.pic)}<div class="td-body"><small class="td-k"><span>Today's ride · </span>${kicker}</small>
    <b class="td-t">${escapeHtml(f.name)}${x.laps > 1 ? ` · ${x.laps} laps` : ''}</b>
    <small class="td-s"><b>~${fmtPlanTime(x.min * 60)}</b> · ${fmtDist(m, 1)} ${distUnit()} · ${Math.round(fmtElev(climb)).toLocaleString()} ${elevUnit()} ${dots(f.diff)}</small>
    <small class="td-s td-why">${line}</small>${profileSvg(f)}
    <div class="td-acts"><button type="button" class="primary" data-today="${kind}" ${trainer.connected ? '' : 'data-pair'}>${trainer.connected ? 'Ride now' : PAIR}</button>
      <button type="button" class="link" data-today-see="${kind}">See route</button></div></div>`;
}
let picks = {}, run = 0;
async function slides() {
  const facts = routeFacts(), out = [], t = activeTour();
  if (!facts.length) return out;
  const [ridden, rides] = await Promise.all([countriesRidden().catch(() => new Set()), store.listRides().catch(() => [])]);
  const easy = easySpin(facts), fresh = somewhereNew(facts, ridden, (rides || []).filter((r) => !r.demo));
  picks = { easy, new: fresh };
  if (easy) out.push({ key: 'easy', name: 'Quick easy spin', html: routeSlide('easy', 'Quick easy spin', easy, `${escapeHtml(easy.f.where || '')} · keep it near ${easyWatts()} W`) });
  if (t) out.unshift({ key: 'tour', name: 'Continue the tour', html: tourSlide(), after: drawTourSlide });
  else {
    const s = tourToStart();
    out.push({ key: 'tour', name: 'Start a tour', html: `${img(s.image)}<div class="td-body"><small class="td-k"><span>Today's ride · </span>Start a tour</small><b class="td-t">${escapeHtml(s.name)}</b>
      <small class="td-s">${s.stages.length} stages, one a sitting · ${escapeHtml(String(s.where || s.region).split(' · ')[0])}</small><ol class="td-stages">${s.stages.map((x) => `<li>${escapeHtml(x.name)}</li>`).join('')}</ol>
      <div class="td-acts"><button type="button" class="primary" data-today-tour="${escapeHtml(s.id)}">Start this tour</button><button type="button" class="link" data-tour-view>All tours</button></div></div>` });
  }
  if (fresh) out.push({ key: 'new', name: 'Somewhere new', html: routeSlide('new', 'Somewhere new', fresh, fresh.flag ? `${flagHtml(fresh.flag)} <span><span class="td-lg">Your first ride here earns</span><span class="td-sm">Earns</span> the ${escapeHtml(fresh.flag.name)} flag</span>` : `${escapeHtml(fresh.f.where || '')} · it's been a while`) });
  return out;
}

// ---------- the deck ----------
// (the carousel's own layout travels with its markup: on the owner's phone a new page met the last build's style sheet, still
//  cached, and the three cards stacked down the screen)
const ROW = 'display:flex;overflow-x:auto;scroll-snap-type:x mandatory', SLIDE = 'flex:0 0 100%;min-width:0;scroll-snap-align:start';
const box = $('hubCont');
let last = '', at = 0, touched = false, over = false, scrolling = 0;
const row = () => box.querySelector('.td-row');
const calm = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
function mark() {
  [...box.querySelectorAll('.td-dots button')].forEach((b, i) => { b.classList.toggle('on', i === at); b.setAttribute('aria-current', String(i === at)); });
  [...box.querySelectorAll('.td-slide')].forEach((s, i) => { s.inert = i !== at; });   // (Tab doesn't reach a card out of sight)
}
function go(i, smooth = true) {
  const r = row(), n = r?.children.length || 0;
  if (!n) return;
  at = (i + n) % n; mark();
  scrolling = Date.now();
  r.scrollTo?.({ left: at * r.clientWidth, behavior: smooth && !calm() ? 'smooth' : 'instant' });
}
/** Draw the cards (the home screen shown, a tour moved on, the trainer paired, the routes loaded); the one showing stays. */
export async function renderToday() {
  const me = ++run, list = await slides();
  if (me !== run) return;
  if (!list.length && box.style.minHeight && !routeItems.length) return;   // ([1.30.0] the routes aren't in yet: its place kept)
  box.hidden = !list.length;
  const html = !list.length ? '' : `<div class="td-row" style="${ROW}">${list.map((s) => `<article class="td-slide" style="${SLIDE}" data-slide="${s.key}" aria-label="${s.name}">${s.html}</article>`).join('')}</div>
    <div class="td-nav"><button type="button" data-td="-1" aria-label="Previous">‹</button><span class="td-dots">${list.map((s, i) => `<button type="button" data-td-to="${i}" aria-label="${s.name}"></button>`).join('')}</span><button type="button" data-td="1" aria-label="Next">›</button></div>`;
  if (html === last) return;
  box.style.minHeight = '';
  const was = box.querySelectorAll('.td-slide')[at]?.dataset.slide;
  box.innerHTML = last = html;
  for (const s of list) s.after?.();
  if (!list.length) return;
  row().addEventListener('scroll', () => {   // (a swipe)
    const r = row(), i = Math.round(r.scrollLeft / Math.max(1, r.clientWidth));
    if (Date.now() - scrolling < 900 || i === at || !r.children[i]) return;
    at = i; mark();
  }, { passive: true });
  go(touched ? Math.max(0, list.findIndex((s) => s.key === was)) : 0, false);
  requestAnimationFrame(() => { if (box.offsetHeight > 60) try { localStorage.setItem(ROOM, JSON.stringify([innerWidth, box.offsetHeight])); } catch { /* private mode */ } });
}
// [1.30.0] its place kept while the routes load (the cards below jumped down when it came in): as tall as last time
const ROOM = 'bikefree.todayRoom';
try { const [w, h] = JSON.parse(localStorage.getItem(ROOM) || '[]'); if (w === innerWidth && h > 60 && !last) { box.style.minHeight = `${h}px`; box.hidden = false; } } catch { /* nothing kept */ }
box.classList.add('hub-today');
box.setAttribute('role', 'region'); box.setAttribute('aria-label', "Today's ride");
box.addEventListener('pointerdown', () => { touched = true; });   // (yours from here: no more turning by itself)
box.addEventListener('keydown', () => { touched = true; });
box.addEventListener('pointerenter', () => { over = true; }); box.addEventListener('pointerleave', () => { over = false; });
addEventListener('resize', () => { if (row()) go(at, false); });
setInterval(() => {
  if (touched || over || calm() || document.hidden || box.hidden || $('setup').hidden || $('setup').dataset.view !== 'home' || document.querySelector('dialog[open]')) return;
  go(at + 1);
}, TURN_S * 1000);

box.addEventListener('click', (e) => {
  const b = e.target.closest('button');
  if (!b) return;
  if (b.dataset.td) go(at + Number(b.dataset.td));
  else if (b.dataset.tdTo) go(Number(b.dataset.tdTo));
  else if (b.dataset.todaySee) openRoute(picks[b.dataset.todaySee].f.item);
  else if (b.dataset.todayTour) openTour(b.dataset.todayTour);
  else if (b.dataset.today) rideNow(picks[b.dataset.today]);
});
/** The tour's own card, opened: its stages, the field, Start ([1.28.0] a tour's goal too). */
export function openTour(id) {
  setView('races'); showTab('tours');
  requestAnimationFrame(() => { const c = [...document.querySelectorAll('#rvTours .tc-card')].find((x) => x.dataset.tour === id); c?.scrollIntoView?.({ block: 'center' }); c?.click(); });
}
/** Straight onto the road: from its start to a finish line (the whole route, the laps, or the part that fits). */
let starting = false;
async function rideNow(x) {
  if (!x || starting) return;
  if (session.hasRide) { openRoute(x.f.item); toast('A ride is in progress: finish it first, or switch to this route here'); return; }
  starting = true;
  try {
    setStageContext(null); armRace(false); setRouteWorkout(null);
    setSelectedRouteId(x.f.id); showPane('route');
    await previewSelectedRoute();
    const r = previewRoute;
    if (!r || (r.itemId && r.itemId !== x.f.id)) { toast('That route could not be loaded'); return; }
    const lapM = r.lapM || r.total, p2p = isPointToPoint(r) || !!r.netOpen;
    setRaceStart({ offsetM: 0, laps: x.laps, lengthM: x.cutM || (p2p ? null : lapM * x.laps + toLapLine(r, 0)), solo: true });   // (toLapLine: laps end under the route's own gantry)
    await (await import('./ride-screen.js')).startRide();
  } finally { starting = false; }
}

onView((v) => { if (v === 'home') renderToday(); });
document.addEventListener('bf:synced', () => renderToday());
let paired = null;
document.addEventListener('bf:devices', () => { if (trainer.connected !== paired) { paired = trainer.connected; renderToday(); } });
for (const ev of ['bf:home', 'bf:routes', 'bf:tours']) document.addEventListener(ev, () => renderToday());
renderToday();
