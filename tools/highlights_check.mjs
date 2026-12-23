#!/usr/bin/env node
// The snow between two highlights, in the app (headless Chrome, a demo ride): puts the rider ~8 s before each cut of a
// highlights route and rides through it. Reports, for each: how much of the land was ready, how long the view stayed white,
// the longest frame once it had cleared, the distance, climb and saved position across it. Exits 1 on a failure.
//   node tools/highlights_check.mjs [--route pghhighlights] [--out folder for stills] [--quality balanced] [--size 640x360]
import { mkdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { serve, findChrome } from './lib/harness.mjs';
const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const arg = (k, d) => (process.argv.includes(k) ? process.argv[process.argv.indexOf(k) + 1] : d);
const out = arg('--out', null), [width, height] = arg('--size', '640x360').split('x').map(Number); if (out) mkdirSync(out, { recursive: true });
const { server } = await serve(ROOT), base = `http://127.0.0.1:${server.address().port}`;
const { chromium } = await import('playwright-core');
const browser = await chromium.launch({ executablePath: findChrome(), args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await (await browser.newContext({ viewport: { width, height }, serviceWorkers: 'block' })).newPage(); page.setDefaultTimeout(900000);
const errors = [], fails = [], ok = (c, m) => { console.log(`${c ? 'ok  ' : 'FAIL'} ${m}`); if (!c) fails.push(m); };
page.on('pageerror', (e) => errors.push((e.stack || e.message).split('\n').slice(0, 3).join(' | ')));
await page.addInitScript((q) => { const k = 'bikefree.settings.v1', s = JSON.parse(localStorage.getItem(k) || '{}'); localStorage.setItem(k, JSON.stringify({ ...s, worldQuality: q })); }, arg('--quality', 'balanced'));
await page.goto(`${base}/index.html?engine=${arg('--engine', 'new')}`); await page.waitForTimeout(2500);
await page.evaluate(() => document.querySelector('#demoBtn').click());
const t0 = Date.now();
await page.evaluate(async (id) => {
  const M = await import('/js/app/routes-menu.js'), L = await import('/js/app/route-loading.js'), O = await import('/js/app/route-options.js');
  O.showPane('route'); M.setSelectedRouteId(id); await L.previewSelectedRoute(); (await import('/js/app/ride-screen.js')).startRide();
}, `builtin-park-${arg('--route', 'pghhighlights')}`);
await page.waitForFunction(() => window.bikefree?.world && document.getElementById('loadScreen').hidden, null, { polling: 500 });
const info = await page.evaluate(() => { const r = window.bikefree.session.route; return { name: r.name, km: r.total / 1000, climb: r.ascent, pieces: r.pieces, world: window.bikefree.world.constructor.name }; });
console.log(`${info.name}: ${info.km.toFixed(2)} km, ${Math.round(info.climb)} m, drawn by ${info.world}, loaded in ${((Date.now() - t0) / 1000).toFixed(0)} s`);
const shot = async (n) => { if (out) await page.screenshot({ path: join(out, `${n}.jpg`), type: 'jpeg', quality: 85 }); };
const V = 8.33;
for (let k = 1; k < info.pieces.length; k++) {
  const p = info.pieces[k];
  await page.evaluate(({ at, v }) => { const { session } = window.bikefree; session.routeOffset = session.distanceM + session.routeStart - at; session.demoSpeedMps = v; if (!session.running) session.start(); }, { at: p.at - 260, v: 0 });
  // (this machine draws slowly: held here until the land over there is worked out, as 30 s of riding would)
  await page.waitForFunction(() => { const l = window.bikefree.world.land; return !l || (l.soon && l.fetched >= 1) || (!l.soon); }, null, { polling: 500, timeout: 240000 }).catch(() => {});
  const fetched = await page.evaluate(() => { const l = window.bikefree.world.land; return l?.soon ? `${Math.round(l.fetched * 100)} % of ${l.soon.want.size} tiles` : 'near by'; });
  await page.evaluate(({ at, v }) => {
    const { session, world } = window.bikefree; session.routeOffset = session.distanceM + session.routeStart - at; session.demoSpeedMps = v; if (!session.running) session.start();
    const S = window.__snow = { ele0: session.elevGainM, log: [], frames: [] }; let last = performance.now();
    const tick = (t) => { if (window.__snow !== S) return; S.frames.push([t, t - last]); last = t; const on = document.querySelector('.snow-jump')?.classList.contains('on') || false; if (on !== S.on) { S.on = on; S.log.push({ t, on, pos: session.routePos, s: world.s }); } requestAnimationFrame(tick); }; requestAnimationFrame(tick);
  }, { at: p.at - 70, v: V });
  await page.waitForFunction(() => window.__snow.log.some((l) => l.on), null, { polling: 50 });
  await page.waitForFunction((at) => window.bikefree.session.routePos >= at, p.at, { polling: 50 });
  await shot(`${k}-white`);
  await page.waitForFunction(() => { const L = window.__snow.log; return L.length > 1 && !L.at(-1).on && L.some((l) => l.on); }, null, { polling: 50 });
  await page.waitForTimeout(1600); await shot(`${k}-after`);
  const r = await page.evaluate(async () => { const { session, world } = window.bikefree, S = window.__snow, { routeAt } = await import('/js/gpx.js'), a = S.log.findLast((l) => l.on), b = S.log.at(-1); window.__snow = null; const q = routeAt(session.route, session.routePos);
    return { whiteS: (b.t - a.t) / 1000, pos0: a.pos, pos: session.routePos, s: world.s, up: session.elevGainM - S.ele0, worst: Math.max(...S.frames.filter(([t]) => t > b.t + 300).map(([, d]) => d)), usual: S.frames.map(([, d]) => d).sort((x, y) => x - y)[S.frames.length >> 1], lat: q.lat, lon: q.lon, ring: world.land?.ring, cam: Math.hypot(world.camera.position.x - world.rider.group.position.x, world.camera.position.z - world.rider.group.position.z) }; });
  console.log(`cut ${k}: ${Math.round(p.from)} m of the long lap; land ahead ${fetched}; white ${r.whiteS.toFixed(1)} s; then worst frame ${Math.round(r.worst)} ms (usual here ${Math.round(r.usual)} ms)`);
  ok(Math.abs(r.s - (p.from + r.pos - p.at)) < 12, `  drawn where the ride is (${Math.round(r.s)})`);
  ok(r.up < 4, `  no climbing counted for the step in height (${r.up.toFixed(1)} m)`);
  ok(r.cam < 30, `  the camera came along (${r.cam.toFixed(0)} m behind)`);
}
if (errors.length) { console.log(errors.slice(0, 6).join('\n')); fails.push('page errors'); }
await browser.close(); server.close(); process.exit(fails.length ? 1 : 0);
