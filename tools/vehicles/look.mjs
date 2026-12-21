#!/usr/bin/env node
// Pictures of the vehicles alone (tools/vehicles/gallery.html). [vehicles and people plan, 21 Dec 2026]
//   node tools/vehicles/look.mjs out.png "kits=models/espana/madrid.json,models/aotearoa/aoraki.json&cols=4&view=near" [1600x900]
//   (prints each model's triangles)
import { serve, findChrome } from '../lib/harness.mjs'; import { chromium } from 'playwright-core'; import { fileURLToPath } from 'node:url';
const [, , out, query = '', size = '1600x900'] = process.argv, [width, height] = size.split('x').map(Number);
const { server } = await serve(fileURLToPath(new URL('../..', import.meta.url))), b = await chromium.launch({ executablePath: findChrome(), args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const p = await b.newPage({ viewport: { width, height } }); p.on('pageerror', (e) => console.log('!', e.message)); p.on('console', (m) => { if (m.type() === 'error') console.log('!', m.text().slice(0, 600)); });
await p.goto(`http://127.0.0.1:${server.address().port}/tools/vehicles/gallery.html?${query}`); await p.waitForFunction(() => document.title === 'ready', null, { timeout: 120000 }).catch(() => console.log('not ready'));
console.log((await p.evaluate(() => window.vehicles || [])).map((v) => `${v.n} ${v.tris}`).join(' · ')); await p.screenshot({ path: out }); await b.close(); server.close();
