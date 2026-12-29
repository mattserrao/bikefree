// Toolbox core: a road that leans. On stretches of a route the carriageway rises from its right-hand (or left-hand) edge into a banked curve, gentle at the foot and steeper the higher one goes,
// as the old concrete ovals were built. Plain numbers, no three.js: road-frame.js riderPose() asks it how high the slab lies under a wheel, so the rider, the bots, the pacer and the ghost all stand on it,
// and roadside/banked-track.js draws the slab by the same sums. The ridden line itself keeps its height: gradient, resistance and distance know nothing of any of this. [monza, 28 Dec 2026]
//
//   The line may also climb the bank on later laps (line, bankShift): the rider, the bots, the pacer and the ghost go up together. [monza, second round, 28 Dec 2026]
//   scene "bankedTrack": [{ "fromM", "toM": where it rises out of the level road and is level again, "easeM": over how many metres (150), "high": "left" (the outside of a right-hand bend) or "right",
//     "lowM": the low edge, metres from the middle of the road (3.6), "wideM": the slab from edge to edge (17), "slope": rise per metre at the low edge (.23), "curve": how much steeper with each metre up (.034), … }]      (the rest: banked-track.js)

const LINE = 1.54;      // the ridden line, metres right of the middle (road-frame.js LANE_OFFSET): there the slab lies at the road's own height
const smooth = (t) => { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); };
const zoneAt = (list, s) => { for (const z of list) if (s > z.fromM && s < z.toM) return z; return null; };

/** 0 level … 1 the whole bank, at metre s of zone z. */
export const bankK = (z, s) => smooth(Math.min(s - z.fromM, z.toM - s) / (z.easeM ?? 150));
/** Metres up the slope from the low edge, for a place d metres right of the middle. */
export const upAlong = (z, d) => (z.lowM ?? 3.6) + (z.high === 'right' ? d : -d);
const profile = (z, u) => (z.slope ?? .23) * u + (z.curve ?? .034) * u * u / 2;
/** How far the slab lies over the ridden line's height, d metres right of the middle. */
export const riseAt = (z, s, d) => bankK(z, s) * (profile(z, upAlong(z, d)) - profile(z, upAlong(z, LINE)));
/** The slab's lean there: radians, + to the rider's right (its left side is the higher). */
export const leanAt = (z, s, d) => Math.atan(bankK(z, s) * ((z.slope ?? .23) + (z.curve ?? .034) * upAlong(z, d))) * (z.high === 'right' ? -1 : 1);

/** For any place on a scene's road: height over the ridden line, 0 where nothing is banked. */
export function bankRise(scene, s, d) { const L = scene?.bankedTrack; if (!L?.length) return 0; const z = zoneAt(L, s); return z ? riseAt(z, s, d) : 0; }
/** … and its lean (radians, + to the right). */
export function bankLean(scene, s, d = LINE) { const L = scene?.bankedTrack; if (!L?.length) return 0; const z = zoneAt(L, s); return z ? leanAt(z, s, d) : 0; }
/** How far the ridden line has moved up the bank at metre s (metres right of its usual place: minus towards a wall on the left): zone "line": { "upM": how high, "inM", "outM": over how many metres it climbs and comes down again (230, 200) }, while z.high01 (0-1, set by the world: up on the later laps, low on the first) says so. */
export function bankShift(scene, s) {
  const L = scene?.bankedTrack; if (!L?.length) return 0; const z = zoneAt(L, s), k = z?.high01; if (!k || !z.line) return 0; const e = (z.easeM ?? 150) * .55;
  return (z.high === 'right' ? 1 : -1) * z.line.upM * k * Math.min(smooth((s - z.fromM - e) / (z.line.inM ?? 230)), smooth((z.toM - e - s) / (z.line.outM ?? 200)));
}
/** Is the ordinary road left out here (the slab is what is ridden on)? It runs on a few metres under the slab's ends, so that no gap opens between the two. */
export const onBank = (scene, s) => { const z = scene?.bankedTrack?.length && zoneAt(scene.bankedTrack, s); return !!z && s > z.fromM + 11 && s < z.toM - 11; };
/** How far under the ridden line's height the land is laid: below the slab's low edge, and down to the other road where one passes under an opening (openings[].dropM, 5.2). */
export function bedDrop(scene, s) {
  const L = scene?.bankedTrack; if (!L?.length) return 0; const z = zoneAt(L, s); if (!z) return 0; let d = bankK(z, s) * (profile(z, upAlong(z, LINE)) + .16);
  for (const o of z.openings || []) d = Math.max(d, (o.dropM ?? 5.2) * (1 - smooth((Math.abs(s - o.atM) - 18) / 34))); return d;
}
