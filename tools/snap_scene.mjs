#!/usr/bin/env node
// Scene snapshots: render 3D route views headlessly and save them as images, with the
// draw calls and triangles each view costs. The visual half of course QC.
//
//   npm run snap -- route28@10650 route28@19050:morning route28@16200 pittsburgh
//   node tools/snap_scene.mjs --out tools/snapshots --quality high bigsur@21800:golden:fall
//
// A shot is  <park>[@metres][:time][:season][:weather], always from the chase camera (the only one):
// time midday|morning|afternoon|golden|night, season summer|fall, weather clear|marine|clouds|rain|smoke,
// look gentle|bold|current (default: the scene's own look; current = no cartoon).
// No @metres = the scene's preview spot.
// --post <js>: run after the frame on the world (w) with THREE (T), its result printed as '  eval: <json>'.
// --phone: as an iPhone held upright draws it (use with --quality low).
// Options: --out <dir> (default tools/snapshots), --quality low|balanced|high, --size 1280x720, --dpr 2 (a Retina screen),
// --arches 22350:START:Avalanche Creek,47310:FINISH:Logan Pass (the start / finish arches),
// --path e1+,e3+ (a route with a ride network: follow that path through its junctions; @metres along the path),
// --chrome <path> (default: CHROME env, else the usual Mac/Linux locations), --software (no GPU).
// --areas-now (a city of areas: build the path's other areas at once, not in frame slices),
// --eval '<js>' (run with the world as `w` just before the frame: `w.terrain.subway.t = 95` puts the trains at 95 s),
// --far (wait for the real far horizon), --settle <s> (let the world run that long first: trees and near detail in), --png (lossless), --fingerprint (hash of every object for refactor checks, with a frozen clock, seeded
// random and no streamed real horizon, so runs repeat exactly; see tools/toolbox_guard.mjs).
import { readFile, mkdir, writeFile } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { extname, join, dirname, normalize, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { serve, findChrome } from './lib/harness.mjs';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2);
const opt = (name, dflt) => { const i = args.indexOf(name); if (i < 0) return dflt; const v = args[i + 1]; args.splice(i, 2); return v; };
const flag = (name) => { const i = args.indexOf(name); if (i < 0) return false; args.splice(i, 1); return true; };
const out = opt('--out', 'tools/snapshots');   // relative to the repo, or an absolute path
const quality = opt('--quality', 'balanced');
const arches = opt('--arches', null);   // course arches: <startM>[:TITLE[:sub]][,<finishM>[:TITLE[:sub]]] (js/world/toolbox/roadside/course-arches.js)
const pathKeys = opt('--path', null);   // a ride network's path (e1+,e3+): @metres are then path metres (js/network.js)
const areaId = opt('--area', null);     // a city of areas (PLAN 5.4): draw this area (while it covers the spot), not the one the path would pick
const phone = flag('--phone');   // [mobile quality] as an iPhone 15 held upright draws it: its user agent, a touch screen, 393 × 793 at 3× (with --quality low: what phones get)
const [width, height] = opt('--size', phone ? '393x793' : '1280x720').split('x').map(Number);
const dpr = Number(opt('--dpr', phone ? '3' : '1'));   // device pixel ratio (2 = a Retina screen: the canvas renders at twice the size)
const software = flag('--software');
const breakdown = flag('--breakdown');   // list draw calls by object
const png = flag('--png');
const settle = Number(opt('--settle', '0'));   // [colombia, 13 Dec] seconds the world keeps running before the frame: the tree engine's trees, the
// building detail and the impostors fill in over frames after the kit is in — a still taken at once had none (and an empty
// impostor set's endless instance count read as "Infinity" triangles)   // [toolbox] lossless PNG instead of JPEG (pixel-exact refactor checks)
const fingerprint = flag('--fingerprint');   // [toolbox] hash of every mesh, matrix, attribute and material in the scene
const postJs = opt('--post', null);   // run in the page after the frame (the world as `w`, THREE as `T`; may return a promise): printed as '  eval: <json>' (tools/qc.mjs: the GPU check)
const evalJs = opt('--eval', null);   // JavaScript run on the stopped world (as `w`) before each frame, e.g. to set the subway trains' clock
const waitFar = flag('--far');   // stylized scenes: wait (up to 2 min) for the real far horizon to stream in, so the ~1.5 km hand-off is drawn
const areasNow = flag('--areas-now');   // a city of areas: build the other areas at once (world.areaBudget Infinity), not in frame slices — headless frames can be slow enough that a second area takes minutes
const chrome = opt('--chrome', findChrome());
if (!args.length) { console.log('usage: npm run snap -- <park>[@metres][:camera][:time][:season][:weather][:gentle|bold|current|standard] …'); process.exit(1); }

const LOOKS = ['gentle', 'bold', 'current', 'standard'];   // current = no cartoon look, whatever the scene says; standard = the toolbox standard (gentle + baked light)
const OLD_CAMERAS = ['chase', 'drone', 'vista', 'side', 'eye'];   // retired: ignored with a warning
const TIMES = ['midday', 'morning', 'afternoon', 'golden', 'night'];
const WEATHERS = ['clear', 'marine', 'clouds', 'rain', 'smoke'];
const shots = args.map((spec) => {
  const [where, ...tags] = spec.split(':');
  const [park, pos] = where.split('@');
  const old = tags.find((t) => OLD_CAMERAS.includes(t) && t !== 'chase');
  if (old) console.warn(`${spec}: the ${old} camera was retired; using the chase camera`);
  const shot = { spec, park, pos, time: tags.find((t) => TIMES.includes(t)), season: tags.find((t) => ['summer', 'fall'].includes(t)), weather: tags.find((t) => WEATHERS.includes(t)), look: tags.find((t) => LOOKS.includes(t)) };
  shot.name = [park, pos, shot.time, shot.season, shot.weather, shot.look].filter(Boolean).join('-');
  return shot;
});

// a tiny static server for the repo (the preview needs http, not file://)
const { server } = await serve(ROOT);   // (tools/lib/harness.mjs: code review P9)
const base = `http://127.0.0.1:${server.address().port}`;

let chromium;
try { ({ chromium } = await import('playwright-core')); }
catch { console.error('Needs playwright-core: npm install'); server.close(); process.exit(1); }
const proxy = process.env.HTTPS_PROXY ? { server: process.env.HTTPS_PROXY, bypass: '127.0.0.1,localhost' } : undefined;   // tile downloads behind a proxy
const browser = await chromium.launch({ executablePath: chrome, proxy,
  args: [...(software ? ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] : ['--ignore-gpu-blocklist', '--enable-gpu']), '--enable-precise-memory-info', ...(process.env.SNAP_GC ? ['--js-flags=--expose-gc'] : [])] });
const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: dpr, ...(phone ? { isMobile: true, hasTouch: true, userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1' } : {}) });
// [toolbox] --fingerprint: a seeded Math.random and a clock that only moves when asked, so two builds of the
// same scene are byte-identical (water, weather and traffic otherwise depend on wall time)
if (fingerprint) await page.addInitScript(() => {
  let s = 0x9e3779b9; Math.random = () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const T0 = 1767268800000; let tick = 0; window.__tick = (ms) => { tick += ms; };
  performance.now = () => 1000 + tick; Date.now = () => T0 + tick;
  const raf = window.requestAnimationFrame.bind(window); window.requestAnimationFrame = (cb) => raf(() => cb(1000 + tick));
});
page.setDefaultTimeout(0);
const errors = [];
page.on('pageerror', (e) => errors.push(e.message + ' @ ' + (e.stack || '').split('\n').slice(1, 4).join(' | ')));
if (process.env.SNAP_ERRS) { page.on('pageerror', (e) => console.error('PAGEERROR', e.message, (e.stack || '').split('\n').slice(1, 3).join(' | '))); page.on('console', (m) => { if (m.type() === 'error') console.error('CONSOLE', m.text()); }); }
page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
await mkdir(resolve(ROOT, out), { recursive: true });
const rows = [];
for (const shot of shots) {
  const t0 = Date.now(); errors.length = 0;
  // (SNAP_QUERY=k=v&…: extra preview parameters, e.g. release=1 — the app's geometry release, for the heap)
  const q = new URLSearchParams({ ...Object.fromEntries(new URLSearchParams(process.env.SNAP_QUERY || '')), park: shot.park, clean: '1', quality, ...(shot.pos ? { pos: shot.pos } : {}), ...(pathKeys ? { path: pathKeys } : {}), ...(areaId ? { area: areaId } : {}), ...(shot.time ? { time: shot.time } : {}), ...(shot.season ? { season: shot.season } : {}), ...(shot.weather ? { weather: shot.weather } : {}), ...(shot.look === 'standard' ? { standard: '1' } : shot.look ? { look: shot.look === 'current' ? 'none' : shot.look } : {}), ...(fingerprint ? { horizon: '0' } : {}), ...(arches ? { arches } : {}) });
  await page.goto(`${base}/tools/world-preview.html?${q}`);
  if (breakdown) await page.evaluate(() => { window.__breakdown = true; });
  if (areasNow) { await page.waitForFunction(() => window.bfWorld, null, { timeout: +(process.env.SNAP_WAIT || 180000), polling: 200 }); await page.evaluate(() => { window.bfWorld.areaBudget = { urgent: Infinity, soon: Infinity, ahead: Infinity }; }); }
  await page.evaluate(([p, f]) => { window.__png = p; window.__fingerprint = f; }, [png, fingerprint]);   // [toolbox]
  await page.waitForFunction(() => window.bfWorld?.terrain && (window.bfWorld.terrain.kit || !window.bfWorld.stylized) && window.bfWorld._camInit && window.bfWorld.rider?.triangles, null, { timeout: +(process.env.SNAP_WAIT || 180000), polling: 500 });
  // a city of areas: wait until the areas the path reaches soon are built too (resident, hidden), as at a portal
  await page.waitForFunction(() => { const w = window.bfWorld; return !w._multi || (w._resT != null && [...w.path.areasNear(w.p)].every((id) => w.areas.get(id)?.ready) && [...w.areas.values()].every((a) => a.ready)); }, null, { timeout: +(process.env.SNAP_WAIT || 180000), polling: 500 });
  // streamed terrain (non-stylized and wireframe scenes): wait until the visible tiles are in
  await page.waitForFunction(() => { const w = window.bfWorld; if (w.stylized) return true; const c = w.camera.position; w.terrain.update(c.x, c.z); return w.terrain.loadingCount === 0 && w.terrain.stats.ready > 4; }, null, { timeout: +(process.env.SNAP_WAIT || 180000), polling: 1000 });
  if (waitFar) await page.waitForFunction(() => { const w = window.bfWorld; return !w.farTerrain || w._farOn; }, null, { timeout: 120000, polling: 1000 }).catch(() => console.warn(`${shot.spec}: no real far horizon after 2 min (offline?)`));
  // [osn detail] a scene with a trim sheet: its atlas (Ultra: and the normal map) is in before the frame
  await page.waitForFunction(() => !window.bfWorld?.terrain?.config?.trimSheet || window.bfWorld.qualityKey === 'low' || window.__bfTrimReady, null, { timeout: +(process.env.SNAP_WAIT || 180000), polling: 500 });
  if (settle > 0) await page.waitForTimeout(settle * 1000);
  // stop the loop, let every queued scenery tile build, then draw one frame and read it back
  // ([open items, 6 Dec] a garbage collection first: the heap the bench reads is what's kept, not what's waiting to go)
  { const g = await page.context().newCDPSession(page); await g.send('HeapProfiler.collectGarbage').catch(() => {}); await g.detach().catch(() => {}); }
  const r = await page.evaluate(async ([evalJs, SOFTWARE]) => {
    const w = window.bfWorld, t = w.terrain, c = w.camera.position;
    // (--fingerprint needs THREE: imported here, before the frame — an await between the render and the readback
    // lets the browser present and clear the WebGL drawing buffer, and every still came back blank)
    const THREE = window.__fingerprint ? await import('/vendor/three.js') : null;
    w.stop();
    // ([legacy restore, 12 Dec] the 11 Dec "hide the sky dome in software stills" is gone: the white-out it hid wasn't
    //  SwiftShader's — the dome sat on a reversed depth buffer's near plane on every GPU with EXT_clip_control (fixed in
    //  toolbox/effects/sky.js); stills show the dome again, so they show what the rider sees)
    if (evalJs) new Function('w', evalJs)(w);
    for (let k = 0; k < 600 && (t.forestQueue?.length || k < 2); k++) { t._lastX = Infinity; t.update(c.x, c.z); }
    // ([colombia, 13 Dec] the tree engine folds new forest tiles in on its own tick, which the stopped loop never runs: a still
    //  taken before it had happened drew no trees and an empty impostor set — its endless instance count read as "Infinity")
    t._te?.tick?.(w.camera);
    t.city?.streetKit?.flush();   // [street-kit] chunks whose kit work is still queued
    window.__bake = w.baked?.bakeNow();   // [baked-light] build the static scenery and bake before the one frame
    t.city?.streetKit?.flush();   // [street-kit] kit work queued by the chunks the bake just built
    w.effects?.prepare?.();   // [zwift-look] time-sliced effects (the canopy shade's map) finished for this camera
    w.renderer.info.autoReset = false; w.renderer.info.reset();
    // [w2-budget] --breakdown: the frame's real draw calls by object name (wraps renderBufferDirect for the one frame;
    // the shadow pass calls it with no scene)
    const exact = {}, rbd = w.renderer.renderBufferDirect;
    if (window.__breakdown) w.renderer.renderBufferDirect = function (cam, scene, geo, mat, obj, group) {
      const key = (scene ? '' : 'shadow: ') + (obj.name || obj.parent?.name || mat?.name || obj.type).replace(/-?[0-9]+/g, '#').slice(0, 44);
      const n = (group ? group.count : geo.index ? geo.index.count : geo.attributes.position?.count || 0) / 3 * (obj.isInstancedMesh ? obj.count : 1);
      const e = (exact[key] ||= [0, 0]); e[0]++; e[1] += n;
      return rbd.apply(this, arguments);
    };
    // the app's own frame: with the post-processing chain where the scene has one (Big Sur)
    // [visual rework] 15 frames first (counted apart): the TAA's history and the auto-exposure settle
    const auto = w.renderer.info.autoReset, rbd2 = w.renderer.renderBufferDirect; w.renderer.renderBufferDirect = rbd;
    for (let k = 0; k < 15; k++) { w.renderer.shadowMap.needsUpdate = true; if (w._render) w._render(); else w.renderer.render(w.scene, w.camera); }
    w.renderer.renderBufferDirect = rbd2; w.renderer.info.reset(); w.renderer.info.autoReset = auto;
    w.renderer.shadowMap.needsUpdate = true;   // the ride redraws shadows only as needed
    if (w._render) w._render(); else w.renderer.render(w.scene, w.camera);
    // read the frame back in the same task as the render (nothing asynchronous before this line: see above)
    const url = w.renderer.domElement.toDataURL(window.__png ? 'image/png' : 'image/jpeg', .9);
    const info = w.renderer.info.render;
    w.renderer.renderBufferDirect = rbd;   // [w2-budget]
    let breakdown = null;
    if (window.__breakdown) {
      breakdown = Object.entries(exact).sort((a, b) => b[1][0] - a[1][0]).slice(0, 40).map(([k, [n, t]]) => [k, n, t]);   // [w2-budget]
    }
    // [toolbox] --fingerprint: one hash per object of its geometry, transforms and material settings, so a refactor
    // can prove the scene is built identically (pixels alone miss off-screen changes)
    let fp = null;
    if (window.__fingerprint) {
      const H = (h, bytes) => { for (let i = 0; i < bytes.length; i++) h = Math.imul(h ^ bytes[i], 16777619) >>> 0; return h; };
      const num = (h, v) => H(h, new Uint8Array(new Float64Array([Math.round(v * 1e4) / 1e4]).buffer));
      const str = (h, s) => H(h, new TextEncoder().encode(String(s)));
      const arr = (h, a) => { if (!a) return h; const f = a instanceof Float32Array ? a.map((v) => Math.round(v * 1e3) / 1e3) : a; return H(h, new Uint8Array(f.buffer, f.byteOffset, f.byteLength)); };
      const mat = (h, m) => { if (!m) return h; for (const k of ['type', 'name', 'side', 'transparent', 'opacity', 'vertexColors', 'flatShading', 'depthWrite', 'alphaTest', 'fog', 'wireframe']) h = str(h, m[k]); if (m.color) h = str(h, m.color.getHexString()); if (m.emissive) h = str(h, m.emissive.getHexString()); if (m.map) h = str(h, m.map.image ? (m.map.image.width + 'x' + m.map.image.height) : 'map'); h = str(h, patched(m)); if (m.defines) h = str(h, JSON.stringify(m.defines)); if (m.uniforms) for (const [k, u] of Object.entries(m.uniforms)) { const v = u?.value; h = str(h, k); if (typeof v === 'number') h = num(h, v); else if (v?.isColor) h = str(h, v.getHexString()); else if (v?.isVector3 || v?.isVector2) h = str(h, v.toArray().map((x) => x.toFixed(3)).join()); } if (m.vertexShader) h = str(h, m.vertexShader); if (m.fragmentShader) h = str(h, m.fragmentShader); return h; };
      // a material's shader patches, by what they produce: run its onBeforeCompile on the stock shader for its
      // type and hash the result (so moving or reformatting the patch code doesn't count as a change)
      const LIB = { MeshStandardMaterial: 'standard', MeshPhysicalMaterial: 'physical', MeshLambertMaterial: 'lambert', MeshPhongMaterial: 'phong', MeshBasicMaterial: 'basic', MeshToonMaterial: 'toon', PointsMaterial: 'points', LineBasicMaterial: 'basic', MeshDepthMaterial: 'depth', MeshDistanceMaterial: 'distanceRGBA', SpriteMaterial: 'sprite' };
      const sources = new Map();
      const patched = (m) => {
        if (!m.onBeforeCompile || m.onBeforeCompile === THREE.Material.prototype.onBeforeCompile) return '';
        if (sources.has(m)) return sources.get(m);
        const lib = THREE.ShaderLib[LIB[m.type]] || { vertexShader: m.vertexShader || '', fragmentShader: m.fragmentShader || '' };
        const shader = { uniforms: {}, vertexShader: lib.vertexShader, fragmentShader: lib.fragmentShader, defines: {} };
        let out;
        try { m.onBeforeCompile(shader, w.renderer); out = shader.vertexShader + '\n' + shader.fragmentShader + '\n' + Object.keys(shader.uniforms).sort().join(); } catch (e) { out = 'error:' + e.message; }
        out = out.replace(/\/\*[\s\S]*?\*\//g, '').replace(/\/\/[^\n]*/g, '').replace(/\s+/g, ' ');   // comments and spacing don't change a shader
        sources.set(m, out); return out;
      };
      const per = {}; let all = 2166136261, n = 0;
      w.scene.updateMatrixWorld(true);
      w.scene.traverse((o) => {
        if (!(o.isMesh || o.isLine || o.isPoints || o.isSprite)) return;
        let h = 2166136261; h = str(h, o.type + '|' + o.name + '|' + o.visible + '|' + o.castShadow + '|' + o.receiveShadow + '|' + o.renderOrder + '|' + o.frustumCulled);
        for (const v of o.matrixWorld.elements) h = num(h, v);
        const g = o.geometry; if (g) { if (g.index) h = arr(h, g.index.array); for (const [k, a] of Object.entries(g.attributes)) { h = str(h, k); h = arr(h, a.array); } for (const gr of g.groups) h = str(h, gr.start + ',' + gr.count + ',' + gr.materialIndex); }
        if (o.isInstancedMesh) { h = str(h, o.count); h = arr(h, o.instanceMatrix.array.subarray(0, o.count * 16)); if (o.instanceColor) h = arr(h, o.instanceColor.array.subarray(0, o.count * 3)); }
        for (const m of [].concat(o.material || [])) h = mat(h, m);
        const key = (o.name || o.parent?.name || o.type).replace(/-?[0-9]+/g, '#').slice(0, 44);
        per[key] = ((per[key] || 0) + h) >>> 0; all = (all + h) >>> 0; n++;
      });
      fp = { all: all.toString(16), objects: n, per };
    }
    return { fp, breakdown, url, calls: info.calls, triangles: info.triangles, bake: window.__bake || null,
      areas: w._multi ? [...w.areas.values()].map((a) => `${a.id}${a === w.area ? '*' : ''}`).join(' ') : null, memory: { ...w.renderer.info.memory, programs: (w.renderer.info.programs || []).length, heapMB: performance.memory ? Math.round(performance.memory.usedJSHeapSize / 1e6) : null } };
  }, [evalJs, software]);
  const file = join(out, `${shot.name}.${png ? 'png' : 'jpg'}`);
  await writeFile(resolve(ROOT, file), Buffer.from(r.url.split(',')[1], 'base64'));
  rows.push({ shot: shot.spec, file, calls: r.calls, triangles: r.triangles, seconds: Math.round((Date.now() - t0) / 1000), errors: [...errors], ...(r.areas ? { areas: r.areas } : {}), memory: r.memory, ...(r.bake ? { bake: r.bake } : {}), ...(r.fp ? { fingerprint: r.fp } : {}) });   // [baked-light] bake stats
  if (postJs) console.log('  eval:', JSON.stringify(await page.evaluate(async (code) => { const w = window.bfWorld; const T = await import('/vendor/three.js'); return eval(code); }, postJs)));
  if (r.breakdown) console.log(r.breakdown.map(([k, n, t]) => `   ${String(n).padStart(4)}  ${String(Math.round(t / 1000)).padStart(5)} k  ${k}`).join('\n'));   // [w2-budget] calls, triangles
  console.log(`${errors.length ? 'ERR ' : 'ok  '} ${shot.spec.padEnd(34)} ${String(r.calls).padStart(5)} calls ${(r.triangles / 1e6).toFixed(2).padStart(6)} M tris${r.areas ? ` · areas ${r.areas}` : ''} · ${r.memory.geometries} geometries, ${r.memory.textures} textures, ${r.memory.programs} programs, heap ${r.memory.heapMB} MB  → ${file}`);
  for (const e of errors) console.log(`       ${e.slice(0, 200)}`);
}
await writeFile(resolve(ROOT, out, 'snapshots.json'), JSON.stringify({ quality, size: `${width}x${height}`, dpr, software, rows }, null, 2));
await browser.close(); server.close();
process.exitCode = rows.some((r) => r.errors.length) ? 1 : 0;
