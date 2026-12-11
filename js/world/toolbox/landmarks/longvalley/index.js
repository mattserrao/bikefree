// Long Valley's landmarks (Project doc claude/long-valley-plan.md; user, 1 Dec 2026): the fictional map's hero models,
// placed by tools/longvalley/heroes.py (routes/cities/longvalley-heroes.json, models lv_*) and built here with the other
// landmark models (pgh-landmarks.js) — one file per area, so the three areas are built side by side:
//
//   coast.js    the lighthouse and its beam, the harbour (quay, breakwater, boats), the cliffs, the night market
//   valley.js   the canal's locks and lift bridge, the aqueduct, the orchards, the village, the rail tunnel, the lake
//   town.js     Kerbrume (5 Dec): the walled old town, the square, the mill, the boulevard and the sprint's finish
//   pic.js      the Pic des Brumes (5 Dec): the alpine villages' props, snow banks and poles, conifers, bluffs, the summit
//   gorge.js    the Gorges de la Brumette (7 Dec): stream rocks and falls, reeds, the mill's wheel, cows
//   moor.js     the Landes des Brumes (7 Dec): granite tors, standing stones, a ruined chapel, boulders
//   country.js  the countryside (10 Dec): windmill, chapels, abbey, keep, farms, standing stones, château, km bornes
//   desert.js   the north shore desert (9 Dec): mesas, Nabataean tombs, the Cité des Sables, the temple oasis, camels
//   island.js   Île de Braise (7 Dec): basalt boulders, steam and the crater's plume, the lava's glow, race day on the crater
//   high.js     the Wall (retaining walls, waterfall, KOM), the sandstone pillars, the suspension bridges, the cloud
//               sea, the vineyards' terraces, the hill fort, the viaduct
//
// Each area: areaModels(ctx) → { models: { lv_*(l) }, finish(), tick?(time, dt), setNight?(v) }
//   ctx: { S (the landmarks' solid MeshBuilder: vertex colours, one draw), glows (night glows: {x, y, z, size, color}),
//          local(lat, lon) → {x, z}, L (the landscape: heightAt, surfaceH, wayDist, deckNear, poolAt…), host (the
//          stand-in city scene: host.group to add meshes, host.own(disposable), host.addKeepOut(x, z, r),
//          host.addGroundCut(x0, z0, x1, z1, w, y), host.kits: the Blender kits (kit.js), host.uniforms.uTime) }
import { coastModels } from './coast.js';
import { valleyModels } from './valley.js';
import { highModels } from './high.js';
import { commonModels } from './common.js';
import { horizonModels } from './horizon.js';
import { townModels } from './town.js';   // [5 Dec] Kerbrume: the town, its walls, the sprint's finish
import { picModels } from './pic.js';     // [5 Dec] the Pic des Brumes: the villages, the snow, the bluffs, the summit
import { islandModels } from './island.js';
import { moorModels } from './moor.js';
import { gorgeModels } from './gorge.js';
import { countryModels } from './country.js';   // [10 Dec] the countryside: the Blender country kit along the empty stretches, the climbs' bornes, bends and paint
import { soundscapeModels } from './soundscape.js';   // [11 Dec] the soundscape: farm, coast and water, villages, wind and nature
import { segmentArchModels } from './segment-arches.js';   // [11 Dec] the timed segments' gantries (lv_segarches)
import { momentsModels } from './moments.js';   // [11 Dec] the ferry casting off, the paragliders, the morning balloons, the Lande's flock and its dog
import { desertModels } from './desert.js';   // [9 Dec] the north shore desert: the mesas and the tombs, the ruined city, the temple oasis, the caravans, the wreck, blowing sand, sea fog, race day   // [7 Dec] the Gorges de la Brumette: stream rocks and falls, reeds, the mill's wheel, cows   // [7 Dec] the Landes des Brumes: tors, standing stones, the chapel   // [7 Dec] Île de Braise: basalt, steam, the plume, race day on the crater climb
import { setTrim } from '../../materials/lv-trim.js';

export function longvalleyLandmarkModels(ctx) {
  const parts = [commonModels, coastModels, valleyModels, highModels, horizonModels, townModels, picModels, islandModels, moorModels, gorgeModels, desertModels, countryModels, segmentArchModels, momentsModels, soundscapeModels].map((f) => { try { return f(ctx); } catch (err) { console.warn(`Long Valley landmarks: ${err.message}`); return { models: {} }; } });
  // ([4 Dec] each model starts and ends on plain: a trim cell set in one landmark never leaks into the next one's pieces)
  const models = Object.fromEntries(Object.entries(Object.assign({}, ...parts.map((p) => p.models))).map(([k, f]) => [k, (l) => { setTrim(ctx.S, null); try { return f(l); } finally { setTrim(ctx.S, null); } }]));
  return {
    models,
    finish() { for (const p of parts) p.finish?.(); },
    tick(time, dt) { for (const p of parts) p.tick?.(time, dt); },
    setNight(v) { for (const p of parts) p.setNight?.(v); },
    /** [pass 3] a mid-ride tier switch: the pillars' reach (LODs and impostors) for the new tier. */
    setTier(key) { for (const p of parts) p.setTier?.(key); },
    /** [pass 3] write the instanced pillars for this camera now (a still or a jump; the frame loop does it from tick). */
    refresh(camera) { for (const p of parts) p.refresh?.(camera); },
    /** [10 Dec] the areas built near the rider (the desert): built now if the camera is near. */
    async ready() { for (const p of parts) await p.ready?.(); },
  };
}
