// Dark inside a tunnel, and the light at its end (23 Dec 2026, Milford Road). While the rider is in the bore the sun and the sky's light on everything near him are taken down, the air is clear of mist and haze,
// and the picture's own eye (post.js) gets used to it; out of the far end the day comes back at once, too bright for a moment.
// A route's ENGINE_ROUTES entry: bore: { fromM, toM, dark (.10: what is left of the day in the middle), inM (55: how far in it takes), outM (26), flare (1.5: how much too bright the day is at first), flareM (90), halfM (5.2: no ground so far to each side of the straight line between its mouths; more where the road bends inside), bowed: true (a wide cave on a bend: the ground is cut out along the bend, and no grass grows there), second: [fromM, toM] of another tunnel, kept clear of the ground too, both: true (the second is as dark as the first), rim ([.30, .27, .22]: the colour of the light on his back), lift (0: how much of the day is thrown about inside, for a short bore with light at both ends), lit: true (lamps of its own light its road: the asphalt is not darkened inside [timanfaya treatment]) }. Off unless given. The lining is the toolbox's own (structures/hewn-tunnel.js), which lights itself.
import { RIDER_RIM } from '../world/rider.js';

/** what share of the day is left at metre s        pure */
export const dayIn = (s, { fromM, toM, dark = .1, inM = 55, outM = 26 }) => { const k = Math.max(0, Math.min(1, Math.min((s - fromM) / inM, (toM - s) / outM))), e = k * k * (3 - 2 * k); return 1 - (1 - dark) * e; };
/** how much too bright the day is to eyes used to the dark, at metre s (0–1): from just inside the far mouth, gone 90 m on        pure */
export const dazzle = (s, { toM, flareM = 90 }) => { const a = Math.max(0, Math.min(1, (s - toM + 14) / 16)), b = Math.max(0, Math.min(1, (toM + flareM - s) / flareM)); return a * b * b; };
function flare(world, B, s) { const d = dazzle(s, B), U = world.pic?.m?.final?.uniforms; if (!U || (!d && !world._boreD)) return; world._boreD = d; U.uExp.value = world.look2.exp * (1 + (B.flare ?? 1.5) * d); }
/** once a frame, after the look and the mist are set: world is EngineWorld, G lit.js' shared uniforms. */
export function boreLight(world, G) {
  const B0 = world.own.bore, s = world.s || 0, B = B0.both && B0.second && Math.abs(s - B0.second[0]) < Math.abs(s - B0.fromM) ? { ...B0, fromM: B0.second[0], toM: B0.second[1] } : B0; flare(world, B, s); const k = dayIn(s, B), was = world._boreK ?? 1; world._boreK = k; if (k >= 1) { if (was < 1) { G.uLamp.value.w = 0; world.scene.environmentIntensity = 1; world.sun2.intensity = 1; world._sunLight(); } return k; }
  world.scene.environmentIntensity = k + (B.lift || 0) * (1 - k); world.sun2.intensity = Math.max(0, 1 - Math.min((s - B.fromM) / 9, (B.toM - s) / 5)); G.uMist.value.x *= k ** 2; G.uMist.value.y *= k ** 2; G.uLook.value.z = world.look2.haze * k;
  // his own lamp on the road ahead, and the tunnel's on his back
  const q = world.at(world.s || 0, 0).f, n = Math.hypot(q.x, q.z) || 1; G.uLamp.value.set(q.x / n, q.z / n, 2.6 * (1 - k), Math.min(1, (1 - k) * 2.2)); RIDER_RIM.value.setRGB(...(B.rim || [.30, .27, .22])).multiplyScalar(1 - k); return k;
}
