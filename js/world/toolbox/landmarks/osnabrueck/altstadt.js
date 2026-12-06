// Osnabrück · altstadt (docs/osnabrueck/AGENTS.md, work package A): the Altstadt's heroes, modelled on the real buildings
// in Blender (tools/blender/osnabrueck/altstadt.py → models/osnabrueck/altstadt.json, the scene's "kits"):
//   os_dom         Dom St. Peter — the thick late-Gothic SW tower (50 m) and the slim Romanesque NW tower (42 m) with their
//                  low copper pyramids, the rose window over the 1531 portal, the nave with its aisles, the transept, the
//                  octagonal crossing tower (42 m), the choir and its ambulatory; sandstone, copper green
//   os_marien      St. Marien — the Gothic hall church on the Marktplatz: four transverse bay roofs with their tracery gables
//                  to the market (one with the clock), buttresses and pinnacles, the Brautportal, the basilican choir with its
//                  ambulatory, the 80 m west tower with its dark copper spire, bulb and lantern
//   os_rathaus     the Rathaus des Westfälischen Friedens (1512): sandstone, the 18 m slate hipped roof with two rows of
//                  dormers, its six turrets, the double Freitreppe (1846), Charlemagne over the door and the eight emperors
//   os_marktplatz  the Marktplatz's south side — Markt 6 (the Löwen-Apotheke) and the stepped, curved and plain gables of
//                  the houses beside it, in their real colours — and the Marktbrunnen (the bronze wheel-lidded well head)
//   os_theater     the Theater am Domhof (1909, Jugendstil): the stone front with its three window bays and doors, the
//                  rounded wings and corner towers under copper domes, the white stage-house gable, the steps
//
// Sources (the kit script lists them in full): OpenStreetMap footprints and building:part heights (© OpenStreetMap
// contributors, ODbL: Dom way 26844628, St. Marien 26844629, Rathaus 36333047, Theater 35910052, the Markt houses
// 841892846–858, the Marktbrunnen node 3181328945); de.wikipedia (Dom St. Peter, St. Marien: 80 m tower, 20.56 m hall;
// Rathaus Osnabrück: the 18 m roof, six turrets, the 1846 stair, the statues; Theater Osnabrück); Wikidata Q471633,
// Q2320860, Q2132598, Q2415927; Wikimedia Commons photographs for the forms and colours.
//
// Each model is one Blender kit asset with three authored LODs. A hero's LODs go into a THREE.LOD of its own (one draw
// call at a time: five for the Altstadt), switching at LOD_M; the kit's triangles are kept out of the rider's tube. Each
// stands on the lowest ground under its outline (out.altstadt.ground: that height and the rise across the outline).
// ctx: { city, L, W, S, N, glows, beacons, out, claim, clearUnder, ground, groundMax, wall, local } (js/world/toolbox/city/heroes.js)
import * as THREE from '../../../../../vendor/three.js';
import { MeshBuilder } from '../../core/mesh-builder.js';
import { appendKit, placeAt } from '../../city/kit-loader.js';
import { ALTSTADT } from './altstadt-plans.js';
import { FAR_M } from './gates.js';
import { reliefFor } from './relief.js';

const LOD_M = [0, 260, 800];   // camera distance (m) at which each LOD takes over
// [osn-j perf] past FAR_M (gates.js) the Rathaus, the Marktplatz's houses and the Theater are hidden by the town round
// them: their LOD gives way to nothing (each was its own draw call from 2–3 km). The Dom's 50 m towers and St. Marien's
// 80 m spire are the Altstadt's skyline (seen over the roofs from the Westerberg, the ring and Schinkel): kept.
const SKYLINE = new Set(['Dom St. Peter', 'St. Marien']);
const HOUSES = Object.keys(ALTSTADT).filter((n) => n.startsWith('os_altstadt_giebel_'));

export function altstadtModels(ctx) {
  const { city, L, out } = ctx;
  const kit = (n) => city.kits?.get?.(n) || null;
  const anchor = (name) => ctx.local(ALTSTADT[name].lat, ALTSTADT[name].lon);
  const planOf = (name, p) => ALTSTADT[name].plan.map(([e, n]) => ({ x: p.x + e, z: p.z - n }));
  const zones = (out.zones ||= []);
  const stats = (out.altstadt ||= { models: [], tris: [0, 0, 0] });

  /** Hide the city's own footprints under a model (its plan, drawn in a little so the neighbours stay), keep trees off. */
  const replace = (name, p) => {
    const plan = planOf(name, p);
    let cx = 0, cz = 0; for (const q of plan) { cx += q.x; cz += q.z; } cx /= plan.length; cz /= plan.length;
    ctx.clearUnder(plan.map((q) => ({ x: cx + (q.x - cx) * .94, z: cz + (q.z - cz) * .94 })));
    let r = 0; for (const q of plan) r = Math.max(r, Math.hypot(q.x - cx, q.z - cz));
    zones.push({ c: { x: cx, z: cz }, r: r * .85 });
    (out.plans ||= []).push(plan);   // [osn-g] the real outline: the city's lamp posts keep off it (scene lamps.clearHeroesM)
  };

  /** One THREE.LOD for a group of kit pieces [[name, x, y, z], …], centred at c: each level merged into one mesh. */
  const build = (label, pieces, c) => {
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
    if (!SKYLINE.has(label)) { const none = new THREE.Object3D(); none.name = `${label} (beyond ${FAR_M} m)`; lod.addLevel(none, FAR_M); }   // [osn-j perf]
    lod.updateMatrixWorld(true);
    city.group.add(lod);
    stats.models.push(label);
    return lod;
  };

  /** The lowest ground under a model's plan (its foot: the kit's walls run 1.15 m below it, so nothing floats; the
   *  high side of a sloping site is set into the ground by the slope). */
  const footY = (name, p) => {
    const plan = planOf(name, p), g = ctx.ground([...plan, p]), top = ctx.groundMax([...plan, p]);
    (stats.ground ||= {})[name] = [+g.toFixed(2), +(top - g).toFixed(2)];
    return g;
  };

  /** A single-asset hero: placed at its anchor, on the lowest ground under it. */
  const single = (name, label) => () => {
    if (!kit(name)) return;
    const p = anchor(name), y = footY(name, p);
    replace(name, p);
    build(label, [[name, p.x, y, p.z]], { x: p.x, y, z: p.z });
    if (city.route.scene?.heroReliefs && city.trimSheet) reliefFor(city, name, p, y, city.qualityKey);   // [osn pass 2] the baked masonry relief (relief.js)
  };

  return {
    os_dom: single('os_altstadt_dom', 'Dom St. Peter'),
    os_marien: single('os_altstadt_marien', 'St. Marien'),
    os_rathaus: single('os_altstadt_rathaus', 'Rathaus des Westfälischen Friedens'),
    os_theater: single('os_altstadt_theater', 'Theater am Domhof'),
    // the Marktplatz's south side and the Marktbrunnen: one LOD group (each house on its own ground)
    os_marktplatz() {
      const pieces = [];
      for (const name of [...HOUSES, 'os_altstadt_brunnen']) {
        if (!kit(name)) continue;
        const p = anchor(name), y = footY(name, p);
        replace(name, p);
        pieces.push([name, p.x, y, p.z]);
      }
      if (!pieces.length) return;
      const c = pieces.reduce((a, q) => ({ x: a.x + q[1] / pieces.length, y: a.y + q[2] / pieces.length, z: a.z + q[3] / pieces.length }), { x: 0, y: 0, z: 0 });
      build('Marktplatz south side', pieces, c);
    },
  };
}
