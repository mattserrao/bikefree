// The parts the Avenue of the Giants brought (25 Dec 2026): redwoods set one by one with bark of their own, sunbeams, lamp light on the ground, fireflies, elk. Off for every route that does not ask.
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync, readdirSync } from 'node:fs';
import { ENGINE_ROUTES } from '../js/engine/routes.js'; import { kindOf } from '../js/engine/species.js'; import { barkSkin } from '../js/engine/bark-skin.js'; import { LampPools } from '../js/world/toolbox/effects/lamp-pools.js'; import { animalParts } from '../js/world/toolbox/life/figures/animals.js';
import * as THREE from '../vendor/three.js';
const read = (f) => JSON.parse(readFileSync(new URL(`../${f}`, import.meta.url))), S = read('routes/scenes/giants.json');

test('only this ride asks for them', () => {
<<<<<<< HEAD
  for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url)).filter((q) => q.endsWith('.json') && q !== 'giants.json')) { const t = readFileSync(new URL(`../routes/scenes/${f}`, import.meta.url), 'utf8'); for (const k of ['"grandTrees":', '"sunBeams":', '"lampPools":', '"fireflies":']) assert.ok(!t.includes(k) || (f === 'teide.json' && k === '"grandTrees":'), `${f}: ${k}`); }
=======
  for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url)).filter((q) => q.endsWith('.json') && q !== 'giants.json')) { const t = readFileSync(new URL(`../routes/scenes/${f}`, import.meta.url), 'utf8'); for (const k of ['"grandTrees":', '"sunBeams":', '"lampPools":', '"fireflies":']) assert.ok(!t.includes(k) || (f === 'transfagarasan.json' && k === '"sunBeams":') || (f === 'transfagarasan.json' && k === '"sunBeams":') || (f === 'transfagarasan.json' && k === '"sunBeams":'), `${f}: ${k}`); }
>>>>>>> origin/main
});
test('every tree the ride plants is one the engine knows, and stands clear of the lane', () => {
  for (const k of Object.values(ENGINE_ROUTES.giants.trees)) assert.equal(kindOf(k)[0], k);
  for (const [m, r, k, s] of S.grandTrees.trees) { assert.ok(Math.abs(r) > 5, `${k} at ${m}: ${r}`); assert.ok(s > .4 && s < 1.6); }
  for (const b of S.grandTrees.boles) if (b.kind !== 'tunnel') assert.ok(Math.abs(b.right) - b.r > 3.6, `${b.kind} at ${b.atM}`);
  const t = S.grandTrees.boles.find((b) => b.kind === 'tunnel'); assert.equal(t.right, 0); assert.ok(t.gapM >= 6.5 && t.highM >= 5);
});
test('the bark is measured along the wood; lamp light lies in one draw and only near its stretch', () => {
  assert.match(barkSkin({}, '').vpars, /aBark/);
  const g = new THREE.Group(), P = new LampPools(g, { fromM: 1000, points: [[0, 0, 5], [0, 1, 3, .5]] }, { toLocal: (a, b) => ({ x: b * 50, z: a }), heightAt: () => 2, metre: (c) => c.x, land: () => null });
  assert.equal(g.children.length, 1); P.tick(.1, { x: 100, z: 0 }); assert.equal(P.m.visible, false); P.tick(.1, { x: 900, z: 0 }); assert.equal(P.m.visible, true); assert.ok(Math.abs(P.g.attributes.position.getY(0) - 2.1) < 1e-6); P.dispose(); assert.equal(g.children.length, 0);
});
test('the elk: bulls carry antlers above the cows, a calf is smaller', () => {
  const top = (k) => Math.max(...animalParts(k).map((q) => (q.a ? Math.max(q.a[1], q.b[1]) : q.c[1]))); assert.ok(top('elkBull') > top('elkCow') + .8); assert.ok(top('elkCalf') < top('elkCow') * .7);
});
test('the ride: twenty kilometres with its places in order', () => {
  const at = (k) => S.grandTrees.boles.find((b) => b.kind === k).atM, item = (a) => S.roadKit.items.find((q) => q.asset === a).atM, L = [at('tunnel'), item('truss'), item('covered'), at('fallen'), item('loco'), item('loghouse'), item('store'), S.herdCrossing[0].atM, S.sights[0].atM ?? 15314, item('ferngrotto')];
  assert.deepEqual(L, [...L].sort((a, b) => a - b)); assert.ok(S.bridges.find((b) => b.name === 'Dyerville Bridge').toM - S.bridges.find((b) => b.name === 'Dyerville Bridge').fromM > 100); assert.ok(S.glances.length >= 5);
});
