// Downloads for the route compiler: height tiles and map data, with a cache, back-off and three map servers in turn. No route id, no repo paths.
export const OVERPASS = ['https://overpass.private.coffee/api/interpreter', 'https://maps.mail.ru/osm/tools/overpass/api/interpreter', 'https://overpass-api.de/api/interpreter'];
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

/**
 * io.bytes(url) → Uint8Array · io.overpass(query) → the parsed answer · io.stats: { bytes, requests, ms, cached }
 * cache: { get(key) → Uint8Array | null, put(key, bytes) } (async), or none. A map server is asked once per query and mirror: never in a loop.
 */
export function makeIo({ fetch = globalThis.fetch, cache = null, log = () => {}, offline = false, offlineMap = false, servers = OVERPASS, parallel = 6 } = {}) {
  const stats = { bytes: 0, requests: 0, ms: 0, cached: 0 };
  let busy = 0; const queue = [];
  const slot = async () => { if (busy >= parallel) await new Promise((r) => queue.push(r)); busy++; };
  const free = () => { busy--; queue.shift()?.(); };
  async function get(key, ask) {
    const had = cache && await cache.get(key);
    if (had) { stats.cached++; return had; }
    if (offline || (offlineMap && key.startsWith('overpass:'))) throw new Error(`Offline, and not in the cache: ${key.slice(0, 90)}`);
    await slot();
    try { const t = Date.now(), b = await ask(); stats.ms += Date.now() - t; stats.bytes += b.length; stats.requests++; if (cache) await cache.put(key, b); return b; } finally { free(); }
  }
  return { stats, log,
    bytes: (url) => get(url, async () => {
      for (let n = 0; ; n++) {
        const r = await fetch(url).catch((e) => ({ ok: false, status: 0, statusText: e.message }));
        if (r.ok) return new Uint8Array(await r.arrayBuffer());
        if (r.status === 404 || r.status === 403 || n >= 2) throw new Error(`Download failed (${r.status || r.statusText}): ${url}`);
        await sleep(800 * (n + 1));
      }
    }),
    /** key: a name for the answer that outlives the question's wording (osm.js corridorKey) */
    overpass: async (query, key = query, size = null) => { const b = await get('overpass:' + key, async () => {
      let last = 'no map server answered';
      for (const ep of servers) {
        const r = await fetch(ep, { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: 'data=' + encodeURIComponent(query) }).catch((e) => ({ ok: false, status: 0, statusText: e.message }));
        if (r.ok) { const b = new Uint8Array(await r.arrayBuffer()); if (b[0] === 0x7b) return b; last = 'the map server sent no data'; }   // ("{": JSON; an HTML page is a refusal)
        else last = `the map server refused (${r.status || r.statusText})`;
        log(`${ep}: ${last}`); await sleep(1500);
      }
      throw new Error(`Map data could not be fetched: ${last}. Try again in a few minutes.`);
    }); size?.(b); return JSON.parse(new TextDecoder().decode(b)); } };
}
