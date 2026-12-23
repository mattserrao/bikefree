// What stands and goes beside a country road: the train that keeps the rider company (toolbox/life/lineside-train.js) and a dry creek's sand (toolbox/roadside/dry-creek.js). [silverton treatment, 23 Dec 2026]
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as THREE from '../vendor/three.js';
import { LinesideTrain, latAt, nextSpeed } from '../js/world/toolbox/life/lineside-train.js';
import { DryCreeks, wander } from '../js/world/toolbox/roadside/dry-creek.js';

const S = JSON.parse(readFileSync(new URL('../routes/scenes/silverton.json', import.meta.url))), frameAt = (s) => ({ x: s, y: 0, z: 0, fx: 1, fz: 0 }), kits = { get: () => new THREE.BoxGeometry(2, 3, 5) }, dist = Array.from({ length: 3200 }, (_, i) => i * 10);
const make = (o = {}) => new LinesideTrain(new THREE.Group(), S.linesideTrain, { frameAt, heightAt: (x) => Math.sin(x / 90) * 2, kits, dist, ...o });

test('the line keeps off the road, comes in and turns away', () => {
  const c = S.linesideTrain; for (let m = c.fromM; m <= c.toM; m += 10) assert.ok(latAt(c, m) >= c.lat - 1e-9 && c.lat > 12, String(m)); assert.ok(latAt(c, c.fromM) > c.lat + 20 && latAt(c, c.toM) > c.lat + 50); assert.equal(Math.round(latAt(c, (c.fromM + c.toM) / 2)), c.lat);
});
test('the train waits, keeps the rider\'s pace at every speed, never faster than it may, and leaves', () => {
  for (const v of [4, 8, 13]) {
    const T = make(), c = T.cfg; let s = c.setOutM - 500, was = T.p, t = 0; const dt = .1, off = [];
    for (; s < c.toM + 200; s += v * dt, t += dt) { T.drive(s, dt); assert.ok(T.p >= was - 1e-6 && T.p - was <= c.maxMps * dt + 1e-6, `${v} m/s at ${s}: a jump of ${T.p - was}`); was = T.p; if (s < c.setOutM) assert.equal(T.p, T.stand); if (s > c.setOutM + 1500 && s < c.leaveM) off.push(T.p - T.along(s + c.leadM)); }
    assert.ok(Math.max(...off.map(Math.abs)) < 25, `${v} m/s: ${Math.max(...off.map(Math.abs))} m from its place`); assert.ok(T.p > T.along(c.leaveM) + 300, 'it draws away'); T.dispose();
  }
  assert.equal(nextSpeed(5, 0, -50, 10), 0); assert.ok(nextSpeed(0, 8, 400, 1, { max: 17 }) < 1);
});
test('a ride begun half way finds it alongside; one begun past it, gone; back at the start it waits again', () => {
  const T = make(), c = T.cfg; T.drive(21000, .1); assert.ok(Math.abs(T.p - T.along(21000 + c.leadM)) < 20); T.drive(27000, .1); assert.equal(T.state, 'gone'); T.drive(20000, .1); T.drive(20001, .1); assert.equal(T.state, 'runs'); T.drive(100, .1); T.drive(101, .1); assert.equal(T.p, T.stand); T.tick(.1, { x: 18300, y: 3, z: 0 }); assert.ok(T.sets.length >= 4); T.dispose();
});
test('a dry creek lies on the ground, leaves the road free and faces up', () => {
  assert.equal(wander([[20, 80, 1]], 0), 0); const C = new DryCreeks(new THREE.Group(), S.dryCreeks.slice(0, 1), { frameAt, heightAt: () => 5 }), P = C.mesh.geometry.attributes.position, N = C.mesh.geometry.attributes.normal; let up = 0;
  for (let i = 0; i < P.count; i++) { assert.ok(Math.abs(P.getZ(i)) >= 5 - 1e-6 && Math.abs(P.getY(i) - 5) < .3); up += N.getY(i) > .5; } assert.ok(up > P.count * .95, `${up} of ${P.count}`); C.dispose();
});
