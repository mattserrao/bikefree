// Compiled worlds in the browser's own store. What is the rider's (and syncs with their account like any library route) is the upload and its recipe; what this device
// built from them lies beside it and never leaves the device: the compiled road (small: read whenever the route is listed), the world (megabytes: read only when a ride
// starts), and a short note of which routes are built here. A device that has the recipe but no world rides the plain world and offers to build.
import * as store from '../store.js';
import { sceneOf, toStore } from './world.js';

const BUILT = 'bikefree.compiled.v1', world = (id) => `world:${id}`, road = (id) => `road:${id}`;
const notes = () => { try { return JSON.parse(localStorage.getItem(BUILT) || '{}'); } catch { return {}; } };
const setNotes = (n) => { try { localStorage.setItem(BUILT, JSON.stringify(n)); } catch { /* full: the route shows as not built and can be built again */ } };
/** The world version this app builds (js/compiler/scene.js WORLD_V; a test keeps the two the same). Kept here so the menu need not load the compiler to ask. */
export const WORLD_NOW = 2;
/** Was the world of `id` built by an older compiler? (then "Build the world" makes the newer one, on the same road) */
export const stale = (id) => { const b = builtHere(id); return !!b && (b.worldV || 1) < WORLD_NOW; };
/** Is library route `id` built on this device? → { roadV, worldV, revision, region, level, at } | null (no store read) */
export const builtHere = (id) => notes()[id] || null;

/** Keep a freshly built world for library route `id`. The library item gains only its recipe (kept with the account, so another device can build the same road). */
export async function saveCompiled(id, built, item = null) {
  await store.setState(world(id), toStore(built)); await store.setState(road(id), { gpx: built.gpx, revision: built.recipe.revision });
  const it = item || (await store.listLibrary('route')).find((x) => x.id === id) || { id, kind: 'route', name: built.recipe.name, text: built.gpx };
  await store.saveLibraryItem({ ...it, recipe: built.recipe });
  setNotes({ ...notes(), [id]: { roadV: built.recipe.roadV, worldV: built.recipe.worldV, revision: built.recipe.revision, region: built.report.region, level: built.report.level, at: Date.now() } });
}
/** A library item as the app should load it: built here → its compiled road and its world's address; else as it is. */
export async function builtItem(item) {
  if (!builtHere(item.id)) return item;
  const r = await store.getState(road(item.id)).catch(() => null);
  if (!r?.gpx) { const n = notes(); delete n[item.id]; setNotes(n); return item; }      // (the browser dropped its store: plain again)
  return { ...item, text: r.gpx, scene: `compiled:${item.id}`, eleSmoothM: 30 };
}
/** The scene of a built route, as the engine reads it (js/routes.js asks for it when a ride starts). */
export async function loadCompiledScene(id) {
  const w = await store.getState(world(id));
  if (!w) throw new Error('This route’s world is not on this device any more. Open the route and press “Build the world” again.');
  return sceneOf(w);
}
/** Back to the plain world on this device (the recipe stays with the route). */
export async function dropCompiled(id) {
  await store.deleteState(world(id)); await store.deleteState(road(id));
  const n = notes(); delete n[id]; setNotes(n);
}
