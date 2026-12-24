// Two guards from the visual evidence work (27 Nov 2026) on the map Out West, which is gone since 24 Dec 2026 with its recorded shots (tools/reference/evidence.py makes new records).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const read = (p) => readFileSync(new URL(`../${p}`, import.meta.url), 'utf8');

test('the tree impostor atlas keeps no multisample or depth buffer of its own (baked a row at a time, then copied)', () => {
  const src = read('js/world/toolbox/vegetation/tree-engine.js');
  // ([tree-depth 3 Dec] the colour, normal and depth atlases now come from one bake pass: its atlas target keeps no depth
  //  buffer and no samples, its row target — the only one with the samples — is disposed after the last row)
  const atlas = src.match(/const atlas = new THREE\.WebGLRenderTarget\([^;]*\{[^}]*\}/)?.[0] || '';
  assert.match(atlas, /depthBuffer: false/); assert.doesNotMatch(atlas, /samples/);
  assert.match(src, /const row = new THREE\.WebGLRenderTarget\([^;]*samples: o\.samples/);
  assert.match(src, /row\.dispose\(\);\s+return atlas;/);
  for (const k of ['rt', 'rtN', 'rtD']) assert.match(src, new RegExp(`${k} = pass\\(`), k);
});

// ([review 27 Nov] W13: the ground's shader moved to toolbox/materials/graph-ground.js)
test('the desert ground keeps its covers\' own colour (no green-ground tint ratio on red sand)', () => {
  const src = read('js/world/toolbox/materials/graph-ground.js');
  assert.match(src, /#ifdef DESERT\s+tintOff = 1\.;/);
});
