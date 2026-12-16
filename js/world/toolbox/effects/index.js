import * as THREE from '../../../../vendor/three.js';   // [nyc-alive] (mergeTile)
// The graphics effects: each is its own module, switched on per map by the graph JSON's "effects" block, e.g.
//   "effects": { "water": {}, "shoreline": { "reeds": 0.5 }, "village": {} }
// (a key present turns that effect on; its object holds the effect's options; absent → off). A map elsewhere opts in
// the same way: nothing in an effect knows which map it is in.
//
// An effect is { install(world, opts) → handle }, the handle any of:
//   tick(t, dt)        every frame (t: seconds)
//   *tileJob(tile)     after a tile's ground is built (a generator: yield when due()); meshes it makes go in
//                      tile.extra so the world releases them with the tile
//   prepare()          before a still frame (a tool's snapshot): finish any time-sliced work for the camera now
//   dispose()
// The world it is given needs: scene, group, mats, sun, sunDir, camera, poolAt(x, z), surfaceH(x, z), waterTop(x, z)
// and (for tiles) TILE.
//
// [blocks] One registry for both worlds (user, 24 Nov 2026: "modernize all maps to use the same common building
// blocks"): the free-ride graph maps read their JSON's "effects" block, the route scenes their scene JSON's
// "effects" field (scene-schema.js). Each effect lists what it needs from the world (NEEDS); one asked for in a world
// that lacks a need is skipped with a warning, never half-installed.
import { waterSurface } from './water-surface.js';
import { shoreline } from './shoreline.js';
import { village } from './village.js';
import { frontYards } from './front-yards.js';
import { sky } from './sky.js';
import { atmosphere } from './atmosphere.js';
import { canopyShade } from './canopy-shade.js';
import { canopyLight } from './canopy-light.js';   // [tree-depth 3 Dec]
import { roadLook } from './road-look.js';
import { grade } from './grade.js';
import { parkFence } from './park-fence.js';
import { leafLitter } from './leaf-litter.js';
import { parkCurb, parkDecals, parkStone } from './park-road-detail.js';   // [nyc-detail 5 Dec]
import { parkProps } from './park-props.js';   // [nyc-alive 5 Dec]
import { seaSwell } from './sea-swell.js';   // [Long Valley visual pass, 9 Dec]
import { saltFlat } from './salt-flat.js';   // [peru-bolivia, 15 Dec]
import { coastLife } from './coast-life.js';   // [Long Valley visual pass, 9 Dec]

export const EFFECTS = { water: waterSurface, shoreline, village, frontYards, sky, atmosphere, canopyShade, canopyLight, roadLook, grade, parkFence, leafLitter, parkCurb, parkDecals, parkStone, parkProps, seaSwell, coastLife, saltFlat };

/** The world methods each effect calls (checked at install; the properties they read — group, sun, sunDir, mats,
 *  TILE — may be set after the effects are installed, so they're read per frame and not checked here). */
export const NEEDS = {
  water: [],
  shoreline: ['surfaceH', 'waterTop'],
  village: [],
  frontYards: [],
  sky: [],
  atmosphere: ['surfaceH'],
  canopyShade: [],
  canopyLight: [],
  roadLook: [],
  grade: [],
  parkFence: ['poolAt'],
  leafLitter: [],
  parkCurb: [],
  parkDecals: [],
  parkStone: ['poolAt'],
  parkProps: ['poolAt', 'surfaceH'],
  seaSwell: ['poolAt'],
  saltFlat: [],
  coastLife: ['surfaceH'],
};

/**
 * [nyc-alive, review] One draw for a tile's vertex-colour stone meshes: the effects that mark theirs
 * (userData.mergeKey — parkCurb, parkStone, parkProps: the same lit 'stone' material) are merged into one mesh once
 * the tile's jobs are done (2 draw calls fewer a drive tile). The parts' release hooks run with the merged mesh's.
 */
function mergeTile(world, t) {
  const parts = (t.extra || []).filter((m) => m?.userData?.mergeKey === 'vc-stone' && m.geometry?.attributes?.color);
  if (parts.length < 2) return;
  let nv = 0, ni = 0; for (const m of parts) { const g = m.geometry; nv += g.attributes.position.count; ni += g.index ? g.index.count : g.attributes.position.count; }
  const P = new Float32Array(nv * 3), N = new Float32Array(nv * 3), C = new Float32Array(nv * 3), I = nv > 65535 ? new Uint32Array(ni) : new Uint16Array(ni);
  let o = 0, oi = 0;
  for (const m of parts) {
    const g = m.geometry, n = g.attributes.position.count;
    P.set(g.attributes.position.array, o * 3); N.set(g.attributes.normal.array, o * 3); C.set(g.attributes.color.array, o * 3);
    if (g.index) for (let k = 0; k < g.index.count; k++) I[oi++] = g.index.getX(k) + o; else for (let k = 0; k < n; k++) I[oi++] = k + o;
    o += n;
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); g.setAttribute('color', new THREE.BufferAttribute(C, 3));
  g.setIndex(new THREE.BufferAttribute(I, 1)); g.computeBoundingSphere();
  const m = new THREE.Mesh(g, parts[0].material); m.name = `Park stone and props ${t.key}`; m.receiveShadow = true; m.castShadow = parts.some((q) => q.castShadow); m.userData.bake = false;
  const hooks = parts.map((q) => q.userData.onRelease).filter(Boolean); if (hooks.length) m.userData.onRelease = () => hooks.forEach((f) => f());
  for (const q of parts) { q.removeFromParent(); q.geometry.dispose(); }
  t.extra = t.extra.filter((q) => !parts.includes(q)); t.extra.push(m); world.group.add(m);
}

/** The methods an effect calls that this world doesn't have (empty: it can be installed). */
function missingNeeds(world, name) { return (NEEDS[name] || []).filter((k) => typeof world[k] !== 'function'); }

export function installEffects(world, cfg = {}) {
  const on = Object.entries(cfg || {}).filter(([k, v]) => EFFECTS[k] && v !== false).filter(([k]) => {
    const miss = missingNeeds(world, k);
    if (miss.length) console.warn(`effect ${k}: skipped, the world has no ${miss.join(', ')}`);
    return !miss.length;
  }).map(([k, v]) => {
    try { return { name: k, h: EFFECTS[k].install(world, v === true ? {} : v) || {} }; } catch (e) { console.warn(`effect ${k}:`, e); return null; }
  }).filter(Boolean);
  return {
    names: on.map((e) => e.name),
    /** [render wave 4] an installed effect's handle (water: { planar }), or null; off counts as none */
    handle(name) { const e = on.find((x) => x.name === name && !x.off); return e ? e.h : null; },
    tick(t, dt) { for (const e of on) if (!e.off) e.h.tick?.(t, dt); },
    /** [perf wave A, #10] the passes effects draw before the frame (the water's reflection), drawn now — the frame audit counts them */
    prepass() { for (const e of on) if (!e.off) e.h.prepass?.(); },
    /** [peru-bolivia] what an effect draws just before the frame, with the camera already in place (the salt flat's mirror) */
    beforeDraw() { for (const e of on) if (!e.off) e.h.beforeDraw?.(); },
    /** Turn one effect off or on (the graphics menu): it stops ticking and hides what it draws. */
    set(name, v) { for (const e of on) if (e.name === name) { e.off = !v; e.h.setVisible?.(!!v); } },
    *tileJob(tile) { for (const e of on) if (e.h.tileJob) yield* e.h.tileJob(tile); mergeTile(world, tile); },
    /** A tool drawing one still frame (snapshots, QC): every effect brought up to date for the camera now. */
    prepare() { for (const e of on) if (!e.off) e.h.prepare?.(); },
    dispose() { for (const e of on) e.h.dispose?.(); },
  };
}
