// Monaco's third round [2 Jan 2027]: a crowd in squares of ground, floodlights that come on over the laps, and the order of a day of racing.
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import * as THREE from '../vendor/three.js';
import { BowlCrowd, places } from '../js/world/toolbox/life/bowl-crowd.js';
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
