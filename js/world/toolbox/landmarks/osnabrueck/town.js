// Osnabrück · town (docs/osnabrueck/AGENTS.md, work package C): the station quarter and the Altstadt's extras, modelled
// on the real buildings in Blender (tools/blender/osnabrueck/town.py → models/osnabrueck/town.json, the scene's "kits"):
//   os_town_hbf   Osnabrück Hauptbahnhof (1890-95) on Theodor-Heuss-Platz: the entrance hall's red sandstone gable with
//                 the great round-arched window and its clock, the pinnacles and crowning, the round turret, the yellow
//                 brick and sandstone wings (the north wing's dormer band, the south wing's gabled dormers), the entrance
//                 canopy and the north wing's flat canopy, and the platform roofs behind (os_town_bahnsteig_a / _b)
//   os_town_tenge            Haus Tenge (1813-14): three storeys of sandstone, the pilastered risalit and its pediment
//   os_town_kanzlei          the Bischöfliche Kanzlei (1782-85): two storeys of sandstone, the pedimented risalit with three
//                            vases, the double stair, the hipped roof
//   os_town_buergergehorsam  the Bürgergehorsam (1517-19): the round defence tower, its gun loops and steep tiled roof
//
// Sources (the kit script lists them in full): OpenStreetMap (© OpenStreetMap contributors, ODbL: station way 35818237 and
// its building:parts, canopy 149429458, platform roofs 87377155 / 87377173, clock node 1950099033); de.wikipedia
// "Osnabrück Hauptbahnhof"; Wikimedia Commons photographs of the station and Theodor-Heuss-Platz.
//
// Each group is one THREE.LOD (its levels each merged into one mesh: one draw call), switching at LOD_M; nothing past
// FAR_M (gates.js). Each piece stands on the lowest ground under its own outline. The kit's triangles are kept out of the
// rider's tube. ctx: { city, L, out, clearUnder, ground, groundMax, local } (js/world/toolbox/city/heroes.js)
import * as THREE from '../../../../../vendor/three.js';
import { MeshBuilder } from '../../core/mesh-builder.js';
import { appendKit, placeAt } from '../../city/kit-loader.js';
import { TOWN } from './town-plans.js';
import { FAR_M } from './gates.js';

const LOD_M = [0, 320, 900];

export function townModels(ctx) {
  const { city, L, out } = ctx;
  const kit = (n) => city.kits?.get?.(n) || null;
  const zones = (out.zones ||= []);
  const stats = (out.town ||= { models: [], tris: [0, 0, 0], ground: {} });
  const anchor = (name) => ctx.local(TOWN[name].lat, TOWN[name].lon);
  const outline = (pl, p) => pl.map(([e, n]) => ({ x: p.x + e, z: p.z - n }));

  /** Hide the city's own footprints under a model (its plan, drawn in a little so the neighbours stay) and keep trees
   *  and lamp posts off it; `extra` outlines (a canopy, a roof the city drew) are hidden whole. */
  const replace = (name, p) => {
    const plan = outline(TOWN[name].plan, p);
    let cx = 0, cz = 0; for (const q of plan) { cx += q.x; cz += q.z; } cx /= plan.length; cz /= plan.length;
    ctx.clearUnder(plan.map((q) => ({ x: cx + (q.x - cx) * .96, z: cz + (q.z - cz) * .96 })));
    for (const e of TOWN[name].extra || []) ctx.clearUnder(outline(e, p));
    let r = 0; for (const q of plan) r = Math.max(r, Math.hypot(q.x - cx, q.z - cz));
    zones.push({ c: { x: cx, z: cz }, r: r * .85 });
    (out.plans ||= []).push(plan, ...(TOWN[name].extra || []).map((e) => outline(e, p)));
  };

  const footY = (name, p) => {
    const plan = outline(TOWN[name].plan, p), g = ctx.ground([...plan, p]), top = ctx.groundMax([...plan, p]);
    stats.ground[name] = [+g.toFixed(2), +(top - g).toFixed(2)];
    return g;
  };

  /** One THREE.LOD for a group of kit pieces [[name, x, y, z], …]: each level merged into one mesh. */
  const build = (label, pieces) => {
    const c = pieces.reduce((a, q) => ({ x: a.x + q[1] / pieces.length, y: a.y + q[2] / pieces.length, z: a.z + q[3] / pieces.length }), { x: 0, y: 0, z: 0 });
    const lod = new THREE.LOD(); lod.name = label; lod.position.set(c.x, c.y, c.z);
    for (let k = 0; k < 3; k++) {
      const B = city.kitBuilder();
      for (const [name, x, y, z] of pieces) appendKit(B, kit(k ? `${name}-lod${k}` : name), placeAt(x, y, z));
      if (!B.count) continue;
      B.keepOutOf(L.inRouteTube, { whole: true });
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

  /** A hero of several kit pieces, each on the lowest ground under its own outline. */
  const group = (label, names) => () => {
    const pieces = [];
    for (const name of names) {
      if (!kit(name) || !TOWN[name]) continue;
      const p = anchor(name), y = footY(name, p);
      replace(name, p);
      pieces.push([name, p.x, y, p.z]);
    }
    if (pieces.length) build(label, pieces);
  };

  return {
    os_town_hbf: group('Osnabrück Hauptbahnhof', ['os_town_hbf', 'os_town_bahnsteig_a', 'os_town_bahnsteig_b']),
    os_town_tenge: group('Haus Tenge', ['os_town_tenge']),
    os_town_kanzlei: group('Bischöfliche Kanzlei', ['os_town_kanzlei']),
    os_town_buergergehorsam: group('Bürgergehorsam', ['os_town_buergergehorsam']),
  };
}
