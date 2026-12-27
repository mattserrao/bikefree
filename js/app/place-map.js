// The Routes screen's places ([france, 15 Dec 2026] owner: "deprecate 'slices' for routes and instead use regional carousel",
// "keep [the painted map] large on top"). One map space at the top — Côte des Brumes' painted map, the menu's own place —
// and under it the regional carousels (js/app/route-carousels.js), in the Races / Tours cards' design. Picking a card opens
// its place in the map's space (a city: its streets and routes; a route: its line); "Côte des Brumes" goes back.
// (Before: pins on drawn maps of the United States, Europe, Italy and Colombia, as slices beside the painted map.)
//
// Pure helpers (placeOf, buildPlaces, countryOf) are exported for the tests; the DOM side is renderPlaceMap / onPlace.

/**
 * Which place a route card belongs to: { key, name, sub, at: [lat, lon] | null, scenery, stage, bubble }.
 * cards: the menu's route cards (city cards folded: js/city-routes.js groupCityItems); cities: routes/cities/index.json.
 */
export function placeOf(it, cities = []) {
  if (it.city) {
    const c = cities.find((x) => `builtin-graph-${x.id}` === it.baseId);
    return { key: it.baseId, name: it.name, sub: it.park, at: c?.at || null, scenery: it.baseId, stage: it.stage, city: true };
  }
  if (it.velodrome) return { key: 'velodrome', name: 'Velodrome', sub: it.park, at: null, scenery: it.id, stage: it.stage, bubble: 'Indoors' };   // [1.4.0]
  if (it.endless) return { key: 'endless', name: 'Endless', sub: 'A world without end', at: null, scenery: null, stage: it.stage, bubble: 'Anywhere' };
  if (it.group === 'My routes' || it.custom) return { key: 'mine', name: 'Your routes', sub: 'GPX files you added', at: null, scenery: null, bubble: 'Yours' };
  const at = it.outline?.[0] || (it.stats?.lat ? [it.stats.lat[0], it.stats.lon[0]] : null);
  return { key: it.id, name: shortPlace(it.name), sub: it.park, at, scenery: it.id, stage: it.stage };
}
const shortPlace = (name) => String(name || '').replace(' (built-in)', '').split(' · ')[0];

/** The places from the route cards, in card order (one per key), each with its cards. */
export function buildPlaces(cards, cities = []) {
  const places = new Map();
  for (const it of cards) {
    const p = placeOf(it, cities);
    if (!places.has(p.key)) places.set(p.key, { ...p, cards: [] });
    places.get(p.key).cards.push(it);
  }
  const list = [...places.values()];
  for (const p of list) {
    // (a made-up place — Long Valley — has a spot on the planet for its sun and sky, not on a map)
    if (/\bfictional\b/i.test(`${p.sub} ${p.name}`)) { p.at = null; p.bubble = 'Fictional'; }
    else if (p.at) p.country = countryOf(p.sub);
  }
  return list;
}
// the country of a place abroad, from its description ("Gap → Alpe d'Huez, French Alps …", "Osnabrück, Lower Saxony,
// Germany"); the last named wins ("…, Bavaria, Germany")
const COUNTRIES = [['France', /\b(France|French)\b/], ['Germany', /\b(Germany|German)\b/], ['Italy', /\b(Italy|Italian)\b/],
  ['Taiwan', /\bTaiwan\b/], ['Isle of Man', /\b(Isle of Man|Manx)\b/], ['Vietnam', /\bVietnam\b/], ['Iceland', /\bIceland\b/], ['Kenya', /\bKenya\b/], ['Rwanda', /\bRwanda\b/], ['Brazil', /\bBrazil\b/], ['Britain', /\bBritain\b/], ['Canary Islands', /\bCanary Islands\b/], ['Morocco', /\b(Morocco|Moroccan)\b/], ['Egypt', /\b(Egypt|Egyptian)\b/], ['Chile', /\b(Chile|Chilean)\b/], ['Argentina', /\b(Argentina|Argentine)\b/], ['Australia', /\b(Australia|Australian)\b/], ['South Africa', /\b(South Africa)\b/], ['Norway', /\b(Norway|Norge)\b/], ['New Zealand', /\b(New Zealand|Aotearoa)\b/], ['Greece', /\b(Greece|Greek)\b/], ['Japan', /\b(Japan|Japanese)\b/], ['Spain', /\b(Spain|Spanish)\b/], ['Switzerland', /\b(Switzerland|Swiss)\b/], ['Austria', /\b(Austria|Austrian)\b/],
  ['Belgium', /\b(Belgium|Belgian)\b/], ['Netherlands', /\b(Netherlands|Dutch)\b/], ['Denmark', /\b(Denmark|Danish)\b/],
  ['Portugal', /\b(Portugal|Portuguese)\b/], ['Romania', /\b(Romania|Romanian)\b/], ['United Kingdom', /\b(United Kingdom|UK|England|Scotland|Wales)\b/],
  ['Ireland', /\b(Ireland|Irish)\b/], ['Norway', /\b(Norway|Norwegian)\b/], ['Canada', /\bCanada\b/], ['Mexico', /\bMexico\b/], ['Colombia', /\bColombia\b/], ['Peru', /\bPeru\b/], ['Bolivia', /\bBolivia\b/],   // ([km18, 12 Dec] KM 18, Cali)
  ['Pakistan', /\bPakistan\b/], ['Kyrgyzstan', /\b(Kyrgyzstan|Kyrgyz)\b/], ['Sri Lanka', /\bSri Lanka\b/], ['United Arab Emirates', /\bUnited Arab Emirates\b/], ['Montenegro', /\bMontenegro\b/],   // [new regions 2, 22 Dec 2026]
  ['Monaco', /\bMonaco\b/],   // [monaco, 27 Dec 2026] too small to draw: in France's group on the globe
  ['Hawaii', /\bHawaii\b/], ['Alaska', /\bAlaska\b/]];
export function countryOf(sub) {
  const s = String(sub || '');
  let best = null, at = -1;
  for (const [name, re] of COUNTRIES) {
    const m = re.exec(s);
    if (m && m.index >= at) { best = name; at = m.index; }
  }
  return best || 'Abroad';
}

// ---------- the DOM ----------
let current = [];
let selected = null;
let onPick = () => {};

/** Called when a place is picked (or cleared: null). */
export function onPlace(fn) { onPick = fn; }
export const selectedPlace = () => current.find((p) => p.key === selected) || null;
export function setSelectedPlace(key) { selected = key; }
export const places = () => current;

// [menu home, 11 Dec] (user: "Main menu should now show 'long valley' map by default") the menu opens on Côte des Brumes' own map
export const HOME_PLACE = 'builtin-graph-longvalley';
let homeAnnounced = false;
// [globe, 16 Dec 2026] (owner: "Cote des Brumes … the game is trending towards a different direction" → the home island, no longer
// where the menu opens) With the globe (js/app/globe-menu.js; no WebGL: as before) nothing is picked at first: the globe is the
// map space. A scenic route stays on it (its line stands up there); a city, Endless, the velodrome and your own files open here.
let globe = false;
export const setGlobeOn = (v) => { globe = !!v; };
export const globeOn = () => globe;
/** Whether the globe shows this place (or none), so its own map stays closed. */
export const onGlobe = (p) => globe && (!p || (!!p.at && !p.city && p.key !== 'mine' && p.key !== 'velodrome'));
/** Back to the globe; with none, to Côte des Brumes' map. */
export function goHome() { selected = globe ? null : HOME_PLACE; onPick(selectedPlace()); }

/** The map space: the picked place's name and way back, Côte des Brumes when nothing else is picked. */
export function renderPlaceMap(cards, cities) {
  const root = document.getElementById('placeMap');
  if (!root) return;
  current = buildPlaces(cards, cities);
  if (selected && !current.some((p) => p.key === selected)) selected = null;
  const home = current.find((p) => p.key === HOME_PLACE);
  if (!selected && home && !globe) {
    selected = HOME_PLACE;
    // (its routes picked as a tap on it would: once, after this render)
    if (!homeAnnounced) { homeAnnounced = true; queueMicrotask(() => onPick(selectedPlace())); }
  }
  const sp = selectedPlace(), atHome = !globe && !!sp && sp.key === HOME_PLACE, flat = !!sp && !onGlobe(sp);
  root.hidden = !sp && !globe;
  const box = document.getElementById('globeBox'); if (box) box.hidden = !globe || flat;
  const strip = document.getElementById('globeStrip'); if (strip) strip.hidden = !globe || flat;
  const to = document.getElementById('pmBackTo'); if (to) to.textContent = globe ? 'All places' : 'Côte des Brumes';
  root.classList.toggle('at-home', atHome); root.classList.toggle('has-place', flat);
  const back = document.getElementById('pmBack'); if (back) back.hidden = atHome || (!home && !globe);
  const place = document.getElementById('pmPlace');
  if (place) {
    place.hidden = !flat;
    if (sp) { document.getElementById('pmName').textContent = sp.name; document.getElementById('pmSub').textContent = sp.sub && !String(sp.sub).startsWith(sp.name) ? sp.sub : ''; }
  }
  // (a city's routes are listed under its streets; every other place's are the cards below)
  const panel = document.getElementById('placePanel');
  if (panel) panel.hidden = !sp?.city || atHome || (globe && sp.key === HOME_PLACE);
}
if (typeof document !== 'undefined') document.getElementById('pmBack')?.addEventListener('click', goHome);
