// [apostles treatment, 28 Dec 2026] The Apostle that falls: it stands until the ride comes, comes down from below, lies still at the end; only the Twelve Apostles have one.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import * as THREE from '../vendor/three.js';
import { SCENE_FIELDS } from '../js/world/toolbox/scene-schema.js';
import { pieceAt, strikes, StackFalls, LETS_GO, LAST } from '../js/world/toolbox/effects/stack-fall.js';
const read = (p) => JSON.parse(readFileSync(new URL(`../${p}`, import.meta.url), 'utf8')), S = read('routes/scenes/apostles.json'), q = S.stackFall[0];

test('a piece stands, falls, and lies still above the sea bed', () => {
  for (const [, y, , r, tier] of q.pieces.slice(1)) {
    const p = { y, r, tier, out: 4, spin: .2 }; assert.equal(pieceAt(-1, p).y === 0, true); assert.ok(Math.abs(pieceAt(LETS_GO - .1, p).out) < .2); let was = 0; for (let t = 0; t < LAST; t += .1) { const a = pieceAt(t, p); assert.ok(a.y <= was + 1e-9); was = a.y; }
    assert.ok(y + was > -8 && y + was < 12, `${y} ends at ${y + was}`); assert.ok(Math.abs(pieceAt(LAST, p).out - pieceAt(LAST + 5, p).out) < .1); assert.ok(strikes(p) < LAST - 4);
  }
});

test('it goes once as the ride comes by, stands again for a ride that starts over, and is rubble for one that starts past it', () => {
  const geo = new THREE.BoxGeometry(1, 1, 1), kits = new Map(q.pieces.map((p, i) => [`${q.asset}${i}_vrachosfall`, geo])), at = { x: 0, z: 0 }, make = () => new StackFalls(new THREE.Group(), S.stackFall, { frameAt: (s) => ({ x: s, z: 0, fx: 1, fz: 0 }), kits, whereAt: (p) => p.x }), run = (F, x, n) => { at.x = x; for (let i = 0; i < n; i++) F.tick(.1, at); };
  const mid = (F) => { const k = F.items[0].parts.at(-1); return k.c.clone().applyQuaternion(k.o.quaternion).add(k.o.position); }, F = make(); run(F, q.fromM - 50, 3); const y0 = mid(F).y; assert.equal(F.items[0].t, null); run(F, q.fromM + 5, 200); assert.ok(mid(F).y < y0 - 40); run(F, 10, 2); assert.ok(Math.abs(mid(F).y - y0) < 1e-6);
  const G = make(); run(G, q.fromM + 2000, 2); assert.ok(mid(G).y < y0 - 40); assert.equal(G.items[0].sea.mesh.visible, false); F.dispose(); G.dispose();
});

test('its pieces are in the kit, and no other route asks', () => {
  const A = read('models/apostles/fall.json').assets; q.pieces.forEach((p, i) => assert.ok(A[`${q.asset}${i}_vrachosfall`])); assert.ok(SCENE_FIELDS.stackFall);
  for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url)).filter((f) => f.endsWith('.json') && f !== 'apostles.json')) assert.ok(!readFileSync(new URL(`../routes/scenes/${f}`, import.meta.url), 'utf8').includes('"stackFall"'), f);
});
