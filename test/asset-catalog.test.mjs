// The asset catalog (visual rework, 6 Dec 2026): ASSETS.md and tools/asset-catalog.json are up to date, every baked
// model is in it, and the placement API puts a kit model on the ground at its LOD.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import * as THREE from '../vendor/three.js';
import { placeKitAssets, PLACE_LOD_M } from '../js/world/toolbox/city/kit-place.js';

const ROOT = new URL('..', import.meta.url);

test('the asset catalog is up to date (node tools/asset_catalog.mjs)', () => {
  const r = spawnSync(process.execPath, ['tools/asset_catalog.mjs', '--check'], { cwd: ROOT, encoding: 'utf8' });
  assert.equal(r.status, 0, r.stderr || r.stdout);
  const cat = JSON.parse(readFileSync(new URL('tools/asset-catalog.json', ROOT), 'utf8'));
  assert.ok(cat.models.length > 250 && cat.models.every((m) => m.kit && m.kind && m.lods.length));
});

test('placing a kit model: on the ground, rotated, LOD by distance, missing ids reported', () => {
  const g0 = new THREE.BoxGeometry(1, 1, 1), g1 = new THREE.BoxGeometry(1, 1, 1);
  const kits = { get: (n) => ({ hut: g0, 'hut-lod1': g1 })[n] || null };
  const p = placeKitAssets(kits, [{ asset: 'hut', x: 10, z: 0, rot: 90 }, { asset: 'hut', x: PLACE_LOD_M[0] + 50, z: 0 }, { asset: 'nope', x: 0, z: 0 }], { heightAt: () => 3 });
  assert.equal(p.count, 2); assert.deepEqual(p.missing, ['nope']);
  p.tick({ position: new THREE.Vector3() }, true);
  const [near, far] = p.group.children;
  assert.equal(near.count, 1); assert.equal(far.count, 1);
  const m = new THREE.Matrix4(); near.getMatrixAt(0, m); const pos = new THREE.Vector3().setFromMatrixPosition(m);
  assert.deepEqual([pos.x, pos.y, pos.z], [10, 3, 0]);
  p.dispose();
});
