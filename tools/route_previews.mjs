#!/usr/bin/env node
// [menu, 11 Dec] user: "when clicking on a route for long valley each route has a preview image from it". One picture
// per preset route of a road-graph map, rendered from the app's own world (tools/snap_pgh.mjs, the rider on the preset's
// own line) and kept as routes/places/<map>/<preset id>.webp (640×360). The menu's preview shows it for that route
// (js/app/place-hero.js routeHero; the list of routes with a picture: js/app/route-heroes.js, written here).
//
//   node tools/route_previews.mjs [--map longvalley] [--only lv-pic,lv-loop] [--plan] [--software]
//   (--plan: print the spots, render nothing.) Run it under the snapshot lock: flock /tmp/mapreview/snap.lock …
//
// The spot: a climb's (over 250 m of climbing) near its top, where the view opens; else 40 % of the way round. A hand
// pick in tools/route-previews.json ({ "<preset id>": <metres> }) wins.
import { readFileSync, writeFileSync, existsSync, mkdirSync, rmSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { graphNetwork } from '../js/graph.js';
import { loadNetwork, makePathRoute } from '../js/network.js';
import { routeAt } from '../js/gpx.js';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i < 0 ? d : args[i + 1]; };
const map = opt('--map', 'longvalley'), only = opt('--only', null)?.split(','), planOnly = args.includes('--plan');
const picks = existsSync(join(ROOT, 'tools/route-previews.json')) ? JSON.parse(readFileSync(join(ROOT, 'tools/route-previews.json'), 'utf8')) : {};

/** Where on a preset its picture is taken (path metres). */
export function pickSpot(preset, prof) {
  if (picks[preset.id] != null) return picks[preset.id];
  const L = prof.at(prof.len), lo = Math.min(...prof.ele), hi = Math.max(...prof.ele);
  if ((preset.climbM || 0) > 250 && hi - lo > 150) {
    const k = prof.ele.findIndex((e) => e >= lo + .85 * (hi - lo));
    return Math.round(prof.s[k]);
  }
  return Math.round(.4 * L);
}

const json = JSON.parse(readFileSync(join(ROOT, `routes/cities/${map}.json`), 'utf8'));
const { base, network } = graphNetwork(json);
const net = loadNetwork(network, base);
const spots = [];
for (const p of json.presets || []) {
  if (only && !only.includes(p.id)) continue;
  const r = makePathRoute(net, p), lap = r.lapM, s = [], ele = [];
  for (let m = 0; m <= lap; m += 50) { s.push(m); ele.push(routeAt(base, r.netRide.worldS(m)).ele); }
  const at = pickSpot(p, { s, ele, len: s.length - 1, at: (i) => s[i] });
  spots.push({ id: p.id, name: p.name, at: Math.max(60, Math.min(lap - 20, at)) });
}
for (const x of spots) console.log(`${x.id.padEnd(22)} ${String(x.at).padStart(6)} m  ${x.name}`);
if (planOnly) process.exit(0);

const tmp = join(ROOT, 'tools/snapshots/route-previews'); mkdirSync(tmp, { recursive: true });
const outDir = join(ROOT, `routes/places/${map}`); mkdirSync(outDir, { recursive: true });
// (a few routes to one browser: a long run is stopped by the tool's own timeouts less often)
for (let i = 0; i < spots.length; i += 4) {
  const batch = spots.slice(i, i + 4);
  const res = spawnSync('node', ['tools/snap_pgh.mjs', ...(args.includes('--software') ? ['--software'] : []), '--graph', `routes/cities/${map}.json`, '--out', tmp,
    ...batch.map((x) => `${x.id}@preset:${x.id}@${x.at}`)], { cwd: ROOT, stdio: 'inherit', env: { ...process.env, SNAP_QUERY: process.env.SNAP_QUERY || 'look=photo' } });
  if (res.status) { console.error('snap_pgh failed'); process.exit(res.status); }
  for (const x of batch) {
    const png = join(tmp, `pgh-${x.id}.png`), webp = join(outDir, `${x.id}.webp`);
    const py = spawnSync('python3', ['-c', 'import sys;from PIL import Image;Image.open(sys.argv[1]).convert("RGB").resize((640,360),Image.LANCZOS).save(sys.argv[2],"WEBP",quality=74,method=6)', png, webp], { stdio: 'inherit' });
    if (py.status) process.exit(py.status);
  }
}
// the list the app reads (no fetch: a route with a picture is known at once)
const have = (json.presets || []).map((p) => p.id).filter((id) => existsSync(join(outDir, `${id}.webp`)));
const file = join(ROOT, 'js/app/route-heroes.js');
let all = {};
if (existsSync(file)) { const m = /ROUTE_HEROES = (\{[\s\S]*?\});/.exec(readFileSync(file, 'utf8')); if (m) all = JSON.parse(m[1]); }
all[map] = have;
writeFileSync(file, `// Written by tools/route_previews.mjs: the preset routes with their own picture, routes/places/<map>/<id>.webp, by map.\nexport const ROUTE_HEROES = ${JSON.stringify(all, null, 2)};\n`);
rmSync(tmp, { recursive: true, force: true });
console.log(`${have.length} pictures in routes/places/${map}/`);
