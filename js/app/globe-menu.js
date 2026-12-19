// [globe, 16 Dec 2026] The globe on the Routes and Tours screens (drawn by js/globe/globe.js): what's on it and where a tap goes.
//   Routes   the world → a region (its routes pinned, only its row of cards below) → a route (its line standing up, its preview
//            beside it). A city opens its streets, Côte des Brumes its painted map, in the same space ("All places" goes back).
//   Tours    the regions → a tour: its line from stage to stage, its stages numbered, "Fly the stages".
// One globe, moved to the screen that shows; freed when a ride starts (sleepGlobe) and made again on the way back. Without
// WebGL the menu is as it was: Côte des Brumes' map on top and the rows of cards.
// (Part of the app: js/app.js imports every module in js/app/.)
import * as store from '../store.js';
import { TOURS } from '../race/tours.js';
import { HOME, ISLE, AREAS, onIsle, spread, trace } from '../globe/geo.js';
import { listView } from './route-list.js';   // [1.26.0]
import { $, log, escapeHtml, fmtDist, distUnit, fmtElev, elevUnit } from './core.js';
import { places, selectedPlace, setSelectedPlace, setGlobeOn, globeOn, onGlobe, goHome, HOME_PLACE } from './place-map.js';
import { placeHero } from './place-hero.js';
import { factOf, passes, routesFilter, REGION_NAMES } from './route-browser.js';
import { routeItems, selectedRouteId, graphCityOf, renderRouteCards } from './routes-menu.js';
import { routePicked, loadRouteItem } from './route-loading.js';
const currentView = () => $('setup').dataset.view;   // (js/app/home.js sets it; not imported: this module loads before it)

const calm = () => typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches;
// (a real WebGL2, not a test's stand-in; its context given straight back)
const supported = (() => {
  try {
    const gl = document.createElement('canvas').getContext('webgl2');
    const ok = gl?.getShaderPrecisionFormat?.(gl.FRAGMENT_SHADER, gl.HIGH_FLOAT)?.precision > 0 && typeof DecompressionStream === 'function';
    if (ok) gl.getExtension('WEBGL_lose_context')?.loseContext();
    return !!ok;
  } catch { return false; }
})();
setGlobeOn(supported);

let globe = null, making = null, box = null, mode = null, region = null, tour = null, look = '', flight = 0, lastAt = null;
/** The region looked at on the Routes screen (its row of cards alone is shown), or null. */
export const globeRegion = () => (!globeOn() || mode === 'tours' ? null : selectedPlace()?.key === HOME_PLACE ? HOME : region);
/** The region looked at on the Tours screen, or null. */
export const tourRegion = () => (globeOn() && mode === 'tours' ? region : null);
export const regionOfTour = (t) => Object.keys(REGION_NAMES).find((k) => REGION_NAMES[k] === t.region) || null;

// ---------- what there is ----------
const firstRoute = (p) => { const c = p.cards[0]; return c?.city ? c.routes[0] || c.free : c; };
const routesOf = (p) => p.cards.flatMap((c) => (c.city ? c.routes : [c])).filter((r) => passes(factOf(r), routesFilter));
/** The regions with somewhere to ride: key → its places (a city is one), the filters applied. */
function regionPlaces() {
  const m = new Map();
  for (const p of places()) {
    const home = p.key === HOME_PLACE, r = home ? HOME : p.at && firstRoute(p) ? factOf(firstRoute(p)).region : null;
    if (!r || r === 'other' || r === 'mine' || !routesOf(p).length) continue;
    if (!m.has(r)) m.set(r, []);
    m.get(r).push(p);
  }
  return m;
}
const spotOf = (p) => (p.key === HOME_PLACE ? [ISLE.lat, ISLE.lon] : p.at);
/** Where a tour's stage is on the globe: its place, or its area of the home island. */
function stageSpot(st) {
  const it = routeItems.find((r) => r.id === st.item);
  if (it?.baseId === HOME_PLACE) {
    const g = graphCityOf(HOME_PLACE)?.groups?.find((x) => x.ids.includes(it.preset));
    return onIsle(...(AREAS[g?.name] || [0.5, 0.5]));
  }
  return places().find((p) => p.cards.some((c) => c.id === st.item || c.routes?.some((r) => r.id === st.item)))?.at || null;
}
const many = (n, w) => `${n} ${w}${n === 1 ? '' : 's'}`;
const label = (k) => (k === HOME ? 'Home island' : REGION_NAMES[k]);
const face = (src) => (src ? `<img src="${escapeHtml(src)}" alt="">` : '');

// ---------- the globe's frame: where you are, the buttons, the chip ----------
function makeBox() {
  box = document.createElement('div');
  box.className = 'globe'; box.setAttribute('role', 'region'); box.setAttribute('aria-label', 'Globe of places to ride');
  box.innerHTML = `<canvas aria-hidden="true"></canvas><div class="gl-pins"></div><div class="gl-wait">Drawing the globe</div>
    <nav class="gl-crumb" aria-label="Where you are"></nav>
    <button type="button" class="gl-home" title="Côte des Brumes: the invented island to train on"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 20l1-10h2l1 10M9.5 10h5L14 6h-4zM12 6V4M5 8l2 .6M19 8l-2 .6M6 20h12"/></svg>Home island</button>
    <div class="gl-zoom"><button type="button" data-z="0.62" aria-label="Closer">+</button><button type="button" data-z="1.6" aria-label="Farther">−</button></div>
    <div class="gl-chip" hidden></div>`;
  box.addEventListener('click', (e) => {
    const b = e.target.closest('button');
    if (!b) return;
    if (b.dataset.z) globe?.zoom(Number(b.dataset.z));
    else if (b.classList.contains('gl-home')) pickRegion(HOME);
    else if (b.dataset.to) goTo(b.dataset.to);
    else if ('fly' in b.dataset) flyStages();
    else if ('open' in b.dataset) document.querySelector(`#rvTours .tc-card[data-tour="${CSS.escape(tour.id)}"]`)?.click();
    else if ('view' in b.dataset) $('pvAside').scrollIntoView({ behavior: calm() ? 'auto' : 'smooth', block: 'start' });
  });
}
function frame(steps, chip = '') {
  const here = steps.at(-1);
  box.querySelector('.gl-crumb').innerHTML = `${steps.length > 1 ? `<button type="button" class="gl-back" data-to="${steps.at(-2)[0]}" aria-label="Back to ${escapeHtml(steps.at(-2)[1])}">‹</button>` : ''}${steps.slice(0, -1).map(([k, n]) => `<button type="button" class="gl-step" data-to="${k}">${escapeHtml(n)}</button><i>/</i>`).join('')}<b>${escapeHtml(here[1])}</b>`;
  const c = box.querySelector('.gl-chip');
  c.innerHTML = chip; c.hidden = !chip;
  box.querySelector('.gl-home').hidden = steps.length > 1;
  globe?.setPad(56, chip ? c.offsetHeight + 20 : 16);
}

// ---------- going places ----------
const redraw = () => (mode === 'tours' ? document.dispatchEvent(new CustomEvent('bf:tour-region')) : renderRouteCards());
function goTo(level) {
  flight++;
  if (level === 'world') { region = tour = null; }
  if (level === 'region') tour = null;
  if (mode === 'routes' && selectedPlace()) goHome(); else redraw();   // (goHome: no place picked, the preview emptied, the list drawn again)
}
/** A region picked on the globe. The home island on Routes: its painted map. */
export function pickRegion(k) {
  flight++; tour = null;
  if (mode === 'routes' && k === HOME) { region = null; openPlace(HOME_PLACE, null); return; }
  region = k;
  if (mode === 'tours') { const mine = TOURS.filter((t) => regionOfTour(t) === k); if (mine.length === 1) tour = mine[0]; }
  if (mode === 'routes' && selectedPlace()) goHome(); else redraw();
}
/** A place's card, as if it had been clicked in its row (js/app/routes-menu.js picks it). */
function openPlace(place, id) { document.dispatchEvent(new CustomEvent('bf:pick-place', { detail: { place, id } })); }
/** A tour picked (its card, or on the globe): its line. */
export function showTour(def) { if (!globeOn() || mode !== 'tours') return; flight++; tour = def; region = regionOfTour(def); redraw(); }
async function flyStages() {
  const run = ++flight, t = tour, rest = (ms) => new Promise((r) => setTimeout(r, ms));
  for (const [i, st] of t.stages.entries()) {
    const at = stageSpot(st), it = routeItems.find((r) => r.id === st.item);
    if (!at) continue;
    const r = it && !it.graph ? await loadRouteItem(it).catch(() => null) : null;
    if (run !== flight || !globe) return;
    const mid = globe.setRibbon(trace(r), `${st.item}#${i}`);
    globe.route(mid || at);
    box.querySelectorAll('.gl-chip ol li').forEach((li, k) => li.classList.toggle('on', k === i));
    await rest(calm() ? 1800 : 3800);
    if (run !== flight || !globe) return;
  }
  look = ''; syncGlobe();
}

// ---------- drawing it ----------
/** Put what the menu shows on the globe (called whenever the Routes cards or the Tours rows are drawn). */
export function syncGlobe() {
  if (!globeOn() || !mode || !box) return;
  if (mode === 'routes') routesOn(); else toursOn();
}
const moveTo = (key, fn) => { if (look === key || !globe) return; look = key; fn(); };
function routesOn() {
  const sp = selectedPlace();
  if (sp && !onGlobe(sp)) return;   // (its own map is open)
  const byRegion = regionPlaces(), item = sp && routePicked() ? routeItems.find((r) => r.id === selectedRouteId) : null;
  if (sp) { const r = factOf(firstRoute(sp)).region; if (region !== r) { region = r; setTimeout(renderRouteCards); } }
  const f = item && factOf(item);
  const chip = f ? `<div><b>${escapeHtml(sp.name)}</b><small>${f.km != null ? `${fmtDist(f.km * 1000, 1)} ${distUnit()}` : ''}${f.climb != null ? ` · ${Math.round(fmtElev(f.climb)).toLocaleString()} ${elevUnit()}` : ''}</small></div><button type="button" class="primary" data-view>See the ride</button>` : '';
  frame([['world', 'World'], ...(region ? [['region', label(region)]] : []), ...(sp ? [['place', sp.name]] : [])], chip);
  box.querySelector('.gl-chip').classList.toggle('narrow-only', true);
  if (!globe) return;
  globe.setRegions(byRegion.keys(), region); globe.setLine(null);
  globe.setLevel(region ? 'region' : 'world');
  const pins = [];
  for (const [k, ps] of byRegion) if (k !== region) {
    const n = ps.reduce((a, p) => a + routesOf(p).length, 0);
    pins.push({ key: `r-${k}`, region: k, at: k === HOME ? [ISLE.lat, ISLE.lon] : spread(ps.map(spotOf)).at, far: !!region, cls: k === HOME ? 'home' : '', onPick: () => pickRegion(k),
      html: `${face(placeHero(ps[0]))}<span>${escapeHtml(label(k))}</span>${region ? '' : `<small>${many(n, 'route')}</small>`}` });
  }
  for (const p of byRegion.get(region) || []) pins.push({ key: `p-${p.key}`, at: p.at, cls: sp === p ? 'on' : '', onPick: () => openPlace(p.key, p.city ? null : p.cards[0].id),
    html: `${face(placeHero(p))}<span>${escapeHtml(p.name)}</span>${p.city ? `<small>${many(routesOf(p).length, 'route')}</small>` : ''}` });
  globe.setPins(pins);
  if (item) {
    const key = `route|${item.id}`;
    if (look === key) return;
    look = key; globe.route(sp.at);
    loadRouteItem(item).then((r) => { if (look === key && globe) { const mid = globe.setRibbon(trace(r), item.id); if (mid) globe.route(mid); } }).catch(() => {});
    return;
  }
  globe.setRibbon(null);
  if (region) moveTo(`region|${region}`, () => { const s = spread((byRegion.get(region) || []).map(spotOf)); globe.frame(s.at, Math.max(3.4, s.deg * 1.15), s.deg > 12 ? 10 : 25); });
  else moveTo('world', () => globe.world(lastAt));
}
function toursOn() {
  const m = new Map();
  for (const t of TOURS) { const k = regionOfTour(t), spots = t.stages.map(stageSpot).filter(Boolean); if (k && spots.length) { if (!m.has(k)) m.set(k, { tours: [], spots: [] }); m.get(k).tours.push(t); m.get(k).spots.push(...spots); } }
  const stops = tour ? tour.stages.map((st) => ({ st, at: stageSpot(st) })).filter((s) => s.at) : [];
  frame([['world', 'World'], ...(region ? [['region', label(region)]] : []), ...(tour ? [['tour', tour.name]] : [])],
    tour ? `<div><b>${escapeHtml(tour.name)}</b><ol>${tour.stages.map((s) => `<li>${escapeHtml(s.name)}</li>`).join('')}</ol></div><button type="button" class="hbtn" data-fly>Fly the stages</button><button type="button" class="primary" data-open>Open the tour</button>` : '');
  box.querySelector('.gl-chip').classList.remove('narrow-only');
  if (!globe) return;
  globe.setRegions(m.keys(), region); globe.setLevel(region || tour ? 'region' : 'world');
  const pins = [];
  for (const [k, v] of m) if (k !== region) pins.push({ key: `r-${k}`, region: k, at: k === HOME ? [ISLE.lat, ISLE.lon] : k === 'classics' ? v.spots[0] : spread(v.spots).at, far: !!(region || tour), cls: k === HOME ? 'home' : '', onPick: () => pickRegion(k),
    html: `${face(v.tours[0].image)}<span>${escapeHtml(label(k))}</span>${region || tour ? '' : `<small>${many(v.tours.length, 'tour')}</small>`}` });
  const at = new Map();   // (a spot ridden twice: both numbers on one label)
  stops.forEach((s) => { const k = s.at.map((v) => v.toFixed(2)).join(); const e = at.get(k) || { at: s.at, n: [], name: s.st.name }; e.n.push(tour.stages.indexOf(s.st) + 1); at.set(k, e); });
  for (const [k, e] of at) pins.push({ key: `s-${k}`, at: e.at, cls: 'stage', onPick: () => { flight++; globe.route(e.at); look = ''; }, html: `<i>${e.n.join(' · ')}</i><span>${escapeHtml(e.name)}</span>` });
  if (region && !tour) for (const t of m.get(region)?.tours || []) {   // (each tour at its first stage, its spot nudged so one doesn't hide another)
    const s = stageSpot(t.stages[0]); if (s) pins.push({ key: `t-${t.id}`, at: s, onPick: () => showTour(t), html: `${face(t.image)}<span>${escapeHtml(t.name)}</span>` });
  }
  globe.setPins(pins); globe.setRibbon(null);
  moveTo(`tours|${region}|${tour?.id}`, () => {
    globe.setLine(tour ? stops.map((s) => s.at) : null);
    const spots = tour ? stops.map((s) => s.at) : region ? m.get(region)?.spots : null;
    if (spots?.length) { const s = spread(spots); globe.frame(s.at, Math.max(region === HOME ? 2.6 : 3.4, s.deg * 1.2), s.deg > 12 ? 10 : 25); } else globe.world(lastAt);
  });
}

// ---------- shown, and put away ----------
/** The last ride's spot: the world opens turned towards it (else the Atlantic, both sides in view). */
async function lastSpot() {
  const rides = await store.listRides().catch(() => []);
  const r = (rides || []).filter((x) => !x.demo && x.itemId).sort((a, b) => (b.startedAt || 0) - (a.startedAt || 0))[0];
  const p = r && places().find((x) => x.cards.some((c) => c.id === r.itemId || c.routes?.some((y) => y.id === r.itemId)));
  return p ? (p.key === HOME_PLACE ? [ISLE.lat, ISLE.lon] : p.at) : null;
}
async function show(m) {
  if (!globeOn()) return;
  if (!box) makeBox();
  if (m !== mode) { mode = m; region = tour = null; look = ''; flight++; if (m === 'routes') setSelectedPlace(null); }
  if (m === 'routes' && listView()) { sleepGlobe(); redraw(); return; }   // ([1.26.0] the list view: no globe, nor its graphics memory)
  $(m === 'tours' ? 'tourGlobe' : 'globeBox').append(box);
  if (globe) { globe.resize(); redraw(); return; }
  redraw();
  if (making) return;   // (on its way: shown once it's ready)
  box.classList.add('wait');
  making = (async () => {
    lastAt = await lastSpot();
    // (a fresh canvas each time: a freed context can't be used again)
    const old = box.querySelector('canvas'), canvas = document.createElement('canvas'); canvas.setAttribute('aria-hidden', 'true'); old.replaceWith(canvas);
    const { createGlobe } = await import('../globe/globe.js');
    return createGlobe({ canvas, labels: box.querySelector('.gl-pins'), light: window.BFTheme?.mode() === 'light', calm: calm(), onRegion: pickRegion,
      onZoomOut: () => goTo('world'),
      onZoomIn: (la, lo) => { let best = null, d = 14; const near = mode === 'tours' ? TOURS.map((t) => [regionOfTour(t), t.stages.map(stageSpot).filter(Boolean)]) : [...regionPlaces()].map(([k, ps]) => [k, ps.map(spotOf)]);
        for (const [k, s] of near) if (k && s.length && k !== HOME) { const a = spread([[la, lo], spread(s).at]).deg * 2; if (a < d) { d = a; best = k; } } if (best) { look = mode === 'tours' ? '' : `region|${best}`; pickRegion(best); } } });
  })();
  const mine = making;
  try {
    const g = await mine;
    if (making !== mine) { g.dispose(); return; }   // (a ride started meanwhile)
    globe = g; making = null; box.classList.remove('wait');
    globe.start(lastAt || [30, -32]); look = region || tour || selectedPlace() ? '' : mode === 'routes' ? 'world' : 'tours|null|undefined';
    syncGlobe();
  } catch (err) {
    if (making !== mine) return;
    making = null; log('app', `No globe: ${err?.message || err}`, 'error');
    setGlobeOn(false); box.remove(); goHome();   // (the menu as it was)
  }
}
/** A ride starts: the globe's graphics memory goes back (phones have little); the next visit to the menu makes it again. */
function sleepGlobe() { flight++; making = null; globe?.dispose(); globe = null; look = ''; }
/** Back on the menu after a ride. */
function wakeGlobe() { const v = currentView(); if (v === 'routes') show('routes'); else if (v === 'races' && !$('tourGlobe').hidden) show('tours'); }
document.addEventListener('bf:view', () => { if (currentView() === 'routes') { mode = null; } wakeGlobe(); });
document.addEventListener('bf:race-tab', wakeGlobe);
document.addEventListener('bf:routes-view', wakeGlobe);   // ([1.26.0] Globe / List)
document.addEventListener('bf:ride-open', sleepGlobe);
document.addEventListener('bf:ride-closed', wakeGlobe);
document.addEventListener('click', (e) => { if (e.target.closest?.('[data-globe-all]')) { goTo('world'); $(mode === 'tours' ? 'tourGlobe' : 'placeMap').scrollIntoView({ behavior: calm() ? 'auto' : 'smooth', block: 'start' }); } });
window.BFTheme?.onChange?.((_, m) => globe?.theme(m === 'light'));
