// [kotor treatment, 24 Dec 2026] ships whose place the ride tells, Boat Night burning down, and that no other route takes them unasked
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync, readdirSync } from 'node:fs';
const { boatOn } = await import('../js/world/toolbox/effects/ride-boats.js'), { onRing, burning, garland } = await import('../js/world/toolbox/effects/boat-night.js'), { SCENE_FIELDS } = await import('../js/world/toolbox/scene-schema.js');
const dir = new URL('../routes/scenes/', import.meta.url), S = JSON.parse(readFileSync(new URL('kotor.json', dir), 'utf8'));

test('a ship lies at its path\'s own places, points the way it goes and stops at both ends', () => {
  const P = [[0, 0, 0], [1000, 0, -500], [3000, 400, -1500]], a = boatOn(P, 1000), b = boatOn(P, -50), c = boatOn(P, 9000);
  assert.ok(Math.hypot(a.x, a.z + 500) < 1e-6 && a.go === 1 && a.dz < -.9); assert.deepEqual([b.x + 0, b.z + 0, b.go], [0, 0, 0]); assert.ok(Math.hypot(c.x - 400, c.z + 1500) < 1e-6 && c.go === 0);
});
test('the ring keeps its boats on its line, the lamps go out between two metres', () => {
  const r = { a: 100, b: 100, count: 8, mps: 2 }; for (let i = 0; i < 8; i++) { const p = onRing(r, i, 33); assert.ok(Math.abs(Math.hypot(p.x, p.z) - 100) < 1e-6); }
  assert.deepEqual([burning(10, [100, 200]), burning(150, [100, 200]), burning(300, [100, 200])], [1, .5, 0]); assert.equal(garland(5).length, 20);
});
test('Kotor asks for both, nobody else; the ship is further from the town at every view', () => {
  for (const k of ['rideBoats', 'boatNight']) { assert.ok(SCENE_FIELDS[k], k); for (const f of readdirSync(dir).filter((f) => f.endsWith('.json') && f !== 'kotor.json' && !(k === 'rideBoats' && f === 'atlantic.json') && !(k === 'rideBoats' && f === 'snaefell.json') && !(k === 'rideBoats' && f === 'dalsnibba.json') && !(k === 'rideBoats' && f === 'haivan.json'))) assert.ok(!readFileSync(new URL(f, dir), 'utf8').includes(`"${k}"`), `${f} ${k}`); }
  const ship = S.rideBoats.list[0].path, far = S.glances.filter((g) => g.clearM > 200 && g.toM < 16000).map((g) => { const p = boatOn(ship, g.fromM); return Math.hypot((p.x - 42.4247) * 111, (p.z - 18.771) * 82); }); assert.equal(far.length, 4); for (let i = 1; i < 4; i++) assert.ok(far[i] > far[i - 1] + .4, String(far));
  assert.ok(S.boatNight.offM[1] < 7000 && S.boatNight.rockets.during[1] < 2000);
});
