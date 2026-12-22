// The routes' own touches in the engine, on top of what each scene says (place.js): look (light), ground, under (what grows),
// rockKind, green, road. Every scenic route rides in it, but the ones named in CLASSIC_ONLY.
export const ENGINE_ROUTES = {
  uyuni: { ground: { turf: '#d8d2c4', dry: '#d2c9b6', soil: '#cfc8ba', rock: '#8d6a52', green: 0, salt: 1, beach: 0 }, under: { grass: 0, sage: 0, shrub: 0, flower: 0, stones: 0 } },
};
/** Not redrawn: a city by night-and-day hand work of its own. */
export const CLASSIC_ONLY = new Set(['osnabrueck']);
/** Whether this ride is drawn by the engine: on computers, unless the rider chose Classic (Settings, the pause menu, or ?engine=classic). */
export function engineFor(route, settings) {
  const id = route?.id, ask = (() => { try { return new URLSearchParams(globalThis.location?.search || '').get('engine'); } catch { return null; } })(), ua = globalThis.navigator?.userAgent || '', phone = /iPhone|iPad|iPod|Android|Mobile/.test(ua) || (/Macintosh/.test(ua) && (globalThis.navigator?.maxTouchPoints || 0) > 1);
  if (!id || CLASSIC_ONLY.has(id) || !(route.sceneUrl || route.scene)) return false; if (ask === 'classic') return false; if (ask === 'new') return true;
  return !phone && settings?.engine !== 'classic';
}
