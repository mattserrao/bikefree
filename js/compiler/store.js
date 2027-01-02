// Compiled worlds in the browser's own store: the library item keeps the recipe and the compiled road (small), the world itself (megabytes) lies beside it under its own key,
// so listing "My routes" never loads a world. The world is a cache: it can always be built again from the recipe.
import * as store from '../store.js';
import { sceneOf, toStore } from './world.js';

const key = (id) => `world:${id}`;
/** Keep a freshly built world for library route `id`, and turn the item into a built one (its text becomes the compiled road; the upload is kept as `source`). */
export async function saveCompiled(id, built, item = null) {
  await store.setState(key(id), toStore(built));
  const it = item || (await store.listLibrary('route')).find((x) => x.id === id) || { id, kind: 'route', name: built.recipe.name };
  await store.saveLibraryItem({ ...it, name: it.name || built.recipe.name, source: it.source ?? it.text ?? null, text: built.gpx, scene: `compiled:${id}`, eleSmoothM: 30,
    built: { roadV: built.recipe.roadV, worldV: built.recipe.worldV, revision: built.recipe.revision, region: built.report.region, level: built.report.level, at: Date.now() }, recipe: built.recipe });
}
/** The scene of a built route, as the engine reads it (js/routes.js asks for it when a ride starts). */
export async function loadCompiledScene(id) {
  const w = await store.getState(key(id));
  if (!w) throw new Error('This route’s world is not on this device any more. Open the route and press “Build the world” again.');
  return sceneOf(w);
}
/** Back to the plain world: the upload as it came, the built world dropped. */
export async function dropCompiled(id) {
  await store.deleteState(key(id));
  const it = (await store.listLibrary('route')).find((x) => x.id === id); if (!it) return;
  const { built, recipe, scene, source, eleSmoothM, ...rest } = it; void built; void recipe; void scene; void eleSmoothM;
  await store.saveLibraryItem({ ...rest, text: source ?? it.text });
}
