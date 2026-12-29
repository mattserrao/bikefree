// [1.1.0, 14 Dec 2026] (owner: menu clarity — "One route browser used by Routes, Single race and Create a tour: same cards,
// pictures, tags, a difficulty mark, and filters") One way to show and pick a route, wherever a route is picked:
//   routeFacts()          every raceable route's numbers, place, region, picture and difficulty (was races-view.js raceRoutes)
//   filterBarHtml(state)  Length · Climbing · Region · Sort (+ a search box), bindFilterBar(el, state, onChange)
//   applyFilters(list)    the routes the bar lets through, sorted
//   rowHtml(f, { on })    one route's row: picture, name, place, numbers, tags, difficulty
//   drawRowTraces(el)     the line of a route with no picture, drawn into its row
// Rows only select: the one Start button is the screen's own (the route preview, the field panel).
// (Part of the app: js/app.js imports every module in js/app/.)
import { drawTrace } from '../views.js';
import { fmtDist, distUnit, fmtElev, elevUnit, escapeHtml, session, steadyWatts } from './core.js';
import { packGrades, steepestKm, rating, rideTimeS } from '../route-effort.js';   // [1.26.0]
import { routeItems, routeOutline, routeCache } from './routes-menu.js';
import { countryOf } from './place-map.js';
import { PLACE_HEROES } from './place-hero.js';
import { ROUTE_HEROES } from './route-heroes.js';

const CC = { 'United States': 'US', France: 'FR', Germany: 'DE', Colombia: 'CO', Italy: 'IT', Spain: 'ES', Japan: 'JP', Greece: 'GR', 'New Zealand': 'NZ', Norway: 'NO', Switzerland: 'CH', Austria: 'AT', 'South Africa': 'ZA', Australia: 'AU', Chile: 'CL', Argentina: 'AR', Morocco: 'MA', Egypt: 'EG', Mexico: 'MX', 'Canary Islands': 'IC', Vietnam: 'VN', Iceland: 'IS', Kenya: 'KE', Rwanda: 'RW', Brazil: 'BX', Britain: 'GB', Hawaii: 'US', Taiwan: 'TW', 'Isle of Man': 'IM', Canada: 'CA', Peru: 'PE', Bolivia: 'BO', Belgium: 'BE', Romania: 'RO', Pakistan: 'PK', Kyrgyzstan: 'KG', 'Sri Lanka': 'LK', 'United Arab Emirates': 'AE', Montenegro: 'ME', Monaco: 'MC', Alaska: 'US' };
// ([france, 15 Dec] owner: France its own region, Osnabrück in "Other"; the rows' order on the Routes screen)
const REGION_OF = { FR: 'france', MC: 'france', IT: 'italy', CO: 'colombia', PE: 'andes', BO: 'andes', ES: 'spain', JP: 'japan', GR: 'greece', NZ: 'nz', NO: 'norway', CH: 'alps', AT: 'alps', ZA: 'safrica', AU: 'australia', CL: 'patagonia', AR: 'patagonia', MA: 'morocco', EG: 'egypt', MX: 'mexico', IC: 'canaries', VN: 'vietnam', IS: 'iceland', KE: 'eafrica', RW: 'eafrica', BX: 'brazil', GB: 'britain', TW: 'taiwan', IM: 'mannin', US: 'us', BE: 'belgium', RO: 'romania', CA: 'canada', PK: 'pakistan', KG: 'kyrgyzstan', LK: 'srilanka', AE: 'emirates', ME: 'montenegro' };
// ([globe, 16 Dec] the countries first; Côte des Brumes the home island, after them)
export const REGION_NAMES = { france: 'France', italy: 'Italy', colombia: 'Colombia', andes: 'Peru and Bolivia', spain: 'Spain', japan: 'Japan', greece: 'Greece', nz: 'New Zealand', norway: 'Norway', alps: 'Switzerland and Austria', safrica: 'South Africa', australia: 'Australia', patagonia: 'Patagonia', morocco: 'Morocco', egypt: 'Egypt', canaries: 'Canary Islands', vietnam: 'Vietnam', iceland: 'Iceland', eafrica: 'Kenya and Rwanda', brazil: 'Brazil', britain: 'Britain', hawaii: 'Hawaii', taiwan: 'Taiwan', mannin: 'Isle of Man', belgium: 'Belgium', romania: 'Romania', canada: 'Canada', mexico: 'Mexico', pakistan: 'Pakistan', kyrgyzstan: 'Kyrgyzstan', srilanka: 'Sri Lanka', emirates: 'United Arab Emirates', montenegro: 'Montenegro', classics: 'World Classics', us: 'United States', brumes: 'Côte des Brumes', other: 'Other', mine: 'Your routes' };

/** A region's short name (the Routes globe, its buttons and its rows of cards), and its countries' codes (js/app/flags.js). */
export const regionLabel = (k) => (k === 'alps' ? 'Alps' : REGION_NAMES[k]);
export const regionCodes = (k) => ({ hawaii: ['US'], brumes: ['BR'] }[k] || Object.keys(REGION_OF).filter((c) => REGION_OF[c] === k));

/** A route's picture: its own (a preset's), its scenic route's, else its map's; null when it has none. */
export function routePic(it) {
  if (it.velodrome) return 'routes/places/velodrome.webp';
  if (it.preset) {
    const map = String(it.baseId || '').replace(/^builtin-graph-/, '');
    if (ROUTE_HEROES[map]?.includes(it.preset)) return `routes/places/${map}/${it.preset}.webp`;
    if (PLACE_HEROES.includes(map)) return `routes/places/${map}.webp`;
  }
  if (/^builtin-park-/.test(it.id) && PLACE_HEROES.includes(it.routeId)) return `routes/places/${it.routeId}.webp`;
  return null;
}

// [1.26.0] every built-in route's profile (routes/effort.json: tools/build_routes.mjs, js/route-effort.js), by its route id
let effort = {};
export async function loadEffort() {
  try { effort = (await (await fetch('routes/effort.json')).json()).routes || {}; } catch { effort = {}; }   // (without it: no times, difficulty from length and climbing)
}
/** A route's packed profile: the baked one, else (your own GPX, loaded) made from its road. */
const ownProfiles = new WeakMap();
function profileOf(it) {
  if (effort[it.routeId]) return { p: effort[it.routeId], lengthM: null };
  const r = routeCache.get(it.id);
  if (!r?.grade || r.free || r.endless) return null;
  if (!ownProfiles.has(r)) { const lengthM = r.lapM || (r.oneWay ? r.turnS : r.total); ownProfiles.set(r, { p: packGrades(r.grade, lengthM), lengthM, climbM: r.lapClimbM ?? r.oneWay?.ascent ?? r.ascent }); }
  return ownProfiles.get(r);
}
/** Minutes to ride a route once at 75 % of FTP (or `watts`), at your weight (kept until either changes); null when its profile isn't known. */
const timeCache = new WeakMap();
export function minutesOf(f, watts = steadyWatts()) {
  if (!f.profile || f.km == null) return null;
  const params = session.physicsParams(), key = `${watts}|${JSON.stringify(params)}`, c = timeCache.get(f);
  if (c?.key === key) return c.min;
  const min = rideTimeS(f.profile, f.km * 1000, { watts, params }) / 60;
  timeCache.set(f, { key, min });
  return min;
}
const climbKind = (km, climb) => {
  if (km == null || climb == null) return null;
  const perKm = climb / Math.max(1, km);
  return perKm >= 30 || climb >= 1500 ? 'mountain' : perKm < 8 && climb < 150 ? 'flat' : 'rolling';
};
const lengthKind = (km) => (km == null ? null : km < 15 ? 'short' : km <= 40 ? 'medium' : 'long');

/** Every raceable route (the catalog's, not Endless; the cities' preset or own routes, not their free rides), with its facts. */
export function routeFacts() {
  return routeItems.filter((it) => !it.endless && !it.free && it.stage !== 'draft' && it.kind === 'route').map(factOf);
}
/** One route item's facts (cached until its numbers change). */
const factCache = new WeakMap();
export function factOf(it) {
  const key = `${it.km}|${it.lengthM}|${it.climbM}|${!!it.stats}|${!!effort[it.routeId]}|${routeCache.has(it.id)}`, c = factCache.get(it);
  if (c && c.key === key) return c.f;
  const f = factNow(it);
  factCache.set(it, { key, f });
  return f;
}
function factNow(it) {
  {
      const own = profileOf(it);
      const km = it.km ?? (it.lengthM != null ? it.lengthM / 1000 : it.stats?.oneWay ? it.stats.total / 2000 : it.stats?.total != null ? it.stats.total / 1000 : own?.lengthM ? own.lengthM / 1000 : null);
      const climb = it.climbM ?? it.stats?.oneWay?.ascent ?? it.stats?.ascent ?? own?.climbM ?? null;
      const steep = own ? steepestKm(own.p) : null, rate = rating(km, climb, steep);
      const country = /\b(CA|California|Montana|Pennsylvania|New York|Utah|Camillus|Skaneateles|Pittsburgh|PGH|CNY|SKAN)\b/.test(`${it.park} ${it.name}`) ? 'United States' : countryOf(`${it.park || ''} ${it.name || ''}`);
      const cc = CC[country] || (country === 'Abroad' ? 'US' : country.slice(0, 2).toUpperCase());
      const [where, ...rest] = String(it.name || '').replace(' (built-in)', '').split(' · ');
      const region = it.group === 'My routes' || it.custom ? 'mine' : it.baseId === 'builtin-graph-longvalley' ? 'brumes' : it.velodrome || it.endless || it.showcase ? 'other' : country === 'Hawaii' ? 'hawaii' : REGION_OF[cc] || 'other';
      const tags = new Set(it.tags || []);
      const kind = tags.has('out-and-back') ? 'Out & back' : tags.has('loop') || tags.has('laps') ? 'Loop' : it.stats?.oneWay ? 'Point to point' : null;
      return { id: it.id, item: it, name: rest.length && it.graph ? rest.join(' · ') : it.name.replace(' (built-in)', ''),
        where: it.graph ? where : (it.park || '').split(',').slice(-2).join(',').trim(),
        group: it.group === 'My routes' ? 'Your routes' : it.graph ? where : 'Scenic routes', cc, km, climb, region,
        len: lengthKind(km), hills: climbKind(km, climb), diff: rate?.level ?? null, score: rate?.score ?? null, steep, profile: own?.p || null, kind, pic: routePic(it) };
  }
}

/** A fresh filter state. */
export const newFilters = (o = {}) => ({ len: 'any', hills: 'any', region: 'all', sort: 'default', q: '', ...o });
const chips = (name, list, on) => `<div class="rb-chips" data-f="${name}" role="group">${list.map(([v, l]) => `<button type="button" data-v="${v}" class="${v === on ? 'on' : ''}" aria-pressed="${v === on}">${l}</button>`).join('')}</div>`;

/** The filter bar. `region`: show the region chooser (Routes picks it on the map); `search`: a search box; `extra`: HTML at its end. */
export function filterBarHtml(s, { region = true, search = false, extra = '', sortDefault = 'By area', sort = true, maps = [] } = {}) {
  return `<div class="rb-bar">
    ${search ? `<input type="search" class="rb-q" data-f="q" placeholder="Find a route" value="${escapeHtml(s.q)}" aria-label="Find a route">` : ''}
    ${chips('len', [['any', 'Any length'], ['short', 'Short'], ['medium', 'Medium'], ['long', 'Long']], s.len)}
    ${chips('hills', [['any', 'Any terrain'], ['flat', 'Flat'], ['rolling', 'Rolling'], ['mountain', 'Mountain']], s.hills)}
    ${region ? `<select class="rb-sel" data-f="region" aria-label="Region">${[['all', 'All regions'], ...Object.entries(REGION_NAMES).filter(([k]) => k !== 'classics')].map(([v, l]) => `<option value="${v}" ${v === s.region ? 'selected' : ''}>${l}</option>`).join('')}${maps.length ? `<optgroup label="Maps">${maps.map((m) => `<option value="map:${escapeHtml(m.id)}" ${s.region === `map:${m.id}` ? 'selected' : ''}>${escapeHtml(m.name)}</option>`).join('')}</optgroup>` : ''}</select>` : ''}
    ${sort ? `<select class="rb-sel" data-f="sort" aria-label="Sort">${[['default', sortDefault], ['az', 'A–Z'], ['length', 'Shortest first'], ['climb', 'Least climbing first'], ['diff', 'Easiest first'], ['time', 'Quickest first']].map(([v, l]) => `<option value="${v}" ${v === s.sort ? 'selected' : ''}>${l}</option>`).join('')}</select>` : ''}
    ${extra}</div>`;
}
export function bindFilterBar(el, s, onChange) {
  el.addEventListener('click', (e) => {
    const b = e.target.closest('.rb-chips[data-f] button[data-v]');
    if (!b || !el.contains(b)) return;
    s[b.parentElement.dataset.f] = b.dataset.v;
    onChange();
  });
  el.addEventListener('change', (e) => { const f = e.target.closest?.('select[data-f]'); if (f && el.contains(f)) { s[f.dataset.f] = f.value; onChange(); } });
  el.addEventListener('input', (e) => { if (e.target.matches?.('input[data-f="q"]') && el.contains(e.target)) { s.q = e.target.value; onChange({ keepFocus: true }); } });
}
/** Whether any filter is narrowing the list. */
export const filtering = (s) => s.len !== 'any' || s.hills !== 'any' || s.region !== 'all' || !!s.q.trim();

/** Whether one route's facts get through the bar. */
export function passes(f, s) {
  const q = s.q.trim().toLowerCase();
  return (s.len === 'any' || f.len === s.len) && (s.hills === 'any' || f.hills === s.hills)
    && (s.region === 'all' || (s.region.startsWith('map:') ? f.item.baseId === s.region.slice(4) : f.region === s.region)) && (!q || `${f.name} ${f.where} ${f.group}`.toLowerCase().includes(q));
}
/** The Routes view's own filters (the map picks the region). */
export const routesFilter = newFilters();
/** What each sort goes by ([1.26.0] difficulty and estimated time too). */
export const SORT_VALUE = { az: (f) => f.name, length: (f) => f.km, climb: (f) => f.climb, diff: (f) => f.score, time: (f) => minutesOf(f) };
/** A sort's comparer on facts (`s.desc`: the other way round; a route without that number always last), or null for the list's own order. */
export function sorter(s) {
  const of = SORT_VALUE[s.sort], way = s.desc ? -1 : 1;
  if (!of) return null;
  return (a, b) => {
    const x = of(a), y = of(b);
    if (x == null || y == null) return (x == null) - (y == null);
    return way * (typeof x === 'string' ? x.localeCompare(y) : x - y) || a.name.localeCompare(b.name);
  };
}
/** The routes the bar lets through (facts), sorted ('default': as given). */
export function applyFilters(list, s) {
  const out = list.filter((f) => passes(f, s));
  const by = sorter(s);
  return by ? out.sort(by) : out;
}

const HILLS = { flat: 'Flat', rolling: 'Rolling', mountain: 'Mountain' };
export const dots = (n) => (n ? `<span class="rb-diff" title="Difficulty ${n} of 5" aria-label="Difficulty ${n} of 5">${'<i class="on"></i>'.repeat(n)}${'<i></i>'.repeat(5 - n)}</span>` : '');
/** One route's row (a button: `cls` and `attrs` for the screen's own wiring; `tag`: its list element). */
export function rowHtml(f, { on = false, cls = '', attrs = '', tag = 'li', liCls = '', extra = '', laps = 1 } = {}) {
  const n = laps > 1 ? laps : 1;
  const nums = `${f.km != null ? `${fmtDist(f.km * 1000 * n, 1)} ${distUnit()}` : ''}${f.climb != null ? ` · ${Math.round(fmtElev(f.climb * n)).toLocaleString()} ${elevUnit()}` : ''}`;
  const tags = [f.kind, HILLS[f.hills], n > 1 ? `${n} laps` : null].filter(Boolean);
  const pic = f.pic ? `<img class="rb-pic" src="${escapeHtml(f.pic)}" alt="" loading="lazy" decoding="async">` : `<canvas class="rb-pic rb-trace" data-trace="${escapeHtml(f.id)}" aria-hidden="true"></canvas>`;
  const btn = `<button type="button" class="rb-row ${cls} ${on ? 'on' : ''}" data-id="${escapeHtml(f.id)}" aria-pressed="${on}" ${attrs}>${pic}
    <span class="rb-txt"><b>${escapeHtml(f.name)}</b><small>${escapeHtml(f.where || '')}</small>${tags.length ? `<span class="rb-tags">${tags.map((t) => `<span>${escapeHtml(t)}</span>`).join('')}</span>` : ''}</span>
    <span class="rb-num"><span>${nums}</span>${dots(f.diff)}</span></button>${extra}`;
  return tag ? `<${tag} class="${liCls} ${on ? 'on' : ''}">${btn}</${tag}>` : btn;
}
/** The rows with no picture: their route's line. */
export function drawRowTraces(el) {
  requestAnimationFrame(() => {
    for (const c of el.querySelectorAll('canvas[data-trace]')) {
      if (!c.clientWidth) { drawWhenShown(c); continue; }   // ([1.6.2] a list drawn while its tab was hidden: the Single race's Velodrome had stayed blank)
      drawOne(c);
    }
  });
}
function drawOne(c) {
  const it = routeItems.find((x) => x.id === c.dataset.trace), r = it && routeOutline(it);
  if (r) drawTrace(c, r, 0);
}
/** A row's trace drawn the first time its canvas has a size (its tab or dialog shown). */
const waiting = typeof ResizeObserver === 'function' ? new ResizeObserver((entries) => {
  for (const e of entries) if (e.target.clientWidth) { waiting.unobserve(e.target); if (e.target.isConnected) drawOne(e.target); }
}) : null;
function drawWhenShown(c) { waiting?.observe(c); }
