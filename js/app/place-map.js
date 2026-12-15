// The main menu's map (user, 30 Nov 2026: "Main menu to an interactive map … choose workout / free ride later"; chose
// an illustrated map of all US locations in the app's colours, floating bubbles for places outside the US, pick a
// place then the ride type, the map replacing the route list with the list in a panel).
//
// Every place you can ride is a pin on a drawn map of the lower 48 (js/app/us-map-data.js, tools/build_us_map.mjs):
// a road-graph city (CNY, SKAN, PGH, NYC, Out West) or a scenic route (Big Sur, Going-to-the-Sun, Hetch Hetchy …).
// [europe inset] (owner, 3 Dec 2026) The European places (Alpe d'Huez, Osnabrück) are pins on a small map of
// western/central Europe in the US map's Atlantic corner, like an atlas inset (js/app/eu-map-data.js,
// tools/build_eu_map.mjs); tapping it (not a pin) opens the whole of Europe in the map's space, "United States" goes
// back. Places with no spot on either map (Endless, your own routes, the fictional Long Valley) are bubbles in a strip
// below the map, clear of the pins.
// Picking a place opens its panel: the ride type (Route, Workout, Free ride) and, below, that place's routes — the
// route list, the workouts (with the place as scenery) or its free ride (the place as scenery).
//
// Pure helpers (albers, euProject, placeOf, buildPlaces, placeLabels) are exported for the tests; the DOM side is
// renderPlaceMap / onPlace.
import { US_MAP } from './us-map-data.js';
import { EU_MAP } from './eu-map-data.js';
import { IT_MAP } from './it-map-data.js';   // [italy, 15 Dec] the Italy slice (tools/build_it_map.mjs)
import { CO_MAP } from './co-map-data.js';   // [colombia, 13 Dec] the Colombia slice (tools/build_co_map.mjs)

const RAD = Math.PI / 180;
/**
 * A conic equal-area, as d3's geoConicEqualArea().parallels([p1, p2]).rotate([-lon0, 0]).center([clon, lat0])
 * .scale(k).translate([tx, ty]): (lat, lon) → [x, y].
 */
export function conicEqualArea({ p1, p2, lon0, lat0, clon = 0, k, tx, ty }) {
  const s0 = Math.sin(p1 * RAD), n = (s0 + Math.sin(p2 * RAD)) / 2, c = 1 + s0 * (2 * n - s0), r0 = Math.sqrt(c) / n;
  const raw = (l, p) => { const r = Math.sqrt(c - 2 * n * Math.sin(p)) / n; return [r * Math.sin(l * n), r0 - r * Math.cos(l * n)]; };
  const ctr = raw(clon * RAD, lat0 * RAD);
  return (lat, lon) => {
    let l = lon - lon0; l = ((l + 540) % 360) - 180;
    const [x, y] = raw(l * RAD, lat * RAD);
    return [tx + k * (x - ctr[0]), ty - k * (y - ctr[1])];
  };
}
// d3.geoAlbersUsa's lower 48 at scale 1300, translate [487.5, 305] (the frame us-atlas's albers files are drawn in):
// parallels 29.5° and 45.5°, rotated 96° west, centred at (−0.6°, 38.7°) in the rotated frame
const ALB = conicEqualArea({ p1: 29.5, p2: 45.5, lon0: -96, clon: -0.6, lat0: 38.7, k: 1300, tx: 487.5, ty: 305 });
/** (lat, lon) → [x, y] on the map's 975 × 610 box (the lower 48's Albers). */
export const albers = (lat, lon) => ALB(lat, lon);
/** On the lower 48's map (not Alaska, Hawaii or abroad)? */
export const inLower48 = (lat, lon) => lat > 24 && lat < 49.6 && lon > -125.5 && lon < -66.5;
/** (lat, lon) → [x, y] on the Europe map's box (EU_MAP.width × height: the projection tools/build_eu_map.mjs drew it in). */
export const euProject = conicEqualArea(EU_MAP.proj);
/** On the Europe map (in Europe, and inside its frame with a little room for the pin)? */
export function onEuMap(lat, lon) {
  if (!(lat > 34 && lat < 72 && lon > -25 && lon < 45)) return false;
  const [x, y] = euProject(lat, lon);
  return x > 10 && x < EU_MAP.width - 10 && y > 10 && y < EU_MAP.height - 10;
}
/** [colombia, 13 Dec] (lat, lon) → [x, y] on the Colombia map's box (tools/build_co_map.mjs's projection). */
export const coProject = conicEqualArea(CO_MAP.proj);
/** On the Colombia map (inside its frame with a little room for the pin)? */
export function onCoMap(lat, lon) {
  if (!(lat > -6 && lat < 15 && lon > -82 && lon < -64)) return false;
  const [x, y] = coProject(lat, lon);
  return x > 10 && x < CO_MAP.width - 10 && y > 10 && y < CO_MAP.height - 10;
}
/** [italy, 15 Dec] (lat, lon) → [x, y] on the Italy map's box (tools/build_it_map.mjs's projection). */
export const itProject = conicEqualArea(IT_MAP.proj);
/** On the Italy map (inside its frame with a little room for the pin)? */
export function onItMap(lat, lon) {
  if (!(lat > 35 && lat < 48 && lon > 6 && lon < 19)) return false;
  const [x, y] = itProject(lat, lon);
  return x > 10 && x < IT_MAP.width - 10 && y > 10 && y < IT_MAP.height - 10;
}
/**
 * Where the Europe inset sits on the US map (laptop layout: css/style.css .pm-eu), in the US map's units: the US map
 * is US_BOX of the map's width, the inset the bottom-right INSET_W of it (an EU_MAP-shaped box). No US pin is there
 * (the Atlantic below Cape Hatteras, off Florida), and the US pins' labels keep clear of it.
 */
export const US_BOX = .88, INSET_W = .24;
export const US_INSET = (() => {
  const W = US_MAP.width / US_BOX, w = W * INSET_W, h = w * EU_MAP.height / EU_MAP.width;
  return [W - w, US_MAP.height - h, W, US_MAP.height];
})();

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
    p.onMap = !!(p.at && inLower48(p.at[0], p.at[1]));
    if (p.at && !p.onMap) p.country = countryOf(p.sub);
    // ([italy, 15 Dec] owner: "They should go on a new Italy slice": Italy's places on its own map, not Europe's)
    p.onIT = !p.onMap && p.country === 'Italy' && !!(p.at && onItMap(p.at[0], p.at[1]));
    p.onEU = !p.onMap && !p.onIT && !!(p.at && onEuMap(p.at[0], p.at[1]));
    if (p.onMap) p.xy = albers(p.at[0], p.at[1]);
    // ([colombia, 13 Dec] owner: "treat Colombia as a region instead of a single route (similar to Europe)")
    p.onCO = !p.onMap && !p.onEU && !p.onIT && !!(p.at && onCoMap(p.at[0], p.at[1]));
    if (p.onEU) p.xy = euProject(p.at[0], p.at[1]);
    else if (p.onIT) p.xy = itProject(p.at[0], p.at[1]);
    else if (p.onCO) p.xy = coProject(p.at[0], p.at[1]);
    else if (!p.onMap && !p.bubble) p.bubble = p.at ? p.country : 'Elsewhere';
  }
  spread(list.filter((p) => p.onMap));
  spread(list.filter((p) => p.onEU));
  spread(list.filter((p) => p.onIT));
  spread(list.filter((p) => p.onCO));
  return list;
}
// the country of a place abroad, from its description ("Gap → Alpe d'Huez, French Alps …", "Osnabrück, Lower Saxony,
// Germany"); the last named wins ("…, Bavaria, Germany")
const COUNTRIES = [['France', /\b(France|French)\b/], ['Germany', /\b(Germany|German)\b/], ['Italy', /\b(Italy|Italian)\b/],
  ['Spain', /\b(Spain|Spanish)\b/], ['Switzerland', /\b(Switzerland|Swiss)\b/], ['Austria', /\b(Austria|Austrian)\b/],
  ['Belgium', /\b(Belgium|Belgian)\b/], ['Netherlands', /\b(Netherlands|Dutch)\b/], ['Denmark', /\b(Denmark|Danish)\b/],
  ['Portugal', /\b(Portugal|Portuguese)\b/], ['United Kingdom', /\b(United Kingdom|UK|England|Scotland|Wales)\b/],
  ['Ireland', /\b(Ireland|Irish)\b/], ['Norway', /\b(Norway|Norwegian)\b/], ['Canada', /\bCanada\b/], ['Mexico', /\bMexico\b/], ['Colombia', /\bColombia\b/],   // ([km18, 12 Dec] KM 18, Cali)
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
/** Pins closer than ~22 px pushed apart (CNY and SKAN are 15 km apart: one spot at this scale). */
function spread(pins) {
  for (let it = 0; it < 30; it++) {
    let moved = false;
    for (let i = 0; i < pins.length; i++) for (let j = i + 1; j < pins.length; j++) {
      const a = pins[i].xy, b = pins[j].xy, dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy);
      if (d >= 22) continue;
      const ux = d > .01 ? dx / d : 0, uy = d > .01 ? dy / d : 1, push = (22 - d) / 2;
      a[0] -= ux * push; a[1] -= uy * push; b[0] += ux * push; b[1] += uy * push; moved = true;
    }
    if (!moved) break;
  }
}

/**
 * Each pin's label on the side that keeps it clear of the other labels and pins (right, left, above, below — the
 * first free, the most important pins first): p.lbl. scale: screen px per map unit (the labels are a fixed size on
 * screen). blocks: [x0, y0, x1, y1] boxes in map units that count as taken (the Europe inset's corner, the buttons
 * over the map); em: the labels' size (1: 13 px).
 */
/** A pin's label box on each side (map units; u: map units per screen px, em: the label's font scale). */
export function labelBoxes(p, u, em = 1) {
  // (the label's size: measured on screen when known — p.wpx, p.hpx — else estimated from its name)
  const [x, y] = p.xy, w = (p.wpx ?? p.name.length * 7.4 * em + 20) * u, h = (p.hpx ?? 28 * em) * u, g = 13 * u;
  const d = g * .7;   // (the corners: the label's near corner a little off the pin, diagonally)
  return { r: [x + g, y - h / 2, x + g + w, y + h / 2], l: [x - g - w, y - h / 2, x - g, y + h / 2], t: [x - w / 2, y - g - h, x + w / 2, y - g], b: [x - w / 2, y + g, x + w / 2, y + g + h],
    tr: [x + d, y - d - h, x + d + w, y - d], tl: [x - d - w, y - d - h, x - d, y - d], br: [x + d, y + d, x + d + w, y + d + h], bl: [x - d - w, y + d, x - d, y + d + h],
    // (below or above, its start just left of the pin: a pin by the map's edge with a neighbour close on the other side)
    bs: [x - g, y + g, x - g + w, y + g + h], ts: [x - g, y - g - h, x - g + w, y - g] };
}

export function placeLabels(pins, scale, W = 975, H = 610, { blocks = [], em = 1 } = {}) {
  const u = 1 / Math.max(scale, .05), m = 14 * u;   // (m: a label may reach into the stage's padding round the map)
  const base = blocks.map((b) => b.slice()), nb = base.length;   // (then each pin's own box, at nb + its index)
  for (const p of pins) { const r = (p.key === selected ? 22 : 11) * u; base.push([p.xy[0] - r, p.xy[1] - r, p.xy[0] + r, p.xy[1] + r]); }   // (the selected pin's ring is bigger)
  const out = (b) => b[0] < -m || b[2] > W + m || b[1] < -m || b[3] > H + m;
  const outside = (b) => (b[2] - b[0]) * (b[3] - b[1]) - area(b, [-m, -m, W + m, H + m]);   // (how much of it is off the map)
  const area = (b, t) => Math.max(0, Math.min(b[2], t[2]) - Math.max(b[0], t[0])) * Math.max(0, Math.min(b[3], t[3]) - Math.max(b[1], t[1]));
  const boxes = (p) => labelBoxes(p, u, em);
  // (the four sides first; the corners when a crowded cluster — the west coast on a phone — leaves no side free)
  const SIDES = ['r', 'l', 't', 'b', 'tr', 'tl', 'br', 'bl', 'bs', 'ts'];
  // greedy, each label on the first free side (else the least overlapping), tried in a few orders — the selected
  // place first, on each of its sides — keeping the arrangement with the least overlap (the west coast is crowded)
  const attempt = (order, first) => {
    const taken = base.slice(), lbl = new Map();
    let cost = 0;
    for (const p of order) {
      const B = boxes(p), own = base[nb + pins.indexOf(p)], over = (k) => taken.reduce((a, t) => a + (t === own ? 0 : area(B[k], t)), 0) + outside(B[k]) * 20;
      const k = p === order[0] && first ? first : SIDES.find((q) => over(q) === 0) || SIDES.reduce((a, q) => (over(q) < over(a) ? q : a), 'r');
      cost += over(k) + SIDES.indexOf(k) * .01;
      lbl.set(p, k); taken.push(B[k]);
    }
    return { lbl, cost };
  };
  const sel = pins.filter((p) => p.key === selected), rest = pins.filter((p) => p.key !== selected);
  const sorts = [(a, b) => a.xy[0] - b.xy[0], (a, b) => b.xy[0] - a.xy[0], (a, b) => a.xy[1] - b.xy[1], (a, b) => b.xy[1] - a.xy[1]];
  let best = null;
  for (const f of sorts) for (const first of [null, ...(sel.length ? SIDES : [])]) {
    const r = attempt([...sel, ...[...rest].sort(f)], first);
    if (!best || r.cost < best.cost) best = r;
  }
  // then each label moved to whichever side lowers the whole layout's overlap, until none does (the greedy pass can
  // box a label in: Big Sur under Hetch Hetchy on a phone)
  const lbl = best.lbl, total = () => {
    const B = pins.map((p) => boxes(p)[lbl.get(p)]);
    let c = 0;
    for (let i = 0; i < B.length; i++) {
      c += base.reduce((a, t, k) => a + (k === nb + i ? 0 : area(B[i], t)), 0) + outside(B[i]) * 20 + SIDES.indexOf(lbl.get(pins[i])) * .01;
      for (let j = i + 1; j < B.length; j++) c += area(B[i], B[j]);
    }
    return c;
  };
  let cost = total();
  for (let pass = 0; pass < 6; pass++) {
    let better = false;
    for (const p of pins) {
      const was = lbl.get(p);
      for (const k of SIDES) { if (k === was) continue; lbl.set(p, k); const c = total(); if (c < cost - 1e-6) { cost = c; better = true; break; } lbl.set(p, was); }
    }
    if (!better) break;
  }
  // still crossing (three pins a few px apart: Yosemite, Hetch Hetchy and Big Sur on a phone): every combination of
  // sides for the pins whose labels still overlap something (up to 5 of them: 10⁵ layouts, ~0.1 s at worst, only when a cluster is that tight)
  const hit = (p) => { const b = boxes(p)[lbl.get(p)], me = nb + pins.indexOf(p); return base.some((t, i) => i !== me && area(b, t) > 0) || pins.some((q) => q !== p && area(b, boxes(q)[lbl.get(q)]) > 0) || outside(b) > 0; };
  const stuck = pins.filter(hit);
  if (stuck.length && stuck.length <= 5) {
    const keep = stuck.map((p) => lbl.get(p));
    let bestC = total(), bestK = keep.slice();
    const walk = (i) => {
      if (i === stuck.length) { const c = total(); if (c < bestC - 1e-6) { bestC = c; bestK = stuck.map((p) => lbl.get(p)); } return; }
      for (const k of SIDES) { lbl.set(stuck[i], k); walk(i + 1); }
    };
    walk(0);
    stuck.forEach((p, i) => lbl.set(p, bestK[i]));
  }
  for (const p of pins) p.lbl = lbl.get(p);
  return pins;
}

// ---------- the DOM ----------
let current = [];
let selected = null;
let autoPicked = false;
let onPick = () => {};
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);

/** Called when a place is picked (or cleared: null). */
export function onPlace(fn) { onPick = fn; }
export const selectedPlace = () => current.find((p) => p.key === selected) || null;
export function setSelectedPlace(key) { selected = key; }

// [menu home, 11 Dec] (user: "Main menu should now show 'long valley' map by default, with a small option for 'legacy
// maps' in the bottom right. That should open the US and Europe map, as well as Endless Map Option") The menu opens on
// Long Valley's own map and routes; "Legacy maps" (bottom right) opens the map of every other place — the US map, Europe,
// Endless and your own routes — and "Long Valley" there comes home.
export const HOME_PLACE = 'builtin-graph-longvalley';
const HOME_AR = 1.22;   // ([1.0.1] Côte des Brumes' painted map: css/style.css canvas.city-map.has-picture)
const HOME_PIC = 'routes/places/longvalley-map.webp';
let legacy = false, homeAnnounced = false;
export const inLegacy = () => legacy;
/** 'home' (Long Valley) or 'legacy' (every other place). */
export function setMenuView(v) {
  legacy = v === 'legacy';
  selected = legacy ? null : HOME_PLACE;
  onPick(selectedPlace());
}

// [europe inset] which map fills the map's space; ([colombia, 13 Dec] owner: three slices side by side — United States, Europe,
// Colombia; click one to expand it and collapse the others) 'us' | 'eu' | 'it' | 'co': the open slice
let view = 'us';
let lastArgs = null;
export const placeView = () => view;
export function setPlaceView(v) { view = ['eu', 'it', 'co'].includes(v) ? v : 'us'; if (lastArgs) renderPlaceMap(...lastArgs); }
const narrow = () => typeof matchMedia === 'function' && matchMedia('(max-width: 640px)').matches;   // (css/style.css: the phone layout)

/** A pin on a map W × H (its position in % of the map's box). */
function pinHtml(p, W, H) {
  const [x, y] = p.xy;
  const n = p.cards.reduce((a, c) => a + (c.city ? c.routes.length : 1), 0);
  const where = [p.sub, p.country && !String(p.sub || '').includes(p.country) ? p.country : ''].filter(Boolean).join(' · ');
  return `<button type="button" class="pm-pin lbl-${p.lbl} ${p.key === selected ? 'on' : ''} ${p.stage === 'draft' ? 'draft' : ''}" data-place="${esc(p.key)}"
    style="left:${(x / W * 100).toFixed(2)}%;top:${(y / H * 100).toFixed(2)}%" aria-pressed="${p.key === selected}" title="${esc(p.name)} · ${esc(where)}${p.city ? ` · ${n} routes` : ''}${p.stage === 'draft' ? ' · draft' : ''}">
    <span class="pm-dot"></span><span class="pm-label"><b>${esc(p.name)}</b></span></button>`;
}
const euSvg = (cls = '') => `<svg class="pm-svg pm-eu-map ${cls}" viewBox="0 0 ${EU_MAP.width} ${EU_MAP.height}" role="img" aria-label="Map of the places to ride in Europe">
  <path class="pm-land pm-fill" d="${EU_MAP.land}"/><path class="pm-states" d="${EU_MAP.borders}"/><path class="pm-coast" d="${EU_MAP.coast}"/></svg>`;

/** Draw the map and its pins and bubbles into #placeMap, the selected place marked. */
export function renderPlaceMap(cards, cities, selectedRouteId = null) {
  const root = document.getElementById('placeMap');
  if (!root) return;
  lastArgs = [cards, cities, selectedRouteId];
  current = buildPlaces(cards, cities);
  // ([2 Dec, user: "main menu is defaulting to PGH map instead of globe"] no place is picked at boot: since a picked
  //  place opens in the map's space (e746ee3), the default route's place — PGH, the first city's first route — opened
  //  over the US map. The menu opens on all places; the chosen route stays chosen for the preview.)
  if (selected && !current.some((p) => p.key === selected)) selected = null;
  // ([menu home] Long Valley is the menu's own place: shown when nothing else is picked, outside the legacy maps)
  const home = current.find((p) => p.key === HOME_PLACE);
  if (!legacy && !selected && home) {
    selected = HOME_PLACE;
    // (its routes picked as a tap on it would: once, after this render)
    if (!homeAnnounced) { homeAnnounced = true; queueMicrotask(() => onPick(selectedPlace())); }
  }
  if (legacy && home) current = current.filter((p) => p !== home);
  const atHome = !!home && selected === HOME_PLACE;
  const lb = document.getElementById('pmLegacy'), pb = document.getElementById('pmBack');
  if (lb) lb.hidden = true;   // ([1.0.1] no "Legacy maps": the other regions are slices beside Côte des Brumes)
  if (pb) pb.hidden = atHome;
  root.classList.toggle('at-home', atHome);
  const { width: W, height: H } = US_MAP, { width: EW, height: EH } = EU_MAP, { width: CW, height: CH } = CO_MAP;
  const usPins = current.filter((p) => p.onMap), euPins = current.filter((p) => p.onEU), itPins = current.filter((p) => p.onIT), coPins = current.filter((p) => p.onCO);
  // [colombia, 13 Dec] the regions as slices side by side: the open one fills the space, the others are narrow strips that
  // open on a click (the Europe corner inset is gone)
  const usSvg = `<svg class="pm-svg" viewBox="0 0 ${W} ${H}" role="img" aria-label="Map of the places to ride in the United States">
          <path class="pm-land" d="${US_MAP.nation}"/><path class="pm-states" d="${US_MAP.states}"/></svg>`;
  const coSvg = (cls = '') => `<svg class="pm-svg pm-eu-map ${cls}" viewBox="0 0 ${CW} ${CH}" role="img" aria-label="Map of the places to ride in Colombia">
  <path class="pm-land pm-fill" d="${CO_MAP.land}"/><path class="pm-focus" d="${CO_MAP.focus || ''}"/><path class="pm-states" d="${CO_MAP.borders}"/><path class="pm-coast" d="${CO_MAP.coast}"/></svg>`;
  const itSvg = () => `<svg class="pm-svg pm-eu-map" viewBox="0 0 ${IT_MAP.width} ${IT_MAP.height}" role="img" aria-label="Map of the places to ride in Italy">
  <path class="pm-land pm-fill" d="${IT_MAP.land}"/><path class="pm-focus" d="${IT_MAP.focus || ''}"/><path class="pm-states" d="${IT_MAP.borders}"/><path class="pm-coast" d="${IT_MAP.coast}"/></svg>`;
  const regions = [
    { key: 'us', name: 'United States', short: 'US', W, H, pins: usPins, svg: () => usSvg },
    euPins.length && { key: 'eu', name: 'Europe', W: EW, H: EH, pins: euPins, svg: () => euSvg() },
    itPins.length && { key: 'it', name: 'Italy', W: IT_MAP.width, H: IT_MAP.height, pins: itPins, svg: itSvg },   // [italy]
    coPins.length && { key: 'co', name: 'Colombia', W: CW, H: CH, pins: coPins, svg: () => coSvg() },
  ].filter(Boolean);
  if (!regions.some((r) => r.key === view)) view = 'us';
  const open = regions.find((r) => r.key === view);
  const phone = narrow();
  // the map's width on screen (the stage's padding off), less the closed slices; every slice as tall as the US map at that width
  // [1.0.1, 14 Dec] (owner: "have the Côte des Brumes merge and become the main landing, with US/EU/Colombia as slices.
  // Ensure the aspect ratio stays the same as Côte des Brumes window") one frame, whichever region is open: Côte des Brumes'
  // painted map (HOME_AR) beside the closed slices, or a region's map in the same space with Côte des Brumes a slice too
  const px = Math.max(240, (root.clientWidth || 700) - (phone ? 18 : 26));
  const SLIVER = phone ? 30 : 38, GAP = 6,   // ([1.0.2] owner: thinner when collapsed)
  closedN = regions.length - 1 + (home ? 1 : 0);
  // ([italy, 15 Dec] a phone: four closed strips left the open map a third of the width, so there it has the whole width and the
  //  others are chips under it, as under Côte des Brumes: css/style.css)
  const openPx = phone ? px : px - closedN * (SLIVER + GAP), sliceH = Math.round(home ? openPx / HOME_AR : openPx * H / W);
  const boxW = Math.min(openPx, sliceH * open.W / open.H);   // (a tall map — Colombia — kept to the slice's height)
  // (the buttons over the map's top corners — "+ Add a GPX route" — count as taken for the labels)
  //  (on a phone the button sits above the map, in the stage's top padding: css/style.css)
  const bubbles = current.filter((p) => !p.onMap && !p.onEU && !p.onIT && !p.onCO && p.key !== HOME_PLACE);
  // [menu tidy, 14 Dec] (owner: "remove ENDLESS so the slices extend further down … can be tucked away") the places with no
  // spot on a map (Endless, Your routes) are small links beside "+ Add a GPX route", not a strip of bubbles under the map
  const addW = 150 + bubbles.reduce((t, p) => t + 22 + 7 * p.name.length, 0);
  const addBtn = (sc) => (phone ? [[-40 / sc, -40 / sc, (addW - 110) / sc, 36 / sc]] : [[-40 / sc, -40 / sc, addW / sc, 22 / sc]]);
  const layout = () => {
    const sc = boxW / open.W;
    placeLabels(open.pins, sc, open.W, open.H, { blocks: addBtn(sc), em: phone ? .85 : 1 });
  };
  layout();
  // [menu-map] a picked place opens in the map's own space (its streets and routes, or its line: routes-menu.js draws
  // them); the US map waits behind it, "All places" goes back
  const us = document.getElementById('pmUS'), place = document.getElementById('pmPlace');
  const sp0 = selected ? current.find((p) => p.key === selected) : null;
  if (us && place) {
    us.hidden = !!sp0; place.hidden = !sp0;
    if (sp0) { document.getElementById('pmName').textContent = sp0.name; document.getElementById('pmSub').textContent = sp0.sub && !String(sp0.sub).startsWith(sp0.name) ? sp0.sub : ''; }   // ([menu review] the subtitle: not the name again)
  }
  // a closed slice: its map behind a strip, centred on its pins, the region's name up the strip (a button: opens it)
  const peek = (R) => {
    const cx = R.pins.length ? R.pins.reduce((t, p) => t + p.xy[0], 0) / R.pins.length / R.W : .5;
    const dots = R.pins.map((p) => `<span class="pm-peek-dot" style="left:${(p.xy[0] / R.W * 100).toFixed(2)}%;top:${(p.xy[1] / R.H * 100).toFixed(2)}%"></span>`).join('');
    return `<button type="button" class="pm-slice" data-view="${R.key}" aria-label="${esc(R.name)}: open its map" title="${esc(R.name)}">
      <span class="pm-peek" style="aspect-ratio:${R.W}/${R.H};--cx:${(cx * 100).toFixed(1)}%">${R.svg()}${dots}</span>
      <span class="pm-slice-tag">${esc(phone ? R.short || R.name : R.name)}</span><span class="pm-slice-n" title="${R.pins.length} place${R.pins.length === 1 ? '' : 's'}">${R.pins.length}</span></button>`;   // ([1.1.0] how many places: a cue it opens)
  };
  // ([1.0.1] Côte des Brumes as a slice when another region is open: its painted map; a click goes back to it)
  const homeSlice = home ? `<button type="button" class="pm-slice pm-slice-home" data-menu="home" aria-label="${esc(home.name)}: open its map" title="${esc(home.name)}">
      <span class="pm-peek pm-peek-home"><img src="${HOME_PIC}" alt="" loading="lazy" decoding="async"></span><span class="pm-slice-tag">${esc(phone ? 'Brumes' : home.name)}</span></button>` : '';
  const hs = document.getElementById('pmHomeSlices');
  if (hs) {
    hs.hidden = !atHome;
    if (atHome) hs.innerHTML = regions.map((R) => peek(R).replace('data-view=', 'data-go=')).join('');
  }
  const map = `<div class="pm-slices" style="${phone ? `--open-h:${sliceH}px` : `height:${sliceH}px`}">${homeSlice}${regions.map((R) => (R === open
    ? `<section class="pm-slice open" data-region="${R.key}"><div class="pm-box" style="width:${boxW.toFixed(0)}px">${R.svg()}${R.pins.map((p) => pinHtml(p, R.W, R.H)).join('')}</div>
        ${regions.length > 1 ? `<span class="pm-slice-name">${esc(R.name)}</span>` : ''}</section>`
    : peek(R))).join('')}</div>`;
  // (the bubbles in a strip below the map — beside the inset on a phone — never over a pin)
  (us || root).innerHTML = `<div class="pm-stage"><div class="pm-world">${map}
    </div></div>
`;   // ([1.0.1] no "Pick a place to ride" under it: the frame the same height as Côte des Brumes')
  const tools = document.getElementById('pmTools');
  if (tools) {
    // ([1.0.1] Endless top left of the open map: past the closed slices before it)
    const op = !atHome && (us || root).querySelector('.pm-slice.open'), rr = root.getBoundingClientRect?.();
    tools.style.left = op && rr && op.getBoundingClientRect().width ? `${Math.round(op.getBoundingClientRect().left - rr.left + 10)}px` : '';
    tools.querySelectorAll('.pm-tool').forEach((b) => b.remove());
    for (const p of bubbles) tools.insertAdjacentHTML('beforeend', `<button type="button" class="pm-tool ${p.key === selected ? 'on' : ''}" data-place="${esc(p.key)}" aria-pressed="${p.key === selected}" title="${esc(p.sub)}">${p.key === 'endless' ? '∞ ' : ''}${esc(p.name)}</button>`);
  }
  root.classList.toggle('has-place', !!selected);
  // the labels placed again with their sizes as drawn (the estimate from the name runs short in bold at a phone's size:
  // CNY under SKAN, Going-to-the-Sun under Hetch Hetchy), their sides swapped in place
  const relabel = () => {
    const drawn = [...(us || root).querySelectorAll('.pm-pin[data-place]')];
    if (!drawn.length || !drawn[0].querySelector('.pm-label')?.offsetWidth) return;
    const byKey = new Map(drawn.map((b) => [b.dataset.place, b]));
    for (const p of open.pins) { const l = byKey.get(p.key)?.querySelector('.pm-label'); if (l?.offsetWidth) { p.wpx = l.offsetWidth; p.hpx = l.offsetHeight; } }
    layout();
    for (const p of open.pins) { const b = byKey.get(p.key); if (b) b.className = b.className.replace(/\blbl-\w+/, `lbl-${p.lbl}`); }
  };
  relabel();
  document.fonts?.ready?.then(() => { if (lastArgs?.[0] === cards) relabel(); });   // (again once the web font is in: the labels' widths change)
  const sp = selectedPlace(), head = document.getElementById('placeHead');
  if (head) head.innerHTML = '';   // ([menu-map] the place's name and "All places" are on its map now)
  const panel = document.getElementById('placePanel');
  if (panel) panel.hidden = !sp;
}

if (typeof document !== 'undefined') {
  const pm = document.getElementById('placeMap');
  pm?.addEventListener('click', (e) => {
    const b = e.target.closest('[data-place]');
    if (b) {
      selected = b.dataset.place === selected ? null : b.dataset.place;
      onPick(selectedPlace());
      return;
    }
    // ([1.0.1] a region's slice beside Côte des Brumes: that region's map, Côte des Brumes a slice)
    const go = e.target.closest('[data-go]');
    if (go) { view = ['eu', 'it', 'co'].includes(go.dataset.go) ? go.dataset.go : 'us'; setMenuView('legacy'); return; }
    // [menu home] "Long Valley" on the legacy maps: home
    const mv = e.target.closest('[data-menu]');
    if (mv) { setMenuView(mv.dataset.menu === 'legacy' ? 'legacy' : 'home'); return; }
    // [colombia, 13 Dec] a closed slice opens (and the open one closes)
    const v = e.target.closest('[data-view]');
    if (v) setPlaceView(v.dataset.view);
  });
  pm?.addEventListener('keydown', (e) => {
    const v = e.target.closest?.('.pm-eu[data-view]');
    if (v && e.target === v && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); setPlaceView('eu'); }
  });
  // (the layout changes at the phone's width: the labels' sides and the inset's place follow)
  let rw = 0;
  addEventListener('resize', () => { clearTimeout(rw); rw = setTimeout(() => { if (lastArgs && !document.getElementById('pmUS')?.hidden) renderPlaceMap(...lastArgs); }, 150); });
}
if (typeof document !== 'undefined') document.getElementById('pmBack')?.addEventListener('click', () => {
  selected = null; autoPicked = true;
  onPick(null);
});
