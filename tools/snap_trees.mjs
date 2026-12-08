#!/usr/bin/env node
// [tree-growth 8 Dec] Snapshot of tools/tree-lineup.html: node tools/snap_trees.mjs "<query>" <out.png> [--size 1600x700]
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { serve, findChrome } from './lib/harness.mjs';
const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2); const si = args.indexOf('--size'); const [w, h] = (si >= 0 ? args.splice(si, 2)[1] : '1600x700').split('x').map(Number);
const [query, out] = args;
const { server } = await serve(ROOT); const { chromium } = await import('playwright-core');
const browser = await chromium.launch({ executablePath: findChrome(), args: ['--ignore-gpu-blocklist', '--enable-gpu'] });
const page = await browser.newPage({ viewport: { width: w, height: h } });
page.on('console', (m) => { if (m.type() === 'error') console.log('console:', m.text()); }); page.on('pageerror', (e) => console.log('pageerror:', e.message));
const t0 = Date.now();
await page.goto(`http://127.0.0.1:${server.address().port}/tools/tree-lineup.html?${query}`);
await page.waitForFunction(() => window.done, null, { timeout: 240000 });
console.log(JSON.stringify(await page.evaluate(() => window.stats)), `${Date.now() - t0} ms`);
await page.screenshot({ path: out }); await browser.close(); server.close();
