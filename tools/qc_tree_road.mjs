#!/usr/bin/env node
// [ascenso polish, 12 Dec 2026] QC "tree-over-road" (owner, KM 18: "There are many trees whose branches are in the road").
// Plants every forest tile along a scene route at its near tier (the planner the tree engine draws: vegetation/forest.js)
// and reports each tree whose crown reaches over the road's edge below 5.5 m. Crown sizes are the scene's
// vegetation.zones.crowns ({ species: [radius m, crown base m] }); species without an entry are listed, not judged.
//
//   node tools/qc_tree_road.mjs km18            exits 1 if any tree overhangs the road
import { spawnSync } from 'node:child_process';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const id = process.argv[2] || 'km18';
const post = `(() => {
  const T = w.terrain, F = T.forest, R = w.route, I = T.index || F.index;
  const crowns = (R.scene.vegetation?.zones?.crowns) || {}, half = F.roadHalf || 3.5, TILE = 192;
  const seen = new Set(), bad = [], unknown = {}; let n = 0;
  for (let i = 0; i < R.dist.length; i += 3) {
    const x = I.xs[i], z = I.zs[i];
    for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) {
      const cx = Math.floor(x / TILE) + dx, cz = Math.floor(z / TILE) + dz, key = cx + '/' + cz;
      if (seen.has(key)) continue; seen.add(key);
      const lists = F.tile(cx, cz, 0);
      for (const [name, mats] of Object.entries(lists)) {
        const sp = name.replace(/\\d+(-lod|-far)?$/, '');
        const C = crowns[sp];
        for (const M of mats) {
          const e = M.elements, px = e[12], pz = e[14], k = Math.hypot(e[0], e[1], e[2]);
          const hit = I.nearest ? I.nearest(px, pz, 30) : null; if (!hit) continue;
          n++;
          if (!C) { unknown[sp] = (unknown[sp] || 0) + 1; continue; }
          if (C[1] * k >= 5.5) continue;
          const over = C[0] * k - (hit.d - half);
          if (over > 0) bad.push([Math.round(R.dist[hit.i]), sp, +over.toFixed(2)]);
        }
      }
    }
  }
  return { trees: n, bad: bad.length, worst: bad.sort((a, b) => b[2] - a[2]).slice(0, 12), unknown };
})()`;
const r = spawnSync('node', [join(ROOT, 'tools/snap_scene.mjs'), `${id}@100`, '--post', post, '--out', '/tmp'], { cwd: ROOT, encoding: 'utf8', maxBuffer: 1 << 26 });
const line = (r.stdout || '').split('\n').find((l) => l.startsWith('  eval:'));
if (!line) { console.log(r.stdout, r.stderr); process.exit(2); }
const out = JSON.parse(line.slice(8));
console.log(`${id}: ${out.trees} trees within 30 m of the road; ${out.bad} overhang it below 5.5 m`);
for (const [s, sp, o] of out.worst) console.log(`  ${s} m  ${sp}  ${o} m over the edge`);
if (Object.keys(out.unknown).length) console.log('  not judged (no crown size):', JSON.stringify(out.unknown));
process.exitCode = out.bad ? 1 : 0;
