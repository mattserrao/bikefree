// [1.26.0, 18 Dec 2026] The Routes screen as a list (owner: "add a list-style navigation for all the routes … sort them by length,
// hills, A-Z, difficulty rating, est. time to complete (based on FTP)"). A Globe / List switch over the map space, the last one
// used remembered: the list is every route (the countries', Côte des Brumes' and the city maps', and your own) in one table,
// its column headings the sort buttons (a second tap: the other way round). A row picks its route: its preview and Start beside
// it, as a card does. Numbers, filters and sorts are the shared route browser's (route-browser.js); times are at 75 % of FTP.
// (Part of the app: js/app.js imports every module in js/app/.)
import { saveSettings } from '../settings.js';
import { $, settings, escapeHtml, fmtDist, distUnit, fmtElev, elevUnit, steadyWatts } from './core.js';
import { routeFacts, newFilters, filterBarHtml, bindFilterBar, applyFilters, minutesOf, dots, drawRowTraces } from './route-browser.js';
import { routeItems, selectedRouteId } from './routes-menu.js';
import { routePicked, loadRouteItem } from './route-loading.js';
import { places, globeOn } from './place-map.js';
import { fmtPlanTime } from './route-options.js';

const SORTS = [['az', 'Route'], ['length', 'Length'], ['climb', 'Climbing', 'Climb'], ['diff', 'Difficulty'], ['time', 'Est. time', 'Time']];   // (the short word: a phone's, so all five fit)
/** Whether the Routes screen shows the list (not the globe). */
export const listView = () => settings.routesView === 'list';
const filter = newFilters();   // (the list's own: a region picked here can't narrow the globe out of sight)
const sort = () => ({ sort: SORTS.some(([k]) => k === settings.routesSort) ? settings.routesSort : 'az', desc: !!settings.routesDesc });

function rowHtml(f, on) {
  const n = (v) => (v == null ? '–' : v), min = minutesOf(f), hilly = f.steep >= 1 ? ` title="Steepest kilometre: ${f.steep.toFixed(0)}%"` : '';
  const pic = f.pic ? `<img class="rb-pic" src="${escapeHtml(f.pic)}" alt="" loading="lazy" decoding="async">` : `<canvas class="rb-pic rb-trace" data-trace="${escapeHtml(f.id)}" aria-hidden="true"></canvas>`;
  return `<li><button type="button" class="rl-row ${on ? 'on' : ''}" data-id="${escapeHtml(f.id)}" aria-pressed="${on}">${pic}
    <span class="rb-txt"><b>${escapeHtml(f.name)}</b><small>${escapeHtml(f.where || f.group)}</small></span>
    <span class="rl-nums"><span>${n(f.km == null ? null : `${fmtDist(f.km * 1000, 1)} ${distUnit()}`)}</span><span${hilly}>${n(f.climb == null ? null : `${Math.round(fmtElev(f.climb)).toLocaleString()} ${elevUnit()}`)}</span><span>${dots(f.diff) || '–'}</span><span class="rl-time">${n(min == null ? null : fmtPlanTime(min * 60))}</span></span></button></li>`;
}

const tell = (type, detail) => document.dispatchEvent(new (document.defaultView?.CustomEvent || CustomEvent)(type, { detail }));
let last = '', bar = '';
/** Draw the switch, and the list when it's the one showing (called whenever the Routes screen is drawn). */
export function renderRouteList({ keepFocus = false } = {}) {
  const on = listView();
  document.querySelector('.setup-grid').classList.toggle('as-list', on);
  $('routeList').hidden = !on;
  $('rvGlobe').textContent = globeOn() ? 'Globe' : 'Map';
  for (const b of $('routesView').children) { const is = (b.dataset.rview === 'list') === on; b.classList.toggle('on', is); b.setAttribute('aria-pressed', String(is)); }
  $('pvEmptyHow').textContent = on ? 'from the list' : 'on the map or from the rows below';
  if (!on) return;
  const s = sort(), all = routeFacts(), shown = applyFilters(all, { ...filter, ...s });
  const maps = [...new Map(all.filter((f) => f.item.graph).map((f) => [f.item.baseId, { id: f.item.baseId, name: f.item.name.split(' · ')[0] }])).values()];
  const barKey = JSON.stringify([{ ...filter, q: '' }, maps]);
  if (!keepFocus && (barKey !== bar || $('rlFilter').querySelector('.rb-q')?.value !== filter.q)) {
    $('rlFilter').innerHTML = filterBarHtml(filter, { search: true, sort: false, maps });
    bar = barKey;
  }
  $('rlCount').textContent = `${shown.length === all.length ? `${all.length} routes` : `${shown.length} of ${all.length} routes`} · times at ${steadyWatts()} W, 75% of your FTP`;
  $('rlHead').innerHTML = SORTS.map(([k, l, short]) => `<button type="button" data-sort="${k}" class="${k === s.sort ? 'on' : ''}" aria-pressed="${k === s.sort}" title="${k === s.sort ? 'Tap to reverse' : `Sort by ${l.toLowerCase()}`}">${k === 'az' ? `<span>${k === s.sort && s.desc ? 'Z–A' : 'A–Z'}</span>` : short ? `<span class="rl-lg">${l}</span><span class="rl-sm">${short}</span>` : l}<i aria-hidden="true">${k === s.sort ? (s.desc ? '↓' : '↑') : ''}</i></button>`).join('');
  const html = shown.map((f) => rowHtml(f, false)).join('') || '<li class="rb-none">No route matches. <button type="button" class="link" data-rb-clear>Clear the filters</button></li>';
  if (html !== last) { $('rlRows').innerHTML = last = html; drawRowTraces($('rlRows')); }   // (a route only picked: the rows stay as they are)
  for (const b of $('rlRows').querySelectorAll('.rl-row')) { const is = routePicked() && b.dataset.id === selectedRouteId; b.classList.toggle('on', is); b.setAttribute('aria-pressed', String(is)); }
}

bindFilterBar($('rlFilter'), filter, (o) => renderRouteList(o || {}));
$('routesView').addEventListener('click', (e) => {
  const b = e.target.closest('button[data-rview]');
  if (!b || settings.routesView === b.dataset.rview) return;
  settings.routesView = b.dataset.rview;
  saveSettings(settings);
  renderRouteList();
  tell('bf:routes-view');   // (the globe put away, or back)
  requestAnimationFrame(() => dispatchEvent(new (document.defaultView?.Event || Event)('resize')));   // (the maps drawn again at their size)
});
$('rlHead').addEventListener('click', (e) => {
  const k = e.target.closest('button[data-sort]')?.dataset.sort;
  if (!k) return;
  settings.routesDesc = k === settings.routesSort && !settings.routesDesc;
  settings.routesSort = k;
  saveSettings(settings);
  renderRouteList();
});
$('rlRows').addEventListener('click', (e) => {
  if (e.target.closest('[data-rb-clear]')) { Object.assign(filter, newFilters()); renderRouteList(); return; }
  const id = e.target.closest('.rl-row')?.dataset.id, it = id && routeItems.find((r) => r.id === id);
  if (!it) return;
  const p = places().find((x) => x.cards.some((c) => c.id === id || c.routes?.some((r) => r.id === id)));
  tell('bf:pick-place', { place: p?.key, id });   // (as its card does: routes-menu.js)
  if (matchMedia('(max-width: 1080px)').matches) {   // (the preview is under the list: there once it's drawn)
    loadRouteItem(it).catch(() => null).then(() => requestAnimationFrame(() => { if (selectedRouteId === id) $('pvAside').scrollIntoView?.({ behavior: 'smooth', block: 'start' }); }));
  }
});
