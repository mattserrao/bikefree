// The main menu's route list: the catalog, the road-graph cities, goal filters and the route cards.
// (Part of the app: js/app.js imports every module in js/app/.)
import { saveSettings } from '../settings.js';
import * as store from '../store.js';
import { drawWorkout, drawTrace } from '../views.js';
import { groupCityItems, cityCardsFirst, defaultRouteId, citySubline, shortName } from '../city-routes.js';
import { $, log, settings, fmtDist, distUnit, fmtElev, elevUnit, escapeHtml } from './core.js';
import { lapView } from './route-options.js';
import { loadPreviewManifest, groupedCards, watchMore, loadIdeas, watchIdeas, renderScenery } from './preview.js';
import { drawCityThumb, openCity, renderCity, renderCityMap, city, showCityInline, hideCityInline } from './city-panel.js';
import { loadRouteItem, previewSelectedRoute, routePicked, setRoutePicked } from './route-loading.js';
import { workoutCache } from './workouts-ui.js';
import { renderPlaceMap, onPlace, selectedPlace, setSelectedPlace, places, onGlobe, HOME_PLACE } from './place-map.js';   // [place map]
import { syncGlobe, globeRegion } from './globe-menu.js';   // [globe]
import { renderCarousels } from './route-carousels.js';   // [france, 15 Dec] the regions' rows
import { placeHero } from './place-hero.js';   // [menu-map]
import { drawTerrainMap } from './terrain-map.js';   // [1.1.0]
import { factOf, passes, routesFilter, sorter, rowHtml as rbRow, filterBarHtml, bindFilterBar, newFilters, filtering, drawRowTraces, loadEffort } from './route-browser.js';   // [1.1.0]
import { renderRouteList } from './route-list.js';   // [1.26.0]

// ---------- Routes ----------
// Demo Hills is an invented test loop: its hills don't exist in the real terrain where it's placed,
// so it gets stylized scenery that shapes itself around the road (and no real horizon).
const DEMO_ROUTE = { id: 'builtin-demo-hills', kind: 'route', name: 'Demo Hills (built-in)', url: 'routes/demo-hills.gpx', scene: 'routes/scenes/demo-hills.json', group: 'Other' };
// [endless] the endless map (js/endless/course.js, js/world/endless-world.js): a world generated as you ride, six biomes in a
// seeded sequence; every mile choose flat, rolling, climb or descend with ◀ ▶
const ENDLESS_ROUTE = { id: 'builtin-endless', routeId: 'endless', kind: 'route', name: 'Endless', park: 'Six biomes · choose the terrain every mile', group: 'Scenic routes — 3D',
  endless: true, free: true, stage: 'production', tags: ['varied'], note: 'A world without end: farmland, northern forest and lakes, alpine mountains, the coast, desert canyons and arctic tundra' };
// [1.4.0] the velodrome (js/velodrome/track.js, js/world/velodrome-world.js): an indoor arena, a 1 km wooden figure 8 — free
// laps as a route, and the default scenery for the FTP test and the workouts
const VELODROME_ITEM = { id: 'builtin-velodrome', routeId: 'velodrome', kind: 'route', name: 'Velodrome', park: 'Indoor arena · 1 km wooden figure 8', group: 'Scenic routes — 3D',
  velodrome: true, stage: 'production', tags: ['flat'], outline: velodromeOutline(12), note: 'An indoor arena: a 1 km wooden figure 8, banked in both bends, one straight over the other on a bridge — flat to ride all the way round. The home of the FTP test and the workouts.' };
// [showcase] the graphics showcase (js/showcase/): an invented volcanic island, drawn by its own renderer
const SHOWCASE_ITEM = { id: 'builtin-showcase', routeId: 'showcase', kind: 'route', name: 'Isla Ceniza', park: SHOWCASE_PARK, group: 'Scenic routes — 3D',
  showcase: true, stage: 'production', tags: ['varied'], outline: showcaseOutline(60), note: 'Graphics showcase, first look: a loop round a volcanic island. The first 1.4 km, the black-sand coast, is finished; the rest is a rough draft.' };
import { showcaseOutline, SHOWCASE_PARK } from '../showcase/course.js';
let routeItems = [];
import { velodromeOutline } from '../velodrome/track.js';
let parkItems = null;
let netItems = [];          // network presets (choose your turns): listed as routes, not as scenery
// [pgh] free-ride road graphs (tools/build_pgh.py → js/graph.js, js/world/graph-world.js): every street, trail and
// bridge. Each city is one card, its routes and free ride in the card's panel. The cities and their card thumbnails come
// from routes/cities/index.json (tools/build_routes.mjs from graph-cities.json), so adding one needs no code change.
let graphCities = [];   // [{id, name, park, note, thumb}]
// [place map] the cities as scenery (workouts and free ride ride their free-ride network: preview.js sceneryFreeItem)
let cityScenery = [];
const graphBase = (id) => `builtin-graph-${id}`;
const graphCityOf = (baseId) => graphCities.find((c) => graphBase(c.id) === baseId);
const graphItem = (c) => ({ id: graphBase(c.id), routeId: `${c.id}-free`, kind: 'route', name: `${c.name} · Free ride`, park: c.park, baseId: graphBase(c.id),
  group: 'Scenic routes — 3D', network: `routes/cities/${c.id}.json`, graph: true, free: true, tags: ['varied'], note: c.note, ...(c.stage ? { stage: c.stage } : {}) });
const routeCache = new Map();
let selectedRouteId = null;
const setSelectedRouteId = (id) => { selectedRouteId = id; };
/** Forget the route list (a route added or removed): the next refreshRouteList builds it again. */
function resetRouteList() { parkItems = null; netItems = []; }

async function loadParks() {
  if (parkItems) return parkItems;
  const profiles = loadEffort();   // [1.26.0]
  const manifest = loadPreviewManifest();   // (alongside the catalog, not before it: PLAN 7.11)
  const cities = graphCities.length ? null : fetch('routes/cities/index.json').then((r) => r.json()).then((j) => { graphCities = j.cities || []; }).catch((err) => log('app', `Could not load the city maps: ${err.message}`, 'error'));
  try {
    const list = await (await fetch('routes/parks/index.json')).json();
    // (retired: the old Pittsburgh map — PGH replaces it. Its files stay for PGH's build tools, the QC tools and the tests)
    parkItems = list.filter((p) => !p.retired && !p.area).map((p) => ({ ...p, routeId: p.id, id: `builtin-park-${p.id}`, kind: 'route', url: p.file, group: 'Scenic routes — 3D' }));
  } catch {
    parkItems = [];
  }
  await Promise.all([cities, profiles]);
  cityScenery = graphCities.map((c) => ({ id: graphBase(c.id), name: c.name, park: c.park, network: `routes/cities/${c.id}.json`, city: true, ...(c.stage ? { stage: c.stage } : {}) }));
  // the road-graph cities (PGH, CNY, SKAN): their free ride, their routes (tools/pgh_routes.mjs [--city <id>]: a few laid
  // out on the graph itself) and your own (from the map planner, kept in settings by segment names so they survive a
  // rebuilt graph). The graph itself loads only when the city's panel opens or one of its routes is picked.
  // A route mapped from elsewhere that follows its original less than 90 % of the way stays in Rough Drafts, marked approximate.
  netItems = [];
  await Promise.all(graphCities.map(async (c) => {
    const network = `routes/cities/${c.id}.json`, baseId = graphBase(c.id);
    const mine = [graphItem(c)];
    try {
      const list = await (await fetch(`routes/cities/${c.id}-presets.json`)).json();
      for (const pr of list) {
        const good = pr.followPct == null || pr.followPct >= 90;
        mine.push({ id: `builtin-graph-${pr.id}`, routeId: pr.id, kind: 'route', name: `${c.name} · ${pr.name}${good ? '' : ' (approximate)'}`, park: c.park, baseId,
          group: 'Scenic routes — 3D', ...(good ? {} : { stage: 'draft' }), network, graph: true, preset: pr.id, tags: pr.tags || [],
          note: (good ? '' : `Approximate: follows ${pr.followPct}% of the original route (${c.name} lacks some of its roads). `) + (pr.note || ''), lengthM: pr.lengthM, climbM: pr.climbM });
      }
    } catch { /* (no routes for this city yet) */ }
    for (const m of (settings.netRoutes || []).filter((x) => x.network === network)) {
      mine.push({ id: m.id, routeId: m.id, kind: 'route', name: `${c.name} · ${m.name}`, park: c.park, baseId, group: 'Scenic routes — 3D', network, graph: true,
        custom: true, keys: m.keys, tags: [], note: 'Your own route' });
    }
    netItems.push(...mine);
  }));
  // (in the cities' order, whichever loaded first)
  const order = new Map(graphCities.map((c, i) => [graphBase(c.id), i]));
  netItems.sort((x, y) => order.get(x.baseId) - order.get(y.baseId));
  await manifest;
  return parkItems;
}

async function refreshRouteList(selectId) {
  const [library, parks] = await Promise.all([store.listLibrary('route').catch(() => []), loadParks(), loadIdeas()]);
  const mine = library.map((r) => ({ ...r, group: 'My routes' }));
  // a city loop with a network is listed as its presets (the loop itself is one of them); it stays a scenery choice
  routeItems = [SHOWCASE_ITEM, VELODROME_ITEM, ENDLESS_ROUTE, ...parks, ...netItems, ...mine];   // (Demo Hills off the list — user, 25 Nov: "The other maps should be removed"; its files stay for the tests)
  if (selectId || !routeItems.some((r) => r.id === selectedRouteId)) selectedRouteId = selectId || defaultRouteId(routeItems);
  // The list shows straight from the catalog (PLAN 7.11): a park's numbers and outline are baked into it
  // (tools/build_routes.mjs), so no GPX or scenery is fetched first. Scenery loads when a ride starts (openWorld).
  renderRouteCards();
  renderScenery();
  document.dispatchEvent(new (document.defaultView?.Event || Event)('bf:routes'));   // ([1.26.0] Today's ride picks from them)
  // then, in the background: your own routes and the demo (no catalog numbers); a park's GPX only when it's previewed
  routesLoaded = Promise.all(routeItems.filter((it) => !it.stats && !it.baseId && !it.graph).map((it) => loadRouteItem(it).catch(() => null)))
    .then(() => { routesLoadedYet = true; renderRouteCards(); renderScenery(); if ($('cityDlg').open || city.inline) { renderCity(); renderCityMap(); } });
  await previewSelectedRoute();
}
let routesLoaded = Promise.resolve(), routesLoadedYet = false;
/** A route's numbers for its card and goal tags: the loaded route, else the catalog's (the same fields). */
const routeStats = (it) => routeCache.get(it.id) || it.stats || null;
const outlines = new Map();
/** A card thumbnail's line: the loaded route's lap, else the catalog's outline (the way out). */
function routeOutline(it) {
  const r = it && routeCache.get(it.id);
  if (r) return lapView(r);
  if (!it?.outline) return null;
  if (!outlines.has(it.id)) outlines.set(it.id, { lat: it.outline.map((p) => p[0]), lon: it.outline.map((p) => p[1]) });
  return outlines.get(it.id);
}

// Ride goals: a filter over the route list. A network preset says its own (varied, new areas…); every route
// also gets flat / hilly from its climbing per km and short / long from its length (one lap or one way).
const GOALS = [['all', 'All'], ['flat', 'Flat'], ['hilly', 'Hilly'], ['short', 'Short'], ['long', 'Long'], ['varied', 'Varied'], ['new', 'New areas']];
function goalTags(it) {
  const r = routeStats(it);
  // ([osnabrueck] a lap loop — a lollipop lap with its turnS too — is measured by its whole lap: the catalog's stats carry
  // no lapLoop, the item does)
  const km = r ? (r.lapM || (r.stageRoute ? r.turnS : r.lapLoop || it.lapLoop ? r.total : r.turnS || r.total)) / 1000 : it.km;
  const climb = r ? (r.lapClimbM ?? (r.oneWay?.ascent ?? r.ascent)) : it.climbM;
  const tags = new Set(it.tags || []);
  if (it.free) return GOALS.map(([k]) => k).filter((k) => tags.has(k));   // a free ride is what you make it
  if (km > 0 && climb != null) {
    const perKm = climb / km;
    if (!tags.has('hilly') && perKm < 6) tags.add('flat');
    if (!tags.has('flat') && perKm >= 12) tags.add('hilly');
    if (!tags.has('long') && km < 15) tags.add('short');
    if (!tags.has('short') && km >= 30) tags.add('long');
  }
  return GOALS.map(([k]) => k).filter((k) => tags.has(k));
}
// ([13 Dec] owner: "Under routes — all / flat / hilly — remove these": no goal chips; the list always shows every route, so a
//  goal saved before can't keep filtering out of sight)
let routeGoal = 'all';
// ([menu-simple 2] the goals as chips over the place's list, no dropdown)
function renderGoalSeg() {
  const el = $('goalChips'); el.innerHTML = ''; el.hidden = true;   // ([13 Dec] the chips removed)
}
$('goalChips').addEventListener('click', (e) => {
  const b = e.target.closest('button[data-goal]');
  if (!b) return;
  routeGoal = b.dataset.goal;
  settings.routeGoal = routeGoal;
  saveSettings(settings);
  renderRouteCards();
});

// A city with a ride network (Pittsburgh) is one card: its presets, free ride and your own routes are in its panel.
let routeCards = [];   // routeItems with each city's items folded into one card (js/city-routes.js)
const CHEVRON = '<svg class="ic chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m9 5 7 7-7 7"/></svg>';
function renderRouteCards() {
  renderGoalSeg();
  routeCards = groupCityItems(routeItems);
  // [place map] the map's pins from the same cards; the list below shows the picked place's
  renderPlaceMap(routeCards, graphCities);
  renderCarousels(places(), HOME_PLACE, graphCityOf(HOME_PLACE)?.groups, routePicked() ? selectedRouteId : null, selectedPlace()?.key, globeRegion());
  syncGlobe();
  renderRouteList();   // [1.26.0] the list view
  const place = selectedPlace();
  const label = Object.fromEntries(GOALS);
  const matches = (it) => goalTags(it).includes(routeGoal);
  // a city shows while any of its routes (or its free ride) suits the goal
  const here = place ? routeCards.filter((it) => place.cards.includes(it)) : routeCards;
  const shown = routeGoal === 'all' ? here : here.filter((it) => (it.city ? [...it.routes, ...(it.free ? [it.free] : [])].some(matches) : matches(it)));
  // the city (Pittsburgh) at the very top, above every park and outside the stage groups (PLAN 6.9)
  const { top, rest } = cityCardsFirst(shown);
  const card = (it) => {
    if (it.city) {
      const n = routeGoal === 'all' ? it.routes.length : it.routes.filter(matches).length;
      let sub = citySubline(it, 0);
      if (routeGoal !== 'all') sub = sub.replace(/\d+ routes?/, `${n} ${label[routeGoal].toLowerCase()} route${n === 1 ? '' : 's'}`);
      if (it.mine.length) sub += ` · ${it.mine.length} yours`;
      const sel = [...it.routes, it.free].find((x) => x?.id === selectedRouteId);
      return `<button class="rcard city-card ${sel ? 'on' : ''}" data-city="${escapeHtml(it.baseId)}" aria-haspopup="dialog"><canvas></canvas>
        <div class="city-text"><b>${escapeHtml(it.name)}</b><div class="rsub">${escapeHtml(sub)}</div>${sel ? `<div class="rsel">Selected · ${escapeHtml(shortName(sel.name))}</div>` : '<div class="rsel muted">Pick a route on the map</div>'}</div>${CHEVRON}</button>`;
    }
    const r = routeStats(it);
    const sub = !r ? (it.graph ? (it.preset ? `${fmtDist(it.lengthM, 1)} ${distUnit()} · ${fmtElev(it.climbM).toLocaleString()} ${elevUnit()} · choose your turns` : 'every street, trail and bridge · free ride') : routesLoadedYet ? 'Could not load' : '…') : r.stageRoute && r.oneWay
      ? `${fmtDist(r.turnS, 1)} ${distUnit()} to the finish · ${fmtElev(r.oneWay.ascent).toLocaleString()} ${elevUnit()}`
      : r.free ? `${r.network.nodes.size} junctions · choose every turn`
      : r.netRide ? `${fmtDist(r.lapM, 1)} ${distUnit()} ${r.netOpen ? 'one way' : 'loop'} · ${fmtElev(r.lapClimbM).toLocaleString()} ${elevUnit()} · choose your turns`
      : r.lapLoop || it.lapLoop ? `${fmtDist(r.total, 1)} ${distUnit()} lap · ${fmtElev(r.ascent).toLocaleString()} ${elevUnit()}`   // ([hetchhetchy] a loop ridden in laps)
      : `${fmtDist(r.turnS || r.total, 1)} ${distUnit()} each way · ${fmtElev(r.ascent).toLocaleString()} ${elevUnit()}`;
    const tags = goalTags(it);
    return `<button class="rcard ${routePicked() && it.id === selectedRouteId ? 'on' : ''}" data-id="${it.id}"><canvas></canvas>
      <div><b>${escapeHtml(it.name.replace(' (built-in)', ''))}</b><div class="rsub">${escapeHtml(it.park || it.group)} · ${sub}</div>${tags.length ? `<div class="rtags">${tags.map((t) => `<span>${label[t]}</span>`).join('')}</div>` : ''}</div></button>`;
  };
  $('routeCards').innerHTML = (shown.length ? '' : '<p class="muted">No routes for that goal yet.</p>') + groupedCards([...top, ...rest], card, selectedRouteId)   /* (the city cards first in their section: Production or In Progress) */;
  watchIdeas($('routeCards')); watchMore($('routeCards'));
  renderPlaceView(place, shown, (it) => routeSub(it));
  drawThumbs();
}
/** A route card's line of numbers (length, climbing, the kind of ride). */
function routeSub(it) {
  const r = routeStats(it);
  return !r ? (it.graph ? (it.preset ? `${fmtDist(it.lengthM, 1)} ${distUnit()} · ${fmtElev(it.climbM).toLocaleString()} ${elevUnit()}` : 'every street, trail and bridge · free ride') : it.endless ? 'never ends · choose the terrain every mile' : routesLoadedYet ? 'Could not load' : '…') : r.stageRoute && r.oneWay
    ? `${fmtDist(r.turnS, 1)} ${distUnit()} to the finish · ${fmtElev(r.oneWay.ascent).toLocaleString()} ${elevUnit()}`
    : r.free ? `${r.network.nodes.size} junctions · choose every turn`
    : r.netRide ? `${fmtDist(r.lapM, 1)} ${distUnit()} ${r.netOpen ? 'one way' : 'loop'} · ${fmtElev(r.lapClimbM).toLocaleString()} ${elevUnit()}`
    : r.lapLoop || it.lapLoop ? `${fmtDist(r.total, 1)} ${distUnit()} lap · ${fmtElev(r.ascent).toLocaleString()} ${elevUnit()}`
    : r.endless ? 'never ends · choose the terrain every mile'
    : `${fmtDist(r.turnS || r.total, 1)} ${distUnit()} each way · ${fmtElev(r.ascent).toLocaleString()} ${elevUnit()}`;
}

// [menu-map] (user, 1 Dec) a picked place: its own map where the US map was — a city its streets and routes (tap a line,
// city-panel.js), a scenic route its line, Endless and your own routes a picture — and its routes listed below the map
// (no cards, no Production / In Progress headings: the place's routes, as a list)
function renderPlaceView(place, shown) {
  $('placeRoutes').hidden = !place;
  $('routeCards').hidden = !!place;
  const cityHere = place?.cards.find((c) => c.city);
  // ([1.1.0] the shared filter bar over the list: Length, Terrain, Sort — the map picks the region; Plan your own beside it)
  $('routeFilter').innerHTML = filterBarHtml(routesFilter, { region: false, extra: `${filtering(routesFilter) ? '<button type="button" class="link" data-rb-clear>Clear</button>' : ''}${cityHere ? '<span class="spacer"></span><button type="button" class="hbtn" data-rb-plan>Plan your own</button>' : ''}` });
  $('cityExtras').hidden = true;
  if (!place) { hideCityInline(); return; }   // ([globe] the whole world: only the filters and the rows)
  $('pmCity').hidden = !cityHere;
  $('cityList').hidden = !cityHere;
  $('citySeg').hidden = !cityHere || !city.seg;
  $('placeList').hidden = !!cityHere;
  if (cityHere) {
    $('pmRoute').hidden = true; $('pmHeroBox').hidden = true; $('addGpxHere').hidden = true;
    $('cityFree').parentElement.hidden = true;   // ([menu review, user: one way in to Free ride] the Free ride tab rides the map's network)
    showCityInline(cityHere.baseId);
    return;
  }
  hideCityInline();
  $('addGpxHere').hidden = place.key !== 'mine';   // ([menu-simple 2] your routes: add another here)
  const by = sorter(routesFilter), all = shown.filter((it) => !it.city), rows = all.filter((it) => it.endless || passes(factOf(it), routesFilter));
  if (by) rows.sort((a, b) => by(factOf(a), factOf(b)));
  // ([1.1.0] the shared route row; Endless and your own GPX routes keep their numbers line)
  $('placeList').innerHTML = rows.length ? rows.map((it) => {
    const on = routePicked() && it.id === selectedRouteId, f = factOf(it);
    return rbRow({ ...f, name: shortName(it.name.replace(' (built-in)', '')), where: f.km == null ? routeSub(it) : f.where }, { on, liCls: 'city-row', cls: 'city-row-btn' });
  }).join('') : `<li class="muted city-none">No routes here${all.length ? ' match the filters. <button type="button" class="link" data-rb-clear>Clear the filters</button>' : ' yet'}.</li>`;
  drawRowTraces($('placeList'));
  // the place's map: the chosen route's line (a scenic route), else its picture (Endless: nowhere on a map)
  const sel = all.find((it) => it.id === selectedRouteId) || all[0];
  if (onGlobe(place)) return;   // ([globe] the route's line stands on the globe)
  const line = sel && !sel.endless ? routeOutline(sel) : null;
  $('pmRoute').hidden = !line;
  const hero = !line ? placeHero(place) : null;
  $('pmHeroBox').hidden = !hero;
  if (hero && $('pmHero').getAttribute('src') !== hero) $('pmHero').src = hero;
  // ([1.1.0] owner: the places match Côte des Brumes — a terrain-coloured map under the route, js/app/terrain-map.js)
  const stops = (routeCache.get(sel?.id)?.stops || []).map((st) => ({ name: st.name, i: Math.round(st.atM / 10) }));
  if (line) requestAnimationFrame(() => drawTerrainMap($('pmTrace'), line, { id: sel.id, stops, indoor: !!sel.velodrome }));
  // (the outline has no heights: the route loaded, the map drawn again with them)
  if (line && sel && !routeCache.has(sel.id)) loadRouteItem(sel).then(() => { if (selectedPlace() === place) renderPlaceView(place, shown); }).catch(() => {});
}
document.addEventListener('bf:view', (e) => { if (e.detail === 'routes') { renderRouteCards(); requestAnimationFrame(drawThumbs); } });   // ([1.0.2] unmarked again; the thumbnails drawn now they're on screen)
$('addGpxHere').addEventListener('click', () => $('gpxFile').click());
// [france, 15 Dec] a card in the regions' rows: its place in the map space, its route in the preview
$('routeCarousels').addEventListener('click', (e) => {
  if (e.target.closest('[data-add-gpx]')) { $('gpxFile').click(); return; }
  const card = e.target.closest('.tc-card[data-place]');
  if (card) pickPlace({ ...card.dataset });
});
document.addEventListener('bf:pick-place', (e) => pickPlace(e.detail, true));   // ([globe] a label on the globe)
function pickPlace({ place, id }, fromGlobe = false) {
  setSelectedPlace(place);
  const p = places().find((x) => x.key === place);
  if (p?.scenery) { settings.scenery = p.scenery; saveSettings(settings); }
  setRoutePicked(!!id);
  if (id) selectedRouteId = id;
  backTo = { place, id };
  renderRouteCards(); renderScenery(); previewSelectedRoute();
  if (!fromGlobe) requestAnimationFrame(() => ((id && narrow()) ? $('pvAside') : $('placeMap')).scrollIntoView?.({ behavior: 'smooth', block: 'start' }));
}
let backTo = null;   // (the card that was picked: "‹ Routes" goes back to it)
const narrow = () => typeof matchMedia === 'function' && matchMedia('(max-width: 1080px)').matches;
for (const id of ['routeFilter', 'routeCarousels']) $(id).addEventListener('click', (e) => {
  if (e.target.closest('[data-rb-clear]')) { Object.assign(routesFilter, newFilters()); renderRouteCards(); }
  if (e.target.closest('[data-rb-plan]')) $('cityPlan').click();
});
// [1.1.0] the Routes filters
bindFilterBar($('routeFilter'), routesFilter, () => renderRouteCards());
$('placeList').addEventListener('click', (e) => {
  const row = e.target.closest('.city-row-btn');
  if (!row) return;
  setRoutePicked(true);
  selectedRouteId = row.dataset.id;
  renderRouteCards();
  previewSelectedRoute();
  // [1.6.2] (review) a phone: the preview is under the whole list — go to it, and its "‹ Routes" comes back to this row
  if (stacked()) requestAnimationFrame(() => $('pvAside').scrollIntoView?.({ behavior: 'smooth', block: 'start' }));
});
const stacked = () => { const a = $('pvAside')?.getBoundingClientRect(), l = $('placeList')?.getBoundingClientRect(); return !!(a && l && a.height && a.top >= l.bottom - 1); };
$('pvBack')?.addEventListener('click', () => {
  const esc = (v) => (globalThis.CSS?.escape ? CSS.escape(String(v)) : String(v));
  const row = !$('placePanel').hidden && $('cityList').querySelector('.city-row-btn.on, .city-row.on');
  const card = backTo && $('routeCarousels').querySelector(backTo.id ? `.tc-card[data-id="${esc(backTo.id)}"]` : `.tc-card[data-place="${esc(backTo.place)}"]`);
  (row || card || $('routeCarousels')).scrollIntoView?.({ behavior: 'smooth', block: 'center' });
});

// Card thumbnails need a laid-out canvas, so draw them whenever their pane is visible.
function drawThumbs() {
  for (const c of document.querySelectorAll('#routeCards canvas, #sceneCards canvas')) {
    if (!c.clientWidth) continue;
    const cityId = c.closest('.rcard').dataset.city;
    if (cityId) { drawCityThumb(c, routeCards.find((x) => x.city && x.baseId === cityId)); continue; }
    const id = c.closest('.rcard').dataset.id;
    const cityScene = routeCards.find((x) => x.city && x.baseId === id);   // ([place map] a city as scenery)
    if (cityScene) { drawCityThumb(c, cityScene); continue; }
    const r = routeOutline(routeItems.find((x) => x.id === id) || parkItems?.find((x) => x.id === id));
    if (r) drawTrace(c, r, 0);
  }
  for (const c of document.querySelectorAll('#workoutList canvas')) {
    const w = workoutCache.get(c.closest('.wrow').dataset.id);
    if (w && c.clientWidth) drawWorkout(c, w, 0, settings.ftp, 1, { compact: true });
  }
}
// [place map] a place picked on the map: its scenery for workouts and free rides, its first route selected, its list shown
onPlace((place) => {
  if (place) {
    if (place.scenery) { settings.scenery = place.scenery; saveSettings(settings); }
    const first = place.cards[0];
    const pick = first?.city ? (first.routes.find((r) => r.id === selectedRouteId) || first.routes[0] || first.free) : first;
    if (pick && !place.cards.some((c) => c.id === selectedRouteId || c.routes?.some((r) => r.id === selectedRouteId))) selectedRouteId = pick.id;
  }
  setRoutePicked(false);   // ([1.0.2] another place (a slice, or back home): the preview empty until a route is picked there)
  renderRouteCards(); renderScenery();
  previewSelectedRoute();
});
$('routeCards').addEventListener('click', (e) => {
  const card = e.target.closest('.rcard');
  if (!card) return;
  if (card.dataset.city) { openCity(card.dataset.city); return; }
  setRoutePicked(true);
  selectedRouteId = card.dataset.id;
  for (const c of $('routeCards').querySelectorAll('.rcard')) c.classList.toggle('on', c === card);
  previewSelectedRoute();
});

export {
  routeItems, parkItems, netItems, cityScenery, graphCityOf, routeCache, selectedRouteId, setSelectedRouteId, resetRouteList,
  refreshRouteList, routesLoaded, routeOutline, GOALS, goalTags, routeGoal, routeCards, renderRouteCards,
  drawThumbs, VELODROME_ITEM,
};
