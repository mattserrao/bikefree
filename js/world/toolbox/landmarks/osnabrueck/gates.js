// Osnabrück · gates (docs/osnabrueck/AGENTS.md, work package B): the town's gates, walls and towers, the Schloss and
// St. Katharinen — Blender kits (tools/blender/osnabrueck/gates.py → models/osnabrueck/gates.json, built from their
// OpenStreetMap footprints and published dimensions; the sources are listed at the top of gates.py), placed here:
//
//   os_gates_hegertor    Heger Tor / Waterloo-Tor (1817): the classicist arch in the wall on the Heger-Tor-Wall, Ionic
//                        coupled columns and the gilt Waterloo inscription on its outward face; the ride turns past its
//                        town side from the Bocksmauer into Heger Straße (outbound ~7370 m)
//   os_gates_bucksturm   Bucksturm (13th c.): the half-round tower in the Bocksmauer, rendered rubble, red conical roof (~7225 m)
//   os_gates_hohemauer   Hohe Mauer: the 13th-century stretch of the town wall west of the Natruper-Tor-Wall (~6920 m)
//   os_gates_schloss     Schloss Osnabrück (1667–73, now the university): corps de logis, side wings, the north range with
//                        the Schlosstor round the cour d'honneur, the garden terrace (~8550–9200 m: the lap loops round it)
//   os_gates_fountain    the fountain in the Schlossgarten before the garden front
//   os_gates_parterre    the box-edged lawn parterres either side of it (the lap passes the east one: pieces it reaches go)
//   os_gates_katharinen  St. Katharinen: the late-Gothic hall church and the city's tallest tower, 103 m (~8420 m)
//
// Each hero: { model, lat, lon, name?, drape?, nudgeMaxM?, pieceTris?, dy?, yawDeg? } in the scene's "heroes" (lat/lon: the kit's origin). Its three LODs are one THREE.LOD (one draw
// call at a time) in the city's solid material. The ground under it is read at run time (the lowest point under its
// foot: the kits stand on a 1.2 m plinth below their foot); where the app's road (wider than the Altstadt's lanes)
// would reach into a model, the model is moved straight off the road, by at most nudgeMaxM (default 4 m); the map's
// own footprints it replaces are hidden (any building with its middle, or 40 % of its corners, under the model).
import * as THREE from '../../../../../vendor/three.js';
import { MeshBuilder } from '../../core/mesh-builder.js';
import { ROAD_WIDTH } from '../../core/road-frame.js';
import { appendKit, placeAt } from '../../city/kit-loader.js';
import { QC_HOOK, centroid } from '../../city/hero-geom.js';

const CLEAR = ROAD_WIDTH / 2 + .6 + .5;   // the rider's space (landscape.inRouteTube) and half a metre
const LODS = { os_gates_katharinen: [300, 900], os_gates_schloss: [260, 800], default: [180, 520] };
// [osn-j perf] Past FAR_M nothing of a gate, wall, the Schloss or its garden is seen over the town's roofs and trees
// (each hero was its own draw call from 2–3 km): its LOD gives way to nothing. St. Katharinen's 103 m tower stands over
// the town's skyline from the Westerberg and the east, so it keeps its far level.
export const FAR_M = 1400;
const SKYLINE = new Set(['os_gates_katharinen']);

// ctx: { city, L, W, S, N, glows, beacons, out, claim, clearUnder, ground, groundMax, wall, local } (js/world/toolbox/city/heroes.js)
export function gatesModels(ctx) {
  const { city, L, out } = ctx;
  const kit = (n) => city.kits?.get(n) || null;
  const index = city.index;
  const stats = (out.gates ||= {});

  /** The kit's low points (walls and foot), as local [x, y, z] samples ~1 m apart along its triangles' edges. */
  function lowSamples(g, top = 5) {
    const P = g.attributes.position, pts = [], seen = new Set();
    const add = (x, y, z) => { const k = `${Math.round(x)},${Math.round(z)},${Math.round(y)}`; if (!seen.has(k)) { seen.add(k); pts.push([x, y, z]); } };
    for (let i = 0; i + 2 < P.count; i += 3) {
      for (let e = 0; e < 3; e++) {
        const a = i + e, b = i + (e + 1) % 3;
        const ax = P.getX(a), ay = P.getY(a), az = P.getZ(a), bx = P.getX(b), by = P.getY(b), bz = P.getZ(b);
        if (Math.min(ay, by) > top) continue;
        const n = Math.max(1, Math.ceil(Math.hypot(bx - ax, bz - az)));
        for (let k = 0; k <= n; k++) { const t = k / n, y = ay + (by - ay) * t; if (y <= top) add(ax + (bx - ax) * t, y, az + (bz - az) * t); }
      }
    }
    return pts;
  }

  /** Where the model's low parts come nearer the route than CLEAR: the shift that clears them (≤ maxM), or null. */
  function nudge(samples, p, gy, maxM) {
    let dx = 0, dz = 0;
    for (let it = 0; it < 8; it++) {
      let worst = null;
      for (const [x, y, z] of samples) {
        const wx = p.x + dx + x, wz = p.z + dz + z;
        const r = L.routeDist(wx, wz);
        if (!r || r.d >= CLEAR || gy + y > r.y + 4.3) continue;
        if (!worst || CLEAR - r.d > worst.def) {
          const i = r.i, ax = index.xs[i], az = index.zs[i], sx = index.xs[i + 1] - ax, sz = index.zs[i + 1] - az, l2 = sx * sx + sz * sz || 1;
          const t = Math.max(0, Math.min(1, ((wx - ax) * sx + (wz - az) * sz) / l2));
          let ux = wx - (ax + sx * t), uz = wz - (az + sz * t), ul = Math.hypot(ux, uz);
          if (ul < 1e-3) { ux = -sz; uz = sx; ul = Math.hypot(ux, uz) || 1; }
          worst = { def: CLEAR - r.d, ux: ux / ul, uz: uz / ul };
        }
      }
      if (!worst) return { dx, dz, ok: true };
      dx += worst.ux * (worst.def + .05); dz += worst.uz * (worst.def + .05);
      if (Math.hypot(dx, dz) > maxM) return { dx: 0, dz: 0, ok: false };
    }
    return { dx, dz, ok: false };
  }

  /** The cells (1 m) the model covers seen from above — its triangles rasterised — for hiding the map's footprints. */
  function mask(g, x0, z0) {
    const P = g.attributes.position, cells = new Set();
    for (let i = 0; i + 2 < P.count; i += 3) {
      const ax = P.getX(i) + x0, az = P.getZ(i) + z0, bx = P.getX(i + 1) + x0, bz = P.getZ(i + 1) + z0, cx = P.getX(i + 2) + x0, cz = P.getZ(i + 2) + z0;
      const d = (bx - ax) * (cz - az) - (cx - ax) * (bz - az);
      if (Math.abs(d) < 1e-6) { for (const [x, z] of [[ax, az], [bx, bz], [cx, cz]]) cells.add(`${Math.floor(x)},${Math.floor(z)}`); continue; }
      for (let gx = Math.floor(Math.min(ax, bx, cx)); gx <= Math.max(ax, bx, cx); gx++) {
        for (let gz = Math.floor(Math.min(az, bz, cz)); gz <= Math.max(az, bz, cz); gz++) {
          const px = gx + .5, pz = gz + .5;
          const u = ((bx - px) * (cz - pz) - (cx - px) * (bz - pz)) / d, v = ((cx - px) * (az - pz) - (ax - px) * (cz - pz)) / d;
          if (u >= -.02 && v >= -.02 && u + v <= 1.04) cells.add(`${gx},${gz}`);
        }
      }
    }
    return cells;
  }

  function place(name, p, h) {
    const g = [kit(name), kit(`${name}-lod1`), kit(`${name}-lod2`)];
    if (!g[0]) { stats[name] = 'kit missing'; return; }
    for (const k of [1, 2]) g[k] ||= g[k - 1];
    const low = lowSamples(g[1]);
    // the ground: the lowest under the model's foot, but never more than 0.9 m below its origin's (the plinth is 1.2 m);
    // a long wall ("drape": true) follows the ground instead, each point of it lifted by the ground under it
    const g0 = L.heightAt(p.x, p.z);
    let gy = Infinity;
    for (const [x, y, z] of low) if (y < .5) gy = Math.min(gy, L.heightAt(p.x + x, p.z + z));
    gy = h.drape || !Number.isFinite(gy) ? g0 : Math.max(gy, g0 - .9);
    gy += h.dy ?? 0;
    const nd = nudge(low, p, gy, h.nudgeMaxM ?? 4);
    const px = p.x + nd.dx, pz = p.z + nd.dz;
    // the map's footprints under it give way
    const cells = mask(g[1], px, pz), inM = (x, z) => cells.has(`${Math.floor(x)},${Math.floor(z)}`);
    g[1].computeBoundingBox();
    const bb = g[1].boundingBox, X0 = px + bb.min.x, X1 = px + bb.max.x, Z0 = pz + bb.min.z, Z1 = pz + bb.max.z;
    let hidden = 0;
    for (const b of city.buildings) {
      if (b.hero || b.bb[1] < X0 || b.bb[0] > X1 || b.bb[3] < Z0 || b.bb[2] > Z1) continue;
      const c = centroid(b.ring), n = b.ring.filter((q) => inM(q.x, q.z)).length;
      if (inM(c.x, c.z) || n >= b.ring.length * .4) { b.hero = true; hidden++; }
    }
    // the city's trees keep off it: a circle per 8 m block it covers
    const blocks = new Set();
    for (const k of cells) { const [x, z] = k.split(',').map(Number); blocks.add(`${Math.floor(x / 8)},${Math.floor(z / 8)}`); }
    for (const k of blocks) { const [bx, bz] = k.split(',').map(Number); (out.zones ||= []).push({ c: { x: bx * 8 + 4, z: bz * 8 + 4 }, r: 6 }); }
    // the three levels, one LOD (the rider's space kept clear: any triangle still in it is dropped)
    const M = placeAt(px, gy, pz, (h.yawDeg || 0) * Math.PI / 180);
    const lod = new THREE.LOD(); lod.name = h.name || name; lod.position.set(px, gy, pz);
    const dist = LODS[name] || LODS.default;
    let tris = 0, dropped = 0;
    const rec = QC_HOOK.rec;
    g.forEach((geo, k) => {
      if (k) QC_HOOK.rec = null;   // (the QC's floating check reads the full model once)
      const B = city.kitBuilder();
      appendKit(B, geo, M);
      QC_HOOK.rec = rec;
      if (h.drape) for (let i = 0; i < B.p.length; i += 3) B.p[i + 1] += L.heightAt(B.p[i], B.p[i + 2]) - gy;
      // (pieceTris: a kit made of equal small pieces — the parterre's hedge lengths — loses a piece the road reaches whole)
      if (h.pieceTris) for (let t = 0; t < B.i.length; t += h.pieceTris * 3) B.members.push([t, Math.min(B.i.length, t + h.pieceTris * 3)]);
      const dk = B.keepOutOf(L.inRouteTube, { whole: !!h.pieceTris }); if (!k) dropped = dk;
      if (!B.count) return;
      const geom = city.own(B.geometry());
      geom.translate(-px, -gy, -pz); geom.computeBoundingSphere();
      const m = new THREE.Mesh(geom, city.kitMaterial);
      m.name = `${lod.name}${k ? ` (LOD ${k})` : ''}`;
      m.castShadow = k < 2; m.receiveShadow = true;
      lod.addLevel(m, k ? dist[k - 1] : 0);
      if (!k) tris = geom.index ? geom.index.count / 3 : geom.attributes.position.count / 3;
    });
    if (!SKYLINE.has(name) && lod.levels.length) { const none = new THREE.Object3D(); none.name = `${lod.name} (beyond ${FAR_M} m)`; lod.addLevel(none, Math.max(FAR_M, dist[1] + 100)); }   // [osn-j perf]
    city.group.add(lod);
    stats[name] = { x: +px.toFixed(1), z: +pz.toFixed(1), y: +gy.toFixed(2), nudge: +Math.hypot(nd.dx, nd.dz).toFixed(2), clear: nd.ok, hidden, tris, dropped };
  }

  const models = {};
  for (const name of ['os_gates_hegertor', 'os_gates_bucksturm', 'os_gates_hohemauer', 'os_gates_schloss', 'os_gates_fountain', 'os_gates_parterre', 'os_gates_katharinen']) {
    models[name] = (p, h) => place(name, p, h);
  }
  return models;
}
