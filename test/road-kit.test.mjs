// A street kit beside a country road (js/world/toolbox/roadside/road-kit.js). [hunza treatment, 24 Dec 2026]
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { planRoadKit } from '../js/world/toolbox/roadside/road-kit.js';

const at = { frameAt: (s) => ({ x: 0, y: 0, z: -s, fx: 0, fz: -1 }), heightAt: () => 5, toLocal: (la, lo) => ({ x: lo, z: -la }) };      // a road that runs north
test('road kit: a thing stands on its side of the road, faces it, and keeps a height of its own', () => {
  const [l, r, h, m] = planRoadKit([{ asset: 'a', atM: 10, side: 'left', lat: 8 }, { asset: 'a', atM: 10, side: 'right', lat: 8, up: -.5 }, { asset: 'a', atM: 0, side: 'left', lat: 3, y: 42 }, { asset: 'a', ll: [7, 9], yaw: 30 }], at);
  assert.ok(Math.abs(l.x + 8) < 1e-9 && Math.abs(l.z + 10) < 1e-9 && Math.abs(r.x - 8) < 1e-9); assert.equal(l.y, 5); assert.equal(r.y, 4.5); assert.equal(h.y, 42); assert.ok(h.held && !l.held); assert.deepEqual([m.x, m.z, m.rot], [9, -7, 30]);
  const front = (q) => -Math.sin((q.rot * Math.PI) / 180); assert.ok(front(l) > .99 && front(r) < -.99);      // (a front is −z: the left one looks east, the right one west)
});
test('Hunza: every thing its street asks for is in its kit, and none stands in the lane', () => {
  const S = JSON.parse(fs.readFileSync(new URL('../routes/scenes/hunza.json', import.meta.url))), K = JSON.parse(fs.readFileSync(new URL(`../${S.roadKit.kit}`, import.meta.url)));
  for (const q of S.roadKit.items) { assert.ok(K.assets[q.asset], q.asset); assert.ok(q.ll || q.lat >= 5.5, `${q.asset} at ${q.atM}: ${q.lat} m`); }
});
