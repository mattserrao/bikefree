// Pictures of the free-standing houses (tools/homes-gallery.html), headless.
//   node tools/snap_homes.mjs [--set patagonia] [--views village,yard,pt_chapa,…|models] [--q "az=30&lod=1"] [--size 900x600] [--out tools/snapshots]
import { mkdir } from 'node:fs/promises';
import { join, dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { HOME_SETS, homeModels } from '../js/world/toolbox/city/homes.js';
import { serve, findChrome } from './lib/harness.mjs';
const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..'), args = process.argv.slice(2), opt = (n, d) => { const i = args.indexOf(n); return i < 0 ? d : args[i + 1]; };
const set = opt('--set', 'patagonia'), out = resolve(ROOT, opt('--out', 'tools/snapshots')), [width, height] = opt('--size', '900x600').split('x').map(Number), models = homeModels(HOME_SETS[set].key).map((m) => m.name), extra = opt('--q', ''), tag = opt('--tag', '');
const views = opt('--views', `village,yard,models`).split(',').flatMap((v) => (v === 'models' ? models : [v])), { server } = await serve(ROOT); await mkdir(out, { recursive: true });
const { chromium } = await import('playwright-core'), browser = await chromium.launch({ executablePath: opt('--chrome', findChrome()), args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), page = await browser.newPage({ viewport: { width, height } }), errors = [];
page.on('pageerror', (e) => errors.push(e.message)); page.on('console', (m) => { if (['error', 'warning'].includes(m.type()) && !/Failed to load resource|GPU stall|swiftshader/i.test(m.text())) errors.push(m.text().slice(0, 1500)); });
for (const v of views) {
  await page.goto(`http://127.0.0.1:${server.address().port}/tools/homes-gallery.html?clean=1&set=${set}&view=${v}&${extra}`); await page.waitForFunction(() => window.__ready, null, { timeout: 180000 }).catch(() => errors.push(`${v}: not ready`));
  const file = join(out, `homes-${set}-${v}${tag}.jpg`); await page.screenshot({ path: file, type: 'jpeg', quality: 88 }); console.log(v, JSON.stringify(await page.evaluate(() => window.__stats)));
}
await browser.close(); server.close(); if (errors.length) { console.error([...new Set(errors)].join('\n')); process.exit(1); }
