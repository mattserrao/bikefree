// A highlights route: the best stretches of a longer lap, one after another. In the catalog:
//   "cuts": { "of": "pghoakland", "keep": [[0, 3560], [6950, 9560], …, [18950, null]] }   (the long lap's metres; null: its end)
// The ride, its distance, climb, laps, races and map are the short route's own. The world is the long lap's, whole: the rider
// is drawn at baseM() (js/gpx.js) of where they are, and is carried over each cut in a flurry of snow (js/app/snow-jump.js).
import { wrapDist, baseM, pieceAt } from './gpx.js';
import { findStops } from './route-plan.js';

const STEP = 10;

export function cutRoute(base, item) {
  const keep = item.cuts.keep, pieces = []; let at = 0;
  keep.forEach(([from, to], k) => {
    const last = k === keep.length - 1, end = to ?? base.total;
    if (from % STEP || (!last && end % STEP) || !(end > from) || end > base.total || (k && from < keep[k - 1][1])) throw new Error(`${item.id}: cuts must be rising stretches on the 10 m grid`);
    pieces.push({ from, to: end, at }); at += end - from;
  });
  const total = at, n = Math.ceil(total / STEP - 1e-6) + 1, F = ['lat', 'lon', 'ele', 'grade'], out = { dist: new Float64Array(n) };
  for (const f of F) out[f] = new Float64Array(n);
  let k = 0, ascent = 0, descent = 0;
  for (let i = 0; i < n; i++) {
    const d = i === n - 1 ? total : i * STEP; let first = i === 0;
    while (k < pieces.length - 1 && d >= pieces[k + 1].at) { k++; first = true; }
    const j = i === n - 1 && pieces[k].to === base.total ? base.dist.length - 1 : Math.round((pieces[k].from + d - pieces[k].at) / STEP);
    out.dist[i] = d; for (const f of F) out[f][i] = base[f][j];
    if (!first) { const h = out.ele[i] - out.ele[i - 1]; if (h > 0) ascent += h; else descent -= h; }
  }
  const closed = base.closed && pieces[0].from === 0 && pieces.at(-1).to === base.total;
  const route = { ...base, ...out, total, ascent, descent, minEle: Math.min(...out.ele), maxEle: Math.max(...out.ele), closed, base, pieces,
    id: item.routeId || item.id || null, park: item.park || null, name: item.name?.replace(' (built-in)', '') || base.name };
  route.stops = Array.isArray(item.stops) ? item.stops : findStops(route, item.routing?.pois);
  delete route.raceLaps; if (item.raceLaps > 1) route.raceLaps = item.raceLaps;
  return route;
}

/** The next cut ahead of a route metre: { inM, toM (where it lands on the long route), index }, or null (none before the lap's end). */
export function cutAhead(route, d) {
  if (!route?.pieces) return null;
  const x = wrapDist(route, d), p = route.pieces[pieceAt(route, x) + 1];
  return p ? { inM: p.at - x, toM: p.from, index: route.pieces.indexOf(p) } : null;
}

/** Where another rider is drawn on the long route: one near you keeps to your stretch of road, though a cut lies between. */
export function baseNear(route, pos, mine) {
  if (!route?.pieces) return pos;
  let d = wrapDist(route, pos) - wrapDist(route, mine); if (route.closed) { if (d > route.total / 2) d -= route.total; if (d < -route.total / 2) d += route.total; }
  return Math.abs(d) < 250 ? wrapDist(route.base, baseM(route, mine) + d) : baseM(route, pos);
}
