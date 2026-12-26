// What the Jökulsárlón treatment added to the toolbox: ice in all its forms, falling water, Iceland's own models. [jokulsarlon treatment, 25 Dec 2026]
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync, readdirSync } from 'node:fs';
import { bergGeometry, bodyAt, rollAt } from '../js/world/toolbox/effects/icebergs.js';
import { vaultAt, scallop } from '../js/world/toolbox/landscape/ice-cave.js';
import { sheetAt, VeilFalls } from '../js/world/toolbox/effects/veil-falls.js';
import { SCENE_FIELDS } from '../js/world/toolbox/scene-schema.js';
const read = (f) => JSON.parse(readFileSync(new URL(`../${f}`, import.meta.url), 'utf8')), S = read('routes/scenes/jokulsarlon.json');

test('every berg is whole, about as wide as it says, part of it under water', () => {
  for (let k = 0; k < 7; k++) { const g = bergGeometry(k, 5 + k, 2), P = g.attributes.position; g.computeBoundingBox(); const b = g.boundingBox; assert.ok(b.min.y < -.02 && b.max.y > .1 && b.max.x - b.min.x > .5 && b.max.x - b.min.x < 1.7, `${k}: ${JSON.stringify(b)}`); for (const v of P.array) assert.ok(Number.isFinite(v)); assert.equal(g.attributes.aIce.count, P.count); assert.ok(bodyAt(k, .6, .64, .48, 2) > 0); }
});
test('the berg that turns over starts still, goes over once without a jump and comes to rest', () => {
  assert.deepEqual(rollAt(0), { turn: 0, heave: 0, on: 0 }); let a = rollAt(0); for (let t = .02; t < 60; t += .02) { const b = rollAt(t); assert.ok(Math.abs(b.turn - a.turn) < .03 && Math.abs(b.heave - a.heave) < .01, `${t}`); a = b; } assert.ok(Math.abs(a.turn - Math.PI * .94) < .01);
});
test('the vault clears the road; its hollows stay hollows; water falls down', () => {
  for (let t = 0; t <= 1; t += .02) { const [r, h] = vaultAt(t, 7.6, 8.6); assert.ok(Math.hypot(r, h) > 6.5, `${t}`); } for (let u = 0; u < 40; u += .7) { const c = scallop(u, u * .6, 3); assert.ok(c >= 0 && c <= 1); }
  let y = 1e9; for (let t = 0; t <= 1; t += .05) { const [, h, w] = sheetAt([0, 27, 2, 3, -6, -3], t); assert.ok(h < y && w > 0); y = h; }
  const G = { add() {} }, F = new VeilFalls(G, S.veilFalls, { toLocal: () => ({ x: 0, z: 0 }), heightAt: () => 3 }); assert.equal(F.group.children.length, 2); for (const m of F.group.children) for (const v of m.geometry.attributes.position.array) assert.ok(Number.isFinite(v)); F.tick(); F.dispose();
});
test('no ice in the road, and only Iceland asks for any of this', () => {
  for (const k of ['iceTongues', 'iceCaves', 'icebergs', 'veilFalls']) { assert.ok(SCENE_FIELDS[k] && S[k], k); for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url))) if (/^[a-z]+\.json$/.test(f) && !['jokulsarlon', 'vik', 'dynjandi'].includes(f.slice(0, -5)) && !(k === 'veilFalls' && f === 'giants.json') && !((f === 'icefields.json' || f === 'furka.json') && /iceTongues|icebergs/.test(k))) assert.ok(!(k in read(`routes/scenes/${f}`)), `${f}: ${k}`); }
  const [c] = S.iceCaves; assert.ok(c.halfM > 7 && c.toM - c.fromM < 400); assert.ok(S.icebergs.list.length > 300);
});
test('the kit: each model in three levels, each lighter than the last', () => {
  const A = read('models/island/land.json').assets; for (const k of Object.keys(A).filter((k) => !k.includes('-lod'))) { const n = ['', '-lod1', '-lod2'].map((t) => A[k + t].triangles); assert.ok(n[0] >= n[1] && n[1] >= n[2], `${k}: ${n}`); } for (const p of S.place) if (p.asset.startsWith('is_')) assert.ok(A[p.asset], p.asset);
});
test('six coats of the Icelandic horse, each a whole animal on four feet', async () => {
  const { animalParts, ANIMALS } = await import('../js/world/toolbox/life/figures/animals.js'); const K = Object.keys(ANIMALS).filter((k) => k.startsWith('tolter')); assert.equal(K.length, 6);
  for (const k of K) { const P = animalParts(k); assert.ok(P.length > 20 && P.every((q) => q.part >= 40)); assert.equal(P.filter((q) => q.a && q.b[1] < .01).length, 4, k); }
  for (const q of [...S.herdRun, ...S.herdSpots]) for (const k of [q.kind].flat()) assert.ok(ANIMALS[k], k);
});
