// The hall round the velodrome's figure 8, in the arena's own metres and pure (js/velodrome/track.js has the track itself): the ring the stands
// and the walls follow, how high they and the barriers stand, and the tunnel under the bridge. [velodrome treatment, 26 Dec 2026]
//
//   ringAt(u, d, out?)  → { x, z, nx, nz (outwards), s (the track metre beside it), zone }   the ring d metres outside the centre line; u 0–1 once round the hall
//   ZONES               the lap's four sides as the ring meets them: finish (the finish straight), east, bridge, west, back
//   standBase(s)        the first row's floor; barrierH(side, s) the barrier's height (side +1 right, −1 left)
//   wallZ(x) / roofY(x, z)   the hall's half width at x, the roof over a place
import { trackAt, bankAt, TRACK, LAP_M, BRIDGE_S } from './track.js';

const th = (TRACK.thetaDeg * Math.PI) / 180, CO = Math.cos(th), SI = Math.sin(th), TA = Math.tan(th);
export const LOOP_X = TRACK.R / SI, LEG = TRACK.R / TA, ARC_M = TRACK.R * (Math.PI + 2 * th);
export const RING = { front: 5, rows: 15, depth: .84, rise: .47, wall: 21.5, eaves: 20.5, crown: 30 };
/** The tunnel: the lower straight's way under the bridge, halfM each side of the crossing; half its width; its ceiling; the fans' floor over it. */
export const TUNNEL = { halfM: 15, halfW: 4.45, ceiling: 4.72, top: 5.28 };
/** The lower straight's direction through the crossing and its right-hand side (x, z). */
export const LOWER = { x: CO, z: -SI, rx: SI, rz: CO };
/** The upper straight's (over the bridge). */
export const UPPER = { x: -CO, z: -SI, rx: SI, rz: -CO };

const LEGS = [LEG, ARC_M, LEG, LEG, ARC_M, LEG], TOTAL = LEGS.reduce((a, b) => a + b, 0), START = LEGS.map((_, i) => LEGS.slice(0, i).reduce((a, b) => a + b, 0) / TOTAL);
export const RING_M = TOTAL;
export const ZONES = ['finish', 'east', 'bridge', 'back', 'west', 'far'];
const wrap = (s) => ((s % LAP_M) + LAP_M) % LAP_M;

export function ringAt(u, d, out = {}) {
  u = ((u % 1) + 1) % 1; let i = 5; while (i > 0 && u < START[i]) i--;
  const f = Math.min(1, ((u - START[i]) * TOTAL) / LEGS[i]), c0 = d * TA, near = i === 0 || i === 3 ? f : 1 - f, t = c0 + near * (LEG - c0);
  if (i === 1 || i === 4) {
    const e = i === 1 ? 1 : -1, a0 = i === 1 ? Math.atan2(-CO, -SI) : Math.atan2(CO, SI), a = a0 + f * (Math.PI + 2 * th), r = TRACK.R + d;
    out.nx = Math.cos(a); out.nz = Math.sin(a); out.x = e * LOOP_X + r * out.nx; out.z = r * out.nz;
    out.s = i === 1 ? LEG + f * ARC_M : LAP_M - LEG - f * ARC_M;
  } else {
    const [dx, dz, nx, nz, s] = i === 0 ? [CO, -SI, -SI, -CO, t] : i === 2 ? [CO, SI, -SI, CO, BRIDGE_S - t] : i === 3 ? [-CO, SI, SI, CO, LAP_M - t] : [-CO, -SI, SI, -CO, BRIDGE_S + t];
    out.x = dx * t + nx * d; out.z = dz * t + nz * d; out.nx = nx; out.nz = nz; out.s = wrap(s);
  }
  out.zone = ZONES[i]; return out;
}

/** How high the first row's floor lies: over the barrier on the straights, up with the banking in the bends. */
export const standBase = (s) => 1.12 + (TRACK.width * Math.sin(bankAt(s).bank));
/** The barrier's height: the inner one low, so the infield shows; both full over the bridge and on the lower straight near it. */
export function barrierH(side, s) {
  s = wrap(s); let u = Math.abs(s - BRIDGE_S), v = Math.min(s, LAP_M - s); const b = bankAt(s), ease = (x) => { const t = Math.max(0, Math.min(1, x)); return t * t * (3 - 2 * t); };
  const inner = side === b.turn ? 1 : 0, high = Math.max(ease((62 - u) / 24), ease((40 - v) / 16));
  return inner ? .58 + .47 * high : 1.05;
}
/** The hall's half width (m) at x: the wall ring's own line; 0 outside the hall. */
export function wallZ(x, d = RING.wall) {
  const ax = Math.abs(x), end = LEG * CO - SI * d;
  if (ax < end) return ax * TA + d / CO;
  const k = (TRACK.R + d) ** 2 - (ax - LOOP_X) ** 2; return k > 0 ? Math.sqrt(k) : 0;
}
export const HALL_X = LOOP_X + TRACK.R + RING.wall;
/** The roof's underside over (x, z): timber arches from wall to wall, lower towards the two ends. */
export function roofY(x, z) {
  const w = wallZ(x); if (w < .5) return RING.eaves; const f = Math.min(1, Math.abs(z) / w), top = (RING.crown - RING.eaves) * Math.min(1, w / 40) ** .75;
  return RING.eaves + top * (1 - f * f);
}
/** Whether (x, z) lies in the tunnel's plan (grow: m wider). */
export const underBridge = (x, z, grow = 0) => Math.abs(x * LOWER.x + z * LOWER.z) < TUNNEL.halfM + grow && Math.abs(x * LOWER.rx + z * LOWER.rz) < TUNNEL.halfW + grow;
export { trackAt };
