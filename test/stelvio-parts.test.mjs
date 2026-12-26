// The Stelvio's own parts (25 Dec 2026): terrace walls, the wave of smoke, the ice fall, the forty-eight stones, and what the route promises.
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync, readdirSync } from 'node:fs';
import * as THREE from '../vendor/three.js';
import { runsOf, TerraceWalls } from '../js/world/toolbox/roadside/terrace-walls.js';
import { FanSmoke } from '../js/world/toolbox/effects/fan-smoke.js';
const read = (f) => JSON.parse(readFileSync(new URL(`../${f}`, import.meta.url), 'utf8')), S = read('routes/scenes/stelvio.json'), kit = read('models/stelvio/street.json');
const slope = { frameAt: (s) => ({ x: s, y: 10, z: 0, fx: 1, fz: 0 }), heightAt: (x, z) => (z > 5 ? 4 : 10), end: 200 };

test('a wall runs on over short gaps and leaves short pieces out', () => { const on = [...Array(10).fill(true), ...Array(3).fill(false), ...Array(10).fill(true), ...Array(9).fill(false), ...Array(4).fill(true)]; assert.deepEqual(runsOf(on, { close: 5, least: 8 }), [[0, 22]]); on.fill(null, 10, 13); assert.deepEqual(runsOf(on, { close: 5, least: 8 }), [[0, 9], [13, 22]]); });
test('the wall stands on the falling side alone, and not where a gap is asked for', () => {
  const T = new TerraceWalls(new THREE.Group(), [{ fromM: 0, toM: 200, side: 'fall', gaps: [[100, 200]] }], slope), P = T.group.children[0].geometry.attributes.position; let lo = 99, far = 0; for (let i = 0; i < P.count; i++) { lo = Math.min(lo, P.getZ(i)); far = Math.max(far, P.getX(i)); }
  assert.ok(lo > 2 && far <= 104, `${lo} ${far}`); T.dispose(); });
test('snow drifts against a wall that asks for it', () => { const T = new TerraceWalls(new THREE.Group(), [{ fromM: 0, toM: 200, side: 'fall', driftM: 1.5 }], slope), D = T.group.children.find((m) => /Drifted/.test(m.name)); assert.ok(D && D.geometry.attributes.position.array.every(Number.isFinite)); T.dispose(); });
test('torches that wait for the ride carry their metres, others stay as they were', () => { const at = { frameAt: slope.frameAt, heightAt: () => 0 }, a = new FanSmoke(new THREE.Group(), [{ atM: 5, onM: [10, 90], farM: 3000 }], at), b = new FanSmoke(new THREE.Group(), [{ atM: 5 }], at); assert.ok(a.U.uS && a.mesh.geometry.attributes.aOn && a.far === 3000); assert.ok(!b.U.uS && !b.mesh.geometry.attributes.aOn && b.far === 420); });
test('all forty-eight stones, and everything else the road kit asks for', () => { for (let n = 1; n <= 48; n++) assert.equal(S.roadKit.items.filter((q) => q.asset === `sv_nr${String(n).padStart(2, '0')}`).length, 1, n); for (const q of S.roadKit.items) assert.ok(kit.assets[q.asset], q.asset); });
test('the smoke climbs, the ice falls once, the walls and the land behind them go together', () => { const on = S.fanSmoke.filter((q) => q.onM); assert.ok(on.length > 100); assert.equal(S.cloudFall.length, 1); assert.ok(S.cloudFall[0].front); for (const [a, b] of S.groundMesh.terraces) assert.ok(S.terraceWalls.some((q) => q.fromM <= a) && S.terraceWalls.some((q) => q.toM >= b)); });
test('no step is let through where the ground shows through the road, but the one old spot', () => assert.equal(S.qcAccept.filter((q) => q.check === 'road-buried').length, 1));
test('no other route has them unless it asks', () => { for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url))) if (/^[a-z]+\.json$/.test(f) && f !== 'stelvio.json' && f !== 'transfagarasan.json') { const q = read(`routes/scenes/${f}`); assert.ok(!(q.terraceWalls && f !== 'dalsnibba.json') && !q.groundMesh?.terraces && !(q.fanSmoke || []).some((s) => s.onM), f); } });
