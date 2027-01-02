// [falls second round, 2 Jan 2027] Falls Creek's second round: what it added to the shared parts, each off unless a scene asks.
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync } from 'node:fs';
import { CloudSea } from '../js/world/toolbox/effects/cloud-sea.js';
const read = (p) => JSON.parse(readFileSync(new URL(p, import.meta.url))), S = read('../routes/scenes/falls.json');

test('a sea of cloud with heads: its own shader lines and closer rings, and the plain sea as it was', () => {
  const base = { topM: 1000, reliefM: 180 }, plain = new CloudSea(base, { x: 0, z: 0 }), heaped = new CloudSea({ ...base, heaps: 100, fineM: [2000, 80] }, { x: 0, z: 0 }), puffed = new CloudSea({ ...base, puff: 1, heaps: 100 }, { x: 0, z: 0 });
  assert.ok(!plain.mesh.material.vertexShader.includes('uHeaps') && !plain.mesh.material.fragmentShader.includes('uHeaps') && !plain.uniforms.uHeaps);
  for (const c of [heaped, puffed]) { assert.equal(c.uniforms.uHeaps.value, 100); assert.ok(c.mesh.material.vertexShader.includes('heads(w.xz)') && c.mesh.material.fragmentShader.includes('headsF(q)')); }
  assert.ok(heaped.mesh.geometry.attributes.position.count > plain.mesh.geometry.attributes.position.count); assert.equal(puffed.mesh.children.length, 3);
  const low = new CloudSea({ ...base, heaps: 100, fineM: [2000, 80] }, { x: 0, z: 0 }, null, 'low'); assert.ok(low.mesh.geometry.attributes.position.count < heaped.mesh.geometry.attributes.position.count);
});
test('Falls Creek asks for it, round the place where the road comes out of the cloud', () => { const c = S.cloudSea; assert.ok(c.heaps > 40 && c.puff && c.centreM > 22000 && c.fineM[0] > 2000 && c.aboveM); });
