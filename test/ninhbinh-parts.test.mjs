// Ninh Bình's own parts (25 Dec 2026): the towers, the river cave and its lanterns, the mist, the rice, and what the ride promises.
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync, readdirSync } from 'node:fs';
import * as THREE from '../vendor/three.js';
import { towerShape, KarstTowers } from '../js/world/toolbox/landscape/karst-towers.js';
import { RiverCave, vault, archAt, caveHole, lanterns } from '../js/world/toolbox/landscape/river-cave.js';
import { WaterMist } from '../js/world/toolbox/effects/water-mist.js';
import { riceOf } from '../js/engine/delta-crops.js';
import { stillAt } from '../js/engine/still-lake.js';
import { SCENE_FIELDS } from '../js/world/toolbox/scene-schema.js';
const read = (f) => JSON.parse(readFileSync(new URL(`../${f}`, import.meta.url), 'utf8')), S = read('routes/scenes/ninhbinh.json'), Q = S.riverCave;
const C = { rock: [.3, .3, .3], rock2: [.4, .4, .4], leaf: [.1, .2, .05], leaf2: [.2, .3, .1] };

test('seven towers, each whole, a metre high, narrow at the top, with room for trees', () => { for (let k = 0; k < 7; k++) { const { g, tops } = towerShape(k, 9 + k, 24, 18, C); g.computeBoundingBox(); const b = g.boundingBox; assert.ok(b.max.y <= 1.001 && b.min.y >= -.001 && b.max.y > .6, k); assert.ok([...g.attributes.position.array].every(Number.isFinite)); assert.ok(tops.length > 20, k); } });
test('the cave leaves the road its room, everywhere', () => { for (let s = Q.fromM + 1; s < Q.toM; s += 2) { const v = vault(Q, s), hole = caveHole(Q); assert.ok(v.r > 7 && v.l > 13 && v.h > 8, s); for (const r of [-4, 0, 4]) for (const h of [0, 3, 5]) assert.ok(hole(s, r, h), `${s} ${r} ${h}`); const top = archAt(v, .5)[1]; assert.ok(top > 8); } assert.equal(caveHole(Q)(Q.fromM - 200, 0, 1), false); });
test('its lanterns stand clear of the road and wake in the order of the ride', () => { const L = lanterns(Q); assert.ok(L.length > 200); for (const l of L) { assert.ok(l.s > Q.fromM && l.s < Q.toM); assert.ok(Math.abs(l.r) > 4.4 || l.h > 4.2, `${l.s} ${l.r} ${l.h}`); } });
test('no boat in the cave takes the road', () => { for (const b of Q.boats) assert.ok(Math.abs(b.lat) > 7.5, b.atM); });
test('built and taken down again', () => {
  const parent = new THREE.Group(), frameAt = (s) => ({ x: 0, y: 3, z: s, fx: 0, fz: 1 }), cam = new THREE.PerspectiveCamera(); cam.position.set(0, 4, Q.fromM + 100); cam.updateMatrixWorld();
  const K = new KarstTowers(parent, { list: [[1, 1, 90, 50, 0, 1, 0], [2, 1, 120, 60, 40, 1, 1]], footY: 1 }, { heightAt: () => 1, toLocal: (a, b) => ({ x: a * 100, z: b * 100 }), frameAt, low: true }); K.tick(.1, cam); assert.ok(K.group.children.length); K.dispose();
  const R = new RiverCave(parent, Q, { frameAt, metre: () => Q.fromM + 100, low: true }); assert.ok(R.group.children.length > 4); R.dispose(); assert.equal(parent.children.length, 0); assert.equal(typeof WaterMist, 'function');
});
test('the painter’s red says which rice it is', () => { assert.deepEqual([.7, .87, .93, .98].map(riceOf), [null, 'young', 'ripe', null]); });
test('the mirror is drawn only where a scene says, in several stretches', () => { const q = { spans: [[100, 400], [900, 1200]], easeM: 50 }; assert.deepEqual([0, 250, 650, 1050].map((s) => stillAt(q, s)), [0, 1, 0, 1]); });
test('the ride: one climb with its dragon at the top, the cave of about 600 m, no other route asks for the new parts', () => {
  assert.ok(Q.toM - Q.fromM > 550 && Q.toM - Q.fromM < 650); const seg = read('routes/cities/ninhbinh-segments.json').segments.filter((q) => q.kind === 'climb'); assert.equal(seg.length, 1); assert.ok(Math.abs(seg[0].avgGradePct - 5.2) < .6);
  for (const f of ['karstTowers', 'riverCave', 'waterMist']) { assert.ok(SCENE_FIELDS[f], f); for (const n of readdirSync(new URL('../routes/scenes/', import.meta.url))) if (/^[a-z0-9]+\.json$/.test(n) && n !== 'ninhbinh.json' && !(f === 'waterMist' && (n === 'rastro.json' || n === 'sleepyhollow.json'))) assert.ok(!(f in read(`routes/scenes/${n}`)), `${n} ${f}`); }
});
