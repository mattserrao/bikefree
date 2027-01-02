// The route compiler in a worker: the app posts { input } and gets { step, fraction } while it builds, then { built } or { fail, keepPlain, report }.
// The big arrays of the world are moved, not copied. (A module worker: new Worker(new URL('./worker.js', import.meta.url), { type: 'module' }).)
import { compile, webRegions } from './index.js';
import { makeIo } from './io.js';
import { hash as hashOf } from './geo.js';

// the map's answer is kept for a week in the browser's cache (a POST is never cached by the browser itself): a second build, or a rebuild, asks no map server
const WEEK = 7 * 864e5, mapCache = { async get(k) { if (!k.startsWith('overpass:') || !self.caches) return null; try { const c = await caches.open('bf-compiler-map'), r = await c.match('https://compiler.invalid/' + encodeURIComponent(k.length + '-' + hashOf(k))); if (!r || Date.now() - +r.headers.get('x-at') > WEEK) return null; return new Uint8Array(await r.arrayBuffer()); } catch { return null; } },
  async put(k, b) { if (!k.startsWith('overpass:') || !self.caches) return; try { const c = await caches.open('bf-compiler-map'); await c.put('https://compiler.invalid/' + encodeURIComponent(k.length + '-' + hashOf(k)), new Response(b, { headers: { 'x-at': String(Date.now()) } })); } catch { /* no room: the next build asks again */ } } };
let peak = 0;
const mem = () => { const m = self.performance?.memory?.usedJSHeapSize; if (m && m > peak) peak = m; };
self.onmessage = async (ev) => {
  const { input, mirrors } = ev.data, io = makeIo({ cache: mapCache, ...(mirrors ? { servers: mirrors } : {}) }), watch = setInterval(mem, 100); peak = 0; mem();
  try {
    const built = await compile(input, { io, regions: webRegions, onStep: (step, fraction) => { mem(); self.postMessage({ step, fraction }); } });
    mem(); built.report.peakHeapBytes = peak || null; built.report.download = { ...built.report.download, ...io.stats };
    const { recipe, gpx, scene, grid, places, far, report } = built, move = [grid.coarse.h.buffer, grid.fine.h.buffer, places.landcover.h.buffer].filter((b, i, a) => a.indexOf(b) === i);
    self.postMessage({ built: { recipe, gpx, scene, grid, places, far, report } }, move);
  } catch (e) { self.postMessage({ fail: e.message || String(e), keepPlain: !!e.keepPlain, report: e.report || null }); } finally { clearInterval(watch); }
};
