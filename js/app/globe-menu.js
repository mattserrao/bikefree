// [globe, 16 Dec 2026] The globe on the Routes and Tours screens (drawn by js/globe/globe.js): what's on it and where a tap goes.
//   Routes   the world's continents → a continent's countries → a country (its routes pinned, only its row of cards below) → a
//            route (its line standing up, its preview beside it); a row of buttons under the globe and a search on it do the same
//            ([globe declutter, 22 Dec 2026] owner: "becoming cluttered as we've added routes": 22 countries' labels had piled up). A city opens its streets, Côte des Brumes its painted map, in the same space ("All places" goes back).
//   Tours    the regions → a tour: its line from stage to stage, its stages numbered, "Fly the stages".
// One globe, moved to the screen that shows; freed when a ride starts (sleepGlobe) and made again on the way back. Without
// WebGL the menu is as it was: Côte des Brumes' map on top and the rows of cards.
// (Part of the app: js/app.js imports every module in js/app/.)
import * as store from '../store.js';
import { TOURS } from '../race/tours.js';
import { HOME, ISLE, AREAS, CONTINENTS, continentOf, onIsle, spread, trace } from '../globe/geo.js';
import { listView } from './route-list.js';   // [1.26.0]
import { $, log, escapeHtml, fmtDist, distUnit, fmtElev, elevUnit } from './core.js';
import { places, selectedPlace, setSelectedPlace, setGlobeOn, globeOn, onGlobe, goHome, HOME_PLACE } from './place-map.js';
import { placeHero } from './place-hero.js';
import { factOf, passes, routesFilter, REGION_NAMES, regionLabel, regionCodes } from './route-browser.js';
import { flagRow } from './flags.js';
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

let globe = null, making = null, box = null, mode = null, cont = null, region = null, tour = null, look = '', flight = 0, lastAt = null;
/** What the Routes screen's rows of cards go by: the continents in order, and the regions looked at (null: the whole world); null without the globe. */
export const globeRows = () => (!globeOn() || mode === 'tours' ? null : settle() && { conts: Object.values(CONTINENTS), only: selectedPlace()?.key === HOME_PLACE ? [HOME] : region ? [region] : cont ? CONTINENTS[cont].regions : null });
/** Where the Routes globe is, kept true: a picked place is in its own region; a region or continent the filters emptied is left. */
function settle() {
  const sp = selectedPlace(), live = regionPlaces();
  if (sp?.key === HOME_PLACE) cont = region = null;
  else if (sp?.at && firstRoute(sp)) { region = factOf(firstRoute(sp)).region; cont = continentOf(region); }
  else { if (region && !live.has(region)) region = null; if (cont && !CONTINENTS[cont].regions.some((k) => live.has(k))) cont = null; }
  return true;
}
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
    <div class="gl-chip" hidden></div>
    <button type="button" class="gl-find" aria-label="Find a route"><svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5 21 21"/></svg></button>
    <div class="gl-search" hidden><form><input type="text" placeholder="Route or country" aria-label="Route or country" autocomplete="off"><button type="button" data-find-close aria-label="Close">×</button></form><div class="gl-hits"></div></div>`;
  box.querySelector('.gl-search input').addEventListener('input', search);
  box.querySelector('.gl-search form').addEventListener('submit', (e) => { e.preventDefault(); if (hits[0]) takeHit(0); });
  box.querySelector('.gl-search').addEventListener('keydown', (e) => { if (e.key === 'Escape') { e.stopPropagation(); closeFind(); box.querySelector('.gl-find').focus(); } });
  box.addEventListener('click', (e) => {
    const b = e.target.closest('button');
    if (!b) return;
    if (b.dataset.z) globe?.zoom(Number(b.dataset.z));
    else if (b.classList.contains('gl-home')) pickRegion(HOME);
    else if (b.classList.contains('gl-find')) { box.querySelector('.gl-search').hidden = false; box.querySelector('.gl-search input').focus(); }
    else if ('findClose' in b.dataset) closeFind();
    else if (b.dataset.hit) takeHit(Number(b.dataset.hit));
    else if ('up' in b.dataset) up();
    else if (b.dataset.to) goTo(b.dataset.to);
    else if ('fly' in b.dataset) flyStages();
    else if ('open' in b.dataset) document.querySelector(`#rvTours .tc-card[data-tour="${CSS.escape(tour.id)}"]`)?.click();
    else if ('view' in b.dataset) $('pvAside').scrollIntoView({ behavior: calm() ? 'auto' : 'smooth', block: 'start' });
  });
}
function frame(steps, chip = '', codes = []) {
  const here = steps.at(-1);
  box.querySelector('.gl-crumb').innerHTML = `${steps.length > 1 ? `<button type="button" class="gl-back" data-up aria-label="Back to ${escapeHtml(steps.at(-2)[1])}">‹</button>` : ''}${steps.slice(0, -1).map(([k, n]) => `<button type="button" class="gl-step" data-to="${k}">${escapeHtml(n)}</button><i>/</i>`).join('')}${flagRow(codes)}<b>${escapeHtml(here[1])}</b>`;
  const c = box.querySelector('.gl-chip');
  c.innerHTML = chip; c.hidden = !chip;
  box.querySelector('.gl-home').hidden = steps.length > 1 || mode === 'routes';   // (Routes: in the row under the globe)
  box.querySelector('.gl-find').hidden = mode !== 'routes';
  globe?.setPad(mode === 'routes' ? 62 : 56, chip ? c.offsetHeight + 20 : 16);
}

// ---------- going places ----------
const redraw = () => (mode === 'tours' ? document.dispatchEvent(new CustomEvent('bf:tour-region')) : renderRouteCards());
function goTo(level) {
  flight++;
  if (level === 'world') { cont = region = tour = null; }
  if (level === 'cont') region = null;
  if (level === 'region') tour = null;
  if (mode === 'routes' && selectedPlace()) goHome(); else redraw();   // (goHome: no place picked, the preview emptied, the list drawn again)
}
/** A region picked on the globe. The home island on Routes: its painted map. */
export function pickRegion(k) {
  flight++; tour = null;
  if (mode === 'routes' && k === HOME) { openPlace(HOME_PLACE, null); return; }
  region = k; cont = mode === 'routes' ? continentOf(k) : null;
  if (mode === 'routes') { const ps = regionPlaces().get(k) || []; if (ps.length === 1 && !ps[0].city) { openPlace(ps[0].key, ps[0].cards[0].id); return; } }   // (one route there: straight to it)
  if (mode === 'tours') { const mine = TOURS.filter((t) => regionOfTour(t) === k); if (mine.length === 1) tour = mine[0]; }
  if (mode === 'routes' && selectedPlace()) goHome(); else redraw();
}
/** A continent picked on the Routes globe (one with a single country to show: that country). */
function pickContinent(c) {
  const l = CONTINENTS[c].regions.filter((k) => regionPlaces().has(k));
  if (l.length === 1) { pickRegion(l[0]); return; }
  cont = c; goTo('cont');
}
/** One level back: a route → its country (or, the only one there, its continent) → the continent → the world. */
function up(byHand = false) {
  if (mode === 'tours') { goTo(tour && !byHand ? 'region' : 'world'); return; }
  const m = regionPlaces(), alone = CONTINENTS[cont]?.regions.filter((k) => m.has(k)).length < 2;
  goTo(selectedPlace() && (m.get(region)?.length > 1 || m.get(region)?.[0]?.city) ? 'region' : region && cont && !alone ? 'cont' : 'world');
}
/** A place's card, as if it had been clicked in its row (js/app/routes-menu.js picks it). */
function openPlace(place, id) { document.dispatchEvent(new CustomEvent('bf:pick-place', { detail: { place, id } })); }
/** A tour picked (its card, or on the globe): its line. */
export function showTour(def) { if (!globeOn() || mode !== 'tours') return; flight++; tour = def; region = regionOfTour(def); redraw(); }

// ---------- the search on the Routes globe ----------
const plain = (s) => String(s).normalize('NFD').replace(/[\u0300-\u036f’']/g, '').toLowerCase();
let hits = [];
function search() {
  const q = plain(box.querySelector('.gl-search input').value.trim()), all = [];
  if (q) {
    for (const [c, v] of Object.entries(CONTINENTS)) all.push({ name: v.name, sub: 'Continent', go: () => pickContinent(c) });
    const m = new Map();
    for (const p of places()) for (const c of p.cards) {
      const list = c.city ? c.routes : [c];
      if (c.city && p.key !== HOME_PLACE) all.push({ name: p.name, sub: 'City map', codes: regionCodes(factOf(list[0] || c).region), go: () => openPlace(p.key, null) });
      for (const r of list) {
        const f = factOf(r);
        if (p.at || p.key === HOME_PLACE) m.set(f.region, (m.get(f.region) || 0) + 1);
        all.push({ name: c.city ? f.name : c.group === 'My routes' ? c.name : p.name, sub: c.city ? p.name : REGION_NAMES[f.region] && !['other', 'mine'].includes(f.region) ? regionLabel(f.region) : f.where || p.name, codes: regionCodes(f.region), go: () => openPlace(p.key, r.id) });
      }
    }
    for (const [k, n] of m) if (k !== 'other' && k !== 'mine') all.push({ name: REGION_NAMES[k], sub: many(n, 'route'), codes: regionCodes(k), go: () => pickRegion(k) });
  }
  const at = (h) => plain(h.name).indexOf(q);
  hits = all.filter((h) => at(h) >= 0).sort((a, b) => (at(a) > 0) - (at(b) > 0)).slice(0, 12);
  box.querySelector('.gl-hits').innerHTML = hits.map((h, i) => `<button type="button" data-hit="${i}">${flagRow(h.codes || [])}<span>${escapeHtml(h.name)}</span><small>${escapeHtml(h.sub)}</small></button>`).join('') || (q ? '<p>Nothing by that name.</p>' : '');
}
function closeFind() { hits = []; const s = box?.querySelector('.gl-search'); if (!s) return; s.hidden = true; s.querySelector('input').value = ''; s.querySelector('.gl-hits').innerHTML = ''; }
/** A result taken: the filters off first (they could be hiding it). */
function takeHit(i) { const h = hits[i]; if (!h) return; routesFilter.len = routesFilter.hills = 'any'; closeFind(); h.go(); }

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
  const f = item && factOf(item);
  const chip = f ? `<div><b>${escapeHtml(sp.name)}</b><small>${f.km != null ? `${fmtDist(f.km * 1000, 1)} ${distUnit()}` : ''}${f.climb != null ? ` · ${Math.round(fmtElev(f.climb)).toLocaleString()} ${elevUnit()}` : ''}</small></div><button type="button" class="primary" data-view>See the ride</button>` : '';
  const live = (c) => CONTINENTS[c].regions.filter((k) => byRegion.has(k)), count = (ks) => ks.reduce((a, k) => a + byRegion.get(k).reduce((b, p) => b + routesOf(p).length, 0), 0);
  frame([['world', 'World'], ...(cont ? [['cont', CONTINENTS[cont].name]] : []), ...(region ? [['region', regionLabel(region)]] : []), ...(sp ? [['place', sp.name]] : [])], chip, region ? regionCodes(region) : []);
  strip(live, count, byRegion);
  box.querySelector('.gl-chip').classList.toggle('narrow-only', true);
  if (!globe) return;
  const mine = cont ? live(cont) : [], all = [...byRegion.keys()];
  globe.setRegions(all, region ? [region] : mine, cont ? all.filter((k) => !mine.includes(k)) : [], (k) => (cont ? k : continentOf(k) || k)); globe.setLine(null);
  globe.setLevel(region ? 'region' : cont ? 'continent' : 'world', true);
  const pins = [];   // (this level's only: no neighbours' labels)
  if (region) for (const p of byRegion.get(region) || []) pins.push({ key: `p-${p.key}`, at: p.at, cls: `rt ${sp === p ? 'on' : ''}`, onPick: () => openPlace(p.key, p.city ? null : p.cards[0].id),
    html: `<span>${escapeHtml(p.name)}</span>${p.city ? `<small>${routesOf(p).length}</small>` : ''}` });
  else if (cont) for (const k of mine) pins.push({ key: `r-${k}`, region: k, at: spread(byRegion.get(k).map(spotOf)).at, cls: 'rt', onPick: () => pickRegion(k),
    html: `${flagRow(regionCodes(k))}<span>${escapeHtml(regionLabel(k))}</span><small>${count([k])}</small>` });
  else for (const [c, v] of Object.entries(CONTINENTS)) if (live(c).length) pins.push({ key: `c-${c}`, region: c, at: v.at, flat: true, cls: 'rt big', onPick: () => pickContinent(c),
    html: `${flagRow([...new Set(live(c).flatMap(regionCodes))].slice(0, 3))}<span>${escapeHtml(v.name)}</span><small>${count(live(c))}</small>` });
  globe.setPins(pins);
  if (item) {
    const key = `route|${item.id}`;
    if (look === key) return;
    look = key; globe.route(sp.at);
    loadRouteItem(item).then((r) => { if (look === key && globe) { const mid = globe.setRibbon(trace(r), item.id); if (mid) globe.route(mid); } }).catch(() => {});
    return;
  }
  globe.setRibbon(null);
  if (region) moveTo(`region|${region}`, () => { const l = (byRegion.get(region) || []).map(spotOf); if (l.length) globe.fit(l, { tilt: 14 }); });
  else if (cont) moveTo(`cont|${cont}`, () => globe.fit(mine.map((k) => spread(byRegion.get(k).map(spotOf)).at), { minDeg: 6 }));
  else moveTo('world', () => globe.world());   // (left turned as it is)
}
/** The row of buttons under the Routes globe: the continents and the home island; inside a continent, its countries. */
function strip(live, count, byRegion) {
  const el = $('globeStrip'), btn = (attr, on, codes, name, n) => `<button type="button" ${attr} class="${on ? 'on' : ''}" aria-pressed="${on}">${flagRow(codes)}${escapeHtml(name)} <small>${n}</small></button>`;
  if (!el) return;
  const html = cont ? live(cont).map((k) => btn(`data-region="${k}"`, k === region, regionCodes(k), regionLabel(k), count([k]))).join('')
    : Object.keys(CONTINENTS).filter((c) => live(c).length).map((c) => btn(`data-cont="${c}"`, false, [], CONTINENTS[c].name, count(live(c)))).join('') + (byRegion.has(HOME) ? btn(`data-region="${HOME}"`, false, [], label(HOME), count([HOME])) : '');
  if (el.dataset.was !== html) { el.innerHTML = html; el.dataset.was = html; el.scrollLeft = 0; }
  const on = el.querySelector('.on'); if (on) el.scrollLeft = on.offsetLeft - el.offsetLeft - 40;
}
function toursOn() {
  const m = new Map();
  for (const t of TOURS) { const k = regionOfTour(t), spots = t.stages.map(stageSpot).filter(Boolean); if (k && spots.length) { if (!m.has(k)) m.set(k, { tours: [], spots: [] }); m.get(k).tours.push(t); m.get(k).spots.push(...spots); } }
  const stops = tour ? tour.stages.map((st) => ({ st, at: stageSpot(st) })).filter((s) => s.at) : [];
  frame([['world', 'World'], ...(region ? [['region', label(region)]] : []), ...(tour ? [['tour', tour.name]] : [])],
    tour ? `<div><b>${escapeHtml(tour.name)}</b><ol>${tour.stages.map((s) => `<li>${escapeHtml(s.name)}</li>`).join('')}</ol></div><button type="button" class="hbtn" data-fly>Fly the stages</button><button type="button" class="primary" data-open>Open the tour</button>` : '');
  box.querySelector('.gl-chip').classList.remove('narrow-only');
  if (!globe) return;
  globe.setRegions(m.keys(), region ? [region] : []); globe.setLevel(region || tour ? 'region' : 'world');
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
  if (m !== mode) { mode = m; cont = region = tour = null; closeFind(); look = ''; flight++; if (m === 'routes') setSelectedPlace(null); }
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
    return createGlobe({ canvas, labels: box.querySelector('.gl-pins'), light: window.BFTheme?.mode() === 'light', calm: calm(), onRegion: (k) => { if (mode === 'routes' && !cont && continentOf(k)) pickContinent(continentOf(k)); else pickRegion(k); },
      onZoomOut: () => up(true),
      onZoomIn: (la, lo) => { if (mode === 'routes') { zoomInto(la, lo); return; } let best = null, d = 14; const near = TOURS.map((t) => [regionOfTour(t), t.stages.map(stageSpot).filter(Boolean)]);
        for (const [k, s] of near) if (k && s.length && k !== HOME) { const a = spread([[la, lo], spread(s).at]).deg * 2; if (a < d) { d = a; best = k; } } if (best) { look = ''; pickRegion(best); } } });
  })();
  const mine = making;
  try {
    const g = await mine;
    if (making !== mine) { g.dispose(); return; }   // (a ride started meanwhile)
    globe = g; making = null; box.classList.remove('wait');
    globe.start(lastAt || (mode === 'routes' ? [40, -22] : [30, -32])); look = cont || region || tour || selectedPlace() ? '' : mode === 'routes' ? 'world' : 'tours|null|undefined';
    syncGlobe();
  } catch (err) {
    if (making !== mine) return;
    making = null; log('app', `No globe: ${err?.message || err}`, 'error');
    setGlobeOn(false); box.remove(); goHome();   // (the menu as it was)
  }
}
/** Zoomed in by hand on Routes: the nearest continent, or the nearest country in it. */
function zoomInto(la, lo) {
  const m = regionPlaces(), to = cont ? CONTINENTS[cont].regions.filter((k) => m.has(k)).map((k) => [k, spread(m.get(k).map(spotOf)).at]) : Object.entries(CONTINENTS).filter(([, v]) => v.regions.some((k) => m.has(k))).map(([c, v]) => [c, v.at]);
  const [key, d] = to.map(([k, at]) => [k, spread([[la, lo], at]).deg * 2]).sort((a, b) => a[1] - b[1])[0] || [];
  if (key && d < (cont ? 20 : 45)) (cont ? pickRegion : pickContinent)(key);
}
/** A ride starts: the globe's graphics memory goes back (phones have little); the next visit to the menu makes it again. */
function sleepGlobe() { flight++; making = null; globe?.dispose(); globe = null; look = ''; }
/** Back on the menu after a ride. */
function wakeGlobe() { const v = currentView(); if (v === 'routes') show('routes'); else if (v === 'races' && !$('tourGlobe').hidden) show('tours'); }
$('globeStrip')?.addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) { if (b.dataset.cont) pickContinent(b.dataset.cont); else pickRegion(b.dataset.region); } });
document.addEventListener('bf:view', () => { if (currentView() === 'routes') { mode = null; } wakeGlobe(); });
document.addEventListener('bf:race-tab', wakeGlobe);
document.addEventListener('bf:routes-view', wakeGlobe);   // ([1.26.0] Globe / List)
document.addEventListener('bf:ride-open', sleepGlobe);
document.addEventListener('bf:ride-closed', wakeGlobe);
document.addEventListener('click', (e) => { if (e.target.closest?.('[data-globe-all]')) { goTo('world'); $(mode === 'tours' ? 'tourGlobe' : 'placeMap').scrollIntoView({ behavior: calm() ? 'auto' : 'smooth', block: 'start' }); } });
window.BFTheme?.onChange?.((_, m) => globe?.theme(m === 'light'));
