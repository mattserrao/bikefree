// The Hour record's arithmetic: sixty minutes that count down and never stop, ridden against your own best hour. Pure:
// js/app/velodrome-ui.js rides it, js/session.js holds you at the line until GO. [hour record, 28 Dec 2026]
//
//   HOUR                    its length, how often the way is noted, when the pace is shown, the calls, the last count
//   bestAt(best, t)         metres your best hour had after t seconds: along its own track, else at its even pace; null: no best
//   new HourRide(best)      .update(t, m) → [events]: { id: 'call', min, text, gapM } | { id: 'past' } (you are past your best) | { id: 'over' }
//                           .m, .t, .gapM() (+ ahead of your best), .projected() (metres at the end at the pace of the last five minutes, null
//                           at first), .score() (metres at 60:00 exactly), .track (metres every HOUR.everyS seconds, for the next one)
//   countOf(t)              10 … 1 in the last ten seconds, else null
//   hourHeat(t)             how far the hall has built, 0–1: calm for ten minutes, all of it for the last five
//   clockText(s)            60:00
export const HOUR = {
  s: 3600, everyS: 10, paceFromS: 120, paceOverS: 300, count: 10, lateS: 5,
  calls: [[600, '10 min done'], [1200, '20 min done'], [1800, 'Halfway'], [2400, '20 min to go'], [3000, '10 min to go'], [3300, '5 min to go'], [3540, 'Final minute!']],
  calmS: 600, fullS: 3300,
};

const along = (track, t) => { const x = Math.max(0, Math.min(track.length - 1, t / HOUR.everyS)), i = Math.floor(x); return i + 1 < track.length ? track[i] + (track[i + 1] - track[i]) * (x - i) : track[i]; };
export function bestAt(best, t) {
  if (!(best?.m > 0)) return null;
  const k = Math.max(0, Math.min(HOUR.s, t));
  return best.track?.length === HOUR.s / HOUR.everyS + 1 ? along(best.track, k) : best.m * k / HOUR.s;
}

export class HourRide {
  constructor(best = null) { this.best = best?.m > 0 ? best : null; this.t = 0; this.m = 0; this.track = [0]; this.passed = false; this.over = false; }
  update(t, m) {
    const out = [], t0 = this.t, m0 = this.m;
    if (this.over || !(t > t0)) return out;
    const end = Math.min(t, HOUR.s), at = (x) => m0 + (m - m0) * (x - t0) / (t - t0);   // (between two steps of the clock: in a straight line)
    while (this.track.length * HOUR.everyS <= end) this.track.push(at(this.track.length * HOUR.everyS));
    this.m = at(end); this.t = end;
    for (const [s, text] of HOUR.calls) if (t0 < s && end >= s && end - s < HOUR.lateS) out.push({ id: 'call', s, text, gapM: this.gapM() });
    if (this.best && !this.passed && this.m > this.best.m) { this.passed = true; if (end < HOUR.s) out.push({ id: 'past' }); }
    if (end >= HOUR.s) { this.over = true; out.push({ id: 'over' }); }
    return out;
  }
  gapM() { const b = bestAt(this.best, this.t); return b == null ? null : this.m - b; }
  projected() {
    if (this.t < HOUR.paceFromS) return null;
    const from = Math.max(0, this.t - HOUR.paceOverS), was = from / HOUR.everyS > this.track.length - 1 ? this.track.at(-1) : along(this.track, from);
    return this.m + (this.m - was) / (this.t - from) * (HOUR.s - this.t);
  }
  score() { return this.over ? this.m : null; }
}

export function countOf(t) { const left = HOUR.s - t; return left > 0 && left <= HOUR.count ? Math.ceil(left) : null; }
export function hourHeat(t) { return Math.max(0, Math.min(1, (t - HOUR.calmS) / (HOUR.fullS - HOUR.calmS))); }
export function clockText(s) { const n = Math.max(0, Math.ceil(s - 1e-6)); return `${Math.floor(n / 60)}:${String(n % 60).padStart(2, '0')}`; }
