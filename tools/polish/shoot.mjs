#!/usr/bin/env node
// The route photos and the look checks (route polish tools, 17 Dec 2026): every country route at its fixed spots
// (tools/polish/spots.json), one page load a route. Between two spots the world runs without drawing until everything
// round the rider is built, so a photo costs one still's drawing, not a whole load.
//
//   node tools/polish/shoot.mjs dades siena          these routes (none named: all of them)
//   node tools/polish/shoot.mjs fuji:4700,9000@60,9000@-45 --part a   these places on it; @60: looking 60° to the left (- right), without the rider
//   node tools/polish/shoot.mjs --shard 3/14         the third of fourteen shares (the GitHub job: .github/workflows/route-photos.yml)
//   node tools/polish/shoot.mjs longvalley           Côte des Brumes, the quality bar, at BRUMES_AT along its rides (about half an hour;
//                                                    only when the map changes: report.py --bar keeps what its photos measure)
//   --out <dir> (default tools/polish/out)  --size 800x450  --quality balanced  --checks-only (no photos)  --gpu
// BF_GL: the browser's drawing flags in place of SwiftShader's (the GitHub job draws with Mesa; the same pictures, measured)
//
// Writes <out>/<id>/<metres>.jpg and <out>/<id>/shots.json: { shots: [{ atM, why, file, calls, triangles }], memory, checks }.
// The look checks (what no other QC tool reports; thresholds: LIMITS):
//   cliffPlant   a plant standing on ground too steep to hold it        tooBig      a flower or bush taller than it may be by the road
//   loudColour   a plant or rock in a colour far stronger than the rest  inRoad      a plant rooted in the road
//   floating     a placed building with air under a corner               sunk        a placed model buried in the ground
//   clones       the same building again and again in a row, all alike
// Colours and counts hold on a software renderer; frame rate doesn't, so it isn't recorded.
import { readFileSync, mkdirSync, writeFileSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { join, dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { serve, findChrome } from '../lib/harness.mjs';
import { PACK_META } from '../../js/world/toolbox/packs/meta.js';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '../..');
export const LIMITS = { steepDeg: 50, flowerM: 1.15, shrubM: 2.1, loudS: .8, loudV: .72, loudN: 12, floatM: 1, sunkShare: .45, clones: 4, cloneM: 70, seenM: 100 };
/** [ride, metres along it] */
const BRUMES_AT = [['lv-loop', 1500], ['lv-loop', 9000], ['lv-loop', 16000], ['lv-loop', 23500], ['lv-loop', 33000], ['lv-loop', 41000], ['lv-kerbrume-circuit', 1200], ['lv-kerbrume-circuit', 3600], ['lv-pic', 12000], ['lv-pic', 24000], ['lv-quais-ecluses', 5000], ['lv-tour-gorges', 5000], ['lv-montee-cratere', 5000], ['lv-traversee-dunes', 9000], ['lv-montee-oasis', 12000]];

/** The share of `list` that shard "i/n" takes (1-based; dealt like cards, so long routes spread out). */
export function shardOf(list, spec) {
  const [i, n] = String(spec).split('/').map(Number);
  if (!(n >= 1 && i >= 1 && i <= n)) throw new Error(`--shard ${spec}: expected i/n`);
  return list.filter((_, k) => k % n === i - 1);
}
/** What each pack calls its plants: { species: 'flowers' | 'grasses' | 'shrubs' | 'rocks' | 'trees' | … }. */
export function plantKinds(packs = PACK_META) {
  const K = {};
  for (const p of Object.values(packs)) for (const [g, names] of Object.entries(p.models || {})) for (const n of names) K[speciesOf(n)] ||= g;
  return K;
}
export const speciesOf = (name) => name.replace(/-(lod\d?|far)$/, '').replace(/(?<=[a-z])\d+$/, '');

/* ---- in the page ---- */
async function settleAndShoot({ pos, yaw = 0, draw }) {
  const w = window.bfWorld, t = w.terrain, real = w._render, t0 = performance.now();
  window.preview.seek(pos); w.stop(); w._render = () => {};
  let calm = 0, ready = false;
  try {
    while (performance.now() - t0 < 150000) {
      w.renderOnce(); w.stop();
      if (w.readiness().ready && !t.forestQueue?.length) { if (++calm > 45) { ready = true; break; } } else calm = 0;
      await new Promise((f) => setTimeout(f, 0));
    }
  } finally { w._render = real; }
  w.baked?.bakeNow(); w.effects?.prepare?.(); t.placed?.tick?.(w.camera, true); t.frontRow?.tick?.(w.camera, true);
  if (!draw) return { ready };
  const cam = w.camera, q0 = cam.quaternion.clone(), rider = w.rider.group;   // (yaw: the head turned, the rider out of the picture)
  if (yaw) { cam.quaternion.premultiply(q0.clone().setFromAxisAngle({ x: 0, y: 1, z: 0 }, yaw * Math.PI / 180)); cam.updateMatrixWorld(true); rider.visible = false; }
  const U = w.terrain?.uniforms?.uTime; if (U) U.value += 3;   // ([visual review, 21 Dec] as strip.mjs: the stopped clock left trees mid-swap, speckled "ghosts" (Big Sur km 11, 19.9))
  w.renderer.info.autoReset = false;
  for (let k = 0; k < 8; k++) { w.renderer.shadowMap.needsUpdate = true; w.renderer.info.reset(); w._render(); }
  const url = w.renderer.domElement.toDataURL('image/jpeg', .86), i = w.renderer.info.render, m = w.renderer.info.memory;   // (read in the same task as the draw)
  // a picture with a black hole for a sky (a machine whose software renderer can't draw the dome: GitHub's, 17 Dec) is no picture
  const gl = w.renderer.getContext(), W = gl.drawingBufferWidth, hh = gl.drawingBufferHeight, px = new Uint8Array(W * 4); let black = 0, all = 0;
  for (let y = hh - 3; y > hh * .72; y -= 6) { gl.readPixels(0, y, W, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); for (let i = 0; i < px.length; i += 16) { all++; if (px[i] + px[i + 1] + px[i + 2] <= 6) black++; } }
  // what it cost, by name: the ten that take most draw calls and the ten with most triangles (one more frame, each mesh counted as it is drawn)
  const tally = new Map(), hooks = [], calls = i.calls, triangles = i.triangles;
  w.scene.traverse((o) => {
    if (!o.isMesh || !o.visible) return; const had = Object.hasOwn(o, 'onBeforeRender'), prev = o.onBeforeRender; hooks.push([o, had, prev]);
    o.onBeforeRender = function (...a) {
      const g = o.geometry, n = (Number.isFinite(g.drawRange.count) ? g.drawRange.count : g.index?.count ?? g.attributes.position.count) / 3 * (o.isInstancedMesh ? o.count : 1);
      const k = (o.name || o.parent?.name || '?').replace(/[ ·]*-?[\d.]+( ?km|,-?\d+)?$/, '').slice(0, 44), e = tally.get(k) || tally.set(k, [0, 0]).get(k); e[0]++; e[1] += o.isBatchedMesh ? 0 : n; return prev?.apply(this, a);
    };
  });
  w.renderer.info.reset(); w._render(); for (const [o, had, prev] of hooks) if (had) o.onBeforeRender = prev; else delete o.onBeforeRender;
  const T10 = [...tally].map(([k, [c, n]]) => [k, c, Math.round(n)]), costs = { calls: T10.sort((a, b) => b[1] - a[1]).slice(0, 10), triangles: [...T10].sort((a, b) => b[2] - a[2]).slice(0, 10) };
  if (yaw) { cam.quaternion.copy(q0); cam.updateMatrixWorld(true); rider.visible = true; }
  return { ready, black: yaw ? 0 : black / all, url, costs, calls, triangles, memory: { geometries: m.geometries, textures: m.textures, programs: (w.renderer.info.programs || []).length, heapMB: performance.memory ? Math.round(performance.memory.usedJSHeapSize / 1e6) : null } };
}

/** Plants round the rider, and (once a route) the placed models. Findings: { check, what, n, atM, note }. */
function lookChecks({ L, kinds, placed }) {
  const w = window.bfWorld, T = w.terrain, H = (x, z) => T.landscape.heightAt(x, z), I = T.index, out = new Map();
  const add = (check, what, worst, atM, note) => { const k = `${check}|${what}`, e = out.get(k); if (!e) out.set(k, { check, what, n: 1, worst, atM, note }); else { e.n++; if (worst > e.worst) Object.assign(e, { worst, atM, note }); } };
  const along = (x, z, r = 400) => { const h = I.nearest?.(x, z, r); if (!h) return null; const s = Math.round(w.route.dist[h.i] ?? 0), end = w.route.outAndBack ? w.route.total / 2 : w.route.total; return { s: s > end + 1 ? Math.round(w.route.total - s) : s, d: h.d }; };   // (the way home is the same road)
  const sRGB = (v) => v <= .0031308 ? v * 12.92 : 1.055 * v ** (1 / 2.4) - .055;
  const loud = (o) => {   // the most common strong colour's share of the model's corners
    const c = o.geometry.attributes.color, m = [].concat(o.material)[0]?.color || { r: 1, g: 1, b: 1 }; if (!c) return null;
    let n = 0, hot = 0, sum = [0, 0, 0];
    for (let i = 0; i < c.count; i += 3) {
      const q = [sRGB(c.getX(i) * m.r), sRGB(c.getY(i) * m.g), sRGB(c.getZ(i) * m.b)], mx = Math.max(...q), mn = Math.min(...q); n++;
      if (mx > L.loudV && (mx - mn) / mx > L.loudS && !(q[1] >= mx - .02 && q[2] < q[0])) { hot++; q.forEach((v, k) => { sum[k] += v; }); }   // (a leaf's green isn't loud)
    }
    return { share: hot / n, hex: hot ? '#' + sum.map((v) => Math.round(Math.min(1, v / hot) * 255).toString(16).padStart(2, '0')).join('') : null };
  };
  const at = w.rider.group.position, species = (n) => n.replace(/-(lod\d?|far)$/, '').replace(/([a-z])\d+$/, '$1');
  T.group.traverse((o) => {
    if (!o.isInstancedMesh || !o.visible || !o.count) return;
    const m = o.name.match(/^(Ground cover|Forest|Scenery) · (.+)$/);
    if (!m) return;
    const sp = species(m[2]), kind = kinds[sp] || 'plants', g = o.geometry; g.boundingBox || g.computeBoundingBox();
    const h = g.boundingBox.max.y, c = loud(o), a = o.instanceMatrix.array; let near = 0;
    for (let i = 0; i < o.count; i++) {
      const e = i * 16, x = a[e + 12], z = a[e + 14], d = Math.hypot(x - at.x, z - at.z); if (d > 170) continue;
      near++;
      const r = along(x, z, 40), s = r?.s ?? along(at.x, at.z)?.s ?? 0, k = Math.hypot(a[e + 4], a[e + 5], a[e + 6]);
      if (r && r.d < 3) add('inRoad', sp, 3 - r.d, s, `${(3 - r.d).toFixed(1)} m inside the road's edge`);
      if (kind !== 'rocks' && !/fern|helecho|bregne|karaehe|piupiu|kiokio|musgo|moss/.test(sp)) {   // (ferns and moss do grow in a cliff's cracks)
        const dx = H(x + 1, z) - H(x - 1, z), dz = H(x, z + 1) - H(x, z - 1), deg = Math.atan(Math.hypot(dx, dz) / 2) * 180 / Math.PI;
        if (deg > L.steepDeg) add('cliffPlant', sp, deg, s, `on a ${Math.round(deg)}° slope`);
      }
      const lim = kind === 'flowers' || kind === 'grasses' ? L.flowerM : kind === 'shrubs' ? L.shrubM : Infinity;
      if (r && r.d < 12 && h * k > lim) add('tooBig', sp, h * k, s, `${(h * k).toFixed(1)} m tall, ${Math.round(r.d)} m from the road's middle`);
    }
    if (c && c.share > .35 && near >= L.loudN) add('loudColour', sp, near * c.share, along(at.x, at.z)?.s ?? 0, `${near} of them, mostly ${c.hex}`);
  });
  if (placed && T.placed) {
    const all = new Map();   // asset → its placements, whichever level of detail each shows now
    for (const o of T.placed.group.children) {
      const m = o.name.match(/^Placed (.+) LOD (\d)$/); if (!m || !o.count) continue;
      const lod0 = T.placed.group.children.find((q) => q.name === `Placed ${m[1]} LOD 0`) || o, g = lod0.geometry; g.boundingBox || g.computeBoundingBox();
      const l = all.get(m[1]) || all.set(m[1], { bb: g.boundingBox, tris: (g.index?.count ?? g.attributes.position.count) / 3, at: [] }).get(m[1]), a = o.instanceMatrix.array;
      for (let i = 0; i < o.count; i++) l.at.push(a.slice(i * 16, i * 16 + 16));
    }
    const free = /arc|arch|bridge|bab$|gate|porta|boat|waka|rorbu|brygge|pier|balloon|fah|glider|helic|banner|flag|vlag|haki|torii|dune|snok|snow|stack|falls|cable|lift|treiler|skip|walvis|ferry|sail|yacht|hurtig|krans|finger|vrachos|turbine|cime|tind|peak|heli|segel|dampf|steamer|cruise|wharf|kaiki|naust|aguja|needle|lykavittos/i;
    const living = /goat|cow|sheep|camel|donkey|horse|llama|deer|volstruis|koedoe|eland|bobbejaan|kangaroo|emu|caravan/i, wet = (x, z) => { try { return !!T.landscape.isWater?.(x, z, H(x, z)) || (T.landscape.hasOcean && H(x, z) < .3); } catch { return false; } };
    for (const [name, l] of all) {
      const { min, max } = l.bb, W = max.x - min.x, D = max.z - min.z, tall = max.y;
      const building = tall >= 2.6 && Math.max(W, D) >= 3.5 && l.tris >= 60 && l.at.length <= 60 && tall < 60 && !free.test(name) && !living.test(name);
      for (const e of l.at) {
        const P = (x, z) => [e[0] * x + e[8] * z + e[12], e[2] * x + e[10] * z + e[14]], k = Math.hypot(e[4], e[5], e[6]), base = e[13] + min.y * k;
        const r = along(e[12], e[14], L.seenM); if (!r) continue;   // (farther off nobody sees its foot)
        const s = r.s;
        if (building && !wet(e[12], e[14])) {
          const air = Math.max(...[[min.x, min.z], [max.x, min.z], [min.x, max.z], [max.x, max.z]].map(([x, z]) => base - H(...P(x * .85, z * .85))));
          if (air > L.floatM && !T.placed.founded?.has(`${name}|${Math.round(e[12])}|${Math.round(e[14])}`)) add('floating', name, air, s, `${air.toFixed(1)} m of air under a corner, ${Math.round(r?.d ?? 0)} m from the road`);
        }
        const under = H(e[12], e[14]) - e[13];
        if (!free.test(name) && tall * k > .8 && tall < 60 && !wet(e[12], e[14]) && under > L.sunkShare * tall * k) add('sunk', name, under, s, `${under.toFixed(1)} m of its ${(tall * k).toFixed(1)} m are in the ground`);
        if (building && !/palm|senbon|muro|stall/i.test(name)) {
          const like = l.at.filter((q) => q !== e && Math.hypot(q[12] - e[12], q[14] - e[14]) < L.cloneM);
          if (like.length >= L.clones) add('clones', name, like.length, s, `${like.length + 1} alike within ${L.cloneM} m`);
        }
      }
    }
  }
  return [...out.values()].map(({ worst, ...e }) => ({ ...e, worst: +worst.toFixed(2) }));
}

/* ---- the run ---- */
async function shootRoute(browser, base, id, spots, o) {
  const dir = resolve(ROOT, o.out, id); mkdirSync(dir, { recursive: true });
  const page = await browser.newPage({ viewport: { width: o.w, height: o.h } }); page.setDefaultTimeout(0);
  const errors = []; page.on('pageerror', (e) => errors.push(e.message)); page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text().slice(0, 200)); });
  const t0 = Date.now(), R = { id, shots: [], checks: [], errors };
  const merge = (list) => { for (const f of list) { const e = R.checks.find((q) => q.check === f.check && q.what === f.what); if (!e) R.checks.push(f); else { const n = e.n + f.n; if (f.worst > e.worst) Object.assign(e, f); e.n = n; } } };
  try {
    await page.goto(`${base}/tools/world-preview.html?park=${id}&clean=1&quality=${o.quality}&pos=${spots[0].atM}`);
    await page.waitForFunction(() => window.bfWorld?.terrain && (window.bfWorld.terrain.kit || !window.bfWorld.stylized) && window.bfWorld._camInit && window.bfWorld.rider?.triangles, null, { timeout: 240000, polling: 300 });
    for (const [k, sp] of spots.entries()) {
      const r = await page.evaluate(settleAndShoot, { pos: sp.atM, yaw: sp.yaw || 0, draw: !o.checksOnly });
      if (r.black > .04) throw new Error(`${sp.atM} m: ${Math.round(r.black * 100)} % of the sky is pure black — this machine can't draw it`);
      if (!r.ready) errors.push(`${sp.atM} m: not everything was built in time`);
      merge(await page.evaluate(lookChecks, { L: LIMITS, kinds: plantKinds(), placed: k === 0 && !o.part }));
      if (r.url) { const nm = `${sp.atM}${sp.yaw ? `@${sp.yaw}` : ''}`; writeFileSync(join(dir, `${nm}.jpg`), Buffer.from(r.url.split(',')[1], 'base64')); R.shots.push({ ...sp, file: `${id}/${nm}.jpg`, calls: r.calls, triangles: r.triangles, costs: r.costs }); R.memory = r.memory; }
    }
  } catch (e) { errors.push(`stopped: ${e.message}`); }
  await page.close();
  R.seconds = Math.round((Date.now() - t0) / 1000);
  writeFileSync(join(dir, o.part ? `shots-${o.part}.json` : 'shots.json'), JSON.stringify(R, null, 1));
  console.log(`${errors.length ? 'ERR' : 'ok '} ${id.padEnd(16)} ${R.shots.length} photos, ${R.checks.length} findings, ${R.seconds} s${errors.length ? `  ${errors[0]}` : ''}`);
  return R;
}

/** Côte des Brumes is a road-graph map: its own photo tool (tools/snap_pgh.mjs), the same size. */
async function shootBrumes(o) {
  const { graphNetwork } = await import('../../js/graph.js'), { loadNetwork, makePathRoute } = await import('../../js/network.js'), { routeAt } = await import('../../js/gpx.js');
  const json = JSON.parse(readFileSync(join(ROOT, 'routes/cities/longvalley.json'), 'utf8')), { base, network } = graphNetwork(json), net = loadNetwork(network, base);
  const dir = resolve(ROOT, o.out, 'longvalley'); mkdirSync(dir, { recursive: true });
  const specs = BRUMES_AT.map(([ride, m]) => { const r = makePathRoute(net, json.presets.find((p) => p.id === ride)), p = routeAt(base, r.netRide.worldS(Math.min(m, r.lapM - 50))); return { name: `${ride}-${m}`, spec: `${ride}-${m}@${p.lat.toFixed(6)},${p.lon.toFixed(6)},+@5` }; });
  const r = spawnSync(process.execPath, ['tools/snap_pgh.mjs', ...(o.gpu ? [] : ['--software']), '--graph', 'routes/cities/longvalley.json', '--size', `${o.w}x${o.h}`, '--quality', o.quality, '--out', dir, ...specs.map((s) => s.spec)], { cwd: ROOT, encoding: 'utf8', maxBuffer: 1 << 26, env: { ...process.env, SNAP_QUERY: 'look=photo' } });
  writeFileSync(join(dir, 'shots.json'), JSON.stringify({ id: 'longvalley', shots: BRUMES_AT.map(([ride, atM]) => ({ atM, ride, why: ride, file: `longvalley/pgh-${ride}-${atM}.png` })), checks: [], errors: r.status ? [(r.stderr || r.stdout || '').slice(-400)] : [] }, null, 1));
  console.log(r.status ? `ERR longvalley: ${(r.stderr || r.stdout).slice(-300)}` : `ok  longvalley       ${specs.length} photos`);
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const args = process.argv.slice(2);
  const opt = (k, d) => { const i = args.indexOf(k); if (i < 0) return d; const v = args[i + 1]; args.splice(i, 2); return v; };
  const flag = (k) => { const i = args.indexOf(k); if (i < 0) return false; args.splice(i, 1); return true; };
  const shard = opt('--shard', null), [w, h] = opt('--size', '800x450').split('x').map(Number);
  const o = { out: opt('--out', 'tools/polish/out'), quality: opt('--quality', 'balanced'), w, h, checksOnly: flag('--checks-only'), gpu: flag('--gpu'), part: opt('--part', '') };   // (--part: the photos of some spots only; their list goes into shots-<part>.json)
  const spots = JSON.parse(readFileSync(join(ROOT, 'tools/polish/spots.json'), 'utf8'));
  // a route's own spots: fuji:4700,9000 (metres), in the place of its nine
  for (const [i, a] of args.entries()) { const [id, at] = a.split(':'); if (at) { spots[id] = at.split(',').map((m) => { const [a, yaw = 0] = m.split('@').map(Number); return { atM: a, ...(yaw ? { yaw } : {}), why: 'asked for' }; }); args[i] = id; } }
  let ids = args.length ? args : Object.keys(spots);   // (Côte des Brumes only when named: its numbers are kept in data/bar.json)
  if (shard) ids = shardOf(ids, shard);
  const unknown = ids.filter((i) => !spots[i] && i !== 'longvalley'); if (unknown.length) { console.error(`no photo spots for ${unknown.join(', ')} (tools/polish/score.py picks them)`); process.exit(2); }
  const srv = await serve(ROOT), { chromium } = await import('playwright-core');
  const launch = () => chromium.launch({ executablePath: findChrome(), args: [...(o.gpu ? ['--enable-gpu'] : [...(process.env.BF_GL || '--use-angle=swiftshader --enable-unsafe-swiftshader').split(' ')]), '--ignore-gpu-blocklist', '--enable-precise-memory-info'] });
  let bad = 0;
  for (const id of ids) {
    if (id === 'longvalley') { if (!o.checksOnly) await shootBrumes(o); continue; }
    let R;
    for (let turn = 0; turn < 2; turn++) {   // (once more when the browser itself went down)
      const browser = await launch();   // (a fresh one a route: a long run would fill its graphics memory)
      R = await shootRoute(browser, srv.base, id, spots[id], o); await browser.close().catch(() => {});
      if (!R.errors.some((e) => /has been closed|crash/i.test(e))) break;
    }
    if (!o.checksOnly && R.shots.length < spots[id].length) bad++;
  }
  srv.close(); process.exit(bad ? 1 : 0);
}
