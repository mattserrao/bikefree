// [Long Valley visual pass, 9 Dec 2026] Free-camera stills of Long Valley in the live game (post, TAA, haze), placed in
// the map's authored local metres (tools/longvalley: x east, y north from layout.ORIGIN) — so a shot can be aimed at a
// placement straight from tools/longvalley/placements/*.py.
//   node tools/shot_lv.mjs <name>=<x>,<y>,<up>><tx>,<ty>,<tup> … [--extra "look=photo"] [--size 960x540] [--seconds 6]
//        [--quality high] [--out tools/snapshots] [--pre "js (the world as w)"] [--eval "js"] [--night 0..1]
//   up / tup: metres above the ground (or above the sea, where the ground is under it)
// Writes <out>/lv-<name>.png, and prints each shot's draw calls and triangles.
import { resolve, join } from 'node:path';
import { mkdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { serve, findChrome } from './lib/harness.mjs';

const ROOT = fileURLToPath(new URL('../', import.meta.url));
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const valued = new Set(['--extra', '--size', '--seconds', '--quality', '--out', '--pre', '--eval', '--chrome', '--night']);   // ([10 Dec] --night takes a value)
const shots = args.filter((a, i) => !a.startsWith('--') && !valued.has(args[i - 1])).map((s) => {
  const [name, spec] = s.split('='); const [c, t] = spec.split('>');
  const [x, y, up] = c.split(',').map(Number), [tx, ty, tup] = t.split(',').map(Number);
  return { name, x, y, up, tx, ty, tup };
});
if (!shots.length) { console.log('usage: node tools/shot_lv.mjs name=x,y,up>tx,ty,tup … [--extra look=photo]'); process.exit(1); }
const ORIGIN = [44.30, -3.50], KY = 110540, KX = 111320 * Math.cos(ORIGIN[0] * Math.PI / 180);
const ll = (x, y) => [ORIGIN[0] + y / KY, ORIGIN[1] + x / KX];
const [W, H] = opt('--size', '960x540').split('x').map(Number), out = resolve(opt('--out', 'tools/snapshots')), extra = opt('--extra', '');
mkdirSync(out, { recursive: true });
const { server } = await serve(ROOT); const base = `http://127.0.0.1:${server.address().port}`;
const { chromium } = await import('playwright-core');
const browser = await chromium.launch({ executablePath: opt('--chrome', findChrome()), args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
let page = null;
for (const s of shots) {
  const [lat, lon] = ll(s.x, s.y);
  if (page) {   // (one page for every shot: the camera moves, the world streams round it)
    await page.waitForTimeout(500);
  } else {
  page = await browser.newPage({ viewport: { width: W, height: H } });
  page.on('pageerror', (e) => console.log('page error:', e.message));
  page.on('console', (m) => { if (m.type() === 'error' || /THREE/.test(m.text())) console.log('console:', m.text().slice(0, 1500)); });
  await page.goto(`${base}/tools/pgh-preview.html?${new URLSearchParams({ graph: 'routes/cities/longvalley.json', lat, lon, dir: '+', at: 40, quality: opt('--quality', 'high'), ...(+opt('--night', 0) > .5 ? { time: 'night' } : {}) })}${extra ? '&' + extra : ''}`);
  await page.waitForFunction(() => window.bfWorld && window.bfWorld.readiness().ready, null, { timeout: 900000, polling: 500 });
  }
  await page.evaluate(({ s, c, t, pre }) => {
    const w = window.bfWorld, V = w.camera.position.constructor;
    const a = w.proj.toLocal(c[0], c[1]), b = w.proj.toLocal(t[0], t[1]);
    const top = (x, z) => Math.max(w._groundH(x, z), w.waterTop ? w.waterTop(x, z) : 0);
    const e = new V(a.x, top(a.x, a.z) + s.up, a.z), f = new V(b.x, top(b.x, b.z) + s.tup, b.z);
    w.setPreload?.(false);
    w.setSource(() => ({ pos: w.p, speed: 0, cadence: 0, riding: false }));
    w._updateCamera = () => { w.camera.position.copy(e); w.camera.lookAt(f); w.camera.updateMatrixWorld(); };
    if (w.rider?.group) w.rider.group.visible = false;
    if (pre) (0, eval)(`(w) => { ${pre} }`)(w);
  }, { s, c: ll(s.x, s.y), t: ll(s.tx, s.ty), pre: opt('--pre', null) });
  await page.waitForTimeout(1500);
  await page.waitForFunction(() => window.bfWorld.readiness().ready, null, { timeout: 900000, polling: 500 });
  await page.waitForTimeout(+opt('--seconds', 6) * 1000);
  const file = join(out, `lv-${s.name}.png`);
  await page.screenshot({ path: file, timeout: 240000 });
  const st = await page.evaluate(async (ev) => {
    const w = window.bfWorld, i = w.renderer.info.render;
    const r = { calls: i.calls, tris: i.triangles };
    if (ev) r.eval = await (0, eval)(`(w) => (${ev})`)(w);
    return r;
  }, opt('--eval', null));
  console.log(s.name, JSON.stringify(st), '→', file);
}
await browser.close(); server.close();
