// The routes the engine draws, and each one's own touches on top of what its scene says (place.js). A route not listed here
// rides in its classic world. done: 2 finished · 1 a good first version.
export const ENGINE_ROUTES = {
  amalfi: { done: 1 },
};
/** Whether this ride is drawn by the engine: on computers, unless the rider chose Classic (Settings, the pause menu, or ?engine=classic). */
export function engineFor(route, settings) {
  const id = route?.id, ask = (() => { try { return new URLSearchParams(globalThis.location?.search || '').get('engine'); } catch { return null; } })(), ua = globalThis.navigator?.userAgent || '', phone = /iPhone|iPad|iPod|Android|Mobile/.test(ua) || (/Macintosh/.test(ua) && (globalThis.navigator?.maxTouchPoints || 0) > 1);
  if (!ENGINE_ROUTES[id] && ask !== 'force') return false; if (ask === 'classic') return false; if (ask === 'new' || ask === 'force') return true;
  return !phone && settings?.engine !== 'classic';
}
