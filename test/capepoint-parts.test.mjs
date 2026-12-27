// Cape Point's own parts: the ghost ship out of its fog, the animals that run on a wall, the Cape's beasts, and a lighthouse that only grows. [capepoint treatment, 26 Dec 2026]
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import * as THREE from '../vendor/three.js';
import { SCENE_FIELDS } from '../js/world/toolbox/scene-schema.js';
import { ANIMALS, animalParts } from '../js/world/toolbox/life/figures/animals.js';
import { PhantomShip, bankPuffs } from '../js/world/toolbox/effects/phantom-ship.js';
import { Stampede } from '../js/world/toolbox/life/stampede.js';

const read = (p) => JSON.parse(readFileSync(new URL(`../${p}`, import.meta.url), 'utf8')), S = read('routes/scenes/capepoint.json');

test('only where a scene asks', () => {
  for (const k of ['onM', 'smooth']) assert.ok(SCENE_FIELDS.stampede.keys.includes(k)); assert.ok(SCENE_FIELDS.phantomShip);
  for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url))) if (/^[a-z0-9]+\.json$/.test(f) && f !== 'capepoint.json') { const q = read(`routes/scenes/${f}`); assert.ok(!q.phantomShip && !(q.stampede || []).some((s) => s.onM != null || s.smooth), f); }
});
test('the ghost ship: nothing before its fog, there in the middle, gone at the end; it follows the rider\'s metre', () => {
  const geo = new THREE.BoxGeometry(4, 8, 40), world = new THREE.Group(); let at = 0; const G = new PhantomShip(world, S.phantomShip, { kits: new Map([['kp_spook', geo]]), toLocal: (la, lo) => ({ x: (lo - 18.46) * 92000, z: -(la + 34.34) * 111000 }), metre: () => at }), cam = { position: new THREE.Vector3() }, K = S.phantomShip.keys;
  const go = (m) => { at = m; for (let i = 0; i < 200; i++) G.tick(.05, cam); return G; };
  assert.equal(go(K[0][0] - 2000).group.visible, false); assert.equal(go(K[0][0]).ship.visible, false); go(K[2][0] + 60); assert.ok(G.group.visible && G.ship.visible && G.mat.opacity > .8); const a = G.ship.position.clone(); go(K[3][0]); assert.ok(a.distanceTo(G.ship.position) > 40); assert.equal(go(K.at(-1)[0] + 400).group.visible, false);
  assert.ok(G.fog.mesh.renderOrder > 5 && G.ship.renderOrder > 5, 'drawn after the sea'); G.dispose(); assert.equal(world.children.length, 0);
});
test('a bank of fog: every puff inside it, thickest in its middle', () => { const P = bankPuffs([{ x: 10, z: 20, wide: 400, high: 100 }], 60); assert.equal(P.length, 60); for (const p of P) assert.ok(Math.abs(p.x - 10) <= 200 && Math.abs(p.z - 20) <= 120 && p.y >= 0 && p.y <= 50); });
test('on the wall: they run at its height, out of the lane, and stand on the ground where they turn off', () => {
  const q = S.stampede.find((s) => s.onM != null), world = new THREE.Group(), T = new Stampede(world, [q], { frameAt: (s) => ({ x: 0, y: 50, z: -s, fx: 0, fz: -1 }), heightAt: () => 44, where: () => null }), s = T.sets[0], own = q.lat + q.wideM / 2;
  for (const p of s.A) { const r = T._place(s, 9400, own, p, 1); assert.ok(Math.abs(r.y - 50 - q.onM) < 1e-6); assert.ok(Math.abs(r.x) > 4.2); assert.equal(T._place(s, 9400, own + 12, p, 1).y, 44); } T.dispose();
});
test('the Cape\'s animals: penguins with their own black and white, baboons and bontebok', () => { for (const k of ['capepenguin', 'chacma', 'chacmaYoung', 'bontebok']) assert.ok(ANIMALS[k], k); assert.ok(animalParts('capepenguin').every((q) => q.part >= 40)); });
test('the lighthouse: three sizes one after the other, no gap between them, larger farther off', () => {
  const L = S.place.filter((q) => q.asset === 'kp_vuurtoring').sort((a, b) => a.rideM[0] - b.rideM[0]); assert.equal(L.length, 3); for (let i = 1; i < 3; i++) { assert.equal(L[i].rideM[0], L[i - 1].rideM[1]); assert.ok(L[i].scale < L[i - 1].scale); }
});
test('every thing of the road kit is in its file, no herd stands in the lane, penguins are over the road before the rider is there', () => {
  const kit = read(S.roadKit.kit).assets; for (const q of S.roadKit.items) assert.ok(kit[q.asset], q.asset); for (const h of S.herdSpots) assert.ok(h.lat - h.spreadM * .5 > 4.5, JSON.stringify(h)); assert.ok(S.herdSpots.filter((h) => h.kind === 'capepenguin').length > 25); for (const h of S.herdCrossing) assert.ok(h.toLat - 6.4 > 6 && h.clearM >= 20);
});
