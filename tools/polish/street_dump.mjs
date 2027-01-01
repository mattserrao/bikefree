// The street things a route has set down and the buildings of its map, out of the running world, for street_check.py. [toolbox review, 1 Jan 2027]
//   node tools/polish/street_dump.mjs kyoto out.json [--q high] [--wait 600]      (a headless Chrome; without a graphics card some minutes; --wait: seconds it may take to load. Quality low sets down fewer things)
// { id, things: [[asset, x, y, z, rot, scale, s, lat, avenue's height or -999, land's height]], b: [{ p: [[x, z], …] }] }     s: the ride's metre and lat: metres to its right (left: below 0), -1 and 999 when the road is not near
import { writeFileSync } from 'node:fs'; import { fileURLToPath } from 'node:url'; import { serve, findChrome } from '../lib/harness.mjs';

/** Runs in the page (tools/showcase/route.html): window.w is the world, w.terrain what it has built. */
export function readStreet(id) {
  const T = window.w.terrain, A = T.avenue, K = T.streetKit, dist = T.route.dist, r2 = (v) => Math.round(v * 100) / 100, r3 = (v) => Math.round(v * 1000) / 1000; if (!K) return { id, things: [], b: [] };
  const by = (x, z) => { const a = A?.road(x, z); if (a) return [a.s, a.lat]; const n = T.index.nearest(x, z, 60); if (!n) return [-1, 999]; const s = dist[n.i], f = T.landscape.frameAt(s); return [s, (z - f.z) * f.fx - (x - f.x) * f.fz]; };
  const things = K.items.map((q) => { const [s, lat] = by(q.x, q.z); return [q.asset, r3(q.x), r3(q.y), r3(q.z), r2(q.rot || 0), q.scale || 1, r2(s), r2(lat), r3(A?.groundAt(q.x, q.z) ?? -999), r3(T.landscape.heightAt(q.x, q.z))]; });
  const b = (T.footprintPlan?.buildings || []).filter((q) => q.pts?.length > 2).map((q) => ({ p: q.pts.map(([x, z]) => [r2(x), r2(z)]) }));
  for (const h of T.homePlace || []) b.push({ p: [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([i, j]) => [r2(h.x - h.fz * i * h.w / 2 + h.fx * j * h.d / 2), r2(h.z + h.fx * i * h.w / 2 + h.fz * j * h.d / 2)]) });      // (the houses of "homes" stand in place of the map's)
  return { id, things, b };
}

if (process.argv[1] && fileURLToPath(import.meta.url).endsWith(process.argv[1].split('/').pop())) {
  const a = process.argv.slice(2), opt = (k, d) => { const i = a.indexOf(k); return i < 0 ? d : a.splice(i, 2)[1]; }, q = opt('--q', 'high'), wait = +opt('--wait', 600) * 1000, [id, out] = a;
  if (!id || !out) { console.error('node tools/polish/street_dump.mjs <route> <out.json> [--q high] [--wait 600]'); process.exit(2); }
  const { chromium } = await import('playwright-core'), { server } = await serve(fileURLToPath(new URL('../../', import.meta.url))), t0 = Date.now(), took = () => `${Math.round((Date.now() - t0) / 1000)} s`; let b = null;
  try {
    b = await chromium.launch({ executablePath: findChrome(), args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--no-sandbox'] }); const p = await b.newPage({ viewport: { width: 320, height: 180 } }); p.setDefaultTimeout(wait);
    p.on('pageerror', (e) => console.error('[page]', e.stack?.slice(0, 500))); await p.goto(`http://127.0.0.1:${server.address().port}/tools/showcase/route.html?route=${id}&q=${q}&look=own&s=60`); await p.waitForFunction('window.viewerReady', null, { polling: 1000 });
    const d = await p.evaluate(readStreet, id); writeFileSync(out, JSON.stringify(d)); console.log(`${id}: ${d.things.length} street things, ${d.b.length} buildings, ${took()}`);
  } catch (e) { console.error(`${id}: ${e.message.slice(0, 300)} (${took()})`); process.exitCode = 1; } finally { await b?.close(); server.close(); }
}
