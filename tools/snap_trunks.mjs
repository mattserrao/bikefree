// [trunks v2, 20 Dec 2026] Renders the trunk gallery (tools/trunk-gallery.html) headlessly to a JPEG: the old build
// beside trunks v2 (vegetation/trunks.js), by region, with each model's near-tier triangles. Fails on any page error.
//
//   node tools/snap_trunks.mjs                               # every region, whole trees → tools/snapshots/trunks-all-tree.jpg
//   node tools/snap_trunks.mjs --region alps,italy --view trunk
//   node tools/snap_trunks.mjs --only olivoAntico,ceiba --mode v2 --lod 1 --v 1 --out /tmp/t.jpg
import { join, dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { serve, findChrome } from './lib/harness.mjs';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2), opt = (n, d) => { const i = args.indexOf(n); return i < 0 ? d : args[i + 1]; };
const qs = new URLSearchParams();
for (const k of ['region', 'only', 'view', 'mode', 'lod', 'v']) { const v = opt(`--${k}`, null); if (v) qs.set(k, v); }
const out = resolve(ROOT, opt('--out', `tools/snapshots/trunks-${(opt('--region', null) || 'all').replace(/,/g, '-')}-${opt('--view', 'tree')}.jpg`));
const { server } = await serve(ROOT);
const { chromium } = await import('playwright-core');
const browser = await chromium.launch({ executablePath: opt('--chrome', findChrome()), args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await browser.newPage({ viewport: { width: +opt('--width', 1300), height: 900 } });
const errors = [];
page.on('pageerror', (e) => errors.push(e.message));
page.on('console', (m) => { if (m.type() === 'error' && !m.text().startsWith('Failed to load resource')) errors.push(m.text()); });
page.on('response', (r) => { if (r.status() >= 400 && !r.url().endsWith('/favicon.ico')) errors.push(`${r.status()} ${r.url()}`); });
await page.goto(`http://127.0.0.1:${server.address().port}/tools/trunk-gallery.html?${qs}`);
await page.waitForFunction(() => window.done || null, null, { timeout: 300000, polling: 500 }).catch((e) => errors.push(e.message));
const stat = await page.textContent('#stat').catch(() => '');
await page.screenshot({ path: out, fullPage: true, type: 'jpeg', quality: 85 });
console.log(`${errors.length ? 'ERR' : 'ok '} ${stat} → ${out}`);
for (const e of errors) console.log('   ', e.slice(0, 240));
await browser.close(); server.close();
process.exitCode = errors.length ? 1 : 0;
