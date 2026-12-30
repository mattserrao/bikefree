// How riders turn their pedals. [fans and animation, 30 Dec 2026] Only arithmetic: the race (js/race/race.js), the company (life/company.js), the road's riders and every
// world's own rider use it.
//
//   turnCadence(cur, rpm, dt)                 the legs' cadence, eased toward what the trainer says (it reports in steps; the legs do not jump)
//   styleOf(id)                               a rider's own way of riding: { spin rpm he likes, grind how far a hill pulls him down, habit 0–1 }
//   cadenceFor(style, { v, grade, share })    the cadence that suits the road: slower up a hill, quicker in a sprint, none when he lets it roll (share: power / FTP)

export const PEDAL = { tauS: .22, stopS: .14, minRpm: 52, maxRpm: 118, rollShare: .12 };

/** The legs follow the trainer within about a quarter of a second; they stop a little quicker than they start.        pure */
export function turnCadence(cur, rpm, dt) {
  const a = Math.max(0, cur || 0), b = Math.max(0, rpm || 0); if (!(dt > 0)) return a || b;
  const x = a + (b - a) * (1 - Math.exp(-Math.min(dt, 1) / (b < a * .3 ? PEDAL.stopS : PEDAL.tauS))); return Math.abs(x - b) < .3 ? b : x;
}
const hash = (s) => { let h = 2166136261; for (const c of String(s)) h = Math.imul(h ^ c.charCodeAt(0), 16777619); h ^= h >>> 15; h = Math.imul(h, 2246822507); return ((h ^ (h >>> 13)) >>> 0) / 4294967296; };
export function styleOf(id) { return { spin: 83 + 14 * hash(`${id}s`), grind: .7 + .6 * hash(`${id}g`), habit: hash(`${id}h`) }; }
export function cadenceFor(S, { v = 0, grade = 0, share = .6 } = {}) {
  if (!(v > .5) || share < PEDAL.rollShare) return 0;
  const hill = Math.max(0, grade - 2) * 2.6 * S.grind, slow = Math.max(0, 5 - v) * 2.5, push = Math.max(-6, Math.min(16, (share - .75) * 22)), down = grade < -2 ? 4 : 0;
  return Math.max(PEDAL.minRpm, Math.min(PEDAL.maxRpm, S.spin + push + down - hill - slow));
}
