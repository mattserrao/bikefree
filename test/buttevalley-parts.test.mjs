// What Butte Valley's treatment added for any route: a train's own line over the plain, wild horses, the plateau's trees. [buttevalley treatment, 26 Dec 2026]
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { ownLine } from '../js/world/toolbox/life/lineside-train.js';
import { SCENE_FIELDS } from '../js/world/toolbox/scene-schema.js';
import { ANIMALS } from '../js/world/toolbox/life/figures/animals.js';
import { PLATEAU_KINDS, PLATEAU_CROWNS, PLATEAU_BARK } from '../js/engine/plateau-trees.js';
import { ENGINE_ROUTES } from '../js/engine/routes.js';
const S = JSON.parse(readFileSync(new URL('../routes/scenes/buttevalley.json', import.meta.url), 'utf8')), T = S.linesideTrain;

test('a train may have a line of its own across a corner of the road', () => {
  assert.ok(SCENE_FIELDS.linesideTrain.keys.includes('line'));
  const frameAt = (s) => ({ x: s, z: 0, fx: 1, fz: 0 }), P = ownLine({ fromM: 0, toM: 600, line: [[0, 0, 30], [300, 300, 30], [600, 600, 200]] }, frameAt); assert.equal(P.length, 101); assert.ok(Math.abs(P[0].z - 30) < 1e-9 && Math.abs(P.at(-1).z - 200) < 1e-9);
  for (let i = 1; i < P.length; i++) { assert.ok(P[i].x > P[i - 1].x); assert.ok(P[i].z >= P[i - 1].z - 1e-9); }
});
test('the freight train: no key in disorder, it leaves before its line ends', () => {
  for (let i = 1; i < T.line.length; i++) assert.ok(T.line[i][0] > T.line[i - 1][0]); assert.ok(T.setOutM > T.fromM && T.leaveM < T.toM && T.cars.length > 20); for (const q of T.line) assert.ok(q[2] > 30);
});
test('the railway never comes near the road, its bends eased too', () => {
  const R = JSON.parse(readFileSync(new URL('../tools/buttevalley/road.json', import.meta.url), 'utf8')), k = 6378137 * Math.PI / 180, kx = k * Math.cos(37.045 * Math.PI / 180), X = R.rows.map((q) => [(q[1] + 112.46) * kx, -(q[0] - 37.045) * k]);
  const frameAt = (s) => { const i = Math.min(X.length - 2, Math.round(s / R.stepM)), [x, z] = X[i], dx = X[i + 1][0] - x, dz = X[i + 1][1] - z, l = Math.hypot(dx, dz); return { x, z, fx: dx / l, fz: dz / l }; };
  const near = Math.min(...ownLine(T, frameAt).map((p) => Math.min(...X.map(([x, z]) => Math.hypot(p.x - x, p.z - z))))); assert.ok(near > 30, `${near} m`);
});
test('wild horses run beside the rider and are in the kit; no other route has them yet', () => {
  for (const k of S.stampede[0].kind) assert.ok(ANIMALS[k], k); assert.ok(S.stampede[0].kind.every((k) => k.startsWith('mustang')));
});
test('the plateau\'s trees each have a crown and a bark', () => {
  for (const [k, [form]] of Object.entries(PLATEAU_KINDS)) { assert.ok(PLATEAU_CROWNS[form], k); assert.ok(PLATEAU_BARK[form], k); } for (const v of Object.values(ENGINE_ROUTES.buttevalley.trees)) assert.ok(PLATEAU_KINDS[v], v);
});
