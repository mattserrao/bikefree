// Timed segments (11 Dec 2026, owner: "KOMs and sprints"): named stretches of road a rider is timed over whenever a ride
// passes them, compared with their own best and their previous attempt. Pure — no DOM, no storage — so the app, the
// tools and the tests share it (test/segments.test.mjs).
//
// A map's segments: routes/cities/<map>-segments.json ("bikefree-segments-1", e.g. tools/longvalley/segments.py):
//   { format, map, segments: [{ id, name, sub, kind: 'climb' | 'sprint', map, start: [lat, lon], end: [lat, lon],
//     lengthM, gainM, avgGradePct, maxGradePct, edges: [{ edge, dir, fromM, toM }], path: [[lat, lon], …] (~10 m apart) }] }
// The line (`path`) decides the detection; `edges` says which graph edges it runs over (for tools and a server).
//
// Detection is on the rider's position alone (lat / lon each clock tick), so any route, free ride or planner route over the
// same roads times the same way, and a route plan's shortcuts can't fool it:
//   start   the rider comes onto the line at its start — across the start line (square to the road at its first point),
//           or from off the line (a corner at a junction) — within START_SIDE_M of it, and is CONFIRM_M along it soon
//           after (the clock counts from the start); a ride that starts part-way along a segment isn't timed
//   follow  each tick the rider's position is projected onto the line near where they were (a window from a little behind
//           to as far ahead as they've ridden, plus a margin: a hairpin's other side or a shortcut can't count); further
//           than OFF_M from it, or turning back, or riding much further than the segment is long: the attempt is dropped
//   finish  the rider crosses the end line, or reaches the line's last END_M; the time is interpolated within the tick
// Time is the ride clock: [segments fix, 11 Dec, owner: "count all time"] the session's elapsed ride time (session.rideS),
// stops and pauses included, as Strava times a segment.

export const SEGMENTS_FORMAT = 'bikefree-segments-1';
export const START_SIDE_M = 22;     // how far from the road's centre line a start (or finish) crossing still counts
export const OFF_M = 35;            // how far off the line the rider may be (the map's road vs the line: ≤ 12 m on Long Valley)
export const BACK_M = 40;           // turning back this far: dropped
export const AHEAD_M = 60;          // the window's margin ahead of the distance ridden
export const MAX_JUMP_M = 400;      // a step further than this (a jump: a new route, a restart) starts nothing
export const START_IN_M = 30;       // a start: the rider comes onto the line within this far of its start…
export const CONFIRM_M = 30;        // …and is timed once they're this far along it (a rider just passing through isn't)
export const END_M = 8;             // the finish: the end line crossed, or the rider within this far of the line's end

const R = 6371000;
const toRad = Math.PI / 180;

/** A local metric frame around (lat0, lon0): ll → {x east, y north} in metres. */
export function localFrame(lat0, lon0) {
  const kx = R * toRad * Math.cos(lat0 * toRad), ky = R * toRad;
  return { lat0, lon0, xy: (lat, lon) => ({ x: (lon - lon0) * kx, y: (lat - lat0) * ky }) };
}

/** A segment definition → its line in a frame: { def, x, y, s (arc length), L, dir0, dir1, box }. */
export function prepareSegment(def, frame) {
  const pts = (def.path?.length >= 2 ? def.path : [def.start, def.end]).map(([la, lo]) => frame.xy(la, lo));
  const n = pts.length, x = new Float64Array(n), y = new Float64Array(n), s = new Float64Array(n);
  for (let i = 0; i < n; i++) {
    x[i] = pts[i].x; y[i] = pts[i].y;
    if (i) s[i] = s[i - 1] + Math.hypot(x[i] - x[i - 1], y[i] - y[i - 1]);
  }
  // the start's and the end's direction: over the first and the last ~20 m (a little less jittery than one step)
  const dirOf = (a, b) => { const dx = x[b] - x[a], dy = y[b] - y[a], l = Math.hypot(dx, dy) || 1; return { x: dx / l, y: dy / l }; };
  const k = Math.min(n - 1, Math.max(1, (() => { let j = 1; while (j < n - 1 && s[j] < 20) j++; return j; })()));
  let k1 = n - 2; while (k1 > 0 && s[n - 1] - s[k1] < 20) k1--;
  const pad = OFF_M + MAX_JUMP_M;
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
  for (let i = 0; i < n; i++) { x0 = Math.min(x0, x[i]); y0 = Math.min(y0, y[i]); x1 = Math.max(x1, x[i]); y1 = Math.max(y1, y[i]); }
  return { def, x, y, s, n, L: s[n - 1], dir0: dirOf(0, k), dir1: dirOf(Math.max(0, k1), n - 1), box: [x0 - pad, y0 - pad, x1 + pad, y1 + pad] };
}

/** The nearest point on the line to p between arc lengths lo and hi: { s, d }. */
export function project(seg, p, lo = 0, hi = Infinity) {
  const { x, y, s, n } = seg;
  lo = Math.max(0, lo); hi = Math.min(seg.L, hi);
  let best = { s: lo, d: Infinity };
  // (the last sample at or before lo, by bisection; then each piece until one starts past hi)
  let a = 0, b = n - 1;
  while (a < b) { const m = (a + b + 1) >> 1; if (s[m] <= lo) a = m; else b = m - 1; }
  for (let i = Math.min(a, n - 2); i < n - 1 && s[i] <= hi; i++) {
    const len = s[i + 1] - s[i];
    if (!(len > 0)) continue;
    const dx = x[i + 1] - x[i], dy = y[i + 1] - y[i];
    // the piece's own part of the window, as t in [ta, tb]
    const ta = Math.max(0, (lo - s[i]) / len), tb = Math.min(1, (hi - s[i]) / len);
    if (ta > tb) continue;
    const t = Math.max(ta, Math.min(tb, ((p.x - x[i]) * dx + (p.y - y[i]) * dy) / (len * len)));
    const d = Math.hypot(p.x - (x[i] + t * dx), p.y - (y[i] + t * dy));
    if (d < best.d) best = { s: s[i] + t * len, d };
  }
  return best;
}

/** Where p is against a line through q along dir: { along, side } (metres along dir, metres either side). */
function across(p, qx, qy, dir) {
  const dx = p.x - qx, dy = p.y - qy;
  return { along: dx * dir.x + dy * dir.y, side: Math.abs(dx * dir.y - dy * dir.x) };
}

/**
 * The segments' detector over a ride. `update({ lat, lon, distM, timeS, power })` once a clock tick (distM: the ride's
 * distance, timeS: the ride clock, power: watts now) → the events of that tick:
 *   { type: 'start', seg, at }                      the rider crossed a start line
 *   { type: 'finish', seg, elapsedS, avgW, splits, at }   …and its finish line (elapsedS on the ride clock; splits: the
 *                                                   times at each split along the line, splitsOf / splitCount)
 *   { type: 'abort', seg, reason }                  'off' (left the road), 'back' (turned back), 'long' (wandered), 'reset'
 * `active`: the attempts under way — [{ seg, s (metres done along the line), frac (0–1), elapsedS, lengthM }] for the HUD.
 */
export class SegmentTracker {
  constructor(defs = [], { frame = null } = {}) {
    const list = (defs || []).filter((d) => d && (d.path?.length >= 2 || (d.start && d.end)));
    const first = list[0]?.start || [0, 0];
    this.frame = frame || localFrame(first[0], first[1]);
    this.segs = list.map((d) => prepareSegment(d, this.frame));
    this.attempts = new Map();   // seg id → { seg, s (metres done), t0 (ride clock at the start), d0 (ride distance there), wSum }
    this.pending = new Map();    // seg id → { seg, t0, d0, wSum }: a start not yet confirmed
    this.prev = null;            // the last tick's { p, distM, timeS }
  }

  get active() {
    const t = this.prev?.timeS ?? 0;
    return [...this.attempts.values()].map((a) => ({ seg: a.seg.def, s: a.s, frac: a.seg.L > 0 ? Math.min(1, a.s / a.seg.L) : 0, elapsedS: Math.max(0, t - a.t0), lengthM: a.seg.def.lengthM || a.seg.L }));
  }

  /** [segments fix] Starts crossed but not yet confirmed (the first CONFIRM_M): [{ seg, s, elapsedS }] — the HUD's "GO". */
  get starting() {
    const t = this.prev?.timeS ?? 0;
    return [...this.pending.values()].map((q) => ({ seg: q.seg.def, s: q.hist.at(-1)?.[0] ?? 0, elapsedS: Math.max(0, t - q.t0) }));
  }

  /** Forget the ride (a new ride, a route change): every attempt under way is dropped. */
  reset(reason = 'reset') {
    const out = [...this.attempts.values()].map((a) => ({ type: 'abort', seg: a.seg.def, reason }));
    this.attempts.clear();
    this.pending.clear();
    this.prev = null;
    return out;
  }

  update({ lat, lon, distM = 0, timeS = 0, power = 0 }) {
    if (!Number.isFinite(lat) || !Number.isFinite(lon)) return [];
    const p = this.frame.xy(lat, lon), prev = this.prev, events = [];
    // the ride went back (a new ride, a restart): nothing under way carries over
    if (prev && (distM < prev.distM - 1 || timeS < prev.timeS - 1e-6)) { events.push(...this.reset()); }
    const last = this.prev;
    this.prev = { p, distM, timeS };
    if (!last) {
      // the ride's first position: at a segment's very start (a route that starts at the foot of a climb) — a standing start
      for (const seg of this.segs) {
        const c1 = across(p, seg.x[0], seg.y[0], seg.dir0);
        if (c1.along < -5 || c1.along > START_IN_M) continue;
        const now = project(seg, p, 0, START_IN_M);
        if (now.d <= START_SIDE_M && now.s <= START_IN_M) this.pending.set(seg.def.id, { seg, t0: timeS, d0: distM - now.s, wSum: 0, hist: [[now.s, timeS, distM]] });
      }
      return events;
    }
    const moved = Math.max(0, distM - last.distM), dt = Math.max(0, timeS - last.timeS);
    if (moved <= 0) return events;   // (paused, stopped: nothing changes)

    // the attempts under way
    for (const [id, a] of this.attempts) {
      const seg = a.seg;
      a.wSum += (power || 0) * dt;
      const pr = project(seg, p, a.s - BACK_M - 20, a.s + moved + AHEAD_M);
      // the finish: the end line crossed, or the rider at the line's end (a corner there: the rider turns off before the line)
      const endX = seg.x[seg.n - 1], endY = seg.y[seg.n - 1];
      const e0 = across(last.p, endX, endY, seg.dir1), e1 = across(p, endX, endY, seg.dir1);
      const crossed = a.s > seg.L - Math.max(AHEAD_M, moved + 20) && e0.along < 0 && e1.along >= 0 && Math.min(e0.side, e1.side) <= START_SIDE_M + 10;
      if (crossed || (pr.d <= OFF_M && pr.s >= seg.L - END_M)) {
        const f = crossed ? (e1.along - e0.along > 1e-9 ? -e0.along / (e1.along - e0.along) : 1)
          : Math.max(0, Math.min(1 + END_M / Math.max(1, moved), (seg.L - a.s) / Math.max(1e-6, pr.s - a.s)));   // (to the line's very end: a few metres on at this step's pace)
        const elapsedS = Math.max(0, last.timeS + dt * f - a.t0);
        this.attempts.delete(id);
        addSplits(a, seg.L, a.t0 + elapsedS);
        events.push({ type: 'finish', seg: seg.def, elapsedS, avgW: elapsedS > 0 ? a.wSum / Math.max(elapsedS, timeS - a.t0) : 0, splits: a.splits.slice(0, a.n - 1), at: { lat, lon } });
        continue;
      }
      if (pr.d > OFF_M) { this.attempts.delete(id); events.push({ type: 'abort', seg: seg.def, reason: 'off' }); continue; }
      if (pr.s < a.s - BACK_M) { this.attempts.delete(id); events.push({ type: 'abort', seg: seg.def, reason: 'back' }); continue; }
      if (distM - a.d0 > seg.L * 1.5 + 500) { this.attempts.delete(id); events.push({ type: 'abort', seg: seg.def, reason: 'long' }); continue; }
      if (pr.s > a.s) { a.s = pr.s; addSplits(a, a.s, timeS); }
    }

    // starts on the way to being confirmed: on the line CONFIRM_M in (or dropped)
    for (const [id, q] of this.pending) {
      q.wSum += (power || 0) * dt;
      const pr = project(q.seg, p, 0, CONFIRM_M + moved + AHEAD_M);
      if (pr.d > OFF_M || distM - q.d0 > CONFIRM_M * 4 + moved) { this.pending.delete(id); continue; }
      q.hist.push([pr.s, timeS, distM]);
      if (pr.s < CONFIRM_M) continue;
      this.pending.delete(id);
      // the clock from when the rider left the line's start (round a corner the rider sits at s = 0 until they turn onto it)
      let t0 = q.t0, d0 = q.d0;
      const h = q.hist, i = h.findLastIndex(([s]) => s <= 0.5);
      if (i >= 0 && i + 1 < h.length) {
        const [sa, ta, da] = h[i], [sb, tb, db] = h[i + 1], f = sb > sa ? Math.max(0, Math.min(1, (0.5 - sa) / (sb - sa))) : 0;
        t0 = ta + (tb - ta) * f; d0 = da + (db - da) * f;
      }
      const a = { seg: q.seg, s: pr.s, t0, d0, wSum: q.wSum, n: splitCount(q.seg.L), splits: [], lastS: 0, lastT: t0 };
      addSplits(a, pr.s, timeS);
      this.attempts.set(id, a);
      events.push({ type: 'start', seg: q.seg.def, at: { lat, lon } });
    }

    // the start: the rider comes onto the line at its start — from before the start line, or from off the line (a
    // junction's corner: the line starts round the corner from the road the rider comes along)
    if (moved > MAX_JUMP_M) return events;
    for (const seg of this.segs) {
      const id = seg.def.id;
      if (this.attempts.has(id) || this.pending.has(id)) continue;
      const [bx0, by0, bx1, by1] = seg.box;
      if (p.x < bx0 || p.x > bx1 || p.y < by0 || p.y > by1) continue;
      const c1 = across(p, seg.x[0], seg.y[0], seg.dir0);
      if (c1.along < 0 || c1.along > START_IN_M + moved) continue;
      const now = project(seg, p, 0, START_IN_M + moved);
      if (now.d > START_SIDE_M || now.s > START_IN_M + moved) continue;
      const c0 = across(last.p, seg.x[0], seg.y[0], seg.dir0), was = project(seg, last.p, 0, START_IN_M + moved);
      if (!(c0.along < 0 || was.d > START_SIDE_M)) continue;   // (already on the line: not a start)
      // the start's time: when the rider was at the line's start (this step, prorated)
      const t0 = timeS - dt * Math.max(0, Math.min(1, now.s / moved));
      this.pending.set(id, { seg, t0, d0: distM - now.s, wSum: (power || 0) * (timeS - t0), hist: [[now.s, timeS, distM]] });
    }
    return events;
  }
}

// ---------- Splits (11 Dec 2026, owner: "split times along each effort") ----------
// An effort keeps its times at n − 1 evenly spaced points along the segment's line (k / n of the way, k = 1 … n − 1; the
// n-th is the effort's own time): every ~100 m, at least every 10 % and at most every 2 % of the length. The live gap to a
// best then follows the best's own pace up the climb instead of an even one.
export const SPLIT_M = 100, SPLITS_MIN = 10, SPLITS_MAX = 50;
/** How many parts a segment of L metres is split into. */
export function splitCount(L) { return Math.max(SPLITS_MIN, Math.min(SPLITS_MAX, Math.ceil((L || 0) / SPLIT_M))); }

/** The attempt reached sNew metres along at ride time tNew: the split times passed since its last step, interpolated. */
function addSplits(a, sNew, tNew) {
  const L = a.seg.L;
  if (!(L > 0) || !(sNew > a.lastS)) return;
  for (let k = a.splits.length + 1; k < a.n; k++) {
    const b = (k / a.n) * L;
    if (b > sNew) break;
    const t = a.lastT + (tNew - a.lastT) * ((b - a.lastS) / (sNew - a.lastS));
    a.splits.push(Math.round(Math.max(0, t - a.t0) * 10) / 10);
  }
  a.lastS = sNew; a.lastT = tNew;
}

/** An effort's time `frac` (0–1) of the way along: from its splits, else its time prorated over the distance. */
export function timeAt(effort, frac) {
  if (!effort || !(effort.elapsedS > 0)) return null;
  const f = Math.max(0, Math.min(1, frac));
  const sp = Array.isArray(effort.splits) && effort.splits.length && effort.splits.every(Number.isFinite) ? effort.splits : null;
  if (!sp) return effort.elapsedS * f;
  const n = sp.length + 1, x = f * n, k = Math.min(n - 1, Math.floor(x));
  const at = (i) => (i <= 0 ? 0 : i >= n ? effort.elapsedS : sp[i - 1]);
  return at(k) + (at(k + 1) - at(k)) * (x - k);
}

/** Seconds → "m:ss.s" (under an hour) or "h:mm:ss". */
export function fmtSegTime(s) {
  if (!Number.isFinite(s)) return '—';
  const neg = s < 0; s = Math.abs(s);
  if (s >= 3600) {
    const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), sec = Math.floor(s % 60);
    return `${neg ? '-' : ''}${h}:${String(m).padStart(2, '0')}:${String(sec).padStart(2, '0')}`;
  }
  const m = Math.floor(s / 60), sec = s - m * 60;
  return `${neg ? '-' : ''}${m}:${sec.toFixed(1).padStart(4, '0')}`;
}

/** A gap in seconds as "+0:12.3" / "-0:04.0" (negative: faster). */
export function fmtGap(s) {
  if (!Number.isFinite(s)) return '';
  return `${s < 0 ? '−' : '+'}${fmtSegTime(Math.abs(s))}`;
}

/** The banner's line: "KOM · Montée du Pic · 5.4 km · 6.8 %" (sprints: "Sprint · Quai des Lanternes · 600 m"). */
export function segmentLabel(def, { imperial = false } = {}) {
  const kind = def.kind === 'climb' ? 'KOM' : 'Sprint';
  const L = def.lengthM || 0;
  const len = imperial ? (L >= 300 ? `${(L / 1609.344).toFixed(1)} mi` : `${Math.round(L * 3.28084)} ft`)
    : L >= 1000 ? `${(L / 1000).toFixed(1)} km` : `${Math.round(L)} m`;
  const parts = [kind, def.name, len];
  if (def.kind === 'climb' && Number.isFinite(def.avgGradePct)) parts.push(`${def.avgGradePct.toFixed(1)} %`);
  return parts.join(' · ');
}

/**
 * The live gap to a best effort `frac` (0–1) of the way along, `elapsedS` seconds into the attempt: the best's own time
 * there, from its splits (timeAt); an older effort without splits: its time prorated over the distance. Negative: ahead.
 */
export function liveGap(best, frac, elapsedS) {
  if (!best || !(frac > 0)) return null;
  return elapsedS - timeAt(best, frac);
}

/**
 * The map a route's segments come from (routes/cities/<map>-segments.json): a graph map's id ('longvalley', 'pgh': a free
 * ride, a preset or a planned route on it), else a park route's scene id ('alpedhuez': its scene file's name, or its catalog
 * id), else null (an endless ride, a GPX of your own, a network route over a city loop).
 */
export function segmentMapOf(route) {
  return route?.base?.graph?.json?.id || route?.graph?.json?.id || sceneIdOf(route?.base || route) || null;
}

/** A park route's scene id: routes/scenes/<id>.json's <id>, else its catalog id when it is a park's (no graph, no network). */
export function sceneIdOf(route) {
  if (!route || route.graph || route.netRide || route.endless) return null;
  const m = /([A-Za-z0-9_-]+)\.json$/.exec(route.sceneUrl || '');
  if (m) return m[1];
  return route.park && route.id ? String(route.id) : null;
}

/** Checks a segments file: the problems found (an empty list: fine). */
export function validateSegments(doc) {
  const errs = [];
  if (doc?.format !== SEGMENTS_FORMAT) errs.push(`format is not ${SEGMENTS_FORMAT}`);
  const ids = new Set();
  for (const s of doc?.segments || []) {
    if (!s.id || ids.has(s.id)) errs.push(`duplicate or missing id ${s.id}`);
    ids.add(s.id);
    if (!['climb', 'sprint'].includes(s.kind)) errs.push(`${s.id}: kind ${s.kind}`);
    if (!(s.path?.length >= 2)) errs.push(`${s.id}: no path`);
    if (!(s.lengthM > 0)) errs.push(`${s.id}: length`);
    if (!Array.isArray(s.start) || !Array.isArray(s.end)) errs.push(`${s.id}: start / end`);
  }
  return errs;
}

/**
 * [menu review, 11 Dec] The segments a route rides, in riding order: `pts` the route's line sampled every ~20 m as
 * [{ lat, lon, m }] (m: the route's own metres) → [{ def, fromM, toM }]. A segment counts where the line comes onto its
 * start (within START_SIDE_M) and follows it (within OFF_M, never turning back) to its end; a lap riding it again
 * lists it again. For the menu's preview and the ride's profile (where they are, before you get there).
 */
/** [segments fix] Where the line crosses the segment's start line (square to its first ~20 m), in the line's metres,
 *  interpolated between its points: the first point near the start can be up to ~30 m before it. */
function startCrossM(seg, P, i) {
  const at = (k) => across(P[k], seg.x[0], seg.y[0], seg.dir0).along;
  for (let k = Math.max(1, i - 3); k < Math.min(P.length, i + 8); k++) {
    const a = at(k - 1), b = at(k);
    if (a < 0 && b >= 0) return P[k - 1].m + (P[k].m - P[k - 1].m) * (b - a > 1e-9 ? -a / (b - a) : 0);
  }
  return P[i].m + Math.max(0, -at(i));
}

export function segmentsOnLine(defs, pts) {
  if (!defs?.length || !pts?.length) return [];
  const f = localFrame(pts[0].lat, pts[0].lon), P = pts.map((p) => ({ ...f.xy(p.lat, p.lon), m: p.m })), out = [];
  for (const def of defs) {
    const seg = prepareSegment(def, f);
    for (let i = 0; i < P.length; i++) {
      if (Math.hypot(P[i].x - seg.x[0], P[i].y - seg.y[0]) > START_SIDE_M + 10) continue;
      let s = 0, end = -1;
      for (let k = i; k < P.length; k++) {
        const pr = project(seg, P[k], s - BACK_M, s + 120);
        if (pr.d > OFF_M) break;
        s = Math.max(s, pr.s);
        if (s >= seg.L - Math.max(END_M, 25)) { end = k; break; }
        if (P[k].m - P[i].m > seg.L * 1.5 + 200) break;
      }
      if (end >= 0) { out.push({ def, fromM: startCrossM(seg, P, i), toM: P[end].m }); i = end; }
    }
  }
  return out.sort((a, b) => a.fromM - b.fromM);
}

/**
 * [segments fix, 11 Dec] The segment a junction's way on leads onto: the one whose first graph edge is that arm, ridden the
 * same way — `t` { e: { id, len }, dir: ±1 } (js/network.js optionsAt) → { def, inM: metres from the junction to its
 * start } or null. (The segments' `edges` are in the edge's own forward metres.)
 */
export function segmentOnTraversal(defs, t) {
  if (!defs?.length || !t?.e) return null;
  const dir = t.dir > 0 ? '+' : '-';
  for (const def of defs) {
    const e0 = def.edges?.[0];
    if (!e0 || String(e0.edge) !== String(t.e.id) || e0.dir !== dir) continue;
    return { def, inM: Math.max(0, dir === '+' ? e0.fromM : (t.e.len || 0) - e0.fromM) };
  }
  return null;
}
