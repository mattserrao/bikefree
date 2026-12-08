#!/usr/bin/env node
// [tree-lab] Snapshots of tools/tree-lab.html: node tools/snap_tree_lab.mjs "<query>" <out.png> [--size 1280x720]
//   e.g. node tools/snap_tree_lab.mjs "layout=road&cam=ride&tod=15" /tmp/lab.png
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { serve, findChrome } from './lib/harness.mjs';
const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2); const si = args.indexOf('--size'); const [w, h] = (si >= 0 ? args.splice(si, 2)[1] : '1280x720').split('x').map(Number);
const shots = []; for (let i = 0; i + 1 < args.length; i += 2) shots.push([args[i], args[i + 1]]);
const { server } = await serve(ROOT); const { chromium } = await import('playwright-core');
const browser = await chromium.launch({ executablePath: findChrome(), args: ['--ignore-gpu-blocklist', '--enable-gpu'] });
for (const [query, out] of shots) {
  const page = await browser.newPage({ viewport: { width: w, height: h } });
  page.on('pageerror', (e) => console.log('pageerror:', e.message)); page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') console.log(m.type(), m.text().slice(0, 300)); });
  const t0 = Date.now();
  await page.goto(`http://127.0.0.1:${server.address().port}/tools/tree-lab.html?${query}&still=1`);
  await page.waitForFunction(() => window.done, null, { timeout: 240000 });
  await page.evaluate(() => document.getElementById('ui').classList.add('hide'));
  await page.waitForTimeout(400);
  console.log(query, JSON.stringify(await page.evaluate(() => window.labStats)), `${Date.now() - t0} ms`);
  const cal = await page.evaluate(() => window.labCalib); if (cal) console.log('  calibration (far ÷ full before → gain):', cal.map((c) => `${c.key} ${c.before}→${c.gain.join('/')}`).join('  '));
  await page.screenshot({ path: out }); await page.close();
}
await browser.close(); server.close();
