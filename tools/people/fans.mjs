// Pictures of the engine's fans on their own (tools/people/fans.html): node tools/people/fans.mjs shots.json     shots: [{ out, crowd?: {…makeRace's R}, eye, at, fov, t, rider, effort, eval }]
import fs from 'node:fs'; import { serve, findChrome } from '../lib/harness.mjs'; import { chromium } from 'playwright-core'; import { fileURLToPath } from 'node:url';
const { server } = await serve(fileURLToPath(new URL('../..', import.meta.url))), shots = JSON.parse(fs.readFileSync(process.argv[2])), [W, H] = (process.argv[3] || '1500x800').split('x');
const b = await chromium.launch({ executablePath: findChrome(), args: ['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage({ viewport: { width: +W, height: +H } });
p.on('pageerror', (e) => console.log('!', e.stack?.slice(0, 600))); p.on('console', (m) => { if (/error/.test(m.type()) && !/404/.test(m.text())) console.log('!', m.text().slice(0, 1500)); });
await p.goto(`http://127.0.0.1:${server.address().port}/tools/people/fans.html?w=${W}&h=${H}`); await p.waitForFunction('window.labReady', null, { timeout: 60000 });  await p.waitForTimeout(1500);
for (const s of shots) { const r = await p.evaluate((s) => { if (s.crowd) crowd(s.crowd); if (s.eval) (0, eval)(s.eval); return { i: draw(s.eye, s.at, s), url: snap() }; }, s); fs.writeFileSync(s.out, Buffer.from(r.url.split(',')[1], 'base64')); console.log(s.out, JSON.stringify(r.i)); }
await b.close(); server.close();
