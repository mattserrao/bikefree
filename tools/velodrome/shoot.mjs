#!/usr/bin/env node
// Pictures of the velodrome with what each costs: the scene's draws and triangles, and the shadows' apart.
//   node tools/velodrome/shoot.mjs <plan.json> <out folder> [--q high] [--size 960x540] [--only a,b] [--root <checkout>] [--touch: as a phone] [--top 0]
//   plan: { "<name>": { "s": metres, "yaw": + right, "eye": [m, right, up], "at": [m, right, up], "xyz", "to": the hall's own, "fov", "mood", "show": { pacer, trail, call, togo } } }
import fs from 'node:fs'; import path from 'node:path'; import { chromium } from 'playwright-core'; import { serve, findChrome } from '../lib/harness.mjs';
const A = process.argv.slice(2), opt = (k, d) => { const i = A.indexOf(k); return i < 0 ? d : A.splice(i, 2)[1]; }, q = opt('--q', 'high'), [W, H] = opt('--size', '960x540').split('x').map(Number), only = opt('--only', '').split(',').filter(Boolean), root = opt('--root', process.cwd()), top = +opt('--top', 0);
const touch = A.includes('--touch') && !!A.splice(A.indexOf('--touch'), 1), [plan, out] = A, P = JSON.parse(fs.readFileSync(plan)); fs.mkdirSync(out, { recursive: true });
const { server } = await serve(root), b = await chromium.launch({ executablePath: findChrome(), args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--no-sandbox'] });
const ua = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1';
const p = await (await b.newContext({ viewport: { width: W, height: H }, ...(touch ? { userAgent: ua, hasTouch: true, isMobile: true, deviceScaleFactor: 2 } : {}) })).newPage(); p.setDefaultTimeout(150000);
let bad = 0; p.on('console', (m) => { const t = m.text(); if (/error|warn/.test(m.type()) && !/GPU stall|ReadPixels|software|404/i.test(t) && bad++ < 8) console.log(`[${m.type()}]`, t.slice(0, 900)); }); p.on('pageerror', (e) => { if (bad++ < 4) console.log('[page]', String(e.stack).slice(0, 600)); });
await p.goto(`http://127.0.0.1:${server.address().port}/tools/velodrome/view.html?q=${q}`); await p.waitForFunction('window.viewerReady', null, { polling: 300 });
const all = {};
for (const [name, o] of Object.entries(P)) { if (only.length && !only.includes(name)) continue; const r = await p.evaluate((o) => window.shot(o), o); fs.writeFileSync(path.join(out, `${name}.jpg`), Buffer.from(r.url.split(',')[1], 'base64')); all[name] = { sum: r.sum, by: r.by };
  console.log(`${name.padEnd(16)} picture ${r.sum[0]} draws ${(r.sum[1] / 1e6).toFixed(2)} M · shadows ${r.sum[2]} draws ${(r.sum[3] / 1e6).toFixed(2)} M`); if (top) for (const [k, v] of Object.entries(r.by).sort((a, b) => b[1][1] + b[1][3] - a[1][1] - a[1][3]).slice(0, top)) console.log('   ', k.padEnd(30), v.map(Math.round).join(' ')); }
fs.writeFileSync(path.join(out, 'cost.json'), JSON.stringify(all, null, 1)); await b.close(); server.close(); process.exit(bad ? 2 : 0);
