#!/usr/bin/env node
// How long a route takes from Start to the first pedal stroke, in the real app, and where the time goes.
//   node tools/perf/load_route.mjs stelvio [amalfi …] [--q high] [--engine new|classic] [--size 480x270] [--net 50] (Mbit/s, 30 ms; off without)
//        [--ride 20] (then ride that many seconds and profile the frames' own work) [--top 25] [--json out.json] [--root <another checkout>]
// The machine has no graphics card, so drawing is slow and swells the wall-clock times: compare two versions on the same machine
// (--root), and read the page's own work ("busy", by function) rather than the seconds.
import { writeFile } from 'node:fs/promises'; import { resolve, dirname, join } from 'node:path'; import { fileURLToPath } from 'node:url';
import { serve, findChrome } from '../lib/harness.mjs'; import { busy, say } from './profile.mjs';
const A = process.argv.slice(2), opt = (k, d) => { const i = A.indexOf(k); return i < 0 ? d : A.splice(i, 2)[1]; };
const root = resolve(opt('--root', join(dirname(fileURLToPath(import.meta.url)), '..', '..'))), q = opt('--q', 'high'), engine = opt('--engine', 'new'), [W, H] = opt('--size', '480x270').split('x').map(Number), net = +opt('--net', 0), rideS = +opt('--ride', 0), top = +opt('--top', 25), out = opt('--json', null), wait = +opt('--wait', 240) * 1000;
const { chromium } = await import('playwright-core'), { server, base } = await serve(root, { gzip: true, cacheControl: 'max-age=600' }), results = {};
const url = base || `http://127.0.0.1:${server.address().port}`;
for (const id of A) {
  const b = await chromium.launch({ executablePath: findChrome(), args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--no-sandbox', '--mute-audio'] });
  try {
    const p = await (await b.newContext({ viewport: { width: W, height: H }, serviceWorkers: 'block' })).newPage(), c = await p.context().newCDPSession(p); p.setDefaultTimeout(wait);
    p.on('pageerror', (e) => console.log('  [page]', e.message.slice(0, 300))); p.on('console', (m) => { if (m.type() === 'error' && !/404|ERR_/.test(m.text())) console.log('  [error]', m.text().slice(0, 300)); });
    await p.addInitScript(({ q }) => { try { const k = 'bikefree.settings.v1', s = JSON.parse(localStorage.getItem(k) || '{}'); localStorage.setItem(k, JSON.stringify({ ...s, worldQuality: q })); } catch { /* */ } }, { q });
    await c.send('Network.enable'); if (net) await c.send('Network.emulateNetworkConditions', { offline: false, latency: 30, downloadThroughput: net * 125000, uploadThroughput: net * 25000 });
    let bytes = 0, files = 0, got = []; const named = new Map(); c.on('Network.requestWillBeSent', (e) => named.set(e.requestId, e.request.url.replace(url, ''))); c.on('Network.loadingFinished', (e) => { bytes += e.encodedDataLength; files++; got.push([named.get(e.requestId) || '?', Math.round(e.encodedDataLength / 1000)]); });
    await p.goto(`${url}/index.html?engine=${engine}&shaderErrors=0`); await p.waitForFunction(() => window.bikefree); await p.waitForTimeout(4000); const menu = { bytes, files }; bytes = files = 0;
    await p.evaluate(async (id) => { const m = await import('/js/app/routes-menu.js'), o = await import('/js/app/route-options.js'), it = m.routeItems.find((r) => r.routeId === id || r.id === id || r.id === `builtin-park-${id}`); if (!it) throw new Error(`no route ${id}`); document.querySelector('.ride-tab[data-mode="route"]')?.click(); const l = await import('/js/app/route-loading.js'); m.setSelectedRouteId(it.id); l.setRoutePicked(true); await l.previewSelectedRoute(); void o; }, id);
    await p.waitForTimeout(+(process.env.LOOKS || 3000)); const chosen = { bytes, files }; bytes = files = 0; got = [];   // (someone looks at the route before pressing Start)
    await c.send('Profiler.enable'); await c.send('Profiler.setSamplingInterval', { interval: 500 }); await c.send('Profiler.start');
    await p.evaluate(() => { document.querySelector('#demoBtn').click(); const T = window.__t = { t0: performance.now(), steps: {}, long: [] }; try { new PerformanceObserver((l) => { for (const e of l.getEntries()) T.long.push(Math.round(e.duration)); }).observe({ type: 'longtask' }); } catch { /* */ } document.querySelector('#startBtn').click(); const poll = setInterval(() => { const w = window.bikefree.world, n = Math.round(performance.now() - T.t0); if (w && !T.steps.world) T.steps.world = n; for (const s of w?.readiness?.().steps || []) if (s.done && !T.steps[s.key]) T.steps[s.key] = n; if (document.getElementById('loadScreen').hidden) { T.steps.riding = n; clearInterval(poll); } }, 50); });
    await p.waitForFunction(() => window.__t.steps.riding, null, { polling: 200 }); const load = busy((await c.send('Profiler.stop')).profile, top), T = await p.evaluate(() => ({ ...window.__t.steps, longest: Math.max(0, ...window.__t.long), long: window.__t.long.reduce((a, x) => a + x, 0), heapMB: Math.round(performance.memory.usedJSHeapSize / 1048576), kind: window.bikefree.world?.constructor.name, q: window.bikefree.world?.qualityKey }));
    console.log(`${id}: ${JSON.stringify(T)}\n  downloaded: menu ${menu.files} files ${(menu.bytes / 1e6).toFixed(2)} MB, chosen ${chosen.files} / ${(chosen.bytes / 1e6).toFixed(2)} MB, start ${files} / ${(bytes / 1e6).toFixed(2)} MB`); console.log(`  biggest (KB): ${got.sort((x, y) => y[1] - x[1]).slice(0, 40).map(([u, k]) => `${u} ${k}`).join(' · ')}`); say('load', load); const one = results[id] = { ...T, menu, chosen, start: { files, bytes }, load };
    if (rideS) { await p.evaluate(() => { window.__f0 = window.bikefree.world._drawn2 || 0; }); await c.send('Profiler.start'); await p.waitForTimeout(rideS * 1000); one.ride = busy((await c.send('Profiler.stop')).profile, top); const n = await p.evaluate(() => (window.bikefree.world._drawn2 || 0) - window.__f0); one.frames = n; say(`ride, ${n} frames (${(one.ride.sum / Math.max(1, n)).toFixed(1)} ms each)`, one.ride); }
  } catch (e) { console.log(`${id}: ${e.message.split('\n')[0]}`); } finally { await b.close(); }
  if (out) await writeFile(out, JSON.stringify(results, null, 1));
}
server.close();
