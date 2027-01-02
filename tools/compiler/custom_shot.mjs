// A look at the Routes screen's Custom view: opens the app, uploads two benchmark lines as GPX, and takes a picture (desktop and phone).   node tools/compiler/custom_shot.mjs [out-dir]
import fs from 'node:fs';
import { serve, findChrome } from '../lib/harness.mjs';
import { ROOT } from './node_io.mjs';
const out = process.argv[2] || '/tmp', { server } = await serve(ROOT), base = `http://127.0.0.1:${server.address().port}`, { chromium } = await import('playwright-core');
const browser = await chromium.launch({ executablePath: findChrome(), args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--no-sandbox'], ...(process.env.HTTPS_PROXY ? { proxy: { server: process.env.HTTPS_PROXY, bypass: '127.0.0.1,localhost' } } : {}) });
const errors = [];
for (const [tag, viewport] of [['desktop', { width: 1280, height: 800 }], ['phone', { width: 390, height: 844 }]]) {
  const ctx = await browser.newContext({ viewport, serviceWorkers: 'block' }), page = await ctx.newPage(); page.on('pageerror', (e) => errors.push(tag + ': ' + e.message));
  await page.goto(`${base}/index.html`); await page.locator('.hub-mode[data-view="routes"]').evaluate((b) => b.click()).catch(() => {});
  await page.locator('#routesView [data-rview="custom"]').evaluate((b) => b.click()); await page.waitForTimeout(800);
  await page.screenshot({ path: `${out}/custom-${tag}-empty.jpg`, type: 'jpeg', quality: 80 });
  for (const id of ['mosel', 'ventoux']) { const L = JSON.parse(fs.readFileSync(`${ROOT}/tools/compiler/benchmark/${id}.json`)), f = `${out}/${id}.gpx`; fs.writeFileSync(f, `<?xml version="1.0"?><gpx version="1.1" creator="bikefree"><trk><name>${L.name.replace(/&/g, 'and')}</name><trkseg>${L.line.map((p) => `<trkpt lat="${p[0]}" lon="${p[1]}"><ele>${p[2] ?? 100}</ele></trkpt>`).join('')}</trkseg></trk></gpx>`); await page.setInputFiles('#gpxFile', f); await page.waitForTimeout(2500); }
  await page.waitForTimeout(1500); await page.screenshot({ path: `${out}/custom-${tag}.jpg`, type: 'jpeg', quality: 80 });
  const st = await page.evaluate(() => ({ rows: document.querySelectorAll('#rlRows .rl-row').length, acts: [...document.querySelectorAll('#rlRows .rc-acts')].map((a) => a.innerText.replace(/\n/g, ' | ')), count: document.getElementById('rlCount').textContent, on: document.querySelector('#routesView .on')?.textContent }));
  console.log(tag, JSON.stringify(st));
  if (tag === 'desktop') { await page.locator('#routesView [data-rview="list"]').evaluate((b) => b.click()); await page.waitForTimeout(600); console.log('list has mine:', await page.evaluate(() => [...document.querySelectorAll('#rlRows .rl-row b')].some((b) => /Mosel|Mont Ventoux/.test(b.textContent))), await page.evaluate(() => document.getElementById('rlCount').textContent)); }
  await ctx.close();
}
console.log(errors.length ? 'errors: ' + errors.slice(0, 4).join(' || ') : 'no page errors'); await browser.close(); server.close(); process.exit(0);
