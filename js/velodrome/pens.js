// The standing places inside the track (not on Light and phones): pens behind crowd fences along the lower straight's inner side and between the tents and stalls of both loops, so that there
// are people on your left as well as on your right. Pure. [velodrome broadcast, 28 Dec 2026]
//
//   PENS → [{ side: 1 east | −1 west, x, z (the middle of its front fence), yaw (the way its people look), w, rows, bend }]
import { LOOP_X, LOWER } from './ring.js';
const PITCH = .78, list = [];
// along the straight, thirteen metres in from its middle: outside the warm-up lane, before the teams' cars
for (const e of [1, -1]) for (let t = 40; t < 100; t += 15) { const d = 12.5, a = t + 6; list.push({ side: e, x: LOWER.x * e * a + LOWER.rx * e * d, z: LOWER.z * e * a + LOWER.rz * e * d, yaw: Math.atan2(-LOWER.rx * e, -LOWER.rz * e), w: 12, rows: 4 }); }
// round the bends, where neither tent nor stall stands
const ring = (side, deg, w) => { const a = deg * Math.PI / 180, R = 47.4; list.push({ side, x: side * LOOP_X + Math.cos(a) * R, z: Math.sin(a) * R, yaw: Math.atan2(Math.cos(a), Math.sin(a)), w, rows: 3 }); };
for (let k = 0; k < 13; k++) { const deg = k / 13 * 360; if (deg > 128 && deg < 232) continue; ring(1, deg, 10); }
for (const [deg, w] of [[-36, 9], [-13, 8], [23, 11], [61, 10], [87, 10], [113, 10]]) ring(-1, deg, w);
export const PENS = list;
/** r to its right, f forwards of a pen's front fence → [x, z]. */
export const inPen = (p, r, f) => { const s = Math.sin(p.yaw), c = Math.cos(p.yaw); return [p.x - c * r + s * f, p.z + s * r + c * f]; };
export { PITCH as PEN_PITCH };
