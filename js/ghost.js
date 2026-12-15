// [1.3.2] The ghost's arithmetic (pure): a best ride's track — [[t, metres], …], the ride clock against the metres ridden —
// read both ways, thinned for keeping; a segment's PB read the other way round from its splits (js/segments.js timeAt).
import { timeAt } from './segments.js';

export const GHOST_POINTS = 900;
/** Thin a track ([[t, m], …]) to at most n points, its ends kept. */
export function thin(track, n = GHOST_POINTS) {
  if (track.length <= n) return track;
  const out = [], step = (track.length - 1) / (n - 1);
  for (let i = 0; i < n; i++) out.push(track[Math.round(i * step)]);
  return out;
}
/** Metres at time t along a track (clamped to its ends). */
export function metresAt(track, t) {
  if (!track?.length) return 0;
  if (t <= track[0][0]) return track[0][1];
  let lo = 0, hi = track.length - 1;
  if (t >= track[hi][0]) return track[hi][1];
  while (hi - lo > 1) { const m = (lo + hi) >> 1; if (track[m][0] <= t) lo = m; else hi = m; }
  const [t0, m0] = track[lo], [t1, m1] = track[hi];
  return m0 + (m1 - m0) * ((t - t0) / Math.max(1e-6, t1 - t0));
}
/** The time a track reached metre m (its metres only go up). */
export function timeAtMetres(track, m) {
  if (!track?.length) return null;
  if (m <= track[0][1]) return track[0][0];
  let lo = 0, hi = track.length - 1;
  if (m >= track[hi][1]) return track[hi][0];
  while (hi - lo > 1) { const k = (lo + hi) >> 1; if (track[k][1] <= m) lo = k; else hi = k; }
  const [t0, m0] = track[lo], [t1, m1] = track[hi];
  return t0 + (t1 - t0) * ((m - m0) / Math.max(1e-6, m1 - m0));
}
/** A segment's PB: the share of it done t seconds in (the inverse of segments.js timeAt). */
export function fracAt(best, t) {
  if (!(best?.elapsedS > 0)) return 0;
  if (t >= best.elapsedS) return 1;
  let lo = 0, hi = 1;
  for (let i = 0; i < 24; i++) { const mid = (lo + hi) / 2; if (timeAt(best, mid) < t) lo = mid; else hi = mid; }
  return (lo + hi) / 2;
}

