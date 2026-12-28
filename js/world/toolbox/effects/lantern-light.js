// The warm light of lanterns, windows and candles on all that stands near them, on a road that has no city: ground, road, walls, people, whoever rides by. The street's own light map (city/street-light.js), fed with a list of places. [sleepy hollow treatment, 28 Dec 2026]
//
//   scene "lanternLight": { "points": [{ "lat", "lon", "r": reach m, "color": "#ffb765", "p": how strong 0–1.2 }, …], "k": 1, "cellM": 3 (how fine), "rider": { "fromM", "k", "r" } the small lantern's glow the rider carries from that metre on, "highM": 90 (how high above the lowest ground the ride goes) }
//   const L = lanternLight(cfg, { index, toLocal, heightAt, low })      a StreetLight, baked: terrain.streetLight; the engine puts it on ground, road and people (js/engine/world.js), litBy(L, terrain, engine) on what the scene's own parts drew
// Follows the look's "lamps" (0 by day). One texture read a pixel, no lights in the scene.
import { StreetLight } from '../city/street-light.js';

export function lanternLight(cfg, { index, toLocal, heightAt, low = false }) {
  const X = [...index.xs], Z = [...index.zs], P = (cfg.points || []).map((q) => ({ ...q, ...toLocal(q.lat, q.lon) })), lo = (a) => a.reduce((m, v) => Math.min(m, v), Infinity) - 90, hi = (a) => a.reduce((m, v) => Math.max(m, v), -Infinity) + 90; if (!P.length) return null;
  let y0 = Infinity; for (const q of P) y0 = Math.min(y0, heightAt(q.x, q.z)); y0 = Math.floor(Math.max(-2, y0) - 1);
  const L = new StreetLight({ x0: lo(X), z0: lo(Z), x1: hi(X), z1: hi(Z) }, { cellM: (cfg.cellM || 3) * (low ? 1.5 : 1), k: cfg.k ?? 1, fx: !!cfg.rider, y0, highM: cfg.highM || 90 });
  for (const q of P) L.spot(q.x, q.z, q.r || 9, q.color || '#ffb765', q.p ?? .8); L.ground(heightAt); return L.bake();
}
/** the light on everything the scene's parts have drawn; safe to call again (a material is taught once) */
export function litBy(L, terrain, engine) {
  const at = (g, o) => g && L.light(g, o); at(terrain.streetKit?.group, { k: .55, up: .16 }); for (const q of terrain.lineside || []) at(q.group, { k: .78, up: .10, wrap: .12, pale: .4 }); at(terrain.placed?.group, { k: .95, up: .055 }); at(terrain.raceDay?.group, { k: .7, up: .1, wrap: .1, pale: .4 }); at(terrain.pursuer?.group, { k: .7, up: .1 }); if (!engine) at(terrain.groundMaterial, { k: .34, up: .06, wrap: .12 });
}
/** the rider's own glow, once a frame */
export function carried(L, cfg, s, p) { const c = cfg.rider; if (!c || !p) return; const t = Math.max(0, Math.min(1, (s - (c.fromM ?? 0)) / 200)); L.pool(p.x, p.z, c.r ?? 7, (c.k ?? .5) * t); }
