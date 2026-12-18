// [france, 15 Dec 2026] The Routes screen's regional carousels (owner: "deprecate 'slices' for routes and instead use regional
// carousel, same design language as races / tours has"): one row of picture cards a region — Côte des Brumes, France, Italy,
// Colombia, United States, Other, Your routes — under the painted map. A route's card picks it (its line in the map space, its
// preview beside it); a city's card opens its street map and routes. The Tours rows (js/app/tours-ui.js) share the row's wiring.
// (Part of the app: js/app.js imports every module in js/app/.)
import { $, fmtDist, distUnit, fmtElev, elevUnit, escapeHtml } from './core.js';
import { shortName } from '../city-routes.js';
import { factOf, passes, routesFilter, sorter, filtering, drawRowTraces, REGION_NAMES } from './route-browser.js';
import { placeHero } from './place-hero.js';

/** A row's arrows: shown when it scrolls, each off at its end. */
export function wireRows(box) {
  for (const sec of box.querySelectorAll('.tc-region')) {
    const r = sec.querySelector('.tc-row'), [b0, b1] = sec.querySelectorAll('.tc-arr button');
    const upd = () => { b0.disabled = r.scrollLeft < 4; b1.disabled = r.scrollLeft + r.clientWidth >= r.scrollWidth - 4; sec.querySelector('.tc-arr').hidden = r.scrollWidth <= r.clientWidth + 4; };
    r.addEventListener('scroll', upd); requestAnimationFrame(upd);
  }
}
/** One row's HTML: its title, a note, the arrows and the cards. */
export const rowSection = (title, note, cards, attrs = '') => `<section class="tc-region" ${attrs}><div class="tc-rh"><h3>${escapeHtml(title)}</h3><small>${escapeHtml(note)}</small>
      <div class="tc-arr"><button type="button" data-dir="-1" aria-label="Back">‹</button><button type="button" data-dir="1" aria-label="More">›</button></div></div>
    <div class="tc-row" tabindex="0">${cards}</div></section>`;
/** The arrows' clicks and the arrow keys on a row; true when the event was a row's. */
export function bindRows(box) {
  box.addEventListener('click', (e) => {
    const a = e.target.closest('.tc-arr button');
    if (a) { const r = a.closest('.tc-region').querySelector('.tc-row'); r.scrollBy({ left: +a.dataset.dir * r.clientWidth * 0.8, behavior: 'smooth' }); e.stopImmediatePropagation(); }
  });
  box.addEventListener('keydown', (e) => {
    const r = e.target.closest?.('.tc-row');
    if (r && (e.key === 'ArrowRight' || e.key === 'ArrowLeft')) { r.scrollBy({ left: (e.key === 'ArrowRight' ? 1 : -1) * 320, behavior: 'smooth' }); e.preventDefault(); }
  });
}

const nums = (f) => `${f.km != null ? `${fmtDist(f.km * 1000, 1)} ${distUnit()}` : ''}${f.climb != null ? ` · ${Math.round(fmtElev(f.climb)).toLocaleString()} ${elevUnit()}` : ''}`;
const dots = (n) => (n ? `<span class="rb-diff" title="Difficulty ${n} of 5" aria-label="Difficulty ${n} of 5">${'<i class="on"></i>'.repeat(n)}${'<i></i>'.repeat(5 - n)}</span>` : '');
const pic = (src, id) => (src ? `<img src="${escapeHtml(src)}" alt="" loading="lazy" decoding="async">` : id ? `<canvas class="rb-trace" data-trace="${escapeHtml(id)}" aria-hidden="true"></canvas>` : '');
// a place's region: its first word before the comma reads as "Lake Como" or "Cali", not the whole itinerary
const spot = (it) => { const p = String(it.park || '').replace(/\s*\(.*\)\s*$/, '').split(',').map((x) => x.trim()).filter(Boolean); return p.length > 2 ? p[p.length - 2] : p.length === 2 && !/→/.test(p[0]) ? p[0] : p[p.length - 1] || ''; };

/**
 * The rows from the menu's cards (a city's routes folded into one: js/city-routes.js groupCityItems) and its places (place-map.js):
 * [{ key, name, cards: [{ id (a route) | null, place, name, sub, pic, badge, fact }] }], the filters applied, empty rows left out.
 */
export function carouselRows(places, homeKey, groups = null, f = routesFilter) {
  const rows = new Map(Object.keys(REGION_NAMES).filter((k) => k !== 'classics').map((k) => [k, []]));
  const put = (region, c) => (rows.get(region) || rows.get('other')).push(c);
  const route = (it, p) => { const x = factOf(it); return { id: it.id, place: p.key, name: it.graph ? shortName(it.name) + (it.custom ? ' · yours' : '') : it.group === 'My routes' ? it.name : p.name, sub: [it.graph || x.region === 'mine' ? '' : spot(it), nums(x)].filter(Boolean).join(' · '), pic: x.pic, fact: x }; };
  for (const p of places) for (const c of p.cards) {
    if (c.city && p.key === homeKey) {
      const by = new Map(c.routes.map((r) => [r.routeId, r])), order = [...(groups || []).flatMap((g) => g.ids.map((id) => by.get(id)).filter(Boolean))];
      for (const r of [...order, ...c.routes.filter((r) => !order.includes(r))]) if (passes(factOf(r), f)) put('brumes', route(r, p));
    } else if (c.city) {
      const ok = c.routes.filter((r) => passes(factOf(r), f));
      if (ok.length || !filtering(f)) put(c.routes[0] ? factOf(c.routes[0]).region : 'us', { id: null, place: p.key, name: p.name, sub: `${ok.length} route${ok.length === 1 ? '' : 's'} · any street you like`, pic: placeHero(p), badge: 'City map' });
    } else if (c.endless) { if (!filtering(f)) put('other', { id: c.id, place: p.key, name: 'Endless', sub: 'A world without end', pic: placeHero(p) }); }
    else if (passes(factOf(c), f)) put(factOf(c).region, route(c, p));
  }
  const by = sorter(f);
  if (by) for (const l of rows.values()) l.sort((a, b) => (a.fact && b.fact ? by(a.fact, b.fact) : a.fact ? -1 : b.fact ? 1 : 0));
  return [...rows].map(([key, cards]) => ({ key, name: REGION_NAMES[key], cards }));
}

const cardHtml = (c) => `<button type="button" class="tc-card" data-place="${escapeHtml(c.place)}" ${c.id ? `data-id="${escapeHtml(c.id)}"` : ''}><div class="tc-pic">${pic(c.pic, c.id)}${c.badge ? `<span class="tc-kick">${c.badge}</span>` : ''}</div>
    <div class="tc-body"><b>${escapeHtml(c.name)}</b><small>${escapeHtml(c.sub)}</small>${dots(c.fact?.diff)}</div></button>`;
const ADD = '<button type="button" class="tc-card tc-new" data-add-gpx><span>+</span><b>Add a GPX route</b><small>From Strava, Komoot, Garmin …</small></button>';

let last = '';
/** Draw the rows into #routeCarousels (kept as they are, with their scrolling, when only the picked route changed). */
export function renderCarousels(places, homeKey, groups, selectedId, selectedKey, only = null) {   // ([globe] only: the region looked at)
  const box = $('routeCarousels');
  if (!box) return;
  const rows = carouselRows(places, homeKey, groups).filter((r) => !only || r.key === only);
  const html = rows.filter((r) => r.cards.length || (r.key === 'mine' && !filtering(routesFilter))).map((r) => rowSection(r.name, r.key === 'mine' ? 'GPX files you add' : `${r.cards.length} ${r.cards.some((c) => c.badge) ? 'place' : 'route'}${r.cards.length === 1 ? '' : 's'}`,
    r.cards.map(cardHtml).join('') + (r.key === 'mine' ? ADD : ''), `data-region="${r.key}"`)).join('')
    + (only ? '<p class="gl-all"><button type="button" class="hbtn" data-globe-all>Show every region</button></p>' : '');
  if (html !== last) {
    const at = new Map([...box.querySelectorAll('.tc-region')].map((s) => [s.dataset.region, s.querySelector('.tc-row').scrollLeft]));
    box.innerHTML = html || '<p class="muted rc-none">No route matches. <button type="button" class="link" data-rb-clear>Clear the filters</button></p>';
    last = html;
    for (const s of box.querySelectorAll('.tc-region')) if (at.get(s.dataset.region)) s.querySelector('.tc-row').scrollLeft = at.get(s.dataset.region);
    wireRows(box);
  }
  for (const c of box.querySelectorAll('.tc-card[data-place]')) { const on = c.dataset.id ? c.dataset.id === selectedId : c.dataset.place === selectedKey; c.classList.toggle('on', on); c.setAttribute('aria-pressed', String(on)); }
  drawRowTraces(box);
}
if (typeof document !== 'undefined' && $('routeCarousels')) bindRows($('routeCarousels'));
