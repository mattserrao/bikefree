// The route audit's photographer (22 Dec 2026): one route in the new engine, one page load, every view of its plan.
//   node tools/audit/shoot.mjs <id> <out folder>     views: tools/audit/plan.json { id: { views: [{ s, yaw, why }], bursts: [s], looks: [s], cost: [s] } }
import fs from 'node:fs'; import path from 'node:path'; import { serve, findChrome } from '../lib/harness.mjs'; import { chromium } from 'playwright-core';
const [id, out] = process.argv.slice(2), P = JSON.parse(fs.readFileSync(process.env.PLAN || 'tools/audit/plan.json'))[id], D = path.join(out, id); fs.mkdirSync(D, { recursive: true });
const { server } = await serve(process.cwd()), log = [], shots = [], base = `http://127.0.0.1:${server.address().port}`, save = () => fs.writeFileSync(`${D}/shots.json`, JSON.stringify({ id, shots, log }, null, 1));
const b = await chromium.launch({ executablePath: findChrome(), args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--no-sandbox'] });
const open = async (q, s, W, H) => {
  const p = await b.newPage({ viewport: { width: W, height: H } }); p.setDefaultTimeout(400000);
  p.on('console', (m) => { const t = m.text(); if (/error|warn/.test(m.type()) && !/GPU stall|ReadPixels|software|toNonIndexed/i.test(t) && log.length < 40) log.push(`${q} [${m.type()}] ${t.slice(0, 500)}`); });
  p.on('response', (r) => { if (r.status() >= 400 && !/favicon/.test(r.url())) log.push(`${q} [${r.status()}] ${r.url().replace(base, '')}`); }); p.on('pageerror', (e) => log.push(`${q} [page] ${String(e.stack).slice(0, 500)}`));
  const t = Date.now(); await p.goto(`${base}/tools/showcase/route.html?route=${id}&q=${q}&s=${s}`); await p.waitForFunction('window.viewerReady', null, { polling: 500 }); const f = await p.evaluate(() => window.w.failed2 || null); if (f) log.push(`${q} [failed] ${f}`); console.log(id, q, 'loaded', Date.now() - t, 'ms'); return p;
};
const snap = async (p, name, o, meta) => {
  const t = Date.now();
  try {
    const a = (o.yaw || 0) * Math.PI / 180, q = o.yaw ? { s: o.s, eye: [o.s, 0, 2.6], at: [o.s + 30 * Math.cos(a), 30 * Math.sin(a), 3.4], fov: 62 } : { s: o.s }; q.patient = !!P.patient;
    q.fin = !!o.fin;   // (the finish view: the scene's finishView with its swing done, as the rider sees it once stopped)
    const r = await p.evaluate(async (q) => { let i = await shot(q); const n = w.renderer.domElement;
      if (q.fin) { const fv = w.route.scene.finishView, LF = w._lapFinish, end = LF ? (LF.atM + (fv.coastM ?? 45)) % w.route.total : w.route.turnS || w.route.total, V = () => w.camera.position.clone(); w._fin = null; w._coast = { s: end, v: 0, v0: 9, braking: true }; const pl = w._place(end, fv.lane ?? -.3, { pos: V(), fwd: V(), flat: V() }); w._camInit = true;
        for (let k = 0; k < 160; k++) { w._finishView(fv, pl, end, { pos: end, ridden: 1e9 }, .1, 1); w._updateCamera(pl.pos, pl.flat, pl.fwd, .1, 0); }
        const c = w.camera, d = c.getWorldDirection(V()); i = await shot({ raw: true, eye: c.position.toArray(), at: c.position.clone().addScaledVector(d, 50).toArray(), fov: c.fov }); }
      if (q.patient) { const t0 = performance.now(); w._preload = true; const R = w.pic.render; w.pic.render = () => {}; while (performance.now() - t0 < 9000) { w._lod?.(); w.renderOnce2(); await new Promise((r) => setTimeout(r, 90)); } w.pic.render = R; w._preload = false; w.pic.adapt = 1; w.renderOnce2(); i = { ...i, ...w.pic.info }; } return { i, url: n.toDataURL('image/jpeg', .86) }; }, q);
    fs.writeFileSync(`${D}/${name}.jpg`, Buffer.from(r.url.split(',')[1], 'base64')); shots.push({ file: `${name}.jpg`, s: o.s, yaw: o.yaw || 0, ...meta, calls: r.i.calls, tris: r.i.tris, ms: Date.now() - t });
  } catch (e) { log.push(`[shot ${name}] ${String(e).slice(0, 300)}`); } save();
};
const k5 = (s) => String(Math.round(s)).padStart(5, '0'), yn = (y) => (y ? (y > 0 ? 'R' : 'L') : '');
let p = await open('high', P.views[0].s, 960, 540);
for (const v of P.views) await snap(p, `${v.fin ? 'f' : 'v'}${k5(v.s)}${yn(v.yaw)}`, v, { kind: 'view', why: v.why });   // ({ s, fin: true }: the finish view, file f…)
for (const s of P.bursts || []) for (let k = 0; k < 6; k++) await snap(p, `b${k5(s)}-${k}`, { s: s + 15 * k }, { kind: 'burst', why: `burst from ${s}` });
if (P.looks) for (const look of ['bright', 'golden', 'rain']) { const ok = await p.evaluate((l) => { if (!w.looks[l]) return false; w.setTimeOfDay(l); return true; }, look); if (ok) for (const s of P.looks) await snap(p, `l${k5(s)}-${look}`, { s }, { kind: 'look', why: look }); }
await p.close();
if (P.cost) for (const q of ['balanced', 'low']) { p = await open(q, P.cost[0], 960, 540); for (const s of P.cost) await snap(p, `q${k5(s)}-${q}`, { s }, { kind: 'quality', why: q }); await p.close(); }
save(); await b.close(); server.close(); console.log(id, shots.length, 'shots', log.length, 'log lines');
