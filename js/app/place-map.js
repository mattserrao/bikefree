// The main menu's map (user, 30 Nov 2026: "Main menu to an interactive map … choose workout / free ride later"; chose
// an illustrated map of all US locations in the app's colours, floating bubbles for places outside the US, pick a
// place then the ride type, the map replacing the route list with the list in a panel).
//
// Every place you can ride is a pin on a drawn map of the lower 48 (js/app/us-map-data.js, tools/build_us_map.mjs):
// a road-graph city (CNY, SKAN, PGH, NYC, Out West) or a scenic route (Big Sur, Going-to-the-Sun, Hetch Hetchy …).
// Places with no spot on that map float as bubbles beside it: abroad (Alpe d'Huez), Endless, your own routes.
// Picking a place opens its panel: the ride type (Route, Workout, Free ride) and, below, that place's routes — the
// route list, the workouts (with the place as scenery) or its free ride (the place as scenery).
//
// Pure helpers (albers, placeOf, buildPlaces) are exported for the tests; the DOM side is renderPlaceMap / onPlace.
import { US_MAP } from './us-map-data.js';

const RAD = Math.PI / 180;
// d3.geoAlbersUsa's lower 48 at scale 1300, translate [487.5, 305] (the frame us-atlas's albers files are drawn in):
// a conic equal-area, parallels 29.5° and 45.5°, rotated 96° west, centred at (−0.6°, 38.7°) in the rotated frame
const ALB = (() => {
  const s0 = Math.sin(29.5 * RAD), n = (s0 + Math.sin(45.5 * RAD)) / 2, c = 1 + s0 * (2 * n - s0), r0 = Math.sqrt(c) / n;
  const raw = (l, p) => { const r = Math.sqrt(c - 2 * n * Math.sin(p)) / n; return [r * Math.sin(l * n), r0 - r * Math.cos(l * n)]; };
  return { raw, ctr: raw(-0.6 * RAD, 38.7 * RAD), k: 1300, tx: 487.5, ty: 305 };
})();
/** (lat, lon) → [x, y] on the map's 975 × 610 box (the lower 48's Albers). */
export function albers(lat, lon) {
  let l = lon + 96; l = ((l + 540) % 360) - 180;
  const [x, y] = ALB.raw(l * RAD, lat * RAD);
  return [ALB.tx + ALB.k * (x - ALB.ctr[0]), ALB.ty - ALB.k * (y - ALB.ctr[1])];
}
/** On the lower 48's map (not Alaska, Hawaii or abroad)? */
export const inLower48 = (lat, lon) => lat > 24 && lat < 49.6 && lon > -125.5 && lon < -66.5;

/**
 * Which place a route card belongs to: { key, name, sub, at: [lat, lon] | null, scenery, stage, bubble }.
 * cards: the menu's route cards (city cards folded: js/city-routes.js groupCityItems); cities: routes/cities/index.json.
 */
export function placeOf(it, cities = []) {
  if (it.city) {
    const c = cities.find((x) => `builtin-graph-${x.id}` === it.baseId);
    return { key: it.baseId, name: it.name, sub: it.park, at: c?.at || null, scenery: it.baseId, stage: it.stage, city: true };
  }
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
    p.onMap = !!(p.at && inLower48(p.at[0], p.at[1]));
    if (p.onMap) p.xy = albers(p.at[0], p.at[1]);
    else if (!p.bubble) p.bubble = p.at ? abroadName(p.sub) : 'Elsewhere';
  }
  spread(list.filter((p) => p.onMap));
  return list;
}
const abroadName = (sub) => (String(sub || '').match(/(France|Italy|Spain|Switzerland|Austria|Hawaii|Alaska|Canada)$/) || [null, 'Abroad'])[1];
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
 * screen). The bubbles' corner (bottom right) counts as taken.
 */
export function placeLabels(pins, scale, W = 975, H = 610) {
  const u = 1 / Math.max(scale, .2), m = 14 * u;   // (m: a label may reach into the stage's padding round the map)
  const base = [[W - 240 * u, H - 150 * u, W, H]];   // (the bubbles' corner)
  for (const p of pins) { const r = (p.key === selected ? 22 : 14) * u; base.push([p.xy[0] - r, p.xy[1] - r, p.xy[0] + r, p.xy[1] + r]); }   // (the selected pin's ring is bigger)
  const out = (b) => b[0] < -m || b[2] > W + m || b[1] < -m || b[3] > H + m;
  const outside = (b) => (b[2] - b[0]) * (b[3] - b[1]) - area(b, [-m, -m, W + m, H + m]);   // (how much of it is off the map)
  const area = (b, t) => Math.max(0, Math.min(b[2], t[2]) - Math.max(b[0], t[0])) * Math.max(0, Math.min(b[3], t[3]) - Math.max(b[1], t[1]));
  const boxes = (p) => {
    const [x, y] = p.xy, w = (p.name.length * 7.4 + 20) * u, h = 28 * u, g = 13 * u;
    return { r: [x + g, y - h / 2, x + g + w, y + h / 2], l: [x - g - w, y - h / 2, x - g, y + h / 2], t: [x - w / 2, y - g - h, x + w / 2, y - g], b: [x - w / 2, y + g, x + w / 2, y + g + h] };
  };
  const SIDES = ['r', 'l', 't', 'b'];
  // greedy, each label on the first free side (else the least overlapping), tried in a few orders — the selected
  // place first, on each of its sides — keeping the arrangement with the least overlap (the west coast is crowded)
  const attempt = (order, first) => {
    const taken = base.slice(), lbl = new Map();
    let cost = 0;
    for (const p of order) {
      const B = boxes(p), over = (k) => taken.reduce((a, t) => a + area(B[k], t), 0) + outside(B[k]) * 20;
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
  for (const p of pins) p.lbl = best.lbl.get(p);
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

/** Draw the map and its pins and bubbles into #placeMap, the selected place marked. */
export function renderPlaceMap(cards, cities, selectedRouteId = null) {
  const root = document.getElementById('placeMap');
  if (!root) return;
  current = buildPlaces(cards, cities);
  // (the place of the route already chosen, if none is picked yet)
  if (selected == null && selectedRouteId && !autoPicked) {   // (once, at boot: "All places" stays all places)
    const p = current.find((q) => q.cards.some((c) => c.id === selectedRouteId || c.routes?.some((r) => r.id === selectedRouteId) || c.free?.id === selectedRouteId));
    if (p) { selected = p.key; autoPicked = true; }
  }
  if (selected && !current.some((p) => p.key === selected)) selected = null;
  const { width: W, height: H } = US_MAP;
  const pins = current.filter((p) => p.onMap);
  placeLabels(pins, Math.min(root.clientWidth || 700, selected ? 600 : 1e9) / W, W, H);
  const pin = (p) => {
    const [x, y] = p.xy;
    const n = p.cards.reduce((a, c) => a + (c.city ? c.routes.length : 1), 0);
    return `<button type="button" class="pm-pin lbl-${p.lbl} ${p.key === selected ? 'on' : ''} ${p.stage === 'draft' ? 'draft' : ''}" data-place="${esc(p.key)}"
      style="left:${(x / W * 100).toFixed(2)}%;top:${(y / H * 100).toFixed(2)}%" aria-pressed="${p.key === selected}" title="${esc(p.name)} · ${esc(p.sub)}${p.city ? ` · ${n} routes` : ''}${p.stage === 'draft' ? ' · draft' : ''}">
      <span class="pm-dot"></span><span class="pm-label"><b>${esc(p.name)}</b></span></button>`;
  };
  const bubbles = current.filter((p) => !p.onMap);
  // [menu-map] a picked place opens in the map's own space (its streets and routes, or its line: routes-menu.js draws
  // them); the US map waits behind it, "All places" goes back
  const us = document.getElementById('pmUS'), place = document.getElementById('pmPlace');
  const sp0 = selected ? current.find((p) => p.key === selected) : null;
  if (us && place) {
    us.hidden = !!sp0; place.hidden = !sp0;
    if (sp0) { document.getElementById('pmName').textContent = sp0.name; document.getElementById('pmSub').textContent = sp0.sub || ''; }
  }
  (us || root).innerHTML = `<div class="pm-stage"><div class="pm-box">
      <svg class="pm-svg" viewBox="0 0 ${W} ${H}" role="img" aria-label="Map of the places to ride">
        <path class="pm-land" d="${US_MAP.nation}"/><path class="pm-states" d="${US_MAP.states}"/>
      </svg>
      ${pins.map(pin).join('')}</div>
      <div class="pm-bubbles">${bubbles.map((p) => `<button type="button" class="pm-bubble ${p.key === selected ? 'on' : ''}" data-place="${esc(p.key)}" aria-pressed="${p.key === selected}">
        <small>${esc(p.bubble)}</small><b>${esc(p.name)}</b><span>${esc(p.sub)}</span></button>`).join('')}</div>
    </div>
    ${selected ? '' : '<p class="pm-hint">Pick a place to ride</p>'}`;
  root.classList.toggle('has-place', !!selected);
  const sp = selectedPlace(), head = document.getElementById('placeHead');
  if (head) head.innerHTML = '';   // ([menu-map] the place's name and "All places" are on its map now)
  const panel = document.getElementById('placePanel');
  if (panel) panel.hidden = !sp;
}

if (typeof document !== 'undefined') document.getElementById('placeMap')?.addEventListener('click', (e) => {
  const b = e.target.closest('[data-place]');
  if (!b) return;
  selected = b.dataset.place === selected ? null : b.dataset.place;
  onPick(selectedPlace());
});
if (typeof document !== 'undefined') document.getElementById('pmBack')?.addEventListener('click', () => {
  selected = null; autoPicked = true;
  onPick(null);
});
