// How the riders round you behave: the way they change their line, the small things they do, how they answer you, what they do over the line. [fans and animation, 30 Dec 2026]
// Only arithmetic and names (js/world/rider-emotes.js HABITS has the movements); life/race-riders.js plays them.

/** A change of line as a bike makes it: the place across eased (no step in his speed sideways), his bike turned the way he goes, leaning in first and out after.
 *  g: { x, vx } kept from call to call (or null) → { x m, vx m/s, yaw rad + right, lean rad + right }        pure */
export const GLIDE = { w: 7, jumpM: 2.6, maxYaw: .2, maxLean: .24 };
export function glide(g, x, v, dt) {
  if (!g || Math.abs(x - g.x) > GLIDE.jumpM) return { x, vx: 0, yaw: 0, lean: 0 }; if (!(dt > 0)) return g;
  let X = g.x, V = g.vx, A = 0; const n = Math.ceil(dt / .02), h = dt / n; for (let i = 0; i < n; i++) { const a = GLIDE.w * GLIDE.w * (x - X) - 2 * GLIDE.w * V; V += a * h; X += V * h; A += a / n; }
  const go = Math.min(1, Math.max(0, (v || 0) / 3)), cut = (q, m) => Math.max(-m, Math.min(m, q)); return { x: X, vx: V, yaw: cut(Math.atan2(V, Math.max(3, v || 0)), GLIDE.maxYaw) * go, lean: cut(Math.atan(A / 9.81), GLIDE.maxLean) * go };
}

/** The small things a rider does (js/world/rider-emotes.js HABITS) and when: seconds between two; on a hill others than on the flat, none going down fast or at his limit.        pure */
export const HABIT = { firstS: [6, 30], everyS: [16, 46], hill: 5, down: -5, maxShare: .92, hillShare: 1.12, minV: 4, hillV: 1.6 };
/** r: { speed, grade, power, ftp }, x: 0–1 by chance, behind: is there a wheel behind him to let through → a habit's name, 'rise' (out of the saddle for a moment), or null */
export function habitFor(r, x, behind = false) {
  const v = r.speed || 0, g = r.grade || 0, share = (r.power || 0) / (r.ftp || 250); if (g < HABIT.down) return null;
  if (g > HABIT.hill) return v < HABIT.hillV || share > HABIT.hillShare ? null : x < .30 ? 'rise' : x < .55 ? 'puff' : x < .72 ? (g < 11 ? 'sweat' : 'puff') : x < .86 ? (g < 8 && share < 1 ? 'drink' : 'puff') : 'lookBack';
  if (v < HABIT.minV || share > HABIT.maxShare) return null; return x < .34 ? 'lookBack' : x < .62 ? 'drink' : x < .84 || !behind ? 'shake' : 'elbow';
}

/** Over the line: r { place, close (a wheel or less behind the one before him), mate (his team has won) }, x by chance → what he does, or null (the winner's salute: race-riders.js).        pure */
export function finishAct(r, x) {
  if (r.place === 1) return null; if (r.place <= 3) return r.close && x < .6 ? 'beaten' : 'fist'; if (r.mate) return x < .75 ? 'fist' : 'sitUp';
  return r.close && x < .2 ? 'beaten' : x < .58 ? 'spent' : x < .9 ? 'sitUp' : 'puff';
}

/** What happens between you and one of them, watched from frame to frame. m: { side } kept; along m he is ahead of you (+), across m he is right of you (+) → 'pass' as one of you goes by the other, else null.        pure */
export const NEAR = { passM: 1.2, acrossM: 4.5, seeM: 24, pushM: 10, coolS: 35, answers: 2 };
export function passing(m, along, across) { const side = along > NEAR.passM ? 1 : along < -NEAR.passM ? -1 : m.side || 0, was = m.side || 0; m.side = side; return was && side !== was && Math.abs(across) < NEAR.acrossM && Math.abs(along) < 6 ? 'pass' : null; }
/** The way he turns to you: you are on his left when he is right of you. */
export const toward = (across, what) => `${what}${across > 0 ? 'Left' : 'Right'}`;
