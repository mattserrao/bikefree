// [home, 29 Dec 2026] Below today's ride and the tiles, the home screen scrolls (owner's mock: claude/home-rider-page-mock-2026-12-29.md):
//   the passport     a strip of every country's stamp, your latest first, to swipe; a stamp opens the book at its page (js/app/passport-ui.js)
//   Under 30 minutes, Big climbs   rows of routes; a tap opens the route's card (js/app/route-card.js)
// Until the first stamp the book waits below something to ride, under the line that says how a stamp is earned; the long
// climbs wait until a few rides are in (js/app/today.js NEW_RIDES).
// (Part of the app: js/app.js imports every module in js/app/.)
import { $, escapeHtml, fmtElev, elevUnit } from './core.js';
import { routeFacts, minutesOf } from './route-browser.js';
import { fmtPlanTime } from './route-options.js';
import { onView } from './home.js';
import { dayNo, myRides, NEW_RIDES } from './today.js';
import { stampsNow, openPassport } from './passport-ui.js';
import { dragScroll } from './drag-scroll.js';
import { openCard, once } from './route-card.js';

const ROW_N = 10, SHORT_MIN = 30, CLIMB_M = 1000;
const NEAR = ['US', 'IT', 'JP', 'EG', 'BX', 'AU', 'PE', 'IS'];   // (the blank stamps start with places most riders know, then the alphabet)
const box = $('homeRows');
const chev = (r) => `<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${r ? 'M9 5l7 7-7 7' : 'M15 5l-7 7 7 7'}"/></svg>`;

/** The strip's stamps, every country: the newest first, then the blank ones. */
export function pageOf(list) {
  const rank = (c) => { const i = NEAR.indexOf(c.code); return i < 0 ? 99 : i; };
  return [...list.filter((c) => c.been).sort((a, b) => (b.firstAt || 0) - (a.firstAt || 0)), ...list.filter((c) => !c.been).sort((a, b) => rank(a) - rank(b))];
}
/** The two rows' routes, another order each day; the ones not ridden yet first. */
export function rowRoutes(facts, rides = [], day = dayNo()) {
  const done = new Set(rides.map((r) => r.itemId)), mix = (id) => { let h = day; for (const c of id) h = Math.imul(h ^ c.charCodeAt(0), 16777619); return (h ^ (h >>> 13)) >>> 0; };
  const all = facts.filter((f) => f.pic && f.profile && f.km > 0 && f.region !== 'mine' && !f.item.velodrome);
  const pick = (ok) => all.filter(ok).sort((a, b) => done.has(a.id) - done.has(b.id) || mix(a.id) - mix(b.id)).slice(0, ROW_N);
  return { short: pick((f) => minutesOf(f) <= SHORT_MIN), climbs: pick((f) => f.climb >= CLIMB_M) };
}

const card = (f, climb) => `<button type="button" class="h-card" data-route="${escapeHtml(f.id)}"><img src="${escapeHtml(f.pic)}" alt="" loading="lazy" decoding="async"><b>${escapeHtml(f.name)}</b><small>~${fmtPlanTime(minutesOf(f) * 60)}${climb ? `, ${Math.round(fmtElev(f.climb)).toLocaleString()} ${elevUnit()}` : ''}</small></button>`;
const rowHtml = (key, title, list, climb) => (list.length ? `<section class="h-sec" data-row="${key}" aria-label="${title}"><div class="h-top"><h2>${title}</h2><button type="button" data-by="-1" aria-label="Back" disabled>${chev(0)}</button><button type="button" data-by="1" aria-label="More">${chev(1)}</button></div>
  <div class="h-row">${list.map((f) => card(f, climb)).join('')}</div></section>` : '');

let last = '', run = 0, newest = null;
export async function renderRows() {
  const me = ++run, facts = routeFacts();
  if (!facts.length) return;
  const [stamps, rides] = await Promise.all([stampsNow().catch(() => null), myRides()]);
  if (me !== run) return;
  const list = stamps?.list || [], n = list.filter((c) => c.been).length, page = pageOf(list), { short, climbs } = rowRoutes(facts, rides);
  newest = page[0]?.been ? page[0].code : null;
  const pass = !list.length ? '' : `<section class="h-sec" id="homePass" aria-label="Passport"><div class="h-top"><h2>${n ? 'Passport' : 'Fill your passport'}</h2><small>${n ? `${n} of ` : ''}${list.length} countries</small><button type="button" data-by="-1" aria-label="Back">${chev(0)}</button><button type="button" data-by="1" aria-label="More">${chev(1)}</button></div>
    <div class="h-book" id="homeBook"><div class="h-stamps">${page.map((c) => `<button type="button" data-stamp="${c.code}" aria-label="${escapeHtml(c.name)}${c.been ? ', ridden' : ''}">${stamps.svg(c)}</button>`).join('')}</div></div></section>`;
  const a = rowHtml('short', 'Under 30 minutes', short), html = (n ? pass + a : a + pass) + (rides.length >= NEW_RIDES ? rowHtml('climbs', 'Big climbs', climbs, true) : '');
  if (html === last) return;
  box.innerHTML = last = html;
  for (const r of box.querySelectorAll('.h-row')) { r.addEventListener('scroll', () => ends(r), { passive: true }); ends(r); }
}
function ends(r) { const [a, b] = r.closest('.h-sec').querySelectorAll('[data-by]'); a.disabled = r.scrollLeft < 8; b.disabled = r.clientWidth > 0 && r.scrollLeft > r.scrollWidth - r.clientWidth - 8; }
const calm = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
dragScroll(box, '.h-row, .h-stamps', { calm });   // (a mouse can swipe them too)
box.addEventListener('click', (e) => {
  const b = e.target.closest('button'); if (!b) return;
  if (b.dataset.stamp) openPassport({ card: $('homeBook'), code: b.dataset.stamp }).catch(() => {});
  else if (b.dataset.by) {
    const r = b.closest('.h-sec').querySelector('.h-row, .h-stamps'), d = Number(b.dataset.by), max = r.scrollWidth - r.clientWidth, behavior = calm() ? 'auto' : 'smooth';
    if (r.matches('.h-stamps') && (d > 0 ? r.scrollLeft > max - 8 : r.scrollLeft < 8)) r.scrollTo?.({ left: d > 0 ? 0 : max, behavior });   // (the stamps go round)
    else r.scrollBy?.({ left: d * r.clientWidth * .75, behavior });
  }
  else if (b.dataset.route) { const f = routeFacts().find((x) => x.id === b.dataset.route); if (f) openCard(once(f)); }
});

// a ride that earned a stamp: back home at the passport, the new stamp first (js/app/summary.js sends its country)
let fresh = null;
document.addEventListener('bf:stamp', (e) => { fresh = e.detail; });
async function land() {
  if (!fresh) return;
  const code = fresh; fresh = null;
  await renderRows();
  const p = $('homePass'); if (!p) return;
  p.scrollIntoView?.({ block: 'center' }); p.querySelector('.h-stamps').scrollLeft = 0;
  if (newest === code) p.querySelector('.p-stamp')?.classList.add('new');
}
const draw = () => { if ($('setup').dataset.view === 'home') (fresh && !$('setup').hidden ? land() : renderRows()).catch(() => {}); };
onView((v) => { if (v === 'home') draw(); });
let soon = 0;
for (const ev of ['bf:home', 'bf:routes', 'bf:synced', 'bf:ride-closed']) document.addEventListener(ev, () => { clearTimeout(soon); soon = setTimeout(draw, 40); });
draw();
