// A route's files fetched while you look at it, so that Start finds them here: the 3D code, the scenery file with its land and houses, and the
// models and pictures the scenery names. Once the same route has been up for a moment, one route at a time, never on a metered connection.
// Nothing lists files route by route: they are read out of the scenery itself, so a new map needs nothing done.
import { loadRouteScene } from '../routes.js';
import { engineFor } from '../engine/routes.js';
import { settings } from './core.js';

const WAIT = 600;
/** What every route in the engine asks for, whichever it is. (One gone or renamed costs nothing: it is only fetched early.) */
const EVERY = ['textures/surface-detail.png', 'models/people/wardrobe-n.webp', 'models/vehicles/style.json', 'models/rider-lod.json', 'models/rider.json', 'vendor/addons/libs/basis/basis_transcoder.wasm', 'vendor/addons/libs/basis/basis_transcoder.js', ...['turf', 'rock'].flatMap((n) => [`textures/ktx2/${n}-albedo.ktx2`, `textures/ktx2/${n}-nra.ktx2`])];

/** The code of the world a route rides in: its class. */
export async function worldClassFor(base) {
  if (base.velodrome) return (await import('../world/velodrome-world.js')).VelodromeWorld;   // [1.4.0] the indoor arena
  if (base.showcase) return (await import('../showcase/world.js')).ShowcaseWorld;   // [showcase] Isla Ceniza: its own renderer
  if (base.graph) return (await import('../world/graph-world.js')).GraphWorld;   // [pgh] a free-ride road graph: its own light world
  if (base.endless) return (await import('../world/endless-world.js')).EndlessWorld;   // [endless] generated as you ride
  if (engineFor(base, settings)) return (await import('../engine/world.js')).EngineWorld;   // [engine] the scenic routes in the new engine (js/engine/routes.js; Settings: Scenery)
  return (await import('../world/world.js')).World;
}

const asked = new Set();
function early(path) { const u = new URL(`../../${path}`, import.meta.url).href; if (asked.has(u)) return; asked.add(u); fetch(u, { priority: 'low' }).then((r) => (r.ok ? r.blob() : 0)).catch(() => asked.delete(u)); }
/** Every file of ours a scenery names, however deep. */
export function filesIn(scene) { const out = new Set(), walk = (v, d) => { if (typeof v === 'string') { if (/^(models|textures|routes)\/[\w./-]+\.(json|webp|png|jpg|ktx2|gz)$/.test(v)) out.add(v); } else if (v && typeof v === 'object' && !ArrayBuffer.isView(v) && d < 6) for (const [k, q] of Object.entries(v)) if (!/^(terrainGrid|places|city|terrainData|extras)$/.test(k)) walk(q, d + 1); }; walk(scene, 0); return [...out]; }

let timer = 0, held = null;   // held: the route whose scenery is in memory only because it was looked at
const light = () => { const c = globalThis.navigator?.connection, ua = globalThis.navigator?.userAgent || ''; return !!c?.saveData || /(^|-)2g$|^3g$/.test(c?.effectiveType || '') || /iPhone|iPad|iPod|Android|Mobile/.test(ua); };
/** A route is up on the screen (null: none). riding(): the route the 3D view is built for: never let go of here. */
export function lookAhead(route, riding = () => null) {
  clearTimeout(timer); if (!route || globalThis.happyDOM) return; const base = route.base || route;
  timer = setTimeout(async () => {
    try {
      if (light()) { if (!navigator.connection?.saveData) await worldClassFor(base); return; }   // (a phone: the code alone; its memory is the ride's)
      if (held && held !== base) { if (held !== riding()) { held.scene = null; } held = null; }
      const had = !!base.scene, code = worldClassFor(base).catch(() => null); await loadRouteScene(base); if (!had && base.sceneUrl) held = base; const S = base.scene;
      if (S && !base.graph && !base.endless) { for (const f of [...EVERY, ...filesIn(S)]) early(f); if (S.homes) { const m = await import('../world/toolbox/city/homes.js'); for (const f of [m.setKits(m.homeSet(S.homes), S.homes), S.homes.kit || []].flat()) early(f); early('models/town/town-surfaces.webp'); } const W = await code; for (const f of W?.filesFor?.(S, base.id) || []) early(f); }
    } catch { /* it loads when the ride starts, as it always did */ }
  }, WAIT);
}
/** The ride has begun with this route: its scenery is the ride's now. */
export function taken(route) { clearTimeout(timer); if (held === (route?.base || route)) held = null; }
