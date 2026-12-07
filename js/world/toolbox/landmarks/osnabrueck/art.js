// Osnabrück v2, work package D: the public artworks and monuments beside the route (route scene osnabrueck,
// docs/osnabrueck/AGENTS.md) — the Blender kit tools/blender/osnabrueck/art.py → models/osnabrueck/art.json, each piece
// from a photo (sources: docs/osnabrueck/REFERENCES.md, "Artworks on the route"; the list of pieces is at the top of
// art.py). Outbound metres, ~ distance off the line:
//
//   os_art_luegner 7051 (28 m)   os_art_torso 7091 (39)   os_art_gefesselte 7091 (45)   os_art_krieger 7231 (13)
//   os_art_pudel 7740 (7)        os_art_toleranz 7849 (37) os_art_rad 7878 (16)         os_art_windthorst 7888 (12)
//   os_art_november 8045 (33)    os_art_spiral 8205 (2)    os_art_steckenpferd 8395 (12) os_art_solara 8595 (23)
//   os_art_lyra 8933 (5)         os_art_drums 10351 (5)    os_art_homo 10368 (22)
//
// Each hero: { model, lat, lon, name, yawDeg?, nudgeMaxM? } (lat/lon: the OSM node). The piece faces the route (its
// nearest point) unless yawDeg (the game's yaw, degrees) says otherwise (the Kriegerdenkmal: −95°, its back to the
// Bucksturm's middle). They are small (≤ 1 k triangles each), so their full-detail
// level is drawn into the heroes' shared solid builder (S: no draw call of their own); the kit's lod1 / lod2 are there
// for the lint and any later far use. Where the app's road (wider than the Altstadt's lanes) would reach one, the piece
// moves straight off it, by at most nudgeMaxM (default 4 m), so nothing stands in the rider's 4.1 m tube: the Battle
// Drums 3.5 m; the Spiralbrunnen, whose node is 2 m from the line, ~8 m (nudgeMaxM 9) onto the open square beside.
// The Kriegerdenkmal stands on the Bucksturm's west point (OSM), facing the old Wall: the route passes the tower's
// east side, so it is seen from the west only.
import { ROAD_WIDTH } from '../../core/road-frame.js';
import { appendKit, placeAt } from '../../city/kit-loader.js';

const CLEAR = ROAD_WIDTH / 2 + .6 + .5;   // the rider's space (landscape.inRouteTube) and half a metre
const NAMES = ['os_art_luegner', 'os_art_torso', 'os_art_gefesselte', 'os_art_krieger', 'os_art_pudel', 'os_art_toleranz', 'os_art_rad',
  'os_art_windthorst', 'os_art_november', 'os_art_spiral', 'os_art_steckenpferd', 'os_art_solara', 'os_art_lyra', 'os_art_drums', 'os_art_homo'];

// ctx: { city, L, S, out, local, … } (js/world/toolbox/city/heroes.js)
export function artModels(ctx) {
  const { city, L, S, out } = ctx;
  const index = city.index;
  const stats = (out.osArt ||= { tris: 0, pieces: {} });
  const zones = (out.zones ||= []);

  /** The kit's foot outline (its far level's points below 4.3 m), as local [x, y, z]. */
  function footprint(g) {
    const P = g.attributes.position, pts = [], seen = new Set();
    for (let i = 0; i < P.count; i++) {
      const x = P.getX(i), y = P.getY(i), z = P.getZ(i), k = `${Math.round(x * 4)},${Math.round(z * 4)}`;
      if (y < 4.3 && !seen.has(k)) { seen.add(k); pts.push([x, y, z]); }
    }
    return pts;
  }

  function place(name, p, h) {
    const g = city.kits?.get(name), far = city.kits?.get(`${name}-lod2`) || g;
    if (!g) { stats.pieces[name] = 'kit missing'; return; }
    // which way it faces
    let yaw = 0;
    if (Number.isFinite(h.yawDeg)) yaw = h.yawDeg * Math.PI / 180;
    else { const r = L.routeDist(p.x, p.z); if (r) { const t = r.i; yaw = Math.atan2(index.xs[t] - p.x, index.zs[t] - p.z); } }
    const c = Math.cos(yaw), s = Math.sin(yaw);
    const foot = footprint(far).map(([x, y, z]) => [x * c + z * s, y, -x * s + z * c]);
    // straight off the road where it reaches the rider's space
    let dx = 0, dz = 0, ok = true;
    const maxM = h.nudgeMaxM ?? 4;
    for (let it = 0; it < 10; it++) {
      let worst = null;
      for (const [x, , z] of foot) {
        const wx = p.x + dx + x, wz = p.z + dz + z, r = L.routeDist(wx, wz);
        if (!r || r.d >= CLEAR) continue;
        if (!worst || CLEAR - r.d > worst.def) {
          const ax = index.xs[r.i], az = index.zs[r.i], sx = index.xs[r.i + 1] - ax, sz = index.zs[r.i + 1] - az, l2 = sx * sx + sz * sz || 1;
          const t = Math.max(0, Math.min(1, ((wx - ax) * sx + (wz - az) * sz) / l2));
          let ux = wx - (ax + sx * t), uz = wz - (az + sz * t), ul = Math.hypot(ux, uz);
          if (ul < 1e-3) { ux = -sz; uz = sx; ul = Math.hypot(ux, uz) || 1; }
          worst = { def: CLEAR - r.d, ux: ux / ul, uz: uz / ul };
        }
      }
      if (!worst) break;
      dx += worst.ux * (worst.def + .05); dz += worst.uz * (worst.def + .05);
      if (Math.hypot(dx, dz) > maxM || it === 9) ok = false;
      if (Math.hypot(dx, dz) > maxM) break;
    }
    if (!ok) { stats.pieces[name] = 'no room beside the road'; return; }
    const px = p.x + dx, pz = p.z + dz;
    // the ground: the lowest under its foot, never more than 0.25 m under its middle's (the bases run 0.3 m down)
    const g0 = L.heightAt(px, pz);
    let gy = g0;
    for (const [x, y, z] of foot) if (y < .05) gy = Math.min(gy, L.heightAt(px + x, pz + z));
    gy = Math.max(gy, g0 - .25);
    const before = S.i.length;
    appendKit(S, g, placeAt(px, gy, pz, yaw));
    let rad = 0; for (const [x, , z] of foot) rad = Math.max(rad, Math.hypot(x, z));
    zones.push({ c: { x: px, z: pz }, r: rad + .8 });   // the city's trees keep off
    const tris = (S.i.length - before) / 3;
    stats.tris += tris;
    stats.pieces[name] = { x: +px.toFixed(1), z: +pz.toFixed(1), y: +gy.toFixed(2), nudge: +Math.hypot(dx, dz).toFixed(2), tris };
  }

  const models = {};
  for (const name of NAMES) models[name] = (p, h) => place(name, p, h);
  return models;
}
