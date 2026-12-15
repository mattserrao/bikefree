// [1.4.0] The velodrome (owner: "FTP course: figure 8 with banked tracks. Stadium?" — an indoor velodrome-style arena; a
// lap of about 1 km; "Bridge over, however, this should be “flat” in game with no grade. The floors should be wooden
// and the ramp down and up should be gradual"; for the FTP test and workouts, free laps, its own achievements and kit).
//
// The track: two banked bends (one turning right, one left) joined by two straights that cross in the middle, one
// over the other on a bridge. Everything here is in the arena's own metres (x east, z south, y up), pure — the world
// (js/world/velodrome-world.js) draws it and the ride rides it as a flat loop (makeVelodromeRoute: every point at one
// height, so the grade is 0 all the way round; the bridge's rise is the drawing's only).
//
//   trackAt(s, out?) → { x, z, y, hx, hz, bank, turn }   the centre line at s metres (wrapped): y the deck's height (the
//                       bridge), (hx, hz) the heading, bank the bend's banking (rad, ≥ 0), turn +1 right / −1 left / 0
//   surfaceAt(s, d, out?) → { x, y, z }   the track's surface d metres right of the centre line (the banking raises
//                       the outside of each bend; its inside edge stays on the floor)
//   makeVelodromeRoute()  the ride's route (a closed lap loop, flat)
//   velodromeOutline(stepM)  [[lat, lon]…] (the menu's card)

export const TRACK = {
  R: 60,               // the bends' radius (m)
  thetaDeg: 25,        // half the crossing's angle (the straights leave the middle at ±25°)
  width: 7,            // the track's width (m)
  bridgeH: 5.5,        // the bridge's deck over the lower straight (m)
  rampM: 200,          // the bridge's rise: a cosine over ±200 m of the crossing (the steepest ~4 %, and drawn only)
  bankDeg: 30,         // the bends' banking
  bankBlendM: 26,      // the banking eased in and out over ±26 m of each bend's ends
  anchor: [46.2, 6.15],   // where the lap sits on the map (a made-up spot: the menu's outline and the minimap only)
};

const th = (TRACK.thetaDeg * Math.PI) / 180;
const C = TRACK.R / Math.sin(th);                  // each bend's centre, ±C on x
const L = Math.sqrt(C * C - TRACK.R * TRACK.R);    // a half straight: the middle to a bend
const ARC = TRACK.R * (Math.PI + 2 * th);          // a bend's length
// the lap: A out (middle → right bend), the right bend, B (the bridge: right bend → middle → left bend), the left bend, A in
const S1 = L, S2 = S1 + ARC, S3 = S2 + 2 * L, S4 = S3 + ARC, LAP = S4 + L;
export const LAP_M = LAP;
/** Where the bridge's deck is highest (the middle of straight B) and the start/finish line (on straight A). */
export const BRIDGE_S = S2 + L;
export const FINISH_S = L * 0.5;

const smooth = (e) => { const t = Math.max(0, Math.min(1, e)); return t * t * (3 - 2 * t); };
const wrap = (s) => ((s % LAP) + LAP) % LAP;

/** The bridge's height at s (0 away from it). */
export function bridgeAt(s) {
  let u = wrap(s) - BRIDGE_S;
  if (u > LAP / 2) u -= LAP; else if (u < -LAP / 2) u += LAP;
  return Math.abs(u) >= TRACK.rampM ? 0 : TRACK.bridgeH * (1 + Math.cos((Math.PI * u) / TRACK.rampM)) / 2;
}

/** The bends' banking at s: { bank (rad, ≥ 0), turn (+1 right, −1 left) } — eased over each bend's ends. */
export function bankAt(s) {
  s = wrap(s);
  const B = (TRACK.bankDeg * Math.PI) / 180, k = TRACK.bankBlendM;
  // the distance into the nearest bend (negative outside it) and which way that bend turns
  const right = s < S1 ? s - S1 : s < S2 ? Math.min(s - S1, S2 - s) : s < S2 + L ? S2 - s : -Infinity;
  const left = s >= S4 ? S4 - s : s >= S3 ? Math.min(s - S3, S4 - s) : s >= S2 + L ? s - S3 : -Infinity;
  const [e, turn] = right >= left ? [right, 1] : [left, -1];
  return { bank: B * smooth((e + k) / (2 * k)), turn };
}

/** The centre line at s. */
export function trackAt(s, out = {}) {
  s = wrap(s);
  const c = Math.cos(th), sn = Math.sin(th);
  let x, z, hx, hz;
  if (s < S1) { x = s * c; z = -s * sn; hx = c; hz = -sn; }                               // A out: up and to the right (north = −z)
  else if (s < S2) {                                                                   // the right bend: clockwise seen from above
    const a0 = Math.atan2(-L * sn, L * c - C), a = a0 + (s - S1) / TRACK.R;               // (z south: clockwise on the map is + angle here)
    x = C + TRACK.R * Math.cos(a); z = TRACK.R * Math.sin(a); hx = -Math.sin(a); hz = Math.cos(a);
  } else if (s < S3) { const u = s - S2; x = L * c - u * c; z = L * sn - u * sn; hx = -c; hz = -sn; }   // B: through the middle, over the bridge
  else if (s < S4) {                                                                   // the left bend: the other way round
    const a0 = Math.atan2(-L * sn, -L * c + C), a = a0 - (s - S3) / TRACK.R;
    x = -C + TRACK.R * Math.cos(a); z = TRACK.R * Math.sin(a); hx = Math.sin(a); hz = -Math.cos(a);
  } else { const u = s - S4; x = -L * c + u * c; z = L * sn - u * sn; hx = c; hz = -sn; }   // A in: back to the middle
  const b = bankAt(s);
  out.x = x; out.z = z; out.y = bridgeAt(s); out.hx = hx; out.hz = hz; out.bank = b.bank; out.turn = b.turn;
  return out;
}

const _t = {};
/** The surface d metres right of the centre line (right: the heading turned clockwise, seen from above). */
export function surfaceAt(s, d, out = {}) {
  const t = trackAt(s, _t), W = TRACK.width / 2;
  const rx = -t.hz, rz = t.hx;   // (right of the heading: x east, z south — (hx, hz) turned a quarter clockwise on the map)
  // the inside edge on the floor (the bend's inside is its right on a right turn); the outside raised by the banking
  const inside = t.turn >= 0 ? W : -W, across = (inside - d) * t.turn || 0;   // (metres up the slope from the inside edge)
  const lift = Math.abs(across) * Math.sin(t.bank), flat = (d - inside) * Math.cos(t.bank) + inside;
  out.x = t.x + rx * flat; out.z = t.z + rz * flat; out.y = t.y + lift;
  return out;
}

/** [[lat, lon]…] every stepM metres round the lap. */
export function velodromeOutline(stepM = 4) {
  const [lat0, lon0] = TRACK.anchor, k = Math.cos((lat0 * Math.PI) / 180), out = [];
  const n = Math.ceil(LAP / stepM);
  for (let i = 0; i <= n; i++) { const t = trackAt(Math.min(LAP, i * stepM) % LAP); out.push([lat0 - t.z / 111320, lon0 + t.x / (111320 * k)]); }
  return out;
}

/** The ride's route: a flat lap loop (grade 0 all the way round — the bridge is the drawing's). */
export async function makeVelodromeRoute({ id = 'velodrome', name = 'Velodrome' } = {}) {
  const { buildRoute } = await import('../gpx.js');
  const pts = velodromeOutline(2).map(([lat, lon]) => ({ lat, lon, ele: 400 }));
  const route = buildRoute({ name, points: pts });
  Object.assign(route, { id, park: VELODROME_PARK, velodrome: true, lapLoop: true, stops: [], scene: null, sceneUrl: null,
    note: 'An indoor arena: a 1 km wooden figure 8, banked in both bends, one straight over the other on a bridge — and flat to ride all the way round.' });
  route.trackScale = LAP / route.total;   // (the world's metres per route metre: the map's lap and the track's agree to a few cm)
  return route;
}
export const VELODROME_PARK = 'Indoor arena · 1 km wooden figure 8';
