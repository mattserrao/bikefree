// What every route has unless its own entry in routes.js says otherwise (27 Dec 2026, the shared faults of the first thirty reviews: claude/shared-faults-plan-2026-12-27.md).
// These began as one route's mend each and were then copied from route to route: a new route has them without asking, and an older one no longer lacks them.
//   settle    spectators stand on the ground as it is drawn
//   seat      land that lies higher than the road's shoulder begins beyond it, so its 2 m cells cut no steps into the edge
//   softVerge 'fine': the gravel ends in loose stones, fewer and fewer, not in a line
//   roadPast  the way goes on past a one-way route's finish in the ridden road's own surface (where road-on.js finds one; not where the scene cut its stub shorter than the usual 4 m, since something stands there)
// A city's street from kerb to kerb (scene road.one) has pavements instead: none of the last three.
import { ENGINE_ROUTES } from './routes.js';

const made = new Map();
/** [gpx upload] A route's own entry: the table's for a built-in route, else what its scene carries ("engine": a compiled route's, js/compiler/). The table always wins. */
export const ownOf = (id, scene = null) => ENGINE_ROUTES[id] || scene?.engine || {};
/** the engine's settings for a route        pure: the same object each time */
export function settingsOf(id, scene = null) {
  const own = ownOf(id, scene), had = made.get(id); if (had && had.own === own && had.scene === scene) return had.all;
  const street = !!scene?.road?.one, all = { settle: true, ...(street ? {} : { seat: true, softVerge: 'fine', ...(own.roadOn || (scene?.roadStub?.lengthM ?? 4) < 4 ? {} : { roadPast: true }) }), ...own };
  made.set(id, { own, scene, all }); return all;
}
