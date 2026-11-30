// [perf wave B, #6] The tile batcher (js/world/graph/tile-batch.js): one batch per material, tiles added and removed,
// the source meshes off the camera's layer while batched, grown past its first size, off when told.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import * as THREE from '../vendor/three.js';
import { TileBatcher, SOURCE_LAYER } from '../js/world/graph/tile-batch.js';

const tile = (mat, n = 32) => new THREE.Mesh(new THREE.PlaneGeometry(400, 400, n, n), mat);

test('tiles of one material share one batch; removing the last drops it', () => {
  const g = new THREE.Group(), B = new TileBatcher(g), a = new THREE.MeshStandardMaterial(), b = new THREE.MeshStandardMaterial();
  const t = [tile(a), tile(a), tile(b)];
  for (const m of t) { g.add(m); assert.ok(B.add(m)); }
  assert.equal(B.stats.batches, 2); assert.equal(B.stats.meshes, 3);
  assert.ok(!t[0].layers.test(new THREE.Layers()), 'the source left the camera layer');
  assert.ok(t[0].layers.isEnabled(SOURCE_LAYER));
  B.remove(t[2]); assert.equal(B.stats.batches, 1);
  assert.ok(t[2].layers.isEnabled(0));
});

test('the batch grows past its first buffers', () => {
  const g = new THREE.Group(), B = new TileBatcher(g), a = new THREE.MeshStandardMaterial();
  for (let i = 0; i < 80; i++) assert.ok(B.add(tile(a, 40)));
  assert.equal(B.stats.meshes, 80);
  const bm = [...B.batches.values()][0].bm;
  assert.ok(bm.maxInstanceCount >= 80);
});

test('off, or a mesh away from the origin: left alone', () => {
  const a = new THREE.MeshStandardMaterial();
  assert.equal(new TileBatcher(new THREE.Group(), { on: false }).add(tile(a)), false);
  const m = tile(a); m.position.set(10, 0, 0);
  assert.equal(new TileBatcher(new THREE.Group()).add(m), false);
});
