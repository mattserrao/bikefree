// Mont Ventoux's parts any route can use: rows that follow the ground (js/engine/row-fields.js), cloud shreds, animals at their places, the woods by name, the pale stone; and what its scene asks of them.
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as THREE from '../vendor/three.js';
import { rowsIn, rowAt, rowGround, rowUniforms } from '../js/engine/row-fields.js';
import { shredsAt, CloudShreds } from '../js/engine/cloud-shreds.js';
import { paleGround, paleUniforms } from '../js/engine/pale-stone.js';
import { spotPlaces, HerdSpots } from '../js/world/toolbox/life/herd-spots.js';
import { ANIMALS } from '../js/world/toolbox/life/figures/animals.js';
import { SPECIES } from '../js/engine/species.js';
import { ENGINE_ROUTES } from '../js/engine/routes.js';

const S = JSON.parse(fs.readFileSync('routes/scenes/ventoux.json')), own = ENGINE_ROUTES.ventoux;
test('row fields: a point is found in its field, along and across its rows; none asked, none drawn', () => {
  const R = rowsIn([{ kind: 'lavender', lat: 0, lon: 0, deg: 90, longM: 80, wideM: 40 }], { toLocal: () => ({ x: 100, z: 50 }) }); assert.ok(Math.abs(R[0].ux - 1) < 1e-9);
  const q = rowAt(R, 130, 60); assert.ok(q && Math.abs(q[1] - 30) < 1e-6 && Math.abs(q[2] - 10) < 1e-6); assert.equal(rowAt(R, 100, 75), null); assert.equal(rowGround(rowUniforms([])).key, ''); assert.equal(rowGround(rowUniforms(R)).key, '-rows'); assert.ok(S.rowFields.length <= 12);
});
test('cloud shreds: only on their stretch, easing in and out', () => {
  const q = S.cloudShreds; assert.equal(shredsAt(q, q.fromM - 400), 0); assert.equal(shredsAt(q, (q.fromM + q.toM) / 2), 1); assert.equal(shredsAt(q, q.toM + 400), 0);
  const C = new CloudShreds(q, (s) => ({ x: s, z: 0 })); C.tick(0); assert.equal(C.mesh.visible, false); C.tick(q.fromM + 50); assert.equal(C.mesh.visible, true); C.dispose();
});
test('herd spots: known animals, off the road, the same every time', () => {
  for (const c of S.herdSpots) for (const k of [].concat(c.kind)) assert.ok(ANIMALS[k], k); const f = { x: 0, z: 0, fx: 1, fz: 0 }, c = S.herdSpots.find((q) => q.count > 5), P = spotPlaces(c, f, 3); assert.deepEqual(P, spotPlaces(c, f, 3)); assert.ok(P.length > 3 && P.every((p) => Math.abs(p.z) >= 6));
  const H = new HerdSpots(new THREE.Group(), [{ atM: 100, side: 'left', kind: 'boar', count: 2 }], { frameAt: () => f, heightAt: () => 0, uTime: { value: 0 } }); H.tick(.1, { x: 0, y: 0, z: 0 }); assert.equal(H.sets[0].meshes[0].visible, true); H.dispose();
});
test('the woods have a name each, and the pale stone is off unless asked for', () => {
  for (const k of Object.values(own.trees)) assert.ok(SPECIES[k], k); assert.equal(paleGround(paleUniforms({})).key, ''); assert.equal(paleGround(paleUniforms(own.ground)).key, '-pale');
  const B = S.vegetation.zones.bands; assert.deepEqual(B.slice(2, 4).map((b) => Object.keys(b.mix)), [['afir'], ['beech']]);
});

test('animals at their places stand on level ground, and one on a slope stays put', async () => {
  const { onLevel } = await import('../js/world/toolbox/life/herd-spots.js'), P = [{ x: -9, z: 0, walk: true }, { x: 20, z: 0, walk: true }, { x: 40, z: 0, walk: true }], h = (x) => (x > 0 ? x * (x > 30 ? .9 : .2) : 0);
  const out = onLevel(P, (x) => h(x), 2); assert.deepEqual(out.map((p) => p.x), [-9, 20]); assert.deepEqual(out.map((p) => p.walk), [true, false]);
});
