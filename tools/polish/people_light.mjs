#!/usr/bin/env node
// Do the crowd's three ways of being drawn look equally bright? The same people at the same moment as 3D figures, as cards and as the far strip, light and colour
// measured on their own pixels. A step between two of them is what a rider sees as the crowd "lighting up". [18 Dec 2026]
//   node tools/polish/people_light.mjs tokyo:100,7080 [castillo:60 …] [--out dir] [--max 1.12]     exit 1 when a step is larger than --max
import { mkdirSync, writeFileSync } from 'node:fs';
import { serve, findChrome } from '../lib/harness.mjs';
import { fileURLToPath } from 'node:url';
const args = process.argv.slice(2), opt = (k, d) => { const i = args.indexOf(k); return i < 0 ? d : args.splice(i, 2)[1]; };
const out = opt('--out', ''), max = +opt('--max', 1.12), q = opt('--quality', 'balanced'); if (out) mkdirSync(out, { recursive: true });
const srv = await serve(fileURLToPath(new URL('../..', import.meta.url))), { chromium } = await import('playwright-core');
const b = await chromium.launch({ executablePath: findChrome(), args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }); let bad = 0;

async function measure(pos) {
  const w = window.bfWorld, t = w.terrain, real = w._render, t0 = performance.now(); window.preview.seek(pos); w.stop(); w._render = () => {};
  let calm = 0; try { while (performance.now() - t0 < 120000) { w.renderOnce(); w.stop(); if (w.readiness().ready && !t.forestQueue?.length) { if (++calm > 45) break; } else calm = 0; await new Promise((f) => setTimeout(f, 0)); } } finally { w._render = real; }
  w.baked?.bakeNow(); w.effects?.prepare?.(); const rd = t.raceDay, gl = w.renderer.getContext(), W = gl.drawingBufferWidth, H = gl.drawingBufferHeight; if (!rd?.nearCrowd) return null;
  w.rider.group.visible = false; const keep = [rd.frontR, rd.poolR, rd.group.visible];
  const shot = (f) => { f(); rd._at = null; for (let k = 0; k < 3; k++) rd.tick(0, w.camera); for (let k = 0; k < 4; k++) { w.renderer.shadowMap.needsUpdate = true; w._render(); } const px = new Uint8Array(W * H * 4); gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, px); return [px, w.renderer.domElement.toDataURL('image/jpeg', .9)]; };
  const set = (r, p, v = true) => () => { rd.frontR = r; rd.poolR = p; rd.group.visible = v; };
  const none = shot(set(0, keep[1], false)), fig = shot(set(45, keep[1])), card = shot(set(0, keep[1])), strip = shot(set(0, 1)); [rd.frontR, rd.poolR, rd.group.visible] = keep;
  const lin = (v) => ((v / 255) ** 2.2), diff = (a, c, i) => Math.abs(a[i] - c[i]) + Math.abs(a[i + 1] - c[i + 1]) + Math.abs(a[i + 2] - c[i + 2]);
  const mean = (a, other) => { const s = [0, 0, 0]; let n = 0; for (let i = 0; i < a.length; i += 4) if (diff(a, none[0], i) > 24 && (!other || diff(a, other, i) > 9)) { n++; for (let k = 0; k < 3; k++) s[k] += lin(a[i + k]); } return { n, rgb: s.map((v) => v / Math.max(1, n)), y: (s[0] * .2126 + s[1] * .7152 + s[2] * .0722) / Math.max(1, n) }; };
  return { fig: mean(fig[0], card[0]), card: mean(card[0], fig[0]), cardAll: mean(card[0], strip[0]), strip: mean(strip[0], card[0]), pics: [fig[1], card[1], strip[1]] };
}
for (const a of args) {
  const [id, at] = a.split(':'), page = await b.newPage({ viewport: { width: 960, height: 540 } }); page.setDefaultTimeout(0); const ms = at.split(',').map(Number);
  await page.goto(`${srv.base}/tools/world-preview.html?park=${id}&clean=1&quality=${q}&pos=${ms[0]}`); await page.waitForFunction(() => window.bfWorld?.terrain && (window.bfWorld.terrain.kit || !window.bfWorld.stylized) && window.bfWorld._camInit && window.bfWorld.rider?.triangles, null, { polling: 300 });
  for (const m of ms) {
    const r = await page.evaluate(measure, m); if (!r) { console.log(`${id} ${m}: no crowd`); continue; }
    const s1 = r.fig.y / r.card.y, s2 = r.cardAll.y / r.strip.y, f = (c) => c.rgb.map((v) => v.toFixed(3)).join(' '); const step = Math.max(s1, 1 / s1); if (step > max) bad++;
    console.log(`${id} ${m} m  card → 3D figure ×${s1.toFixed(2)}${step > max ? '  STEP' : ''}  (card ${f(r.card)}, figure ${f(r.fig)}, ${r.fig.n} px)   strip → card ×${s2.toFixed(2)}`);
    if (out) r.pics.forEach((u, k) => writeFileSync(`${out}/${id}-${m}-${['figure', 'card', 'strip'][k]}.jpg`, Buffer.from(u.split(',')[1], 'base64')));
  }
  await page.close();
}
await b.close(); srv.close(); process.exit(bad ? 1 : 0);
