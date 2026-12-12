// Snapshots of a free-ride road graph's world (PGH), headless: tools/pgh-preview.html in Chrome.
//
//   node tools/snap_pgh.mjs <name>@<lat>,<lon>[,<dir +|->][@<metres>][#look:<lat>,<lon>[,<h>[,<m>]]] …   (#look: a rider's-eye view of a thing from the nearest road; --time night|morning|golden|ride:0.7)  [--software] [--size 1280x720] [--time midday] [--out tools/snapshots]
//   node tools/snap_pgh.mjs point@40.4413,-80.0105 hotmetal@40.4300,-79.9605,+@60
//   name@lat,lon@at#eyeLat,eyeLon,eyeUp,lookLat,lookLon,lookUp   a free camera: eye and target by lat/lon, each so
//                  many metres above the ground (or the water) there
//   --view 60,40   an overview: the camera 60 m behind and 40 m above the rider (writes pgh-<name>-view.png)
//   --quality low  the world at a quality tier (low | balanced | high)
//
// Each shot starts the free ride on the edge nearest the spot (dir: which way along it) and places the rider
// <metres> along the path (default 40). Writes <out>/pgh-<name>.png and prints frame stats.
import { readFile, mkdir } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { resolve, join, normalize, extname, relative, isAbsolute } from 'node:path';
import { fileURLToPath } from 'node:url';
import { serve, findChrome } from './lib/harness.mjs';

const ROOT = fileURLToPath(new URL('../', import.meta.url));
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); if (i < 0) return d; const v = args[i + 1]; args.splice(i, 2); return v; };
const flag = (k) => { const i = args.indexOf(k); if (i < 0) return false; args.splice(i, 1); return true; };
const software = flag('--software');
const qc = flag('--qc');   // (tools/qc_map.mjs: the page's QC probes on)
const [width, height] = opt('--size', '1280x720').split('x').map(Number);
const view = opt('--view', null);   // "<back>,<up>": an overview camera this far behind and above the rider
const evalJs = opt('--eval', null);
const tone = opt('--tone', null);   // [render wave 1, V2] ?tone=aces|agx|neutral (the tone-mapping look test; Neutral is the default)   // run in the page after the frame (the world as `w`, THREE as `T`): its result is printed
const preJs = opt('--pre', null);   // run in the page before the frame is drawn (the world as `w`)
const quality = opt('--quality', 'balanced');
const frozen = flag('--frozen');   // [blocks] seeded Math.random + a frozen clock (the refactor guard: tools/toolbox_guard.mjs)
const jsonOut = opt('--json', null);   // [blocks] write the shots' stats here (the guard reads it)
const ua = opt('--ua', null);   // a user agent (e.g. an iPhone's: the phones' memory caps)
const time = opt('--time', 'midday'), out = opt('--out', 'tools/snapshots'), graph = opt('--graph', 'routes/cities/pgh.json');
const chrome = opt('--chrome', findChrome());
const { server } = await serve(ROOT, { onMissing: (p) => { if (process.env.SNAP_DEBUG) console.log('404', p); } });   // (tools/lib/harness.mjs: code review P9)
const base = `http://127.0.0.1:${server.address().port}`;
const { chromium } = await import('playwright-core');
const browser = await chromium.launch({ executablePath: chrome, args: software ? ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] : ['--ignore-gpu-blocklist', '--enable-gpu'] });
const page = await browser.newPage({ viewport: { width, height }, ...(ua ? { userAgent: ua } : {}) });
if (frozen) await page.addInitScript(() => {
  let s = 0x9e3779b9; Math.random = () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const T0 = 1767268800000; let tick = 0; window.__tick = (ms) => { tick += ms; };
  // the clock creeps 1 ms per read so time-sliced builds still finish; the same reads give the same times every run
  performance.now = () => 1000 + (tick += 0.001); Date.now = () => T0 + Math.floor(tick);
  // no GPU timer: graph-world's Balanced lite post (2× MSAA + contact AO, _liteOn) is gated on the timer's measured frame,
  // real GPU time that the frozen clock can't pin. Under SwiftShader the extension exists but its first result lands
  // after a varying number of frames: when one landed before the still (a slow, busy run) the lite post went off — one
  // draw call and one triangle fewer and no AO, 2.4 % of SKAN country's pixels (the guard's "#84 changed skan:country",
  // 27 Nov). Without the timer the lite post is always on, as on a browser with none (Safari).
  for (const C of [globalThis.WebGL2RenderingContext, globalThis.WebGLRenderingContext]) {
    if (!C) continue;
    const get = C.prototype.getExtension;
    C.prototype.getExtension = function (name) { return /disjoint_timer_query/i.test(name) ? null : get.call(this, name); };
  }
});
const rows = [];
const errors = [];
page.on('pageerror', (e) => errors.push(e.message));
page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
page.on('console', (m) => { if (process.env.SNAP_DEBUG && (['error', 'warning'].includes(m.type()) || (process.env.SNAP_DEBUG === '2' && /city|error|Error/.test(m.text())))) console.log('  console:', m.text().slice(0, 300)); });
page.on('pageerror', (e) => { if (process.env.SNAP_DEBUG) console.log('  pageerror:', e.message, (e.stack || '').split('\n').slice(0, 3).join(' | ')); });
await mkdir(resolve(ROOT, out), { recursive: true });
for (const spec of args) {
  const [main, cam] = spec.split('#');
  const [name, where, at] = main.split('@');
  // (<name>@preset:<id>@<metres>: a preset route's own line, the rider <metres> along it)
  const preset = where.startsWith('preset:') ? where.slice(7) : null;
  const [lat, lon, dir] = preset ? [] : where.split(',');
  errors.length = 0;
  const t0 = Date.now();
  // ([fidelity 2, item 8] SNAP_HEAP=1: the heap after a forced GC, and the top live allocation sites — how NYC's
  //  landmark builders were found holding ~160 MB)
  const cdp = process.env.SNAP_HEAP ? await page.context().newCDPSession(page) : null; if (cdp) { await cdp.send('HeapProfiler.enable'); await cdp.send('HeapProfiler.startSampling', { samplingInterval: 65536 }); }
  await page.goto(`${base}/tools/pgh-preview.html?${new URLSearchParams({ ...Object.fromEntries(new URLSearchParams(process.env.SNAP_QUERY || '')), graph, ...(preset ? { preset } : { lat, lon, dir: dir || '+' }), at: at || 40, time, quality, ...(qc ? { qc: 1 } : {}), ...(tone ? { tone } : {}) })}`);
  await page.waitForFunction(() => window.bfWorld && window.bfWorld.readiness().ready, null, { timeout: +(process.env.SNAP_WAIT || 240000), polling: 500 })
    .catch(async (e) => { console.log('  not ready:', await page.evaluate(() => JSON.stringify([window.bfWorld?._frames, window.bfWorld?._nearTiles?.length, window.bfWorld?.tiles?.size, window.bfWorld?.readiness?.()?.steps?.map((s) => s.p)])).catch(() => '?'), errors.slice(0, 3)); throw e; });
  // ([open items, 6 Dec] the city round the camera built in full before the still: its sectors load asynchronously, so a
  //  still taken while some were in flight caught a few tiles fewer — SKAN High read 179–281 draw calls run to run)
  await page.waitForFunction(() => {
    const w = window.bfWorld, c = w.camera.position;
    for (let k = 0; k < 20; k++) { w._stream(c.x, c.z, 50); w.city?.stream(c.x, c.z, 50); }
    const loading = w.city?.sectors ? [...w.city.sectors.values()].some((s) => s.state !== 'ready' && s.state !== 'failed' && s.state !== undefined && s.state !== 'idle') : false;
    return !w._queued && !w.city?.queued && !loading;
  }, null, { timeout: +(process.env.SNAP_WAIT || 240000), polling: 500 }).catch(() => console.log('  (the city was still streaming at the still)'));
  const stats = await page.evaluate(([view, cam, pre, frozen, time]) => {
    const w = window.bfWorld;
    w.stop();
    // ([11 Dec] --time night|morning|golden: the world's own start-up re-applies its default time after the preview page
    //  set ours, so every still came out at midday; set it again here, on the stopped world, before the frame)
    if (time && time !== 'midday' && !time.startsWith('ride')) { const ft = w.fixedTime; w.fixedTime = null; w._timeSet = true; w.setTimeOfDay(time); w.fixedTime = ft; }   // (a map's fixed time would hold it)
    if (pre) (0, eval)(`(w) => { ${pre} }`)(w);
    // --frozen: the chase camera exactly on its pose (its smoothing otherwise depends on how many frames ran before
    // the world was ready, which follows wall time: two runs of the same code then differ by a few % of pixels)
    if (frozen && w._pose && w._updateCamera) { w._camInit = false; w._updateCamera(w._pose.pos, w._pose.flat, w._pose.fwd, 0); }
    if (cam && cam.startsWith('look:')) {
      // ([11 Dec] open items: "free-camera snapshots misframe raised targets") #look:<lat>,<lon>[,<h>[,<m>]] — a rider's-eye
      // view of a thing: the eye 2.2 m up on the road nearest the target, <m> (default 35) along it, looking at the
      // target <h> m (default 2) above its ground. Never under the ground, never behind a hill the road doesn't see.
      // (or a target found in the world: placed=<asset>/<i> — Long Valley's country pieces where they ended up;
      //  moment=<ferries|boats|gliders|balloons|flocks>/<i> — a moving piece where it is now, looked at at its own height)
      const parts = cam.slice(5).split(','), gy = (x, z) => Math.max(w._groundH(x, z), w.poolAt(x, z));
      let t, lh, dm, absY = null;
      if (/^(placed|moment)=/.test(parts[0])) {
        const [kind, ref] = parts[0].split('='), [nm, idx = 0] = ref.split('/'), H = w.heroes?.host || {};
        if (kind === 'placed') { const hit = (H.lvCountryPlaced || []).filter((q) => q[0] === nm)[+idx]; if (!hit) throw new Error(`no placed ${ref}`); t = { x: hit[1], z: hit[2] }; }
        else {
          const M = H.lvMomentSet, it = M?.[nm]?.[+idx]; if (!it) throw new Error(`no moment ${ref}`);
          const a = it.herd?.instanceMatrix.array, p = it.o?.group?.position || { x: a[12], y: a[13], z: a[14] };
          t = { x: p.x, z: p.z }; absY = p.y;
        }
        lh = +(parts[1] ?? 2); dm = +(parts[2] ?? 35);
      } else { const [la, lo] = parts.map(Number); t = w.proj.toLocal(la, lo); lh = +(parts[2] ?? 2); dm = +(parts[3] ?? 35); }
      let best = null;
      for (const e of w.G.edges) for (let i = 0; i <= e.n; i++) { const d = Math.hypot(e.x[i] - t.x, e.z[i] - t.z); if (!best || d < best.d) best = { d, e, i }; }
      const { e, i } = best, cum = [0];
      for (let k = 1; k <= e.n; k++) cum.push(cum[k - 1] + Math.hypot(e.x[k] - e.x[k - 1], e.z[k] - e.z[k - 1]));
      // (the eye up the road on the side with more road; on a short edge, as far as it goes)
      const want = cum[i] + dm <= cum[e.n] ? cum[i] + dm : Math.max(0, cum[i] - dm);
      let j = 0; while (j < e.n && cum[j + 1] < want) j++;
      const f = Math.min(1, (want - cum[j]) / Math.max(1e-3, cum[j + 1] - cum[j])), ex = e.x[j] + (e.x[j + 1] - e.x[j]) * f, ez = e.z[j] + (e.z[j + 1] - e.z[j]) * f;
      const ey = (e.ele ? e.ele[j] + (e.ele[j + 1] - e.ele[j]) * f : gy(ex, ez)) + 2.2;
      if (absY != null) {
        // (a moving piece in the air: looked at from <m> metres off, on the road's side of it, a little below it — the
        //  road can be a kilometre from a balloon, where it is a dot)
        //  (the side whose ground is lowest at that distance: a glider over a ridge is seen from the valley side)
        let cx = 0, cz = 0, lo = Infinity;
        for (let k = 0; k < 12; k++) { const a = k * Math.PI / 6, x = t.x + Math.cos(a) * dm, z = t.z + Math.sin(a) * dm, g = gy(x, z); if (g < lo) { lo = g; cx = x; cz = z; } }
        w.camera.position.set(cx, Math.max(lo + 2, absY - dm * .2), cz);
        const MS = w.heroes?.host?.lvMomentSet; w.camera.updateMatrixWorld(); for (const o of MS?.movers || []) MS.showLod?.(o, w.camera);   // (its LOD as seen from here, not from the rider)
      } else w.camera.position.set(ex, Math.max(ey, gy(ex, ez) + 1.5), ez);
      w.camera.lookAt(t.x, absY != null ? absY + lh : gy(t.x, t.z) + lh, t.z);
      w._lookDebug = { roadM: +best.d.toFixed(1), edge: e.name, eye: [+ex.toFixed(1), +ez.toFixed(1)] };
    } else if (cam) {
      const [ea, eo, eu, la, lo, lu] = cam.split(',').map(Number), y = (p) => Math.max(w._groundH(p.x, p.z), w.poolAt(p.x, p.z));
      const e = w.proj.toLocal(ea, eo), t = w.proj.toLocal(la, lo);
      w.camera.position.set(e.x, y(e) + eu, e.z); w.camera.lookAt(t.x, y(t) + lu, t.z);
    } else if (view) {
      const [back, up] = view.split(',').map(Number), r = w.rider.group.position, f = w._pose.flat;
      w.camera.position.set(r.x - f.x * back, r.y + up, r.z - f.z * back); w.camera.lookAt(r.x + f.x * back * 0.6, r.y, r.z + f.z * back * 0.6);
    }
    for (let k = 0; k < 400; k++) w._stream(w.camera.position.x, w.camera.position.z, 1e9);
    // the baked light (CNY, SKAN: golden hour) for this view, at once
    if (w.baked) { w.baked.bakeNow(); w.baked.tick(1); w.baked.tick(1); }
    // the tree engine sorts its trees round the camera it last ticked with: once more for this (moved) camera
    w.camera.updateMatrixWorld();
    w.heroes?.host?.lvLandmarks?.refresh?.(w.camera);   // (Long Valley's instanced pillars written for this camera)
    if (w.heroes?.host?.distanceLods) w.heroes.tick?.(0, 0);   // ([10 Dec] the heroes' distance LODs for this (moved) camera: a free camera's still had kept the rider's bands)
    w.city?.lods?.(w.camera.position);   // (the city's near / far pieces and the kit's home detail for this camera: chunks the loop above built are otherwise drawn with their defaults)
    w.city?.oldGrowth?.prepare(w.camera);   // (an old-growth hero area's near pieces: built now for this camera)
    if (w.city?.forest) { w.city.forest._at = null; w.city.forest._lastRebuild = -99; w.city.forest.tick(w.camera); w.city.forest.impMat.uniforms.uNow.value = 1e9; }   // (every tile's impostors in: no dissolve in a still)
    w.effects?.prepare?.();   // (time-sliced effects — the canopy shade's map — finished for this camera)
    // [visual rework] 15 frames first: the TAA's history and the auto-exposure settle (the first is the unresolved one)
    for (let k = 0; k < 15; k++) { if (frozen) w.renderer.shadowMap.needsUpdate = true; if (w._draw) w._draw(); else w.renderer.render(w.scene, w.camera); }
    w.renderer.info.autoReset = false; w.renderer.info.reset();
    if (frozen) w.renderer.shadowMap.needsUpdate = true;   // (--frozen: the live shadows drawn for this frame, as snap_scene does, not left from whichever frame last drew them)
    if (w._draw) w._draw(); else w.renderer.render(w.scene, w.camera);   // (the world's own draw: its post pass)
    const i = w.renderer.info.render;
    const up = window.route.netRide.upcoming(w.p);
    return { bridges: `${w._bridgesState} ${w.bridges?.count ?? ''}`, calls: i.calls, triangles: i.triangles, tiles: [...w.tiles.values()].filter((t) => t.built).length, next: `${up.node.name} in ${Math.round(up.distTo)} m: ${up.options.map((o) => o.label).join(' / ')}` };
  }, [view, cam, preJs, frozen, time]);
  // ([open items, 6 Dec] a garbage collection first: the heap the bench reads is what's kept, not what's waiting to go)
  { const g = await page.context().newCDPSession(page); await g.send('HeapProfiler.collectGarbage').catch(() => {}); await g.detach().catch(() => {}); }
  if (evalJs) console.log('  eval:', JSON.stringify(await page.evaluate(async (code) => { const w = window.bfWorld; const T = await import('/vendor/three.js'); return eval(code); }, evalJs)));
  const file = resolve(ROOT, out, `pgh-${name}${view || cam ? '-view' : ''}.png`);
  await page.screenshot({ path: file, timeout: 180000 });
  if (cdp) { const h0 = await page.evaluate(() => performance.memory.usedJSHeapSize); await cdp.send('HeapProfiler.collectGarbage'); const h1 = await page.evaluate(() => performance.memory.usedJSHeapSize); console.log(`HEAP gc ${Math.round(h0 / 1e6)} → ${Math.round(h1 / 1e6)} MB`); const { profile } = await cdp.send('HeapProfiler.stopSampling'); const by = new Map(); const walk = (n, stack) => { const f = `${n.callFrame.functionName || '(anon)'} ${n.callFrame.url.split('/').slice(-1)[0]}:${n.callFrame.lineNumber}`; const self = (n.selfSize || 0); if (self) by.set(f, (by.get(f) || 0) + self); for (const c of n.children || []) walk(c); }; walk(profile.head); console.log('HEAP ' + [...by].sort((a, b) => b[1] - a[1]).slice(0, 30).map(([f, b]) => `${(b / 1e6).toFixed(0)}MB ${f}`).join('\nHEAP ')); }
  const rel = relative(ROOT, file), shown = rel.startsWith('..') || isAbsolute(rel) ? file : rel;   // (an --out outside the repo: the absolute path, not a mangled slice)
  rows.push({ shot: spec, file: shown, calls: stats.calls, triangles: stats.triangles, errors: [...errors] });
  console.log(`${name}: bridges ${stats.bridges}, ${stats.calls} draw calls, ${(stats.triangles / 1e6).toFixed(2)} M triangles, ${stats.tiles} tiles · next ${stats.next} · ${((Date.now() - t0) / 1000).toFixed(1)} s → ${shown}${errors.length ? `\n  errors: ${errors.slice(0, 3).join(' | ')}` : ''}`);
}
if (jsonOut) { const { writeFile } = await import('node:fs/promises'); await writeFile(resolve(ROOT, jsonOut), JSON.stringify({ rows }, null, 1)); }
await browser.close();
server.close();
