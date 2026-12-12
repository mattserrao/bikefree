// Long Valley — moments (11 Dec 2026, Project doc claude/long-valley-variety-next-ideas.md; user chose "Ferry leaving
// port", "Paraglider + balloons", "Sheepdog herding"): things that happen while you ride by. Placed by
// tools/longvalley/placements/moments.py:
//
//   lv_moments   ferry      Port-Lanterne's island ferry casts off when you come within ~2 km of the harbour and heads
//                           out to sea (its course: the most open water from the berth, found here), then is gone —
//                           back at its berth, unseen, some minutes later
//                paraglide  two wings circling in the thermals off the Pic des Brumes' summit, by day
//                balloons   three hot-air balloons drifting over the vineyards with the wind, in the morning
//                flock      the Lande's flock moving along the loop, a border collie working round it
//
// The Blender kit's pieces (models/longvalley/country-life.json: lv_lferry, lv_lparaglider, lv_lballoon_a/b) as their own
// meshes, LOD0/LOD1/LOD2 picked by distance each frame; the sheep and the collie are the animals kit's.
// [11 Dec, the other maps] The movers are the toolbox's now (toolbox/life/moments.js); this file turns lv_moments into its
// specs, with Long Valley's own numbers, and builds its pieces on the trim sheet.
import * as THREE from '../../../../../vendor/three.js';
import { appendKit } from '../../city/kit-loader.js';
import { MeshBuilder } from '../../core/mesh-builder.js';
import { Moments, BANDS } from '../../life/moments.js';

export function momentsModels(ctx) {
  const { local, L, host } = ctx;
  const owned = [];
  const kitGeo = (name, lv = 0) => (lv ? host.kits?.get(`${name}-lod${lv}`) : null) || host.kits?.get(name) || null;
  const M = new Moments({
    group: host.group, kits: host.kits, name: 'Long Valley', local, uTime: host.uniforms.uTime,
    heightAt: (x, z) => L.heightAt(x, z), wet: (x, z) => !!(L.waterAt ? L.waterAt(x, z) : 0), waterY: (x, z) => (L.poolAt ? L.poolAt(x, z) : 0),
    timeKey: () => host.world?.timeKey || 'midday',
    // (each LOD built on the trim sheet, as the landmarks are)
    meshOf: (name, lv) => {
      const B = new MeshBuilder({ aTrim: 2 }); B.cur.aTrim = [0, -1000]; appendKit(B, kitGeo(name, lv), new THREE.Matrix4());
      const m = new THREE.Mesh(B.geometry(), host.lvTrimMaterial || host.solidMaterial); owned.push(m.geometry); return m;
    },
  });

  function lv_moments(l) {
    if (l.ferry) M.add({ kind: 'ferry', kit: 'lv_lferry', berth: l.ferry.berth, bands: BANDS.ferry });
    if (l.paraglide) M.add({ kind: 'gliders', kit: 'lv_lparaglider', center: l.paraglide.summit, count: 2, alt: [150, 210], r: [140, 190], offsets: [[-90, 140], [160, -120]], when: 'day', label: 'paraglider' });
    if (l.balloons) M.add({ kind: 'balloons', center: l.balloons.center, when: 'morning', items: [['lv_lballoon_a', -260, 120, 230], ['lv_lballoon_b', 140, -180, 330], ['lv_lballoon_a', 420, 260, 410]] });
    if (l.flock?.path?.length > 3) M.add({ kind: 'flock', path: l.flock.path, animal: 'sheep', dog: 'collie', n: 24, label: 'Long Valley flock' });
  }

  return {
    models: { lv_moments },
    finish() { for (const g of owned) host.own(g); const s = M.stats(); host.lvMomentSet = M;   // ([11 Dec] the verification views find a moving piece's current place: tools/snap_pgh.mjs #look:moment=…)
      host.lvMoments = { ferry: s.ferries > 0, gliders: s.gliders, balloons: s.balloons, flock: s.flocks > 0 }; },
    tick(time) { M.tick(time, host.camera?.position || host.world?.camera?.position); },
  };
}
