// Toolbox core: the local metre frame and the route's spatial index. Pure functions (tested in Node).
// [review 27 Nov] Moved from js/world/geo.js (which re-exports them) so the toolbox imports nothing from the app's world.
import { turnOptions, smoothTurns } from './road-align.js';   // [smooth-turns]
import { ghostMask } from './ghost.js';

export const EARTH_R = 6378137;
const DEG = Math.PI / 180;

/**
 * Local frame centred on (lat0, lon0): x = metres east, z = metres south (three.js: −z is north),
 * y = elevation in metres. Equirectangular around the centre — accurate to well under 1%
 * across a national park, and terrain and road use the same mapping so they line up exactly.
 */
export function makeProjection(lat0, lon0) {
  const k = EARTH_R * DEG;
  const kx = k * Math.cos(lat0 * DEG);
  return {
    lat0, lon0,
    toLocal: (lat, lon) => ({ x: (lon - lon0) * kx, z: -(lat - lat0) * k }),
    toLatLon: (x, z) => ({ lat: lat0 - z / k, lon: lon0 + x / kx }),
  };
}

/**
 * Spatial index of route points in the local frame, for "how far is this spot from the road"
 * queries (road carving, tree placement).
 */
// [route-perf] the grid's cell key as one number (was a `${x},${z}` string: building and hashing that string for every
// cell of every query was ~40 % of a route scene's CPU while riding). Exact for |cell index| < 2^20 (42,000 km at 40 m).
const cellKey = (i, j) => (i + 1048576) * 2097152 + (j + 1048576);

export function makeRouteIndex(route, proj, cell = 40) {
  const n = route.dist.length;
  const xs = new Float64Array(n), zs = new Float64Array(n);
  const grid = new Map();
  const ghost = ghostMask(route);   // a network tour's repeated stretches: never "the nearest route point" (core/ghost.js)
  for (let i = 0; i < n; i++) { const p = proj.toLocal(route.lat[i], route.lon[i]); xs[i] = p.x; zs[i] = p.z; }
  // [smooth-turns] a scene with roadAlign.turns eases its too-tight turns (core/road-align.js); others unchanged
  const turns = turnOptions(route);
  const smoothed = turns ? smoothTurns(route, xs, zs, turns) : null;
  // [osnabrueck] a lollipop lap (catalog "retrace", js/routes.js) rides its stick back on its own 10 m samples, out of
  // phase with the outbound ones, and every outbound mirror of an index (2·end − i) is a plain there-and-back's: the
  // way back is never "the nearest route point" (the stick's outbound samples answer for it, as for a ghost)
  const back = route.retrace ? (route.turnIdx || n) : Infinity;
  for (let i = 0; i < n; i++) {
    if (ghost?.[i] || i > back) continue;
    const p = { x: xs[i], z: zs[i] };
    const key = cellKey(Math.floor(p.x / cell), Math.floor(p.z / cell));
    let arr = grid.get(key);
    if (!arr) grid.set(key, (arr = []));
    arr.push(i);
  }
  /** Nearest route point within `maxR` metres: {d, i, ele} or null. */
  function nearest(x, z, maxR = cell) {
    const r = Math.ceil(maxR / cell);
    const cx = Math.floor(x / cell), cz = Math.floor(z / cell);
    let best = null, bd = maxR * maxR;
    for (let dx = -r; dx <= r; dx++) {
      const ox = Math.max(0, (cx + dx) * cell - x, x - (cx + dx + 1) * cell), ox2 = ox * ox;
      if (ox2 > bd) continue;   // (a cell wholly farther than the best so far: nothing in it can win)
      for (let dz = -r; dz <= r; dz++) {
        const oz = Math.max(0, (cz + dz) * cell - z, z - (cz + dz + 1) * cell);
        if (ox2 + oz * oz > bd) continue;
        const arr = grid.get(cellKey(cx + dx, cz + dz));
        if (!arr) continue;
        for (let k = 0; k < arr.length; k++) {
          const i = arr[k];
          const ddx = xs[i] - x, ddz = zs[i] - z;
          const d2 = ddx * ddx + ddz * ddz;
          if (d2 < bd) { bd = d2; best = i; }
        }
      }
    }
    return best == null ? null : { d: Math.sqrt(bd), i: best, ele: route.ele[best] };
  }
  // [osnabrueck] a lollipop lap's closing piece is shorter than 10 m (the lap isn't a whole number of samples): the
  // curve through it is drawn straight (core/road-align.js curveXZ), not bowed out by its 10 m neighbours
  const out = smoothed ? { xs, zs, nearest, cell, turns: smoothed } : { xs, zs, nearest, cell };
  if (route.retrace) out.straightEnd = true;
  if (route.scene?.roadAlign?.loop && n > 8 && Math.hypot(xs[0] - xs[n - 1], zs[0] - zs[n - 1]) < .5) out.loop = route.dist;   // (core/road-align.js loopAt)
  return out;
}

/** How far (x, z) lies from the road itself, up to `within` metres: { d, i, m (how far along), side (+1 right) } or null. nearest() measures to the route's own
 *  points, 10 m or more apart: between two of them a thing 2 m from the middle read as 5 m away, and trees and poles stood in the lane. [route audit, 23 Dec 2026] */
export function roadNear(index, x, z, within) {
  const { xs, zs } = index, h = index.nearest(x, z, within + 12); if (!h) return null;
  let best = null;
  for (let j = Math.max(0, h.i - 2); j < Math.min(xs.length - 1, h.i + 2); j++) {
    const bx = xs[j + 1] - xs[j], bz = zs[j + 1] - zs[j], L = bx * bx + bz * bz, t = L ? Math.max(0, Math.min(1, ((x - xs[j]) * bx + (z - zs[j]) * bz) / L)) : 0, ex = x - xs[j] - bx * t, ez = z - zs[j] - bz * t, d = Math.hypot(ex, ez);
    if (!best || d < best.d) best = { d, i: j, t, side: Math.sign(bx * ez - bz * ex) || 1 };
  }
  return best && best.d < within ? best : null;
}
