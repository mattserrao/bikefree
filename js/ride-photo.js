// The ride's own photo: one picture taken by itself at the best view the rider came past, waiting in the summary to be exported
// (owner, 23 Dec 2026: "auto pick a screenshot of the best area for this route when run … so when the route finishes the screenshot
// is ready for export"). Here: which views, best first, by the long lap's metres (a highlights route shares its long lap's: js/gpx.js
// baseM). The taking and the showing: js/app/ride-photo.js. A route gets one by a line in SPOTS.
//   finish: true   the finish view, once the camera has swung to it (a race)
//   atM            a metre of the lap; afterM: only once this much has been ridden (the start's view again, at the lap's end)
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
const CHRISTMAS = [
  { finish: true, name: 'The great tree, PPG Place' },
  { atM: 28850, name: 'The Christmas market' },
  { atM: 17100, name: 'East Carson Street' },
  { atM: 4080, name: 'West End Bridge' },
  { atM: 1180, name: 'Clemente Bridge' },
  { atM: 20, name: 'The great tree, PPG Place' },
];
export const SPOTS = { pghoakland: OAKLAND, pghchristmas: CHRISTMAS };

/** A route's views, best first, or null. */
export const spotsOf = (route) => (route && SPOTS[route.base?.id || route.id]) || null;

/**
 * Is a picture to be taken now? prevM, m: where the rider was a moment ago and is now (the long lap's metres); riddenM: this ride's
 * distance; finished: the finish view stands; have: the rank of the picture already taken (null: none). Returns a spot's rank, or null:
 * never one worse than what there is; the same view again on a later lap takes the older one's place.
 */
export function spotNow(spots, { prevM = null, m = 0, riddenM = 0, finished = false, have = null } = {}) {
  if (!spots) return null;
  for (let i = 0; i < spots.length && (have == null || i <= have); i++) {
    const q = spots[i];
    if (q.finish) { if (finished && have !== i) return i; continue; }
    if (prevM == null || riddenM < (q.afterM || 0)) continue;
    const step = m - prevM;
    if (step > 0 && step < 60 ? prevM < q.atM && m >= q.atM : step < -500 && m >= q.atM && m < 60) return i;   // (the second: over the lap's join; a jump ahead, over a cut, takes none)
  }
  return null;
}

/** The file's name: bikefree-pittsburgh-oakland-2026-12-23.jpg */
export const photoName = (route, at = new Date()) => `bikefree-${(route?.name || 'ride').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '')}-${at.getFullYear()}-${String(at.getMonth() + 1).padStart(2, '0')}-${String(at.getDate()).padStart(2, '0')}.jpg`;
