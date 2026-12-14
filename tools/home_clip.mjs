#!/usr/bin/env node
// [v1.0.2, 14 Dec 2026] (owner: "a slow, quiet looping clip of a bunch riding through Côte des Brumes behind the header")
// The home screen's moving background: a bunch (tools/lib/race-shot.js) riding along a Côte des Brumes route, filmed by
// stepping the page's clock frame by frame (tools/pgh-preview.html ?move=), the last second blended into the first so it
// loops, then encoded to routes/home/home-clip.webm (and a still, home-clip.webp).
//
//   node tools/home_clip.mjs [--preset lv-loop] [--at 23800] [--frames 72] [--fps 12] [--software]
import { mkdirSync, rmSync, existsSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { join, dirname } from 'node:path';
import { tmpdir } from 'node:os';
import { fileURLToPath } from 'node:url';
import { serve, findChrome } from './lib/harness.mjs';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i < 0 ? d : args[i + 1]; };
const preset = opt('--preset', 'lv-loop'), at = +opt('--at', 23800), frames = +opt('--frames', 72), fps = +opt('--fps', 12), blend = Math.round(fps);
const tmp = join(tmpdir(), 'bikefree-home-clip'); rmSync(tmp, { recursive: true, force: true }); mkdirSync(tmp, { recursive: true });
const { server } = await serve(ROOT);
const base = `http://127.0.0.1:${server.address().port}`;
const { chromium } = await import('playwright-core');
const browser = await chromium.launch({ executablePath: findChrome(), args: args.includes('--software') ? ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] : ['--ignore-gpu-blocklist'] });
const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
// (the page's clock steps only when told: each frame is 1/fps of a second of riding, however long it takes to draw)
// (it runs freely while the world loads; window.__freeze() stops it, then each frame steps it)
await page.addInitScript(() => {
  const pn = performance.now.bind(performance);
  let frozen = null, tick = 0;
  window.__freeze = () => { frozen = pn(); };
  window.__tick = (ms) => { tick += ms; };
  performance.now = () => (frozen == null ? pn() : frozen + tick);
  const raf = window.requestAnimationFrame.bind(window); window.requestAnimationFrame = (cb) => raf(() => cb(performance.now()));
});
page.setDefaultTimeout(0);
page.on('crash', () => console.error('page crashed'));
page.on('pageerror', (e) => console.error('pageerror', e.message));
const q = new URLSearchParams({ graph: 'routes/cities/longvalley.json', preset, at: String(at), time: 'golden', quality: 'balanced', look: 'photo', race: '16', kit: 'legend', move: '10', seed: '11' });
await page.goto(`${base}/tools/pgh-preview.html?${q}`);
await page.waitForFunction(() => window.bfWorld && window.bfWorld.readiness().ready, null, { timeout: 600000, polling: 500 });
// (the world settles: trees, near detail, the riders' models)
await page.waitForTimeout(8000);
await page.evaluate(() => window.__freeze());
for (let i = 0; i < frames; i++) {
  await page.evaluate((ms) => window.__tick(ms), 1000 / fps);
  await page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))));
  await page.screenshot({ path: join(tmp, `f${String(i).padStart(3, '0')}.png`), clip: { x: 0, y: 160, width: 1280, height: 480 } });
  if (i % 12 === 0) console.log(`frame ${i}/${frames}`);
}
await browser.close(); server.close();
// the loop: the last `blend` frames fade into the first ones (dropped from the start)
const py = `
import sys
from PIL import Image
n, b, d = ${frames}, ${blend}, '${tmp}'
f = lambda i: Image.open(f'{d}/f{i:03d}.png').convert('RGB')
out = []
for i in range(b, n):
    im = f(i)
    if i >= n - b:
        a = (i - (n - b) + 1) / (b + 1)
        im = Image.blend(im, f(i - (n - b)), a)
    out.append(im.resize((960, 360), Image.LANCZOS))
for k, im in enumerate(out): im.save(f'{d}/o{k:03d}.png')
out[0].save('${join(ROOT, 'routes/home/home-clip.webp')}', 'WEBP', quality=72, method=6)
`;
if (spawnSync('python3', ['-c', py], { stdio: 'inherit' }).status) process.exit(1);
const enc = spawnSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(fps), '-i', join(tmp, 'o%03d.png'), '-c:v', 'libvpx-vp9', '-b:v', '0', '-crf', '42', '-row-mt', '1', '-deadline', 'good', '-cpu-used', '4', '-pix_fmt', 'yuv420p', '-an', join(ROOT, 'routes/home/home-clip.webm')], { stdio: 'inherit' });
if (enc.status) process.exit(enc.status);
console.log('routes/home/home-clip.webm', existsSync(join(ROOT, 'routes/home/home-clip.webm')));
