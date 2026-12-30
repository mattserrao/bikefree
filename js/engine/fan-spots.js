// Where the fans stand between the big crowds: a few people at a bend, by a farm, at a lay-by with their camper; and here and there a wild corner, where the road is full of them until he comes.
// [fans and animation, 30 Dec 2026] (from a review of our own: Cairo had fans beside a fiftieth of its road, Stelvio beside a fifteenth.) Works out places only; route-race.js makes them zones, fans.js the people.
//
//   scene.raceDay "groups": false none, or a number: how many for one of the usual (.5: half). Nothing where a route's own crowd list is empty (the circuits, Olympus, Pico de Águila: meant so), unless it asks with a number.
import { randomSequence } from '../world/toolbox/core/random.js';

export const SPOTS = { openM: 330, homesM: 215, climbM: 235, fallM: 430, keepM: 70, cornerEveryM: 5200, cornerM: 86, mostCorners: 14 };
/**
 * total: m of road; grade(s) in per cent, turn(s) degrees of bend in the 50 m round s, homes(s) are there houses; ok(s, side, far) can people stand there (side −1 left, +1 right; far: a flat place for a camper);
 * free(a, b): nothing else there; taken: [[from, to]] the crowds already made.
 * → [{ s, len, sides, kind: 'group' | 'camp' | 'corner', climb }], in order.        pure
 */
export function fanSpots({ total, grade, turn, homes, ok, free, taken = [], k = 1, seed = 7 }) {
  const r = randomSequence(seed), out = [], T = taken.map(([a, b]) => [a - SPOTS.keepM, b + SPOTS.keepM]).sort((p, q) => p[0] - q[0]), clash = (a, b) => T.some((q) => a < q[1] && b > q[0]), side1 = (s) => (r() < .5 ? [-1, 1] : [1, -1]).find((e) => ok(s, e));
  if (!(k > 0) || total < 600) return out;
  // the wild corners first: one in every few kilometres, on the best climb or bend there with room on both sides
  const want = Math.min(SPOTS.mostCorners, Math.max(total > 3000 ? 2 : 1, Math.round(total / SPOTS.cornerEveryM * k))), W = (total - 500) / want, L = SPOTS.cornerM;
  for (let i = 0; i < want; i++) { let best = null; for (let s = 250 + i * W; s < 250 + (i + .86) * W; s += 45) { if (clash(s, s + L) || !free(s, s + L)) continue; let room = 0; for (let u = 6; u < L; u += 16) for (const e of [-1, 1]) room += ok(s + u, e) ? 1 : 0; if (room < 8) continue; const g = grade(s + L / 2), v = Math.min(9, Math.max(0, g)) + Math.min(5, turn(s + L / 2) / 14) + room * .35 + r() * 2 - (g < -2.5 ? 6 : 0); if (!best || v > best.v) best = { v, s, g }; }
    if (best) { out.push({ s: best.s, len: L, sides: [-1, 1], kind: 'corner', climb: best.g >= 3 }); T.push([best.s - SPOTS.keepM, best.s + L + SPOTS.keepM]); } }
  // then the few: each at the sharpest bend near where he is due
  for (let s = 170 + r() * 120, n = 0; s < total - 90;) {
    const g = grade(s), gap = (homes(s) ? SPOTS.homesM : g > 4 ? SPOTS.climbM : g < -3 ? SPOTS.fallM : SPOTS.openM) / k; let best = null; for (let u = s - 40; u <= s + 40; u += 16) { const len = 4 + r() * 9; if (u < 60 || clash(u, u + len) || !free(u, u + len)) continue; const e = side1(u + len / 2); if (!e) continue; const v = turn(u) + r() * 6; if (!best || v > best.v) best = { v, u, len, e }; }
    if (best) { const camp = ++n >= 3 && !homes(best.u) && ok(best.u + best.len / 2, best.e, true); if (camp) n = -1; out.push({ s: best.u, len: best.len, sides: [best.e], kind: camp ? 'camp' : 'group', climb: g >= 3 }); }
    s = (best ? best.u : s) + gap * (.65 + r() * .7); }
  return out.sort((p, q) => p.s - q.s);
}
