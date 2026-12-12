#!/usr/bin/env node
// [legacy restore, 12 Dec] The legacy maps' regression check: one still at each town centre and route-scene spot of the
// maps behind the menu's "Legacy maps" button (PGH, CNY, SKAN, NYC, Out West, Osnabrück, the route scenes, Endless), and
// for each:
//   - buildings: the triangles of the buildings drawn round the camera (the building kit's houses, the city's blocks and
//     storefronts) against tools/qc/legacy-baseline.json — under half the baseline fails ("whole towns empty": the
//     facade shader that stopped compiling, 11 Dec)
//   - shaders: any program three.js couldn't link fails (its meshes aren't drawn at all)
//   - console: any page error or console error fails
//   - the frame (route scenes, Endless): its mean brightness and colour against the baseline — a white-out (bright and
//     grey: the sky dome over the whole scene, 9–12 Dec) fails, so does losing most of the colour
//
//   node tools/qc_legacy.mjs                 every site (~2.5 min a still on a software GPU: ~40 min)
//   node tools/qc_legacy.mjs skan goingtothesun   only those maps
//   node tools/qc_legacy.mjs --write         record the baseline from this run (after a change that's meant to move it)
//   --out <dir> (default tools/.cache/qc/legacy)   --json <file> (the results)
//
// The sites: tools/qc/legacy-sites.json. Exit code 1 when any check fails.
import { spawn } from 'node:child_process';
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { dirname, resolve, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { findChrome } from './lib/harness.mjs';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); if (i < 0) return d; const v = args[i + 1]; args.splice(i, 2); return v; };
const flag = (k) => { const i = args.indexOf(k); if (i < 0) return false; args.splice(i, 1); return true; };
const write = flag('--write');
const out = resolve(ROOT, opt('--out', 'tools/.cache/qc/legacy'));
const jsonOut = opt('--json', null);
const SITES = JSON.parse(await readFile(resolve(ROOT, 'tools/qc/legacy-sites.json'), 'utf8'));
const BASE_FILE = resolve(ROOT, 'tools/qc/legacy-baseline.json');
const baseline = existsSync(BASE_FILE) ? JSON.parse(await readFile(BASE_FILE, 'utf8')) : {};

/** Thresholds (see the header). */
export const LIMITS = { buildingsMin: 0.5, lumaUp: 0.1, satMin: 0.6, whiteLuma: 0.65, whiteSat: 0.12 };

/** In the page, after the frame: the buildings drawn (thousands of triangles), the programs that didn't link. */
export const COUNT_JS = `(() => {
  let kit = 0, city = 0;
  const shown = (o) => { for (let p = o; p; p = p.parent) if (p.visible === false) return false; return true; };
  w.scene.traverse((o) => {
    if (!o.isMesh || !o.geometry || !shown(o)) return;
    const g = o.geometry, n = (g.index ? g.index.count : (g.attributes.position?.count || 0)) / 3 * (o.isInstancedMesh ? o.count : 1);
    const m = Array.isArray(o.material) ? o.material[0] : o.material;
    if (m?.userData?.buildingKit) kit += n;
    else if (/^(Buildings|Storefronts|Homes|Home detail|Houses|City buildings)/i.test(o.name || '')) city += n;
  });
  const bad = (w.renderer.info.programs || []).filter((p) => p.diagnostics && !p.diagnostics.runnable).map((p) => p.name || p.cacheKey?.slice(0, 60) || '?');
  return { kitK: Math.round(kit / 1e3), cityK: Math.round(city / 1e3), badPrograms: bad };
})()`;

/** Console lines that aren't faults (driver chatter under SwiftShader). */
const BENIGN = /GL Driver Message|GPU stall due to ReadPixels|KHR_parallel_shader_compile|Textures of render targets cannot be cloned/;

const run = (cmd, a) => new Promise((ok) => {
  const p = spawn(cmd, a, { cwd: ROOT }); let buf = '';
  p.stdout.on('data', (d) => { buf += d; process.stdout.write('.'); }); p.stderr.on('data', (d) => { buf += d; });
  p.on('close', (code) => ok({ code, out: buf }));
});
const evals = (text) => text.split('\n').filter((l) => l.startsWith('  eval: ')).map((l) => JSON.parse(l.slice(8)));

/** Run one map's sites; → [{ name, file, count, errors }]. */
async function shoot(map, sites) {
  const dir = join(out, map); await mkdir(dir, { recursive: true });
  const names = Object.keys(sites), specs = Object.values(sites);
  if (map === 'endless') {
    const r = await run('node', ['tools/snap_endless.mjs', '--software', '--out', dir, ...names.map((n, i) => `${n}@${specs[i]}`), '--eval', COUNT_JS]);
    const ev = evals(r.out), errs = r.out.split('\n').filter((l) => l.startsWith('  errors: ')).map((l) => l.slice(10));
    return names.map((n, i) => ({ name: `${map}:${n}`, file: join(dir, `endless-${n}.png`), count: ev[i] || null, errors: errs[i] ? [errs[i]] : [], log: ev[i] ? '' : r.out.slice(-600) }));
  }
  if (existsSync(resolve(ROOT, `routes/cities/${map}.json`))) {
    const json = join(dir, 'rows.json');
    const r = await run('node', ['tools/snap_pgh.mjs', '--software', '--graph', `routes/cities/${map}.json`, '--out', dir, '--time', 'afternoon', '--json', json, ...names.map((n, i) => `${n}@${specs[i]}`), '--eval', COUNT_JS]);
    const ev = evals(r.out), rows = existsSync(json) ? JSON.parse(await readFile(json, 'utf8')).rows : [];
    return names.map((n, i) => ({ name: `${map}:${n}`, file: join(dir, `pgh-${n}.png`), count: ev[i] || null, errors: rows[i]?.errors || [], log: ev[i] ? '' : r.out.slice(-600) }));
  }
  // a route scene: <metres> along its route
  const r = await run('node', ['tools/snap_scene.mjs', '--software', '--out', dir, ...specs.map((s) => `${map}@${s}`), '--post', COUNT_JS]);
  const ev = evals(r.out), rows = existsSync(join(dir, 'snapshots.json')) ? JSON.parse(await readFile(join(dir, 'snapshots.json'), 'utf8')).rows : [];
  return names.map((n, i) => ({ name: `${map}:${n}`, file: join(dir, `${map}-${specs[i]}.jpg`), count: ev[i] || null, errors: rows[i]?.errors || [], log: ev[i] ? '' : r.out.slice(-600) }));
}

/** Mean brightness (Rec. 709 luma, 0–1) and saturation (HSV S, 0–1) of each image, in headless Chrome. */
async function frameStats(files) {
  const { chromium } = await import('playwright-core');
  const browser = await chromium.launch({ executablePath: findChrome() });
  const page = await browser.newPage();
  const res = {};
  for (const f of files) {
    if (!existsSync(f)) continue;
    const url = `data:image/${f.endsWith('.png') ? 'png' : 'jpeg'};base64,${(await readFile(f)).toString('base64')}`;
    res[f] = await page.evaluate(async (u) => {
      const img = new Image(); img.src = u; await img.decode();
      const c = document.createElement('canvas'); c.width = 320; c.height = Math.round(320 * img.height / img.width);
      const x = c.getContext('2d'); x.drawImage(img, 0, 0, c.width, c.height);
      const d = x.getImageData(0, 0, c.width, c.height).data; let L = 0, S = 0; const n = d.length / 4;
      for (let i = 0; i < d.length; i += 4) { const r = d[i] / 255, g = d[i + 1] / 255, b = d[i + 2] / 255, mx = Math.max(r, g, b), mn = Math.min(r, g, b); L += .2126 * r + .7152 * g + .0722 * b; S += mx > 0 ? (mx - mn) / mx : 0; }
      return { luma: +(L / n).toFixed(3), sat: +(S / n).toFixed(3) };
    }, url);
  }
  await browser.close();
  return res;
}

/** The checks of one site's result against its baseline: [{ check, note }] (empty = clean). */
export function judge(r, base, { frame = false } = {}) {
  const f = [];
  if (!r.count) f.push({ check: 'noResult', note: 'the still or its count did not come back' });
  else {
    if (r.count.badPrograms?.length) f.push({ check: 'shaderErrors', note: `${r.count.badPrograms.length} program(s) failed to link: ${r.count.badPrograms.slice(0, 3).join(', ')}` });
    const b = (r.count.kitK || 0) + (r.count.cityK || 0), b0 = base ? (base.kitK || 0) + (base.cityK || 0) : null;
    if (b0 > 5 && b < b0 * LIMITS.buildingsMin) f.push({ check: 'buildingsLost', note: `buildings ${b}k triangles, baseline ${b0}k` });
  }
  const errs = (r.errors || []).filter((e) => !BENIGN.test(e));
  if (errs.length) f.push({ check: 'consoleErrors', note: errs.slice(0, 2).map((e) => e.slice(0, 160)).join(' | ') });
  if (frame && r.frame) {
    const { luma, sat } = r.frame;
    if (luma > LIMITS.whiteLuma && sat < LIMITS.whiteSat) f.push({ check: 'whiteOut', note: `brightness ${luma}, saturation ${sat}` });
    if (base?.frame) {
      if (luma > base.frame.luma + LIMITS.lumaUp) f.push({ check: 'brighter', note: `brightness ${luma}, baseline ${base.frame.luma}` });
      if (sat < base.frame.sat * LIMITS.satMin) f.push({ check: 'colourLost', note: `saturation ${sat}, baseline ${base.frame.sat}` });
    }
  }
  return f;
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const maps = args.length ? args : Object.keys(SITES).filter((k) => !k.startsWith('_'));
  const results = [];
  for (const map of maps) {
    if (!SITES[map]) { console.error(`no sites for ${map} in tools/qc/legacy-sites.json`); process.exitCode = 1; continue; }
    process.stdout.write(`${map} `);
    results.push(...(await shoot(map, SITES[map])));
    process.stdout.write('\n');
  }
  const stats = await frameStats(results.map((r) => r.file));
  for (const r of results) r.frame = stats[r.file] || null;
  let fails = 0;
  for (const r of results) {
    const map = r.name.split(':')[0], frame = !existsSync(resolve(ROOT, `routes/cities/${map}.json`));   // (route scenes and Endless: the frame's colour too)
    r.findings = judge(r, baseline[r.name], { frame });
    fails += r.findings.length;
    const c = r.count || {};
    console.log(`${r.findings.length ? 'FAIL' : 'ok  '} ${r.name.padEnd(28)} buildings ${String((c.kitK || 0) + (c.cityK || 0)).padStart(5)}k tris (kit ${c.kitK ?? '?'}k, city ${c.cityK ?? '?'}k)${r.frame ? ` · brightness ${r.frame.luma} saturation ${r.frame.sat}` : ''}`);
    for (const x of r.findings) console.log(`       ${x.check}: ${x.note}`);
    if (!r.count && r.log) console.log(r.log.split('\n').map((l) => `       | ${l}`).join('\n'));
  }
  if (write) {
    const next = { ...baseline, _doc: 'tools/qc_legacy.mjs: per site, the buildings drawn (thousands of triangles: building kit, city blocks) and the frame\'s mean brightness / saturation. Rewritten with --write.' };
    for (const r of results) if (r.count) next[r.name] = { kitK: r.count.kitK, cityK: r.count.cityK, ...(r.frame ? { frame: r.frame } : {}) };
    await writeFile(BASE_FILE, `${JSON.stringify(next, null, 1)}\n`);
    console.log(`baseline written: ${BASE_FILE}`);
  }
  if (jsonOut) await writeFile(resolve(ROOT, jsonOut), JSON.stringify(results, null, 1));
  console.log(fails ? `${fails} finding(s)` : 'legacy maps clean');
  process.exitCode = fails ? 1 : process.exitCode || 0;
}
