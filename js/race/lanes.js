// Riders across the road ([features, 12 Dec 2026], owner: "riders occupy lateral lanes across the road; a faster rider
// moves out to pass and back in; no riding through each other (the user's rider included — bots move around the user).
// Keep it believable, not a full collision sim"). Pure geometry for js/race/race.js.
//
// A rider is a box: BIKE_M long (`s`, its centre, metres along the course) and WIDTH_M wide (`x`, metres across, + right;
// the user rides at x = 0, the rider's own line). Two riders overlap when both |Δs| < BIKE_M and |Δx| < WIDTH_M — never
// allowed. Bots ride in lanes LANE_M apart (lane k at x = k × LANE_M, LANE_MIN … LANE_MAX), moving across at SHIFT_MPS
// when the way is clear.

export const BIKE_M = 1.8;
export const WIDTH_M = 0.6;
export const LANE_M = 0.7;
export const LANE_MIN = -5;      // x −3.5 m (towards the road's middle)
export const LANE_MAX = 2;       // x +1.4 m (towards the right edge: the user's line is 1.5 m right of the centre line)
export const SHIFT_MPS = 0.9;    // how fast a rider moves across
const EPS = 1e-6;

export const laneX = (k) => k * LANE_M;
export const nearestLane = (x) => Math.max(LANE_MIN, Math.min(LANE_MAX, Math.round(x / LANE_M)));

/** Do a and b ({ s, x }) overlap? */
export const overlaps = (a, b) => Math.abs(a.s - b.s) < BIKE_M - EPS && Math.abs(a.x - b.x) < WIDTH_M - EPS;

/** Every overlapping pair in `riders` (for the checks): [[a, b]…]. */
export function overlapping(riders) {
  const out = [];
  for (let i = 0; i < riders.length; i++) for (let j = i + 1; j < riders.length; j++) if (overlaps(riders[i], riders[j])) out.push([riders[i], riders[j]]);
  return out;
}

/**
 * The rider ahead of `me` in its line (|Δx| < WIDTH_M) — the nearest with s > me.s (or level, a little ahead of it) —
 * within `lookM`, or null. `riders` includes everyone (`me` too, skipped).
 */
export function blockerAhead(me, riders, lookM = 8) {
  let best = null, bs = Infinity;
  for (const o of riders) {
    if (o === me) continue;
    const ds = o.s - me.s;
    if (ds < -EPS || ds > lookM || Math.abs(o.x - me.x) >= WIDTH_M - EPS) continue;
    if (ds === 0 && o.id < me.id) continue;   // (dead level: one order, so two never block each other)
    if (ds < bs) { bs = ds; best = o; }
  }
  return best;
}

/** The furthest `me` may go: up to BIKE_M behind any rider in its line ahead (`riders`' positions now). */
export function maxS(me, riders, want) {
  let lim = want;
  for (const o of riders) {
    if (o === me || Math.abs(o.x - me.x) >= WIDTH_M - EPS) continue;
    if (o.s < me.s - EPS || (o.s === me.s && o.id < me.id)) continue;   // (behind: theirs to keep off)
    lim = Math.min(lim, o.s - BIKE_M);
  }
  return Math.max(me.s, lim);   // (never backwards: a rider already too close holds where it is)
}

/**
 * Is the corridor from me.x to lane `k` clear: no rider with x between (± WIDTH_M) within `aheadM` ahead or `behindM`
 * behind? (A lane change starts only into a clear corridor.)
 */
export function corridorClear(me, riders, k, { aheadM = BIKE_M + 1.2, behindM = BIKE_M + 0.8 } = {}) {
  if (k < LANE_MIN || k > LANE_MAX) return false;
  const x0 = Math.min(me.x, laneX(k)) - WIDTH_M, x1 = Math.max(me.x, laneX(k)) + WIDTH_M;
  for (const o of riders) {
    if (o === me) continue;
    const ds = o.s - me.s;
    if (ds > aheadM || ds < -behindM) continue;
    if (o.x > x0 + EPS && o.x < x1 - EPS) return false;
  }
  return true;
}

/** Move `me` across toward its lane by up to SHIFT_MPS × dt, as far as it can without touching anyone. */
export function stepAcross(me, riders, dt) {
  const goal = laneX(me.lane);
  if (Math.abs(goal - me.x) < EPS) { me.x = goal; return; }
  const dir = Math.sign(goal - me.x);
  let nx = me.x + dir * Math.min(Math.abs(goal - me.x), SHIFT_MPS * dt);
  for (const o of riders) {
    if (o === me || Math.abs(o.s - me.s) >= BIKE_M - EPS) continue;
    // someone alongside on that side: stop a body's width short of them
    if (dir > 0 && o.x > me.x - EPS && nx > o.x - WIDTH_M) nx = Math.max(me.x, o.x - WIDTH_M);
    if (dir < 0 && o.x < me.x + EPS && nx < o.x + WIDTH_M) nx = Math.min(me.x, o.x + WIDTH_M);
  }
  me.x = nx;
}

/**
 * The lane `me` should move to for getting past the rider ahead: the nearer clear side (`prefer` −1 / +1 first), or
 * null when both are shut.
 */
export function passingLane(me, riders, prefer = -1) {
  const k = nearestLane(me.x);
  for (const d of [prefer, -prefer, 2 * prefer, -2 * prefer]) if (corridorClear(me, riders, k + d)) return k + d;
  return null;
}

/**
 * Last word, after everyone has moved: any overlap left (a rider the user rode into) is undone by moving the one in
 * front forward — the user (`fixed`) is never moved, and pushes go front-wards only, so none is undone twice. In place.
 */
export function resolve(riders, fixed = null) {
  const list = riders.slice().sort((a, b) => a.s - b.s);
  for (let i = 0; i < list.length; i++) {
    const a = list[i];
    for (let j = i + 1; j < list.length; j++) {
      const b = list[j];
      if (b.s - a.s >= BIKE_M - EPS) break;
      if (Math.abs(a.x - b.x) >= WIDTH_M - EPS) continue;
      if (b === fixed) { if (a !== fixed) a.s = Math.min(a.s, b.s - BIKE_M); continue; }   // (shouldn't happen: kept off the user)
      b.s = a.s + BIKE_M;
      if (a.v != null && b.v != null) b.v = Math.max(b.v, a.v);
    }
    list.sort((p, q) => p.s - q.s);   // (a push can reorder; a few riders at most)
  }
}
