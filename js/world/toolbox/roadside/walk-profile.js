// Pavements for the walking people on a route without an avenue: the walks of its old streets ("oldTown") and its sidewalks ("andenes") read as one profile. [km18 treatment, 24 Dec 2026]
// life/street-people.js asks an avenue where the kerb is, how wide the walk and how high its top; a country route has none, so its people never came. This answers the same three questions
// from what the route does have, and beside plain ground it says there is no walk. It also turns "streetPeople.spots" into people who stay where they are.
//
//   const A = new WalkProfile({ config, route, index, frameAt, town, andenes })      A.profile(s) · A.road(x, z) · A.topAt(s, lat)      (as roadside/avenue.js)
//   "streetPeople": { "zones": [...], "spots": [{ "atM", "side", "lat" (m from the road's middle), "turn"? (degrees, 0 looks at the road), "clip"?: sit | chat | idle | look | phone | wave | photo, "kid"?: true, "along"?: m, "upM"?: his feet so far above the road (on a lookout's slab) }] }
import { CLIP as CLIPS } from '../life/figures/people.js';

const D = Math.PI / 180, HALF = 3.5;

export class WalkProfile {
  constructor({ config, route, index, frameAt, town = null, andenes = null }) { this.zones = config.oldTown?.stretches || []; this.route = route; this.index = index; this.frameAt = frameAt; this.town = town; this.andenes = andenes; }
  /** which old street metre s lies in */
  zone(s) { return this.zones.find((z) => s >= z.fromM && s <= z.toM) || null; }
  profile(s) {
    const z = this.zone(s); if (z) { const h = z.roadM ?? HALF, w = z.walkM ?? 3, on = (n) => !z.sides || z.sides.includes(n); return { left: h, right: h, walkL: on('left') ? w : 0, walkR: on('right') ? w : 0, beyondL: 'none', beyondR: 'none' }; }
    const A = this.andenes, k = A ? Math.floor(s / A.BIN) : -1, w = (i) => (A?.built[i][k] ? A.W : 0); return { left: HALF, right: HALF, walkL: w(0), walkR: w(1), beyondL: 'verge', beyondR: 'verge' };
  }
  /** the ridden road near a point: { s, lat } (lat + to its right), or null more than 40 m off */
  road(x, z) { const q = this.index.nearest(x, z, 40); if (!q) return null; const s = this.route.dist[q.i], f = this.frameAt(s), dx = x - f.x, dz = z - f.z; return { s: s + dx * f.fx + dz * f.fz, lat: -dx * f.fz + dz * f.fx }; }
  /** the top of the walk; where there is none, the verge that is drawn up to the road's edge (js/engine/shoulder.js), as far as it is level enough to stand on */
  topAt(s, lat) { const a = Math.abs(lat); return this.town?.topAt(s, lat) ?? this.andenes?.topAt(s, lat) ?? (a > HALF && a < 6.6 ? this.frameAt(s).y - .05 - Math.max(0, a - 3.95) * .12 : null); }
}

/** "spots" as street-people.js wants them: { x, y, z, yaw, clip, seat }        pure */
export function standing(spots, { frameAt, topAt, heightAt, CLIP = CLIPS }) {
  return (spots || []).map((q) => {
    const sd = q.side === 'left' ? -1 : 1, s = q.atM + (q.along || 0), f = frameAt(s), lat = sd * q.lat, x = f.x - f.fz * lat, z = f.z + f.fx * lat;
    return { x, z, y: q.upM != null ? f.y + q.upM : topAt?.(s, lat) ?? heightAt(x, z), yaw: Math.atan2(f.fz * sd, -f.fx * sd) + (q.turn || 0) * D, clip: CLIP[q.clip] ?? CLIP.idle, ...(q.clip === 'sit' ? { seat: 1 } : {}), ...(q.kid ? { kid: 1 } : {}) };
  });
}
