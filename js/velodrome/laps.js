// [1.5.0] The velodrome's laps, events and records (owner: lap records "Fastest lap, Each track event, Across
// profiles"; track events "4 km pursuit, 1 km time trial, Hour record"; pacer lights at "Workout's target"; a best-lap
// ghost). Pure: js/app/velodrome-ui.js keeps the state, the world (js/world/velodrome-world.js) draws it.
//
//   TRACK_EVENTS           the events: { id, name, short, distM | timeS, defaultKph, about }
//   new LapTracker(total, lineM)   .update(pos, t) → null | { n, s, track } a lap done (n: its number, s: its time,
//                          track: [[t, m]…] the lap's splits from the line); .lapN, .lapT0, .inLap(t) → { s, m }
//   better(id, score, old) whether a score beats a record ('lap' and the timed events: lower; 'hour': further)
//   fmtLap(s)              1:24.6
//   eventPaceMps(ev, best) the pacer lights' speed in an event: your best's, else the event's default
//   steadySpeed(watts, required)   the flat speed a power holds (required(v) → watts at v: physics.js powerRequired)

export const TRACK_EVENTS = [
  { id: 'pursuit', name: '4 km pursuit', short: 'Pursuit', distM: 4000, defaultKph: 38, about: '4 km from a standing start, as fast as you can' },
  { id: 'kilo', name: '1 km time trial', short: 'Kilo', distM: 1000, defaultKph: 40, about: 'One lap flat out from a standing start' },
  { id: 'hour', name: 'Hour record', short: 'Hour', timeS: 3600, defaultKph: 30, about: 'As far as you can ride in 60 minutes' },
];
export const EVENT_BY_ID = Object.fromEntries(TRACK_EVENTS.map((e) => [e.id, e]));

export class LapTracker {
  constructor(total, lineM = 0) { this.total = total; this.lineM = lineM; this.reset(); }
  reset() { this.prevM = null; this.lapN = 0; this.lapT0 = null; this.track = null; this.lastS = -1; }
  /** Metres past the line (0 … total). */
  since(pos) { const L = this.total; return ((((pos - this.lineM) % L) + L) % L); }
  update(pos, t) {
    const m = this.since(pos);
    let done = null;
    if (this.prevM != null && m < this.prevM - this.total / 2) {   // (over the line: the metres wrapped forward)
      if (this.lapT0 != null && this.track) { this.track.push([+(t - this.lapT0).toFixed(2), +this.total.toFixed(1)]); done = { n: this.lapN, s: t - this.lapT0, track: this.track }; }
      this.lapN++; this.lapT0 = t; this.track = [[0, 0]]; this.lastS = t;
    } else if (this.track && t - this.lastS >= .5 && m >= this.track.at(-1)[1]) { this.track.push([+(t - this.lapT0).toFixed(2), +m.toFixed(1)]); this.lastS = t; }
    this.prevM = m;
    return done;
  }
  /** Where this lap stands: { s since the line, m past it } (null before the first crossing). */
  inLap(t, pos) { return this.lapT0 == null ? null : { s: t - this.lapT0, m: this.since(pos) }; }
}

export function better(id, score, old) {
  if (score == null || !Number.isFinite(score) || score <= 0) return false;
  if (old == null) return true;
  return id === 'hour' ? score > old : score < old;
}
export function fmtLap(s) {
  if (!Number.isFinite(s)) return '–';
  const m = Math.floor(s / 60), r = s - m * 60;
  return m ? `${m}:${r.toFixed(1).padStart(4, '0')}` : `${r.toFixed(1)} s`;
}
export function eventPaceMps(ev, best) {
  if (!ev) return null;
  if (ev.distM && best?.s > 0) return ev.distM / best.s;
  if (ev.timeS && best?.m > 0) return best.m / ev.timeS;
  return ev.defaultKph / 3.6;
}
export function steadySpeed(watts, required) {
  if (!(watts > 0)) return 0;
  let lo = 0, hi = 30;
  for (let i = 0; i < 40; i++) { const v = (lo + hi) / 2; if (required(v) > watts) hi = v; else lo = v; }
  return (lo + hi) / 2;
}
