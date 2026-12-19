// [1.26.0, 18 Dec 2026] What a route asks of you, from a small profile baked for every route (routes/effort.json, written by
// tools/build_routes.mjs), so the route list can show and sort 126 of them without loading one:
//   packGrades / gradesOf   the grade of every 100 m as one character (half a percent a step)
//   steepestKm              the hardest kilometre's average grade, uphill
//   rating                  difficulty: { score, level 1–5 } from length, climbing and that kilometre — the same for every rider
//   rideTimeS               the time at a steady power, on the ride's own physics (js/physics.js)
// Pure functions, unit-tested in Node (test/route-effort.test.mjs).
import { stepSpeed, DEFAULTS } from './physics.js';

export const SEG_M = 100;
const ZERO = 84, MOST = 50;   // (the character of a level 100 m; ±25 % at most)

/** Grades (%) every `stepM` metres over the first `lengthM` → the packed profile. */
export function packGrades(grade, lengthM, stepM = 10) {
  let out = '';
  for (let a = 0; a < lengthM - 1; a += SEG_M) {
    const from = Math.round(a / stepM), to = Math.min(grade.length, Math.max(from + 1, Math.round(Math.min(lengthM, a + SEG_M) / stepM)));
    let sum = 0;
    for (let i = from; i < to; i++) sum += grade[i];
    out += String.fromCharCode(ZERO + Math.max(-MOST, Math.min(MOST, Math.round((sum / Math.max(1, to - from)) * 2))));
  }
  return out;
}
/** The packed profile's grades (%), one every 100 m. */
export const gradesOf = (packed) => Float32Array.from(packed, (c) => (c.charCodeAt(0) - ZERO) / 2);

/** The steepest kilometre's average grade (%), uphill; a route shorter than that: all of it. */
export function steepestKm(packed) {
  const g = gradesOf(packed), n = Math.min(10, g.length);
  let sum = 0, best = 0;
  for (let i = 0; i < g.length; i++) {
    sum += g[i] - (i >= n ? g[i - n] : 0);
    if (i >= n - 1) best = Math.max(best, sum / n);
  }
  return best;
}

/** Difficulty from a route's length (km), climbing (m) and steepest kilometre (%): `score` sorts, `level` is the dots. */
export function rating(km, climbM, steepPct = 0) {
  if (km == null) return null;
  const score = km / 40 + (climbM || 0) / 500 + Math.max(0, (steepPct || 0) - 3) / 5;
  return { score, level: score < 1 ? 1 : score < 2 ? 2 : score < 3.2 ? 3 : score < 4.7 ? 4 : 5 };
}

/** Seconds to ride a packed profile of `lengthM` at `watts`: the session's road physics, as route-plan.js simulateRide. */
export function rideTimeS(packed, lengthM, { watts = 150, params = DEFAULTS } = {}) {
  const g = gradesOf(packed), W = Math.max(30, watts), dt = 1;
  let d = 0, t = 0, v = 4;
  while (d < lengthM && t < 48 * 3600) {
    v = Math.max(0.6, stepSpeed(v, W, g[Math.min(g.length - 1, Math.floor(d / SEG_M))] || 0, dt, params));
    const step = Math.min(v * dt, lengthM - d);
    d += step; t += step / v;
  }
  return t;
}
