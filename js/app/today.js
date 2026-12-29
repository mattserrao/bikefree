// Today's ride: the picture that fills the top of the home screen ([1.26.0]; [home, 29 Dec 2026] the owner's mock:
// claude/home-rider-page-mock-2026-12-29.md). Three suggestions to swipe, still until you do; a line over the name says why:
//   a few rides in   an easy spin of about half an hour at 60 % of FTP, another each day ("Suggested for today") · the tour
//                    under way, its next stage, else a tour to start · somewhere new, a country you haven't ridden
//   a new rider      short, gentle rides only (GENTLE), the ones not ridden yet first
// The picture opens the route's card; Ride goes straight onto the road. The keys and the handlebars: js/app/menu-keys.js.
// (Part of the app: js/app.js imports every module in js/app/.)
import { $, settings, trainer, profiles, escapeHtml } from './core.js';
import * as store from '../store.js';
import { TOURS } from '../race/tours.js';
import { routeFacts, minutesOf } from './route-browser.js';
import { routeItems } from './routes-menu.js';
import { showTab } from './races-view.js';
import { onView, setView } from './home.js';
import { FLAGS } from './flags.js';
import { countriesRidden } from './general-ui.js';
import { activeTour, tourSlide, drawTourSlide, tourTimesDone } from './tours-ui.js';
import { profileSvg, rideNums, goBtn, openCard, rideNow } from './route-card.js';
import { bigPic } from './hero-pics.js';

export const EASY_SHARE = 0.6, EASY_MIN = 30, NEW_RIDES = 5;

// ---------- what to suggest ----------
/** The day's number (local), so a suggestion stays put all day. */
export const dayNo = (d = new Date()) => Math.floor((d.getTime() - d.getTimezoneOffset() * 60e3) / 864e5);
const turn = (list, n) => list[((n % list.length) + list.length) % list.length];
const easyWatts = () => Math.max(40, Math.round((settings.ftp * EASY_SHARE) / 5) * 5);
const laps = (f) => /Loop/.test(f.kind || '') || f.item.lapLoop;   // (can be ridden round and round)
const usable = (f) => f.km > 0 && f.profile && f.pic && !f.item.velodrome && f.region !== 'mine';

/** This rider's saved rides (not the demo's). */
export const myRides = async () => { const u = profiles.active?.id; return (await store.listRides().catch(() => []) || []).filter((r) => !r.demo && profiles.ownerOf(r) === u); };

/** A new rider's rides, gentle and under 40 minutes at a moderate effort: [route, the line over it]. */
export const GENTLE = [['centralpark', 'Short, through the park'], ['sydney', 'Short, by the sea'], ['kyoto', 'A little longer'], ['tokyo', 'Quick, through the city'], ['marrakech', 'Round the old walls'], ['cartagena', 'Flat, by the sea'], ['jokulsarlon', 'Flat, under the glaciers']];
export function gentle(facts, rides = []) {
  const done = new Set(rides.map((r) => r.itemId)), all = GENTLE.map(([id, why]) => ({ f: facts.find((f) => f.item.routeId === id), why })).filter((x) => x.f && usable(x.f));
  return [...all.filter((x) => !done.has(x.f.id)), ...all.filter((x) => done.has(x.f.id))].slice(0, 3).map((x, i) => ({ ...x, laps: 1, min: minutesOf(x.f), cutM: null, why: i ? x.why : rides.length ? 'Suggested for today' : 'A good first ride' }));
}
/** The easy spin: { f, laps, min, cutM } — a flat route about EASY_MIN long, whole; with none, a longer one ridden that far. */
export function easySpin(facts = routeFacts(), day = dayNo()) {
  const flat = facts.filter((f) => usable(f) && f.steep <= 4)
    .map((f) => { const min = minutesOf(f, easyWatts()), n = laps(f) && min < 20 ? Math.min(4, Math.max(1, Math.round(EASY_MIN / min))) : 1; return { f, laps: n, min: min * n, cutM: null }; });
  const fit = flat.filter((x) => Math.abs(x.min - EASY_MIN) <= 4), big = fit.filter((x) => bigPic(x.f.pic) !== x.f.pic);   // (the ones with a big picture, if any)
  if (fit.length) return turn(big.length ? big : fit, day);
  const long = flat.filter((x) => x.min > EASY_MIN && x.f.steep <= 2);
  if (!long.length) return null;
  const x = turn(long, day);
  return { ...x, min: EASY_MIN, cutM: Math.round((x.f.km * 1000 * EASY_MIN) / x.min / 100) * 100 };
}
const codeOf = (f) => (f.region === 'brumes' ? 'BR' : f.cc);
/** Somewhere new: { f, laps, min, flag } (`flag`: the one it earns, or null). Rides of up to an hour and a quarter first. */
export function somewhereNew(facts, ridden, rides, day = dayNo()) {
  const all = facts.filter(usable).map((f) => { const n = f.item.raceLaps || 1; return { f, laps: n, min: minutesOf(f) * n }; });
  const fair = (list) => { const s = list.filter((x) => x.min <= 75); return s.length ? s : [...list].sort((a, b) => a.min - b.min).slice(0, 1); };
  const missing = FLAGS.filter((c) => !ridden.has(c.code) && all.some((x) => codeOf(x.f) === c.code));
  const easyOnes = missing.filter((c) => all.some((x) => codeOf(x.f) === c.code && x.min <= 75)), left = easyOnes.length ? easyOnes : missing;   // (Austria's one route takes three hours: last)
  if (left.length) { const flag = turn(left, day); return { ...turn(fair(all.filter((x) => codeOf(x.f) === flag.code)), Math.floor(day / left.length)), flag, why: 'Somewhere new' }; }
  const last = new Map();
  for (const r of rides) if (r.itemId) last.set(r.itemId, Math.max(last.get(r.itemId) || 0, r.startedAt || 0));
  const fresh = all.filter((x) => !last.has(x.f.id));
  if (fresh.length) return { ...turn(fair(fresh), day), flag: null, why: 'Somewhere new' };
  return { ...all.sort((a, b) => last.get(a.f.id) - last.get(b.f.id))[0], flag: null, why: 'It has been a while' };
}
/** With no tour under way: one to start — not finished yet, two to four stages, another each day. */
const tourToStart = (day = dayNo()) => { const t = TOURS.filter((x) => !x.grand), open = t.filter((x) => !tourTimesDone(x.id)); return turn(open.length ? open : t, day); };

// ---------- the pictures ----------
/** A picture as big as there is (the menu's own until that one is here, or offline). */
const img = (src) => (src ? `<img class="td-img" src="${escapeHtml(bigPic(src))}" data-small="${escapeHtml(src)}" alt="" decoding="async">` : '<span class="td-img" aria-hidden="true"></span>');
const say = (why, name, nums, go) => `<div class="td-say"><div><p class="td-k">${why}</p><h2 class="td-t">${name}</h2><div class="nums">${nums}</div></div>${go}</div>`;
let picks = {}, run = 0;
const routeSlide = (key, x) => { picks[key] = x; return { key, name: x.why, html: `${img(x.f.pic)}${profileSvg(x.f, x.cutM)}<button type="button" class="td-open" data-today-see="${key}" aria-label="${escapeHtml(x.f.name)}"></button>${say(escapeHtml(x.why), escapeHtml(x.f.name), rideNums(x), goBtn(`data-today="${key}"`))}` }; };
async function slides() {
  const facts = routeFacts();
  if (!facts.length) return [];
  const [ridden, rides] = await Promise.all([countriesRidden().catch(() => new Set()), myRides()]), t = activeTour();
  picks = {};
  if (rides.length < NEW_RIDES && !t) return gentle(facts, rides).map((x, i) => routeSlide(`gentle${i}`, x));
  const easy = easySpin(facts), out = [];
  if (easy) out.push(routeSlide('easy', { ...easy, why: 'Suggested for today' }));
  if (t) out.push({ key: 'tour', name: 'The tour under way', html: tourSlide({ img, say }), after: drawTourSlide });
  else {
    const s = tourToStart();
    out.push({ key: 'tour', name: 'A tour to start', html: `${img(s.image)}${say('A tour to start', escapeHtml(s.name), `<span>${s.stages.length} stages</span><span>${escapeHtml(String(s.where || s.region).split(' · ')[0])}</span>`, `<button type="button" class="go" data-today-tour="${escapeHtml(s.id)}">See the tour</button>`)}` });
  }
  const fresh = somewhereNew(facts, ridden, rides);
  if (fresh?.f) out.push(routeSlide('new', fresh));
  return out;
}

// ---------- the row ----------
// (its layout travels with its markup: a phone can hold the last build's style sheet)
const ROW = 'display:flex;overflow-x:auto;scroll-snap-type:x mandatory', SLIDE = 'flex:0 0 100%;min-width:0;scroll-snap-align:start';
const CHEV = (r) => `<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${r ? 'M9 5l7 7-7 7' : 'M15 5l-7 7 7 7'}"/></svg>`;
const box = $('hubCont');
let last = '', at = 0, mine = false, scrolling = 0;
const row = () => box.querySelector('.td-row');
const calm = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
function mark() {
  [...box.querySelectorAll('.td-dots button')].forEach((b, i) => { b.classList.toggle('on', i === at); b.setAttribute('aria-current', String(i === at)); });
  [...box.querySelectorAll('.td-slide')].forEach((s, i) => { s.inert = i !== at; });   // (Tab doesn't reach one out of sight)
}
function go(i, smooth = true) {
  const r = row(), n = r?.children.length || 0;
  if (!n) return;
  at = (i + n) % n; mark();
  scrolling = Date.now();
  r.scrollTo?.({ left: at * r.clientWidth, behavior: smooth && !calm() ? 'smooth' : 'instant' });
}
/** The next suggestion, or the one before (js/app/menu-keys.js). */
export const stepToday = (d) => { mine = true; go(at + d); };
/** Draw them (the home screen shown, a tour moved on, the trainer paired, the routes loaded); the one showing stays. */
export async function renderToday() {
  const me = ++run, list = await slides();
  if (me !== run || (!list.length && !routeItems.length)) return;   // (the routes aren't in yet: its place is kept by css/style.css)
  const html = !list.length ? '' : `<div class="td-row" style="${ROW}">${list.map((s) => `<article class="td-slide" style="${SLIDE}" data-slide="${s.key}" aria-label="${escapeHtml(s.name)}">${s.html}</article>`).join('')}</div>
    <div class="td-nav"><button type="button" data-td="-1" aria-label="Previous">${CHEV(0)}</button><span class="td-dots">${list.map((s, i) => `<button type="button" data-td-to="${i}" aria-label="${escapeHtml(s.name)}"></button>`).join('')}</span><button type="button" data-td="1" aria-label="Next">${CHEV(1)}</button></div>`;
  if (html === last) return;
  const was = box.querySelectorAll('.td-slide')[at]?.dataset.slide, held = box.contains(document.activeElement) && document.activeElement.matches?.('.go');
  box.innerHTML = last = html;
  for (const s of list) s.after?.();
  if (!list.length) return;
  row().addEventListener('scroll', () => {   // (a swipe)
    const r = row(), i = Math.round(r.scrollLeft / Math.max(1, r.clientWidth));
    if (Date.now() - scrolling < 900 || i === at || !r.children[i]) return;
    at = i; mark();
  }, { passive: true });
  go(mine ? Math.max(0, list.findIndex((s) => s.key === was)) : 0, false);
  if (held) row().children[at]?.querySelector('.go')?.focus({ preventScroll: true });
}
box.addEventListener('error', (e) => { const i = e.target; if (i.dataset?.small && i.getAttribute('src') !== i.dataset.small) i.src = i.dataset.small; }, true);
box.setAttribute('role', 'region'); box.setAttribute('aria-label', "Today's ride");
box.addEventListener('pointerdown', () => { mine = true; });
addEventListener('resize', () => { if (row()) go(at, false); });

box.addEventListener('click', (e) => {
  const b = e.target.closest('button');
  if (!b) return;
  if (b.dataset.td) stepToday(Number(b.dataset.td));
  else if (b.dataset.tdTo) { mine = true; go(Number(b.dataset.tdTo)); }
  else if (b.dataset.todaySee) openCard(picks[b.dataset.todaySee]);
  else if (b.dataset.todayTour) openTour(b.dataset.todayTour);
  else if (b.dataset.today) rideNow(picks[b.dataset.today]);
});
/** The tour's own card, opened: its stages, the field, Start ([1.28.0] a tour's goal too). */
export function openTour(id) {
  setView('races'); showTab('tours');
  requestAnimationFrame(() => { const c = [...document.querySelectorAll('#rvTours .tc-card')].find((x) => x.dataset.tour === id); c?.scrollIntoView?.({ block: 'center' }); c?.click(); });
}

onView((v) => { if (v === 'home') renderToday(); });
document.addEventListener('bf:synced', () => renderToday());
let paired = null;
document.addEventListener('bf:devices', () => { if (trainer.connected !== paired) { paired = trainer.connected; renderToday(); } });
for (const ev of ['bf:home', 'bf:routes', 'bf:tours']) document.addEventListener(ev, () => renderToday());
renderToday();
