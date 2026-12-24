// Dark inside a tunnel, and the light at its end (23 Dec 2026, Milford Road). While the rider is in the bore the sun and the sky's light on everything near him are taken down, the air is clear of mist and haze,
// and the picture's own eye (post.js) gets used to it; out of the far end the day comes back at once, too bright for a moment.
// A route's ENGINE_ROUTES entry: bore: { fromM, toM, dark (.10: what is left of the day in the middle), inM (55: how far in it takes), outM (26) }. Off unless given. The lining is the toolbox's own (structures/hewn-tunnel.js), which lights itself.
import { RIDER_RIM } from '../world/rider.js';

/** what share of the day is left at metre s        pure */
export const dayIn = (s, { fromM, toM, dark = .1, inM = 55, outM = 26 }) => { const k = Math.max(0, Math.min(1, Math.min((s - fromM) / inM, (toM - s) / outM))), e = k * k * (3 - 2 * k); return 1 - (1 - dark) * e; };
/** once a frame, after the look and the mist are set: world is EngineWorld, G lit.js' shared uniforms. */
export function boreLight(world, G) {
  const B = world.own.bore, k = dayIn(world.s || 0, B), was = world._boreK ?? 1; world._boreK = k; if (k >= 1) { if (was < 1) { G.uLamp.value.w = 0; world.scene.environmentIntensity = 1; world.sun2.intensity = 1; world._sunLight(); } return k; }
  world.scene.environmentIntensity = k; world.sun2.intensity = Math.max(0, (k - (B.dark ?? .1)) / (1 - (B.dark ?? .1))); G.uMist.value.x *= k ** 2; G.uMist.value.y *= k ** 2; G.uLook.value.z = world.look2.haze * k;
  // his own lamp on the road ahead, and the tunnel's on his back
  const q = world.at(world.s || 0, 0).f, n = Math.hypot(q.x, q.z) || 1; G.uLamp.value.set(q.x / n, q.z / n, 2.6 * (1 - k), Math.min(1, (1 - k) * 2.2)); RIDER_RIM.value.setRGB(.30, .27, .22).multiplyScalar(1 - k); return k;
}
