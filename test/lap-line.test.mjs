// A lap's one line: the START · FINISH gantry (the scene's raceDay.finishM) is where a race starts and ends, where laps are
// counted, and where the finish view begins; it plays on the race's last crossing only.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { buildCatalogRoute } from '../js/routes.js';
import { lapLineM, toLapLine, startArchM } from '../js/route-plan.js';
import { Session } from '../js/session.js';
import { World } from '../js/world/world.js';

const json = (p) => JSON.parse(readFileSync(new URL(`../${p}`, import.meta.url), 'utf8'));

const laps = json('routes/parks/index.json').filter((r) => r.lapLoop).map((item) => {
  const route = buildCatalogRoute(readFileSync(new URL(`../routes/parks/${item.id}.gpx`, import.meta.url), 'utf8'), { ...item, routeId: item.id });
  route.scene = json(`routes/scenes/${item.id}.json`); return { id: item.id, route };
}).filter((q) => lapLineM(q.route));

test('every lap with a gantry just past its start: one line, and it says so', () => {
  const ids = laps.map((q) => q.id); for (const id of ['pghoakland', 'pghchristmas', 'tokyo', 'madrid', 'centralpark', 'marrakech', 'meteora']) assert.ok(ids.includes(id), id);
  for (const { id, route } of laps) {
    assert.equal(startArchM(route, 0), lapLineM(route), `${id}: the start is the gantry`);
    assert.equal(toLapLine(route, 5000), 0, `${id}: a start further round has its own line`);
    assert.notEqual(route.scene.raceDay.labels?.finish, 'FINISH', `${id}: the gantry names both`);
  }
});

test('laps are counted at the gantry', () => {
  const { route } = laps.find((q) => q.id === 'pghoakland'), S = Object.create(Session.prototype);
  S.route = route; S.routeStart = 0; S.routeFinishM = null; S.routeOffset = 0; const at = (m) => { S.distanceM = m; return [S.routeLap, Math.round(S.routeLapToGo)]; }, T = Math.round(route.total);
  assert.deepEqual(at(0), [1, T + 60]); assert.deepEqual(at(59), [1, T + 1]); assert.deepEqual(at(60), [1, T]); assert.deepEqual(at(route.total + 59), [1, 1]); assert.deepEqual(at(route.total + 60.5), [2, T]);
});

test('the finish view: from the line, on the last crossing only; and the gantry stands alone', () => {
  const { route } = laps.find((q) => q.id === 'pghoakland'), W = Object.create(World.prototype), arches = []; Object.assign(W, { route, courseArches: { set: (m) => arches.push(m) } });
  W.setCourseMarks({ start: { atM: 60, title: 'START' }, finish: { atM: route.total + 60, title: 'FINISH', ridden: route.total + 60 } });
  assert.deepEqual(arches[0], { start: null, finish: null }); assert.equal(W._lapFinish.ridden, route.total + 60); assert.ok(Math.abs(W._lapFinish.atM - 60) < 1e-6);
  W._coast = { v: 0 }; W._fin = {}; W.endFinishView(); assert.equal(W._coast, null); assert.ok(W._lapFinish.over, 'Keep riding: it does not play again');
  W.setCourseMarks({ start: { atM: 60, title: 'START' }, finish: null }); assert.equal(W._lapFinish, null);
});
