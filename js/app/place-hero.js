// [menu-map] Each place's picture (user, 1 Dec: the menu's right-hand side "should show the preview image for the map in
// the area that currently shows the route's path"): one WebP per place (the scenic routes 960×540 at the High setting since 21 Dec: tools/menu_pictures.py and its spots,
// tools/menu-pictures.json; the others 640×360), rendered from the app's own 3D world
// (tools/snap_pgh.mjs for the road-graph cities, tools/snap_scene.mjs for the scenic routes, tools/snap_endless.mjs) and
// kept in routes/places/. The place's map — on the left, where the US map was — shows its routes; this shows the place.
export const PLACE_HERO_DIR = 'routes/places/';
/** The places that have a picture (routes/places/<id>.webp). */
export const PLACE_HEROES = ['longvalley', 'velodrome', 'pghoakland', 'pghhighlights', 'skaneateles', 'eriecanal', 'sleepyhollow', 'kanab', 'buttevalley', 'centralpark', 'linncove', 'bigsur', 'hetchhetchy', 'goingtothesun', 'alpedhuez', 'roubaix', 'ventoux', 'paris', 'monaco', 'lasvegas', 'chicago', 'philadelphia', 'monza', 'guanajuato', 'km18', 'picodeaguila', 'chicamocha', 'letras', 'patios', 'teide', 'masca', 'timanfaya', 'lemmon', 'windypoint', 'ninhbinh', 'haivan', 'mapileng', 'hanoi', 'vik', 'dynjandi', 'jokulsarlon', 'hellsgate', 'iten', 'kigali', 'giants', 'rio', 'rastro', 'buttertubs', 'hardknott', 'bealach', 'london', 'hunza', 'songkul', 'nuwaraeliya', 'jebeljais', 'denali', 'kotor', 'cocora', 'cartagena', 'vallesagrado', 'machupicchu', 'deathroad', 'uyuni', 'jaizkibel', 'sacalobra', 'angliru', 'madrid', 'shimanami', 'kyoto', 'fuji', 'tokyo', 'merzouga', 'dades', 'tichka', 'marrakech', 'cairo', 'stelvio', 'haleakala', 'wuling', 'snaefell', 'paine', 'chalten', 'castillo', 'ushuaia', 'apostles', 'falls', 'silverton', 'sydney', 'capepoint', 'chapmans', 'franschhoek', 'swartberg', 'furka', 'glockner', 'lavaux', 'tremola', 'atlantic', 'dalsnibba', 'lofoten', 'trollstigen', 'aoraki', 'crownrange', 'milford', 'queenstown', 'santorini', 'meteora', 'olympus', 'athens', 'osnabrueck', 'cipressapoggio', 'siena', 'venice', 'ghisallo', 'trecime', 'endless', 'amalfi', 'tourmalet', 'flanders', 'transfagarasan', 'icefields'];

/** A map place's picture id: a road-graph city's id, a scenic route's catalog id, 'endless'; else null. */
export function placeHeroId(place) {
  const key = place?.key;
  if (!key) return null;
  if (key === 'endless' || key === 'velodrome') return key;
  const m = /^builtin-(?:graph|park)-(.+)$/.exec(key);
  return m ? m[1] : null;
}
/** The place's picture URL, or null when it has none. */
export function placeHero(place) {
  const id = placeHeroId(place);
  return id && PLACE_HEROES.includes(id) ? `${PLACE_HERO_DIR}${id}.webp` : null;
}

// [menu home, 11 Dec] (user: "when clicking on a route for long valley each route has a preview image from it") a preset
// route's own picture (tools/route_previews.mjs: routes/places/<map>/<preset id>.webp), in place of its map's
import { ROUTE_HEROES } from './route-heroes.js';
/** The picture of the route picked in a place (a road-graph map's preset), or null when it has none. */
export function routeHero(place, route) {
  const map = placeHeroId(place), id = route?.preset;
  return map && id && ROUTE_HEROES[map]?.includes(id) ? `${PLACE_HERO_DIR}${map}/${id}.webp` : null;
}
