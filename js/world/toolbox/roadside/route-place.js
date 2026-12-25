// Toolbox roadside: Blender-kit models placed along a scene route by distance, and whole hero houses standing in for the
// map's own buildings along the road. [ascenso polish, 12 Dec 2026] (KM 18, owner: "Building detail is poor, needs more
// blender work")
//
//   "kits": ["models/ascenso/kit.json"],
//   "place": [ { "asset": "as_iglesia", "atM": 3357, "side": "left", "lateralM": 22, "rot": 0, "scale": 1 }, … ]
//     atM/side/lateralM: beside the road (rot: degrees, 0 = its front, +Y in Blender, facing the road), or lat/lon as
//     city/kit-place.js reads them
//   "heroFronts": { "fromM": 620, "toM": 6600, "maxOffM": 14, "maxAreaM2": 140, "share": 0.85,
//                   "assets": { "as_casa0": [5.6, 9.0], … } }     (asset → [front width, depth] m at scale 1)
//     each map building that fronts the road there (its centre within maxOffM of the road edge, its outline no bigger than
//     maxAreaM2) is taken out of the procedural kit and drawn as one of the hero houses, scaled to its outline's area,
//     turned to face the road, and set back so its front keeps clear of the sidewalk
import * as THREE from '../../../../vendor/three.js';
import { roadFrame } from './details.js';

const ROAD_HALF = 3.5;
const h01 = (a, b) => { const x = Math.sin(a * 12.9898 + b * 78.233 + 4.1414) * 43758.5453; return x - Math.floor(x); };
const polyArea = (pts) => { let a = 0; for (let i = 0; i < pts.length; i++) { const [x0, z0] = pts[i], [x1, z1] = pts[(i + 1) % pts.length]; a += x0 * z1 - x1 * z0; } return Math.abs(a / 2); };

/** The yaw (degrees) that turns a kit model's front (−Z in the world at yaw 0) toward (dx, dz). */
const faceYaw = (dx, dz) => THREE.MathUtils.radToDeg(Math.atan2(-dx, -dz));

/**
 * Pick the hero houses: returns { keep: buildings the procedural kit still draws, place: [{ asset, x, z, rot, scale }] }.
 * cfg: scene heroFronts; sidewalkM: the andén's width (the house's front keeps outside it).
 */
export function planHeroFronts(buildings, route, index, cfg, sidewalkM = 1.8) {
  if (!cfg?.assets || !buildings?.length) return { keep: buildings, place: [] };
  const names = Object.keys(cfg.assets), keep = [], place = [];
  const from = cfg.fromM ?? 0, to = cfg.toM ?? Infinity, maxOff = cfg.maxOffM ?? 14, maxA = cfg.maxAreaM2 ?? 140, share = cfg.share ?? .85;
  for (const b of buildings) {
    if (b.s < from || b.s > to || b.kind !== 'house') { keep.push(b); continue; }
    const area = polyArea(b.pts);
    if (area > maxA || area < 18) { keep.push(b); continue; }
    const { position: p, right } = roadFrame(route, index, b.s);
    const lat = (b.x - p.x) * right.x + (b.z - p.z) * right.z;
    if (Math.abs(lat) - ROAD_HALF > maxOff || h01(b.x, b.z) > share) { keep.push(b); continue; }
    const asset = names[Math.floor(h01(b.z * 1.7, b.x * .3) * names.length) % names.length], [W, D] = cfg.assets[asset];
    const scale = Math.max(.8, Math.min(1.2, Math.sqrt(area / (W * D))));
    // toward the road: the house's front at |lat| − D/2; set back so it stays ≥ 0.4 m outside the sidewalk
    const sg = Math.sign(lat) || 1, need = ROAD_HALF + sidewalkM + .4 + D * scale / 2;
    const back = Math.max(0, need - Math.abs(lat));
    const x = b.x + right.x * sg * back, z = b.z + right.z * sg * back;
    place.push({ asset, x, z, rot: faceYaw(-right.x * sg, -right.z * sg), scale, s: b.s, R: .5 * Math.hypot(W, D) * scale, from: b });
  }
  // [13 Dec] a hero house takes its neighbours' corners too: a map building it would stand inside goes (qc:clipping
  // post-in-solid), and of two heroes that would overlap the second goes, its map building back in its place
  const grid = new Map(), key = (x, z) => `${Math.floor(x / 30)},${Math.floor(z / 30)}`;
  const heroes = [];
  for (const h of place) {
    let clash = false;
    for (const o of heroes) if (Math.hypot(o.x - h.x, o.z - h.z) < (o.R + h.R) * .8) { clash = true; break; }
    if (clash) { keep.push(h.from); continue; }
    { heroes.push(h); const k = key(h.x, h.z); (grid.get(k) || grid.set(k, []).get(k)).push(h); }
  }
  const near = (b) => {
    const i = Math.floor(b.x / 30), j = Math.floor(b.z / 30);
    for (let di = -1; di <= 1; di++) for (let dj = -1; dj <= 1; dj++) for (const h of grid.get(`${i + di},${j + dj}`) || []) if (Math.hypot(h.x - b.x, h.z - b.z) < h.R * .8 + (b.r || 4) * .6) return true;
    return false;
  };
  return { keep: keep.filter((b) => !near(b)), place: heroes.map(({ from, R, ...h }) => h) };
}

/**
 * Scene "place" entries beside the road (atM, side, lateralM, rot relative to facing the road) → x, z, rot (degrees).
 * lat/lon entries with faceRoad: turned to the road, set back so their front (frontM from the origin) clears the road and
 * its sidewalk (toLocal: the scene's projection).
 */
export function placeAlongRoute(list, route, index, toLocal = null, sidewalkM = 1.8) {
  return (list || []).map((p) => {
    if (p.atM == null && p.faceRoad && toLocal) {
      const q0 = toLocal(p.lat, p.lon), hit = index.nearest(q0.x, q0.z, 200);
      if (!hit) return p;
      const { position: q, right } = roadFrame(route, index, route.dist[hit.i]);
      const lat = (q0.x - q.x) * right.x + (q0.z - q.z) * right.z, sg = Math.sign(lat) || 1;
      const back = Math.max(0, ROAD_HALF + sidewalkM + .5 + (p.frontM ?? 5) - Math.abs(lat));
      return { asset: p.asset, x: q0.x + right.x * sg * back, z: q0.z + right.z * sg * back, rot: faceYaw(-right.x * sg, -right.z * sg) + (p.rot || 0), scale: p.scale, y: p.y, clearM: p.clearM };
    }
    // [italy, 15 Dec] pinned: exactly at its lat/lon, turned by rot alone (a palace on its real square, not squared to the road)
    if (p.atM == null && p.pinned && toLocal) { const q = toLocal(p.lat, p.lon); return { asset: p.asset, x: q.x, z: q.z, rot: p.rot || 0, scale: p.scale, y: p.y, yAbs: p.yAbs, clearM: p.clearM, overRoad: p.overRoad, boxM: p.boxM, ...(p.rideM ? { rideM: p.rideM } : {}), ...(p.unlessBuilt ? { unlessBuilt: p.unlessBuilt } : {}) }; }
    if (p.atM == null) return p;
    const sg = p.side === 'left' ? -1 : 1, lat = sg * (p.lateralM ?? 12);
    // ([km18 realism, 13 Dec] past the route's end (a finish backstop a metre beyond where the ride stops): straight on along
    //  the last heading)
    const endS = (route.turnS || route.total) - .5, over = Math.max(0, p.atM - endS);
    const fr = roadFrame(route, index, Math.min(p.atM, endS), lat), right = fr.right;
    const q = over ? { x: fr.position.x + right.z * over, y: fr.position.y, z: fr.position.z - right.x * over } : fr.position;
    // facing the road: from the model toward the road's centre line (−right × side); "along": its front up the road
    const fx = p.facing === 'along' ? right.z : -right.x * sg, fz = p.facing === 'along' ? -right.x : -right.z * sg;   // (forward = (right.z, −right.x))
    // ([norway, 17 Dec] lean: the model's long side (its x) follows the road's grade — a snow wall, piece by piece without steps)
    const yaw = faceYaw(fx, fz) + (p.rot || 0); let shear;
    if (p.lean) { const a = roadFrame(route, index, Math.max(0, p.atM - 5)).position.y, b = roadFrame(route, index, Math.min(p.atM + 5, endS)).position.y; shear = (b - a) / 10 * Math.sign(Math.cos(yaw * Math.PI / 180) * right.z + Math.sin(yaw * Math.PI / 180) * right.x); }
    return { asset: p.asset, ...(shear ? { shear } : {}), x: q.x + (p.alongM ? right.z * p.alongM : 0), z: q.z + (p.alongM ? -right.x * p.alongM : 0), rot: faceYaw(fx, fz) + (p.rot || 0), scale: p.scale, y: p.y, ...(p.roadYM != null ? { yAbs: fr.position.y + p.roadYM } : p.yAbs != null ? { yAbs: p.yAbs } : {}),   /* ([route audit, 23 Dec] a height of its own was lost here: the inn on Lake Pehoé stood on the lake's bed) */   /* ([km18 open items] roadYM: at the road's height + m — a deck hung out over a slope) */ clearM: p.clearM, ...(p.unlessBuilt ? { unlessBuilt: p.unlessBuilt } : {}), ...(p.overRoad ? { overRoad: true } : {}) };
  });
}

/**
 * [13 Dec] Distance (m) from (x, z) to the road's centre line, measured to the line between samples — index.nearest
 * answers to the nearest 10 m sample, up to 2.6 m long at the road's edge (a footprint's corner between two samples
 * passed as clear while it stood in the street). Infinity past `maxR`.
 */
export function streetDist(index, x, z, maxR = 20) {
  const n = index.nearest(x, z, maxR + 6);
  if (!n) return Infinity;
  let best = n.d;
  for (const j of [n.i - 1, n.i + 1]) {
    if (j < 0 || j >= index.xs.length) continue;
    const ax = index.xs[n.i], az = index.zs[n.i], bx = index.xs[j], bz = index.zs[j];
    const vx = bx - ax, vz = bz - az, L2 = vx * vx + vz * vz || 1;
    const t = Math.max(0, Math.min(1, ((x - ax) * vx + (z - az) * vz) / L2));
    best = Math.min(best, Math.hypot(x - ax - vx * t, z - az - vz * t));
  }
  return best;
}

/** [13 Dec] Does a polygon ([[x, z], …]) reach into the carriageway (within `half` m of the centre line)? Edges sampled every metre. */
export function inStreet(index, pts, half = 3.55) {
  for (let k = 0; k < pts.length; k++) {
    const [x0, z0] = pts[k], [x1, z1] = pts[(k + 1) % pts.length], n = Math.max(1, Math.ceil(Math.hypot(x1 - x0, z1 - z0)));
    for (let i = 0; i <= n; i++) if (streetDist(index, x0 + (x1 - x0) * i / n, z0 + (z1 - z0) * i / n, half + 2) < half) return true;
  }
  return false;
}

/** [13 Dec] A placed model's footprint: its box (W × D m about its origin, front +Z before turning) turned by rot (deg). */
export function boxPts(x, z, rotDeg, W, D, scale = 1) {
  const a = rotDeg * Math.PI / 180, c = Math.cos(a), s = Math.sin(a), w = W * scale / 2, d = D * scale / 2;
  return [[-w, -d], [w, -d], [w, d], [-w, d]].map(([u, v]) => [x + u * c + v * s, z - u * s + v * c]);
}

