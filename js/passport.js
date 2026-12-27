// [passport, 27 Dec 2026] (owner: "on the main menu when click on flags we need a way to better explore where you've been
// and haven't") The passport's facts: what the rider has done in each country. Pure: the app (js/app/passport-ui.js)
// gathers the rides and routes and draws the book.
//
//   passportOf({ flags, codeOf, routes, rides })
//     flags   [{ code, name }]                         codeOf   place (a route's map id) → a flag's code
//     routes  [{ id, place, km, name }]                rides    [{ startedAt, distanceM, ascentM, timerS, place, itemId, name }]
//   → [{ code, name, rides, firstAt, lastAt, distanceM, ascentM, timerS, routes: [{ …route, rides, riddenM, lengthM, firstAt, lastAt,
//        state: 'finished' | 'ridden' | 'open' }], been, ridden, finished, total }], A to Z
//
// Any saved ride in a country stamps its page, on a route that has gone since too. A route has its star once the rides on it
// add up to its full length (owner's choice): one way on an out-and-back, one lap on a loop.

/** Rides added up count as the whole route from here (the start and the finish line aren't a route's very ends). */
export const FULL = 0.98;

const clean = (n) => String(n || '').replace(/^Demo · /, '').replace(' (built-in)', '');

/** The route a ride was on: by its id, else by its name, else its map's only route. */
export function routeOfRide(r, routes) {
  return routes.find((x) => r.itemId && x.id === r.itemId) || routes.find((x) => clean(x.name) === clean(r.name))
    || (() => { const at = routes.filter((x) => r.place && x.place === r.place); return at.length === 1 ? at[0] : null; })();
}

const later = (a, b) => (a == null ? b : b == null ? a : Math.max(a, b)), sooner = (a, b) => (a == null ? b : b == null ? a : Math.min(a, b));

export function passportOf({ flags = [], codeOf = {}, routes = [], rides = [] } = {}) {
  const at = new Map(flags.map((f) => [f.code, { code: f.code, name: f.name, rides: 0, firstAt: null, lastAt: null, distanceM: 0, ascentM: 0, timerS: 0, routes: [] }]));
  const rows = routes.filter((r) => at.has(codeOf[r.place])).map((r) => ({ ...r, rides: 0, riddenM: 0, lengthM: (r.km || 0) * 1000, firstAt: null, lastAt: null }));
  for (const r of rows) at.get(codeOf[r.place]).routes.push(r);
  for (const r of rides) {
    const c = at.get(codeOf[r.place]);
    if (!c) continue;
    const row = routeOfRide(r, c.routes), t = Number.isFinite(r.startedAt) ? r.startedAt : null;
    for (const x of row ? [c, row] : [c]) { x.rides++; x.firstAt = sooner(x.firstAt, t); x.lastAt = later(x.lastAt, t); }
    c.distanceM += r.distanceM || 0; c.ascentM += r.ascentM || 0; c.timerS += r.timerS || 0;
    if (row) row.riddenM += r.distanceM || 0;
  }
  for (const c of at.values()) {
    for (const r of c.routes) r.state = !r.rides ? 'open' : r.lengthM > 0 && r.riddenM >= r.lengthM * FULL ? 'finished' : 'ridden';
    c.routes.sort((a, b) => clean(a.name).localeCompare(clean(b.name)));
    c.been = c.rides > 0; c.total = c.routes.length;
    c.ridden = c.routes.filter((r) => r.state !== 'open').length; c.finished = c.routes.filter((r) => r.state === 'finished').length;
  }
  return [...at.values()].sort((a, b) => a.name.localeCompare(b.name));
}

/** The countries a filter lets through ('all' | 'been' | 'not'). */
export const shown = (list, show = 'all') => (show === 'all' ? list : list.filter((c) => c.been === (show === 'been')));

/** The kit still locked that these achievements earn (a rule for any map, '*-…', is nobody's own). */
export const kitFor = (ids, items, isUnlocked) => { const s = new Set(ids);
  return items.filter((it) => !isUnlocked(it.id) && it.unlock.some((r) => r.type === 'achievement' && r.ids.some((x) => s.has(x)))); };
