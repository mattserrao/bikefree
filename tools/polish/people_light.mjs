#!/usr/bin/env node
// Do the crowd's three ways of being drawn look equally bright? The same people at the same moment as 3D figures, as cards and as the far strip, light and colour
// measured on their own pixels. A step between two of them is what a rider sees as the crowd "lighting up". [18 Dec 2026]
//   node tools/polish/people_light.mjs tokyo:100,7080 [castillo:60 …] [--out dir] [--max 1.08]     exit 1 when a step is larger than --max
import { mkdirSync, writeFileSync } from 'node:fs';
import { serve, findChrome } from '../lib/harness.mjs';
import { fileURLToPath } from 'node:url';
const args = process.argv.slice(2), opt = (k, d) => { const i = args.indexOf(k); return i < 0 ? d : args.splice(i, 2)[1]; };
const out = opt('--out', ''), max = +opt('--max', 1.08), q = opt('--quality', 'balanced'); if (out) mkdirSync(out, { recursive: true });
const srv = await serve(fileURLToPath(new URL('../..', import.meta.url))), { chromium } = await import('playwright-core');
const b = await chromium.launch({ executablePath: findChrome(), args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }); let bad = 0;

async function measure(pos) {
  const w = window.bfWorld, t = w.terrain, real = w._render, t0 = performance.now(); window.preview.seek(pos); w.stop(); w._render = () => {};
  let calm = 0; try { while (performance.now() - t0 < 120000) { w.renderOnce(); w.stop(); if (w.readiness().ready && !t.forestQueue?.length) { if (++calm > 45) break; } else calm = 0; await new Promise((f) => setTimeout(f, 0)); } } finally { w._render = real; }
  w.baked?.bakeNow(); w.effects?.prepare?.(); const rd = t.raceDay, gl = w.renderer.getContext(), W = gl.drawingBufferWidth, H = gl.drawingBufferHeight; if (!rd?.nearCrowd) return null;
  w.rider.group.visible = false; const keep = [rd.frontR, rd.poolR, rd.group.visible];
  const shot = (f, then) => { f(); rd._at = null; for (let k = 0; k < 3; k++) rd.tick(0, w.camera); f(); then?.(); for (let k = 0; k < 4; k++) { w.renderer.shadowMap.needsUpdate = true; w._render(); } const px = new Uint8Array(W * H * 4); gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, px); return [px, w.renderer.domElement.toDataURL('image/jpeg', .9)]; };
  const set = (r, p, v = true, far = 1) => () => { rd.personEase?.value.set(far ? -2 : 900, far ? -1 : 901); rd.frontR = r; rd.poolR = p; rd.group.visible = v; };
  const none = shot(set(0, keep[1], false)), fig = shot(set(45, keep[1])), card = shot(set(0, keep[1])), close = shot(set(45, keep[1], true, 0)), strip = shot(set(0, keep[1]), () => { rd.pool.show([]); rd.cardNear.value = -100; }); [rd.frontR, rd.poolR, rd.group.visible] = keep;
  const lin = (v) => ((v / 255) ** 2.2), diff = (a, c, i) => Math.abs(a[i] - c[i]) + Math.abs(a[i + 1] - c[i + 1]) + Math.abs(a[i + 2] - c[i + 2]);
  // (only pixels that are a person in both pictures, away from outlines: both differ from the empty street, the neighbours too; and that the two ways of drawing share)
  const person = (a) => { const m = new Uint8Array(W * H); for (let i = 0, p = 0; p < m.length; i += 4, p++) m[p] = diff(a, none[0], i) > 30 ? 1 : 0; return m; };
  const pair = (a, c) => {
    const A = person(a), C = person(c), s = [[0, 0, 0], [0, 0, 0]], all = []; let n = 0;
    for (let y = 3; y < H - 3; y++) for (let x = 3; x < W - 3; x++) { const p = y * W + x; if (!A[p] || !C[p] || !A[p - 3] || !A[p + 3] || !C[p - 3] || !C[p + 3] || !A[p - 3 * W] || !C[p + 3 * W]) continue; const i = p * 4; if (!diff(a, c, i)) continue; n++; const l = [0, 0]; for (let k = 0; k < 3; k++) { const u = lin(a[i + k]), v = lin(c[i + k]); s[0][k] += u; s[1][k] += v; const w = [.2126, .7152, .0722][k]; l[0] += u * w; l[1] += v * w; } all.push(Math.log((l[0] + .004) / (l[1] + .004))); }
    const Y = (q) => (q[0] * .2126 + q[1] * .7152 + q[2] * .0722) / Math.max(1, n); all.sort((u, v) => u - v); return { n, step: Y(s[0]) / Y(s[1]), mid: Math.exp(all[all.length >> 1] || 0), a: s[0].map((v) => v / Math.max(1, n)), b: s[1].map((v) => v / Math.max(1, n)) };
  };
  const whole = (a) => { const m = person(a); let n = 0, s = 0; for (let p = 0, i = 0; p < m.length; p++, i += 4) if (m[p]) { n++; s += .2126 * lin(a[i]) + .7152 * lin(a[i + 1]) + .0722 * lin(a[i + 2]); } return s / Math.max(1, n); };
  return { far: whole(card[0]) / whole(strip[0]), hand: pair(fig[0], card[0]), near: pair(close[0], fig[0]), pics: [fig[1], card[1], close[1], strip[1]] };
}
for (const a of args) {
  const [id, at] = a.split(':'), page = await b.newPage({ viewport: { width: 960, height: 540 } }); page.setDefaultTimeout(0); const ms = at.split(',').map(Number);
  await page.goto(`${srv.base}/tools/world-preview.html?park=${id}&clean=1&quality=${q}&pos=${ms[0]}`); await page.waitForFunction(() => window.bfWorld?.terrain && (window.bfWorld.terrain.kit || !window.bfWorld.stylized) && window.bfWorld._camInit && window.bfWorld.rider?.triangles, null, { polling: 300 });
  for (const m of ms) {
    const r = await page.evaluate(measure, m); if (!r) { console.log(`${id} ${m}: no crowd`); continue; }
    const { hand: h, near: c } = r, f = (v) => v.map((x) => x.toFixed(3)).join(' '), two = (v) => Math.max(v, 1 / v) || 1, step = Math.max(two(h.mid), two(h.step) / 1.08); if (step > max) bad++;   // (the middle pixel is the light; the mean also holds arms caught in another frame of a wave: allowed as much again)
    console.log(`${id} ${m} m  card → 3D figure ×${h.step.toFixed(2)} (middle pixel ×${h.mid.toFixed(2)})${step > max ? '  STEP' : ''}  card ${f(h.b)}, figure ${f(h.a)}, ${h.n} px   then, coming close, ×${c.step.toFixed(2)}   (far strip → card ×${r.far.toFixed(2)})`);
    if (out) r.pics.forEach((u, k) => writeFileSync(`${out}/${id}-${m}-${['figure', 'card', 'close', 'strip'][k]}.jpg`, Buffer.from(u.split(',')[1], 'base64')));
  }
  await page.close();
}
await b.close(); srv.close(); process.exit(bad ? 1 : 0);
