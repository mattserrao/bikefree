#!/usr/bin/env node
// The saved verification views (tools/verify-views.json; 11 Dec 2026, open items plan, Phase 1): rider's-eye stills of
// things that are built but easy to miss — café customers, night lamps, balloons, cattle guards, the Alpe's bornes.
//
//   node tools/verify_views.mjs [--only lv-cafe-pommeraye,ow-townsign] [--out /tmp/verify] [--map longvalley]
//
// Graph maps through tools/snap_pgh.mjs (one browser per map, look and time; the #look: camera puts the eye on the nearest
// road), scenes through tools/snap_scene.mjs. Always --software. One snapshot browser at a time (the views run in turn).
import { readFileSync, mkdirSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i < 0 ? d : args[i + 1]; };
const only = opt('--only', null)?.split(','), mapOnly = opt('--map', null), out = opt('--out', join(ROOT, 'tools/snapshots/verify'));
const look = opt('--look', 'photo');
const { views } = JSON.parse(readFileSync(join(ROOT, 'tools/verify-views.json'), 'utf8'));
const pick = views.filter((v) => (!only || only.includes(v.name)) && (!mapOnly || v.map === mapOnly || v.scene === mapOnly));

/** The snap_pgh spec for a graph view. */
export function graphSpec(v) {
  if (v.look && typeof v.look[0] === 'string') {   // (a target found in the world: placed=<asset>/<i>, moment=<kind>/<i>; the rider anywhere on the map)
    const [ref, h = 2, m = 35] = v.look, [la, lo] = v.near || [0, 0];
    return `${v.name}@${la},${lo},+@20#look:${ref},${h},${m}`;
  }
  if (v.look) { const [la, lo, h = 2, m = 35] = v.look; return `${v.name}@${la},${lo},+@20#look:${la},${lo},${h},${m}`; }
  const [la, lo, dir = '+', at = 40] = v.at; return `${v.name}@${la},${lo},${dir}@${at}`;
}
/** The views grouped for one browser run each: graph views by map and time; scene views by scene and time. */
export function groups(list) {
  const G = new Map();
  for (const v of list) {
    const key = `${v.map || v.scene}|${v.time || 'midday'}|${v.scene ? 'scene' : 'graph'}`;
    if (!G.has(key)) G.set(key, []);
    G.get(key).push(v);
  }
  return [...G.entries()].map(([key, vs]) => { const [id, time, kind] = key.split('|'); return { id, time, kind, views: vs }; });
}

if (process.argv[1] && process.argv[1].endsWith('verify_views.mjs')) {
  mkdirSync(out, { recursive: true });
  for (const g of groups(pick)) {
    const cmd = g.kind === 'graph'
      ? ['tools/snap_pgh.mjs', '--software', '--graph', `routes/cities/${g.id}.json`, '--time', g.time, '--out', out, ...g.views.map(graphSpec)]
      : ['tools/snap_scene.mjs', '--software', '--out', out, ...g.views.map((v) => `${g.id}@${v.at}${g.time !== 'midday' ? `:${g.time}` : ''}`)];
    console.log(`▸ ${g.id} (${g.time}): ${g.views.map((v) => v.name).join(', ')}`);
    const r = spawnSync(process.execPath, cmd, { cwd: ROOT, stdio: 'inherit', env: { ...process.env, SNAP_QUERY: g.kind === 'graph' && look ? `look=${look}` : process.env.SNAP_QUERY || '' } });
    if (r.status) console.log(`  ✗ ${g.id}: exit ${r.status}`);
  }
  console.log(`stills in ${out}`);
}
