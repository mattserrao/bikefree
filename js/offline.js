// Offline park downloads: work out every terrain/imagery tile the 3D world will load along
// a route, and store them in the browser's cache (the service worker serves them offline).
import {
  ROOT_Z, MAX_Z, ROOT_PAD_DEG, splitDistance, tileUrls, makeProjection,
  lonToTileX, latToTileY, tileXToLon, tileYToLat,
} from './world/geo.js';

export const TILE_CACHE = 'bikefree-tiles-v1';
const STATUS_KEY = 'bikefree.offline.v1';

/**
 * Tiles the 3D view needs to ride a route, mirroring the live level-of-detail rules:
 * every tile visited by the quadtree from camera positions every `stepM` metres.
 * @returns {string[]} keys "z/x/y"
 */
export function planRouteTiles(route, stepM = 120) {
  let minLat = Infinity, maxLat = -Infinity, minLon = Infinity, maxLon = -Infinity;
  for (let i = 0; i < route.lat.length; i++) {
    minLat = Math.min(minLat, route.lat[i]); maxLat = Math.max(maxLat, route.lat[i]);
    minLon = Math.min(minLon, route.lon[i]); maxLon = Math.max(maxLon, route.lon[i]);
  }
  const proj = makeProjection((minLat + maxLat) / 2, (minLon + maxLon) / 2);
  const pad = ROOT_PAD_DEG;
  const x0 = Math.floor(lonToTileX(minLon - pad, ROOT_Z)), x1 = Math.floor(lonToTileX(maxLon + pad, ROOT_Z));
  const y0 = Math.floor(latToTileY(maxLat + pad, ROOT_Z)), y1 = Math.floor(latToTileY(minLat - pad, ROOT_Z));
  const bounds = new Map();
  const bound = (z, x, y) => {
    const k = `${z}/${x}/${y}`;
    let b = bounds.get(k);
    if (!b) {
      const nw = proj.toLocal(tileYToLat(y, z), tileXToLon(x, z));
      const se = proj.toLocal(tileYToLat(y + 1, z), tileXToLon(x + 1, z));
      b = { minX: nw.x, maxX: se.x, minZ: nw.z, maxZ: se.z, size: Math.max(se.x - nw.x, se.z - nw.z) };
      bounds.set(k, b);
    }
    return [k, b];
  };
  const keys = new Set();
  const visit = (z, x, y, cx, cz) => {
    const [k, b] = bound(z, x, y);
    keys.add(k);
    const d = Math.hypot(Math.max(b.minX - cx, 0, cx - b.maxX), Math.max(b.minZ - cz, 0, cz - b.maxZ));
    if (z < MAX_Z && d < splitDistance(z, b.size)) {
      for (const [dx, dy] of [[0, 0], [1, 0], [0, 1], [1, 1]]) visit(z + 1, x * 2 + dx, y * 2 + dy, cx, cz);
    }
  };
  const step = Math.max(1, Math.round(stepM / 10));
  for (let i = 0; i < route.lat.length; i += step) {
    const p = proj.toLocal(route.lat[i], route.lon[i]);
    for (let x = x0; x <= x1; x++) for (let y = y0; y <= y1; y++) visit(ROOT_Z, x, y, p.x, p.z);
  }
  return [...keys];
}

/** All URLs for a list of tile keys (`imagery: false`: elevation only, for wireframe routes). */
export function tileKeysToUrls(keys, { imagery = true } = {}) {
  const urls = [];
  for (const k of keys) {
    const [z, x, y] = k.split('/').map(Number);
    const all = tileUrls(z, x, y);
    urls.push(...(imagery ? all : all.slice(0, 1)));   // the elevation tile comes first
  }
  return urls;
}

/**
 * Download URLs into the tile cache, skipping ones already cached.
 * @param {string[]} urls
 * @param {(p:{done:number,total:number,bytes:number,failed:number})=>void} onProgress
 * @param {AbortSignal} [signal]
 */
export async function downloadUrls(urls, onProgress, signal) {
  const cache = await caches.open(TILE_CACHE);
  let done = 0, bytes = 0, failed = 0, i = 0;
  const total = urls.length;
  const worker = async () => {
    while (i < urls.length) {
      if (signal?.aborted) return;
      const url = urls[i++];
      try {
        const hit = await cache.match(url);
        if (hit) {
          bytes += Number(hit.headers.get('content-length')) || 0;
        } else {
          const res = await fetch(url, { mode: 'cors', signal });
          if (res.ok) {
            const blob = await res.clone().blob();
            bytes += blob.size;
            await cache.put(url, res);
          } else if (res.status !== 404) {
            failed++;
          }
        }
      } catch (err) {
        if (signal?.aborted) return;
        failed++;
      }
      done++;
      if (done % 10 === 0 || done === total) onProgress({ done, total, bytes, failed });
    }
  };
  await Promise.all(Array.from({ length: 8 }, worker));
  return { done, total, bytes, failed };
}

export function offlineStatus(id) {
  try { return JSON.parse(localStorage.getItem(STATUS_KEY) || '{}')[id] || null; } catch { return null; }
}

export function setOfflineStatus(id, value) {
  try {
    const all = JSON.parse(localStorage.getItem(STATUS_KEY) || '{}');
    if (value) all[id] = value; else delete all[id];
    localStorage.setItem(STATUS_KEY, JSON.stringify(all));
  } catch { /* storage unavailable */ }
}

/** Register sw.js; `onUpdate(worker)`: [review 27 Nov] A7, a new revision is installed and waiting (watchForUpdate). */
export function registerServiceWorker(log, onUpdate) {
  if (!('serviceWorker' in navigator)) return null;
  const sw = navigator.serviceWorker;
  return sw.register(new URL('../sw.js', import.meta.url), { updateViaCache: 'none' })
    .then((reg) => { if (onUpdate) watchForUpdate(reg, sw, onUpdate); return reg; })
    .catch((err) => { log?.('app', `Offline support unavailable: ${err.message}`, 'debug'); return null; });
}

/**
 * [review 27 Nov] A7: a new revision's worker waits (sw.js no longer skips waiting): call `onReady(worker)` when one is
 * installed and waiting behind the worker that runs this page — at once if there is one already. (The first install,
 * with no worker running the page yet, simply activates: nothing to report.)
 */
export function watchForUpdate(reg, container, onReady) {
  const ready = (w) => { if (w && container.controller) onReady(w); };
  if (reg.waiting) ready(reg.waiting);
  reg.addEventListener('updatefound', () => {
    const w = reg.installing;
    w?.addEventListener('statechange', () => { if (w.state === 'installed') ready(w); });
  });
}

/**
 * [review 27 Nov] A7: let the waiting worker take over. `reload`: reload this tab onto it once it does (the "Reload"
 * button); without, the tab carries on with its own revision's files (sw.js serves it from its old cache) and the
 * next load is the new one. Only a takeover this tab asked for reloads it: another tab's doesn't (it may be mid-ride).
 */
/**
 * Force update (main menu): drop the service workers and every cache of the app's own files (the downloaded offline
 * tiles and the route pictures are kept), then reload from the network with a cache-busting query.
 */
export async function forceUpdate(keep = [TILE_CACHE, 'bikefree-previews-v1']) {
  try { for (const r of await navigator.serviceWorker?.getRegistrations?.() || []) await r.unregister(); } catch { /* none */ }
  try { for (const k of await caches.keys()) if (!keep.includes(k)) await caches.delete(k); } catch { /* no Cache API */ }
  const u = new URL(location.href); u.searchParams.set('fresh', Date.now().toString(36));
  location.replace(u.href);
}

export function applyUpdate(worker, container, reload = null) {
  if (reload) {
    if (worker.state === 'activated') { reload(); return; }
    container.addEventListener('controllerchange', () => reload(), { once: true });
  }
  worker.postMessage({ type: 'skipWaiting' });
}
