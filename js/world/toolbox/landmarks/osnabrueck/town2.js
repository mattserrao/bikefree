// Osnabrück · town2 (docs/osnabrueck/AGENTS.md, Osnabrück v2 work package G): more of the Altstadt and the station quarter,
// modelled on the real buildings in Blender (tools/blender/osnabrueck/town2.py → models/osnabrueck/town2.json, the scene's
// "kits"); the same placement as package C's town.js:
//   os_town2_ledenhof      the Ledenhof: the seven-storey Steinwerk, the palas's two Welsch gables, the stair tower
//   os_town2_landgericht   the Landgericht (Neumarkt 2, 1874-78): ochre brick and sandstone, the three-arched entrance
//   os_town2_stadtwaage    the Stadtwaage (1531-32): the four-step Staffelgiebel to the Markt, the pointed portal
//   os_town2_dominikaner   the Dominikanerkirche (Kunsthalle): the white two-naved hall, the long choir, pointed windows
//   os_town2_steinwerk     a Steinwerk (Bierstraße): rubble walls, a steep gable roof
//   os_town2_stuevehaus    the Stüvehaus (1862-64): Rundbogenstil sandstone, the centre risalit's low gable
//   os_town2_kleinekirche  the Kleine Kirche (1682-85): the white west gable with its crown and clock, the Calvary niche,
//                          the slate ridge turret
//   os_town2_ratsgym       the Ratsgymnasium: white wings, the sandstone Weser-Renaissance gable, the ridge lantern
//   os_town2_pluemersturm  the Plümersturm: the square tower, its pyramid roof
//   os_town2_hellingsturm  the Hellingsturm on the Hase and the Hellingsmauer
//
// Sources (the kit script lists them in full; docs/osnabrueck/REFERENCES.md "Altstadt and station quarter"): OpenStreetMap
// (© OpenStreetMap contributors, ODbL) footprints and tags; E. Fink, Kunstdenkmäler … Stadt Osnabrück (1907); de.wikipedia;
// photographs (Bundesstiftung Friedensforschung, Wikimedia Commons, the city's walk leaflet).
//
// Each hero is one THREE.LOD (its levels each merged into one mesh: one draw call), switching at LOD_M; nothing past
// FAR_M (gates.js). Each stands on the lowest ground under its own outline; the kit's triangles are kept out of the
// rider's tube. ctx: { city, L, out, clearUnder, ground, groundMax, local } (js/world/toolbox/city/heroes.js)
import * as THREE from '../../../../../vendor/three.js';
import { MeshBuilder } from '../../core/mesh-builder.js';
import { appendKit, placeAt } from '../../city/kit-loader.js';
import { TOWN2 as TOWN } from './town2-plans.js';
import { FAR_M } from './gates.js';

const LOD_M = [0, 320, 900];
// The Dominikanerkirche is one multipolygon with the monastery's four wings in the map: the church is modelled, the wings
// stay the city's own building (its outline is not hidden).
const KEEP_CITY = new Set(['os_town2_dominikaner']);

export function town2Models(ctx) {
  const { city, L, out } = ctx;
  const kit = (n) => city.kits?.get?.(n) || null;
  const zones = (out.zones ||= []);
  const stats = (out.town2 ||= { models: [], tris: [0, 0, 0], ground: {} });
  const anchor = (name) => ctx.local(TOWN[name].lat, TOWN[name].lon);
  const outline = (pl, p) => pl.map(([e, n]) => ({ x: p.x + e, z: p.z - n }));

  /** Hide the city's own footprints under a model (its plan, drawn in a little so the neighbours stay) and keep trees
   *  and lamp posts off it; `extra` outlines (a canopy, a roof the city drew) are hidden whole. */
  const replace = (name, p) => {
    const plan = outline(TOWN[name].plan, p);
    let cx = 0, cz = 0; for (const q of plan) { cx += q.x; cz += q.z; } cx /= plan.length; cz /= plan.length;
    if (!KEEP_CITY.has(name)) ctx.clearUnder(plan.map((q) => ({ x: cx + (q.x - cx) * .96, z: cz + (q.z - cz) * .96 })));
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
    os_town2_ledenhof: group('Ledenhof', ['os_town2_ledenhof']),
    os_town2_landgericht: group('Landgericht', ['os_town2_landgericht']),
    os_town2_stadtwaage: group('Stadtwaage', ['os_town2_stadtwaage']),
    os_town2_dominikaner: group('Dominikanerkirche (Kunsthalle)', ['os_town2_dominikaner']),
    os_town2_steinwerk: group('Steinwerk (Bierstraße)', ['os_town2_steinwerk']),
    os_town2_stuevehaus: group('Stüvehaus', ['os_town2_stuevehaus']),
    os_town2_kleinekirche: group('Kleine Kirche', ['os_town2_kleinekirche']),
    os_town2_ratsgym: group('Ratsgymnasium', ['os_town2_ratsgym']),
    os_town2_pluemersturm: group('Plümersturm', ['os_town2_pluemersturm']),
    os_town2_hellingsturm: group('Hellingsturm', ['os_town2_hellingsturm']),
  };
}
