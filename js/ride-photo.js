// The ride's own photo: one picture taken by itself at the best view the rider came past, waiting in the summary to be exported
// (owner, 23 Dec 2026: "auto pick a screenshot of the best area for this route when run … so when the route finishes the screenshot
// is ready for export"). Here: which views, best first, by the long lap's metres (a highlights route shares its long lap's: js/gpx.js
// baseM). The taking and the showing: js/app/ride-photo.js.
// [28 Dec 2026] every map (owner: "roll this feature out to all maps; a key shot exports from a prefixed area"): one key spot a route, from its
// menu picture (js/ride-photo-spots.js, written by npm run routes:build), so a new route has one with its menu picture. A ride that does
// not reach it has no photo. SPOTS: the maps with more than one, or whose places are found another way:
//   lat, lon, deg  a point of the road and the way ridden there (degrees from north): Côte des Brumes, whose rides share their roads
//   intoBiomeM     this far into each new land (Endless): the latest one is kept
//   finish: true   the finish view, once the camera has swung to it (a race)
//   atM            a metre of the lap; afterM: only once this much has been ridden (the start's view again, at the lap's end)
import { KEY_SPOTS } from './ride-photo-spots.js';
const OAKLAND = [
  { finish: true, name: 'The great tree, PPG Place' },
  { atM: 14, afterM: 1500, name: 'The great tree, PPG Place' },
  { atM: 10780, name: 'Phipps Conservatory' },
  { atM: 7590, name: 'Cathedral of Learning' },
  { atM: 19120, name: 'The Christmas market' },
  { atM: 1200, name: 'Clemente Bridge and the ballpark' },
  { atM: 2060, name: 'The skyline from the Warhol Bridge' },
  { atM: 25, name: 'The great tree, PPG Place' },
];
const BRUMES = [
  { lat: 44.298216, lon: -3.34157, deg: 158, name: 'Ponts du Ciel' },
  { lat: 44.321076, lon: -3.479947, deg: 357, name: 'Kerbrume' },
  { lat: 44.372122, lon: -3.359816, deg: 57, name: 'Pic des Brumes' },
  { lat: 44.292641, lon: -3.506598, deg: 215, name: 'Île de Braise' },
  { lat: 44.297852, lon: -3.509892, deg: 341, name: 'Phare des Brumes' },
  { lat: 44.279321, lon: -3.5179, deg: 356, name: 'Le cratère' },
  { lat: 44.277825, lon: -3.526725, deg: 323, name: 'Île de Braise' },
  { lat: 44.328129, lon: -3.452424, deg: 91, name: 'Aqueduc de la Gorge' },
  { lat: 44.31259, lon: -3.427148, deg: 241, name: 'Landes des Brumes' },
  { lat: 44.363957, lon: -3.463467, deg: 292, name: 'Les Dunes' },
  { lat: 44.305111, lon: -3.387156, deg: 219, name: 'Gorges de la Brumette' },
  { lat: 44.367037, lon: -3.472848, deg: 10, name: 'Les Dunes' },
];
const VELODROME = [{ atM: 30, afterM: 900, name: 'The finishing straight' }];   // (from the second lap on: the clock over the track has a time)
const CENIZA = [{ atM: 450, name: 'Costa Negra' }];
const FIRST_LIGHT = [{ finish: true, name: 'The top of the museum steps' }, { atM: 18065, name: 'The museum steps' }];   // [philadelphia]
const ENDLESS = [{ intoBiomeM: 1200 }];
export const SPOTS = { pghoakland: OAKLAND, 'longvalley-graph': BRUMES, velodrome: VELODROME, showcase: CENIZA, endless: ENDLESS, philadelphia: FIRST_LIGHT };

const made = new WeakMap();
/** A route's views, best first, or null. */
export function spotsOf(route) {
  if (!route) return null;
  if (route.endless) return SPOTS.endless; if (route.velodrome) return SPOTS.velodrome; if (route.showcase) return SPOTS.showcase;
  const id = route.base?.id || route.id; if (SPOTS[id]) return SPOTS[id];
  if (!(id in KEY_SPOTS)) return null; if (made.has(route)) return made.get(route);
  // (its name: the sight the camera turns to there, once the scene is in)
  const atM = KEY_SPOTS[id], g = route.scene?.glances?.find((q) => atM >= q.fromM - 30 && atM <= q.toM + 30), l = [{ atM, name: g?.name || '' }];
  if (route.scene) made.set(route, l); return l;
}

const RAD = Math.PI / 180;
/** Is the rider on this point of the road, going its way? at: { lat, lon, deg }. */
export function atPlace(q, at) {
  if (!at || Math.hypot((at.lat - q.lat) * 111320, (at.lon - q.lon) * 111320 * Math.cos(q.lat * RAD)) > (q.reachM ?? 14)) return false;
  return Math.abs(((at.deg - q.deg) % 360 + 540) % 360 - 180) < 50;
}

/**
 * Is a picture to be taken now? prevM, m: where the rider was a moment ago and is now (the long lap's metres); riddenM: this ride's
 * distance; finished: the finish view stands; have: the rank of the picture already taken (null: none); at: the place and the way ridden,
 * for the maps that need it; biomeM: metres into the land ridden through. Returns a spot's rank, or null: never one worse than what there
 * is; the same view again on a later lap takes the older one's place.
 */
export function spotNow(spots, { prevM = null, m = 0, riddenM = 0, finished = false, have = null, at = null, biomeM = null } = {}) {
  if (!spots) return null;
  for (let i = 0; i < spots.length && (have == null || i <= have); i++) {
    const q = spots[i];
    if (q.finish) { if (finished && have !== i) return i; continue; }
    if (prevM == null || riddenM < (q.afterM || 0)) continue;
    const step = m - prevM;
    if (q.lat != null) { if (step > 0 && step < 60 && have !== i && atPlace(q, at)) return i; continue; }
    if (q.intoBiomeM) { if (step > 0 && step < 60 && biomeM != null && biomeM >= q.intoBiomeM && biomeM - step < q.intoBiomeM) return i; continue; }
    if (step > 0 && step < 60 ? prevM < q.atM && m >= q.atM : step < -500 && m >= q.atM && m < 60) return i;   // (the second: over the lap's join; a jump ahead, over a cut, takes none)
  }
  return null;
}

/** Whole laps ridden on a route that is a lap (0: there and back, one way, Endless); lineM: metres ridden before the first lap begins. */
export function lapsRidden(r, riddenM, lineM = 0) {
  if (!r || r.endless || (!r.netRide && !r.lapLoop && r.turnS > 0 && r.turnS < r.total - 1) || !(r.closed || (r.netRide && !r.free && !r.netOpen))) return 0;
  const L = r.lapM || r.total; return L > 0 ? Math.max(0, Math.floor((riddenM - lineM + 3) / L)) : 0;
}
/** The numbers on the photo: [[value, unit], …]. sum: the ride's summary (js/recorder.js). */
export const photoStats = (sum, { imperial = false, dist, unit, laps = 0 }) => [[String(dist), unit], [(sum.avgSpeed * (imperial ? 2.23694 : 3.6)).toFixed(1), imperial ? 'mph' : 'km/h'], [String(Math.round(sum.avgPower)), 'W'], ...(laps ? [[String(laps), laps === 1 ? 'lap' : 'laps']] : [])];

/** The file's name: bikefree-pittsburgh-oakland-2026-12-23.jpg */
export const photoName = (route, at = new Date()) => `bikefree-${(route?.name || 'ride').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '')}-${at.getFullYear()}-${String(at.getMonth() + 1).padStart(2, '0')}-${String(at.getDate()).padStart(2, '0')}.jpg`;
