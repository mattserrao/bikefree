// [mobile load, 12 Dec 2026] MeshBuilder.compact(): the vertices built so far moved to typed arrays between pieces, so a
// map-wide builder (Côte des Brumes' landmarks, ~4 M vertices even on Low) doesn't hold them all as plain numbers while
// the map loads. The geometry must come out the same as without compacting, and the trim helpers that read the arrays
// by vertex number must still find the right vertices.
import test from 'node:test';
import assert from 'node:assert/strict';
import * as THREE from '../vendor/three.js';
import { MeshBuilder } from '../js/world/toolbox/core/mesh-builder.js';
import { projectTrimUVs, deckUV } from '../js/world/toolbox/materials/lv-trim.js';

function build(compactEvery) {
  const B = new MeshBuilder({ aTrim: 2 });
  B.cur.aTrim = [1, -1000];
  for (let k = 0; k < 12; k++) {
    B.color(k % 2 ? '#ff0000' : '#00ff00').box(k * 3, 0, k, 1.5, 2 + k * .1, 1, k * .2);
    if (k === 5) { const d0 = B.count; B.beam(new THREE.Vector3(0, 1, 0), new THREE.Vector3(10, 1, 2), 1, .2); deckUV(B, d0, 1, .2); }
    if (compactEvery && k % compactEvery === compactEvery - 1) { projectTrimUVs(B); B.compact(); }
  }
  projectTrimUVs(B);
  return B.geometry({ consume: true });
}

test('a compacted builder gives the same geometry as one built in one go', () => {
  const a = build(0), b = build(3);
  for (const k of ['position', 'normal', 'color', 'uv', 'aTrim']) {
    assert.equal(a.attributes[k].count, b.attributes[k].count, k);
    const x = a.attributes[k].array, y = b.attributes[k].array;
    for (let i = 0; i < x.length; i++) assert.ok(Math.abs(x[i] - y[i]) < 1e-5, `${k}[${i}] ${x[i]} vs ${y[i]}`);
  }
  assert.deepEqual([...a.index.array], [...b.index.array]);
});

test('count and indices stay global across compaction; the arrays restart', () => {
  const B = new MeshBuilder();
  B.box(0, 0, 0, 1, 1, 1);
  const n0 = B.count;
  B.compact();
  assert.equal(B.count, n0);
  assert.equal(B.base, n0);
  assert.equal(B.p.length, 0);
  B.box(5, 0, 0, 1, 1, 1);
  assert.equal(B.count, n0 * 2);
  assert.ok(Math.max(...B.i) === n0 * 2 - 1);
  const g = B.geometry();
  assert.equal(g.attributes.position.count, n0 * 2);
});

test('consume empties the builder', () => {
  const B = new MeshBuilder({ aTrim: 2 });
  B.box(0, 0, 0, 1, 1, 1); B.compact(); B.box(2, 0, 0, 1, 1, 1);
  B.geometry({ consume: true });
  assert.equal(B.count, 0); assert.equal(B.segs.length, 0); assert.equal(B.i.length, 0);
});

test('keepOutOf refuses a compacted builder rather than reading the wrong positions', () => {
  const B = new MeshBuilder();
  B.box(0, 0, 0, 1, 1, 1); B.compact();
  assert.throws(() => B.keepOutOf(() => false));
});
