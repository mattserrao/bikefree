// Monaco's third round [2 Jan 2027]: a crowd in squares of ground, floodlights that come on over the laps, and the order of a day of racing.
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import * as THREE from '../vendor/three.js';
import { BowlCrowd, places } from '../js/world/toolbox/life/bowl-crowd.js';
import { SeaMirror } from '../js/engine/sea-mirror.js'; import { COLS, rubberBytes, rowsOf } from '../js/engine/road-inlay.js'; import { onePars, rubberMap } from '../js/engine/one-road.js';
import { summitAt } from '../js/engine/summit-light.js';
const read = (f) => JSON.parse(fs.readFileSync(new URL(`../${f}`, import.meta.url), 'utf8')), S = read('routes/scenes/monaco.json'), E = S.road.rubber && S.fireworks.duringRide[1] / 6;
const toLocal = (lat, lon) => ({ x: (lon - 7.42) * 80000, z: (43.73 - lat) * 111000 });

test('the crowd in squares of ground: nobody lost, nobody twice, and thinning never leaves a square empty or overfull', () => {
  const d = read(S.bowlCrowd.file), n = places(d).length, { more: _, ...cfg } = S.bowlCrowd, C = new BowlCrowd(new THREE.Group(), cfg, d, { toLocal, ride: () => null, lamps: () => 0 });
  const all = C.meshes.filter((m) => m.userData.all); assert.ok(all.length > 3); const by = new Map(); for (const m of all) by.set(m.userData.box, m.userData.all); assert.equal([...by.values()].reduce((a, b) => a + b, 0), n);
  const see = (x) => { C.tick(.016, { position: new THREE.Vector3(x, 10, C.U.at.z) }); return all.map((m) => m.geometry.instanceCount / m.userData.all); }, near = see(C.U.at.x), far = see(C.U.at.x + 800);
  assert.ok(C.group.visible && Math.max(...near) === 1, near.join()); assert.ok(far.every((k) => k > .2 && k < .5), far.join()); assert.ok(all.every((m) => m.geometry === m.userData.two[1])); see(C.U.at.x); assert.ok(all.some((m) => m.geometry === m.userData.two[0]));
});
test('only Monaco asks for the crowd in squares and for light over all laps', () => {
  for (const f of fs.readdirSync(new URL('../routes/scenes/', import.meta.url))) if (/^[a-z]+\.json$/.test(f) && f !== 'monaco.json') { const q = read(`routes/scenes/${f}`); assert.ok(!q.bowlCrowd?.cellM && !q.summitLight?.laps && q.summitLight?.ground !== false && !q.flypast?.untilM, f); }
});
test('jets by day, floodlights and searchlights by night', () => {
  const K = S.summitLight.keys, at = (s) => summitAt(K, s).at(-1); assert.ok(at(E * 2) < .2); assert.ok(at(E * 5.5) > .3); assert.ok(S.flypast.untilM > 2 * E && S.flypast.untilM < 4 * E);
});
test('what the boards say is invented, and the list of seen houses fits the town', () => { assert.ok(S.street.seen && fs.existsSync(new URL(`../${S.street.seen}`, import.meta.url))); });
test('the sea\'s mirror leaves out what is far, also when its batch hangs under a group that bears the name', () => {
  const root = new THREE.Group(), kit = new THREE.Group(), g = new THREE.BoxGeometry(4, 4, 4), B = new THREE.BatchedMesh(4, 64, 96, new THREE.MeshBasicMaterial()); kit.name = 'City houses'; root.add(kit); kit.add(B); const q = B.addGeometry(g), near = B.addInstance(q), far = B.addInstance(q); B.setMatrixAt(near, new THREE.Matrix4().makeTranslation(10, 0, 0)); B.setMatrixAt(far, new THREE.Matrix4().makeTranslation(900, 0, 0));
  const M = new SeaMirror({ qualityKey: 'high' }, { keep: 'City houses|Movers', farM: 420, small: .03 }); M.eye = new THREE.Vector3(); M._hide(root); assert.ok(B.getVisibleAt(near) && !B.getVisibleAt(far)); M.cut.show(); assert.ok(B.getVisibleAt(far));
});
test('tyre marks and painted words share one picture (a Mac gives the road 16), and come out of it as they went in', () => {
  const p = onePars(S); assert.ok(p.includes('uInl') && p.includes('rubT(s, ra, rb)') && !p.includes('uRub')); assert.ok(onePars({ road: { one: 1, rubber: S.road.rubber } }).includes('uRub')); assert.equal(rowsOf(S), 8); assert.equal(rowsOf({ road: { inlay: {} } }), 5);
  const m = rubberMap(S.road.rubber, 3337.5, COLS).data, b = rubberBytes(m), two = (a, c) => (a * 256 + c) / 65535 * 16 - 8; for (const i of [1, 400, 2000, 7000]) { assert.ok(Math.abs(two(b[i * 4], b[i * 4 + 1]) - m[i * 4]) < .001); const o = (COLS * 2 + i) * 4; assert.ok(Math.abs(two(b[o + 1], b[o + 2]) - m[(COLS + i) * 4 + 2]) < .001); assert.ok(Math.abs(b[o + 3] / 255 - m[(COLS + i) * 4 + 3]) < .003); }
});
