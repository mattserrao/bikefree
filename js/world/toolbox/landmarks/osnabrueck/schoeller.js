// Osnabrück · schoeller (docs/osnabrueck/AGENTS.md, work package F): the Felix Schoeller works at Burg Gretesch and the
// Gretescher Steine, modelled in Blender (tools/blender/osnabrueck/schoeller.py → models/osnabrueck/schoeller.json, the
// scene's "kits"; anchors and outlines in schoeller-plans.js):
//   os_schoeller_works   the mill (the white high-bay store, the paper-machine halls, the long finishing hall, the older
//                        white blocks along Burg Gretesch, the grey stone range and hedge by the tower, the boiler house
//                        and its flue stack, the silos, the wagons and the works locomotive on the yard's spur), the brick chimney, the windmill
//                        tower (the tower in the company's arms), the offices at Burg Gretesch 1 (the curved wing, the
//                        tower block, the straight wing), the gate (gatehouse, barriers, planter, sign panel), the works
//                        fire station and the Schoeller lawn (its lane, paths, gravel circles, box balls and trees)
//   os_schoeller_steine  the Gretescher Steine (Sprockhoff 920): the passage grave, south-west to north-east
//
// Sources (the kit script lists them in full; docs/osnabrueck/REFERENCES.md "Felix Schoeller and the east loop"):
// OpenStreetMap (© OpenStreetMap contributors, ODbL: ways 37418331, 131922721, 131922726, 131922725, 131922720, 131923370,
// 184212364, 802399052, 131922722-724, 309936990; nodes 3152695261, 1912121710, 56979170); felix-schoeller.com (the
// "Verwaltung" photo, the Minister President's 2024 visit photos); Wikimedia Commons ("Felix Schoeller Osnabrück
// aerial.jpg", "20180717 Gretescher Steine 1-9"); Esri World Imagery; de.wikipedia "Darum-Gretesch-Lüstringen",
// "Gretescher Steine".
//
// Each LOD group is one THREE.LOD (its levels each merged into one mesh: one draw call), switching at LOD_M; nothing past
// FAR_M (gates.js). Each piece stands on the lowest ground under its own outline; its walls run 1.15 m below it. The kit's
// triangles are kept out of the rider's tube. ctx: { city, L, out, clearUnder, ground, groundMax, local } (heroes.js)
import * as THREE from '../../../../../vendor/three.js';
import { MeshBuilder } from '../../core/mesh-builder.js';
import { appendKit, placeAt } from '../../city/kit-loader.js';
import { SCHOELLER, SCHOELLER_TREES, SCHOELLER_STEAM } from './schoeller-plans.js';
import { CHIMNEYS } from '../../structures/houses/house-engine.js';   // [osn-v4] the steam outlets join the chimneys (atmosphere.js)
import { FAR_M } from './gates.js';

const LOD_M = [0, 260, 700];
const LABELS = { mill: 'Felix Schoeller: the mill', tower: 'Felix Schoeller: the chimney and the mill tower', offices: 'Felix Schoeller: the offices',
  gate: 'Felix Schoeller: the gate and the fire station', lawn: 'Felix Schoeller: the lawn', steine: 'Gretescher Steine' };

export function schoellerModels(ctx) {
  const { city, L, out } = ctx;
  const kit = (n) => city.kits?.get?.(n) || null;
  const zones = (out.zones ||= []);
  const stats = (out.schoeller ||= { models: [], tris: [0, 0, 0], ground: {} });
  const outline = (pl, p) => pl.map(([e, n]) => ({ x: p.x + e, z: p.z - n }));

  /** Hide the city's own footprints under a piece's outlines and keep trees and lamp posts off them. */
  const replace = (name, p) => {
    for (const ring of [SCHOELLER[name].plan, ...SCHOELLER[name].extra]) {
      if (!ring.length) continue;
      const r = outline(ring, p);
      let cx = 0, cz = 0; for (const q of r) { cx += q.x; cz += q.z; } cx /= r.length; cz /= r.length;
      ctx.clearUnder(r.map((q) => ({ x: cx + (q.x - cx) * 1.02, z: cz + (q.z - cz) * 1.02 })));
      let rr = 0; for (const q of r) rr = Math.max(rr, Math.hypot(q.x - cx, q.z - cz));
      zones.push({ c: { x: cx, z: cz }, r: rr, P: r });   // (its outline, not a circle: the curved wing's circle took the lawn)
      (out.plans ||= []).push(r);
    }
  };
  /** The lowest ground under a piece's outline (its anchor alone for the lawn and the stones). */
  const footY = (name, p) => {
    const ring = SCHOELLER[name].plan.length ? outline(SCHOELLER[name].plan, p) : [];
    const g = ctx.ground([...ring, p]), top = ctx.groundMax([...ring, p]);
    stats.ground[name] = [+g.toFixed(2), +(top - g).toFixed(2)];
    return g;
  };

  /** One THREE.LOD for a group of kit pieces [[name, x, y, z, yaw], …]: each level merged into one mesh. */
  const build = (label, pieces) => {
    const c = pieces.reduce((a, q) => ({ x: a.x + q[1] / pieces.length, y: a.y + q[2] / pieces.length, z: a.z + q[3] / pieces.length }), { x: 0, y: 0, z: 0 });
    const lod = new THREE.LOD(); lod.name = label; lod.position.set(c.x, c.y, c.z);
    for (let k = 0; k < 3; k++) {
      const B = city.kitBuilder();
      for (const [name, x, y, z, yaw] of pieces) appendKit(B, kit(k ? `${name}-lod${k}` : name), placeAt(x, y, z, yaw || 0));
      if (!B.count) continue;
      B.keepOutOf(L.inRouteTube);   // (triangle by triangle: a whole piece is a whole block of the works)
      const g = city.own(B.geometry()); g.translate(-c.x, -c.y, -c.z); g.computeBoundingSphere();
      const m = new THREE.Mesh(g, city.kitMaterial);
      m.castShadow = m.receiveShadow = true; m.name = `${label} (lod${k})`;
      lod.addLevel(m, LOD_M[k]);
      stats.tris[k] += g.index ? g.index.count / 3 : g.attributes.position.count / 3;
    }
    if (!lod.levels.length) return null;
    const none = new THREE.Object3D(); none.name = `${label} (beyond ${FAR_M} m)`; lod.addLevel(none, FAR_M);
    lod.updateMatrixWorld(true);
    city.group.add(lod);
    stats.models.push(label);
    return lod;
  };

  const place = (name, yaw = 0, sink = 0) => {
    if (!kit(name) || !SCHOELLER[name]) return null;
    const p = ctx.local(SCHOELLER[name].lat, SCHOELLER[name].lon), y = footY(name, p) - sink;
    replace(name, p);
    return [name, p.x, y, p.z, yaw];
  };

  // [v4] the lawn's trees and the Steine's wood: grown by the town's tree engine (city.js hero trees → town-trees.js),
  // at the kit's places (kit: placed and checked by the kit), sized by their height (the engine's 0.5–0.72 × ~22 m)
  const trees = (out.trees ||= []);
  for (const [lat, lon, h] of SCHOELLER_TREES) {
    const p = ctx.local(lat, lon);
    trees.push({ x: p.x, z: p.z, s: Math.max(.7, Math.min(1.6, h / 14)), seed: ((lat * 1e5) % 1 + (lon * 1e5) % 1) % 1, kit: true });
  }

  // [osn-v4] steam from the boiler's flue stack and the paper-machine halls' vent stacks (atmosphere.js: the steam kind)
  for (const [lat, lon, h] of SCHOELLER_STEAM) {
    const p = ctx.local(lat, lon);
    CHIMNEYS.set(`steam:${Math.round(p.x)},${Math.round(p.z)}`, { x: p.x, y: ctx.ground([p]) + h, z: p.z, steam: true });
  }

  return {
    os_schoeller_works() {
      const groups = {};
      for (const name of Object.keys(SCHOELLER)) {
        const grp = SCHOELLER[name].group; if (grp === 'steine') continue;
        const q = place(name, 0, grp === 'lawn' ? .05 : 0); if (q) (groups[grp] ||= []).push(q);
      }
      for (const [grp, pieces] of Object.entries(groups)) build(LABELS[grp], pieces);
    },
    os_schoeller_steine() {
      // its chamber runs south-west → north-east: the kit's length (Blender +x) to the north-east, so its north to the north-west
      const q = place('os_schoeller_steine', Math.atan2(Math.SQRT1_2, Math.SQRT1_2), .1);
      if (q) { build(LABELS.steine, [q]); zones.push({ c: { x: q[1], z: q[3] }, r: 8 }); }
    },
  };
}
