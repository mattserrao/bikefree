// The velodrome's light follows the session: calm while you warm up, the house down and a spotlight on you in the hard intervals, the full show on
// the last lap. Pure: what the light should be now; the world eases towards it over some five seconds, so nothing flashes. [velodrome treatment, 26 Dec 2026]
//
//   showFor(state) → { mood, house 0–1, spot 0–1, gala 0–1 }
//     state: { workout: true in one, kind: the step's ('warmup' | 'cooldown' | 'erg' | 'free' …), share: target ÷ FTP | null, togo: laps to go | null, event: a track event is on, race: true, test: the FTP test, done }
//   easeShow(now, want, dt) → now, moved (in place)
export const SHOW = { hardShare: .95, easeS: 5, calm: { house: 1, spot: 0, gala: 0 }, steady: { house: .86, spot: .15, gala: .12 }, hard: { house: .34, spot: 1, gala: .3 }, test: { house: .22, spot: 1, gala: 0 }, last: { house: .62, spot: .75, gala: 1 } };

export function showFor({ workout = false, kind = '', share = null, togo = null, event = false, race = false, test = false, done = false } = {}) {
  const say = (mood) => ({ mood, ...SHOW[mood] });
  if (done) return say('last');
  if (test) return say('test');
  if (togo === 1) return say('last');
  if (workout) { if (/warm|cool/i.test(kind)) return say('calm'); return say(share != null && share >= SHOW.hardShare ? 'hard' : 'calm'); }
  return say(event || race ? 'steady' : 'calm');
}
/** One step towards what is wanted: at most the whole way in SHOW.easeS seconds, never a jump. */
export function easeShow(now, want, dt) { const k = Math.max(0, Math.min(1, dt)) / SHOW.easeS; for (const f of ['house', 'spot', 'gala']) { const e = want[f] - (now[f] ?? 0); now[f] = (now[f] ?? 0) + Math.sign(e) * Math.min(Math.abs(e), k); } return now; }
