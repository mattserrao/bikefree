#!/usr/bin/env node
// "Build the world" in the real app (headless Chrome): upload a benchmark line as a GPX, build it, start a demo ride, and see that the new engine draws it from the
// compiled scene. Saves a still to tools/snapshots/compiler/. Exits 1 on a failure.
//   node tools/compiler/app_check.mjs [mosel]
// The map server is asked once per line: its answer is kept in tools/.cache/compiler and served from there on later runs.
import fs from 'node:fs'; import crypto from 'node:crypto';
import { serve, findChrome } from '../lib/harness.mjs';
import { ROOT } from './node_io.mjs';
const id = process.argv[2] || 'mosel', OUT = `${ROOT}/tools/snapshots/compiler`; fs.mkdirSync(OUT, { recursive: true }); fs.mkdirSync(`${ROOT}/tools/.cache/compiler`, { recursive: true });
const L = JSON.parse(fs.readFileSync(`${ROOT}/tools/compiler/benchmark/${id}.json`)), gpx = `${OUT}/${id}.gpx`;
fs.writeFileSync(gpx, `<?xml version="1.0"?><gpx version="1.1"><trk><name>${L.name.replace(/[<&]/g, '')}</name><trkseg>${L.line.map((p) => `<trkpt lat="${p[0]}" lon="${p[1]}"/>`).join('')}</trkseg></trk></gpx>`);
const { server } = await serve(ROOT), base = `http://127.0.0.1:${server.address().port}`, { chromium } = await import('playwright-core');
const browser = await chromium.launch({ executablePath: findChrome(), args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--no-sandbox'], proxy: process.env.HTTPS_PROXY ? { server: process.env.HTTPS_PROXY, bypass: '127.0.0.1,localhost' } : undefined });
const ctx = await browser.newContext({ viewport: { width: 1280, height: 720 }, serviceWorkers: 'block' }), page = await ctx.newPage(); page.setDefaultTimeout(+process.env.WAIT || 240000);
await ctx.route(/\/api\/interpreter/, async (route) => {
  const f = `${ROOT}/tools/.cache/compiler/app-${crypto.createHash('sha1').update(route.request().postData() || '').digest('hex')}.json`;
  console.log('map question', (route.request().postData() || '').length, 'chars', fs.existsSync(f) ? '(kept answer)' : '(asking the server)');
  if (fs.existsSync(f)) return route.fulfill({ status: 200, contentType: 'application/json', body: fs.readFileSync(f) });
  try { const r = await route.fetch({ timeout: 170000 }); const body = await r.body(); if (r.ok() && body[0] === 0x7b) fs.writeFileSync(f, body); return route.fulfill({ response: r, body }); } catch (e) { return route.abort(); }
});
const errors = [], fail = []; page.on('pageerror', (e) => errors.push((e.stack || e.message).split('\n').slice(0, 3).join(' | '))); page.on('console', (m) => { if (m.type() === 'error' && !/404|Failed to load resource/.test(m.text())) errors.push(m.text().slice(0, 300)); });
if (process.env.NOAHEAD) await ctx.addInitScript(() => { try { localStorage.setItem('bikefree.buildAhead', '0'); } catch { /* */ } });
page.on('console', (m) => { if (process.env.VERBOSE && /3d\]|\[app\]/.test(m.text())) console.log('  app:', m.text().slice(0, 260)); });
await page.goto(`${base}/index.html`); await page.locator('.ride-tab[data-mode="route"]').evaluate((b) => b.click());
await page.setInputFiles('#gpxFile', gpx); console.log('uploaded');
await page.waitForFunction(async () => /^route-/.test((await import('/js/app/routes-menu.js')).selectedRouteId), null, { polling: 300 });
await page.waitForFunction(() => !document.getElementById('routeBuild').hidden, null, { polling: 300, timeout: 20000 }).catch(() => {});
const shown = await page.evaluate(() => ({ build: !document.getElementById('routeBuild').hidden, text: document.getElementById('buildStatus').textContent }));
console.log('picked', JSON.stringify(shown)); if (!shown.build) fail.push('no "Build the world" button for the uploaded route');
// --ahead: the build is not asked for: the ride starts in the plain world and the world must arrive by itself, the same ride going on in it
if (process.argv.includes('--ahead')) {
  await page.locator('#demoBtn').evaluate((b) => b.click()); await page.locator('#startBtn').evaluate((b) => b.click());
  for (let i = 0; i < 10 && !(await page.evaluate(() => !document.getElementById('rideScreen').hidden)); i++) { await page.waitForTimeout(3000); await page.locator('#startBtn').evaluate((b) => b.click()); }   // (the route's preview may still be loading at the first press)
  console.log('start', JSON.stringify(await page.evaluate(() => ({ ride: !document.getElementById('rideScreen').hidden, setup: !document.getElementById('setup').hidden, startDisabled: document.getElementById('startBtn').disabled, startText: document.getElementById('startBtn').textContent.trim(), bf: Object.keys(window.bikefree || {}).length }))), errors.slice(0, 3).join(' || '));
  for (let i = 0; i < (process.env.NOAHEAD ? 6 : 24); i++) { const st = await page.evaluate(() => ({ running: window.bikefree?.session?.running, held: window.bikefree?.session?.held, load: !document.getElementById('loadScreen').hidden, loadText: document.getElementById('loadScreen').innerText.slice(0, 90).replace(/\n/g, ' '), world: window.bikefree?.world?.constructor?.name, compiled: !!window.bikefree?.session?.route?.scene?.compiled })); console.log(i * 10, JSON.stringify(st)); if (st.running && !st.load) break; await page.waitForTimeout(10000); }
  const before = await page.evaluate(() => ({ world: window.bikefree.world.constructor.name, scene: !!window.bikefree.session.route.scene?.compiled, total: Math.round(window.bikefree.session.route.total) })); console.log('riding', JSON.stringify(before));
  const t1 = Date.now(); await page.waitForFunction(() => !!window.bikefree.session.route.scene?.compiled && document.getElementById('loadScreen').hidden && window.bikefree.world?.engine, null, { polling: 1000, timeout: 400000 });
  await page.waitForTimeout(8000);
  const after = await page.evaluate(() => { const s = window.bikefree.session; return { world: window.bikefree.world.constructor.name, scene: !!s.route.scene?.compiled, total: Math.round(s.route.total), pos: Math.round(s.routePos), ridden: Math.round(s.distanceM), running: s.running, held: s.held }; });
  console.log(`the world arrived after ${((Date.now() - t1) / 1000).toFixed(0)} s of riding`, JSON.stringify(after)); if (process.env.SHOT) await page.screenshot({ path: process.env.SHOT, type: 'jpeg', quality: 80 });
  if (!after.scene || after.world !== 'EngineWorld') fail.push('the world did not arrive'); if (before.scene) console.log('(the world was ready before the first look: the plain world showed only while loading)'); if (after.ridden < 50 || Math.abs(after.pos / after.total - after.ridden / before.total) > .02) fail.push('the ride did not go on at the same place');
  if (errors.length) console.log('errors:', errors.slice(0, 5).join(' || ')); console.log(fail.length ? 'FAIL ' + fail.join('; ') : 'ok'); await browser.close(); process.exit(fail.length ? 1 : 0);
}
const t0 = Date.now(); await page.evaluate(() => document.getElementById('routeBuild').click());
await page.waitForFunction(() => /Built for this route|Not built/.test(document.getElementById('buildStatus').textContent), null, { polling: 500 });
const status = await page.evaluate(() => document.getElementById('buildStatus').textContent); console.log(`${id}: ${((Date.now() - t0) / 1000).toFixed(0)} s · ${status.slice(0, 200)}`);
if (!/Built for this route/.test(status)) fail.push('the build failed: ' + status);
else {
  const race = process.argv.includes('--race'); await page.locator('#demoBtn').evaluate((b) => b.click());
  // (a bot race on the uploaded route: started as the Races view starts one; it must be in that view's list too)
  if (race) { const listed = await page.evaluate(async () => { const id = (await import('/js/app/routes-menu.js')).selectedRouteId, inList = (await import('/js/app/route-browser.js')).routeFacts().some((f) => f.id === id || f.item?.id === id); (await import('/js/app/races-view.js')).startRaceOn(id); return inList; }); console.log('in the Races list:', listed); if (!listed) fail.push('the uploaded route is not in the Races list'); }
  else await page.locator('#startBtn').evaluate((b) => b.click());
  await page.waitForFunction(() => window.bikefree?.session?.running && document.getElementById('loadScreen').hidden, null, { polling: 500 });
  const creditShown = await page.evaluate(() => !!document.getElementById('rideCredit'));
  await page.waitForTimeout(25000);
  const w = await page.evaluate(() => { const w = window.bikefree.world, r = window.bikefree.session.route; return { world: w.constructor.name, engine: !!w.engine, ownKeys: Object.keys(w.own || {}).join(','), scene: !!r.scene?.compiled, region: r.scene?.compiled?.region, credit: document.body.innerText.includes('OpenStreetMap') }; });
  if (race) { const r = await page.evaluate(async () => { const m = await import('/js/app/race-ui.js'), R = m.currentRace(); return { on: !!R, riders: R?.riders?.length ?? R?.field?.riders?.length ?? R?.bots?.length ?? null, raceable: m.raceable(window.bikefree.session.route) }; }); console.log('race', JSON.stringify(r)); if (!r.on || !r.raceable) fail.push('no race on the uploaded route'); }
  w.credit = w.credit || creditShown; console.log(JSON.stringify(w));
  if (w.world !== 'EngineWorld') fail.push(`drawn by ${w.world}, not the new engine`); if (!w.scene) fail.push('the ride has no compiled scene');
  await page.screenshot({ path: `${OUT}/app-${id}.jpg`, type: 'jpeg', quality: 85 });
}
for (const e of errors.slice(0, 6)) console.log('[page]', e); if (errors.length) fail.push(`${errors.length} page errors`);
await browser.close(); server.close(); console.log(fail.length ? 'FAIL: ' + fail.join('; ') : 'ok'); process.exit(fail.length ? 1 : 0);
