#!/usr/bin/env node
// [mobile load, 12 Dec 2026] Does a map load on a phone? Phones close a tab that uses too much memory, and the page
// comes back on the main menu ("loading a map shows progress, then quits back to the main menu"). This loads a route
// the way a phone does — an iPhone's user agent, a touch screen, a 844 × 390 window at 3×, so the app picks the Low tier —
// with the page's JavaScript heap capped (default 600 MB, roughly what a phone allows a tab before it is closed), and
// reports whether the page survived, the renderer process's peak memory (VmHWM) and the heap once the ride is going.
//
//   node tools/phone_memory_check.mjs [route-id] [--map <legacy map>] [--heap 600] [--budget 1300]
//   node tools/phone_memory_check.mjs lv-loop                       (Côte des Brumes, the main menu's map)
//   node tools/phone_memory_check.mjs skan-lakeshore --map skan      (a legacy map: Legacy maps → its card)
//   node tools/phone_memory_check.mjs --scene km18                   ([km18, 12 Dec] a scene route: Legacy maps → its pin or bubble)
//
// Exits 1 if the page crashed or the renderer's peak is over --budget MB. Linux only (reads /proc). Software GL: slow.
import { execSync } from 'node:child_process';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { serve, findChrome } from './lib/harness.mjs';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const argv = process.argv.slice(2), opt = (k, d) => { const i = argv.indexOf(k); if (i < 0) return d; const v = argv[i + 1]; argv.splice(i, 2); return v; };
const SCENE = opt('--scene', null), MAP = opt('--map', null), HEAP = Number(opt('--heap', 600)), BUDGET = Number(opt("--budget", 1300));
const ROUTE = argv[0] || 'lv-loop';

const { server } = await serve(ROOT);
const { chromium } = await import('playwright-core');
const browser = await chromium.launch({ executablePath: findChrome(),
  args: ['--enable-precise-memory-info', `--js-flags=--expose-gc --max-old-space-size=${HEAP}`, '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await browser.newContext({ viewport: { width: 844, height: 390 }, isMobile: true, hasTouch: true, deviceScaleFactor: 3, serviceWorkers: 'block',
  userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1' });
const page = await ctx.newPage();
let crashed = false;
const errors = [];
page.on('crash', () => { crashed = true; });
page.on('pageerror', (e) => errors.push(e.message.slice(0, 200)));
page.on('console', (m) => { if (m.type() === 'error' && !/404/.test(m.text())) errors.push(m.text().slice(0, 200)); });
await page.goto(`http://127.0.0.1:${server.address().port}/index.html`);
const t0 = Date.now();
await page.click('.ride-tab[data-mode="route"]');
if (MAP) {
  await page.evaluate(() => document.getElementById('pmLegacy').click()); await page.waitForTimeout(800);
  await page.evaluate((m) => document.querySelector(`.city-card[data-city="builtin-graph-${m}"]`).click(), MAP); await page.waitForTimeout(1500);
}
if (SCENE) {
  await page.evaluate(() => document.getElementById('pmLegacy').click()); await page.waitForTimeout(800);
  // [Colombia, 13 Dec] the legacy map is now slices (US / Europe / Colombia): only the open slice draws its pins, so open each slice until the pin shows
  for (const v of [null, 'us', 'eu', 'co']) {
    if (v) { const ok = await page.evaluate((v) => { const b = document.querySelector(`.pm-slice[data-view="${v}"]`); if (b) b.click(); return !!b; }, v); if (!ok) continue; await page.waitForTimeout(600); }
    if (await page.evaluate((id) => !!document.querySelector(`[data-place="builtin-park-${id}"]`), SCENE)) break;
  }
  await page.evaluate((id) => document.querySelector(`[data-place="builtin-park-${id}"]`).click(), SCENE); await page.waitForTimeout(1500);
  await page.evaluate(() => document.getElementById('demoBtn').click());
  await page.evaluate(() => document.getElementById('startBtn').click());
} else {
  await page.evaluate((r) => document.querySelector(`.city-row-btn[data-id="builtin-graph-${r}"]`).click(), ROUTE);
  await page.evaluate(() => document.getElementById('demoBtn').click());
  if (MAP) await page.evaluate(() => document.querySelector('#cityList [data-ride]').click()); else await page.click('#startBtn');
}
let ready = false, heap = null, tier = null;
for (let i = 0; i < Number(process.env.PMC_WAIT || 600) && !crashed; i++) {
  await page.waitForTimeout(1000).catch(() => {});
  if (crashed) break;
  const st = await page.evaluate(() => ({ load: !document.getElementById('loadScreen').hidden, run: !!window.bikefree?.session?.running })).catch(() => null);
  if (st && !st.load && st.run) { ready = true; break; }
}
if (ready && !crashed) {
  await page.waitForTimeout(15000);   // (the first frames upload the meshes and let their CPU copies go)
  heap = await page.evaluate(() => { try { gc(); } catch { /* */ } return Math.round(performance.memory.usedJSHeapSize / 1048576); }).catch(() => null);
  tier = await page.evaluate(() => window.bikefree?.world?.tier?.key || window.bikefree?.world?.qualityKey || null).catch(() => null);
}
const procs = execSync("for p in $(pgrep -f 'chrom.*--type=(renderer|gpu-process)'); do t=$(tr '\\0' ' ' < /proc/$p/cmdline | grep -o -- '--type=[a-z-]*' | head -1); h=$(grep VmHWM /proc/$p/status | awk '{print $2}'); echo \"$t $h\"; done").toString()
  .trim().split('\n').map((l) => l.split(' ')).map(([t, kb]) => ({ type: t.replace('--type=', ''), mb: Math.round(Number(kb) / 1024) }));
const renderer = Math.max(0, ...procs.filter((p) => p.type === 'renderer').map((p) => p.mb));
const gpu = Math.max(0, ...procs.filter((p) => p.type === 'gpu-process').map((p) => p.mb));
const secs = ((Date.now() - t0) / 1000).toFixed(0);
console.log(`${SCENE || MAP || 'longvalley'} / ${SCENE ? 'scene' : ROUTE}: ${crashed ? 'CRASHED while loading' : ready ? `loaded in ${secs} s` : 'did not finish loading'} · JS heap cap ${HEAP} MB · tier ${tier ?? '?'}`);
console.log(`  renderer peak ${renderer} MB (budget ${BUDGET}) · GPU process peak ${gpu} MB · heap after load ${heap ?? '–'} MB`);
if (!ready && !crashed) console.log(`  load screen: ${await page.evaluate(() => (document.getElementById('loadScreen')?.innerText || '').replace(/\s+/g, ' ').slice(0, 160)).catch(() => '?')} · title ${await page.evaluate(() => document.getElementById('previewTitle')?.textContent || document.title).catch(() => '?')}`);
if (errors.length) console.log(`  ${errors.length} page errors: ${errors.slice(0, 3).join(' | ')}`);
await browser.close().catch(() => {}); server.close();
process.exitCode = crashed || !ready || renderer > BUDGET ? 1 : 0;
