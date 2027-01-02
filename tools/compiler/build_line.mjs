#!/usr/bin/env node
// Compile benchmark lines in Node with the browser's own compiler (js/compiler/): the regression run for every stage.
//   node tools/compiler/build_line.mjs [id …] [--save]      --save: the world as tools/.cache/compiler/worlds/<id>.json (for tools/compiler/view.html and shoot.mjs)
// Map data and tiles come from tools/.cache/compiler; BIKEFREE_OFFLINE=1 forbids any download.
import fs from 'node:fs';
import { nodeIo, unzip, ROOT } from './node_io.mjs';
import { OVERPASS } from '../../js/compiler/io.js';
import { compile } from '../../js/compiler/index.js';
import { worldToJson } from '../../js/compiler/world.js';
const B = ROOT + '/tools/compiler/benchmark/', args = process.argv.slice(2), save = args.includes('--save'), only = args.filter((a) => !a.startsWith('--'));
const R = ROOT + '/js/compiler/regions/', regions = { table: async () => JSON.parse(fs.readFileSync(R + 'table.json')), row: async (id) => JSON.parse(fs.readFileSync(R + id + '.json')), parts: async () => JSON.parse(fs.readFileSync(ROOT + '/tools/compiler/parts.json')) };
export async function buildLine(id, o = {}) {
  const L = JSON.parse(fs.readFileSync(B + id + '.json')), io = nodeIo({ servers: [OVERPASS[1], OVERPASS[2], OVERPASS[0]] });
  return compile({ name: L.name, line: L.line, ...o }, { io, unzip, regions });
}
if (import.meta.url === `file://${process.argv[1]}`) {
  const lines = JSON.parse(fs.readFileSync(B + 'lines.json')).lines.filter((l) => !only.length || only.includes(l.id)); let failed = 0;
  for (const l of lines) {
    try {
      const w = await buildLine(l.id), r = w.report, c = r.check;
      console.log(`${l.id.padEnd(11)} ${r.km.toFixed(1).padStart(5)} km  ${r.region.padEnd(14)} ${r.level.padEnd(7)} ${String(r.ms.total).padStart(6)} ms (map ${r.ms.map}, ground ${r.ms.ground}, far ${r.ms.far}, places ${r.ms.places}) · ${(r.download.bytes / 1e6).toFixed(1)} MB · ${r.buildings} buildings · ${r.ground.lakes} lakes · empty ${(r.emptyShare * 100).toFixed(0)} %${c.warnings.length ? ' · ! ' + c.warnings.join(' ! ') : ''}`);
      if (save) { fs.mkdirSync(ROOT + '/tools/.cache/compiler/worlds', { recursive: true }); fs.writeFileSync(`${ROOT}/tools/.cache/compiler/worlds/${l.id}.json`, worldToJson({ recipe: w.recipe, gpx: w.gpx, scene: w.scene, grid: w.grid, places: w.places, far: w.far, report: w.report })); }
    } catch (e) { failed++; console.log(`${l.id.padEnd(11)} FAIL: ${e.message}`); if (!e.keepPlain) console.log(e.stack.split('\n').slice(1, 4).join('\n')); }
  }
  process.exitCode = failed ? 1 : 0;
}
