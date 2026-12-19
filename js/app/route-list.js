// [1.26.0, 18 Dec 2026] The Routes screen as a list (owner: "add a list-style navigation for all the routes … sort them by length,
// hills, A-Z, difficulty rating, est. time to complete (based on FTP)"). A Globe / List switch over the map space, the last one
// used remembered: the list is every route (the countries', Côte des Brumes' and the city maps', and your own) in one table,
// its column headings the sort buttons (a second tap: the other way round). A row picks its route: its preview and Start beside
// it on a wide screen; on a narrower one (owner: "expand it mid list instead of at the bottom … ensure it can be collapsed") it
// opens under its own row, which stays in sight while you read: tap it again to close. Numbers, filters and sorts are the shared route browser's (route-browser.js); times are at 75 % of FTP.
// (Part of the app: js/app.js imports every module in js/app/.)
import { saveSettings } from '../settings.js';
import { $, settings, escapeHtml, fmtDist, distUnit, fmtElev, elevUnit, steadyWatts } from './core.js';
import { routeFacts, newFilters, filterBarHtml, bindFilterBar, applyFilters, minutesOf, dots, drawRowTraces } from './route-browser.js';
import { routeItems, selectedRouteId, renderRouteCards } from './routes-menu.js';
import { routePicked, setRoutePicked, previewRoute, previewSelectedRoute, loadRouteItem } from './route-loading.js';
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
  return `<li><button type="button" class="rl-row ${on ? 'on' : ''}" data-id="${escapeHtml(f.id)}" aria-expanded="${on}">${pic}
    <span class="rb-txt"><b>${escapeHtml(f.name)}</b><small>${escapeHtml(f.where || f.group)}</small></span>
    <span class="rl-nums"><span>${n(f.km == null ? null : `${fmtDist(f.km * 1000, 1)} ${distUnit()}`)}</span><span${hilly}>${n(f.climb == null ? null : `${Math.round(fmtElev(f.climb)).toLocaleString()} ${elevUnit()}`)}</span><span>${dots(f.diff) || '–'}</span><span class="rl-time">${n(min == null ? null : fmtPlanTime(min * 60))}</span></span><svg class="rl-chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg></button></li>`;
}

const tell = (type, detail) => document.dispatchEvent(new (document.defaultView?.CustomEvent || CustomEvent)(type, { detail }));
// ---------- the open route, under its row ----------
const narrow = matchMedia('(max-width: 1080px)');   // (css/style.css: the preview no longer beside the list)
// (the maps and the profile drawn again at their new size)
const redrawSized = () => requestAnimationFrame(() => dispatchEvent(new (document.defaultView?.Event || Event)('resize')));
narrow.addEventListener?.('change', () => { renderRouteList(); redrawSized(); });
const isOpen = (id) => routePicked() && id === selectedRouteId;
/** Put the preview under the open row, or back in its own column (`home`: before the rows are drawn again). */
function placePreview(home = false) {
  const pv = $('pvAside'), row = !home && listView() && narrow.matches && $('rlRows').querySelector('.rl-row.on');
  if (row) { if (pv.parentElement !== row.parentElement) row.after(pv); }
  else if ($('routeRows').previousElementSibling !== pv) $('routeRows').before(pv);
  pv.classList.toggle('rl-loading', !!row && previewRoute?.itemId !== selectedRouteId);   // (not the last route's numbers under this one's name)
}
/** Run `change`, the tapped row staying where it is on the screen (one open above it closes). */
function holding(id, change) {
  const find = () => [...$('rlRows').querySelectorAll('.rl-row')].find((b) => b.dataset.id === id);
  const at = find().getBoundingClientRect().top;
  change();
  const li = find()?.parentElement;
  if (li && narrow.matches) scrollBy(0, li.getBoundingClientRect().top - at);
  return li;
}

let last = '', bar = '';
/** Draw the switch, and the list when it's the one showing (called whenever the Routes screen is drawn). */
export function renderRouteList({ keepFocus = false } = {}) {
  const on = listView();
  document.querySelector('.setup-grid').classList.toggle('as-list', on);
  $('routeList').hidden = !on;
  $('rvGlobe').textContent = globeOn() ? 'Globe' : 'Map';
  for (const b of $('routesView').children) { const is = (b.dataset.rview === 'list') === on; b.classList.toggle('on', is); b.setAttribute('aria-pressed', String(is)); }
  $('pvEmptyHow').textContent = on ? 'from the list' : 'on the map or from the rows below';
  if (!on) { placePreview(true); return; }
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
  if (html !== last) { placePreview(true); $('rlRows').innerHTML = last = html; drawRowTraces($('rlRows')); }   // (a route only picked: the rows stay as they are)
  for (const b of $('rlRows').querySelectorAll('.rl-row')) { const is = isOpen(b.dataset.id); b.classList.toggle('on', is); b.setAttribute('aria-expanded', String(is)); }
  placePreview();
}

bindFilterBar($('rlFilter'), filter, (o) => renderRouteList(o || {}));
$('routesView').addEventListener('click', (e) => {
  const b = e.target.closest('button[data-rview]');
  if (!b || settings.routesView === b.dataset.rview) return;
  settings.routesView = b.dataset.rview;
  saveSettings(settings);
  renderRouteList();
  tell('bf:routes-view');   // (the globe put away, or back)
  redrawSized();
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
  if (isOpen(id)) {   // (open: closed again, back to browsing)
    holding(id, () => { setRoutePicked(false); renderRouteCards(); });
    previewSelectedRoute();
    return;
  }
  const p = places().find((x) => x.cards.some((c) => c.id === id || c.routes?.some((r) => r.id === id)));
  const li = holding(id, () => tell('bf:pick-place', { place: p?.key, id }));   // (as its card does: routes-menu.js)
  loadRouteItem(it).then(() => true, () => false).then((ok) => requestAnimationFrame(() => {
    if (!isOpen(id) || !listView()) return;
    if (!ok) { setRoutePicked(false); renderRouteCards(); return; }   // (it couldn't load: said in a toast)
    placePreview();
    if (narrow.matches && li?.isConnected) scrollBy({ top: li.getBoundingClientRect().top - $('rlHead').offsetHeight, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  }));
});
