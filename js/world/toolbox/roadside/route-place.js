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
    place.push({ asset, x, z, rot: faceYaw(-right.x * sg, -right.z * sg), scale, s: b.s });
  }
  return { keep, place };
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
    if (p.atM == null) return p;
    const sg = p.side === 'left' ? -1 : 1, lat = sg * (p.lateralM ?? 12);
    const { position: q, right } = roadFrame(route, index, p.atM, lat);
    // facing the road: from the model toward the road's centre line (−right × side); "along": its front up the road
    const fx = p.facing === 'along' ? right.z : -right.x * sg, fz = p.facing === 'along' ? -right.x : -right.z * sg;   // (forward = (right.z, −right.x))
    return { asset: p.asset, x: q.x + (p.alongM ? right.z * p.alongM : 0), z: q.z + (p.alongM ? -right.x * p.alongM : 0), rot: faceYaw(fx, fz) + (p.rot || 0), scale: p.scale, y: p.y, clearM: p.clearM };
  });
}
