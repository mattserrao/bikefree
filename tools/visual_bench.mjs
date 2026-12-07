// Visual bench (visual rework, 6 Dec 2026): one fixed view per active map, rendered headlessly through the existing
// snapshot tools, with the frame's cost recorded the same way every run — so "before" and "after" are comparable.
//
//   node tools/visual_bench.mjs [--quality balanced] [--out tools/.cache/bench/<label>] [--label before] [map …]
//
// Writes <out>/<map>.png|jpg and <out>/bench.json: per map { calls, triangles, programs, textures, geometries }.
// Counts come from renderer.info after the frame (software GPU: counts are exact, times are not).
import { spawnSync } from 'node:child_process';
import { overBudget } from './lib/budgets.mjs';   // [fidelity 2, item 8] per-tier budgets
import { mkdirSync, writeFileSync, readFileSync, existsSync } from 'node:fs';
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args.splice(i, 2)[1] : d; };
const quality = opt('--quality', 'balanced');
const label = opt('--label', 'run');
const out = resolve(ROOT, opt('--out', `tools/.cache/bench/${label}-${quality}`));
mkdirSync(out, { recursive: true });

/** The fixed views: graph maps by a spot on their network, route maps by their scene's preview spot, Endless by metres. */
export const VIEWS = {
  pgh: { kind: 'graph', spec: 'point@40.4413,-80.0105' },
  cny: { kind: 'graph', spec: 'canal@43.0496,-76.2975' },
  skan: { kind: 'graph', spec: 'village@42.9471,-76.4291' },
  nyc: { kind: 'graph', spec: 'bethesda@40.7743,-73.9708@40#40.7738,-73.9706,6,40.77432,-73.97083,1' },
  outwest: { kind: 'graph', spec: 'kanab@37.0475,-112.5263' },
  longvalley: { kind: 'graph', spec: 'lock@44.32919,-3.46792,+@2994' },
  endless: { kind: 'endless', spec: 'farm@800' },
  alpedhuez: { kind: 'scene', spec: 'alpedhuez' },
  bigsur: { kind: 'scene', spec: 'bigsur' },
  hetchhetchy: { kind: 'scene', spec: 'hetchhetchy' },
  goingtothesun: { kind: 'scene', spec: 'goingtothesun' },
  osnabrueck: { kind: 'scene', spec: 'osnabrueck' },
};

// renderer.info after the frame (run as --eval with the world as `w`)
const EVAL = 'JSON.stringify({programs:(w.renderer?.info?.programs||[]).length,textures:w.renderer?.info?.memory?.textures,geometries:w.renderer?.info?.memory?.geometries,heapMB:Math.round((performance.memory?.usedJSHeapSize||0)/1e6)})';

function run(map, v) {
  const common = ['--software', '--quality', quality, '--out', out, '--eval', EVAL];
  const cmd = v.kind === 'graph' ? ['tools/snap_pgh.mjs', ...common, '--graph', `routes/cities/${map}.json`, '--time', 'afternoon', v.spec]
    : v.kind === 'endless' ? ['tools/snap_endless.mjs', ...common, v.spec]
    : ['tools/snap_scene.mjs', ...common, v.spec];
  const t0 = Date.now();
  // ([open items, 6 Dec] release=1: static geometry's CPU copy dropped after upload, as the app does — the heap as ridden)
  const r = spawnSync('node', cmd, { cwd: ROOT, encoding: 'utf8', timeout: 20 * 60e3, maxBuffer: 64e6, env: { ...process.env, SNAP_QUERY: process.env.SNAP_QUERY ?? 'release=1' } });
  const text = `${r.stdout || ''}\n${r.stderr || ''}`;
  const calls = +(text.match(/(\d+) (?:draw )?calls/)?.[1] ?? NaN);
  const tris = +(text.match(/([\d.]+) ?M (?:tris|triangles)/)?.[1] ?? NaN);
  let info = {};
  const ev = text.match(/eval: "(.*)"\s*$/m);
  if (ev) { try { info = JSON.parse(JSON.parse(`"${ev[1]}"`)); } catch { /* (not JSON) */ } }
  const m = text.match(/(\d+) geometries, (\d+) textures, (\d+) programs, heap (\d+) MB/);   // (snap_scene prints its own)
  if (m) info = { geometries: +m[1], textures: +m[2], programs: +m[3], heapMB: +m[4], ...info };
  const row = { map, calls, triangles: tris * 1e6, ...info, seconds: Math.round((Date.now() - t0) / 1000), ok: r.status === 0 && !/ERR |errors:/.test(text) };
  const over = overBudget(row, quality); if (over.length) row.over = over;
  if (!row.ok) row.log = text.split('\n').filter((l) => /err|not ready|Error/i.test(l)).slice(0, 5);
  console.log(`${row.ok ? (row.over ? 'OVR' : 'ok ') : 'ERR'} ${map.padEnd(14)} ${String(calls).padStart(4)} calls ${(tris || 0).toFixed(2).padStart(5)} M tris  programs ${info.programs ?? '?'}  textures ${info.textures ?? '?'}  ${row.seconds} s`);
  return row;
}

const maps = args.length ? args : Object.keys(VIEWS);
const file = resolve(out, 'bench.json');
const prev = existsSync(file) ? JSON.parse(readFileSync(file, 'utf8')) : { rows: [] };
const rows = prev.rows.filter((r) => !maps.includes(r.map));
for (const m of maps) { rows.push(run(m, VIEWS[m])); writeFileSync(file, JSON.stringify({ label, quality, rows }, null, 2)); }
console.log(`→ ${file}`);
const overs = rows.filter((r) => r.over && maps.includes(r.map));
if (overs.length) { for (const r of overs) console.log(`OVER budget (${quality}) ${r.map}: ${r.over.join(', ')}`); process.exitCode = 1; }
