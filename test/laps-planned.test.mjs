// [29 Dec 2026] (owner: "I completed a lap of Las Vegas but the next lap stopped after the finish line and would not allow me to
// continue riding") A planned ride of several laps goes round; its finish is at the end of the last; Keep riding goes on.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { Session } from '../js/session.js';
import { buildCatalogRoute } from '../js/routes.js';

const items = JSON.parse(readFileSync(new URL('../routes/parks/index.json', import.meta.url))), item = items.find((x) => x.id === 'lasvegas');
const route = buildCatalogRoute(readFileSync(new URL(`../${item.file}`, import.meta.url), 'utf8'), item), L = route.total;
const s = new Session({ trainer: Object.assign(new EventTarget(), { data: {}, connected: false }), ride: Object.assign(new EventTarget(), { vibrate() {} }), hr: new EventTarget(), log() {},
  settings: { riderKg: 75, bikeKg: 9, ftp: 200, difficulty: 100, startGear: 12 } });
s.stopClock(); after(() => s.stopClock());
const at = (m) => { s.distanceM = m; s._updateRoute(); return s.routePos; };
const near = (a, b) => assert.ok(Math.abs(a - b) < 1, `${a} vs ${b}`);

test('two laps of Las Vegas: the second goes round, then the finish, then Keep riding', () => {
  let done = 0; s.addEventListener('routeFinished', () => { done++; });
  s.setRoute(route, 0, 2 * L);
  near(at(L * .5), L * .5); near(at(L + 100), 100); near(at(L * 1.75), L * .75);
  assert.equal(done, 0);
  near(at(2 * L + 3), L); assert.equal(done, 1); assert.equal(s.routeDone, true);
  s.distanceM += 200;   // (rolling on while the finish view plays)
  assert.equal(s.keepRiding(), true);
  near(at(s.distanceM + 50), 50); assert.equal(s.routeLap, 3); near(s.finishedM, 2 * L); assert.equal(done, 1);
  assert.equal(s.keepRiding(), false, 'nothing finished');
});
test('a finish back at the start still stands on the line, not at the lap\'s first metre', () => { s.distanceM = 0; s.setRoute(route, 0, L); near(at(L), L); });
