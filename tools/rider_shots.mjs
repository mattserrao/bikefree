// [rider body, 13 Dec] stills of tools/rider-preview.html: node tools/rider_shots.mjs <out-prefix> cam1,cam2,…
import { chromium } from 'playwright-core';
import { serve, findChrome } from './lib/harness.mjs';
const [prefix, cams = 'face,body,quarter,front', extra = ''] = process.argv.slice(2);
const { server } = await serve(process.cwd());
const base = `http://127.0.0.1:${server.address().port}`;
const b = await chromium.launch({ executablePath: findChrome(), args: ['--ignore-gpu-blocklist', '--enable-gpu'] });
const p = await b.newPage({ viewport: { width: 640, height: 640 } });
p.on('pageerror', (e) => console.log('E', e.message));
for (const cam of cams.split(',')) {
  const [c, at] = cam.split('@'); await p.goto(`${base}/tools/rider-preview.html?still=1&posture=seated&cam=${c}&crank=1.2${at ? `&emoteT=${at}` : ''}${extra}`);
  await p.waitForTimeout(9000);
  await p.screenshot({ path: `${prefix}-${cam}.png` });
}
await b.close(); server.close();
