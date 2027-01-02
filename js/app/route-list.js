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
import * as store from '../store.js';
import { builtHere, stale } from '../compiler/store.js';
import { shareOn } from '../compiler/share.js';
import { toast } from './core.js';
import { routeCache, refreshRouteList } from './routes-menu.js';
import { fmtPlanTime } from './route-options.js';

const SORTS = [['az', 'Route'], ['length', 'Length'], ['climb', 'Climbing', 'Climb'], ['diff', 'Difficulty'], ['time', 'Est. time', 'Time']];   // (the short word: a phone's, so all five fit)
/** Whether the Routes screen shows the list (not the globe). */
/** [custom, 2 Jan 2027] The third view: your own routes (GPX files you added, each with its world, sharing, rename and delete) and the routes shared with you. */
export const customView = () => settings.routesView === 'custom';
/** Whether the Routes screen shows a list (every route, or Custom), not the globe. */
export const listView = () => settings.routesView === 'list' || customView();
const filter = newFilters();   // (the list's own: a region picked here can't narrow the globe out of sight)
const sort = () => ({ sort: SORTS.some(([k]) => k === settings.routesSort) ? settings.routesSort : 'az', desc: !!settings.routesDesc });

function rowHtml(f, on) {
  const n = (v) => (v == null ? '–' : v), min = minutesOf(f), hilly = f.steep >= 1 ? ` title="Steepest kilometre: ${f.steep.toFixed(0)}%"` : '';
  const pic = f.pic ? `<img class="rb-pic" src="${escapeHtml(f.pic)}" alt="" loading="lazy" decoding="async">` : `<canvas class="rb-pic rb-trace" data-trace="${escapeHtml(f.id)}" aria-hidden="true"></canvas>`;
  return `<li><button type="button" class="rl-row ${on ? 'on' : ''}" data-id="${escapeHtml(f.id)}" aria-expanded="${on}">${pic}
    <span class="rb-txt"><b>${escapeHtml(f.name)}</b><small>${escapeHtml(f.where || f.group)}</small></span>
    <span class="rl-nums"><span>${n(f.km == null ? null : `${fmtDist(f.km * 1000, 1)} ${distUnit()}`)}</span><span${hilly}>${n(f.climb == null ? null : `${Math.round(fmtElev(f.climb)).toLocaleString()} ${elevUnit()}`)}</span><span>${dots(f.diff) || '–'}</span><span class="rl-time">${n(min == null ? null : fmtPlanTime(min * 60))}</span></span><svg class="rl-chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg></button></li>`;
}

// ---------- Custom: your routes and the ones shared with you ----------
const ownFile = (f) => /^route-/.test(f.id);   // (a GPX of the library: it can be built, shared, renamed, removed; a loop drawn on a city's map is listed, no more)
function customRow(f) {
  const it = f.item, b = ownFile(f) ? builtHere(f.id) : null, chip = !ownFile(f) ? 'Drawn on a map' : b ? (stale(f.id) ? 'Built · a newer world is ready to build' : 'Built') : it.recipe ? 'Built on another device' : 'Plain world';
  const acts = !ownFile(f) ? '' : `<button type="button" class="link" data-act="build">${b ? (stale(f.id) ? 'Build the newer world' : 'Build again') : 'Build the world'}</button>${shareOn() && it.recipe && !it.sharedFrom ? '<button type="button" class="link" data-act="share">Share</button>' : ''}<button type="button" class="link" data-act="rename">Rename</button><button type="button" class="link rc-del" data-act="delete">Delete</button>`;
  const row = rowHtml(f, false), at = row.lastIndexOf('</li>');
  return `${row.slice(0, at)}<div class="rc-acts" data-id="${escapeHtml(f.id)}"><span class="rc-chip${b ? ' on' : ''}">${chip}</span>${acts}</div></li>`;
}
function customHtml(all) {
  const mine = all.filter((f) => f.region === 'mine'), own = mine.filter((f) => !f.item.sharedFrom), got = mine.filter((f) => f.item.sharedFrom);
  return `<li class="rc-head" role="presentation"><b>Your routes</b><button type="button" class="rc-add" data-act="add">+ Add a GPX file</button></li>`
    + (own.map(customRow).join('') || '<li class="rb-none">No route of your own yet. Add a GPX file from Strava, Komoot, Garmin or any ride recorder: it rides at once, and its world (houses, trees, the real road) is built for you.</li>')
    + `<li class="rc-head" role="presentation"><b>Shared with you</b></li>`
    + (got.map(customRow).join('') || `<li class="rb-none">${shareOn() ? 'Nothing yet. When a friend sends you a route link, it lands here, ready to build.' : 'Routes that friends share with you by link will land here. Sharing is not switched on yet.'}</li>`);
}
function nameDialog(was) {
  return new Promise((done) => {
    let d = document.getElementById('rcName'); if (!d) { d = document.createElement('dialog'); d.id = 'rcName'; d.className = 'card-dlg'; d.innerHTML = '<form method="dialog" style="padding:20px;display:grid;gap:12px;min-width:min(360px,80vw)"><label style="display:grid;gap:6px"><b>Name of the route</b><input type="text" maxlength="80" required></label><div style="display:flex;gap:8px;justify-content:flex-end"><button type="submit" class="link" value="">Cancel</button><button type="submit" value="ok">Save</button></div></form>'; document.body.appendChild(d); }
    const i = d.querySelector('input'); i.value = was; d.returnValue = ''; d.onclose = () => done(d.returnValue === 'ok' ? i.value.trim() : null); d.showModal(); i.select();
  });
}
async function customAct(act, id) {
  if (act === 'add') { $('gpxFile').click(); return; }
  const item = (await store.listLibrary('route')).find((x) => x.id === id); if (!item) return;
  if (act === 'build' || act === 'share') { await refreshRouteList(id); requestAnimationFrame(() => $(act === 'build' ? 'routeBuild' : 'routeShare').click()); return; }
  if (act === 'rename') { const name = await nameDialog(item.name); if (!name || name === item.name) return; await store.saveLibraryItem({ ...item, name, ...(item.recipe ? { recipe: { ...item.recipe, name } } : {}) }); routeCache.delete(id); await refreshRouteList(id); return; }
  if (act === 'delete') {
    if (!confirm(`Remove “${item.name}” from your routes? Its built world goes with it.${item.sharedFrom ? '' : ' A link you shared for it keeps working until you stop sharing it.'}`)) return;
    await (await import('../compiler/store.js')).dropCompiled(id).catch(() => {}); await store.deleteLibraryItem(id); routeCache.delete(id); await refreshRouteList(); toast(`Removed “${item.name}”`);
  }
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
  const custom = customView(), view = custom ? 'custom' : on ? 'list' : 'globe';
  for (const b of $('routesView').children) { const is = b.dataset.rview === view; b.classList.toggle('on', is); b.setAttribute('aria-pressed', String(is)); }
  $('routeList').classList.toggle('rc', custom); $('rlFilter').hidden = $('rlHead').hidden = custom; $('routeList').setAttribute('aria-label', custom ? 'Your routes and routes shared with you' : 'All routes');
  if (!on) { placePreview(true); return; }
  if (custom) {   // (your routes: no filters, no sorting; newest first as the library has them)
    const mineAll = routeFacts().filter((f) => f.region === 'mine'), n = mineAll.filter((f) => !f.item.sharedFrom).length, g = mineAll.length - n;
    $('rlCount').textContent = `${n} of your own${g ? ` · ${g} shared with you` : ''}`;
    const html = customHtml(mineAll); if (html !== last) { placePreview(true); $('rlRows').innerHTML = last = html; drawRowTraces($('rlRows')); }
    for (const b of $('rlRows').querySelectorAll('.rl-row')) { const is = isOpen(b.dataset.id); b.classList.toggle('on', is); b.setAttribute('aria-expanded', String(is)); }
    placePreview(); return;
  }
  const s = sort(), all = routeFacts().filter((f) => f.region !== 'mine'), shown = applyFilters(all, { ...filter, ...s });   // (your own routes: the Custom view)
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
  const act = e.target.closest('[data-act]'); if (act) { customAct(act.dataset.act, act.closest('[data-id]')?.dataset.id).catch((err) => toast(err.message)); return; }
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
