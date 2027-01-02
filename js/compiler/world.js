// A compiled world handed to the app: the scene with its ground, places and far land attached as the engine reads them, and the world as one value to keep in the browser's store.
import { normalizeScene } from '../world/toolbox/scene-schema.js';

/** built (compile()'s answer, or what the store gave back) → the scene object a route carries (route.scene) */
export function sceneOf(built) {
  const scene = structuredClone(built.scene);
  scene.terrainGrid = built.grid; scene.places = { ...built.places, trimM: built.scene.places?.trimM }; scene.farLand = { ...scene.farLand, data: built.far };
  normalizeScene(scene);
  return scene;
}
/** What is kept: the recipe is the truth, the rest a cache that can be built again from it. */
export const toStore = (built) => ({ recipe: built.recipe, gpx: built.gpx, scene: built.scene, grid: built.grid, places: built.places, far: built.far, report: { ms: built.report.ms, download: built.report.download, region: built.report.region, level: built.report.level, check: built.report.check }, builtAt: Date.now() });

// one value as JSON (for the benchmark's files and a test page): typed arrays as base64
const b64 = (u) => { let s = ''; for (let i = 0; i < u.length; i += 0x8000) s += String.fromCharCode.apply(null, u.subarray(i, i + 0x8000)); return btoa(s); };
export const worldToJson = (w) => JSON.stringify(w, (k, v) => (v instanceof Uint8Array ? { $u8: b64(v) } : v instanceof Float32Array ? undefined : v));
export const worldFromJson = (text) => JSON.parse(text, (k, v) => (v && typeof v === 'object' && typeof v.$u8 === 'string' ? Uint8Array.from(atob(v.$u8), (c) => c.charCodeAt(0)) : v));
