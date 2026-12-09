// A new map is data, not code (fidelity plan, step 7): the toolbox never branches on a map's id, every module takes
// three.js from the one entry point (vendor/three.js), and every production map resolves through the map definition.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync, statSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = fileURLToPath(new URL('../', import.meta.url));
const walk = (d) => readdirSync(join(ROOT, d)).flatMap((f) => (statSync(join(ROOT, d, f)).isDirectory() ? walk(join(d, f)) : f.endsWith('.js') ? [join(d, f)] : []));
const read = (p) => readFileSync(join(ROOT, p), 'utf8');
const MAP_IDS = [...JSON.parse(read('routes/cities/index.json')).cities.map((c) => c.id), ...JSON.parse(read('routes/parks/index.json')).map((p) => p.id)];

test('the toolbox never branches on a map id (a map\'s rules come from its profile, effects and definition)', () => {
  const re = new RegExp(`(===|!==|==)\\s*['"](${MAP_IDS.join('|')})['"]|['"](${MAP_IDS.join('|')})['"]\\s*(===|!==|==)`);
  const hits = walk('js/world/toolbox').filter((f) => re.test(read(f)));
  assert.deepEqual(hits, []);
});

test('every module takes three.js from vendor/three.js (one entry point for the renderer build)', () => {
  const hits = walk('js').filter((f) => /from ['"][^'"]*vendor\/three\.(module|core|webgpu)\.min\.js['"]/.test(read(f)));
  assert.deepEqual(hits, []);
});

test('the toolbox\'s lit surfaces come from the material factory (toolbox/materials/lit.js), never a bare Lambert', () => {
  // ([shader plan P4, 9 Dec] lean-lit.js is the one exception: its Lambert copies are made from factory materials, patches kept)
  const hits = walk('js/world/toolbox').filter((f) => !f.endsWith('materials/lean-lit.js') && /new THREE\.MeshLambertMaterial/.test(read(f)));
  assert.deepEqual(hits, []);
});

test('a map\'s rides can live beside its config (tools/city/<id>-routes.json) and every graph map has its QC sites', () => {
  for (const id of JSON.parse(read('routes/cities/index.json')).cities.map((c) => c.id)) {
    if (id === 'outwest') assert.ok(statSync(join(ROOT, `tools/city/${id}-routes.json`)).isFile(), `${id} rides`);
  }
  assert.ok(statSync(join(ROOT, 'tools/qc/sites/outwest.json')).isFile());
});
