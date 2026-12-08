// [photo look, 8 Dec] Long Valley lookdev: the live game (post, TAA, haze) from a raised camera over the valley, set
// beside a reference photo — the same frame each round, judged against the target, not a tree on its own.
//   node tools/lookdev_lv.mjs out.jpg [--extra "look=photo"] [--ref photo.png] [--at lat,lon] [--back 30]
//        [--up 22] [--ahead 260] [--look 0] [--side 0] [--look-side m] [--size 960x540] [--seconds 6]
// (--side: the camera m to the right of the road's centre; --look-side: the point it looks at, the same unless given)
// The camera: --back m behind the road point at --at, --up m above the ground, looking --ahead m along the road
// (--look m above the ground there). The world keeps running (wind, TAA) for --seconds before the shot.
import { resolve, join } from 'node:path';
import { tmpdir } from 'node:os';
import { fileURLToPath } from 'node:url';
import { serve, findChrome } from './lib/harness.mjs';
const ROOT = fileURLToPath(new URL('../', import.meta.url)), args = process.argv.slice(2), opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const SHOT = join(tmpdir(), `lookdev-${process.pid}.png`), out = resolve(args[0] || 'lookdev.jpg'), [W, H] = opt('--size', '960x540').split('x').map(Number);
const [lat, lon] = opt('--at', '44.3650,-3.4250').split(',');
const cam = { back: +opt('--back', 30), up: +opt('--up', 22), ahead: +opt('--ahead', 260), look: +opt('--look', 0), side: +opt('--side', 0), lookSide: +opt('--look-side', opt('--side', 0)) };
const { server } = await serve(ROOT); const base = `http://127.0.0.1:${server.address().port}`;
const { chromium } = await import('playwright-core');
const browser = await chromium.launch({ executablePath: findChrome(), args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await browser.newPage({ viewport: { width: W, height: H } });
page.on('pageerror', (e) => console.log('page error:', e.message));
const extra = opt('--extra', '');
await page.goto(`${base}/tools/pgh-preview.html?${new URLSearchParams({ graph: 'routes/cities/longvalley.json', lat, lon, dir: '+', at: 40, quality: 'high' })}${extra ? '&' + extra : ''}`);
await page.waitForFunction(() => window.bfWorld && window.bfWorld.readiness().ready, null, { timeout: 600000, polling: 500 });
await page.evaluate((c) => {
  const w = window.bfWorld, a = { pos: new w.camera.position.constructor(), fwd: new w.camera.position.constructor(), flat: new w.camera.position.constructor() }, b = { pos: a.pos.clone(), fwd: a.pos.clone(), flat: a.pos.clone() };
  w.setPreload?.(false);
  w.setSource(() => ({ pos: w.p, speed: 0, cadence: 0, riding: false }));
  w._place(w.p, 0, a); w._place(w.p + c.ahead, 0, b);
  const f = a.flat.clone().normalize(), rgt = { x: -f.z, z: f.x }, e = a.pos.clone().addScaledVector(f, -c.back); e.x += rgt.x * c.side; e.z += rgt.z * c.side; e.y = w._groundH(e.x, e.z) + c.up;
  const fb = b.flat.clone().normalize(), t = b.pos.clone(); t.x += -fb.z * c.lookSide; t.z += fb.x * c.lookSide; t.y = w._groundH(t.x, t.z) + c.look;
  w._updateCamera = () => { w.camera.position.copy(e); w.camera.lookAt(t); w.camera.updateMatrixWorld(); };
  if (w.rider?.group) w.rider.group.visible = false;
}, cam);
await page.waitForTimeout(+opt('--seconds', 6) * 1000);
await page.screenshot({ path: SHOT, timeout: 240000 });
console.log(JSON.stringify(await page.evaluate(() => ({ trees: window.bfWorld.city?.stats?.trees, stones: window.bfWorld.roadStones?.mesh.count, tufts: window.bfWorld.groundCover?.mesh.count }))));
await browser.close(); server.close();
// beside the reference (python's PIL: the repo's tools already lean on it)
const { execFileSync } = await import('node:child_process');
const ref = opt('--ref', null);
execFileSync('python3', ['-c', `
import sys
from PIL import Image
a = Image.open(sys.argv[3]).convert('RGB'); ref = sys.argv[2]
if ref != 'None':
    r = Image.open(ref).convert('RGB'); r = r.resize((round(r.width * a.height / r.height), a.height))
    c = Image.new('RGB', (a.width + r.width + 8, a.height), (20, 20, 20)); c.paste(r, (0, 0)); c.paste(a, (r.width + 8, 0)); a = c
a.save(sys.argv[1], quality=88)`, out, ref ?? 'None', SHOT]);
console.log('→', out);
