#!/usr/bin/env node
// The ride's own photo in the app (headless Chrome, a demo ride): rides past each named view, ends the ride and looks at the summary.
//   node tools/ride_photo_check.mjs --route pghoakland --at 1200,10780 --out <folder> [--size 1280x720] [--quality balanced] [--engine new]
import { mkdirSync, writeFileSync } from 'node:fs'; import { join, dirname } from 'node:path'; import { fileURLToPath } from 'node:url';
import { serve, findChrome } from './lib/harness.mjs';
const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..'), arg = (k, d) => (process.argv.includes(k) ? process.argv[process.argv.indexOf(k) + 1] : d);
const id = arg('--route', 'pghoakland'), ridden = +arg('--ridden', 0), at = arg('--at', '1200').split(',').map(Number), out = arg('--out', 'tools/snapshots'), [width, height] = arg('--size', '1280x720').split('x').map(Number); mkdirSync(out, { recursive: true });
const { server } = await serve(ROOT), { chromium } = await import('playwright-core'), browser = await chromium.launch({ executablePath: findChrome(), args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await (await browser.newContext({ viewport: { width, height }, serviceWorkers: 'block', acceptDownloads: true })).newPage(); page.setDefaultTimeout(600000);
const fails = [], ok = (c, m) => { console.log(`${c ? 'ok  ' : 'FAIL'} ${m}`); if (!c) fails.push(m); }, errors = []; page.on('pageerror', (e) => errors.push(e.message));
await page.addInitScript((q) => { const k = 'bikefree.settings.v1', s = JSON.parse(localStorage.getItem(k) || '{}'); localStorage.setItem(k, JSON.stringify({ ...s, worldQuality: q })); }, arg('--quality', 'balanced'));
await page.goto(`http://127.0.0.1:${server.address().port}/index.html?engine=${arg('--engine', 'new')}`); await page.waitForTimeout(2500); await page.evaluate(() => document.querySelector('#demoBtn').click());
await page.evaluate(async (r) => { const M = await import('/js/app/routes-menu.js'), L = await import('/js/app/route-loading.js'), O = await import('/js/app/route-options.js'); O.showPane('route'); M.setSelectedRouteId(r); await L.previewSelectedRoute(); (await import('/js/app/ride-screen.js')).startRide(); }, `builtin-park-${id}`);
await page.waitForFunction(() => window.bikefree?.world && document.getElementById('loadScreen').hidden, null, { polling: 500 });
console.log(`${await page.evaluate(() => `${window.bikefree.session.route.name}, ${window.bikefree.world.constructor.name}`)}`);
const taken = () => page.evaluate(async () => { const p = (await import('/js/app/ride-photo.js')).ridePhoto(); return p && { spot: p.spot, name: p.name, kb: Math.round(p.blob.size / 1024), rank: p.rank }; });
for (const m of at) {
  const v = 8.3, go = (d, sp) => page.evaluate(({ d, sp }) => { const { session } = window.bikefree; session.routeOffset = session.distanceM + session.routeStart - d; session.demoSpeedMps = sp; if (!session.running) session.start(); }, { d, sp });
  if (ridden) await page.evaluate((r) => { const { session } = window.bikefree, d = r - session.distanceM; if (d > 0) { session.distanceM += d; session.routeOffset -= d; } }, ridden);
  await go(m - 45, 0); await page.waitForTimeout(12000); await go(m - 45, v);
  await page.waitForFunction((d) => { const { session } = window.bikefree, q = session.routePos, T = session.route.total; return d > T ? q > d - T + 6 && q < 900 : q > d + 6; }, m, { polling: 100 }); await page.waitForTimeout(1200); console.log(`past ${m} m:`, JSON.stringify(await taken()));
}
const p = await taken(); ok(p && p.kb > 30, 'a photo was taken');
await page.evaluate(async () => (await import('/js/app/summary.js')).openSummary('Ride summary')); await page.waitForTimeout(1500);
ok(await page.isVisible('#sumPhoto img'), 'the summary shows it'); await page.screenshot({ path: join(out, `${id}-summary.png`) });
const [dl] = await Promise.all([page.waitForEvent('download', { timeout: 30000 }), page.click('#sumPhoto [data-p=save]')]); ok(dl.suggestedFilename() === p.name, `Save photo gives ${dl.suggestedFilename()}`); await dl.saveAs(join(out, `${id}-${p.rank}.jpg`));
ok(!errors.length, `no page errors ${errors.slice(0, 2).join(' | ')}`); await browser.close(); server.close(); process.exit(fails.length ? 1 : 0);
