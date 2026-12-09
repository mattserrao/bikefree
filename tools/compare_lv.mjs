// [perf pass, 8 Dec] Side by side: the same Long Valley views from two builds (two checkouts of the repo), the riding
// camera, High, the photo look — before | after | the difference ×8 — so a change meant to save time shows whether it
// changed the picture. One image per view, plus a line of numbers (mean and 99th-percentile difference).
//   node tools/compare_lv.mjs <before-root> <after-root> <out-dir> [--views start,kerbrume,wall,lake,bridges]
//        [--size 960x540] [--seconds 10] [--extra "look=photo"] [--quality high]
// A view: a road edge (or the nearest edge to a point) and metres along it; the rider stopped there, the world settled
// --seconds (TAA, the bake, the trees' streaming) before the shot.
import { resolve, join } from 'node:path';
import { mkdirSync } from 'node:fs';
import { serve, findChrome } from './lib/harness.mjs';

export const VIEWS = {
  start: { edge: 'e7+', at: 190 },                        // the Loop's start: lighthouse road, the sea, the island
  kerbrume: { edge: 'e17+', at: 120 },                    // Kerbrume's circuit: the town, the crowd
  wall: { edge: 'e32+', at: 400 },                        // up the valley toward Le Mur: steep banks (the ground's rock)
  lake: { edge: 'e25+', at: 400 },                        // along the canal and the lake: water and its reflections
  bridges: { edge: 'e38+', at: 300 },                     // up toward the Ponts du Ciel: the far landmarks
};

const args = process.argv.slice(2), opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const [A, B, OUT] = args.filter((a, i) => !a.startsWith('--') && !(i > 0 && args[i - 1].startsWith('--'))).map((p) => resolve(p));
if (!A || !B || !OUT) { console.log('usage: node tools/compare_lv.mjs <before-root> <after-root> <out-dir> [--views a,b]'); process.exit(1); }
const [W, H] = opt('--size', '960x540').split('x').map(Number), SECONDS = +opt('--seconds', 10), EXTRA = opt('--extra', 'look=photo'), Q = opt('--quality', 'high');
const names = opt('--views', Object.keys(VIEWS).join(',')).split(','), INIT_B = opt('--init-after', '');   // (--init-after: script run in the after build's pages before load)
mkdirSync(OUT, { recursive: true });
const { chromium } = await import('playwright-core');

async function shoot(root, tag) {
  const { server } = await serve(root); const base = `http://127.0.0.1:${server.address().port}`;
  const browser = await chromium.launch({ executablePath: findChrome(), args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const shots = {};
  for (const n of names) {
    const v = VIEWS[n], page = await browser.newPage({ viewport: { width: W, height: H } });
    // (repeatable shots: Math.random seeded, and the clock held while the last frames are drawn — see below)
    await page.addInitScript(() => {
      let s = 12345; Math.random = () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
      globalThis.BF_POST_TUNE = { autoExposure: false };   // eslint-disable-line   // (auto-exposure adapts over real time — a 40 s component: off, so both builds expose alike)
      const real = performance.now.bind(performance); window.__vt = null; window.__ct = 0; performance.now = () => (window.__vt == null ? real() : window.__vt + (++window.__ct) * .01);   // (held, it still creeps 10 µs a read: a time-budgeted loop ends)
    });
    page.on('pageerror', (e) => console.log(`[${tag} ${n}] page error:`, e.message));
    if (tag === 'after' && INIT_B) await page.addInitScript(INIT_B);
    const q = { graph: 'routes/cities/longvalley.json', at: v.at, quality: Q, ...(v.edge ? { edge: v.edge } : { lat: v.lat, lon: v.lon, dir: '+' }) };
    await page.goto(`${base}/tools/pgh-preview.html?${new URLSearchParams(q)}${EXTRA ? '&' + EXTRA : ''}`);
    await page.waitForFunction(() => window.bfWorld && window.bfWorld.readiness().ready, null, { timeout: 900000, polling: 500 });
    await page.evaluate(() => { const w = window.bfWorld; w.setPreload?.(false); const p = w.p; w.setSource(() => ({ pos: p, speed: 0, cadence: 0, riding: true })); if (w.governor) w.governor.enabled = false; });
    await page.waitForTimeout(SECONDS * 1000);
    // (and until the light bake has nothing left to do: it runs in slices after the load, and a shot taken mid-bake had
    //  its tree shadows and the verge's shade missing — a difference between two runs, not two builds)
    await page.waitForFunction(() => { const b = window.bfWorld.baked; return !b || (!b._job && !b.preparing); }, null, { timeout: 300000, polling: 1000 }).catch(() => console.log(`[${tag} ${n}] the bake didn't settle`));
    await page.waitForTimeout(2000);
    // the world stopped, then 90 frames at a fixed clock (the same for both builds): the wind, the clouds and the TAA's
    // history end in the same state whatever the load took
    await page.evaluate(() => { const w = window.bfWorld; w.stop(); for (let k = 0; k < 40; k++) { window.__vt = 5e6 + k * 1000 / 60; window.__ct = 0; w.renderOnce(); } });
    const file = join(OUT, `${n}-${tag}.png`);
    await page.screenshot({ path: file, timeout: 300000 });
    shots[n] = { file, programs: await page.evaluate(() => window.bfWorld.renderer.info.programs?.length) };
    await page.close();
  }
  await browser.close(); server.close();
  return shots;
}

const before = await shoot(A, 'before'), after = await shoot(B, 'after');
const { execFileSync } = await import('node:child_process');
for (const n of names) {
  const out = join(OUT, `${n}.jpg`);
  const line = execFileSync('python3', ['-c', `
import sys
from PIL import Image, ImageChops, ImageDraw
import numpy as np
a = Image.open(sys.argv[1]).convert('RGB'); b = Image.open(sys.argv[2]).convert('RGB')
d = np.abs(np.asarray(a, dtype=np.int16) - np.asarray(b, dtype=np.int16)).max(axis=2)
amp = Image.fromarray(np.clip(d * 8, 0, 255).astype(np.uint8)).convert('RGB')
c = Image.new('RGB', (a.width * 3 + 16, a.height + 26), (20, 20, 20))
for i, (im, t) in enumerate([(a, 'before'), (b, 'after'), (amp, 'difference x8')]):
    c.paste(im, (i * (a.width + 8), 26)); ImageDraw.Draw(c).text((i * (a.width + 8) + 6, 6), t, fill=(230, 230, 230))
c.save(sys.argv[3], quality=88)
print(f'mean {d.mean():.2f}  p99 {np.percentile(d, 99):.0f}  over16 {(d > 16).mean() * 100:.2f}%')`, before[n].file, after[n].file, out]).toString().trim();
  console.log(`${n}: ${line}  programs ${before[n].programs} → ${after[n].programs}  → ${out}`);
}
