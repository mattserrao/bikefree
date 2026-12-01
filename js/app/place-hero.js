// [menu-map] Each place's picture (user, 1 Dec: the menu's right-hand side "should show the preview image for the map in
// the area that currently shows the route's path"): one 640×360 WebP per place, rendered from the app's own 3D world
// (tools/snap_pgh.mjs for the road-graph cities, tools/snap_scene.mjs for the scenic routes, tools/snap_endless.mjs) and
// kept in routes/places/. The place's map — on the left, where the US map was — shows its routes; this shows the place.
export const PLACE_HERO_DIR = 'routes/places/';
/** The places that have a picture (routes/places/<id>.webp). */
export const PLACE_HEROES = ['pgh', 'cny', 'skan', 'nyc', 'outwest', 'bigsur', 'hetchhetchy', 'goingtothesun', 'alpedhuez', 'endless'];

/** A map place's picture id: a road-graph city's id, a scenic route's catalog id, 'endless'; else null. */
export function placeHeroId(place) {
  const key = place?.key;
  if (!key) return null;
  if (key === 'endless') return 'endless';
  const m = /^builtin-(?:graph|park)-(.+)$/.exec(key);
  return m ? m[1] : null;
}
/** The place's picture URL, or null when it has none. */
export function placeHero(place) {
  const id = placeHeroId(place);
  return id && PLACE_HEROES.includes(id) ? `${PLACE_HERO_DIR}${id}.webp` : null;
}
