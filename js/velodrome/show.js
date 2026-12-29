// The velodrome's light follows the session: calm while you warm up, the house down and a spotlight on you in the hard intervals, the full show on
// the last lap. Pure: what the light should be now; the world eases towards it over some five seconds, so nothing flashes. [velodrome treatment, 26 Dec 2026]
//
//   showFor(state) → { mood, house 0–1, spot 0–1, gala 0–1 }
//     state: { workout: true in one, kind: the step's ('warmup' | 'cooldown' | 'erg' | 'free' …), share: target ÷ FTP | null, togo: laps to go | null, laps: the ride's laps in all | null, event: a track event is on, race: true, test: the FTP test, done, heat: how far the Hour record has built the hall, 0–1 | null }
//   easeShow(now, want, dt) → now, moved (in place)
export const SHOW = { hardShare: .95, easeS: 5, calm: { house: 1, spot: 0, gala: 0 }, steady: { house: .86, spot: .15, gala: .12 }, hard: { house: .24, spot: 1, gala: .3 }, test: { house: .12, spot: 1, gala: 0 }, last: { house: .40, spot: .75, gala: 1 } };

/** How far a ride of so many laps has come, 0 at the first to 1 as the last begins; 0 where nothing is counted. [velodrome broadcast, 28 Dec 2026] */
export function heatOf(togo, laps) { return togo > 0 && laps > 2 ? Math.max(0, Math.min(1, (laps - togo) / (laps - 1))) : 0; }
export function showFor({ workout = false, kind = '', share = null, togo = null, laps = null, event = false, race = false, test = false, done = false, heat = null } = {}) {
  const say = (mood) => ({ mood, ...SHOW[mood] });
  if (done) return say('last');
  if (test) return say('test');
  if (togo === 1) return say('last');
  if (workout) { if (/warm|cool/i.test(kind)) return say('calm'); return say(share != null && share >= SHOW.hardShare ? 'hard' : 'calm'); }
  // ([hour record] by its clock: calm at first, all the light of a last lap in its last minutes, without the cameras' flashes until the last one)
  if (heat != null) { const now = say('calm'); for (const f of ['house', 'spot', 'gala']) now[f] += (SHOW.last[f] - now[f]) * heat; now.heat = heat; return now; }
  // lap by lap from there towards the last one's light, two thirds of the way by the last but one
  const now = say(event || race ? 'steady' : 'calm'), k = heatOf(togo, laps) * .66; if (k > 0) { for (const f of ['house', 'spot', 'gala']) now[f] += (SHOW.last[f] - now[f]) * k; now.heat = k; } return now;
}
/** One step towards what is wanted: at most the whole way in SHOW.easeS seconds, never a jump. */
/** The cameras in the stands on the last lap and for a record: small, one after another, never more than FLASH.most in any second, none in a workout or the test. want: showFor's; → the seconds until the next, or null. */
export const FLASH = { most: 3, gapS: .36, spreadS: 1.1, lastS: .13 };
export function nextFlash(want, { cheer = false, workout = false, off = false } = {}, random = Math.random()) { return off || workout || !(cheer || want?.mood === 'last') ? null : FLASH.gapS + FLASH.spreadS * random * (cheer ? .5 : 1); }
export function easeShow(now, want, dt) { const k = Math.max(0, Math.min(1, dt)) / SHOW.easeS; for (const f of ['house', 'spot', 'gala']) { const e = want[f] - (now[f] ?? 0); now[f] = (now[f] ?? 0) + Math.sign(e) * Math.min(Math.abs(e), k); } return now; }
